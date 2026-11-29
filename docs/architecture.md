# System Architecture

## Overview

Autonomous Research Lab is a modular research workbench. A LangGraph state graph coordinates specialist agents and passes a typed research state between them. The Streamlit interface and FastAPI service both call the same orchestration function.

## Main components

| Component | Responsibility |
|---|---|
| Streamlit | Research workspace, agent monitoring, evidence inspection and run history |
| FastAPI | Programmatic access to research runs and saved reports |
| LangGraph | Explicit agent sequence and shared workflow state |
| OpenAlex adapter | Public scholarly metadata discovery |
| Local document adapter | In-memory extraction of uploaded PDF, TXT and Markdown text |
| TF-IDF retrieval | Relevance ranking of source records and sentence-level passages |
| Synthesis provider | Deterministic local synthesis or optional OpenAI-compatible synthesis |
| Citation auditor | Source-marker integrity and provenance classification |
| SQLite store | Durable reports and ordered agent execution events |

## Workflow state

The graph state carries the validated request, run identifier, research plan, source records, extracted evidence, review claims, agent events, synthesis, citation audit and final report. Each node returns only the state fields it updates.

## Data flow

1. The planner decomposes the question into reviewable stages.
2. The discovery agent queries OpenAlex in live mode or uses the clearly labelled synthetic corpus in demo mode. User documents are added as local source records.
3. The evidence agent ranks source records and sentence passages using TF-IDF cosine similarity.
4. The critical reviewer links extracted passages to source identifiers and records limitations.
5. The synthesis agent builds a source-linked evidence map. Optional model-assisted synthesis receives only the retrieved excerpts.
6. The citation auditor checks that source markers resolve to the source register and classifies scholarly, local and synthetic records.
7. The persistence node stores the report and agent events in SQLite.

## Persistence model

The SQLite database contains two tables:

- research_runs: one row per run, including the full validated report JSON.
- agent_events: ordered execution events linked to a run identifier.

Reports are retained across application restarts. Saving a report with an existing run identifier updates that run's snapshot and event sequence; new research runs receive new identifiers.

## Extension points

New discovery adapters can implement the same search interface as OpenAlex. New specialist agents can be inserted into the LangGraph workflow. New model providers can implement the TextProvider protocol. A production deployment should add authentication, per-user data isolation, rate limits, managed secrets, backup/restore and database migrations.
