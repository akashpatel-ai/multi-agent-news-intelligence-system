"""
Quillmatic — Daily Brief
Streamlit front-end for the multi-agent news intelligence pipeline (pipeline.py).
"""

import asyncio
from datetime import datetime

import streamlit as st

from pipeline import (
    run_agents_parallel,
    run_processing,
    run_translation,
    run_formatting,
)

# ── Page config ─────────────────────────────────────────────────

st.set_page_config(
    page_title="Quillmatic — Daily Brief",
    page_icon="🗞️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Styling ─────────────────────────────────────────────────────

st.markdown("""
<style>
    #MainMenu, footer, header {visibility: hidden;}

    .stApp {
        background: radial-gradient(circle at 10% 0%, #1a1c3d 0%, #0e0f1f 45%, #0a0b16 100%);
    }

    .hero {
        padding: 2.2rem 2.4rem;
        border-radius: 20px;
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 45%, #ec4899 100%);
        box-shadow: 0 20px 45px -15px rgba(99, 102, 241, 0.55);
        margin-bottom: 1.8rem;
    }
    .hero h1 {
        color: #ffffff;
        font-size: 2.4rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
    }
    .hero p {
        color: rgba(255,255,255,0.9);
        font-size: 1.05rem;
        margin-top: 0.4rem;
        margin-bottom: 0;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #14152b 0%, #0e0f1f 100%);
        border-right: 1px solid rgba(255,255,255,0.06);
    }
    section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
        color: #e5e7eb;
    }

    .brief-card {
        background: rgba(255,255,255,0.035);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 18px;
        padding: 2rem 2.4rem;
        backdrop-filter: blur(6px);
        line-height: 1.7;
        color: #e5e7eb;
    }
    .brief-card h1, .brief-card h2, .brief-card h3 {
        color: #f5f3ff;
    }
    .brief-card a { color: #a5b4fc; }

    .step-pill {
        display: inline-block;
        padding: 0.25rem 0.85rem;
        border-radius: 999px;
        background: rgba(99,102,241,0.15);
        border: 1px solid rgba(99,102,241,0.35);
        color: #c7d2fe;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 0.4rem;
    }

    .stButton>button {
        background: linear-gradient(135deg, #6366f1, #ec4899);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.7rem 1.4rem;
        font-weight: 700;
        font-size: 1rem;
        width: 100%;
        box-shadow: 0 10px 25px -8px rgba(236, 72, 153, 0.55);
        transition: transform 0.15s ease;
    }
    .stButton>button:hover {
        transform: translateY(-1px);
    }

    .stDownloadButton>button {
        background: rgba(255,255,255,0.06);
        color: #e5e7eb;
        border: 1px solid rgba(255,255,255,0.15);
        border-radius: 10px;
        font-weight: 600;
    }

    div[data-testid="stExpander"] {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
    }
</style>
""", unsafe_allow_html=True)

# ── Hero header ─────────────────────────────────────────────────

st.markdown(f"""
<div class="hero">
    <h1>🗞️ Quillmatic Daily Brief</h1>
    <p>Multi-agent AI news intelligence — tech, sports & business, curated, ranked and translated just for you.
    &nbsp;·&nbsp; {datetime.now().strftime("%A, %d %B %Y")}</p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar — preferences ───────────────────────────────────────

with st.sidebar:
    st.markdown("## ⚙️ Build your brief")
    st.caption("Choose topics, a focus keyword and a language, then hit generate.")

    st.markdown("### 📚 Topics")
    topic_options = {"tech": "💻 Tech", "sports": "🏆 Sports", "business": "💼 Business"}
    selected_topics = [
        key for key, label in topic_options.items()
        if st.checkbox(label, value=(key == "tech"), key=f"topic_{key}")
    ]

    st.markdown("### 🔍 Focus keyword")
    keyword = st.text_input(
        "Keyword",
        placeholder="e.g. AI, IPL, startups",
        label_visibility="collapsed",
    )

    st.markdown("### 🌐 Output language")
    language = st.selectbox(
        "Language",
        ["English", "Hindi", "Gujarati", "Spanish"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    generate = st.button("✨ Generate my brief", use_container_width=True)

# ── Session state ────────────────────────────────────────────────

if "final_brief" not in st.session_state:
    st.session_state.final_brief = None
if "agent_results" not in st.session_state:
    st.session_state.agent_results = None

# ── Pipeline run ────────────────────────────────────────────────

if generate:
    if not selected_topics:
        st.error("Pick at least one topic from the sidebar.")
    elif not keyword.strip():
        st.error("Enter a focus keyword to search for.")
    else:
        preferences = {
            "topics": selected_topics,
            "keyword": keyword.strip(),
            "language": language,
        }

        with st.status("Building your daily brief...", expanded=True) as status:
            st.write(f"**Topics:** {', '.join(selected_topics)}  ·  **Keyword:** {keyword}  ·  **Language:** {language}")

            st.write("🕵️ Dispatching our tech, sports & business agents to scour the web for your story...")
            agent_results = asyncio.run(
                run_agents_parallel(topics=selected_topics, keyword=keyword.strip())
            )
            st.session_state.agent_results = agent_results
            st.write(f"✓ {len(agent_results)} agent(s) reported back with fresh stories")

            st.write("🧹 Weeding out duplicates and ranking stories by what matters most...")
            summarized = run_processing(agent_results)

            st.write(f"🌐 Translating your brief into {language}...")
            translated = run_translation(summarized, language)

            st.write("🎨 Giving it that newsletter polish...")
            final_brief = run_formatting(translated, preferences)

            status.update(label="Your brief is ready!", state="complete", expanded=False)

        st.session_state.final_brief = final_brief

# ── Output ──────────────────────────────────────────────────────

if st.session_state.final_brief:
    st.markdown(f"""<div class="brief-card">{st.session_state.final_brief}</div>""", unsafe_allow_html=True)

    st.download_button(
        "⬇️ Download brief as text",
        data=st.session_state.final_brief,
        file_name=f"quillmatic_brief_{datetime.now().strftime('%Y%m%d')}.txt",
        mime="text/plain",
    )

    if st.session_state.agent_results:
        with st.expander("🔎 View raw agent research"):
            tabs = st.tabs([topic_options.get(t, t).strip() for t in st.session_state.agent_results.keys()])
            for tab, (topic, content) in zip(tabs, st.session_state.agent_results.items()):
                with tab:
                    st.markdown(content)
else:
    st.markdown("""
    <div class="brief-card" style="text-align:center; padding: 3.5rem 2rem;">
        <span class="step-pill">1 · Pick topics</span>
        <span class="step-pill">2 · Set a keyword</span>
        <span class="step-pill">3 · Choose a language</span>
        <p style="margin-top:1.4rem; color:#9ca3af;">
            Configure your brief in the sidebar and click <b>Generate my brief</b> to let the
            tech, sports and business agents research, rank and write your personalized newsletter.
        </p>
    </div>
    """, unsafe_allow_html=True)
