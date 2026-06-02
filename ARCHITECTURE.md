# Architecture Document

## High-Level Design

The application consists of three major layers:

### 1. Data Layer

Responsible for loading and representing scenario data.

Components:

* scenario1.json
* models.py
* loader.py

Data includes:

* Route segments
* Charging stations
* Buses
* Scheduler configuration

---

### 2. Scheduling Engine

Responsible for route planning and charging optimization.

File:

* engine.py

Core Responsibilities:

* Distance calculation
* Reachability checks
* Charging plan generation
* Plan validation
* Queue simulation
* Charger allocation
* Best plan selection

---

### 3. Presentation Layer

Responsible for displaying schedules.

File:

* app.py

Features:

* Scenario summary
* Bus schedules
* Charging plans
* Timelines
* Performance metrics

---

## Data Flow

Scenario JSON
↓
Loader
↓
Scenario Object
↓
Scheduling Engine
↓
Best Plan Selection
↓
Streamlit UI

---

## Scheduling Workflow

For each bus:

1. Generate all charging plans.
2. Validate plans using battery range.
3. Simulate each plan.
4. Consider charger availability.
5. Calculate waiting times.
6. Compute total trip duration.
7. Select the optimal plan.
8. Reserve chargers.
9. Display results.

---

## Key Models

### Bus

Stores:

* Bus ID
* Operator
* Departure Time
* Origin
* Destination

### Station

Stores:

* Station ID
* Number of Chargers

### RouteSegment

Stores:

* Start Point
* End Point
* Distance

### Scenario

Stores:

* Battery Range
* Charging Time
* Speed
* Stations
* Buses
* Route Segments

---

## Optimization Strategy

Objective:

Minimize:

Total Trip Duration

Where:

Total Trip Duration =
Travel Time +
Charging Time +
Waiting Time

The scheduler evaluates all valid plans and chooses the plan with the minimum duration.

---

## Scalability Considerations

Current implementation uses exhaustive plan generation.

Advantages:

* Easy to understand
* Produces optimal results for small scenarios

Future Improvements:

* Heuristic search
* Graph optimization
* Parallel simulation
* Real-time scheduling

---

## Design Principles

* Separation of concerns
* Readable code
* Modular functions
* Reusable components
* Scenario-driven configuration
