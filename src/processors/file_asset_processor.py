from interfaces.process_strategy import IProcessorStrategy
from models.assets.file_asset import FileAsset
from factories.asset_loader_factory import AssetLoaderFactory 
from langchain_text_splitters import RecursiveCharacterTextSplitter
from logging import getLogger
from exceptions.asset_exception import AssetProcessingException
from enums.asset_enum import AssetMessages
from utils.config import Settings
from pathlib import Path

logger = getLogger("uvicorn.error.file_asset_processor")

class FileAssetProcessor(IProcessorStrategy):
    

    def load(self, asset: FileAsset) -> list:
        """Load the file content"""
        loader = AssetLoaderFactory.get_loader(asset.path, asset.file_extension)
        content = loader.load()
        return content


    def split(self, content: list, chunk_size: int, overlap_size: int) -> list:
        try:
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap_size, length_function=len)
            texts = [doc.page_content for doc in content]
            metadatas = [doc.metadata for doc in content]
            chunks = text_splitter.create_documents(texts, metadatas=metadatas)
            return chunks
        except Exception as e:
            raise AssetProcessingException(AssetMessages.ASSET_PROCESSING_FAILED.value)


        


