from controllers.base_controller import BaseController
from fastapi import UploadFile
from logging import getLogger
from factories.asset_validator_factory import AssetValidatorFactory
from exceptions.asset_exception import AssetValidationException, AssetUploadException
from enums.asset_enum import AssetMessages
from controllers.project_controller import ProjectController
from services.storage_service import StorageService
from repositories.asset_repository import AssetRepository
from models.assets.file_asset import FileAsset
from enums.asset_enum import FileProcessingType
from pathlib import Path
import traceback
from exceptions.project import ProjectNotFoundException
from enums.project import ProjectMessages
from repositories.project_repository import ProjectRepository

logger = getLogger("uvicorn.error.asset_upload_controller")


class AssetUploadController(BaseController):


    _asset_type_mapping = {
        "application/pdf": "file",
        "text/plain": "file",
      
    }
    def __init__(self):
        super().__init__()
        self.asset_validator_factory = AssetValidatorFactory(settings=self.settings)
        self.storage_service = StorageService(self.settings)
        self.asset_repository = AssetRepository()
        self.project_repository = ProjectRepository()

    async def handle_upload(self, project_id: str, file: UploadFile) -> tuple[str, str]:
        

        asset_type = self._determine_asset_type(file=file)
        if not asset_type:
            raise AssetValidationException(AssetMessages.UNSUPPORTED_FILE_TYPE.value)

        # 1. pick the proper asset validator and validate the asset
        validator = self.asset_validator_factory.get_validator(asset_type=asset_type)
        is_valid, message = validator.validate(file)
        if not is_valid:
            raise AssetValidationException(message)


        # 2. get project
        project = await self.project_repository.resolve(project_id)

        # 3. store the asset in the local storage
        path, name = await self.storage_service.save(str(project.id), file)
        asset_extension = Path(name).suffix.lstrip('.')

        # 4. store the asset in the database
        try:
            asset = FileAsset(
                path=str(path),
                name=name,
                asset_type=asset_type,
                project_id=project.id,
                file_extension=asset_extension,
                
            )

            created_asset = await self.asset_repository.create(asset)
            return {
                "id": str(created_asset.id),
                "name": created_asset.name,
                "project_id": str(created_asset.project_id),
                "file_extension": created_asset.file_extension,
                "status": created_asset.status,
            }
        except Exception as e:
            logger.error(f"Error creating asset: {traceback.format_exc()}")
            # rollback and delete file from local storage
            await self.storage_service.delete(str(path))
            raise AssetUploadException(AssetMessages.ASSET_UPLOAD_FAILED.value)


    def _determine_asset_type(self, file: UploadFile) -> str:
        asset_type = self._asset_type_mapping.get(file.content_type)
        if not asset_type:
            raise AssetValidationException(AssetMessages.UNSUPPORTED_FILE_TYPE.value)
        return asset_type



    
