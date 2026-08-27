from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class FlightId:
    value: str
    def __post_init__(self) -> None:
        if not self.value.isalnum(): raise ValueError("FlightId must be alphanumeric")

@dataclass(frozen=True)
class DelayMinutes:
    value: float
    def __post_init__(self) -> None:
        if self.value < 0: raise ValueError("Delay cannot be negative")

@dataclass(frozen=True)
class UtcTimestamp:
    value: datetime
    def __post_init__(self) -> None:
        if self.value.tzinfo is None: raise ValueError("Timestamp must have timezone")
