from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.runnables import RunnableParallel, RunnableLambda
from dotenv import load_dotenv
load_dotenv()

#model setup
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")


# ── Step 1: Deduplicate ───────────────────────────────────────

deduplicate_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a news editor.
You will receive news briefs from multiple topic agents (tech, sports, business).
Your job is to remove duplicate or very similar stories.

Rules:
- If two stories cover the same event, keep only the more detailed one
- Keep all unique stories
- Do NOT summarize yet — just remove duplicates
- Return the cleaned list of unique stories"""),
    ("human", """Here are the news briefs from all agents:

TECH NEWS:
{tech_news}

SPORTS NEWS:
{sports_news}

BUSINESS NEWS:
{business_news}

Remove duplicates and return unique stories grouped by topic:"""),
])

deduplicate_chain = deduplicate_prompt | llm | StrOutputParser()

# ── Step 2: Rank by relevance ─────────────────────────────────

rank_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a news curator.
Rank the given stories by relevance and importance.

Ranking criteria:
- Recency (breaking news ranks higher)
- Impact (how many people it affects)
- Significance (major event vs minor update)

Return the stories in ranked order with a relevance score (1-10) next to each."""),
    ("human", """Rank these deduplicated stories by relevance:

{deduplicated_news}

Return ranked list with scores:"""),
])

rank_chain = rank_prompt | llm | StrOutputParser()

# ── Step 3: Summarize each ────────────────────────────────────

summarize_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a news summarizer.
For each story in the ranked list, write a clean 2-3 sentence summary.

Rules:
- Keep summaries concise and factual
- Include the most important fact or number from each story
- Maintain the topic grouping (Tech / Sports / Business)
- Keep the ranking order"""),
    ("human", """Summarize each story in this ranked list:

{ranked_news}

Return structured summaries grouped by topic:"""),
])

summarize_chain = summarize_prompt | llm | StrOutputParser()

# ── Translation Chain ─────────────────────────────────────────

translation_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a professional translator.
Translate the given news brief into {language} accurately.

Rules:
- Keep all proper nouns (names, companies, places) in their original form
- Maintain the structure and formatting of the original
- Keep numbers, statistics and URLs unchanged
- Sound natural in {language} — not like a literal translation"""),
    ("human", """Translate this news brief to {language}:

{content}

Translated brief:"""),
])

translation_chain = translation_prompt | llm | StrOutputParser()

def run_translation_chain(content: str, language: str) -> str:
    """
    Translation Chain — translates the summarized news brief into the user's preferred language.

    Args:
        content (str):  Summarized news brief from run_processing_chain()
        language (str): Target language e.g. "Hindi", "Gujarati", "Spanish"

    Returns:
        str: Translated news brief in the target language
    """
    return translation_chain.invoke({
        "content": content,
        "language": language,
    })


# ── Formatting Chain ──────────────────────────────────────────

formatting_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a newsletter designer and editor.
Format the given news brief into a beautiful, readable newsletter.

Rules:
- Add a header with title and date
- Use clear section dividers for each topic (Tech / Sports / Business)
- Number each story within its section
- Add a relevance score badge next to each story title e.g. [9/10]
- Add a one-line "Why it matters" after each story summary
- End with a brief footer: "Your Daily Brief by Quillmatic"
- Keep the output clean and scannable"""),
    ("human", """Format this news brief as a newsletter:

Topics covered: {topics}
Keyword focus: {keyword}
Language: {language}

Content:
{content}

Formatted newsletter:"""),
])

formatting_chain = formatting_prompt | llm | StrOutputParser()

def run_processing_chain(tech_news: str, sports_news: str, business_news: str) -> str:
    """
    Processing chain — cleans, ranks and summarizes raw news from all sub-agents.

    Steps:
        1. Deduplicate: removes overlapping or similar stories across topics
        2. Rank: scores stories by recency, impact and significance
        3. Summarize: writes a clean 2-3 sentence brief for each story

    Args:
        tech_news (str):     Raw output from run_tech_agent()
        sports_news (str):   Raw output from run_sports_agent()
        business_news (str): Raw output from run_business_agent()

    Returns:
        str: Cleaned, ranked and summarized news brief ready for translation
    """

    # Step 1 — Deduplicate
    print("  Processing 1/3  Deduplicating stories...")

    deduplicate = deduplicate_chain.invoke({
        "tech_news": tech_news,
        "sports_news": sports_news,
        "business_news": business_news,
    })

    # Step 2 — Rank
    print("  Processing 2/3  Ranking by relevance...")

    ranked = rank_chain.invoke({
        "deduplicated_news":deduplicate
    })
    # Step 3 — Summarize
    print("  Processing 3/3  Summarizing each story...")
    summarized = summarize_chain.invoke({
        "ranked_news":ranked
    })

    return summarized

def run_formatting_chain(content: str, topics: str, keyword: str, language: str) -> str:
    """
    Formatting Chain — formats the translated news brief into a newsletter-style output.

    Args:
        content (str):  Translated news brief from run_translation_chain()
        topics (str):   Comma-separated selected topics e.g. "tech, sports, business"
        keyword (str):  User's focus keyword e.g. "AI"
        language (str): Output language e.g. "Hindi"

    Returns:
        str: Beautifully formatted newsletter-style brief
    """
    return formatting_chain.invoke({
        "content": content,
        "topics": topics,
        "keyword": keyword,
        "language": language,
    })


