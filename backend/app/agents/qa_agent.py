from pydantic import ValidationError

from app.models.response_models import (
    AIVisibilityReport,
    ContentGapReport,
    QAReport,
    RoadmapReport,
    TechnicalPageAudit,
)


async def qa_agent(state):
    validation_errors = []
    validated_sections = {}
    warnings = list(dict.fromkeys(state.get("warnings", [])))
    content_gap_report = state.get("content_gaps", {})

    try:
        [TechnicalPageAudit.model_validate(item) for item in state.get("technical_audit", [])]
        validated_sections["technical_audit"] = True
    except ValidationError as exc:
        validated_sections["technical_audit"] = False
        validation_errors.append(f"technical_audit: {exc}")

    try:
        ContentGapReport.model_validate(state.get("content_gaps", {}))
        validated_sections["content_gaps"] = True
    except ValidationError as exc:
        validated_sections["content_gaps"] = False
        validation_errors.append(f"content_gaps: {exc}")

    if validated_sections.get("content_gaps") and not any(content_gap_report.get(key) for key in content_gap_report):
        warnings.append(
            "Content gap analysis returned no findings. Review competitor coverage and model fallback warnings.",
        )

    try:
        AIVisibilityReport.model_validate(state.get("ai_visibility", {}))
        validated_sections["ai_visibility"] = True
    except ValidationError as exc:
        validated_sections["ai_visibility"] = False
        validation_errors.append(f"ai_visibility: {exc}")

    try:
        RoadmapReport.model_validate(state.get("roadmap", {}))
        validated_sections["roadmap"] = True
    except ValidationError as exc:
        validated_sections["roadmap"] = False
        validation_errors.append(f"roadmap: {exc}")

    if len(state.get("audit_urls", [])) == 0:
        validation_errors.append("No audit URLs were available in the final workflow state.")
    elif len(state.get("audit_urls", [])) < 3:
        warnings.append("Fewer than three URLs were audited, so coverage may be limited.")

    combined_errors = list(dict.fromkeys(state.get("errors", []) + validation_errors))
    state["errors"] = combined_errors
    state["qa"] = QAReport(
        passed=all(validated_sections.values()) and not combined_errors,
        validated_sections=validated_sections,
        warnings=warnings,
        errors=combined_errors,
    ).model_dump()

    return state
