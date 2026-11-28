from pydantic import Field

from src.schemas.collections.collection_item_read_schema import CollectionItemRead
from src.schemas.collections.collection_read_schema import CollectionRead


class CollectionWithItems(CollectionRead):
    items: list[CollectionItemRead] = Field(default_factory=list)
