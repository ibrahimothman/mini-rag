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
import magic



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

        self.logger = getLogger(__name__)

    async def handle_upload(self, project_id: str, file: UploadFile) -> tuple[str, str]:
        
        # 1. Basic validation
        file_bytes = await file.read()
        if len(file_bytes) == 0:
            self.logger.error(f"Empty file: {file.filename}")
            raise AssetValidationException(AssetMessages.EMPTY_ASSET.value)

        detected_mime = magic.from_buffer(file_bytes, mime=True)

        if detected_mime not in self.settings.ASSET_MIME_MAP:
            self.logger.error(f"Unsupported file type: {detected_mime}")
            raise AssetValidationException(AssetMessages.UNSUPPORTED_FILE_TYPE.value)

        asset_type = self._asset_type_mapping[detected_mime]

        # 3. validate the asset
        validator = self.asset_validator_factory.get_validator(asset_type=asset_type)
        is_valid, message, file_bytes, file_size, file_mime = await validator.validate(file_bytes, detected_mime)
        if not is_valid:

            raise AssetValidationException(message)
        

        # 4. get project
        project = await self.project_repository.resolve(project_id)

        # 5. store the asset in the local storage
        path, name = await self.storage_service.save(str(project.id), file_bytes, file.filename)
        asset_extension = Path(name).suffix.lstrip('.')

        # 6. store the asset in the database
        try:
            asset = FileAsset(
                path=str(path),
                name=name,
                asset_type=asset_type,
                size=file.size,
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
            await self.storage_service.delete(path)
            raise AssetUploadException(AssetMessages.ASSET_UPLOAD_FAILED.value)


  



    
