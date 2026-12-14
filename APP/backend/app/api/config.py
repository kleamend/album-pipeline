from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from ..services.config_manager import load_config, save_config

router = APIRouter(tags=["config"])


class ConfigUpdate(BaseModel):
    minimax_api_key: Optional[str] = None
    llm_api_key: Optional[str] = None
    llm_base_url: Optional[str] = None
    llm_model: Optional[str] = None
    music_model: Optional[str] = None


@router.get("/config")
def get_config():
    """Get current config with masked API keys."""
    return load_config()


@router.post("/config")
def update_config(update: ConfigUpdate):
    """Update config. API keys are stored in a plain file for local use."""
    updates = {k: v for k, v in update.model_dump().items() if v is not None}
    return save_config(updates)
