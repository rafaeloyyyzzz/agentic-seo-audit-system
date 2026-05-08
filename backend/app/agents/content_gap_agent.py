from collections import Counter
from dotenv import load_dotenv

load_dotenv()

import json
import os
import re

from openai import OpenAI

from app.models.response_models import ContentGapReport, GapItem
from app.utils.seo_helpers import append_error, append_warning

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("MODEL", "gpt-4.1-mini")

QUESTION_STARTERS = (
    "what",
    "how",
    "when",
    "why",
    "where",
    "who",
    "can",
    "should",
    "is",
    "are",
    "does",
    "do",
)

BLOG_HINT_WORDS = {
    "how",
    "why",
    "signs",
    "guide",
    "tips",
    "cost",
    "benefits",
    "problems",
    "common",
    "vs",
    "comparison",
    "when",
    "best",
    "checklist",
    "repair",
    "cleaning",
    "maintenance",
}

SERVICE_HINT_WORDS = {
    "service",
    "services",
    "repair",
    "cleaning",
    "installation",
    "inspection",
    "replacement",
    "maintenance",
    "commercial",
    "residential",
    "emergency",
}

GENERIC_PHRASES = {
    "home",
    "homepage",
    "contact us",
    "about us",
    "learn more",
    "our services",
    "why choose us",
    "service areas",
    "get started",
    "request service",
}


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", value.lower())).strip()


def slugify(value: str) -> str:
    return normalize_text(value).replace(" ", "-")


def title_and_headings(page: dict) -> list[str]:
    headings = page.get("headings", {})
    items = [page.get("title", "")]
    items.extend(headings.get("h1", []))
    items.extend(headings.get("h2", []))
    items.extend(headings.get("h3", []))
    return [item.strip() for item in items if item and item.strip()]


def primary_page_phrases(page: dict) -> list[str]:
    headings = page.get("headings", {})
    items = [page.get("title", "")]
    items.extend(headings.get("h1", []))
    return [item.strip() for item in items if item and item.strip()]


def secondary_page_phrases(page: dict) -> list[str]:
    headings = page.get("headings", {})
    items = []
    items.extend(headings.get("h2", []))
    items.extend(headings.get("h3", []))
    return [item.strip() for item in items if item and item.strip()]


def flatten_page_text(page: dict) -> str:
    return " ".join(
        [
            page.get("url", ""),
            page.get("title", ""),
            page.get("meta_description", ""),
            page.get("excerpt", ""),
            " ".join(title_and_headings(page)),
        ]
    )


def flatten_competitor_pages(competitor_data: list[dict]) -> list[dict]:
    pages = []

    for competitor in competitor_data:
        pages.extend(competitor.get("pages", []))

    return pages


def report_has_items(report: dict) -> bool:
    return any(report.get(category) for category in ContentGapReport.model_fields.keys())


def dedupe_gap_items(items: list[dict]) -> list[dict]:
    seen = set()
    unique_items = []

    for item in items:
        gap = normalize_text(item.get("gap", ""))

        if not gap or gap in seen:
            continue

        seen.add(gap)
        unique_items.append(GapItem.model_validate(item).model_dump())

    return unique_items


def merge_reports(primary: dict, fallback: dict) -> dict:
    merged = {}

    for category in ContentGapReport.model_fields.keys():
        combined = []
        combined.extend(primary.get(category, []))

        if not primary.get(category):
            combined.extend(fallback.get(category, []))

        merged[category] = dedupe_gap_items(combined)

    return ContentGapReport.model_validate(merged).model_dump()


def add_gap(report: dict, category: str, gap: str, why: str, asset: str, priority: str) -> None:
    report[category].append(
        {
            "gap": gap,
            "why_it_matters": why,
            "recommended_asset": asset,
            "priority_level": priority,
        }
    )


def phrase_present_in_client(phrase: str, client_corpus: str, client_url_text: str) -> bool:
    normalized = normalize_text(phrase)
    return normalized in client_corpus or slugify(phrase) in client_url_text


def extract_competitor_questions(competitor_pages: list[dict]) -> list[str]:
    questions = []

    for page in competitor_pages:
        for phrase in title_and_headings(page):
            normalized = normalize_text(phrase)

            if (
                "?" in phrase
                or normalized.startswith(QUESTION_STARTERS)
            ):
                questions.append(phrase.strip())

    return questions


def extract_competitor_blog_candidates(competitor_pages: list[dict]) -> list[str]:
    candidates = []

    for page in competitor_pages:
        phrases = secondary_page_phrases(page)

        if not phrases:
            phrases = title_and_headings(page)

        for phrase in phrases:
            normalized = normalize_text(phrase)
            tokens = set(normalized.split())

            if len(tokens) < 3:
                continue

            if any(word in tokens for word in BLOG_HINT_WORDS):
                candidates.append(phrase.strip())

    return candidates


def extract_competitor_service_candidates(
    competitor_pages: list[dict],
    service: str,
    client_corpus: str,
    client_url_text: str,
) -> list[str]:
    service_tokens = set(normalize_text(service).split())
    counter = Counter()
    originals = {}

    for page in competitor_pages:
        for phrase in primary_page_phrases(page):
            normalized = normalize_text(phrase)
            tokens = set(normalized.split())

            if len(tokens) < 2:
                continue

            if normalized in GENERIC_PHRASES:
                continue

            looks_service_related = (
                bool(tokens & service_tokens and tokens & SERVICE_HINT_WORDS)
                or bool(tokens & SERVICE_HINT_WORDS and len(tokens) >= 3)
            )

            if not looks_service_related:
                continue

            if phrase_present_in_client(phrase, client_corpus, client_url_text):
                continue

            counter[normalized] += 1
            originals.setdefault(normalized, phrase.strip())

    return [originals[key] for key, _ in counter.most_common(4)]


def extract_competitor_theme_candidates(
    competitor_pages: list[dict],
    client_corpus: str,
    client_url_text: str,
) -> list[str]:
    counter = Counter()
    originals = {}

    for page in competitor_pages:
        for phrase in secondary_page_phrases(page):
            normalized = normalize_text(phrase)
            tokens = normalized.split()

            if len(tokens) < 3 or normalized in GENERIC_PHRASES:
                continue

            if phrase_present_in_client(phrase, client_corpus, client_url_text):
                continue

            counter[normalized] += 1
            originals.setdefault(normalized, phrase.strip())

    return [originals[key] for key, _ in counter.most_common(5)]


def build_compact_client_summary(client_pages: list[dict]) -> list[dict]:
    return [
        {
            "url": page.get("url"),
            "title": page.get("title"),
            "h1": page.get("headings", {}).get("h1", []),
            "h2": page.get("headings", {}).get("h2", [])[:5],
            "excerpt": (page.get("excerpt") or "")[:220],
        }
        for page in client_pages[:10]
    ]


def build_compact_competitor_summary(competitor_data: list[dict]) -> list[dict]:
    summary = []

    for competitor in competitor_data[:5]:
        summary.append(
            {
                "url": competitor.get("url"),
                "pages": [
                    {
                        "url": page.get("url"),
                        "title": page.get("title"),
                        "h1": page.get("headings", {}).get("h1", []),
                        "h2": page.get("headings", {}).get("h2", [])[:5],
                        "excerpt": (page.get("excerpt") or "")[:180],
                    }
                    for page in competitor.get("pages", [])[:4]
                ],
            }
        )

    return summary


def build_heuristic_gap_report(state: dict) -> dict:
    report = ContentGapReport().model_dump()
    client_pages = state.get("page_inventory", [])
    competitor_pages = flatten_competitor_pages(state.get("competitor_data", []))
    service = state.get("service", "")
    market = state.get("market", "")

    client_corpus = normalize_text(" ".join(flatten_page_text(page) for page in client_pages))
    client_url_text = normalize_text(" ".join(page.get("url", "") for page in client_pages))

    service_candidates = extract_competitor_service_candidates(
        competitor_pages,
        service,
        client_corpus,
        client_url_text,
    )

    for phrase in service_candidates[:3]:
        add_gap(
            report,
            "missing_service_pages",
            f"Missing service coverage for {phrase}",
            "Competitors appear to cover this service angle more explicitly than the client site.",
            f"Create a dedicated page or section for {phrase} in {market}.",
            "High",
        )

    normalized_market = normalize_text(market)
    market_slug = slugify(market)

    if market and normalized_market not in client_corpus and market_slug not in client_url_text:
        add_gap(
            report,
            "missing_location_pages",
            f"No dedicated {market} location page was detected",
            "A market-specific page helps strengthen local intent and service-area relevance.",
            f"Create a dedicated {market} location page for {service}.",
            "High",
        )

    competitor_questions = extract_competitor_questions(competitor_pages)

    fallback_faqs = [
        f"How often should you schedule {service}?",
        f"What are the signs you need {service}?",
        f"How much does {service} cost in {market}?",
    ]

    faq_candidates = competitor_questions or fallback_faqs
    used_topic_phrases = set()

    for question in faq_candidates[:4]:
        if phrase_present_in_client(question, client_corpus, client_url_text):
            continue

        add_gap(
            report,
            "missing_faq_topics",
            question,
            "FAQ-style answers help capture informational search intent and support AI-generated summaries.",
            f"Add this question to a dedicated FAQ block on the core {service} page.",
            "Medium",
        )
        used_topic_phrases.add(normalize_text(question))

    competitor_blog_topics = extract_competitor_blog_candidates(competitor_pages)

    fallback_blog_topics = [
        f"Signs you need {service}",
        f"How often should you schedule {service}",
        f"The cost of {service} in {market}",
        f"Benefits of regular {service}",
    ]

    blog_candidates = competitor_blog_topics or fallback_blog_topics

    for topic in blog_candidates[:4]:
        if phrase_present_in_client(topic, client_corpus, client_url_text):
            continue

        if normalize_text(topic) in used_topic_phrases:
            continue

        add_gap(
            report,
            "missing_supporting_blog_topics",
            topic,
            "Support content helps capture earlier-stage search intent and strengthens topical coverage.",
            f"Publish a supporting article focused on {topic}.",
            "Medium",
        )
        used_topic_phrases.add(normalize_text(topic))

    for page in client_pages[:5]:
        h2_count = len(page.get("headings", {}).get("h2", []))
        excerpt_length = len((page.get("excerpt") or "").strip())
        reasons = []

        if excerpt_length < 220:
            reasons.append("limited body copy")

        if h2_count == 0:
            reasons.append("weak subheading structure")

        if reasons:
            title = page.get("title") or page.get("url") or "a key page"
            add_gap(
                report,
                "weak_or_thin_content_areas",
                f"{title} may be thin or underdeveloped",
                f"The page shows {', '.join(reasons)}, which can weaken topical depth and conversion support.",
                f"Expand {title} with richer copy, FAQs, proof points, and clearer service detail.",
                "High" if excerpt_length < 120 else "Medium",
            )

    competitor_themes = extract_competitor_theme_candidates(
        competitor_pages,
        client_corpus,
        client_url_text,
    )

    for theme in competitor_themes[:4]:
        if normalize_text(theme) in used_topic_phrases:
            continue

        add_gap(
            report,
            "competitor_content_themes",
            theme,
            "Competitors appear to cover this topic more explicitly, which may widen topical relevance gaps.",
            f"Add a section or supporting asset that addresses {theme}.",
            "Medium",
        )

    for category in report:
        report[category] = dedupe_gap_items(report[category])[:4]

    return ContentGapReport.model_validate(report).model_dump()


async def content_gap_analysis(state):
    empty_report = ContentGapReport().model_dump()
    heuristic_report = build_heuristic_gap_report(state)
    client_pages = state.get("page_inventory", [])
    competitor_data = state.get("competitor_data", [])

    if not client_pages:
        append_warning(
            state,
            "Content gap analysis is running with no client page inventory, so results may be limited.",
        )

    if not flatten_competitor_pages(competitor_data):
        append_warning(
            state,
            "Competitor coverage is sparse or unavailable, so content gap findings may rely on fallback heuristics.",
        )

    prompt = f"""
    Analyze content gaps for this business using the client site coverage and competitor page coverage.

    Client website:
    {state.get("website")}

    Target service:
    {state.get("service")}

    Target market:
    {state.get("market")}

    Client coverage summary:
    {json.dumps(build_compact_client_summary(client_pages), ensure_ascii=False)}

    Competitor coverage summary:
    {json.dumps(build_compact_competitor_summary(competitor_data), ensure_ascii=False)}

    Draft heuristic gaps:
    {json.dumps(heuristic_report, ensure_ascii=False)}

    Return ONLY valid JSON using this exact shape:
    {{
      "missing_service_pages": [
        {{
          "gap": "",
          "why_it_matters": "",
          "recommended_asset": "",
          "priority_level": ""
        }}
      ],
      "missing_location_pages": [],
      "missing_faq_topics": [],
      "missing_supporting_blog_topics": [],
      "weak_or_thin_content_areas": [],
      "competitor_content_themes": []
    }}

    Requirements:
    - Improve, deduplicate, or prune the draft heuristic gaps rather than replacing them with empty categories
    - Include meaningful gaps only
    - Focus on service, location, FAQs, blog support, thin content, and competitor themes
    - Use priority levels such as High, Medium, or Low
    - Recommended assets should be concrete page ideas, not vague suggestions
    """

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            response_format={"type": "json_object"},
        )

        parsed = json.loads(response.choices[0].message.content)
        validated = ContentGapReport.model_validate(parsed).model_dump()
        merged = merge_reports(validated, heuristic_report)

        if not report_has_items(merged) and report_has_items(heuristic_report):
            append_warning(
                state,
                "The model returned no usable content gaps, so heuristic content-gap findings were used.",
            )
            state["content_gaps"] = heuristic_report
        else:
            state["content_gaps"] = merged

    except Exception as exc:
        append_error(state, "content_gap_agent", f"Failed to generate content gaps: {exc}")

        if report_has_items(heuristic_report):
            append_warning(
                state,
                "Falling back to heuristic content-gap analysis because the model response was unavailable or invalid.",
            )
            state["content_gaps"] = heuristic_report
        else:
            state["content_gaps"] = empty_report

    return state
