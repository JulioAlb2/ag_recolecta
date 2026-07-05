from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class CoordenadaGPS:
    lat: float
    lon: float
    registrada_en: datetime
