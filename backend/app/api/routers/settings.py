from fastapi import APIRouter

from app.models.schemas import RuntimeSettings
from app.services.runtime_config import runtime_config

router = APIRouter()


@router.get('/runtime', response_model=RuntimeSettings)
def get_runtime() -> RuntimeSettings:
    return RuntimeSettings(**runtime_config.get())


@router.post('/runtime', response_model=RuntimeSettings)
def set_runtime(payload: RuntimeSettings) -> RuntimeSettings:
    runtime_config.set(payload.model_dump())
    return payload
