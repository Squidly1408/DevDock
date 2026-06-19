from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class User(BaseModel):
    id: int
    name: str
    email: str


_store: list[User] = [
    User(id=1, name="Alice", email="alice@example.com"),
    User(id=2, name="Bob", email="bob@example.com"),
]


@router.get("/", response_model=list[User])
async def list_users():
    return _store


@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int):
    for u in _store:
        if u.id == user_id:
            return u
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="User not found")
