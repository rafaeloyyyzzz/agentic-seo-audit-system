from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
import os
import json

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("MODEL", "gpt-4.1-mini")

async def content_gap_analysis(state):

    prompt = f"""
    Analyze content gaps for this business.

    Client site:
    {state["website"]}

    Competitor data:
    {state["competitor_data"]}

    Find:
    - missing services
    - missing location pages
    - missing FAQs
    - missing blog topics

    Return ONLY valid JSON.

    Format:

    {{
      "missing_services": [],
      "missing_location_pages": [],
      "missing_faqs": [],
      "missing_blog_topics": []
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

    state["content_gaps"] = json.loads(
        response.choices[0].message.content
    )

    return state
