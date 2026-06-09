from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.utils.helpers import create_access_token

router = APIRouter()

# Credentials are hardcoded for this project (no user DB table).
# Replace with DB lookup + bcrypt if multi-user support is needed.
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin"


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest):
    if body.username == ADMIN_USERNAME and body.password == ADMIN_PASSWORD:
        token = create_access_token({"sub": body.username})
        return TokenResponse(access_token=token)
    raise HTTPException(status_code=401, detail="Invalid credentials")


@router.post("/logout")
async def logout():
    # JWT is stateless — client discards the token
    return {"message": "Logged out successfully"}
