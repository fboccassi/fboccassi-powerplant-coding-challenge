"""Tests for the production planning rules."""

import json
from pathlib import Path

import pytest

from powerplant_api.domain.production_planner import (
    InfeasiblePlanError,
    calculate_production_plan,
)
from powerplant_api.schemas import ProductionPlanRequest

FIXTURES = Path(__file__).parent / "fixtures"


def load_payload(name: str) -> ProductionPlanRequest:
    """Read a JSON fixture and parse it like an API request."""

    payload = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
    return ProductionPlanRequest.model_validate(payload)


def test_official_example_matches_expected_plan() -> None:
    request = load_payload("payload3.json")
    expected = json.loads((FIXTURES / "response3.json").read_text(encoding="utf-8"))

    actual = calculate_production_plan(request)

    assert [plant.model_dump() for plant in actual] == expected


def test_plan_equals_load_and_uses_tenths_of_mw() -> None:
    request = load_payload("payload3.json")

    plan = calculate_production_plan(request)

    assert sum(plant.p for plant in plan) == pytest.approx(request.load, rel=0, abs=1e-9)
    assert all(
        plant.p * 10 == pytest.approx(round(plant.p * 10), rel=0, abs=1e-9)
        for plant in plan
    )


def test_unreachable_load_raises_clear_error() -> None:
    request = load_payload("payload3.json")
    request.load = 2000

    with pytest.raises(InfeasiblePlanError, match="No combination"):
        calculate_production_plan(request)


def test_wind_reduces_maximum_but_does_not_reduce_minimum() -> None:
    request = ProductionPlanRequest.model_validate(
        {
            "load": 15,
            "fuels": {
                "gas(euro/MWh)": 10,
                "kerosine(euro/MWh)": 50,
                "wind(%)": 50,
            },
            "powerplants": [
                {
                    "name": "windpark",
                    "type": "windturbine",
                    "efficiency": 1,
                    "pmin": 20,
                    "pmax": 100,
                }
            ],
        }
    )

    with pytest.raises(InfeasiblePlanError, match="No combination"):
        calculate_production_plan(request)


def test_load_must_be_representable_in_tenths() -> None:
    request = load_payload("payload3.json")
    request.load = 1.05

    with pytest.raises(InfeasiblePlanError, match="increments of 0.1 MW"):
        calculate_production_plan(request)


def test_plant_minimum_can_make_the_cheapest_plant_unusable() -> None:
    request = ProductionPlanRequest.model_validate(
        {
            "load": 4,
            "fuels": {
                "gas(euro/MWh)": 1,
                "kerosine(euro/MWh)": 100,
                "wind(%)": 0,
            },
            "powerplants": [
                {
                    "name": "cheap-gas",
                    "type": "gasfired",
                    "efficiency": 1,
                    "pmin": 5,
                    "pmax": 10,
                },
                {
                    "name": "expensive-turbojet",
                    "type": "turbojet",
                    "efficiency": 1,
                    "pmin": 0,
                    "pmax": 10,
                },
            ],
        }
    )

    plan = calculate_production_plan(request)

    assert {plant.name: plant.p for plant in plan} == {
        "cheap-gas": 0,
        "expensive-turbojet": 4,
    }


def test_wind_dispatch_respects_scaled_maximum_and_unchanged_minimum() -> None:
    request = ProductionPlanRequest.model_validate(
        {
            "load": 45,
            "fuels": {
                "gas(euro/MWh)": 10,
                "kerosine(euro/MWh)": 50,
                "wind(%)": 50,
            },
            "powerplants": [
                {
                    "name": "windpark",
                    "type": "windturbine",
                    "efficiency": 1,
                    "pmin": 20,
                    "pmax": 100,
                }
            ],
        }
    )

    plan = calculate_production_plan(request)

    assert plan[0].p == 45
