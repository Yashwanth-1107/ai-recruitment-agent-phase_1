from datetime import datetime, timezone
import re
from uuid import uuid4
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import DESCENDING

from app.api.deps import get_current_user, require_roles
from app.db.mongodb import get_database
from app.models.job import JobCreate, JobStatus, JobUpdate

router = APIRouter(prefix="/jobs", tags=["Jobs"])

NON_NULLABLE_JOB_FIELDS = {
    "title",
    "work_mode",
    "employment_type",
    "currency",
    "description",
    "must_have_skills",
    "good_to_have_skills",
    "openings",
    "status",
}


def serialize_job(job: dict) -> dict:
    job["id"] = str(job.pop("_id"))
    return job


@router.post("", status_code=201)
async def create_job(payload: JobCreate, user=Depends(get_current_user)):
    if (payload.experience_min_years is not None and
        payload.experience_max_years is not None and
        payload.experience_min_years > payload.experience_max_years):
        raise HTTPException(422, "Minimum experience cannot exceed maximum experience")
    if (payload.salary_min is not None and payload.salary_max is not None
            and payload.salary_min > payload.salary_max):
        raise HTTPException(422, "Minimum salary cannot exceed maximum salary")

    now = datetime.now(timezone.utc)
    doc = payload.model_dump()
    doc.update({
        "job_code": f"JOB-{uuid4().hex[:8].upper()}",
        "created_by": user["id"],
        "created_at": now,
        "updated_at": now,
    })
    result = await get_database().jobs.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize_job(doc)


@router.get("")
async def list_jobs(
    status_filter: JobStatus | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None, max_length=100),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    user=Depends(get_current_user),
):
    query = {}
    if status_filter:
        query["status"] = status_filter
    if search:
        search_term = search.strip()
        if search_term:
            escaped_search = re.escape(search_term)
            query["$or"] = [
                {"title": {"$regex": escaped_search, "$options": "i"}},
                {"job_code": {"$regex": escaped_search, "$options": "i"}},
                {"location": {"$regex": escaped_search, "$options": "i"}},
            ]
    db = get_database()
    total = await db.jobs.count_documents(query)
    cursor = db.jobs.find(query).sort("created_at", DESCENDING).skip(
        (page - 1) * page_size
    ).limit(page_size)
    items = [serialize_job(job) async for job in cursor]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/{job_id}")
async def get_job(job_id: str, user=Depends(get_current_user)):
    if not ObjectId.is_valid(job_id):
        raise HTTPException(400, "Invalid job ID")
    job = await get_database().jobs.find_one({"_id": ObjectId(job_id)})
    if not job:
        raise HTTPException(404, "Job not found")
    return serialize_job(job)


@router.patch("/{job_id}")
async def update_job(
    job_id: str,
    payload: JobUpdate,
    user=Depends(require_roles("admin", "hr_manager")),
):
    if not ObjectId.is_valid(job_id):
        raise HTTPException(400, "Invalid job ID")
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(400, "No fields supplied for update")
    null_required = sorted(
        field for field in NON_NULLABLE_JOB_FIELDS if field in changes and changes[field] is None
    )
    if null_required:
        raise HTTPException(
            422,
            f"Fields cannot be null: {', '.join(null_required)}",
        )
    current = await get_database().jobs.find_one({"_id": ObjectId(job_id)})
    if not current:
        raise HTTPException(404, "Job not found")

    min_exp = changes.get("experience_min_years", current.get("experience_min_years"))
    max_exp = changes.get("experience_max_years", current.get("experience_max_years"))
    min_sal = changes.get("salary_min", current.get("salary_min"))
    max_sal = changes.get("salary_max", current.get("salary_max"))
    if min_exp is not None and max_exp is not None and min_exp > max_exp:
        raise HTTPException(422, "Minimum experience cannot exceed maximum experience")
    if min_sal is not None and max_sal is not None and min_sal > max_sal:
        raise HTTPException(422, "Minimum salary cannot exceed maximum salary")

    changes["updated_at"] = datetime.now(timezone.utc)
    await get_database().jobs.update_one(
        {"_id": ObjectId(job_id)}, {"$set": changes}
    )
    updated = await get_database().jobs.find_one({"_id": ObjectId(job_id)})
    return serialize_job(updated)


@router.post("/{job_id}/archive")
async def archive_job(
    job_id: str,
    user=Depends(require_roles("admin", "hr_manager")),
):
    if not ObjectId.is_valid(job_id):
        raise HTTPException(400, "Invalid job ID")
    result = await get_database().jobs.update_one(
        {"_id": ObjectId(job_id)},
        {"$set": {"status": "archived", "updated_at": datetime.now(timezone.utc)}},
    )
    if result.matched_count == 0:
        raise HTTPException(404, "Job not found")
    return {"message": "Job archived"}
