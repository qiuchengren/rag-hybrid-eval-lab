from fastapi import APIRouter

from app.services.observability.metrics import metrics_registry

router = APIRouter()


@router.get('/')
def health() -> dict:
    return {'status': 'ok'}


@router.get('/readiness')
def readiness() -> dict:
    return {'ready': True}


@router.get('/metrics')
def metrics() -> dict:
    return metrics_registry.export()
