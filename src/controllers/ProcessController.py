from .BaseController import BaseController
from .ProjectController import ProjectController
from langchain_community.document_loaders import PyMuPDFLoader, TextLoader
from models import ProcessingType
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter



class ProcessController (BaseController):
    def __init__(self, project_id: str):
        super().__init__()
        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id)

    def get_file_extension(self, file_id: str) -> str:
        file_extension = file_id.split('.')[-1]
        return file_extension

    def get_file_loader(self, file_id: str):
        file_path = os.path.join(self.project_path, file_id)
        file_extension = self.get_file_extension(file_id)
        if file_extension == ProcessingType.PDF.value:
            return PyMuPDFLoader(file_path)
        elif file_extension == ProcessingType.TXT.value:
            return TextLoader(file_path, encoding='utf-8')
        return None

    def get_file_content(self, file_id: str) -> str:
        loader = self.get_file_loader(file_id)
        if loader is None:
            return None
        return loader.load()


    def process_file_content(self, file_content: list, file_id: str, chunk_size: int, overlap_size: int) -> str:

        print(f"overlap_size: {overlap_size}")
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap_size, length_function=len)

        file_content_texts = [chunk.page_content for chunk in file_content]
        file_contenet_metadata = [chunk.metadata for chunk in file_content]

        chunks = text_splitter.create_documents(file_content_texts, metadatas=file_contenet_metadata)

        return chunks



  
