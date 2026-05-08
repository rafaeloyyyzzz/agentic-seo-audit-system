from app.agents.ai_visibility_agent import ai_visibility_analysis
from app.agents.competitor_agent import competitor_analysis
from app.agents.content_gap_agent import content_gap_analysis
from app.agents.crawler_agent import crawl_site
from app.agents.qa_agent import qa_agent
from app.agents.recommendation_agent import roadmap_agent
from app.agents.technical_seo_agent import technical_seo_analysis
from app.utils.seo_helpers import append_error


WORKFLOW_STEPS = [
    ("crawler_agent", crawl_site),
    ("technical_seo_agent", technical_seo_analysis),
    ("competitor_agent", competitor_analysis),
    ("content_gap_agent", content_gap_analysis),
    ("ai_visibility_agent", ai_visibility_analysis),
    ("recommendation_agent", roadmap_agent),
    ("qa_agent", qa_agent),
]


async def run_workflow(initial_state):
    state = {
        **initial_state,
        "errors": list(initial_state.get("errors", [])),
        "warnings": list(initial_state.get("warnings", [])),
    }

    for agent_name, agent in WORKFLOW_STEPS:
        try:
            state = await agent(state)
        except Exception as exc:
            append_error(state, agent_name, str(exc))

    return state
