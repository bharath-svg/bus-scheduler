from dataclasses import dataclass
from typing import List


@dataclass
class Bus:
    id: str
    operator: str
    departure_time: str
    origin: str
    destination: str

@dataclass
class Station:
    id: str
    chargers: int

@dataclass
class RouteSegment:
    from_station: str
    to_station: str
    distance: int


@dataclass
class Scenario:
    battery_range: int
    charging_time_minutes: int
    speed_kmph: int
    weights: dict
    route_segments: List[RouteSegment]
    stations: List[Station]
    buses: List[Bus]