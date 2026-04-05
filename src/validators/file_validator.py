from interfaces.validation_strategy import IValidationStrategy
from utils.config import Settings
from enums.asset_enum import AssetMessages
from logging import getLogger
from fastapi import UploadFile

logger = getLogger("uvicorn.error.file_validator")

class FileValidator(IValidationStrategy):
    def __init__(self, settings: Settings):
        self.settings = settings

    def validate(self, file: UploadFile) -> bool:
        if file.content_type not in self.settings.FILE_ALLOWED_EXTENSIONS:
            return False, AssetMessages.UNSUPPORTED_FILE_TYPE.value 
        if file.size > self.settings.FILE_MAX_SIZE:
            return False, AssetMessages.ASSET_SIZE_TOO_LARGE.value
        return True, AssetMessages.ASSET_IS_VALID.value 
