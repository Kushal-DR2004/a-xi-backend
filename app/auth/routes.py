from fastapi import APIRouter, Depends, HTTPException, status, Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from fastapi.responses import RedirectResponse
from dotenv import load_dotenv
import jwt
import httpx
from urllib.parse import urlencode
import os

load_dotenv()


from app.database import get_db
from .models import User
from .schemas import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    GoogleAuthRequest,
)
from app.utils import auth_utils

router = APIRouter(prefix="/auth", tags=["auth"])


GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")
FRONTEND_URI = os.getenv("FRONTEND_URI")


# Register route
@router.post("/register", response_model=TokenResponse)
async def register_user(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # Check if email exists
    result = await db.execute(select(User).filter(User.email == req.email))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )

    user = User(
        name=req.name,
        email=req.email,
        password_hash=auth_utils.hash_password(req.password),
        auth_provider="local",
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = auth_utils.create_access_token({"sub": user.email})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
async def login_user(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).filter(User.email == req.email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    if not auth_utils.verify_password(req.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )

    token = auth_utils.create_access_token({"sub": user.email})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/o-auth/login")
def login():
    print(GOOGLE_CLIENT_ID)
    print(GOOGLE_REDIRECT_URI)
    print("hiii")
    google_auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={GOOGLE_CLIENT_ID}&"
        f"redirect_uri={GOOGLE_REDIRECT_URI}&"
        f"response_type=code&"
        f"scope=email"
    )
    return RedirectResponse(google_auth_url)


@router.get("/google")
async def auth_callback(request: Request, db: AsyncSession = Depends(get_db)):
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="No code provided")

    # Exchange code for token
    token_url = "https://oauth2.googleapis.com/token"
    data = {
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient() as client:
        resp = await client.post(token_url, data=data)
        if resp.status_code != 200:
            raise HTTPException(
                status_code=400, detail=f"Google token error: {resp.text}"
            )
        tokens = resp.json()

    id_token = tokens.get("id_token")
    if not id_token:
        raise HTTPException(status_code=400, detail="No ID token returned")

    # Decode ID token
    user_info = jwt.decode(id_token, options={"verify_signature": False})
    email = user_info.get("email")
    name = user_info.get("name", "No Name")

    result = await db.execute(select(User).filter(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        user = User(name=name, email=email, password_hash="", auth_provider="google")
        db.add(user)
        await db.commit()
        await db.refresh(user)

    # Generate your own JWT for frontend
    access_token = auth_utils.create_access_token({"sub": email})
    user_data = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role.value,  # if using Enum
    }

    # Encode user data to URL-safe query parameters
    query_params = urlencode({"token": access_token, **user_data})

    # Redirect to frontend with token + user info
    return RedirectResponse(f"{FRONTEND_URI}?{query_params}")
