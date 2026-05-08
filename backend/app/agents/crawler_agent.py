from bs4 import BeautifulSoup

from app.utils.seo_helpers import (
    append_error,
    append_warning,
    build_session,
    collect_internal_links,
    dedupe_urls,
    get_domain,
)


MAX_AUDIT_URLS = 15


async def crawl_site(state):
    provided_urls = dedupe_urls(state.get("urls", []), limit=MAX_AUDIT_URLS)
    website = state.get("website")

    audit_urls = []

    if website:
        audit_urls.append(website)

    audit_urls.extend(provided_urls)
    audit_urls = dedupe_urls(audit_urls, limit=MAX_AUDIT_URLS)

    if not website and audit_urls:
        website = audit_urls[0]
        state["website"] = website

    if not website:
        append_error(state, "crawler_agent", "No website or URLs were provided for crawling.")
        state["audit_urls"] = []
        return state

    session = build_session()
    domain = get_domain(website)

    try:
        response = session.get(website, timeout=12, allow_redirects=True)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        discovered_urls = collect_internal_links(soup, response.url, domain, max_links=MAX_AUDIT_URLS)

        audit_urls = dedupe_urls(audit_urls + discovered_urls, limit=MAX_AUDIT_URLS)
        state["audit_urls"] = audit_urls
        state["crawl_summary"] = {
            "seed_url": website,
            "discovered_internal_urls": len(discovered_urls),
            "audit_url_count": len(audit_urls),
        }

        if len(audit_urls) < 2:
            append_warning(
                state,
                "Crawler found fewer than two pages to audit. Results may be limited to the homepage.",
            )

    except Exception as exc:
        append_error(state, "crawler_agent", f"Failed to crawl the website: {exc}")
        state["audit_urls"] = dedupe_urls(audit_urls, limit=MAX_AUDIT_URLS)
        state["crawl_summary"] = {
            "seed_url": website,
            "discovered_internal_urls": 0,
            "audit_url_count": len(state["audit_urls"]),
        }

    return state
