from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    service: Literal["aquacompute"] = "aquacompute"
    model_version: Literal["not_implemented"] = "not_implemented"
    stage: Literal["foundation"] = "foundation"
    simulation_available: Literal[False] = False
