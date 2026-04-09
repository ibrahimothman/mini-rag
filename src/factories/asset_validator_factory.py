
from models.assets.file_asset import FileAsset
from models.assets.asset import Asset
from validators.file_validator import FileValidator
from interfaces.validation_strategy import IValidationStrategy
from utils.config import Settings
from exceptions.asset_exception import AssetValidationException
from enums.asset_enum import AssetMessages
from logging import getLogger

logger = getLogger("uvicorn.error.asset_validator_factory")

class AssetValidatorFactory:

    # register - add new asset type
    _validators = {
        "file": FileValidator,
        # "image": ImageAssetValidator,
        # "video": VideoAssetValidator,
        # "audio": AudioAssetValidator,
    }

    def __init__(self, settings: Settings):
        self.settings = settings

    def get_validator(self, asset_type: str) -> IValidationStrategy:
        validator = self._validators.get(asset_type)
        if not validator:
            raise AssetValidationException(AssetMessages.UNSUPPORTED_FILE_TYPE.value)
        return validator(self.settings)