from utils.config import get_settings
import os
import uuid
from pathlib import Path

class BaseController:
    def __init__(self):
        self.settings = get_settings()
        project_root = Path(__file__).parent.parent.parent  # controllers → src → mini-rag-app
        self.uploads_base_path = project_root / self.settings.UPLOADS_BASE_PATH

    def generate_uuid(self) -> str:
        return str(uuid.uuid4())
