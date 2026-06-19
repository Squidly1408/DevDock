from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class Item(BaseModel):
    id: int
    name: str
    price: float


_store: list[Item] = []
_next_id = 1


@router.get("/", response_model=list[Item])
async def list_items():
    return _store


@router.post("/", response_model=Item, status_code=201)
async def create_item(item: Item):
    global _next_id
    item.id = _next_id
    _next_id += 1
    _store.append(item)
    return item
