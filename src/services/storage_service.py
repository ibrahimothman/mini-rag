from pathlib import Path
from utils.config import Settings
from fastapi import UploadFile
import os
import aiofiles
import uuid
from logging import getLogger

logger = getLogger("uvicorn.error.storage_service")
    
class StorageService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.storage_path = Path(__file__).parent.parent.parent  # controllers → src → mini-rag-app
        self.uploads_base_path = self.storage_path / self.settings.UPLOADS_BASE_PATH

    async def save(self, project_id: str, file: UploadFile) -> tuple[str, str]:
        project_path = self.uploads_base_path / project_id
        project_path.mkdir(parents=True, exist_ok=True)

        path = None

        try:
            filename = file.filename
            asset_extension = Path(filename).suffix.lstrip('.')
            name = self._generate_asset_name(filename)
            path = project_path / name

            async with aiofiles.open(path, "wb") as f:
                while content := await file.read(self.settings.FILE_CHUNK_SIZE):
                    await f.write(content)
            return path, name
        except Exception as e:
            if path and path.exists():
                self.delete(path)
            raise ValueError(f"Error saving file: {e}")
       

    def delete(self, path: str) -> None:
        try:
            path = Path(path)
            if path.exists():
                path.unlink()

            # remove the project directory if no files are left in it
            project_path = path.parent   
            if project_path.exists() and not any(project_path.iterdir()):
                project_path.rmdir()
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
            raise ValueError(f"Error deleting file: {e}")

       

    

    def _generate_asset_name(self, filename: str) -> str:
        extension = Path(filename).suffix          # ".pdf"
        stem = Path(filename).stem                 # "report" (filename without extension)
        clean_stem = stem.replace(" ", "_").lower() # "my report" → "my_report"
        unique_id = str(uuid.uuid4())[:8]          # short uuid — "7f5ab0a1"
        return f"{clean_stem}_{unique_id}{extension}"    