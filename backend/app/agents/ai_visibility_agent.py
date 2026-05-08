from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
import os
import json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("MODEL", "gpt-4.1-mini")

async def ai_visibility_analysis(state):

    prompt = f"""
    Analyze AI search visibility weaknesses for this website.

    Website:
    {state["website"]}

    Evaluate:

    - entity clarity
    - FAQ readiness
    - structured data
    - trust signals
    - local relevance

    Return ONLY valid JSON.

    Format:

    {{
      "ai_search_visibility_weaknesses": {{
        "entity_clarity": {{
          "status": "",
          "observations": [],
          "recommendations": []
        }},
        "faq_readiness": {{
          "status": "",
          "observations": [],
          "recommendations": []
        }},
        "structured_data": {{
          "status": "",
          "observations": [],
          "recommendations": []
        }},
        "trust_signals": {{
          "status": "",
          "observations": [],
          "recommendations": []
        }},
        "local_relevance": {{
          "status": "",
          "observations": [],
          "recommendations": []
        }}
      }}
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

    state["ai_visibility"] = json.loads(
        response.choices[0].message.content
    )

    return state
