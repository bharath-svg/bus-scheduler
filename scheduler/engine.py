from scheduler.models import RouteSegment
from itertools import combinations
from datetime import datetime, timedelta


def calculate_distance(start, end, route_segments):

    locations = []

    locations.append(route_segments[0].from_station)

    for segment in route_segments:

        locations.append(segment.to_station)

    start_index = locations.index(start)

    end_index = locations.index(end)

    if start_index == end_index:
        return 0

    total_distance = 0

    if start_index < end_index:

        for i in range(start_index, end_index):

            total_distance += route_segments[i].distance

    else:

        for i in range(end_index, start_index):

            total_distance += route_segments[i].distance

    return total_distance


def can_reach(start, end, battery_range, route_segments):

    distance = calculate_distance(start, end, route_segments)

    return distance <= battery_range


def is_valid_plan(charging_stops, origin, destination, battery_range, route_segments):

    checkpoints = [origin]

    checkpoints.extend(charging_stops)

    checkpoints.append(destination)

    for i in range(len(checkpoints) - 1):

        start = checkpoints[i]
        end = checkpoints[i + 1]

        if not can_reach(start, end, battery_range, route_segments):
            return False

    return True


def generate_all_plans(stations):

    all_plans = []
    all_plans.append([])

    for stop_count in range(1, len(stations) + 1):

        for plan in combinations(stations, stop_count):
            all_plans.append(list(plan))

    return all_plans


def get_valid_plans(stations, origin, destination, battery_range, route_segments):

    valid_plans = []

    all_plans = generate_all_plans(stations)

    for plan in all_plans:

        if is_valid_plan(plan, origin, destination, battery_range, route_segments):
            valid_plans.append(plan)

    return valid_plans


def add_minutes(time_obj, minutes):

    return time_obj + timedelta(minutes=minutes)


def simulate_plan(
    bus,
    plan,
    scenario,
    availability,
):

    current_time = datetime.strptime(
        bus.departure_time,
        "%H:%M",
    )

    timeline = []

    charging_sessions = []

    timeline.append(f"Depart {bus.origin} at {current_time.strftime('%H:%M')}")

    last_location = bus.origin

    total_wait_time = 0

    for stop in plan:

        distance = calculate_distance(
            last_location,
            stop,
            scenario.route_segments,
        )

        arrival = add_minutes(
            current_time,
            distance,
        )

        timeline.append(f"Arrive {stop} at {arrival.strftime('%H:%M')}")

        wait_time = get_wait_time(
            arrival,
            availability[stop],
        )

        total_wait_time += wait_time

        if wait_time > 0:

            timeline.append(f"Wait {wait_time} min at {stop}")

        charge_start = get_charge_start_time(
            arrival,
            availability[stop],
        )

        timeline.append(f"Start Charge {stop} at {charge_start.strftime('%H:%M')}")

        charge_finish = add_minutes(
            charge_start,
            scenario.charging_time_minutes,
        )

        timeline.append(f"Finish Charge {stop} at {charge_finish.strftime('%H:%M')}")

        charging_sessions.append(
            {
                "station": stop,
                "bus_id": bus.id,
                "start_time": charge_start.strftime("%H:%M"),
                "end_time": charge_finish.strftime("%H:%M"),
            }
        )

        update_station_availability(
            availability,
            stop,
            charge_finish,
        )

        current_time = charge_finish

        last_location = stop

    total_charge_time = len(plan) * scenario.charging_time_minutes

    checkpoints = [bus.origin]

    checkpoints.extend(plan)

    checkpoints.append(bus.destination)

    total_distance = 0

    for i in range(len(checkpoints) - 1):

        total_distance += calculate_distance(
            checkpoints[i],
            checkpoints[i + 1],
            scenario.route_segments,
        )

    departure_dt = datetime.strptime(
        bus.departure_time,
        "%H:%M",
    )

    arrival_time = departure_dt + timedelta(
        minutes=(total_distance + total_charge_time + total_wait_time)
    )

    timeline.append(f"Arrive {bus.destination} at {arrival_time.strftime('%H:%M')}")

    return {
        "bus_id": bus.id,
        "plan": plan,
        "arrival_time": arrival_time.strftime("%H:%M"),
        "trip_duration_minutes": (total_distance + total_charge_time + total_wait_time),
        "total_distance": total_distance,
        "charge_time": total_charge_time,
        "wait_time": total_wait_time,
        "timeline": timeline,
        "charging_sessions": charging_sessions,
    }


def calculate_plan_score(
    result,
    scenario,
    operator_wait_so_far,
):

    PLAN_STOP_PENALTY = 50

    score = (
        result["wait_time"] * scenario.weights["individual"]
        + operator_wait_so_far * scenario.weights["operator"]
        + result["trip_duration_minutes"] * scenario.weights["overall"]
        + len(result["plan"]) * PLAN_STOP_PENALTY
    )

    return score


def get_best_plan(
    bus,
    scenario,
    availability,
    operator_stats,
):

    station_ids = []

    for station in scenario.stations:
        station_ids.append(station.id)

    if bus.origin == "Kochi":
        station_ids.reverse()

    valid_plans = get_valid_plans(
        station_ids,
        bus.origin,
        bus.destination,
        scenario.battery_range,
        scenario.route_segments,
    )

    best_result = None
    best_score = None

    operator_wait_so_far = operator_stats.get(
        bus.operator,
        0,
    )

    print(
        "BUS:",
        bus.id,
        "OPERATOR_WAIT:",
        operator_wait_so_far,
    )

    for plan in valid_plans:

        plan_availability = availability.copy()

        result = simulate_plan(
            bus,
            plan,
            scenario,
            plan_availability,
        )

        score = calculate_plan_score(
            result,
            scenario,
            operator_wait_so_far,
        )

        print(
            bus.id,
            plan,
            "wait=",
            result["wait_time"],
            "duration=",
            result["trip_duration_minutes"],
            "score=",
            score,
        )

        if best_result is None:

            best_result = result
            best_score = score

        elif score < best_score:

            best_result = result
            best_score = score

        elif score == best_score:

            if result["wait_time"] < best_result["wait_time"]:

                best_result = result
                best_score = score

    if best_result is None:
        return None

    simulate_plan(
        bus,
        best_result["plan"],
        scenario,
        availability,
    )

    operator_stats[bus.operator] = (
        operator_stats.get(bus.operator, 0) + best_result["wait_time"]
    )

    return best_result


def get_wait_time(arrival_time, station_free_time):

    if arrival_time >= station_free_time:

        return 0

    return int((station_free_time - arrival_time).total_seconds() / 60)


def get_charge_start_time(
    arrival_time,
    station_free_time,
):

    return max(
        arrival_time,
        station_free_time,
    )


def initialize_station_availability(scenario):

    availability = {}

    base_time = datetime.strptime("00:00", "%H:%M")

    for station in scenario.stations:

        availability[station.id] = base_time

    return availability


def update_station_availability(
    availability,
    station_id,
    charge_end_time,
):

    availability[station_id] = charge_end_time


def calculate_score(
    result,
    scenario,
):
    return (
        result["wait_time"] * scenario.weights["individual"]
        + result["trip_duration_minutes"] * scenario.weights["overall"]
    )


