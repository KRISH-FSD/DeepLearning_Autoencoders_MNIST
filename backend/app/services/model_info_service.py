"""Application service exposing verified model architecture metadata."""

from app.intelligence.model_manager import ModelManager


class ModelInfoService:
    """Retrieves verified metadata from the singleton ModelManager."""

    def __init__(self, model_manager: ModelManager) -> None:
        self.model_manager = model_manager

    def get_model_info(self) -> dict:
        return self.model_manager.get_metadata()
