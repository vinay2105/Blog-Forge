# BlogForge — Multi-Agent AI Blog Generation System

BlogForge is a multi-agent content generation platform built with LangGraph, Groq LLMs, and Tavily Search.

Instead of generating articles with a single prompt, BlogForge uses a structured agent workflow that plans, researches, writes, and assembles technical blog posts through multiple specialized agents.

The system can automatically determine whether external research is required, gather supporting information from the web, create a structured article outline, generate individual sections in parallel, and combine them into a complete Markdown article.

---

## Highlights

* Multi-agent architecture powered by LangGraph
* Automated research using Tavily Search
* Dynamic routing between closed-book and research-assisted generation
* Structured content planning with Pydantic schemas
* Parallel section generation
* Groq LLM integration
* Interactive Streamlit interface
* Real-time pipeline visualization
* Markdown export support
* Modular agent workflow design

---

## Tech Stack

| Layer            | Technology                  |
| ---------------- | --------------------------- |
| Frontend         | Streamlit                   |
| Agent Framework  | LangGraph                   |
| LLM              | Groq (Llama 3.1 8B Instant) |
| Research         | Tavily Search               |
| Validation       | Pydantic                    |
| State Management | LangGraph StateGraph        |
| Language         | Python                      |

---

## Architecture

```text
User Topic
    │
    ▼
Router Agent
    │
    ├── Closed Book
    │
    └── Research Required
             │
             ▼
      Research Agent
             │
             ▼
     Orchestrator Agent
             │
             ▼
     Parallel Writer Agents
             │
             ▼
        Reducer Agent
             │
             ▼
      Final Blog Article
```

---

## Agent Workflow

BlogForge follows a five-stage workflow.

### 1. Router Agent

The router analyzes the topic and determines:

* Whether external research is required
* Which generation mode should be used
* Which search queries should be executed

Possible modes:

* Closed Book
* Hybrid
* Open Book

Examples:

| Topic                    | Mode        |
| ------------------------ | ----------- |
| Binary Search Trees      | Closed Book |
| LangGraph Architecture   | Hybrid      |
| Latest AI Model Releases | Open Book   |

---

### 2. Research Agent

When research is required, the system performs web searches using Tavily.

Responsibilities:

* Execute search queries
* Collect relevant sources
* Remove duplicates
* Extract evidence
* Pass structured information to later agents

The evidence gathered becomes context for article generation.

---

### 3. Orchestrator Agent

The orchestrator converts the topic and research findings into a structured content plan.

Each plan includes:

* Blog title
* Audience
* Writing tone
* Blog category
* Section breakdown
* Writing objectives

Every generated article contains five planned sections.

---

### 4. Writer Agents

Writer agents operate independently and generate article sections in parallel.

Each writer receives:

* Section title
* Writing goal
* Key bullet points
* Target word count
* Research evidence

Responsibilities:

* Generate section content
* Add examples
* Include code snippets when required
* Reference research sources when necessary

Parallel generation improves scalability and maintains clear separation between sections.

---

### 5. Reducer Agent

The reducer assembles all generated sections into a single Markdown document.

Responsibilities:

* Sort sections
* Merge outputs
* Generate final article structure
* Produce export-ready Markdown

The final result is a complete technical blog post.

---

## Key Features

### Intelligent Research Routing

The system automatically decides whether a topic requires web research before content generation begins.

This avoids unnecessary searches for evergreen concepts while ensuring current information is included for rapidly changing topics.

---

### Structured Planning

Rather than generating content directly from a prompt, BlogForge creates a formal article plan first.

Benefits include:

* Better organization
* More consistent output
* Reduced hallucinations
* Improved content quality

---

### Parallel Content Generation

Sections are generated independently by multiple writer agents.

Advantages:

* Faster generation
* Better section focus
* Improved modularity
* Easier future scaling

---

### Interactive Pipeline Visualization

The Streamlit interface displays the execution progress of each agent.

Pipeline stages:

```text
Router
→ Research
→ Orchestrator
→ Writer
→ Reducer
```

Users can observe the complete content generation workflow in real time.

---

## User Interface Features

### Topic Input

Users provide a topic for article generation.

Examples:

```text
Self Attention in Transformers
```

```text
Understanding Retrieval-Augmented Generation
```

```text
System Design of YouTube
```

---

### Pipeline Monitoring

The interface provides:

* Active stage tracking
* Completion indicators
* Error visualization
* Status updates

---

### Metadata Dashboard

Generated article metadata includes:

* Generation mode
* Blog type
* Number of sections
* Word count

---

### Source Inspection

When research is performed, users can review:

* Search queries
* Source URLs
* Retrieved evidence

This improves transparency and trustworthiness.

---

### Markdown Export

Generated articles can be exported directly as Markdown files for publication or further editing.

---

## Project Structure

```text
project/
├── app.py
├── backend.py
│
├── Router Agent
├── Research Agent
├── Orchestrator Agent
├── Writer Agents
├── Reducer Agent
│
└── Streamlit Interface
```

### Core Components

#### app.py

Responsible for:

* Streamlit UI
* Pipeline visualization
* API key management
* Result presentation
* Markdown export

#### backend.py

Responsible for:

* Agent definitions
* LangGraph workflow
* Research integration
* Planning logic
* Content generation
* State management

---

## State Management

The system uses LangGraph's StateGraph to maintain workflow state.

Tracked information includes:

* Topic
* Research mode
* Search queries
* Evidence sources
* Article plan
* Generated sections
* Final output

This enables information sharing across all agents in the workflow.

---

## Example Workflow

```text
Topic:
"Self Attention in Transformers"

Router
→ Determines research is optional

Orchestrator
→ Creates five-section outline

Writer Agents
→ Generate sections in parallel

Reducer
→ Combines sections

Output
→ Complete Markdown article
```

---

## Running Locally

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Start Application

```bash
streamlit run app.py
```

Application:

```text
http://localhost:8501
```

---

## Required API Keys

The application requires:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Keys are provided through the Streamlit interface at runtime.

---

## Design Decisions

### Why LangGraph?

LangGraph provides:

* Agent orchestration
* Workflow control
* State management
* Parallel execution support

It is well-suited for multi-agent systems where tasks must be coordinated across multiple stages.

---

### Why Multiple Agents?

Using specialized agents instead of a single prompt provides:

* Better separation of concerns
* Improved output consistency
* Easier debugging
* More controllable generation process

---

### Why Tavily Search?

Tavily is optimized for LLM workflows and provides clean, structured search results that can be directly consumed by AI agents.

---

### Why Structured Planning?

Creating a content plan before writing helps maintain article quality and prevents sections from becoming repetitive or disorganized.

---

## Future Improvements

* Persistent article history
* Human-in-the-loop editing
* Multi-format export (PDF, DOCX)
* Citation management
* SEO optimization agents
* Image generation pipeline
* Multi-language article generation
* Vector database for research memory
* Persistent agent memory
* Deployment support for teams

---

## Learning Outcomes

This project demonstrates practical experience with:

* LangGraph
* Multi-Agent Systems
* Agent Orchestration
* LLM Workflows
* Structured Generation Pipelines
* Research-Augmented Generation
* Streamlit Applications
* State Management
* Prompt Engineering
* AI System Design

---

## License

This project is intended for educational, learning, and portfolio purposes.
