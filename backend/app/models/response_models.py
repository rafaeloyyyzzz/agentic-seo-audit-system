from typing import Dict, List

from pydantic import BaseModel, Field


class TechnicalIssue(BaseModel):
    issue: str
    url_affected: str
    severity: str
    recommended_fix: str


class TechnicalPageAudit(BaseModel):
    url: str
    status_code: int | None = None
    response_time_ms: int | None = None
    internal_link_count: int = 0
    broken_internal_links: List[str] = Field(default_factory=list)
    headings: Dict[str, List[str]] = Field(default_factory=dict)
    issues: List[TechnicalIssue] = Field(default_factory=list)


class GapItem(BaseModel):
    gap: str
    why_it_matters: str
    recommended_asset: str
    priority_level: str


class ContentGapReport(BaseModel):
    missing_service_pages: List[GapItem] = Field(default_factory=list)
    missing_location_pages: List[GapItem] = Field(default_factory=list)
    missing_faq_topics: List[GapItem] = Field(default_factory=list)
    missing_supporting_blog_topics: List[GapItem] = Field(default_factory=list)
    weak_or_thin_content_areas: List[GapItem] = Field(default_factory=list)
    competitor_content_themes: List[GapItem] = Field(default_factory=list)


class AIVisibilitySection(BaseModel):
    status: str = "Needs review"
    weaknesses: List[str] = Field(default_factory=list)
    recommended_improvements: List[str] = Field(default_factory=list)


class AIVisibilityReport(BaseModel):
    clear_service_definitions: AIVisibilitySection = Field(default_factory=AIVisibilitySection)
    faq_style_answers: AIVisibilitySection = Field(default_factory=AIVisibilitySection)
    entity_clarity: AIVisibilitySection = Field(default_factory=AIVisibilitySection)
    local_relevance: AIVisibilitySection = Field(default_factory=AIVisibilitySection)
    author_business_trust_signals: AIVisibilitySection = Field(default_factory=AIVisibilitySection)
    structured_data_opportunities: AIVisibilitySection = Field(default_factory=AIVisibilitySection)
    content_depth: AIVisibilitySection = Field(default_factory=AIVisibilitySection)
    comparison_and_problem_solution_content: AIVisibilitySection = Field(default_factory=AIVisibilitySection)


class RoadmapItem(BaseModel):
    action: str
    why_it_matters: str
    priority: str


class RoadmapReport(BaseModel):
    immediate_fixes: List[RoadmapItem] = Field(default_factory=list)
    technical_fixes: List[RoadmapItem] = Field(default_factory=list)
    content_opportunities: List[RoadmapItem] = Field(default_factory=list)
    internal_linking_recommendations: List[RoadmapItem] = Field(default_factory=list)
    next_30_days: List[RoadmapItem] = Field(default_factory=list)


class QAReport(BaseModel):
    passed: bool = False
    validated_sections: Dict[str, bool] = Field(default_factory=dict)
    warnings: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)


class FinalAuditResponse(BaseModel):
    website: str | None = None
    urls: List[str] = Field(default_factory=list)
    audit_urls: List[str] = Field(default_factory=list)
    service: str
    market: str
    competitors: List[str] = Field(default_factory=list)
    technical_audit: List[TechnicalPageAudit] = Field(default_factory=list)
    content_gaps: ContentGapReport = Field(default_factory=ContentGapReport)
    ai_visibility: AIVisibilityReport = Field(default_factory=AIVisibilityReport)
    roadmap: RoadmapReport = Field(default_factory=RoadmapReport)
    qa: QAReport = Field(default_factory=QAReport)
    errors: List[str] = Field(default_factory=list)
