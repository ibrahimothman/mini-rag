from repositories.base_repository import BaseRepository
from models import Conversation
from exceptions.shared import NotFoundException
from exceptions.db_exception import DBException
import traceback
from logging import getLogger


class ConversationRepository(BaseRepository[Conversation]):
    def __init__(self):
        super().__init__(Conversation)
        self.logger = getLogger(__name__)

    def _get_sort_fields(self) -> dict:
        return {
            "created_at": Conversation.created_at,
            # "id": Project.id,
        }

    async def create(self, conversation: Conversation) -> Conversation:
        try:
            return await conversation.insert()
        except Exception as e:
            self.logger.error(f"Failed to create conversation: {traceback.format_exc()}")
            raise DBException(f"Failed to create conversation")

    async def get_by_id(self, id: str) -> Conversation:
        conversation = await Conversation.find_one(Conversation.id == self._to_object_id(id))
        if not conversation:
            self.logger.error(f"Conversation not found: {id}")
            raise NotFoundException(f"Conversation not found")
        return conversation

    async def update(self, id: str, updates: dict) -> None:
        conversation = await self.get_by_id(id)
        await conversation.update({
            "$set": updates
        })