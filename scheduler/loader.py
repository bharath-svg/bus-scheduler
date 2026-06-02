import json

from scheduler.models import Bus, Station, RouteSegment, Scenario


def load_scenario(file_path):

    with open(file_path, "r") as file:
        data = json.load(file)

    route_segments = []

    for segment in data["route"]["segments"]:
        route_segments.append(
            RouteSegment(
                from_station=segment["from"],
                to_station=segment["to"],
                distance=segment["distance"],
            )
        )

    stations = []

    for station in data["stations"]:
        stations.append(Station(id=station["id"], chargers=station["chargers"]))

    buses = []

    for bus in data["buses"]:
        buses.append(
            Bus(
                id=bus["id"],
                operator=bus["operator"],
                departure_time=bus["departure_time"],
                origin=bus["origin"],
                destination=bus["destination"],
            )
        )

    scenario = Scenario(
        battery_range=data["battery_range"],
        charging_time_minutes=data["charging_time_minutes"],
        speed_kmph=data["speed_kmph"],
        weights=data["weights"],
        route_segments=route_segments,
        stations=stations,
        buses=buses,
    )

    return scenario
