from fastapi import APIRouter, HTTPException, Depends
from app.domain.entities import AgentConfig
from app.domain.interfaces import IConfigRepository
from app.infra.web.dependencies import get_config_repo

router = APIRouter(prefix="/api/v1", tags=["Configuration"])

@router.get("/config", response_model=AgentConfig)
async def get_configuration(config_repo: IConfigRepository = Depends(get_config_repo)):
    """
    Retrieves currently loaded Agent configuration.
    """
    return await config_repo.get_config()

@router.post("/config", response_model=AgentConfig)
async def update_configuration(
    new_config: AgentConfig,
    config_repo: IConfigRepository = Depends(get_config_repo)
):
    """
    Persists updated Agent configuration.
    """
    try:
        await config_repo.save_config(new_config)
        return new_config
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update configuration: {str(e)}")
