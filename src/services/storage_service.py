from pathlib import Path
from utils.config import Settings
from fastapi import UploadFile
import os
import aiofiles
import uuid
from logging import getLogger
from exceptions.asset_exception import AssetNotFoundException, AssetStorageException
from enums.asset_enum import AssetMessages
import shutil
logger = getLogger("uvicorn.error.storage_service")
    
class StorageService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.uploads_base_path = Path(settings.UPLOADS_BASE_PATH)

    async def save(self, project_id: str, file_bytes: bytes, file_name: str) -> tuple[Path, str]:
        project_path = self.uploads_base_path / project_id
        project_path.mkdir(parents=True, exist_ok=True)

        path: Path | None = None

        try:
            name = self._generate_asset_name(file_name)
            path = project_path / name

            async with aiofiles.open(path, "wb") as f:
                await f.write(file_bytes)
            return path, name
        except Exception as e:
            if path and path.exists():
                self.delete(path)
                logger.error(f"Error saving file: {e}")
            raise AssetStorageException(f"Error saving file")
       

    def delete(self, path: Path) -> None:
        if not path.exists():
            logger.error(f"Asset not found in storage: {path}")
            raise AssetNotFoundException(AssetMessages.ASSET_NOT_FOUND.value)
        try:

            if path.is_dir():
                shutil.rmtree(path)
                return
           
            path.unlink()

            # remove the project directory if no files are left in it
            project_path = path.parent   
            if project_path.exists() and not any(project_path.iterdir()):
                project_path.rmdir()
        except Exception as e:
            logger.error(f"Error deleting file from storage: {e}")
            raise AssetStorageException(f"Error deleting file")

       

    

    def _generate_asset_name(self, filename: str) -> str:
        extension = Path(filename).suffix          # ".pdf"
        stem = Path(filename).stem                 # "report" (filename without extension)
        clean_stem = stem.replace(" ", "_").lower() # "my report" → "my_report"
        unique_id = str(uuid.uuid4())      #  uuid — "123e4567-e89b-12d3-a456-426614174000"
        return f"{clean_stem}_{unique_id}{extension}"    