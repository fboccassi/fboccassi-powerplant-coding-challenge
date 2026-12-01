"""Data models for the request and response JSON."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

PlantType = Literal["gasfired", "turbojet", "windturbine"]


class FuelPrices(BaseModel):
    """Fuel prices and wind availability received in the request."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    gas: float = Field(alias="gas(euro/MWh)", ge=0)
    kerosine: float = Field(alias="kerosine(euro/MWh)", ge=0)
    co2: float = Field(default=0, alias="co2(euro/ton)", ge=0)
    wind: float = Field(alias="wind(%)", ge=0, le=100)


class PowerPlantInput(BaseModel):
    """Technical data for one power plant."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    name: str = Field(min_length=1)
    plant_type: PlantType = Field(alias="type")
    efficiency: float = Field(gt=0, le=1)
    pmin: float = Field(ge=0)
    pmax: float = Field(ge=0)

    @model_validator(mode="after")
    def minimum_must_not_exceed_maximum(self) -> "PowerPlantInput":
        if self.pmin > self.pmax:
            raise ValueError("pmin cannot be greater than pmax")
        return self


class ProductionPlanRequest(BaseModel):
    """Complete request body for POST /productionplan."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    load: float = Field(ge=0)
    fuels: FuelPrices
    powerplants: list[PowerPlantInput]

    @model_validator(mode="after")
    def plant_names_must_be_unique(self) -> "ProductionPlanRequest":
        names = [plant.name for plant in self.powerplants]
        if len(names) != len(set(names)):
            raise ValueError("powerplant names must be unique")
        return self


class PowerPlantOutput(BaseModel):
    """Production assigned to one plant in the API response."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    name: str = Field(min_length=1)
    p: float = Field(ge=0)
