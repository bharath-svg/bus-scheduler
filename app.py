import streamlit as st

from scheduler.loader import load_scenario
from scheduler.engine import (
    get_best_plan,
    calculate_distance,
    initialize_station_availability,
)

st.title("🚌 Bus Charging Scheduler")

selected_scenario = st.selectbox(
    "Select Scenario",
    ["Scenario 1", "Scenario 2", "Scenario 3", "Scenario 4", "Scenario 5"],
)

scenario_files = {
    "Scenario 1": "scenarios/scenario1.json",
    "Scenario 2": "scenarios/scenario2.json",
    "Scenario 3": "scenarios/scenario3.json",
    "Scenario 4": "scenarios/scenario4.json",
    "Scenario 5": "scenarios/scenario5.json",
}

scenario = load_scenario(scenario_files[selected_scenario])

st.subheader("Scenario Summary")

st.write(f"Battery Range: {scenario.battery_range} km")

st.write(f"Charging Time: {scenario.charging_time_minutes} min")

st.write(f"Speed: {scenario.speed_kmph} km/h")

st.write(f"Charging Stations: {len(scenario.stations)}")

st.write(f"Number of Buses: {len(scenario.buses)}")

st.divider()

st.subheader("Scenario Input")

for bus in scenario.buses:

    st.write(
        f"{bus.id} | {bus.operator} | "
        f"{bus.origin} → {bus.destination} | "
        f"{bus.departure_time}"
    )

st.divider()

availability = initialize_station_availability(scenario)

operator_stats = {}

station_schedule = {}

for station in scenario.stations:

    station_schedule[station.id] = []

for bus in sorted(scenario.buses, key=lambda bus: bus.departure_time):

    best_plan = get_best_plan(
        bus,
        scenario,
        availability,
        operator_stats
    )
    for session in best_plan["charging_sessions"]:

        station_schedule[session["station"]].append(session)
    if best_plan is None:

        st.error(f"No valid plan found for {bus.id}")

        continue

    st.subheader(f"🚌 {bus.id}")

    st.write(f"Selected Plan: {best_plan['plan']}")

    route = [bus.origin]

    route.extend(best_plan["plan"])

    route.append(bus.destination)

    st.write(f"Route: {' → '.join(route)}")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Arrival", best_plan["arrival_time"])

    with col2:
        st.metric("Duration", f"{best_plan['trip_duration_minutes']} min")

    with col3:
        st.metric("Wait", f"{best_plan['wait_time']} min")

    st.markdown("### Timeline")

    for event in best_plan["timeline"]:

        st.markdown(f"- {event}")

    st.divider()


st.header("Station Charging Schedule")

for station_id, sessions in station_schedule.items():

    st.subheader(f"Station {station_id}")

    if not sessions:

        st.write("No charging sessions")

        continue

    for session in sessions:

        st.write(
            f"{session['bus_id']} : "
            f"{session['start_time']} → "
            f"{session['end_time']}"
        )
