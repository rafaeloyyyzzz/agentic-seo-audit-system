from dotenv import load_dotenv

load_dotenv()

import json
import os

from openai import OpenAI

from app.models.response_models import RoadmapReport
from app.utils.seo_helpers import append_error

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("MODEL", "gpt-4.1-mini")


async def roadmap_agent(state):
    empty_report = RoadmapReport().model_dump()

    prompt = f"""
    Create a prioritized SEO roadmap for this business.

    Technical audit:
    {json.dumps(state.get("technical_audit", []), ensure_ascii=False)}

    Content gaps:
    {json.dumps(state.get("content_gaps", {}), ensure_ascii=False)}

    AI visibility:
    {json.dumps(state.get("ai_visibility", {}), ensure_ascii=False)}

    Return ONLY valid JSON using this exact shape:
    {{
      "immediate_fixes": [
        {{
          "action": "",
          "why_it_matters": "",
          "priority": ""
        }}
      ],
      "technical_fixes": [],
      "content_opportunities": [],
      "internal_linking_recommendations": [],
      "next_30_days": []
    }}

    Requirements:
    - Prioritize the highest-impact actions first
    - Keep recommendations specific and implementation-ready
    - Use High, Medium, or Low for priority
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
        validated = RoadmapReport.model_validate(parsed)
        state["roadmap"] = validated.model_dump()

    except Exception as exc:
        append_error(state, "recommendation_agent", f"Failed to generate roadmap: {exc}")
        state["roadmap"] = empty_report

    return state
