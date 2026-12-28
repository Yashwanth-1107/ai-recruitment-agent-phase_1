from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

JobStatus = Literal["draft", "open", "on_hold", "closed", "archived"]


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    department: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=150)
    work_mode: Literal["onsite", "hybrid", "remote", "not_specified"] = "not_specified"
    employment_type: Literal["permanent", "contract", "temporary", "internship"] = "permanent"
    experience_min_years: float | None = Field(default=None, ge=0, le=60)
    experience_max_years: float | None = Field(default=None, ge=0, le=60)
    salary_min: float | None = Field(default=None, ge=0)
    salary_max: float | None = Field(default=None, ge=0)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    description: str = Field(min_length=20, max_length=20000)
    must_have_skills: list[str] = Field(default_factory=list, max_length=50)
    good_to_have_skills: list[str] = Field(default_factory=list, max_length=50)
    notice_period: str | None = Field(default=None, max_length=100)
    openings: int = Field(default=1, ge=1, le=1000)
    status: JobStatus = "draft"


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    department: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=150)
    work_mode: Literal["onsite", "hybrid", "remote", "not_specified"] | None = None
    employment_type: Literal["permanent", "contract", "temporary", "internship"] | None = None
    experience_min_years: float | None = Field(default=None, ge=0, le=60)
    experience_max_years: float | None = Field(default=None, ge=0, le=60)
    salary_min: float | None = Field(default=None, ge=0)
    salary_max: float | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    description: str | None = Field(default=None, min_length=20, max_length=20000)
    must_have_skills: list[str] | None = Field(default=None, max_length=50)
    good_to_have_skills: list[str] | None = Field(default=None, max_length=50)
    notice_period: str | None = Field(default=None, max_length=100)
    openings: int | None = Field(default=None, ge=1, le=1000)
    status: JobStatus | None = None


class JobPublic(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    job_code: str
    title: str
    department: str | None = None
    location: str | None = None
    work_mode: str
    employment_type: str
    experience_min_years: float | None = None
    experience_max_years: float | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    currency: str
    description: str
    must_have_skills: list[str]
    good_to_have_skills: list[str]
    notice_period: str | None = None
    openings: int
    status: str
    created_by: str
    created_at: datetime
    updated_at: datetime
