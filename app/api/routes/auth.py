from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.errors import DuplicateKeyError
from bson import ObjectId

from app.api.deps import get_current_user, require_roles
from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token
from app.db.mongodb import get_database
from app.models.user import UserCreate, LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


def public_user(user: dict) -> dict:
    return {
        "id": str(user.get("_id", user.get("id"))),
        "full_name": user["full_name"],
        "email": user["email"],
        "role": user["role"],
        "is_active": user["is_active"],
        "created_at": user["created_at"],
    }


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest):
    user = await get_database().users.find_one({"email": payload.email.lower()})
    if not user or not user.get("is_active") or not verify_password(
        payload.password, user["password_hash"]
    ):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Incorrect email or password")
    token = create_access_token(str(user["_id"]), user["role"])
    return TokenResponse(
        access_token=token,
        expires_in_minutes=settings.access_token_expire_minutes,
    )


@router.get("/me")
async def me(user=Depends(get_current_user)):
    return public_user(user)


@router.post("/users", status_code=201)
async def create_user(
    payload: UserCreate,
    admin=Depends(require_roles("admin")),
):
    db = get_database()
    document = {
        "full_name": payload.full_name.strip(),
        "email": payload.email.lower(),
        "password_hash": hash_password(payload.password),
        "role": payload.role,
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
        "created_by": admin["id"],
    }
    try:
        result = await db.users.insert_one(document)
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Email already registered")
    document["_id"] = result.inserted_id
    document.pop("password_hash")
    return public_user(document)


@router.get("/users")
async def list_users(admin=Depends(require_roles("admin", "hr_manager"))):
    cursor = get_database().users.find(
        {}, {"password_hash": 0}
    ).sort("created_at", -1).limit(500)
    users = []
    async for user in cursor:
        users.append(public_user(user))
    return {"items": users, "count": len(users)}
