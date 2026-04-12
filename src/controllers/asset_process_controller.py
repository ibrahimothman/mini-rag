from .base_controller import BaseController
from models.chunk import Chunk
from exceptions.asset_exception import AssetProcessingException
from enums.asset_enum import AssetMessages, AssetProcessingStatus
from exceptions.asset_exception import AssetNotFoundException, AssetProcessingException

from logging import getLogger
from factories.asset_processor_factory import AssetProcessorFactory
from repositories.asset_repository import AssetRepository
from repositories.chunk_repository import ChunkRepository
from models.assets.asset import Asset
import asyncio
import traceback
from beanie import PydanticObjectId
from controllers.project_controller import ProjectController
from exceptions.project import ProjectNotFoundException
from enums.project import ProjectMessages
from repositories.project_repository import ProjectRepository
from pathlib import Path
from services.processing_service import FileProcessingService

logger = getLogger("uvicorn.error.asset_process_controller")

class AssetProcessController(BaseController):
    def __init__(self):
        super().__init__()
        self.asset_repository = AssetRepository()
        self.chunk_repository = ChunkRepository()
        self.project_repository = ProjectRepository()
        self.file_processing_service = FileProcessingService(self.settings)
        self.logger = getLogger(__name__)


    async def handle_process(
        self, 
        project_id: str, 
        assets_ids: list[str], 
        chunk_size: int, 
        overlap_size: int,
        embedding_dimensions: int
    ) -> dict:

        # resolve chunk size and overlap size
        chunk_size = chunk_size or self.settings.CHUNK_SIZE
        overlap_size = overlap_size or self.settings.OVERLAP_SIZE
        embedding_dimensions = embedding_dimensions or self.settings.EMBEDDING_DIMENSIONS

        # get project from db
        project = await self.project_repository.get_by_id(project_id)

        # 1. get asset from db
        assets = []
        if assets_ids:
            for asset_id in assets_ids:
                asset = await self.asset_repository.get_by_id(asset_id)
                assets.append(asset)
            
        else:
            # get all assets for the project and process the first one
            assets = await self.asset_repository.get_by_project_id(project_id)


        if not assets:
            return {
                "project_id": str(project.id),
                "assets_count": 0,
                "message": AssetMessages.PROJECT_HAS_NO_ASSETS.value,
                "skipped_count": 0,
                "succeeded_count": 0,
                "failed_count": 0,
                "total_chunks": 0,
                "assets": [],
            }
            
        # ensure to unprocess processed assets
        processed = [r for r in assets if r.processing_status == AssetProcessingStatus.PROCESSED]
        unprocessed = [r for r in assets if r.processing_status != AssetProcessingStatus.PROCESSED]

        if not unprocessed:
            return {
                "project_id": str(project.id),
                "assets_count": len(assets),
                "message": AssetMessages.ALL_ASSETS_ALREADY_PROCESSED.value,
                "skipped_count": len(processed),
                "succeeded_count": 0,
                "failed_count": 0,
                "total_chunks": 0,
                "assets": [],
            }

        chunks_count = 0       
        # process the asset in concurrent manner
        results = await asyncio.gather(
            *[self.file_processing_service.process(asset, chunk_size, overlap_size, project.vector_collection_name) for asset in unprocessed],
            return_exceptions=True
        )

        # aggregate the results
        # (asset1, chunks_count)
        # (asset2, failure)
        for unprocessed_asset, result in zip(unprocessed, results):
            if isinstance(result, Exception):
                logger.error(f"Error processing asset: {result}")
                continue

            chunks_count += result.get("chunks_count", 0)
       
        succeeded = [r for r in results if r["processing_status"] == AssetProcessingStatus.PROCESSED]
        failed = [r for r in results if r["processing_status"] == AssetProcessingStatus.FAILED]

        return {
            "project_id": str(project.id),
            "assets_count": len(assets),
            "skipped_count": len(processed),
            "processing_count": len(unprocessed),
            "succeeded_count": len(succeeded),
            "failed_count": len(failed),
            "total_chunks": chunks_count,
            "processed_assets": results,
        }



    
        

        

         

        

        
        

       

    


