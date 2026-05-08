from dotenv import load_dotenv

load_dotenv()

import json
import os

from openai import OpenAI

from app.models.response_models import AIVisibilityReport
from app.utils.seo_helpers import append_error

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("MODEL", "gpt-4.1-mini")


async def ai_visibility_analysis(state):
    empty_report = AIVisibilityReport().model_dump()

    prompt = f"""
    Analyze AI search and LLM visibility for this business.

    Website:
    {state.get("website")}

    Target service:
    {state.get("service")}

    Target market:
    {state.get("market")}

    Client page inventory:
    {json.dumps(state.get("page_inventory", []), ensure_ascii=False)}

    Technical audit:
    {json.dumps(state.get("technical_audit", []), ensure_ascii=False)}

    Return ONLY valid JSON using this exact shape:
    {{
      "clear_service_definitions": {{
        "status": "",
        "weaknesses": [],
        "recommended_improvements": []
      }},
      "faq_style_answers": {{
        "status": "",
        "weaknesses": [],
        "recommended_improvements": []
      }},
      "entity_clarity": {{
        "status": "",
        "weaknesses": [],
        "recommended_improvements": []
      }},
      "local_relevance": {{
        "status": "",
        "weaknesses": [],
        "recommended_improvements": []
      }},
      "author_business_trust_signals": {{
        "status": "",
        "weaknesses": [],
        "recommended_improvements": []
      }},
      "structured_data_opportunities": {{
        "status": "",
        "weaknesses": [],
        "recommended_improvements": []
      }},
      "content_depth": {{
        "status": "",
        "weaknesses": [],
        "recommended_improvements": []
      }},
      "comparison_and_problem_solution_content": {{
        "status": "",
        "weaknesses": [],
        "recommended_improvements": []
      }}
    }}

    Requirements:
    - Evaluate each section with a concise status
    - Weaknesses should explain what is limiting AI visibility today
    - Recommended improvements should be practical next actions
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
        validated = AIVisibilityReport.model_validate(parsed)
        state["ai_visibility"] = validated.model_dump()

    except Exception as exc:
        append_error(state, "ai_visibility_agent", f"Failed to generate AI visibility analysis: {exc}")
        state["ai_visibility"] = empty_report

    return state
