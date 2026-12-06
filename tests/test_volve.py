"""Volve ingestion tests using synthetic Excel data."""

from datetime import date, datetime
from pathlib import Path

import duckdb
import pandas as pd
import pytest

from eghub.ingest.volve import clean_volve_production, ingest_volve

_SOURCE_COLUMNS = [
    "DATEPRD",
    "NPD_WELL_BORE_NAME",
    "WELL_TYPE",
    "ON_STREAM_HRS",
    "BORE_OIL_VOL",
    "BORE_GAS_VOL",
    "BORE_WAT_VOL",
    "BORE_WI_VOL",
]


@pytest.fixture
def synthetic_workbook(tmp_path: Path) -> Path:
    """Write a small workbook containing common measurement and key issues."""
    source = tmp_path / "synthetic.xlsx"
    daily = pd.DataFrame(
        [
            ["2010-01-03", "DEMO-B", " wi ", 0, None, None, None, 12],
            [datetime(2010, 1, 1, 12), " DEMO-A ", "op", "18.5", "7.5", 15, 0, None],
            ["2010-01-02", "DEMO-A", "OP", 25, "1300.07+U2:X135", "inf", -5, None],
            ["2010-01-03", "DEMO-A", "OP", -1, 1, 2, 3, None],
            ["bad date", "DEMO-A", "OP", 24, 1, 2, 3, None],
            ["2010-01-04", " ", "OP", 24, 1, 2, 3, None],
            ["2010-01-04", "DEMO-A", "unknown", 24, 1, 2, 3, None],
        ],
        columns=_SOURCE_COLUMNS,
    )
    with pd.ExcelWriter(source, engine="openpyxl") as writer:
        pd.DataFrame({"decoy": [1]}).to_excel(
            writer, sheet_name="Monthly Production Data", index=False
        )
        daily.to_excel(writer, sheet_name="Daily Production Data", index=False)
    return source


def test_ingestion_writes_tidy_daily_data(synthetic_workbook: Path, tmp_path: Path) -> None:
    """Round-trip valid records, nullable metrics and zero hours through DuckDB."""
    database = tmp_path / "processed" / "test.duckdb"
    assert ingest_volve(synthetic_workbook, database) == 4
    assert ingest_volve(synthetic_workbook, database) == 4

    with duckdb.connect(str(database), read_only=True) as connection:
        schema = connection.execute("DESCRIBE volve_daily_production").fetchall()
        rows = connection.execute(
            "SELECT * FROM volve_daily_production ORDER BY date, well"
        ).fetchall()

    assert [(column[0], column[1]) for column in schema] == [
        ("date", "DATE"),
        ("well", "VARCHAR"),
        ("well_type", "VARCHAR"),
        ("on_stream_hours", "DOUBLE"),
        ("oil", "DOUBLE"),
        ("gas", "DOUBLE"),
        ("water", "DOUBLE"),
        ("water_injection", "DOUBLE"),
    ]
    assert rows == [
        (date(2010, 1, 1), "DEMO-A", "OP", 18.5, 7.5, 15.0, 0.0, None),
        (date(2010, 1, 2), "DEMO-A", "OP", None, None, None, None, None),
        (date(2010, 1, 3), "DEMO-A", "OP", None, 1.0, 2.0, 3.0, None),
        (date(2010, 1, 3), "DEMO-B", "WI", 0.0, None, None, None, 12.0),
    ]


def test_cleaning_checks_duplicate_well_days() -> None:
    """Collapse equal rows and reject two different observations for one well-day."""
    row = ["2010-01-01", "DEMO-A", "OP", 24, 4, 8, 1, None]
    daily = pd.DataFrame([row, row], columns=_SOURCE_COLUMNS)
    assert len(clean_volve_production(daily)) == 1

    daily.loc[1, "BORE_OIL_VOL"] = 5
    with pytest.raises(ValueError, match="same date and well"):
        clean_volve_production(daily)
