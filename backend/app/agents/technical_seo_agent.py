import requests
from bs4 import BeautifulSoup


async def technical_seo_analysis(state):

    urls = [state["website"]]

    results = []

    for url in urls:

        issues = []

        try:

            response = requests.get(url, timeout=10)

            soup = BeautifulSoup(response.text, "html.parser")

            # TITLE TAG
            title = soup.title.string if soup.title else ""

            if not title:
                issues.append({
                    "issue": "Missing title tag",
                    "severity": "High",
                    "recommended_fix": "Add an SEO optimized title tag."
                })

            elif len(title) < 30:
                issues.append({
                    "issue": "Title tag too short",
                    "severity": "Medium",
                    "recommended_fix": "Increase title length to 30-60 characters."
                })

            # META DESCRIPTION
            meta_desc = soup.find("meta", attrs={"name": "description"})

            if not meta_desc:
                issues.append({
                    "issue": "Missing meta description",
                    "severity": "High",
                    "recommended_fix": "Add a compelling meta description."
                })

            # H1 TAGS
            h1_tags = soup.find_all("h1")

            if len(h1_tags) == 0:
                issues.append({
                    "issue": "Missing H1 tag",
                    "severity": "High",
                    "recommended_fix": "Add a primary H1 heading."
                })

            elif len(h1_tags) > 1:
                issues.append({
                    "issue": "Multiple H1 tags",
                    "severity": "Medium",
                    "recommended_fix": "Use only one H1 per page."
                })

            # IMAGE ALT TEXT
            images = soup.find_all("img")

            missing_alt = 0

            for img in images:
                if not img.get("alt"):
                    missing_alt += 1

            if missing_alt > 0:
                issues.append({
                    "issue": f"{missing_alt} images missing alt text",
                    "severity": "Low",
                    "recommended_fix": "Add descriptive alt text to all images."
                })

            # CANONICAL
            canonical = soup.find("link", rel="canonical")

            if not canonical:
                issues.append({
                    "issue": "Missing canonical tag",
                    "severity": "Medium",
                    "recommended_fix": "Add canonical tags to avoid duplicate content issues."
                })

            # SCHEMA
            schema = soup.find_all("script", type="application/ld+json")

            if len(schema) == 0:
                issues.append({
                    "issue": "No structured data/schema detected",
                    "severity": "Medium",
                    "recommended_fix": "Add LocalBusiness and FAQ schema markup."
                })

            results.append({
                "url": url,
                "issues": issues
            })

        except Exception as e:

            results.append({
                "url": url,
                "issues": [
                    {
                        "issue": f"Failed to analyze page: {str(e)}",
                        "severity": "High",
                        "recommended_fix": "Check site accessibility."
                    }
                ]
            })

    state["technical_audit"] = results

    return state