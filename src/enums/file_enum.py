from enum import Enum

class FileProcessingType(Enum):
    PDF = "pdf"
    TXT = "txt"

class FileMessages(Enum):
    UNSUPPORTED_FILE_TYPE = "unsupported_file_type"
    FILE_SIZE_TOO_LARGE = "file_size_too_large"
    FILE_IS_VALID = "file_is_valid"
    FILE_UPLOADED_SUCCESSFULLY = "file_uploaded_successfully" 
    FILE_UPLOAD_FAILED = "file_upload_failed"
    FILE_PROCESSING_FAILED = "file_processing_failed"
    FILE_PROCESSING_SUCCESSFULLY = "file_processing_successfully"
    FILE_NOT_FOUND = "file_not_found"
    FILE_NOT_LOADED = "file_not_loaded"
    EMPTY_CONTENT = "empty_content" 
    FILE_ALREADY_PROCESSED = "file_already_processed"

   