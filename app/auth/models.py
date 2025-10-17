from sqlalchemy import Column, Integer, String, Enum
from app.database import Base
import enum


class UserRole(enum.Enum):
    ADMIN = "Admin"
    CANDIDATE = "Candidate"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=True)
    auth_provider = Column(String, default="local")
    role = Column(Enum(UserRole), default=UserRole.ADMIN, nullable=False)
