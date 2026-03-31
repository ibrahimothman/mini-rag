from controllers.BaseController import BaseController
from fastapi import UploadFile
from models import ResponseMessages
import os
import aiofiles

# DataController is responsible for handling file-related operations for data uploads
# and processing in the application.
#
# This controller inherits from BaseController, giving it access to
# application-wide settings and utility methods, like generateUUID().
#
# Main responsibilities:
#   - Validating uploaded files: Ensures that files meet the project's allowed extensions and file size constraints.
#   - Uploading files asynchronously to the project's directory using aiofiles.
#   - Managing size scales, chunk sizes, and file extension whitelists based on settings.
#
# Used by FastAPI route handlers for data endpoints, e.g. /upload/{project_id}.
# The general workflow is: validate file -> save file with a unique name -> return file info/status.


class DataController (BaseController):
    def __init__(self):
        super().__init__()
        self.file_size_scale = 1024 * 1024 # 1MB
        self.file_allowed_extensions = self.settings.FILE_ALLOWED_EXTENSIONS

    def is_valid_file(self, file: UploadFile) -> tuple[bool, str]:
        if file.content_type not in self.file_allowed_extensions:
            return False, ResponseMessages.UNSUPPORTED_FILE_TYPE.value
        if file.size > self.settings.FILE_MAX_SIZE * self.file_size_scale:
            return False, ResponseMessages.FILE_SIZE_TOO_LARGE.value
        return True, ResponseMessages.FILE_IS_VALID.value


    async def upload_file(self, project_path: str, file: UploadFile) -> str:
        file_id = self.generate_uuid() + "." + file.filename.split('.')[-1]
        file_path = os.path.join(project_path, file_id)
        async with aiofiles.open(file_path, "wb") as f:
            while content := await file.read(self.settings.FILE_CHUNK_SIZE):
                await f.write(content)
        return file_path, file_id

        