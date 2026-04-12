from models.assets.asset import Asset
from langchain_text_splitters import RecursiveCharacterTextSplitter
from exceptions.asset_exception import AssetChunkingException
from enums.asset_enum import AssetMessages
from logging import getLogger
import traceback

logger = getLogger("uvicorn.error.chunking_service")

class ChunkingService:

    @classmethod
    def chunk(cls, content: list, chunk_size: int, overlap_size: int) -> list:
        try:
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap_size, length_function=len)
            texts = [doc.page_content for doc in content]
            metadatas = [doc.metadata for doc in content]
            chunks = text_splitter.create_documents(texts, metadatas=metadatas)
            if not chunks:
                logger.error(f"No chunks created for content")
                raise AssetChunkingException(AssetMessages.CHUNK_PROCESSING_FAILED.value)
            return chunks
        except Exception as e:
            logger.error(f"Error chunking content: {traceback.format_exc()}")
            raise AssetChunkingException(AssetMessages.CHUNK_PROCESSING_FAILED.value)