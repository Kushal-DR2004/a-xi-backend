from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.jobs import JobCreate, JobResponse, JobUpdate
from app.services import jobs as job_service
from app.database import get_db  # AsyncSession dependency

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


@router.post("/", response_model=JobResponse)
async def create_job_endpoint(job: JobCreate, db: AsyncSession = Depends(get_db)):
    """
    Create a new job. Returns the created job with all fields including ID, status, created_at, and updated_at.
    """
    return await job_service.create_job(db, job)


@router.get("/", response_model=list[JobResponse])
async def list_jobs(db: AsyncSession = Depends(get_db)):
    """
    List all jobs.
    """
    return await job_service.get_jobs(db)


@router.get("/{job_id}", response_model=JobResponse)
async def get_job_endpoint(job_id: int, db: AsyncSession = Depends(get_db)):
    """
    Retrieve a single job by ID.
    """
    job = await job_service.get_job(db, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.patch("/{job_id}", response_model=JobResponse)
async def update_job_endpoint(
    job_id: int, job: JobUpdate, db: AsyncSession = Depends(get_db)
):
    """
    Update an existing job. Only fields provided in the request will be updated.
    """
    updated_job = await job_service.update_job(db, job_id, job)
    if not updated_job:
        raise HTTPException(status_code=404, detail="Job not found")
    return updated_job


@router.delete("/{job_id}", response_model=JobResponse)
async def delete_job_endpoint(job_id: int, db: AsyncSession = Depends(get_db)):
    """
    Delete a job by ID.
    """
    deleted_job = await job_service.delete_job(db, job_id)
    if not deleted_job:
        raise HTTPException(status_code=404, detail="Job not found")
    return deleted_job
