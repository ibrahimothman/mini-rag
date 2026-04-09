from enum import Enum

class FileProcessingType(str, Enum):
    PDF = "pdf"
    TXT = "txt"



class AssetMessages(Enum):
    UNSUPPORTED_FILE_TYPE = "Unsupported file type"
    ASSET_SIZE_TOO_LARGE = "Asset size too large"
    ASSET_IS_VALID = "Asset is valid"
    ASSET_UPLOADED_SUCCESSFULLY = "Asset uploaded successfully" 
    ASSET_UPLOAD_FAILED = "Asset upload failed"
    ASSET_PROCESSING_FAILED = "Asset processing is failed"
    ASSET_PROCESSING_SUCCESSFULLY = "Asset processing is successfully"
    ASSET_NOT_FOUND = "Asset not found"
    ASSET_DELETION_FAILED = "Asset deletion failed"
    ASSET_DELETION_SUCCESSFULLY = "Asset deletion successfully"
    ALL_ASSETS_ALREADY_PROCESSED = "All assets already processed"
    PROJECT_HAS_NO_ASSETS = "Project has no assets"
    ASSET_NOT_FOUND_IN_STORAGE = "Asset not found in storage"
    EMPTY_ASSET = "Empty asset"
    CHUNK_PROCESSING_FAILED = "Chunk processing failed"
    ASSET_PROCESSING_PARTIALLY_SUCCESSFULLY = "Asset processing is partially successful"

class AssetStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSED = "processed"
    PROCESSING_FAILED = "processing_failed"
    PROCESSING = "processing"
    CHUNKED = "chunked"
    CHUNKING_FAILED = "chunking_failed"
    EMBEDDED = "embedded"
    EMBEDDING_FAILED = "embedding_failed"

   