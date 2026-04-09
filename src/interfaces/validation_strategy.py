from abc import ABC, abstractmethod
from models.assets.asset import Asset
from utils.config import Settings
from fastapi import UploadFile

class IValidationStrategy(ABC):

    @abstractmethod
    async def validate(self, file: UploadFile) -> bool:
        pass