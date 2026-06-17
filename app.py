import streamlit as st
import time
import re
from pathlib import Path


# ── page config (must be first) ──────────────────────────────────────────────
st.set_page_config(
    page_title="BlogForge",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)


# ── global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

/* ── reset & base ── */
html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif;
    background-color: #ffffff !important;
    color: #111827 !important;
}

/* ── hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 2.5rem 4rem 2.5rem; max-width: 1200px; }

/* ── sidebar ── */
section[data-testid="stSidebar"] {
    background-color: #f9fafb !important;
    border-right: 1px solid #e5e7eb !important;
}
section[data-testid="stSidebar"] .block-container { padding: 2.5rem 1.5rem; }

/* ── wordmark ── */
.wordmark {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.25rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    color: #111827 !important;
    text-transform: uppercase;
    border-bottom: 1px solid #e5e7eb;
    padding-bottom: 1.25rem;
    margin-bottom: 2rem;
}
.wordmark span { color: #6366f1 !important; }

/* ── sidebar section labels ── */
.sidebar-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6b7280 !important;
    margin: 1.5rem 0 0.5rem 0;
}

/* ── inputs ── */
.stTextInput input,
.stTextArea textarea,
.stSelectbox select {
    background-color: #ffffff !important;
    border: 1px solid #d1d5db !important;
    border-radius: 6px !important;
    color: #111827 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.95rem !important;
    padding: 0.75rem !important;
}
.stTextInput input:focus,
.stTextArea textarea:focus {
    background-color: #ffffff !important;
    color: #111827 !important;
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.15) !important;
}
.stTextInput label, .stTextArea label, .stSelectbox label {
    color: #374151 !important;
    font-size: 0.875rem !important;
    font-weight: 500 !important;
}

/* ── primary button ── */
.stButton > button {
    background-color: #6366f1 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 6px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.9rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.02em !important;
    padding: 0.75rem 1.5rem !important;
    width: 100% !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06) !important;
}
.stButton > button:hover {
    background-color: #4f46e5 !important;
    transform: translateY(-1px);
}
.stButton > button:disabled {
    background-color: #e5e7eb !important;
    color: #9ca3af !important;
    box-shadow: none !important;
    transform: none !important;
}

/* ── download button ── */
.stDownloadButton > button {
    background-color: transparent !important;
    color: #6366f1 !important;
    border: 2px solid #6366f1 !important;
    border-radius: 6px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.2rem !important;
    width: 100% !important;
    transition: all 0.2s ease !important;
}
.stDownloadButton > button:hover {
    background-color: #6366f1 !important;
    color: #ffffff !important;
}

/* ── caption ── */
.stCaption, [data-testid="stCaptionContainer"] { color: #6b7280 !important; }

/* ── page title ── */
.page-title {
    font-family: 'Inter', sans-serif;
    font-size: 2.25rem;
    font-weight: 700;
    color: #111827 !important;
    letter-spacing: -0.02em;
    line-height: 1.2;
    margin-bottom: 0.5rem;
}
.page-subtitle {
    font-size: 1.05rem;
    color: #6b7280 !important;
    margin-bottom: 2.5rem;
    font-weight: 400;
}

/* ── pipeline visualizer ── */
.pipeline-wrap {
    background-color: #f9fafb !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 8px;
    padding: 1.5rem 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.pipeline-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6b7280 !important;
    margin-bottom: 1.5rem;
}
.pipeline-nodes {
    display: flex;
    align-items: center;
    gap: 0;
    flex-wrap: nowrap;
    overflow-x: auto;
}
.p-node {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.5rem;
    min-width: 90px;
}
.p-dot {
    width: 14px;
    height: 14px;
    border-radius: 50%;
    border: 2px solid #d1d5db;
    background-color: #ffffff;
    transition: all 0.3s ease;
}
.p-dot.active   { background-color: #3b82f6; border-color: #3b82f6; box-shadow: 0 0 12px rgba(59,130,246,0.4); }
.p-dot.done     { background-color: #10b981; border-color: #10b981; }
.p-dot.error    { background-color: #ef4444; border-color: #ef4444; box-shadow: 0 0 12px rgba(239,68,68,0.4); }
.p-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.05em;
    color: #6b7280 !important;
    text-align: center;
}
.p-label.active { color: #3b82f6 !important; font-weight: 600; }
.p-label.done   { color: #10b981 !important; }
.p-label.error  { color: #ef4444 !important; }
.p-connector {
    flex: 1;
    height: 2px;
    background-color: #e5e7eb;
    min-width: 30px;
    margin-bottom: 1.5rem;
}
.p-connector.done { background-color: #10b981; }

/* ── status line ── */
.status-line {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.9rem;
    color: #374151 !important;
    margin-top: 1rem;
    min-height: 1.25rem;
}
.status-line .hl { color: #3b82f6 !important; font-weight: 600; }

/* ── metadata row ── */
.meta-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1px;
    background-color: #e5e7eb;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    overflow: hidden;
    margin-bottom: 2rem;
}
.meta-cell { background-color: #ffffff !important; padding: 1.25rem; }
.meta-key {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #6b7280 !important;
    margin-bottom: 0.5rem;
}
.meta-val { font-size: 1.1rem; font-weight: 600; color: #111827 !important; }
.meta-val.amber { color: #4f46e5 !important; }

/* ── section divider ── */
.section-label {
    font-family: 'Inter', sans-serif;
    font-size: 1.25rem;
    font-weight: 600;
    color: #111827 !important;
    border-bottom: 2px solid #e5e7eb;
    padding-bottom: 0.75rem;
    margin: 2.5rem 0 1.5rem 0;
}

/* ── blog output ── */
.blog-output {
    background-color: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 8px;
    padding: 3rem 4rem;
    line-height: 1.8;
    font-size: 1.05rem;
    color: #1f2937 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.blog-output h1 {
    font-size: 2rem; font-weight: 700; color: #111827 !important;
    letter-spacing: -0.02em; border-bottom: 2px solid #e5e7eb;
    padding-bottom: 1rem; margin-bottom: 2rem;
}
.blog-output h2 {
    font-size: 1.5rem; font-weight: 600; color: #1f2937 !important;
    margin-top: 2.5rem; margin-bottom: 1rem; letter-spacing: -0.01em;
}
.blog-output h3 { font-size: 1.2rem; font-weight: 600; color: #4f46e5 !important; margin-top: 1.5rem; }
.blog-output p  { margin-bottom: 1.25rem; color: #1f2937 !important; }
.blog-output li { margin-bottom: 0.5rem; color: #1f2937 !important; }
.blog-output ul, .blog-output ol { padding-left: 2rem; margin-bottom: 1.5rem; }
.blog-output code {
    font-family: 'JetBrains Mono', monospace; font-size: 0.85rem;
    background-color: #f3f4f6 !important; border: 1px solid #d1d5db;
    border-radius: 4px; padding: 0.2rem 0.5rem; color: #4f46e5 !important;
}
.blog-output pre {
    background-color: #f3f4f6 !important; border: 1px solid #d1d5db;
    border-radius: 6px; padding: 1.5rem; overflow-x: auto; margin: 1.5rem 0;
}
.blog-output pre code {
    border: none !important; background: none !important;
    padding: 0 !important; font-size: 0.9rem; color: #1f2937 !important;
}
.blog-output a { color: #4f46e5 !important; text-decoration: none; border-bottom: 1px solid #4f46e5; transition: all 0.2s ease; }
.blog-output a:hover { color: #6366f1 !important; border-color: #6366f1; }
.blog-output blockquote {
    border-left: 4px solid #6366f1; margin: 1.5rem 0; padding: 0.75rem 1.5rem;
    background-color: #f5f3ff !important; border-radius: 0 6px 6px 0;
    color: #4b5563 !important; font-style: italic;
}

/* ── evidence list ── */
.ev-item { padding: 1rem 0; border-bottom: 1px solid #e5e7eb; font-size: 0.95rem; }
.ev-item:last-child { border-bottom: none; }
.ev-title { color: #111827 !important; margin-bottom: 0.3rem; font-weight: 500; }
.ev-url   { font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; color: #4f46e5 !important; }

/* ── chips ── */
.chip-row { display: flex; gap: 0.75rem; flex-wrap: wrap; margin-top: 0.5rem; }
.chip {
    font-family: 'Inter', sans-serif; font-size: 0.8rem; font-weight: 500;
    color: #374151 !important; border: 1px solid #d1d5db; border-radius: 9999px;
    padding: 0.35rem 1rem; cursor: pointer; background: #f9fafb !important; transition: all 0.2s ease;
}
.chip:hover { border-color: #6366f1; background-color: #6366f1 !important; color: #ffffff !important; }

/* ── error box ── */
.error-box {
    background-color: #fef2f2 !important; border: 1px solid #fca5a5;
    border-left: 4px solid #ef4444; border-radius: 6px; padding: 1.25rem 1.5rem;
    font-family: 'JetBrains Mono', monospace; font-size: 0.9rem; color: #991b1b !important;
}

/* ── expander ── */
.streamlit-expanderHeader {
    background-color: #f9fafb !important; color: #111827 !important;
    border: 1px solid #e5e7eb !important; border-radius: 6px !important; font-weight: 500 !important;
}
.streamlit-expanderContent {
    background-color: #ffffff !important; color: #1f2937 !important;
    border: 1px solid #e5e7eb !important; border-top: none !important;
}
.streamlit-expanderContent p,
.streamlit-expanderContent li,
.streamlit-expanderContent strong,
.streamlit-expanderContent em { color: #1f2937 !important; }
.streamlit-expanderContent hr { border-color: #e5e7eb !important; }

/* ── spinner ── */
.stSpinner > div { border-top-color: #6366f1 !important; }

/* ── scrollbar ── */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: #f9fafb; }
::-webkit-scrollbar-thumb { background: #d1d5db; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #9ca3af; }
</style>
""", unsafe_allow_html=True)


# ── helpers ──────────────────────────────────────────────────────────────────

PIPELINE_STAGES = ["router", "research", "orchestrator", "writer", "reducer"]


def render_pipeline(active: str | None = None, done_up_to: str | None = None, error: str | None = None):
    done_set = set()
    if done_up_to:
        for s in PIPELINE_STAGES:
            done_set.add(s)
            if s == done_up_to:
                break

    nodes_html = ""
    for i, stage in enumerate(PIPELINE_STAGES):
        if stage == error:
            dot_cls = lbl_cls = "error"
        elif stage == active:
            dot_cls = lbl_cls = "active"
        elif stage in done_set:
            dot_cls = lbl_cls = "done"
        else:
            dot_cls = lbl_cls = ""

        nodes_html += f'<div class="p-node"><div class="p-dot {dot_cls}"></div><div class="p-label {lbl_cls}">{stage}</div></div>'
        if i < len(PIPELINE_STAGES) - 1:
            conn_cls = "done" if stage in done_set and active != stage else ""
            nodes_html += f'<div class="p-connector {conn_cls}"></div>'

    return f"""
    <div class="pipeline-wrap">
        <div class="pipeline-title">Agent Pipeline</div>
        <div class="pipeline-nodes">{nodes_html}</div>
    </div>
    """


# ── FIX: render_meta now works with plain dict (no Pydantic import) ──────────
def render_meta(out: dict):
    plan      = out["plan"]                          # plain dict
    mode      = out.get("mode", "—")
    sections  = len(plan["tasks"])
    words     = len(out.get("final", "").split())
    blog_kind = plan.get("blog_kind", "—")

    return f"""
    <div class="meta-grid">
        <div class="meta-cell">
            <div class="meta-key">Mode</div>
            <div class="meta-val amber">{mode}</div>
        </div>
        <div class="meta-cell">
            <div class="meta-key">Blog Kind</div>
            <div class="meta-val">{blog_kind}</div>
        </div>
        <div class="meta-cell">
            <div class="meta-key">Sections</div>
            <div class="meta-val">{sections}</div>
        </div>
        <div class="meta-cell">
            <div class="meta-key">Words</div>
            <div class="meta-val">{words:,}</div>
        </div>
    </div>
    """


# ── sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown('<div class="wordmark">Blog<span>Forge</span></div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">API Configuration</div>', unsafe_allow_html=True)
    groq_key   = st.text_input("Groq API Key",   type="password", placeholder="gsk_...")
    tavily_key = st.text_input("Tavily API Key", type="password", placeholder="tvly-...")

    st.markdown('<div class="sidebar-label">Topic</div>', unsafe_allow_html=True)
    topic_input = st.text_area(
        "What should the blog cover?",
        height=100,
        placeholder="e.g. Self-Attention in Transformers",
        label_visibility="collapsed",
    )

    st.markdown("<br>", unsafe_allow_html=True)
    generate_btn = st.button("Generate Blog", disabled=not (groq_key and tavily_key and topic_input.strip()))

    if "result" in st.session_state:
        st.markdown('<div class="sidebar-label">Export</div>', unsafe_allow_html=True)
        final_md = st.session_state["result"].get("final", "")
        plan     = st.session_state["result"].get("plan", {})
        # FIX: dict access instead of attribute access
        fname = re.sub(r'[^\w\s-]', '', plan.get("blog_title", "blog")).strip().replace(' ', '_') + ".md"
        st.download_button("Download Markdown", data=final_md, file_name=fname, mime="text/markdown")
        st.caption("File is served from memory; no local markdown file is retained by the UI.")


# ── main area ─────────────────────────────────────────────────────────────────

st.markdown('<div class="page-title">Multi-Agent Blog Generator</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="page-subtitle">A LangGraph pipeline — router, researcher, orchestrator, parallel writers — assembled into a single technical article.</div>',
    unsafe_allow_html=True,
)

pipeline_slot = st.empty()
status_slot   = st.empty()
content_slot  = st.empty()

# default pipeline (idle)
if "result" not in st.session_state and not generate_btn:
    pipeline_slot.markdown(render_pipeline(), unsafe_allow_html=True)
    with content_slot.container():
        st.markdown('<div class="section-label">Output</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="blog-output" style="color:#9ca3af;font-style:italic;padding:3rem;text-align:center;font-size:1.1rem;">'
            'Enter a topic and click Generate Blog to begin.'
            '</div>',
            unsafe_allow_html=True,
        )


# ── generation flow ───────────────────────────────────────────────────────────

if generate_btn and groq_key and tavily_key and topic_input.strip():

    import backend as bg

    bg.GROQ_API_KEY   = groq_key
    bg.TAVILY_API_KEY = tavily_key
    bg.llm = bg.ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=groq_key,
        max_tokens=1024,
    )

    topic = topic_input.strip()

    def update_pipeline(active=None, done_up_to=None, error=None, status=""):
        pipeline_slot.markdown(render_pipeline(active, done_up_to, error), unsafe_allow_html=True)
        if status:
            status_slot.markdown(
                f'<div class="status-line">{status}</div>',
                unsafe_allow_html=True,
            )

    try:
        # ── router ──
        update_pipeline(active="router", status='Running <span class="hl">router</span> — deciding research strategy...')
        router_out     = bg.router_node({"topic": topic})
        needs_research = router_out["needs_research"]
        mode           = router_out["mode"]
        queries        = router_out["queries"]

        # ── research ──
        update_pipeline(
            active="research", done_up_to="router",
            status=f'Running <span class="hl">research</span> — {"fetching sources..." if needs_research else "skipped (closed book)"}',
        )

        state = {
            "topic": topic, "mode": mode,
            "needs_research": needs_research,
            "queries": queries, "evidence": [],
            "plan": None, "sections": [],
            "merged_md": "", "md_with_placeholders": "",
            "image_specs": [], "final": "",
        }

        if needs_research:
            research_out      = bg.research_node({**state, **router_out})
            state["evidence"] = research_out["evidence"]

        state.update(router_out)

        # ── orchestrator ──
        update_pipeline(
            active="orchestrator", done_up_to="research",
            status='Running <span class="hl">orchestrator</span> — building section outline...',
        )
        orch_out      = bg.orchestrator_node(state)
        state["plan"] = orch_out["plan"]   # still a Pydantic Plan object here — used for .tasks below

        # ── workers ──
        update_pipeline(
            active="writer", done_up_to="orchestrator",
            status=f'Running <span class="hl">writers</span> — drafting {len(state["plan"].tasks)} sections in parallel...',
        )

        sections = []
        for task in state["plan"].tasks:
            payload = {
                "task":     task.model_dump(),
                "topic":    topic,
                "mode":     mode,
                "plan":     state["plan"].model_dump(),
                "evidence": [e.model_dump() for e in state["evidence"][:4]],
            }
            w_out = bg.worker_node(payload)
            sections.extend(w_out["sections"])

        state["sections"] = sections

        # ── reducer ──
        update_pipeline(
            active="reducer", done_up_to="writer",
            status='Running <span class="hl">reducer</span> — assembling final document...',
        )
        reducer_out    = bg.reducer_node(state)
        state["final"] = reducer_out["final"]

        update_pipeline(done_up_to="reducer", status='<span class="hl">Complete.</span>')

        # ── FIX: serialize everything to plain dicts before storing in session_state ──
        st.session_state["result"] = {
            "topic":    state["topic"],
            "mode":     state["mode"],
            "queries":  state["queries"],
            "final":    state["final"],
            "plan":     state["plan"].model_dump(),
            "evidence": [e.model_dump() for e in state["evidence"]],
        }
        st.rerun()

    except Exception as e:
        update_pipeline(error="router", status="")
        content_slot.markdown(
            f'<div class="error-box"><strong>Error</strong><br><br>{str(e)}</div>',
            unsafe_allow_html=True,
        )
        st.stop()


# ── render result ─────────────────────────────────────────────────────────────

if "result" in st.session_state:
    out  = st.session_state["result"]
    plan = out["plan"]   # plain dict

    pipeline_slot.markdown(render_pipeline(done_up_to="reducer"), unsafe_allow_html=True)
    status_slot.markdown(
        '<div class="status-line"><span class="hl">Complete.</span></div>',
        unsafe_allow_html=True,
    )

    with content_slot.container():
        # metadata row
        st.markdown(render_meta(out), unsafe_allow_html=True)

        # queries used
        if out.get("queries"):
            st.markdown('<div class="section-label">Search Queries Used</div>', unsafe_allow_html=True)
            q_html = '<div class="chip-row">' + "".join(
                f'<span class="chip">{q}</span>' for q in out["queries"]
            ) + "</div>"
            st.markdown(q_html, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

        # evidence sources
        if out.get("evidence"):
            with st.expander(f"Sources  —  {len(out['evidence'])} items"):
                for ev in out["evidence"]:
                    # FIX: ev is now a plain dict
                    st.markdown(
                        f'<div class="ev-item">'
                        f'<div class="ev-title">{ev["title"]}</div>'
                        f'<div class="ev-url"><a href="{ev["url"]}" target="_blank">{ev["url"]}</a></div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

        # plan outline
        with st.expander("Section Outline"):
            # FIX: dict access throughout
            for task in plan["tasks"]:
                st.markdown(f"**{task['id']}. {task['title']}** \n_{task['goal']}_")
                for b in task["bullets"]:
                    st.markdown(f"- {b}")
                flags = []
                if task.get("requires_code"):      flags.append("`code`")
                if task.get("requires_citations"): flags.append("`citations`")
                if task.get("requires_research"):  flags.append("`research`")
                if flags:
                    st.markdown("  " + "  ".join(flags))
                st.markdown("---")

        # blog output
        st.markdown('<div class="section-label">Generated Article</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="blog-output">{out["final"]}</div>',
            unsafe_allow_html=True,
        )