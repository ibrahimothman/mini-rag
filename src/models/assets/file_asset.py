from beanie import Indexed

from typing import Annotated
from .asset import Asset
from typing import Literal
from enums.asset_enum import FileProcessingType

class FileAsset(Asset):
    asset_type: Literal["file"] = "file"
    file_extension: FileProcessingType
       