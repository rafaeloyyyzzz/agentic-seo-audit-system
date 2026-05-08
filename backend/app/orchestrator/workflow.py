from app.agents.crawler_agent import crawl_site
from app.agents.technical_seo_agent import technical_seo_analysis
from app.agents.competitor_agent import competitor_analysis
from app.agents.content_gap_agent import content_gap_analysis
from app.agents.ai_visibility_agent import ai_visibility_analysis
from app.agents.recommendation_agent import roadmap_agent
from app.agents.qa_agent import qa_agent


async def run_workflow(initial_state):

    state = initial_state

    state = await crawl_site(state)
    state = await technical_seo_analysis(state)
    state = await competitor_analysis(state)
    state = await content_gap_analysis(state)
    state = await ai_visibility_analysis(state)
    state = await roadmap_agent(state)
    state = await qa_agent(state)

    return state