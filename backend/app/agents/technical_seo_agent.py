from urllib.parse import urlparse

from bs4 import BeautifulSoup

from app.utils.seo_helpers import (
    append_error,
    build_session,
    collect_internal_links,
    dedupe_urls,
    extract_excerpt,
    extract_headings,
    get_domain,
    is_same_domain,
)


def add_issue(issues, url, issue, severity, recommended_fix):
    issues.append(
        {
            "issue": issue,
            "url_affected": url,
            "severity": severity,
            "recommended_fix": recommended_fix,
        }
    )


def get_canonical_href(soup, current_url):
    canonical = soup.find("link", attrs={"rel": lambda value: value and "canonical" in value})

    if not canonical:
        return None

    return canonical.get("href") or current_url


def meta_content(soup, name):
    tag = soup.find("meta", attrs={"name": name})
    return (tag.get("content") or "").strip() if tag else ""


def find_broken_internal_links(session, links):
    broken_links = []

    for link in links[:10]:
        try:
            response = session.head(link, timeout=8, allow_redirects=True)

            if response.status_code in {403, 405}:
                response = session.get(link, timeout=8, allow_redirects=True)

            if response.status_code >= 400:
                broken_links.append(link)

        except Exception:
            broken_links.append(link)

    return broken_links


async def technical_seo_analysis(state):
    session = build_session()
    website = state.get("website")
    audit_urls = dedupe_urls(
        state.get("audit_urls")
        or state.get("urls")
        or ([website] if website else []),
        limit=15,
    )

    if not audit_urls:
        append_error(state, "technical_seo_agent", "No URLs were available for technical analysis.")
        state["technical_audit"] = []
        state["page_inventory"] = []
        return state

    base_domain = get_domain(website or audit_urls[0])
    results = []
    page_inventory = []

    for url in audit_urls:
        issues = []

        try:
            response = session.get(url, timeout=12, allow_redirects=True)
            response_time_ms = int(response.elapsed.total_seconds() * 1000)
            soup = BeautifulSoup(response.text, "html.parser")

            title = soup.title.string.strip() if soup.title and soup.title.string else ""
            description = meta_content(soup, "description")
            meta_robots = meta_content(soup, "robots").lower()
            x_robots = response.headers.get("X-Robots-Tag", "").lower()
            headings = extract_headings(soup)
            canonical = get_canonical_href(soup, response.url)
            schema_blocks = soup.find_all("script", type="application/ld+json")
            images = soup.find_all("img")
            missing_alt_count = sum(1 for image in images if not (image.get("alt") or "").strip())
            internal_links = collect_internal_links(soup, response.url, base_domain, max_links=25)
            broken_internal_links = find_broken_internal_links(session, internal_links)

            if response.status_code >= 400:
                add_issue(
                    issues,
                    url,
                    f"Page returned status code {response.status_code}",
                    "High",
                    "Fix the page response so it resolves successfully for users and crawlers.",
                )

            if not title:
                add_issue(issues, url, "Missing title tag", "High", "Add a descriptive title tag.")
            elif len(title) < 30:
                add_issue(
                    issues,
                    url,
                    "Title tag is too short",
                    "Medium",
                    "Expand the title tag to better describe the page intent.",
                )
            elif len(title) > 60:
                add_issue(
                    issues,
                    url,
                    "Title tag may be too long",
                    "Low",
                    "Trim the title tag to reduce truncation in search results.",
                )

            if not description:
                add_issue(
                    issues,
                    url,
                    "Missing meta description",
                    "High",
                    "Add a compelling meta description for the page.",
                )
            elif len(description) < 70:
                add_issue(
                    issues,
                    url,
                    "Meta description is too short",
                    "Low",
                    "Expand the description to better communicate the page value.",
                )

            if len(headings["h1"]) == 0:
                add_issue(issues, url, "Missing H1 heading", "High", "Add a single clear H1 heading.")
            elif len(headings["h1"]) > 1:
                add_issue(
                    issues,
                    url,
                    "Multiple H1 headings detected",
                    "Medium",
                    "Consolidate the page to one primary H1 heading.",
                )

            if len(headings["h2"]) == 0:
                add_issue(
                    issues,
                    url,
                    "Missing H2 subheading structure",
                    "Medium",
                    "Add H2 subheadings to organize the page content.",
                )

            if "noindex" in meta_robots or "noindex" in x_robots:
                add_issue(
                    issues,
                    url,
                    "Page appears to be marked noindex",
                    "High",
                    "Remove the noindex directive if the page should appear in search results.",
                )

            if not canonical:
                add_issue(
                    issues,
                    url,
                    "Missing canonical tag",
                    "Medium",
                    "Add a canonical tag to clarify the preferred page URL.",
                )
            elif not is_same_domain(canonical, base_domain):
                add_issue(
                    issues,
                    url,
                    "Canonical points to another domain",
                    "Medium",
                    "Review the canonical target to confirm it is intentional.",
                )

            if len(internal_links) == 0:
                add_issue(
                    issues,
                    url,
                    "No internal links found on the page",
                    "Medium",
                    "Add relevant internal links to support crawl paths and topic relationships.",
                )

            if broken_internal_links:
                add_issue(
                    issues,
                    url,
                    f"{len(broken_internal_links)} broken internal links found",
                    "High",
                    "Repair or remove broken internal links from the page.",
                )

            if missing_alt_count > 0:
                add_issue(
                    issues,
                    url,
                    f"{missing_alt_count} images are missing alt text",
                    "Low",
                    "Add descriptive alt text to important images.",
                )

            if len(schema_blocks) == 0:
                add_issue(
                    issues,
                    url,
                    "No structured data/schema detected",
                    "Medium",
                    "Add schema markup that matches the page type and business context.",
                )

            if response_time_ms > 2500:
                add_issue(
                    issues,
                    url,
                    "Slow page-speed proxy based on response time",
                    "High",
                    "Improve page performance and loading efficiency.",
                )
            elif response_time_ms > 1500:
                add_issue(
                    issues,
                    url,
                    "Moderate page-speed proxy concern",
                    "Medium",
                    "Review performance opportunities to improve response speed.",
                )

            results.append(
                {
                    "url": url,
                    "status_code": response.status_code,
                    "response_time_ms": response_time_ms,
                    "internal_link_count": len(internal_links),
                    "broken_internal_links": broken_internal_links,
                    "headings": headings,
                    "issues": issues,
                }
            )

            page_inventory.append(
                {
                    "url": url,
                    "title": title,
                    "meta_description": description,
                    "headings": headings,
                    "excerpt": extract_excerpt(soup),
                    "internal_links": internal_links[:10],
                    "schema_detected": len(schema_blocks) > 0,
                    "response_time_ms": response_time_ms,
                }
            )

        except Exception as exc:
            append_error(state, "technical_seo_agent", f"Failed to analyze {url}: {exc}")
            results.append(
                {
                    "url": url,
                    "status_code": None,
                    "response_time_ms": None,
                    "internal_link_count": 0,
                    "broken_internal_links": [],
                    "headings": {"h1": [], "h2": [], "h3": []},
                    "issues": [
                        {
                            "issue": f"Failed to analyze page: {exc}",
                            "url_affected": url,
                            "severity": "High",
                            "recommended_fix": "Check the page accessibility and try the audit again.",
                        }
                    ],
                }
            )

    state["technical_audit"] = results
    state["page_inventory"] = page_inventory
    return state
