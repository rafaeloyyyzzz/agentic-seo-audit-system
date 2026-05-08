import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

async def crawl_site(state):
    base_url = state["website"]

    try:
        response = requests.get(base_url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        links = []

        for a in soup.find_all("a", href=True):
            href = urljoin(base_url, a["href"])

            if base_url in href:
                links.append(href)

        state["urls"] = list(set(links[:20]))

    except Exception as e:
        state["crawl_error"] = str(e)
        state["urls"] = []

    return state