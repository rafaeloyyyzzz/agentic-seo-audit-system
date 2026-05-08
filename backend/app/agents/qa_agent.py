async def qa_agent(state):

    checks = {
        "technical_audit": "technical_audit" in state,
        "content_gaps": "content_gaps" in state,
        "ai_visibility": "ai_visibility" in state,
        "roadmap": "roadmap" in state
    }

    state["qa"] = checks

    return state