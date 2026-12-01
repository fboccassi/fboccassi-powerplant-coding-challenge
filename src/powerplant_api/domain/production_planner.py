"""A small, solver-free production planner for the challenge."""

from dataclasses import dataclass
from itertools import combinations
from math import ceil, floor

from ..schemas import FuelPrices, PowerPlantInput, PowerPlantOutput, ProductionPlanRequest


class InfeasiblePlanError(ValueError):
    """Raised when no plan can meet the requested load exactly."""


@dataclass(frozen=True)
class PlantOption:
    """A plant with its unit cost and limits expressed in 0.1 MW units."""

    plant: PowerPlantInput
    unit_cost: float
    minimum_units: int
    maximum_units: int


def _tenths(value: float, description: str) -> int:
    """Convert a value to tenths, rejecting values the API cannot represent."""

    scaled = value * 10
    units = round(scaled)
    if abs(scaled - units) > 1e-7:
        raise InfeasiblePlanError(
            f"{description} must be representable in increments of 0.1 MW"
        )
    return units


def _plant_unit_cost(plant: PowerPlantInput, fuels: FuelPrices) -> float:
    """Calculate the variable cost of producing one MWh of electricity."""

    if plant.plant_type == "gasfired":
        return fuels.gas / plant.efficiency + 0.3 * fuels.co2
    if plant.plant_type == "turbojet":
        return fuels.kerosine / plant.efficiency
    return 0.0


def _plant_options(request: ProductionPlanRequest) -> list[PlantOption]:
    options = []
    for plant in request.powerplants:
        availability = request.fuels.wind / 100 if plant.plant_type == "windturbine" else 1
        # The challenge defines wind availability for Pmax, but does not say
        # that it changes Pmin. Keep Pmin as supplied and scale only Pmax.
        # Round bounds inward so the 0.1 MW output step cannot violate them.
        minimum = ceil(plant.pmin * 10 - 1e-9)
        maximum = floor(plant.pmax * availability * 10 + 1e-9)
        options.append(
            PlantOption(
                plant=plant,
                unit_cost=_plant_unit_cost(plant, request.fuels),
                minimum_units=minimum,
                maximum_units=maximum,
            )
        )
    return options


def calculate_production_plan(request: ProductionPlanRequest) -> list[PowerPlantOutput]:
    """Find the least-cost feasible plan by checking every on/off combination."""

    load_units = _tenths(request.load, "load")
    plants = _plant_options(request)
    best_cost = None
    best_plan = None

    # Each combination represents the plants switched on. For that group,
    # start at every minimum and then fill the cheapest available capacity.
    for number_on in range(len(plants) + 1):
        for active in combinations(plants, number_on):
            if any(plant.minimum_units > plant.maximum_units for plant in active):
                continue
            minimum_total = sum(plant.minimum_units for plant in active)
            maximum_total = sum(plant.maximum_units for plant in active)
            if minimum_total > load_units or maximum_total < load_units:
                continue

            allocation = {plant.plant.name: 0 for plant in plants}
            for plant in active:
                allocation[plant.plant.name] = plant.minimum_units

            remaining = load_units - minimum_total
            for plant in sorted(active, key=lambda item: (item.unit_cost, item.plant.name)):
                extra = min(remaining, plant.maximum_units - plant.minimum_units)
                allocation[plant.plant.name] += extra
                remaining -= extra
                if remaining == 0:
                    break

            cost = sum(
                allocation[plant.plant.name] * plant.unit_cost
                for plant in plants
            )
            if best_cost is None or cost < best_cost:
                best_cost = cost
                best_plan = allocation

    if best_plan is None:
        raise InfeasiblePlanError(
            "No combination of power plants can meet the requested load exactly"
        )

    # Return all plants, including those switched off, in deterministic merit order.
    ordered = sorted(plants, key=lambda item: (item.unit_cost, item.plant.name))
    return [
        PowerPlantOutput(name=item.plant.name, p=best_plan[item.plant.name] / 10)
        for item in ordered
    ]
