from pydantic import BaseModel, Field, HttpUrl
from typing import Literal


class Brief(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    product_url: HttpUrl | None = None
    category: str = Field(default="Khác", max_length=100)
    audience: str = Field(min_length=2, max_length=300)
    objective: str = Field(default="Nhận thức thương hiệu", max_length=300)
    platforms: list[str] = Field(default_factory=lambda: ["TikTok"])
    duration_seconds: int = Field(default=15, ge=6, le=60)
    language: str = Field(default="vi", min_length=2, max_length=10)
    usp: list[str] = Field(default_factory=list)
    proof_points: list[str] = Field(default_factory=list)
    competitor_urls: list[HttpUrl] = Field(default_factory=list)
    brand_voice: str = Field(default="ngắn gọn, trực tiếp")
    disallowed_claims: list[str] = Field(default_factory=list)


class ProjectStatus(BaseModel):
    status: Literal["pending_review", "approved", "rendered", "rejected"]
