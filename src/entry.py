import asgi
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from workers import WorkerEntrypoint

app = FastAPI(
    title="Job Tracker API",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

VALID_STATUSES = {"Applied", "Interview", "Offer", "Rejected"}


class JobCreate(BaseModel):
    company: str = Field(min_length=1, max_length=120)
    position: str = Field(min_length=1, max_length=160)
    status: str = "Applied"
    date_applied: str = ""
    notes: str = ""


class JobStatusUpdate(BaseModel):
    status: str


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        return await asgi.fetch(app, request, self.env)


def get_db(request: Request):
    return request.scope["env"].DB


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "job-tracker"}


@app.get("/api/jobs")
async def get_jobs(request: Request):
    try:
        db = get_db(request)

        result = await db.prepare(
            """
            SELECT id, company, position, status, date_applied, notes, created_at
            FROM jobs
            ORDER BY id DESC
            """
        ).run()

        return {
            "jobs": result.results.to_py()
        }

    except Exception as e:
        return {
            "error": str(e),
            "type": type(e).__name__
        }


@app.post("/api/jobs", status_code=201)
async def create_job(job: JobCreate, request: Request):
    company = job.company.strip()
    position = job.position.strip()
    status = job.status.strip()
    date_applied = job.date_applied.strip()
    notes = job.notes.strip()

    if not company or not position:
        raise HTTPException(
            status_code=400,
            detail="Company and position are required."
        )

    if status not in VALID_STATUSES:
        raise HTTPException(
            status_code=400,
            detail="Invalid job status."
        )

    db = get_db(request)

    result = await db.prepare(
        """
        INSERT INTO jobs (company, position, status, date_applied, notes)
        VALUES (?1, ?2, ?3, ?4, ?5)
        """
    ).bind(
        company,
        position,
        status,
        date_applied,
        notes
    ).run()

    meta = result.meta.to_py()

    return {
        "message": "Job application added.",
        "id": meta.get("last_row_id"),
    }


@app.patch("/api/jobs/{job_id}/status")
async def update_job_status(
    job_id: int,
    update: JobStatusUpdate,
    request: Request
):
    status = update.status.strip()

    if status not in VALID_STATUSES:
        raise HTTPException(
            status_code=400,
            detail="Invalid job status."
        )

    db = get_db(request)

    result = await db.prepare(
        "UPDATE jobs SET status = ?1 WHERE id = ?2"
    ).bind(status, job_id).run()

    meta = result.meta.to_py()

    if meta.get("changes", 0) == 0:
        raise HTTPException(
            status_code=404,
            detail="Job application not found."
        )

    return {"message": "Status updated."}


@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: int, request: Request):
    db = get_db(request)

    result = await db.prepare(
        "DELETE FROM jobs WHERE id = ?1"
    ).bind(job_id).run()

    meta = result.meta.to_py()

    if meta.get("changes", 0) == 0:
        raise HTTPException(
            status_code=404,
            detail="Job application not found."
        )

    return {"message": "Job application deleted."}