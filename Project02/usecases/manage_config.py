from domain.entities import AgentConfig
from domain.interfaces import IConfigRepository

class ManageConfigUseCase:
    """
    Application Use Case: Coordinates retrieving and updating Agent configurations.
    """
    def __init__(self, config_repo: IConfigRepository):
        self.config_repo = config_repo

    def get_config(self) -> AgentConfig:
        return self.config_repo.get_config()

    def update_config(self, config: AgentConfig) -> None:
        self.config_repo.save_config(config)
