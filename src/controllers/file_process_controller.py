from .base_controller import BaseController
from langchain_core.documents import Document
from .project_controller import ProjectController
from models.chunk import Chunk
from repositories.chunk_repository import ChunkRepository
from repositories.file_repository import FileRepository
from exceptions.file_exception import (
    FileContentException,
    FileNotFoundException,
    FileProcessingException,
    FileAlreadyProcessedException,
)
from enums.file_enum import FileMessages
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from factories.loader_factory import LoaderFactory
from logging import getLogger

logger = getLogger("uvicorn.error.file_process_controller")

class FileProcessController(BaseController):
    def __init__(self):
        super().__init__()
        self.project_controller = ProjectController()
        self.loader_factory = LoaderFactory()   
        self.chunk_repository = ChunkRepository()
        self.file_repository = FileRepository()

    async def handle_chunking(self, project_id: str, file_id: str, chunk_size: int, overlap_size: int) -> dict:

        # 1. get file/project from db
        project = await self.project_controller.get_project_by_id(project_id)
        if not project:
            raise FileNotFoundException(FileMessages.PROJECT_NOT_FOUND.value)
        file = await self.file_repository.get_by_id(file_id)
        if not file:
            raise FileNotFoundException(FileMessages.FILE_NOT_FOUND.value)

        # 2. TODO: Check if the file has already been processed by checling for chunks in db
        chunks = await self.chunk_repository.get_count_by_file_id(file_id)

        if chunks > 0:
            raise FileAlreadyProcessedException(FileMessages.FILE_ALREADY_PROCESSED.value)

        # 3. TODO: Update file processing status
        
        # 4. load content

        file_path = self._get_file_path(project_id, file_id)
        file_extension = self._get_file_extension(file_id)
        content = self._load_content(file_path, file_extension)

        #5. split content
        chunks = self._split_content(content, chunk_size, overlap_size)

        # 6. prepare chunks for db
        chunks = [
            Chunk(
                chunk_content=chunk.page_content,
                chunk_metadata=chunk.metadata,
                chunk_order=index,
                chunk_file_id=file_id,
                chunk_project_id=project_id
            ) for index, chunk in enumerate(chunks)
        ]

        # 7. create chunks
        await self.chunk_repository.create_many(chunks)

        return {
            "file_id": file_id,
            "chunks_count": len(chunks),
        }

    def _split_content(self, content: list[Document], chunk_size: int, overlap_size: int) -> list[Document]:
        if not content:
            raise FileContentException(FileMessages.EMPTY_CONTENT.value)
        # split content into chunks

        try:
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap_size, length_function=len)
            texts = [doc.page_content for doc in content]
            metadatas = [doc.metadata for doc in content]
            chunks = text_splitter.create_documents(texts, metadatas=metadatas)
            return chunks
        except Exception as e:
            logger.error(f"file split exception: {e}")
            raise FileProcessingException(FileMessages.FILE_PROCESSING_FAILED.value)

    def _load_content(self, file_path: str, file_extension: str) -> list[Document]:
        
        # get loader
        loader = self.loader_factory.create_loader(file_path, file_extension)
        content = loader.load()
        return content

    def _get_file_path(self, project_id: str, file_id: str) -> str:
        project_path = self.project_controller.get_project_path(project_id)
        file_path = os.path.join(project_path, file_id)
        if not os.path.exists(file_path):
            raise FileNotFoundException(FileMessages.FILE_NOT_FOUND.value)
        return file_path

    def _get_file_extension(self, file_id: str) -> str:
        file_extension = file_id.split('.')[-1]
        return file_extension


