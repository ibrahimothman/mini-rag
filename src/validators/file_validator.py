from interfaces.validation_strategy import IValidationStrategy
from utils.config import Settings
from enums.asset_enum import AssetMessages
from logging import getLogger
from fastapi import UploadFile
import magic
from pypdf import PdfReader
import io
import traceback

class FileValidator(IValidationStrategy):
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = getLogger(__name__)

    async def validate(self, file_bytes: bytes, file_mime: str) -> tuple[bool, str, bytes, int, str]:
        
        actual_size = len(file_bytes)

        # 1. size check
        if actual_size > self.settings.ASSET_MAX_SIZE:
            self.logger.error(f"Asset size too large: {actual_size} > {self.settings.ASSET_MAX_SIZE}")
            return False, AssetMessages.ASSET_SIZE_TOO_LARGE.value, file_bytes, actual_size, file_mime

        # 2. deep validation
        if file_mime == "application/pdf":
            ok, msg = self._validate_pdf(file_bytes)
            if not ok:
                self.logger.error(f"PDF validation failed: {msg}")
                return False, msg, file_bytes, actual_size, file_mime
        elif file_mime == "text/plain":
            ok, msg = self._validate_text(file_bytes)
            if not ok:
                self.logger.error(f"Text validation failed: {msg}")
                return False, msg, file_bytes, actual_size, file_mime
        return True, AssetMessages.ASSET_IS_VALID.value, file_bytes, actual_size, file_mime

    def _validate_pdf(self, file_bytes: bytes) -> tuple[bool, str]:
        # check PDF magic bytes: every valid PDF starts with %PDF-
        if not file_bytes.startswith(b"%PDF-"):
            return False, AssetMessages.INVALID_PDF.value
        # attempt to parse with pypdf to catch corrupted files
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            _ = len(reader.pages)  # forces full parse
        except Exception:
            return False, AssetMessages.INVALID_PDF.value
        return True, ""

    def _validate_text(self, file_bytes: bytes) -> tuple[bool, str]:
        # attempt UTF-8 decode — rejects binary files claiming to be text
        try:
            file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            return False, AssetMessages.INVALID_TEXT_ENCODING.value
        return True, ""