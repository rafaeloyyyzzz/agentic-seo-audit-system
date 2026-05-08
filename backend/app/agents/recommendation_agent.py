from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
import os
import json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("MODEL", "gpt-4.1-mini")

async def roadmap_agent(state):

    prompt = f"""
    Create a prioritized SEO roadmap for this business.

    Technical audit:
    {state["technical_audit"]}

    Content gaps:
    {state["content_gaps"]}

    AI visibility:
    {state["ai_visibility"]}

    Return ONLY valid JSON.

    Format:

    {{
      "immediate_fixes": [],
      "technical_fixes": [],
      "content_opportunities": [],
      "internal_linking": [],
      "next_30_days": []
    }}
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"}
    )

    state["roadmap"] = json.loads(
        response.choices[0].message.content
    )

    return state
