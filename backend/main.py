from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from routers import complaints

# Creates all tables in Postgres if they don't already exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AIVOA Complaint Management API")

# Allow the React frontend (running on a different port) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_origins=[
    "http://localhost:5173",
    "https://aivoa-complaint-management-cyan.vercel.app/",
],
)

app.include_router(complaints.router, prefix="/api", tags=["complaints"])


@app.get("/")
def root():
    return {"status": "AIVOA Complaint Management API is running"}