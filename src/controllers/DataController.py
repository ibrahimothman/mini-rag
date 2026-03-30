from controllers.BaseController import BaseController
from fastapi import UploadFile
from models import ResponseMessages
import os
import aiofiles

class DataController (BaseController):
    def __init__(self):
        super().__init__()
        self.file_size_scale = 1024 * 1024 # 1MB
        self.file_allowed_extensions = self.settings.FILE_ALLOWED_EXTENSIONS

    def isValidFile(self, file: UploadFile) -> tuple[bool, str]:
        if file.content_type not in self.file_allowed_extensions:
            return False, ResponseMessages.UNSUPPORTED_FILE_TYPE.value
        if file.size > self.settings.FILE_MAX_SIZE * self.file_size_scale:
            return False, ResponseMessages.FILE_SIZE_TOO_LARGE.value
        return True, ResponseMessages.FILE_IS_VALID.value


    async def uploadFile(self, project_path: str, file: UploadFile) -> str:
        new_file_name = self.generateUUID() + "." + file.filename.split('.')[-1]
        file_path = os.path.join(project_path, new_file_name)
        async with aiofiles.open(file_path, "wb") as f:
            while content := await file.read(self.settings.FILE_CHUNK_SIZE):
                await f.write(content)
        return file_path

   \
        