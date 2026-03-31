from enum import Enum

class ResponseMessages(str, Enum):
    UNSUPPORTED_FILE_TYPE = "Unsupported file type"
    FILE_SIZE_TOO_LARGE = "File size is too large"
    FILE_IS_VALID = "File is valid"
    FILE_UPLOADED_SUCCESSFULLY = "File uploaded successfully" 
    FILE_UPLOAD_FAILED = "File upload failed"
    FILE_PROCESSING_FAILED = "File processing failed"
    FILE_PROCESSING_SUCCESSFULLY = "File processing successfully"
