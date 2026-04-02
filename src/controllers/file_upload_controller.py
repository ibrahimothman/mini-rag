from controllers.base_controller import BaseController
from fastapi import UploadFile
from enums.file_enum import FileMessages
import os
import aiofiles
from controllers.project_controller import ProjectController
from exceptions.file_exception import FileUploadException, FileValidationException
from logging import getLogger
from repositories.file_repository import FileRepository
from models.file import File
from enums.file_enum import FileProcessingType
logger = getLogger("uvicorn.error.file_upload_controller")


class FileUploadController(BaseController):
    def __init__(self):
        super().__init__()
        self.project_controller = ProjectController()
        self.file_size_scale = 1024 * 1024 # 1MB
        self.file_repository = FileRepository()
        self.file_allowed_extensions = self.settings.FILE_ALLOWED_EXTENSIONS

    def is_valid_file(self, file: UploadFile) -> tuple[bool, str]:
        if file.content_type not in self.file_allowed_extensions:
            return False, FileMessages.UNSUPPORTED_FILE_TYPE.value
        if file.size > self.settings.FILE_MAX_SIZE * self.file_size_scale:
            return False, FileMessages.FILE_SIZE_TOO_LARGE.value
        return True, FileMessages.FILE_IS_VALID.value

   

    async def _upload_file(self, project_path: str, file: UploadFile) -> tuple[str, str]:
        file_id = self.generate_uuid() + "." + file.filename.split('.')[-1]
        file_path = os.path.join(project_path, file_id)
        async with aiofiles.open(file_path, "wb") as f:
            while content := await file.read(self.settings.FILE_CHUNK_SIZE * self.file_size_scale):
                await f.write(content)
        return file_path, file_id
        

    async def handle_upload(self, project_id: str, file: UploadFile) -> tuple[str, str]:
        # 1. validation
        is_valid, message = self.is_valid_file(file)
        if not is_valid:
            raise FileValidationException(message)


        # 2. find or create project     
        project = await self.project_controller.find_or_create_project(project_id)
        project_path = self.project_controller.get_project_path(project_id)

        # 3. store file in local storage
        file_path, file_id = await self._upload_file(project_path, file)

        # 4. store file in database

        file = File(
            file_id=file_id,
            file_path=file_path,
            file_extension=FileProcessingType(file_id.split('.')[-1]),
            project=project,
        )


        try:
            await self.file_repository.create_file(file)
            logger.info(f"File uploaded successfully: {project}")
            return str(project.id), file_id

        except Exception as e:
            # rollback and delete file from local storage
            logger.error(f"File upload exception: {e}")
            if os.path.exists(file_path):
                os.remove(file_path)
            raise FileUploadException(FileMessages.FILE_UPLOAD_FAILED.value)


        
        

       

    
