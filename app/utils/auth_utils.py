import hashlib
from datetime import datetime, timedelta
from passlib.context import CryptContext
import jwt

SECRET_KEY = "abcdefghijkl123457698765trhbxbncbcbcnbcn"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def pre_hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()  # 64 chars < 72


def hash_password(password: str) -> str:
    safe_password = pre_hash_password(password)
    return pwd_context.hash(safe_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    safe_password = pre_hash_password(plain_password)
    return pwd_context.verify(safe_password, hashed_password)


def create_access_token(
    data: dict, expires_delta: int = ACCESS_TOKEN_EXPIRE_MINUTES
) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=expires_delta)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
