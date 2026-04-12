from beanie import PydanticObjectId
import uuid


def object_id_to_uuid(object_id: PydanticObjectId) -> str:
    return str(uuid.UUID(bytes=object_id.binary + b'\x00' * 4))
