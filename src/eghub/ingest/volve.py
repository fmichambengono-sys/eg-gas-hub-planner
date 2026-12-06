"""Ingest Equinor's daily Volve production and injection into DuckDB."""

import argparse
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

_DAILY_SHEET = "Daily Production Data"
_DEFAULT_SOURCE = Path("data/raw/volve_production_data.xlsx")
_DEFAULT_DATABASE = Path("data/processed/eghub.duckdb")
_SOURCE_COLUMNS = {
    "DATEPRD": "date",
    "NPD_WELL_BORE_NAME": "well",
    "WELL_TYPE": "well_type",
    "ON_STREAM_HRS": "on_stream_hours",
    "BORE_OIL_VOL": "oil",
    "BORE_GAS_VOL": "gas",
    "BORE_WAT_VOL": "water",
    "BORE_WI_VOL": "water_injection",
}
_MEASUREMENT_COLUMNS = ("on_stream_hours", "oil", "gas", "water", "water_injection")
_WELL_TYPES = ("OP", "WI")  # Oil producer and water injector, as reported per day.


def clean_volve_production(raw: pd.DataFrame) -> pd.DataFrame:
    """Normalize a daily sheet into one record per well and calendar date.

    Args:
        raw: Daily sheet data with the original Volve column names.

    Returns:
        Daily records with volumes in standard cubic metres. Missing, corrupted,
        negative and nonfinite measurements remain null. Hours above 24 are
        also null. Zero hours and the reported daily volumes are preserved.

    Raises:
        ValueError: If required columns are missing, no rows have usable keys,
            or two different records describe the same well and date.
    """
    missing_columns = _SOURCE_COLUMNS.keys() - set(raw.columns)
    if missing_columns:
        raise ValueError(f"Missing Volve columns: {', '.join(sorted(missing_columns))}")

    daily = raw[list(_SOURCE_COLUMNS)].rename(columns=_SOURCE_COLUMNS)
    date_text = daily["date"].astype("string").str.strip()
    daily["date"] = pd.to_datetime(date_text, format="ISO8601", errors="coerce").dt.normalize()
    well_names = daily["well"].astype("string").str.strip()
    daily["well"] = well_names.mask(well_names.eq(""))
    daily["well_type"] = daily["well_type"].astype("string").str.strip().str.upper()
    daily = daily.dropna(subset=["date", "well"])
    daily = daily.loc[daily["well_type"].isin(_WELL_TYPES)].copy()
    if daily.empty:
        raise ValueError("No Volve rows have a valid date, well name and well type.")

    for column in _MEASUREMENT_COLUMNS:
        values = pd.to_numeric(daily[column], errors="coerce").astype("float64")
        daily[column] = values.where(np.isfinite(values) & values.ge(0))
    hours = daily["on_stream_hours"]
    daily["on_stream_hours"] = hours.where(hours.le(24))

    daily = daily.drop_duplicates()
    if daily.duplicated(subset=["date", "well"]).any():
        raise ValueError("Conflicting Volve rows for the same date and well.")
    return daily.sort_values(["date", "well"], ignore_index=True)


def load_volve_production(source: Path) -> pd.DataFrame:
    """Read and clean the workbook's Daily Production Data sheet.

    Args:
        source: Path to the Volve production XLSX workbook.

    Returns:
        Tidy daily well data.
    """
    raw = pd.read_excel(source, sheet_name=_DAILY_SHEET, engine="openpyxl", dtype=object)
    return clean_volve_production(raw)


def ingest_volve(
    source: Path = _DEFAULT_SOURCE,
    database: Path = _DEFAULT_DATABASE,
) -> int:
    """Load a fresh snapshot into the volve_daily_production DuckDB table.

    Args:
        source: Path to the Volve production XLSX workbook.
        database: Path to the DuckDB database file.

    Returns:
        Number of daily records written.
    """
    daily = load_volve_production(source)
    database.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(database)) as connection:
        connection.register("volve_daily_input", daily)
        connection.execute(
            """
            CREATE OR REPLACE TABLE volve_daily_production AS
            SELECT CAST(date AS DATE) AS date, well, well_type,
                   on_stream_hours, oil, gas, water, water_injection
            FROM volve_daily_input
            """
        )
    return len(daily)


def main() -> None:
    """Run the ingestion from the repository root or with explicit file paths."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=_DEFAULT_SOURCE)
    parser.add_argument("--database", type=Path, default=_DEFAULT_DATABASE)
    args = parser.parse_args()
    count = ingest_volve(args.source, args.database)
    print(f"Wrote {count:,} rows to volve_daily_production in {args.database}")


if __name__ == "__main__":
    main()
