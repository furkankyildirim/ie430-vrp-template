"""Reference evaluator of the IE 430 term project.

Checks a solution file against an instance file and recomputes its cost with the semantics of the
SML Lab VRP Solver (Student Documentation, Section 3.5). The instructor team verifies and ranks every
solution with this script; use it for your own solutions and for the tool's.

    python evaluate.py <instance.txt> <solution.json>
    python evaluate.py <instance.txt> <solution.json> --distances <dist.csv> --durations <time.csv>

A Euclidean instance needs no matrices; they follow from the coordinates. A geographic instance needs
your OSRM distance and duration matrices. The solution and matrix formats are described in README.md.

Prints one line per route, every violation, and the total cost. Exits with 0 when the solution is
feasible and serves every customer (a rankable solution), and with 1 otherwise.
"""

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

TOLERANCE = 1e-6  # slack on every limit, so that float rounding does not reject a solution


@dataclass
class Depot:
    id: str
    x: float
    y: float
    window_start: float
    window_end: float


@dataclass
class Vehicle:
    id: str
    depot_id: str
    capacity: float
    cost_per_distance: float
    cost_per_time: float
    fixed_cost: float
    max_time: float | None  # None when the instance file says "-" (no limit)


@dataclass
class Customer:
    id: str
    x: float
    y: float
    demand: float
    unloading_time: float
    loading_time: float
    window_start: float
    window_end: float


@dataclass
class Instance:
    map_type: str  # "euclidean" or "geographic"
    depots: dict[str, Depot]
    vehicles: dict[str, Vehicle]
    customers: dict[str, Customer]


@dataclass
class Route:
    vehicle_id: str
    customer_ids: list[str]  # in visiting order; the depot of the vehicle is the first and last stop


@dataclass
class RouteResult:
    vehicle_id: str
    customer_count: int
    load: float
    distance: float
    duration: float  # loading + travel + waiting + unloading, from the best departure time
    cost: float
    violations: list[str]


def main() -> None:
    arguments = parse_arguments()

    instance = read_instance(arguments.instance)
    distances, durations = get_matrices(instance, arguments.distances, arguments.durations)
    routes = read_routes(arguments.solution)

    assignment_violations = get_assignment_violations(instance, routes)
    route_results = []
    for route in routes:
        if not is_known_route(instance, route):
            continue
        route_results.append(evaluate_route(instance, distances, durations, route))

    print_report(route_results, assignment_violations)
    sys.exit(0 if is_rankable(route_results, assignment_violations) else 1)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check an IE 430 solution and recompute its cost.")
    parser.add_argument("instance", type=Path, help="instance file (.txt)")
    parser.add_argument("solution", type=Path, help="solution file (.json)")
    parser.add_argument("--distances", type=Path, help="distance matrix (.csv), geographic instances only")
    parser.add_argument("--durations", type=Path, help="duration matrix (.csv), geographic instances only")
    return parser.parse_args()


def read_instance(path: Path) -> Instance:
    map_type = ""
    depots = {}
    vehicles = {}
    customers = {}

    section = None
    for line in path.read_text().splitlines():
        fields = line.split()
        if not fields or fields[0].startswith("#"):
            continue

        if fields[0] == "MAP":
            map_type = fields[1]
        elif fields[0].endswith("_BEGIN"):
            section = fields[0].removesuffix("_BEGIN")
        elif fields[0].endswith("_END"):
            section = None
        elif section == "DEPOTS":
            depot = Depot(fields[0], *map(float, fields[1:5]))
            depots[depot.id] = depot
        elif section == "VEHICLES":
            max_time = None if fields[6] == "-" else float(fields[6])
            vehicle = Vehicle(fields[0], fields[1], *map(float, fields[2:6]), max_time)
            vehicles[vehicle.id] = vehicle
        elif section == "CUSTOMERS":
            customer = Customer(fields[0], *map(float, fields[1:8]))
            customers[customer.id] = customer

    return Instance(map_type, depots, vehicles, customers)


def get_matrices(
    instance: Instance, distances_path: Path | None, durations_path: Path | None
) -> tuple[dict[tuple[str, str], float], dict[tuple[str, str], float]]:
    """
    Returns the distance and the duration matrix, as (from id, to id) -> value over all depots and
    customers. Euclidean: computed from the coordinates, one matrix for both. Geographic: read from
    the two CSV files.
    """
    if instance.map_type == "euclidean":
        euclidean = get_euclidean_matrix(instance)
        return euclidean, euclidean

    return read_matrix(distances_path), read_matrix(durations_path)


def get_euclidean_matrix(instance: Instance) -> dict[tuple[str, str], float]:
    locations = list(instance.depots.values()) + list(instance.customers.values())
    matrix = {}
    for origin in locations:
        for destination in locations:
            matrix[origin.id, destination.id] = math.hypot(origin.x - destination.x, origin.y - destination.y)
    return matrix


def read_matrix(path: Path) -> dict[tuple[str, str], float]:
    """
    Reads a matrix CSV into (from id, to id) -> value. The header row is `id,<id 1>,<id 2>,...`;
    every other row is `<from id>,<value to id 1>,<value to id 2>,...`.
    """
    with path.open(newline="") as file:
        rows = list(csv.reader(file))

    destination_ids = rows[0][1:]
    matrix = {}
    for row in rows[1:]:
        for destination_id, value in zip(destination_ids, row[1:]):
            matrix[row[0], destination_id] = float(value)
    return matrix


def read_routes(path: Path) -> list[Route]:
    solution = json.loads(path.read_text())
    return [Route(route["vehicle"], route["customers"]) for route in solution["routes"]]


def get_assignment_violations(instance: Instance, routes: list[Route]) -> list[str]:
    """
    Lists what is wrong with who serves whom, regardless of the order of the stops: unknown vehicles
    and customers, vehicles with more than one route, and customers served twice or never.
    """
    violations = []

    used_vehicle_ids = set()
    for route in routes:
        if route.vehicle_id not in instance.vehicles:
            violations.append(f"unknown vehicle {route.vehicle_id}")
        if route.vehicle_id in used_vehicle_ids:
            violations.append(f"vehicle {route.vehicle_id} has more than one route")
        used_vehicle_ids.add(route.vehicle_id)

    served_customer_ids = set()
    for route in routes:
        for customer_id in route.customer_ids:
            if customer_id not in instance.customers:
                violations.append(f"unknown customer {customer_id} on the route of {route.vehicle_id}")
            if customer_id in served_customer_ids:
                violations.append(f"customer {customer_id} is served more than once")
            served_customer_ids.add(customer_id)

    unserved_customer_ids = [customer_id for customer_id in instance.customers if customer_id not in served_customer_ids]
    if unserved_customer_ids:
        violations.append(f"customers not served: {', '.join(unserved_customer_ids)}")

    return violations


def is_known_route(instance: Instance, route: Route) -> bool:
    """A route can be evaluated only if its vehicle and all its customers exist in the instance."""
    if route.vehicle_id not in instance.vehicles:
        return False
    return all(customer_id in instance.customers for customer_id in route.customer_ids)


def evaluate_route(
    instance: Instance,
    distances: dict[tuple[str, str], float],
    durations: dict[tuple[str, str], float],
    route: Route,
) -> RouteResult:
    """
    Recomputes the load, distance, duration and cost of one route and lists its violations
    (capacity, time windows, return to the depot, maxTime).

    - the vehicle loads at its depot from the depot's window start, then leaves
    - it may arrive early at a customer and wait for the window start, then unloads
    - it must arrive at each customer by the window end and back at the depot by its window end
    - its duration is measured from the latest useful departure (see get_departure_delay)
    """
    vehicle = instance.vehicles[route.vehicle_id]
    depot = instance.depots[vehicle.depot_id]
    customers = [instance.customers[customer_id] for customer_id in route.customer_ids]
    stop_ids = [depot.id] + route.customer_ids + [depot.id]
    arcs = list(zip(stop_ids, stop_ids[1:]))

    load = sum(customer.demand for customer in customers)
    loading_time = sum(customer.loading_time for customer in customers)
    distance = sum(distances[arc] for arc in arcs)
    travel_time = sum(durations[arc] for arc in arcs)

    departure = depot.window_start + loading_time
    arrivals = []
    waits = []
    time = departure
    for arc, customer in zip(arcs, customers):
        arrival = time + durations[arc]
        start_of_service = max(arrival, customer.window_start)
        arrivals.append(arrival)
        waits.append(start_of_service - arrival)
        time = start_of_service + customer.unloading_time
    return_time = time + durations[arcs[-1]]
    duration = return_time - departure - get_departure_delay(customers, arrivals, waits) + loading_time

    violations = []
    if load > vehicle.capacity + TOLERANCE:
        violations.append(f"{vehicle.id}: load {load:g} is above the capacity {vehicle.capacity:g}")
    for customer, arrival in zip(customers, arrivals):
        if arrival > customer.window_end + TOLERANCE:
            violations.append(
                f"{vehicle.id}: arrives at customer {customer.id} at {arrival:.3f}, "
                f"after its window end {customer.window_end:g}"
            )
    if return_time > depot.window_end + TOLERANCE:
        violations.append(
            f"{vehicle.id}: returns to depot {depot.id} at {return_time:.3f}, "
            f"after its window end {depot.window_end:g}"
        )
    if vehicle.max_time is not None and duration > vehicle.max_time + TOLERANCE:
        violations.append(f"{vehicle.id}: duration {duration:.3f} is above maxTime {vehicle.max_time:g}")

    fixed_cost = vehicle.fixed_cost if customers else 0.0
    cost = distance * vehicle.cost_per_distance + travel_time * vehicle.cost_per_time + fixed_cost
    return RouteResult(vehicle.id, len(customers), load, distance, duration, cost, violations)


def get_departure_delay(customers: list[Customer], arrivals: list[float], waits: list[float]) -> float:
    """
    Returns how much later than its earliest departure the vehicle can leave the depot, so that it
    waits less at the customers, without arriving late anywhere or returning later. The tool measures
    the route duration (maxTime) from this later start.

    - leaving d later moves the arrival at a customer by d minus the waiting before it, at least 0
    - so d is at most the total waiting, and at most each customer's slack plus the waiting before it

    e.g. one customer, reached at 50, window [80, 100]: waits 30, slack 50 -> delay 30
    """
    delay = sum(waits)
    waiting_before = 0.0
    for customer, arrival, wait in zip(customers, arrivals, waits):
        delay = min(delay, customer.window_end - arrival + waiting_before)
        waiting_before += wait
    return max(delay, 0.0)


def is_rankable(route_results: list[RouteResult], assignment_violations: list[str]) -> bool:
    if assignment_violations:
        return False
    return all(not result.violations for result in route_results)


def print_report(route_results: list[RouteResult], assignment_violations: list[str]) -> None:
    for result in route_results:
        print(
            f"{result.vehicle_id}: {result.customer_count} customers, load {result.load:g}, "
            f"distance {result.distance:.3f}, duration {result.duration:.3f}, cost {result.cost:.3f}"
        )

    violations = assignment_violations + [violation for result in route_results for violation in result.violations]
    if violations:
        print("\nViolations:")
        for violation in violations:
            print(f"- {violation}")

    total_cost = sum(result.cost for result in route_results)
    used_routes = sum(1 for result in route_results if result.customer_count > 0)
    print(f"\nTotal cost: {total_cost:.6f} ({used_routes} routes)")
    if is_rankable(route_results, assignment_violations):
        print("Result: feasible, every customer served")
    else:
        print(f"Result: NOT feasible, {len(violations)} violations")


if __name__ == "__main__":
    main()
