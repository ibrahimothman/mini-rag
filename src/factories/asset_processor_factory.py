from enums.asset_enum import FileProcessingType
from processors.file_asset_processor import FileAssetProcessor
from interfaces.process_strategy import IProcessorStrategy
from models.assets.file_asset import FileAsset
from models.assets.image_asset import ImageAsset
from models.assets.asset import Asset
from utils.config import Settings

class AssetProcessorFactory:

    # register - add new asset type
    _processors = {
        FileAsset: FileAssetProcessor,
        # ImageAsset: None,
    }

    @classmethod
    def get_processor(cls, asset: Asset) -> IProcessorStrategy:
        processor = cls._processors.get(type(asset))
        if not processor:
            raise ValueError(f"Unsupported asset type: {type(asset).__name__}")
        return processor()