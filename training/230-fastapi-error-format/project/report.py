from fastapi import APIRouter, Depends, Response

from auth import get_admin
from errors import ShopError
from jobs import add_job, find_job
from models import Job

router = APIRouter(tags=["작업"], dependencies=[Depends(get_admin)])


@router.post("/reports", status_code=202)
def start_report(response: Response) -> Job:
    job = add_job("report")
    response.headers["Location"] = f"/jobs/{job['id']}"
    return job


@router.get("/jobs/{job_id}")
def read_job(job_id: int) -> Job:
    job = find_job(job_id)
    if not job:
        raise ShopError(404, "NO_JOB", f"{job_id}번 작업은 없어요")
    return job
