from __future__ import annotations

import operator
import os
import re
from typing import TypedDict, List, Optional, Literal, Annotated

from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_community.tools.tavily_search import TavilySearchResults


# ── API KEYS — injected at runtime by app.py, never read from .env ───────────
GROQ_API_KEY   = ""
TAVILY_API_KEY = ""

# ── LLM — initialized at runtime by app.py ───────────────────────────────────
llm = None


# ── SCHEMAS ───────────────────────────────────────────────────────────────────

class Task(BaseModel):
    id:                 int
    title:              str
    goal:               str          = Field(..., description="One sentence describing what the reader should understand.")
    bullets:            List[str]    = Field(..., min_length=3, max_length=6)
    target_words:       int          = Field(..., description="Target word count (120–550).")
    tags:               List[str]    = Field(default_factory=list)
    requires_research:  bool         = False
    requires_citations: bool         = False
    requires_code:      bool         = False


class Plan(BaseModel):
    blog_title:  str
    audience:    str
    tone:        str
    blog_kind:   Literal["explainer", "tutorial", "news_roundup", "comparison", "system_design"] = "explainer"
    constraints: List[str] = Field(default_factory=list)
    tasks:       List[Task]


class EvidenceItem(BaseModel):
    title:        str
    url:          str
    published_at: Optional[str] = None
    snippet:      Optional[str] = None
    source:       Optional[str] = None


class RouterDecision(BaseModel):
    needs_research: bool
    mode:           Literal["closed_book", "hybrid", "open_book"]
    queries:        List[str] = Field(default_factory=list)


# ── STATE ─────────────────────────────────────────────────────────────────────

class State(TypedDict):
    topic:                str
    mode:                 str
    needs_research:       bool
    queries:              List[str]
    evidence:             List[EvidenceItem]
    plan:                 Optional[Plan]
    sections:             Annotated[List[tuple[int, str]], operator.add]
    merged_md:            str
    md_with_placeholders: str
    image_specs:          List[dict]
    final:                str


# ── ROUTER NODE ───────────────────────────────────────────────────────────────

ROUTER_SYSTEM = """You are a routing module for a technical blog planner.

Decide whether web research is needed BEFORE planning.

Modes:
- closed_book: evergreen concepts, no recent facts needed.
- hybrid: mostly evergreen but benefits from up-to-date examples.
- open_book: volatile topics — weekly roundups, "latest", rankings, pricing.

If needs_research=true, output 2–4 specific search queries (keep it minimal).
"""

def router_node(state: State) -> dict:
    assert llm is not None, "llm not initialized — API key not set"
    topic    = state["topic"]
    decider  = llm.with_structured_output(RouterDecision)
    decision = decider.invoke([
        SystemMessage(content=ROUTER_SYSTEM),
        HumanMessage(content=f"Topic: {topic}"),
    ])
    return {
        "needs_research": decision.needs_research,
        "mode":           decision.mode,
        "queries":        decision.queries[:4],
    }


def route_next(state: State) -> str:
    return "research" if state["needs_research"] else "orchestrator"


# ── RESEARCH NODE ─────────────────────────────────────────────────────────────

def _tavily_search(query: str, max_results: int = 2) -> List[dict]:
    tool    = TavilySearchResults(max_results=max_results, tavily_api_key=TAVILY_API_KEY)
    results = tool.invoke({"query": query})
    normalized: List[dict] = []
    for r in results or []:
        snippet = (r.get("content") or r.get("snippet") or "")[:200]
        normalized.append({
            "title":        r.get("title") or "",
            "url":          r.get("url") or "",
            "snippet":      snippet,
            "published_at": r.get("published_date") or r.get("published_at"),
            "source":       r.get("source"),
        })
    return normalized


def research_node(state: State) -> dict:
    queries     = (state.get("queries", []) or [])[:3]
    raw_results: List[dict] = []
    for q in queries:
        raw_results.extend(_tavily_search(q, max_results=2))

    if not raw_results:
        return {"evidence": []}

    dedup: dict = {}
    for r in raw_results:
        url = r.get("url", "")
        if url and url not in dedup:
            dedup[url] = EvidenceItem(
                title=        r.get("title") or "",
                url=          url,
                snippet=      (r.get("snippet") or "")[:150],
                published_at= r.get("published_at"),
                source=       r.get("source"),
            )

    return {"evidence": list(dedup.values())[:5]}


# ── ORCHESTRATOR NODE ─────────────────────────────────────────────────────────

ORCH_SYSTEM = """You are a senior technical writer.
Produce a concise outline for a technical blog post.

Requirements:
- Create exactly 5 sections (tasks).
- Each task must include: goal (1 sentence), 3–4 bullets, target_words (120–300).
- At least one section should have requires_code=True.
- Keep bullets short and actionable.

Output must strictly match the Plan schema.
"""

def orchestrator_node(state: State) -> dict:
    assert llm is not None, "llm not initialized — API key not set"
    planner          = llm.with_structured_output(Plan)
    evidence         = state.get("evidence", [])
    mode             = state.get("mode", "closed_book")
    evidence_payload = [e.model_dump() for e in evidence[:4]]

    plan = planner.invoke([
        SystemMessage(content=ORCH_SYSTEM),
        HumanMessage(content=(
            f"Topic: {state['topic']}\n"
            f"Mode: {mode}\n\n"
            f"Evidence (use for fresh claims only):\n{evidence_payload}"
        )),
    ])
    return {"plan": plan}


# ── FANOUT ────────────────────────────────────────────────────────────────────

def fanout(state: State):
    return [
        Send("worker", {
            "task":     task.model_dump(),
            "topic":    state["topic"],
            "mode":     state["mode"],
            "plan":     state["plan"].model_dump(),
            "evidence": [e.model_dump() for e in state.get("evidence", [])[:4]],
        })
        for task in state["plan"].tasks
    ]


# ── WORKER NODE ───────────────────────────────────────────────────────────────

WORKER_SYSTEM = """You are a senior technical writer.
Write ONE section of a technical blog post in Markdown.

Rules:
- Start with '## '.
- Cover all bullets in order.
- Stay within ±15% of target word count.
- Output ONLY the section Markdown, no extra commentary.
- If requires_code=True, include one minimal correct code snippet.
- If requires_citations=True, cite evidence URLs as Markdown links.
- Be concise and implementation-oriented.
"""

def worker_node(payload: dict) -> dict:
    assert llm is not None, "llm not initialized — API key not set"
    task     = Task(**payload["task"])
    plan     = Plan(**payload["plan"])
    evidence = [EvidenceItem(**e) for e in payload.get("evidence", [])]
    topic    = payload["topic"]
    mode     = payload.get("mode", "closed_book")

    bullets_text  = "\n- " + "\n- ".join(task.bullets)
    evidence_text = "\n".join(
        f"- {e.title} | {e.url}".strip() for e in evidence[:4]
    ) if evidence else "None"

    section_md = llm.invoke([
        SystemMessage(content=WORKER_SYSTEM),
        HumanMessage(content=(
            f"Blog title: {plan.blog_title}\n"
            f"Audience: {plan.audience}\n"
            f"Tone: {plan.tone}\n"
            f"Blog kind: {plan.blog_kind}\n"
            f"Topic: {topic}\n"
            f"Mode: {mode}\n\n"
            f"Section title: {task.title}\n"
            f"Goal: {task.goal}\n"
            f"Target words: {task.target_words}\n"
            f"requires_code: {task.requires_code}\n"
            f"requires_citations: {task.requires_citations}\n"
            f"Bullets:{bullets_text}\n\n"
            f"Evidence URLs (only use these when citing):\n{evidence_text}"
        )),
    ]).content.strip()

    return {"sections": [(task.id, section_md)]}


# ── REDUCER NODE ──────────────────────────────────────────────────────────────

def reducer_node(state: State) -> dict:
    plan = state["plan"]
    if plan is None:
        raise ValueError("Reducer called without a plan.")

    ordered_sections = [md for _, md in sorted(state["sections"], key=lambda x: x[0])]
    body             = "\n\n".join(ordered_sections).strip()
    final_md         = f"# {plan.blog_title}\n\n{body}\n"

    return {"final": final_md}


# ── BUILD GRAPH ───────────────────────────────────────────────────────────────

g = StateGraph(State)
g.add_node("router",       router_node)
g.add_node("research",     research_node)
g.add_node("orchestrator", orchestrator_node)
g.add_node("worker",       worker_node)
g.add_node("reducer",      reducer_node)

g.add_edge(START, "router")
g.add_conditional_edges("router", route_next, {"research": "research", "orchestrator": "orchestrator"})
g.add_edge("research", "orchestrator")
g.add_conditional_edges("orchestrator", fanout, ["worker"])
g.add_edge("worker", "reducer")
g.add_edge("reducer", END)

app = g.compile()


# ── RUN (CLI usage) ───────────────────────────────────────────────────────────

def run(topic: str):
    print(f"\n🚀 Generating blog for: '{topic}'\n")
    out = app.invoke({
        "topic":                topic,
        "mode":                 "",
        "needs_research":       False,
        "queries":              [],
        "evidence":             [],
        "plan":                 None,
        "sections":             [],
        "merged_md":            "",
        "md_with_placeholders": "",
        "image_specs":          [],
        "final":                "",
    })

    plan: Plan = out["plan"]
    print("\n" + "=" * 80)
    print(f"TOPIC         : {topic}")
    print(f"MODE          : {out.get('mode')}")
    print(f"BLOG KIND     : {plan.blog_kind}")
    print(f"NEEDS RESEARCH: {out.get('needs_research')}")
    print(f"QUERIES       : {(out.get('queries') or [])[:4]}")
    print(f"EVIDENCE      : {len(out.get('evidence', []))} items")
    print(f"SECTIONS      : {len(plan.tasks)}")
    print(f"OUTPUT CHARS  : {len(out.get('final', ''))}")
    print("=" * 80 + "\n")
    return out


if __name__ == "__main__":
    run("Write a blog on Self Attention")