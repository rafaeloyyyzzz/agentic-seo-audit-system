# Loom Walkthrough Checklist

Use this checklist when recording the final Loom walkthrough for submission.

## Suggested Recording Flow

1. Introduce the project goal
   Explain that the system accepts a website or URL list, service, market, and 3 to 5 competitors.

2. Show the frontend input flow
   Demonstrate the form fields and explain optional URL-list auditing.

3. Run a sample audit
   Submit a real or demo example and wait for the results to render.

4. Walk through the output sections
   Cover:
   - technical SEO audit
   - content gap analysis
   - AI search visibility analysis
   - roadmap
   - QA and validation

5. Open the backend workflow
   Show [workflow.py](/abs/path/c:/Users/rafae/Desktop/seo-agent-system/backend/app/orchestrator/workflow.py:1) and explain the agent order.

6. Explain why the architecture was chosen
   Mention the choice of plain Python orchestration with OpenAI-backed reasoning agents.

7. Show local run instructions
   Reference [README.md](/abs/path/c:/Users/rafae/Desktop/seo-agent-system/README.md:90).

## Good Things to Mention

- multi-step agent design instead of one prompt
- structured JSON outputs
- validation layer and error collection
- support for website crawling and supplied URL lists
- balance of deterministic scraping plus LLM analysis
