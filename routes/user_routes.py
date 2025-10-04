from fastapi import APIRouter, HTTPException
from schemas.user import User, UserCreate
from services.user_service import users, create_user, get_user, update_user, delete_user, deactivate_user
from services.exceptions import NotFoundError, ConflictError

router = APIRouter()

@router.post("/", response_model=User, status_code=201)
def create(user: UserCreate):
    return create_user(user)

@router.get("/{user_id}", response_model=User)
def read(user_id: int):
    user = get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.get("/", response_model=list[User])
def list():
    return users

@router.put("/{user_id}", response_model=User)
def update(user_id: int, user: UserCreate):
    try:
        return update_user(user_id, user)
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/{user_id}", status_code=204)
def delete(user_id: int):
    try:
        delete_user(user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/{user_id}/deactivate", response_model=User)
def deactivate(user_id: int):
    try:
        return deactivate_user(user_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
