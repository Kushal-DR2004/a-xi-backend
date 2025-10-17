from sqlalchemy import text
from fastapi import FastAPI
from app.database import engine, Base
from app.auth import routes as auth_routes
from app.routers import jobs
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="FastAPI Async App")

origins = [
    "http://localhost:5173",
]

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(jobs.router)


@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(
            Base.metadata.create_all
        )  # creates new tables with updated fields
