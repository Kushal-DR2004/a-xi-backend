from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.jobs import Job
from app.schemas.jobs import JobCreate, JobUpdate
from datetime import datetime


# Create a new job
async def create_job(db: AsyncSession, job: JobCreate) -> Job:
    db_job = Job(**job.dict())
    db.add(db_job)
    await db.commit()
    await db.refresh(db_job)  # must await
    return db_job


# Get all jobs
async def get_jobs(db: AsyncSession):
    result = await db.execute(select(Job))
    jobs = result.scalars().all()
    return jobs


# Get a single job by ID
async def get_job(db: AsyncSession, job_id: int):
    return await db.get(Job, job_id)


# Update a job
async def update_job(db: AsyncSession, job_id: int, job: JobUpdate):
    db_job = await db.get(Job, job_id)
    if not db_job:
        return None

    for key, value in job.dict(exclude_unset=True).items():
        setattr(db_job, key, value)

    # Update the updated_at timestamp
    db_job.updated_at = datetime.utcnow()

    await db.commit()
    await db.refresh(db_job)
    return db_job


# Delete a job
async def delete_job(db: AsyncSession, job_id: int):
    db_job = await db.get(Job, job_id)
    if not db_job:
        return None
    await db.delete(db_job)
    await db.commit()
    return db_job
