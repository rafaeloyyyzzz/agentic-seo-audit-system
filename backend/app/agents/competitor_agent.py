from bs4 import BeautifulSoup

from app.utils.seo_helpers import (
    append_warning,
    build_session,
    collect_internal_links,
    extract_excerpt,
    extract_headings,
    get_domain,
)


def summarize_page(session, url, domain):
    response = session.get(url, timeout=12, allow_redirects=True)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    title = soup.title.string.strip() if soup.title and soup.title.string else ""

    return {
        "url": response.url,
        "title": title,
        "headings": extract_headings(soup),
        "excerpt": extract_excerpt(soup),
        "internal_links": collect_internal_links(soup, response.url, domain, max_links=8),
    }


async def competitor_analysis(state):
    session = build_session()
    competitor_data = []

    for competitor in state["competitors"]:
        domain = get_domain(competitor)

        try:
            homepage_summary = summarize_page(session, competitor, domain)
            pages = [homepage_summary]

            for internal_url in homepage_summary["internal_links"][:3]:
                try:
                    pages.append(summarize_page(session, internal_url, domain))
                except Exception as exc:
                    append_warning(
                        state,
                        f"Competitor page could not be summarized: {internal_url} ({exc})",
                    )

            competitor_data.append(
                {
                    "url": competitor,
                    "pages": pages,
                }
            )

        except Exception as exc:
            append_warning(state, f"Competitor could not be analyzed: {competitor} ({exc})")
            competitor_data.append(
                {
                    "url": competitor,
                    "pages": [],
                    "error": str(exc),
                }
            )

    state["competitor_data"] = competitor_data
    return state
