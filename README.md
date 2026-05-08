# Agentic SEO Audit + Content Gap System

An AI-powered SEO auditing platform that analyzes websites for technical SEO issues, content gaps, AI search visibility weaknesses, and generates a prioritized SEO action plan.

Built with Python, FastAPI, React, and OpenAI as a multi-agent workflow system.

## What It Does

- Runs a technical SEO audit across crawled site pages
- Compares a target site against competitors to find content gaps
- Evaluates AI search visibility and LLM readiness
- Produces a prioritized SEO roadmap with next-step recommendations

## Core Analyses

### Technical SEO Audit

Checks for:

- Page titles
- Meta descriptions
- H1 structure
- Canonical tags
- Image alt text
- Structured data
- Basic indexability signals

### Content Gap Analysis

Identifies:

- Missing service pages
- Missing location pages
- Missing FAQs
- Missing blog opportunities
- Coverage gaps compared with competitors

### AI Search Visibility

Evaluates:

- Entity clarity
- FAQ readiness
- Structured data opportunities
- Trust signals
- Local SEO relevance

### SEO Roadmap

Generates:

- Immediate SEO fixes
- Technical improvements
- Content opportunities
- Internal linking recommendations
- A 30-day action plan

## Workflow

The backend runs a simple multi-agent pipeline:

1. `crawler_agent` collects internal URLs from the target site
2. `technical_seo_agent` reviews on-page SEO issues
3. `competitor_agent` extracts competitor heading coverage
4. `content_gap_agent` finds missing content opportunities
5. `ai_visibility_agent` evaluates AI search readiness
6. `recommendation_agent` builds the SEO roadmap
7. `qa_agent` validates the final structured output

For a deeper system diagram, see [architecture/architecture.md](architecture/architecture.md).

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

Move into the backend folder:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it:

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create `backend/.env`. You can copy from `backend/.env.example`.

Example:

```env
OPENAI_API_KEY=your_openai_api_key
MODEL=gpt-4.1-mini
```

`MODEL` is optional. If you leave it out, the backend defaults to `gpt-4.1-mini`.

### 4. Run the FastAPI backend

```bash
uvicorn app.main:app --reload
```

Backend URLs:

```text
API:  http://127.0.0.1:8000
Docs: http://127.0.0.1:8000/docs
```

### 5. Set up the frontend

Open a new terminal, then from the project root:

```bash
cd frontend
npm install
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### 6. Run an audit

Open the frontend in your browser and enter:

- Website URL
- Target service
- Target market
- Competitor URLs, one per line

Then click `Run SEO Audit`.

### Troubleshooting

- If the frontend cannot reach the API, make sure the backend is running on `http://127.0.0.1:8000`.
- If OpenAI requests fail, verify `OPENAI_API_KEY` in `backend/.env` and restart the backend.
- If you change `MODEL`, restart the backend so the new value is loaded.

## Input and Output

The UI sends:

- `website`
- `service`
- `market`
- `competitors`

The API returns structured audit data for:

- technical SEO issues
- content gaps
- AI visibility findings
- SEO roadmap recommendations
