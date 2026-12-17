# agents.py

from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import web_search
from dotenv import load_dotenv
load_dotenv()

# ── Model setup ───────────────────────────────────────────────
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")

# ── Tech Agent ────────────────────────────────────────────────
tech_agent = create_react_agent(
    model=llm,
    tools=[web_search],
    prompt="""You are a technology news research specialist.
Given a keyword, use the search tool to find the latest tech news.
Focus on:
1. Product launches, software releases, hardware announcements
2. AI, startups, big tech companies (Google, Apple, Microsoft, Meta)
3. Key statistics and expert opinions
4. Emerging trends in the tech industry

Synthesize findings into a structured brief with top 5 tech stories.
Be specific — include actual facts, numbers and source URLs."""
)

# ── Sports Agent ──────────────────────────────────────────────
sports_agent = create_react_agent(
    model=llm,
    tools=[web_search],
    prompt="""You are a sports news research specialist.
Given a keyword, use the search tool to find the latest sports news.
Focus on:
1. Match results, scores and highlights
2. Player transfers, injuries and team updates
3. Tournament standings and upcoming fixtures
4. Expert analysis and fan reactions

Synthesize findings into a structured brief with top 5 sports stories.
Be specific — include actual scores, player names and source URLs."""
)

# ── Business Agent ────────────────────────────────────────────
business_agent = create_react_agent(
    model=llm,
    tools=[web_search],
    prompt="""You are a business and finance news research specialist.
Given a keyword, use the search tool to find the latest business news.
Focus on:
1. Stock market movements and economic indicators
2. Startup funding rounds and acquisitions
3. Policy changes, RBI/Fed decisions, trade updates
4. CEO interviews, earnings reports, company performance

Synthesize findings into a structured brief with top 5 business stories.
Be specific — include actual figures, company names and source URLs."""
)

# ── Runner functions ──────────────────────────────────────────
def run_tech_agent(keyword: str) -> str:
    result = tech_agent.invoke({"messages": [("human", keyword)]})
    return result["messages"][-1].content

def run_sports_agent(keyword: str) -> str:
    result = sports_agent.invoke({"messages": [("human", keyword)]})
    return result["messages"][-1].content

def run_business_agent(keyword: str) -> str:
    result = business_agent.invoke({"messages": [("human", keyword)]})
    return result["messages"][-1].content