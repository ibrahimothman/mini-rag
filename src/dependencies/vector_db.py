from functools import lru_cache
from store.vector_db.vector_db_factory import VectorDBFactory
from store.vector_db.vectory_db_strategy import IVectorDBStrategy
from utils.config import get_settings


@lru_cache
def get_vector_db_client() -> IVectorDBStrategy:
    settings = get_settings()
    vector_db_factory = VectorDBFactory(
        url=settings.VECTOR_DB_URL,
        similarity=settings.VECTOR_DB_SIMILARITY,
    )
    client = vector_db_factory.create(provider=settings.VECTOR_DB_PROVIDER)
    return client   


