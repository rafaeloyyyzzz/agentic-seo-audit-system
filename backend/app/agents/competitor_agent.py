import requests
from bs4 import BeautifulSoup

async def competitor_analysis(state):

    competitor_data = []

    for competitor in state["competitors"]:

        try:
            r = requests.get(competitor)
            soup = BeautifulSoup(r.text, "html.parser")

            headings = []

            for h in soup.find_all(["h1", "h2", "h3"]):
                headings.append(h.get_text(strip=True))

            competitor_data.append({
                "url": competitor,
                "headings": headings[:50]
            })

        except Exception as e:
            competitor_data.append({
                "url": competitor,
                "error": str(e)
            })

    state["competitor_data"] = competitor_data

    return state