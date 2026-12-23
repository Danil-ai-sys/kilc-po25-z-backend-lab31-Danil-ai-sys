from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Notification, RefreshToken, User
from app.schemas import NotificationOut, PasswordIn, ProfilePatch, RoleIn, UserIn, UserOut
from app.security import AdminUser, CurrentUser, check_password, get_current_user, hash_password
from app.tasks import make_thumbnail, small_path

router = APIRouter(tags=["users"])

# The first bytes of a file say what it really is. The name and content_type are only what the client says.
KINDS = {b"\x89PNG\r\n\x1a\n": ".png", b"\xff\xd8\xff": ".jpg"}


def avatar_dir() -> Path:
    folder = Path(settings.upload_dir) / "avatars"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


@router.post("/users", status_code=201, response_model=UserOut)
def register(body: UserIn, db: Session = Depends(get_db)):
    user = User(
        name=body.name,
        password_hash=hash_password(body.password),
        display_name=body.display_name or body.name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/users/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.get("/users/me/notifications", response_model=list[NotificationOut])
def my_notifications(user: CurrentUser, db: Session = Depends(get_db)):
    stmt = select(Notification).where(Notification.user_id == user.id).order_by(Notification.id.desc())
    return db.scalars(stmt).all()


@router.patch("/users/me", response_model=UserOut)
def change_me(payload: ProfilePatch, user: CurrentUser, db: Session = Depends(get_db)):
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


@router.post("/users/me/password", status_code=204)
def change_password(payload: PasswordIn, user: CurrentUser, db: Session = Depends(get_db)) -> None:
    if not check_password(payload.old_password, user.password_hash):
        raise HTTPException(403, "Old password is wrong")
    user.password_hash = hash_password(payload.new_password)
    # Every device logged in with the old password must log in again.
    db.execute(delete(RefreshToken).where(RefreshToken.user_id == user.id))
    db.commit()


@router.post("/users/me/avatar", response_model=UserOut)
def upload_avatar(file: UploadFile, user: CurrentUser, tasks: BackgroundTasks, db: Session = Depends(get_db)):
    data = file.file.read(settings.avatar_max_bytes + 1)      # one byte more than allowed is enough to know
    if len(data) > settings.avatar_max_bytes:
        raise HTTPException(413, f"File is larger than {settings.avatar_max_bytes} bytes")
    ext = next((ext for start, ext in KINDS.items() if data.startswith(start)), None)
    if ext is None:
        raise HTTPException(415, "Only PNG or JPEG images")

    name = uuid4().hex + ext                 # our name, never the client's file.filename
    (avatar_dir() / name).write_bytes(data)
    if user.avatar:
        (avatar_dir() / user.avatar).unlink(missing_ok=True)
        small_path(avatar_dir() / user.avatar).unlink(missing_ok=True)
    user.avatar = name
    tasks.add_task(make_thumbnail, avatar_dir() / name)     # runs after the answer is sent
    db.commit()
    db.refresh(user)
    return user


@router.get("/users/{user_id}/avatar")
def get_avatar(
    user_id: int,
    viewer: CurrentUser,
    size: Literal["full", "small"] = "full",
    db: Session = Depends(get_db),
):
    owner = db.get(User, user_id)
    if owner is None or not owner.avatar:
        raise HTTPException(404, "No avatar")
    path = avatar_dir() / owner.avatar
    if size == "small" and small_path(path).exists():      # not made yet: give the full one
        path = small_path(path)
    return FileResponse(path)


@router.get("/users", response_model=list[UserOut])
def list_users(admin: AdminUser, db: Session = Depends(get_db)):
    return db.scalars(select(User).order_by(User.id)).all()


@router.patch("/users/{user_id}/role", response_model=UserOut)
def set_role(user_id: int, payload: RoleIn, admin: AdminUser, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, f"User {user_id} not found")
    user.role = payload.role
    db.commit()
    db.refresh(user)
    return user
