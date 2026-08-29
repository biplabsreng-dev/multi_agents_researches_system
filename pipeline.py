from typing import Callable, Optional

from agents import (
    build_reader_agent,
    build_search_agent,
    build_writer_chain,
    build_critic_chain,
    get_llm,
)

# Signature: callback(step: int, title: str, status: str, payload: str | None)
# status is one of: "running", "done", "error"
ProgressCallback = Optional[Callable[[int, str, str, Optional[str]], None]]


def run_research_pipeline(
    topic: str,
    model: str = "gpt-4o-mini",
    temperature: float = 0.0,
    progress_callback: ProgressCallback = None,
) -> dict:
    """
    Runs the 4-step multi-agent research pipeline:
      1. Search agent gathers sources
      2. Reader agent scrapes the most relevant source
      3. Writer chain drafts the report
      4. Critic chain reviews the report

    `progress_callback`, if given, is invoked before/after each step so a UI
    (e.g. Streamlit) can render live progress instead of only console prints.
    """

    def emit(step: int, title: str, status: str, payload: Optional[str] = None):
        if progress_callback:
            progress_callback(step, title, status, payload)
        else:
            print(f"[step {step}] {title} - {status}")
            if payload:
                print(payload)

    llm = get_llm(model=model, temperature=temperature)
    state: dict = {}

    # ------------------------------------------------------------------
    # Step 1 - search agent
    # ------------------------------------------------------------------
    emit(1, "Search agent gathering sources", "running")
    try:
        search_agent = build_search_agent(llm)
        search_result = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable detailed information about: {topic}")]
        })
        state["search_results"] = search_result["messages"][-1].content
        emit(1, "Search agent gathering sources", "done", state["search_results"])
    except Exception as e:
        emit(1, "Search agent gathering sources", "error", str(e))
        raise

    # ------------------------------------------------------------------
    # Step 2 - reader agent (bug fix: this must use the READER agent,
    # not another copy of the search agent)
    # ------------------------------------------------------------------
    emit(2, "Reader agent scraping top source", "running")
    try:
        reader_agent = build_reader_agent(llm)
        reader_result = reader_agent.invoke({
            "messages": [(
                "user",
                f"Based on the following search results about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{state['search_results'][:800]}"
            )]
        })
        state["scraped_content"] = reader_result["messages"][-1].content
        emit(2, "Reader agent scraping top source", "done", state["scraped_content"])
    except Exception as e:
        emit(2, "Reader agent scraping top source", "error", str(e))
        raise

    # ------------------------------------------------------------------
    # Step 3 - writer chain
    # ------------------------------------------------------------------
    emit(3, "Writer drafting the report", "running")
    try:
        research_combined = (
            f"SEARCH RESULTS:\n{state['search_results']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
        )
        writer_chain = build_writer_chain(llm)
        state["report"] = writer_chain.invoke({
            "topic": topic,
            "research": research_combined,
        })
        emit(3, "Writer drafting the report", "done", state["report"])
    except Exception as e:
        emit(3, "Writer drafting the report", "error", str(e))
        raise

    # ------------------------------------------------------------------
    # Step 4 - critic chain
    # ------------------------------------------------------------------
    emit(4, "Critic reviewing the report", "running")
    try:
        critic_chain = build_critic_chain(llm)
        state["feedback"] = critic_chain.invoke({
            "report": state["report"],
        })
        emit(4, "Critic reviewing the report", "done", state["feedback"])
    except Exception as e:
        emit(4, "Critic reviewing the report", "error", str(e))
        raise

    return state


if __name__ == "__main__":
    topic = input("\nEnter a research topic: ")
    run_research_pipeline(topic)
