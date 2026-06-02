# Bus Charging Scheduler

## Overview

Bus Charging Scheduler is a Python and Streamlit application that schedules charging stops for electric buses traveling along a fixed route.

The scheduler evaluates all valid charging plans, considers battery constraints, charger availability, and charging queues, then selects the best charging strategy for each bus.

---

## Features

* Load scenarios from JSON files
* Model routes, charging stations, and buses
* Generate all possible charging plans
* Validate plans using battery range constraints
* Simulate charging schedules
* Track charger occupancy
* Handle multiple buses
* Avoid charging station congestion
* Select the best charging plan automatically
* Display schedules using Streamlit

---

## Assumptions

* All buses start with a fully charged battery.
* Charging always restores the battery sufficiently for the next route segment.
* Charging duration is fixed for all stations.
* Travel speed is constant throughout the route.
* Each charging station has a limited number of chargers.
* Buses are processed in departure-time order.
* Charging stations operate continuously.

---

## Project Structure

scheduler/

* models.py
* loader.py
* engine.py

scenarios/

* scenario1.json

app.py

README.md

---

## Scheduling Process

1. Load scenario data.
2. Generate all possible charging plans.
3. Filter invalid plans based on battery range.
4. Simulate each valid plan.
5. Consider charger availability and waiting time.
6. Select the plan with the lowest total trip duration.
7. Reserve chargers for the selected plan.
8. Repeat for remaining buses.

---

## Example Output

Bus: bus-BK-01

Route:

Bengaluru → A → C → Kochi

Arrival Time:

04:50

Wait Time:

0 min

Bus: bus-BK-02

Route:

Bengaluru → B → D → Kochi

Arrival Time:

05:05

Wait Time:

0 min

---

## Running the Application

Install dependencies:

```bash
pip install streamlit
```

Run:

```bash
streamlit run app.py
```

Open:

```text
http://localhost:8501
```

---

## Future Improvements

* Support multiple chargers per station
* Dynamic charging durations
* Variable bus speeds
* Priority-based scheduling
* Optimization using graph algorithms
* Real-time charger availability
* Interactive route visualization
