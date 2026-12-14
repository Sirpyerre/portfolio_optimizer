import csv
import re
from dataclasses import dataclass
from datetime import date
from io import StringIO

import numpy as np
from numpy.typing import NDArray

from portfolio_optimizer.application.errors import (
    InvalidData,
    ServiceError,
    invalid_csv,
    resource_limit,
    unsupported_format,
)
from portfolio_optimizer.application.validation import DECIMAL_NUMBER

ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


@dataclass(frozen=True)
class Sample:
    assets: tuple[str, ...]
    returns: NDArray[np.float64]


def _observation_date(value: str) -> date:
    try:
        if not ISO_DATE.fullmatch(value):
            raise ValueError
        return date.fromisoformat(value)
    except ValueError as exc:
        raise invalid_csv() from exc


def prepare_sample(data: bytes, max_rows: int, max_assets: int) -> Sample:
    try:
        decoded = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise unsupported_format() from exc
    if "\x00" in decoded:
        raise unsupported_format()

    try:
        reader = csv.reader(StringIO(decoded, newline=""), strict=True)
        header = next(reader, [])
        if not header or header[0] not in ("", "Date"):
            raise invalid_csv()
        assets = tuple(header[1:])
        if len(assets) > max_assets:
            raise resource_limit(422)
        if any(not asset.strip() for asset in assets):
            raise invalid_csv()
        raw_rows = []
        for index, row in enumerate(reader, start=1):
            if index > max_rows:
                raise resource_limit(422)
            if len(row) != len(header):
                raise invalid_csv()
            raw_rows.append(row)
    except csv.Error as exc:
        raise invalid_csv() from exc

    if len(set(assets)) != len(assets):
        raise ServiceError("duplicate_asset", "Usa un ticker único por columna.", 422)
    observations: dict[date, list[str]] = {}
    for row in raw_rows:
        observed = _observation_date(row[0])
        if observed in observations:
            raise ServiceError("duplicate_observation", "Usa una sola fila por fecha.", 422)
        observations[observed] = row[1:]

    rows = [observations[day] for day in sorted(observations)]
    if rows and all(value == "" for value in rows[0]):
        rows = rows[1:]
    if any(not DECIMAL_NUMBER.fullmatch(value) for row in rows for value in row):
        raise InvalidData()
    returns = np.asarray(rows, dtype=np.float64)
    if not np.isfinite(returns).all():
        raise InvalidData()
    if len(rows) < 2 or len(assets) < 2:
        raise ServiceError(
            "insufficient_data", "Incluye al menos dos activos y dos filas completas.", 422
        )
    return Sample(assets, returns)
