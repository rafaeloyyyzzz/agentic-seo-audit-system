from typing import Iterable, List
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def build_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(DEFAULT_HEADERS)
    return session


def normalize_url(url: str) -> str:
    cleaned = url.strip()

    if not cleaned:
        return cleaned

    if not urlparse(cleaned).scheme:
        cleaned = f"https://{cleaned}"

    return cleaned.rstrip("/")


def dedupe_urls(urls: Iterable[str], limit: int | None = None) -> List[str]:
    seen = set()
    ordered = []

    for url in urls:
        normalized = normalize_url(url)

        if not normalized or normalized in seen:
            continue

        seen.add(normalized)
        ordered.append(normalized)

        if limit and len(ordered) >= limit:
            break

    return ordered


def get_domain(url: str) -> str:
    try:
        return urlparse(url).netloc.lower()
    except ValueError:
        return ""


def is_same_domain(url: str, domain: str) -> bool:
    return get_domain(url) == domain.lower()


def collect_internal_links(
    soup: BeautifulSoup,
    current_url: str,
    domain: str,
    max_links: int = 20,
) -> List[str]:
    links = []

    for anchor in soup.find_all("a", href=True):
        href = anchor.get("href", "").strip()

        if (
            not href
            or href.startswith("#")
            or href.startswith("mailto:")
            or href.startswith("tel:")
            or href.startswith("javascript:")
            or href.startswith("data:")
        ):
            continue

        try:
            absolute = urljoin(current_url, href)
        except ValueError:
            continue

        if is_same_domain(absolute, domain):
            links.append(absolute)

    return dedupe_urls(links, limit=max_links)


def extract_headings(soup: BeautifulSoup) -> dict[str, list[str]]:
    return {
        "h1": [tag.get_text(" ", strip=True) for tag in soup.find_all("h1")[:5]],
        "h2": [tag.get_text(" ", strip=True) for tag in soup.find_all("h2")[:10]],
        "h3": [tag.get_text(" ", strip=True) for tag in soup.find_all("h3")[:10]],
    }


def extract_excerpt(soup: BeautifulSoup, limit: int = 400) -> str:
    paragraphs = [
        paragraph.get_text(" ", strip=True)
        for paragraph in soup.find_all("p")
        if paragraph.get_text(" ", strip=True)
    ]
    joined = " ".join(paragraphs)
    return joined[:limit]


def append_error(state: dict, agent: str, message: str) -> None:
    state.setdefault("errors", [])
    state["errors"].append(f"{agent}: {message}")


def append_warning(state: dict, message: str) -> None:
    state.setdefault("warnings", [])
    state["warnings"].append(message)
