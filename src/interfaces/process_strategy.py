from abc import ABC, abstractmethod
from models.assets.asset import Asset


class IProcessorStrategy(ABC):

    @abstractmethod
    def load(self, asset: Asset) -> list:
        """Load the asset content"""
        pass

    @abstractmethod
    def split(self, content: list, chunk_size: int, overlap_size: int) -> list:
        """Split the content into chunks"""
        pass

    def process(self, asset: Asset, chunk_size: int, overlap_size: int) -> list:
        """Process the asset by chunking"""
        content = self.load(asset)
        chunks =  self.split(content, chunk_size, overlap_size)
        return chunks