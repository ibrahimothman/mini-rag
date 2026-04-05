from .base_controller import BaseController
from models.chunk import Chunk
from exceptions.asset_exception import AssetProcessingException
from enums.asset_enum import AssetMessages, AssetStatus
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

logger = getLogger("uvicorn.error.asset_process_controller")

class AssetProcessController(BaseController):
    def __init__(self):
        super().__init__()
        self.asset_repository = AssetRepository()
        self.chunk_repository = ChunkRepository()
        self.project_repository = ProjectRepository()

    async def handle_process(
        self, 
        project_id: str, 
        asset_id: str, 
        chunk_size: int, 
        overlap_size: int
    ) -> dict:

        # resolve chunk size and overlap size
        chunk_size = chunk_size or 100
        overlap_size = overlap_size or 20

        # get project from db
        project = await self.project_repository.get_by_id(project_id)

        # 1. get asset from db
        if asset_id:
            asset = await self.asset_repository.get_by_id(asset_id)
            assets = [asset]
            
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
        processed = [r for r in assets if r.status == AssetStatus.PROCESSED]
        unprocessed = [r for r in assets if r.status != AssetStatus.PROCESSED]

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
            *[self._process_single_asset(project.id, asset, chunk_size, overlap_size) for asset in unprocessed],
            return_exceptions=True
        )

        # aggregate the results
        # (asset1, chunks_count)
        # (asset2, failure)
        for asset, result in zip(assets, results):
            if isinstance(result, Exception):
                logger.error(f"Error processing asset: {result}")
                continue

            chunks_count += result["chunks_count"]
       
        succeeded = [r for r in results if r["status"] == AssetStatus.PROCESSED]
        failed = [r for r in results if r["status"] == AssetStatus.PROCESSING_FAILED]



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


    async def _process_single_asset(
        self, 
        project_id: PydanticObjectId, 
        asset: Asset, 
        chunk_size: int, 
        overlap_size: int
    ) -> list:


        # 1. check if the asset exists in the storage
        if not Path(asset.path).exists():
            logger.error(f"Asset not found in the storage: {asset.path}")
            await self.asset_repository.update_status(asset.id, AssetStatus.PROCESSING_FAILED)
            return {
                "asset_id": str(asset.id),
                "name": asset.name,
                "status": AssetStatus.PROCESSING_FAILED,
                "chunks_count": 0,
                "error": AssetMessages.ASSET_NOT_FOUND_IN_STORAGE.value,
            }
            
        # 2. process the asset
        asset_processor = AssetProcessorFactory.get_processor(asset)
        try:
            raw_chunks = asset_processor.process(asset, chunk_size, overlap_size)
        except Exception as e:
            logger.error(f"Error processing asset: {e}")
            await self.asset_repository.update_status(asset.id, AssetStatus.PROCESSING_FAILED)
            return {
                "asset_id": str(asset.id),
                "name": asset.name,
                "status": AssetStatus.PROCESSING_FAILED,
                "chunks_count": 0,
                "error": str(e),
            }

        # 3. store chunks in the database
        chunks = [
            Chunk(
                content=chunk.page_content,
                metadata=chunk.metadata,
                order=index,
                asset_id=asset.id,
                project_id=project_id
            ) for index, chunk in enumerate(raw_chunks)
        ] 

        try:
            await self.chunk_repository.create_many(chunks)
            await self.asset_repository.update_status(asset.id, AssetStatus.PROCESSED)
            return {
                "asset_id": str(asset.id),
                "name": asset.name,
                "status": AssetStatus.PROCESSED,
                "chunks_count": len(raw_chunks),
            }
        except Exception as e:
            logger.error(f"Error creating chunks: {e}")
            # delete all the asset's chunks
            await self.chunk_repository.delete_by_asset_id(asset.id)
            await self.asset_repository.update_status(asset.id, AssetStatus.PROCESSED)
            return {
                "asset_id": str(asset.id),
                "name": asset.name,
                "status": AssetStatus.PROCESSING_FAILED,
                "chunks_count": 0,
                "error": str(e),
            }

        

        

         

        

        
        

       

    


