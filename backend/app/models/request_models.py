from typing import List
from urllib.parse import urlparse

from pydantic import BaseModel, Field, field_validator, model_validator


def normalize_url(value: str) -> str:
    url = value.strip()

    if not url:
        raise ValueError("URL cannot be empty.")

    if not urlparse(url).scheme:
        url = f"https://{url}"

    parsed = urlparse(url)

    if not parsed.netloc:
        raise ValueError(f"Invalid URL: {value}")

    return url.rstrip("/")


class AuditRequest(BaseModel):
    website: str | None = None
    urls: List[str] = Field(default_factory=list)
    service: str
    market: str
    competitors: List[str] = Field(min_length=3, max_length=5)

    @field_validator("website")
    @classmethod
    def validate_website(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None

        return normalize_url(value)

    @field_validator("urls", "competitors", mode="before")
    @classmethod
    def validate_url_lists(cls, value):
        if value is None:
            return []

        if not isinstance(value, list):
            raise ValueError("Expected a list of URLs.")

        normalized = []

        for item in value:
            normalized_url = normalize_url(item)
            if normalized_url not in normalized:
                normalized.append(normalized_url)

        return normalized

    @field_validator("service", "market")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        cleaned = value.strip()

        if not cleaned:
            raise ValueError("This field is required.")

        return cleaned

    @model_validator(mode="after")
    def validate_target_inputs(self):
        if not self.website and not self.urls:
            raise ValueError("Provide either a website URL or a list of URLs to audit.")

        return self
