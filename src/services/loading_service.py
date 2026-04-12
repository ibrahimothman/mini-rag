from models.assets.asset import Asset
from factories.asset_loader_factory import AssetLoaderFactory
from langchain_core.documents import Document
from exceptions.asset_exception import AssetLoadingException
from enums.asset_enum import AssetMessages
from logging import getLogger

logger = getLogger("uvicorn.error.loading_service")

class LoadingService:

    @classmethod
    def load(cls, asset: Asset) -> list[Document]:
        """Load the asset"""
        loader = AssetLoaderFactory.get_loader(asset.path, asset.file_extension)
        content = loader.load()
        if not content:
            logger.error(f"Asset loading failed: {asset.name}. Asset is empty.")
            raise AssetLoadingException(AssetMessages.ASSET_EMPTY.value)
        return content