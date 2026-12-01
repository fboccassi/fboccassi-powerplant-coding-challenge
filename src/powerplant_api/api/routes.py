"""HTTP route declarations."""

import logging

from fastapi import APIRouter, HTTPException

from ..domain.production_planner import InfeasiblePlanError, calculate_production_plan
from ..schemas import PowerPlantOutput, ProductionPlanRequest

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/productionplan", response_model=list[PowerPlantOutput])
def create_production_plan(
    request: ProductionPlanRequest,
) -> list[PowerPlantOutput]:
    """Calculate a plan and return one production value per plant."""

    try:
        return calculate_production_plan(request)
    except InfeasiblePlanError as error:
        logger.warning("Cannot create a plan for load %.1f MW: %s", request.load, error)
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as error:
        logger.exception("Unexpected error while creating a production plan")
        raise HTTPException(status_code=500, detail="Internal server error") from error
