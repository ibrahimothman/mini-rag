from langchain_community.document_loaders import PyMuPDFLoader, TextLoader
from enums.asset_enum import AssetMessages, FileProcessingType
from exceptions.asset_exception import AssetLoaderException
from logging import getLogger

logger = getLogger("uvicorn.error.file_loader_factory")


class AssetLoaderFactory:

    _loaders = {
        FileProcessingType.PDF: PyMuPDFLoader,
        FileProcessingType.TXT: TextLoader,
    }

    @classmethod
    def get_loader(cls, file_path: str, file_extension: str):
        loader = cls._loaders.get(FileProcessingType(file_extension))
        if not loader:
            raise AssetLoaderException(AssetMessages.UNSUPPORTED_FILE_TYPE.value)
        return loader(file_path)