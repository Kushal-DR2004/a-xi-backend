from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum


# Keep your existing JobStatus enum
class JobStatus(str, Enum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    ARCHIVED = "ARCHIVED"


class JobCreate(BaseModel):
    title: str
    department: str
    description: str
    skills: List[str]
    experience: str
    status: Optional[JobStatus] = JobStatus.DRAFT  # default to DRAFT


class JobUpdate(BaseModel):
    title: Optional[str]
    department: Optional[str]
    description: Optional[str]
    skills: Optional[List[str]]
    experience: Optional[str]
    status: Optional[JobStatus]


class JobResponse(BaseModel):
    id: int
    title: str
    department: str
    description: str
    skills: List[str]
    experience: str
    status: JobStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
