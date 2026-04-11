from repositories.base_repository import BaseRepository
from models.message import Message
from api_schemas.shared import PaginationRequest, SortRequest, PaginatedResponse
from logging import getLogger
from beanie.operators import In
from pymongo import ASCENDING, DESCENDING
import math
from exceptions.db_exception import DBException
import traceback

class MessageRepository(BaseRepository[Message]):
    def __init__(self):
        super().__init__(Message)

    def _get_sort_fields(self) -> dict:
        return {
            "created_at": Message.created_at,
        }


    async def create_many(
        self, 
        messages: list[Message],
    ):

        if not messages:
            self.logger.error("No messages to create")
            raise DBException("No messages to create")

        batch_size = self.settings.CREATE_MESSAGE_BATCH_SIZE
        
        #  TODO: enhance this logic
        #  Try to retry if the operation fails
        #  Try to track where the operation failed so next time we can start from there
        try:
            for i in range(0, len(messages), batch_size):
                batch = messages[i:i + batch_size]
                await Message.insert_many(batch)
        except Exception as e:
            self.logger.error(f"error creating messages: {traceback.format_exc()}")
            raise DBException(f"error creating messages")

    async def get_by_conversation_id(
        self, 
        conversation_id: str,
        pagination: PaginationRequest,
        sort: SortRequest | None = None,
        filters: dict | None = None,
        ) -> PaginatedResponse:

        # 1. build the query
        query = Message.find(Message.conversation_id == self._to_object_id(conversation_id))

        # 2. apply filters
        if filters:
            conditions = []
            for key, value in filters.items():
                field = getattr(Message, key)
                if field is None:
                    self.logger.warning(f"field {key} not found in Message model, skipping filter")
                    continue
                if isinstance(value, list):
                    conditions.append(In(field, value))
                else:
                    conditions.append(field == value)
            query = query.find(*conditions)

        # 3. count total
        total = await query.count()

        # 4. apply sorting
        if sort:
            sort_field = self._resolve_sort_field(sort.sort_by)
            sort_order = ASCENDING if sort.sort_order == "asc" else DESCENDING
        else:
            sort_field = self._resolve_sort_field()
            sort_order = DESCENDING
        query = query.sort([(sort_field, sort_order)])

        # 5. apply pagination
        skip = (pagination.page - 1) * pagination.limit
        messages = await query.skip(skip).limit(pagination.limit).to_list()

        # 6. return the paginated response
        pages = math.ceil(total / pagination.limit)
        has_next = pagination.page < pages
        has_previous = pagination.page > 1
        return PaginatedResponse(
            items=messages,
            total=total,
            page=pagination.page,
            limit=pagination.limit,
            pages=pages,
            has_next=has_next,
            has_previous=has_previous,
        )

        

