from beanie import Indexed

from typing import Annotated
from .asset import Asset
from typing import Literal
from enums.asset_enum import FileProcessingType

class ImageAsset(Asset):
    asset_type: Literal["image"] = "image"
    # add more image fields here


    class Settings:
        name = "images"
       