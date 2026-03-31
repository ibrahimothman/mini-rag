from utils.config import get_settings
import os
import uuid

class BaseController:
    def __init__(self):
        self.settings = get_settings()
        self.uploads_base_path = os.path.join(os.path.dirname(__file__), "..", "assets", "files")

    def generate_uuid(self) -> str:
        return str(uuid.uuid4())
