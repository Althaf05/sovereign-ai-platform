from typing import Literal

from pydantic import BaseModel, ConfigDict


class Tenant(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    status: Literal["active", "suspended"] = "active"
    allowed_models: frozenset[str] = frozenset()
    external_allowed: bool = False
