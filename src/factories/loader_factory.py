from langchain_community.document_loaders import PyMuPDFLoader, TextLoader
from enums.file_enum import FileMessages, FileProcessingType
from exceptions.file_exception import FileLoaderException

class LoaderFactory:
    def create_loader(self, file_path: str, file_extension: str) -> PyMuPDFLoader | TextLoader:
        loaders = {
            FileProcessingType.PDF.value: lambda: PyMuPDFLoader(file_path),
            FileProcessingType.TXT.value: lambda: TextLoader(file_path, encoding='utf-8')
        }
        loader_factory = loaders.get(file_extension)
        if not loader_factory:
            raise FileLoaderException(FileMessages.UNSUPPORTED_FILE_TYPE.value)
        return loader_factory()