from typing import List, Optional
from schemas.user import User, UserCreate
from .exceptions import NotFoundError, ConflictError

users: List[User] = []
user_id_counter = 1


def reset_users_state():
    global users, user_id_counter
    users = []
    user_id_counter = 1


def create_user(user: UserCreate) -> User:
    global user_id_counter
    # unique email constraint for simple validation
    if any(u.email == user.email for u in users):
        raise ConflictError("Email already exists")
    new_user = User(id=user_id_counter, **user.model_dump())
    users.append(new_user)
    user_id_counter += 1
    return new_user


def get_user(user_id: int) -> Optional[User]:
    for user in users:
        if user.id == user_id:
            return user
    return None


def update_user(user_id: int, user: UserCreate) -> User:
    # keep is_active status
    for idx, u in enumerate(users):
        if u.id == user_id:
            # if changing email, make sure unique
            if user.email != u.email and any(x.email == user.email for x in users):
                raise ConflictError("Email already exists")
            updated = User(id=user_id, **user.model_dump(), is_active=u.is_active)
            users[idx] = updated
            return updated
    raise NotFoundError("User not found")


def delete_user(user_id: int) -> None:
    global users
    before = len(users)
    users = [u for u in users if u.id != user_id]
    if len(users) == before:
        raise NotFoundError("User not found")


def deactivate_user(user_id: int) -> User:
    for idx, u in enumerate(users):
        if u.id == user_id:
            updated = User(id=u.id, name=u.name, email=u.email, is_active=False)
            users[idx] = updated
            return updated
    raise NotFoundError("User not found")
