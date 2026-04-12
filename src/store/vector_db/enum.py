from enum import Enum

class VectorDBProvider(str, Enum):
    QDRANT = "qdrant"

class VectorDBSimilarity(str, Enum):
    COSINE = "cosine"
    DOT = "dot"