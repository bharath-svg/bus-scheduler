from itertools import combinations

stations = ["A", "B", "C", "D"]

for plan in combinations(stations, 2):
    print(plan)