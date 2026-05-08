# System Architecture

## Overview

The Agentic SEO Audit + Content Gap System is designed as a multi-step workflow where each agent has one clear responsibility and passes structured state to the next agent.

The goal is to behave like an early internal SEO audit tool:

- collect crawlable client pages
- evaluate technical SEO issues
- compare client coverage against competitors
- assess AI-search readiness
- generate a prioritized action plan
- validate the final output before returning it to the UI

## Architecture Choice

This implementation uses:

- FastAPI for the backend API
- plain Python orchestration for agent sequencing
- OpenAI for reasoning-heavy analysis steps
- React + Vite for the frontend dashboard

The workflow was intentionally kept as explicit Python orchestration rather than moving to a heavier agent framework.

Reasons for that choice:

- each step is easy to debug
- failures are easier to isolate
- the state passed between agents is transparent
- the architecture is simpler for an interview or assessment project
- the system still meets the agentic requirement because each module has a distinct role and runs as part of a multi-step workflow

## High-Level Flow

```text
Frontend (React + Vite)
        |
        v
FastAPI Backend
        |
        v
Workflow Orchestrator
        |
        +--> Crawler Agent
        +--> Technical SEO Agent
        +--> Competitor Agent
        +--> Content Gap Agent
        +--> AI Visibility Agent
        +--> Recommendation Agent
        +--> QA Agent
        |
        v
Structured JSON Response
        |
        v
Frontend Dashboard
```

## Agent Responsibilities

### 1. Crawler Agent

Responsibility:

- accepts a homepage URL and/or user-supplied URL list
- discovers internal pages from the homepage
- prepares the final audit URL list

Outputs:

- `audit_urls`
- `crawl_summary`

### 2. Technical SEO Agent

Responsibility:

- audits each URL in the audit set
- captures technical SEO issues and page-level metadata
- builds a structured page inventory for downstream analysis

Checks include:

- title tags
- meta descriptions
- H1/H2 structure
- canonical tags
- indexability basics
- internal links
- broken internal links
- image alt text
- schema detection
- page-speed proxy using response time

Outputs:

- `technical_audit`
- `page_inventory`

### 3. Competitor Agent

Responsibility:

- fetches competitor homepage and selected internal page summaries
- creates comparable page-level coverage data

Outputs:

- `competitor_data`

### 4. Content Gap Agent

Responsibility:

- compares client coverage with competitor coverage
- identifies content opportunities and missing assets

Outputs:

- `content_gaps`

### 5. AI Visibility Agent

Responsibility:

- evaluates the site for AI-search and LLM-visibility readiness
- identifies weaknesses and practical improvements

Outputs:

- `ai_visibility`

### 6. Recommendation Agent

Responsibility:

- prioritizes the technical, content, and AI findings
- converts them into a practical roadmap

Outputs:

- `roadmap`

### 7. QA Agent

Responsibility:

- validates the final response against structured response models
- reports warnings and errors without breaking the API contract

Outputs:

- `qa`
- `errors`

## Data Contract

### Input

The API accepts:

- `website`
- `urls`
- `service`
- `market`
- `competitors`

Validation rules:

- `website` or `urls` must be provided
- competitor count must be between 3 and 5
- URLs are normalized before workflow execution

### Output

The API returns structured JSON including:

- `technical_audit`
- `content_gaps`
- `ai_visibility`
- `roadmap`
- `qa`
- `errors`

## Error Handling and Validation

The system uses two layers of protection:

### Agent-level protection

- each workflow step is wrapped by the orchestrator
- failures are collected into `errors`
- later steps continue when possible so the user still gets a response

### Final response validation

- the QA agent validates the major sections with Pydantic response models
- the API endpoint validates the final response again before returning it

This keeps the output structured even when one part of the workflow degrades.

## Tradeoffs

Current strengths:

- simple to understand and demo
- clear ownership per agent
- structured outputs across the whole pipeline
- practical hybrid of deterministic scraping plus LLM analysis

Known tradeoffs:

- page-speed is a proxy, not real Core Web Vitals
- crawl depth is intentionally limited for speed
- competitor analysis samples key pages rather than full-site crawling
- external API reliability still depends on the model provider
