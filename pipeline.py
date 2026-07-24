from agents import run_tech_agent, run_sports_agent, run_business_agent
from chains import run_processing_chain, run_translation_chain, run_formatting_chain
import asyncio

# ── Step 1: User selects topics ───────────────────────────────

def get_user_preferences() -> dict:
    """
    Collect user preferences — topics, keyword and language.

    Returns:
        dict: {
            "topics": ["tech", "sports", "business"],
            "keyword": "AI",
            "language": "Hindi"
        }
    """
    print("\n" + "="*60)
    print("   Welcome to Quillmatic daily brief")
    print("="*60 + "\n")

    print("Select topics (comma separated):")
    print("  1. tech")
    print("  2. sports")
    print("  3. business\n")
    topics_input = input("Your topics (e.g. tech, sports): ").strip().lower()
    topics = [t.strip() for t in topics_input.split(",") if t.strip()]

    keyword = input("\nEnter a keyword to focus on (e.g. 'AI', 'IPL', 'startups'): ").strip()

    print("\nSelect output language:")
    print("  1. English")
    print("  2. Hindi")
    print("  3. Gujarati")
    print("  4. Spanish")
    language = input("Your language (default: English): ").strip() or "English"

    return {
        "topics": topics,
        "keyword": keyword,
        "language": language,
    }

# ── Step 2: Run sub-agents in parallel ───────────────────────

async def run_agents_parallel(topics: list, keyword: str) -> dict:
    """
    Orchestrator — spins up sub-agents in parallel based on selected topics.

    Args:
        topics (list): Selected topics e.g. ["tech", "sports", "business"]
        keyword (str): Focus keyword passed to each agent

    Returns:
        dict: {
            "tech": "...",
            "sports": "...",
            "business": "..."
        }
    """
    agent_map = {
        "tech":     run_tech_agent,
        "sports":   run_sports_agent,
        "business": run_business_agent,
    }

    # Only run agents for selected topics
    selected_agents = {
        topic: agent_map[topic]
        for topic in topics
        if topic in agent_map
    }

    print(f"\n  Spinning up {len(selected_agents)} sub-agent(s) in parallel...")

    # Run all selected agents concurrently
    results = await asyncio.gather(*[
        asyncio.to_thread(fn, keyword)
        for fn in selected_agents.values()
    ])

    return dict(zip(selected_agents.keys(), results))

# ── Step 3: Processing chain ──────────────────────────────────

def run_processing(agent_results: dict) -> str:
    """
    Passes agent outputs into the processing chain.
    Fills missing topics with empty string if user didn't select them.

    Args:
        agent_results (dict): Raw outputs from sub-agents

    Returns:
        str: Deduplicated, ranked, summarized news brief
    """
    return run_processing_chain(
        tech_news=agent_results.get("tech", "No tech news selected."),
        sports_news=agent_results.get("sports", "No sports news selected."),
        business_news=agent_results.get("business", "No business news selected."),
    )


# ── Step 4: Translation chain ─────────────────────────────────

def run_translation(summarized_news: str, language: str) -> str:
    """
    Translates the summarized brief into the user's preferred language.

    Args:
        summarized_news (str): Output from run_processing_chain()
        language (str):        Target language e.g. "Hindi", "Gujarati"

    Returns:
        str: Translated news brief
    """
    if language.lower() == "english":
        return summarized_news  # skip translation if English

    return run_translation_chain(
        content=summarized_news,
        language=language,
    )


# ── Step 5: Format as newsletter ──────────────────────────────

def run_formatting(translated_news: str, preferences: dict) -> str:
    """
    Formats the translated brief into a beautiful newsletter-style output.

    Args:
        translated_news (str): Output from run_translation_chain()
        preferences (dict):    User preferences (topics, keyword, language)

    Returns:
        str: Final formatted newsletter brief
    """
    return run_formatting_chain(
        content=translated_news,
        topics=", ".join(preferences["topics"]),
        keyword=preferences["keyword"],
        language=preferences["language"],
    )


# ── Main orchestrator ─────────────────────────────────────────

async def run_pipeline():
    """
    Main pipeline — orchestrates all steps end to end.

    Flow:
        1. Collect user preferences (topics, keyword, language)
        2. Run sub-agents in parallel (tech, sports, business)
        3. Deduplicate → Rank → Summarize
        4. Translate to preferred language
        5. Format as newsletter brief
        6. Print final output (Streamlit reads this)
    """

    # Step 1 — preferences
    preferences = get_user_preferences()

    print("\n" + "="*60)
    print(f"  Building your brief for: '{preferences['keyword']}'")
    print(f"  Topics : {', '.join(preferences['topics'])}")
    print(f"  Language: {preferences['language']}")
    print("="*60)

    # Step 2 — parallel agents
    print("\nStep 1/4  Running sub-agents in parallel...")
    agent_results = await run_agents_parallel(
        topics=preferences["topics"],
        keyword=preferences["keyword"],
    )
    print(f"  ✓ {len(agent_results)} agent(s) completed\n")

    # Step 3 — processing chain
    print("Step 2/4  Processing news (deduplicate → rank → summarize)...")
    summarized = run_processing(agent_results)
    print("  ✓ Processing complete\n")

    # Step 4 — translation
    print(f"Step 3/4  Translating to {preferences['language']}...")
    translated = run_translation(summarized, preferences["language"])
    print("  ✓ Translation complete\n")

    # Step 5 — formatting
    print("Step 4/4  Formatting newsletter brief...")
    final_brief = run_formatting(translated, preferences)
    print("  ✓ Formatting complete\n")

    # Step 6 — output
    print("\n" + "="*60)
    print("   YOUR DAILY BRIEF")
    print("="*60)
    print(final_brief)
    print("="*60)

    return final_brief


if __name__ == "__main__":
    asyncio.run(run_pipeline())


