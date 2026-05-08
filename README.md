# Agentic SEO Audit

An AI-powered SEO auditing platform that analyzes a website or a supplied URL list, compares it against competitors, evaluates AI search visibility, and returns a prioritized SEO action plan.

The project is built with Python, FastAPI, React, and OpenAI as a multi-step agentic workflow.

## What It Accepts

The system accepts:

- A website URL or a list of URLs
- A target service or category
- A target market or location
- 3 to 5 competitor URLs

Example input:

- Website: `https://example.com`
- Service: `dryer vent cleaning`
- Market: `Houston, TX`
- Competitors:
  - `https://competitor1.com`
  - `https://competitor2.com`
  - `https://competitor3.com`

## What It Produces

### Technical SEO Audit

The audit checks and reports on:

- Page titles
- Meta descriptions
- H1 structure
- H2 structure
- Canonical tags
- Indexability basics
- Internal links
- Broken internal links
- Image alt text
- Schema and structured data detection
- Page-speed proxy using response time

Each issue includes:

- Issue
- URL affected
- Severity
- Recommended fix

### Content Gap Analysis

The system compares the client site with competitor coverage and identifies:

- Missing service pages
- Missing location pages
- Missing FAQ topics
- Missing supporting blog topics
- Weak or thin content areas
- Competitor content themes the client does not cover

Each gap includes:

- Gap
- Why it matters
- Recommended page or content asset
- Priority level

### AI Search / LLM Visibility Analysis

The system evaluates:

- Clear service definitions
- FAQ-style answers
- Entity clarity
- Local relevance
- Author and business trust signals
- Structured data opportunities
- Content depth
- Comparison and problem-solution opportunities

### Action Plan

The system returns a prioritized roadmap with:

- Immediate fixes
- Technical fixes
- Content opportunities
- Internal linking recommendations
- Suggested next 30 days of work

## Why This Workflow

This project uses a plain Python multi-agent workflow orchestrated in FastAPI instead of a heavier orchestration framework.

Why this choice:

- It keeps each agent easy to inspect and debug
- It makes agent responsibilities explicit
- It reduces framework overhead for an early internal tool
- It still preserves the required agentic structure with clear step-by-step state passing

OpenAI is used for the reasoning-heavy agents:

- `content_gap_agent`
- `ai_visibility_agent`
- `recommendation_agent`

Deterministic Python agents handle:

- Crawling
- Technical SEO checks
- Competitor page collection
- Validation and QA

## Agentic Workflow

The backend runs a multi-step workflow with clear module ownership:

1. `crawler_agent`
   Collects the homepage and internal URLs or uses a provided URL list.
2. `technical_seo_agent`
   Audits each page for technical SEO issues and builds a page inventory.
3. `competitor_agent`
   Collects competitor page summaries for comparison.
4. `content_gap_agent`
   Uses the client inventory and competitor coverage to identify structured gaps.
5. `ai_visibility_agent`
   Evaluates AI-search and LLM-readiness signals.
6. `recommendation_agent`
   Produces the prioritized roadmap.
7. `qa_agent`
   Validates the final response shape and reports warnings and errors.

For the written architecture explanation, see [architecture/architecture.md](architecture/architecture.md).

## Tech Stack

### Backend

- Python
- FastAPI
- OpenAI API
- BeautifulSoup
- Requests
- Pydantic

### Frontend

- React
- Vite
- Tailwind CSS
- Axios

## How to Run Locally

Run the backend and frontend in separate terminals.

### Prerequisites

Install these first:

- Python 3.10+
- Node.js 18+ and npm
- An OpenAI API key

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/seo-agent-system.git
cd seo-agent-system
```

### 2. Set up the backend

```bash
cd backend
python -m venv venv
```

Activate the virtual environment:

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create `backend/.env` or copy from `backend/.env.example`.

Example:

```env
OPENAI_API_KEY=your_openai_api_key
MODEL=gpt-4.1-mini
```

`MODEL` is optional. If omitted, the backend defaults to `gpt-4.1-mini`.

### 4. Run the backend

```bash
uvicorn app.main:app --reload
```

Backend URLs:

```text
API:  http://127.0.0.1:8000
Docs: http://127.0.0.1:8000/docs
```

### 5. Run the frontend

Open a new terminal from the project root:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### 6. Run an audit

In the UI, provide:

- Website URL for crawl seeding, or
- Specific URLs to audit, or both
- Target service
- Target market
- 3 to 5 competitor URLs

Then click `Run SEO Audit`.

## Sample Artifacts

- Written architecture explanation: [architecture/architecture.md](architecture/architecture.md)
- Sample JSON output: [samples/sample-output.json](samples/sample-output.json)
- Sample report summary: [samples/sample-output-report.md](samples/sample-output-report.md)
- Loom walkthrough checklist: [submission/loom-walkthrough-checklist.md](submission/loom-walkthrough-checklist.md)

## Troubleshooting

- If the frontend cannot reach the API, make sure the backend is running on `http://127.0.0.1:8000`.
- If validation fails on submit, confirm you provided 3 to 5 competitor URLs.
- If OpenAI requests fail, verify `OPENAI_API_KEY` in `backend/.env` and restart the backend.
- If you change `MODEL`, restart the backend so the new value is loaded.
