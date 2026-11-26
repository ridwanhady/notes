---
title: "Build AI Agent: One Step at a Time"
aliases: [Building a Company AI Agent]
status: 🌿 growing
tags: [ai-agents, platform, architecture, llm, finops]
created: 2026-11-25
last_reviewed: 2026-11-25
audience: [self, juniors, agents]
---

# Build AI Agent: One Step at a Time

## TL;DR
A company AI agent is not "a model with a prompt". It grows one layer at a time, and **every layer exists because the previous one created a new problem.** Learn it as a chain, not a list, and you'll always know *why* a component is there.

**One rule runs through every layer:** the user's identity and permissions travel with every request and are checked again at each layer (retrieval, tools, cache, memory). Nothing is trusted just because an earlier layer let it through.

## How to read this note
Each stage has four parts:
- **Why it exists:** the problem left by the previous stage.
- **What we add:** the components.
- **The system so far:** a diagram; 🟩 green = added or changed in this stage.
- **Tool options:** existing tools for that layer, open source and managed.
- **What breaks next:** the problem that motivates the next stage.

## Landscape note (Nov 2026)
The tooling market consolidated hard in 2026. Tool tables in this note reflect who owns what as of Nov 2026:
- **Langfuse** → ClickHouse (Jan 2026); core stays open source and self-hostable.
- **Helicone** → Mintlify (Mar 2026); maintenance mode, no new features.
- **Promptfoo** → OpenAI (Mar 2026); open-source CLI continues.
- **Portkey** → Palo Alto Networks (closed May 2026); gateway was open-sourced before the deal.
- **Arize** → Dynatrace (closed Oct 2026); Phoenix stays open source.
- **Lakera** → Check Point (2025); now sold as Check Point AI Agent Security.

**How to pick, given that:**
- Prefer **open standards** at the seams (MCP for tools, OpenTelemetry for traces, OpenAI-compatible APIs for models) so any single tool can be swapped.
- Prefer tools with a **permissive, self-hostable core**, so an acquisition doesn't strand you.
- Ask of every vendor: *would I still want this under a new owner?*

## The chain at a glance

| # | Stage | Exists because… | Breaks next… |
|---|-------|-----------------|--------------|
| 1 | Wrapper | Employees need one company entry point to AI | No company identity |
| 2 | Persona | It answers as the base model, not as the company's agent | No company knowledge → hallucination |
| 3 | RAG | It makes up company facts | Users want actions, not just answers |
| 4 | Tools | Users want it to *do* things | Anyone can reach anything |
| 5 | Security | Every user can read every doc and call every tool | Bills soar |
| 6 | Cost | Bigger prompts × more users | Can't see *why* an answer was bad |
| 7 | Observability | Too many moving parts to debug blind | Changes silently break quality |
| 8 | Evaluation | No way to tell if a change made it better or worse | Knowledge goes stale |
| 9 | Freshness | The index from launch day is outdated | Trusted agent, risky actions |
| 10 | Human-in-the-loop | One wrong action can delete, send or pay | One provider = single point of failure |
| 11 | Reliability | Provider outage takes the agent down | Long sessions break |
| 12 | Memory | Context overflows; users expect continuity | Legal asks where data goes |
| 13 | Governance | Data, retention and regulation questions | Ad hoc changes |
| 14 | Change management | Nobody knows what changed when quality dropped | Built but not used |
| 15 | Adoption | A good system nobody uses has no value | Feeds back into #8 |

---

## Stage 1: Wrapper

**Why it exists:** employees need access to AI through one company-controlled entry point, instead of everyone signing up for vendors on their own.

**What we add:**
- A chat app that calls an existing model API (e.g. Claude).

**The system so far:**
![[agent-stage-01.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> APP["Company AI app"]
>     APP --> LLM["Model API, e.g. Claude"]
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class APP,LLM new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Model access | vLLM, SGLang, KServe (open-weight models on K8s); Ollama for local dev | Anthropic API, Amazon Bedrock, Google Vertex AI, Alibaba Cloud Model Studio (Qwen), Azure AI Foundry |
| Starter chat UI | Open WebUI, LibreChat | Slack / Teams app on top of the API |

> 💡 Calling models through Bedrock or Vertex keeps traffic inside existing cloud contracts, IAM and billing, which is easier to get approved than a new vendor.

**What breaks next:** ask "who are you?" and it answers as the base model. It has no company identity, no scope, no rules.

---

## Stage 2: Persona

**Why it exists:** the agent needs a company identity, a defined scope and consistent answering rules.

**What we add:**
- System prompt / `AGENTS.md`: name, tone, scope ("you help Gopay engineers with…").
- Answering rules: cite sources, say "I don't know" instead of guessing.
- Skills: packaged instructions for recurring tasks.

**The system so far:**
![[agent-stage-02.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> APP["Company AI app"]
>     PER["Persona and skills: name, scope, rules"] -.-> APP
>     APP --> LLM["Model API"]
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class PER new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Persona and rules | `AGENTS.md`, `CLAUDE.md`, Agent Skills (`SKILL.md`), all plain files in Git | — |
| Prompt versioning | Langfuse Prompt Management, MLflow Prompt Registry | LangSmith, PromptLayer |
| Structured output | Pydantic / Pydantic AI, Instructor | Native structured outputs / JSON schema in model APIs |

> 💡 Start with prompts in Git. Move to a prompt registry only when non-engineers need to edit them.

**What breaks next:** the persona *sounds* knowledgeable but knows nothing about the company, so it fills gaps with confident, made-up answers.

---

## Stage 3: RAG (knowledge base)

**Why it exists:** answers must be grounded in real company documents, not in what the model guesses.

**What we add:**
- Ingest docs, wikis and runbooks → chunk → embed → vector store.
- Retrieve relevant chunks per question and pass them to the model.
- **Citations** in every answer so users can verify.

**The system so far:**
![[agent-stage-03.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> APP["Company AI app"]
>     PER["Persona and skills"] -.-> APP
>     APP --> LLM["Model API"]
>     APP --> RAG["Retriever"]
>     RAG --> KB[("Vector store")]
>     DOCS["Company docs"] --> KB
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class RAG,KB,DOCS new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Document parsing | Docling, Unstructured, Apache Tika | LlamaParse, Google Document AI, Amazon Textract |
| RAG framework | LlamaIndex, Haystack, LangChain | Vertex AI RAG Engine, Bedrock Knowledge Bases, Model Studio knowledge base |
| Embeddings | BGE-M3, Qwen3-Embedding (multilingual) | Voyage AI, Cohere Embed, Gemini embeddings, Amazon Titan Embeddings |
| Vector store | pgvector, Qdrant, Weaviate, Milvus, OpenSearch / Elasticsearch | Vertex AI Vector Search, OpenSearch Serverless, Alibaba OpenSearch / AnalyticDB, Pinecone |
| Reranking | bge-reranker | Cohere Rerank, Voyage rerank |

> 💡 Hybrid search (keyword BM25 + vector) plus a reranker beats vector search alone. For Bahasa Indonesia and mixed-language docs, test multilingual embeddings on your own questions.

**What breaks next:** users don't only want answers. They want the agent to open the ticket, run the query, check the deploy.

---

## Stage 4: Tools (MCP and others)

**Why it exists:** users want the agent to *do* things, not just tell them how.

**What we add:**
- Internal systems exposed as tools through MCP servers (tickets, deploys, dashboards, queries).
- The app becomes an **orchestrator**: the model plans, calls tools, reads results, continues.

**The system so far:**
![[agent-stage-04.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> APP["Agent orchestrator: plans, calls tools"]
>     PER["Persona and skills"] -.-> APP
>     APP --> LLM["Model API"]
>     APP --> RAG["Retriever"]
>     RAG --> KB[("Vector store")]
>     DOCS["Company docs"] --> KB
>     APP --> TOOLS["MCP tools"]
>     TOOLS --> SYS["Internal systems"]
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class APP,TOOLS,SYS new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Tool protocol | MCP (official SDKs, including Go); A2A for agent-to-agent | — |
| Orchestrator | LangGraph, Claude Agent SDK, Google ADK (has Go), OpenAI Agents SDK, Microsoft Agent Framework, Pydantic AI, AWS Strands, Mastra (TS) | AWS Bedrock AgentCore, Vertex AI Agent Engine |
| Durable execution | Temporal, Argo Workflows (for batch-style agent jobs) | Temporal Cloud |
| MCP gateway / registry | IBM ContextForge, Docker MCP Gateway, Microsoft MCP Gateway, agentgateway, Kuadrant MCP gateway | Kong, Portkey, Red Hat Connectivity Link |

> 💡 MCP is now governed by the Agentic AI Foundation under the Linux Foundation, and most frameworks support it natively. Building tools as MCP servers keeps you free to swap orchestrators later.

**What breaks next:** the agent can read every document and call every tool for *any* user, including data that belongs to someone else. It can also be tricked by malicious text.

---

## Stage 5: Security (AuthN/AuthZ + Guardrails)

**Why it exists:** without it, the agent is a universal backdoor. Any user can read any document and act on any system through a well-phrased question.

**What we add:**

*Identity, checked on every request, at every layer:*
- **Gateway:** SSO authentication; RBAC/ABAC validated on every request, not only at login.
- **Retrieval:** ACL filter, so only chunks the user may see are returned.
- **Tools:** AuthZ on every call; the agent acts *on behalf of* the user with a scoped token (OAuth token exchange), never through a god-mode service account.

*Guardrails:*
- **Input:** intent/scope classifier, jailbreak detection, prompt injection detection (retrieved docs and tool results are *data, never instructions*), PII redaction.
- **Output:** sensitive data filter; blocks data leaving to destinations the user never asked for.

**The system so far:**
![[agent-stage-05.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC on every request"]
>     GW --> IG["Input guardrails: classifier, jailbreak, injection, PII redaction"]
>     IG --> APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP --> LLM["Model API"]
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store")]
>     DOCS["Company docs"] --> KB
>     APP --> TOOLS["MCP tools + per-call AuthZ, on-behalf-of token"]
>     TOOLS --> SYS["Internal systems"]
>     APP --> OG["Output guardrails: sensitive data filter"]
>     OG --> U
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class GW,IG,OG,RAG,TOOLS new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| AuthN (SSO) | Keycloak | Google Cloud Identity / Workspace, Okta, Microsoft Entra ID, Auth0 |
| AuthZ (RBAC / ReBAC) | OpenFGA, SpiceDB, OPA, Cerbos | Auth0 FGA, Permit.io |
| Delegated tokens | OAuth 2.0 Token Exchange (RFC 8693); MCP authorization spec (OAuth 2.1) | Provided by your identity provider |
| Input / output guardrails | NVIDIA NeMo Guardrails, Guardrails AI, Llama Guard 4, Llama Prompt Guard 2, LLM Guard | Amazon Bedrock Guardrails, Google Cloud Model Armor, Alibaba Cloud AI Guardrails, Azure AI Content Safety (Prompt Shields), Check Point AI Agent Security (formerly Lakera Guard) |
| PII redaction | Microsoft Presidio | Google Sensitive Data Protection (Cloud DLP), Amazon Comprehend PII |
| Red-teaming | Promptfoo, garak, PyRIT | — |

> 💡 OpenFGA documents a RAG authorization pattern: look up the documents a user may view, then pass those IDs as a metadata filter to the vector store. Off-the-shelf PII detectors don't know Indonesian identifiers (NIK, NPWP, local phone and account formats), so plan custom recognizers.

**What breaks next:** every request now carries a persona, retrieved chunks, tool definitions and guardrail calls. Multiply that by the whole company, and the model bill soars.

---

## Stage 6: Cost optimization

**Why it exists:** prompts got bigger and users got more numerous; the same model handles both "what's the wifi password policy" and "debug this Terraform drift".

**What we add:**
- **Prompt caching** (provider-side): reuse the long, stable prefix (persona, tool definitions) at lower cost. Often the biggest, safest saving.
- **Semantic response cache:** reuse answers to similar questions. **Keyed by permission scope**, never by prompt alone.
- **Model router / cascade:** small model for simple tasks, large model for complex ones; escalate when confidence is low.

**The system so far:**
![[agent-stage-06.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC"]
>     GW --> IG["Input guardrails"]
>     IG --> CACHE{"Semantic cache, keyed by permission scope"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store")]
>     DOCS["Company docs"] --> KB
>     APP --> TOOLS["MCP tools + per-call AuthZ"]
>     TOOLS --> SYS["Internal systems"]
>     APP --> ROUTER["Model router + prompt caching"]
>     ROUTER --> SM["Small model"]
>     ROUTER --> LG["Large model"]
>     APP --> OG["Output guardrails"]
>     OG --> U
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class CACHE,ROUTER,SM,LG new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Prompt caching | — | Built into the Anthropic API, Bedrock and Vertex: mark the stable prefix as cacheable |
| Semantic cache | RedisVL semantic cache, LiteLLM caching | Redis LangCache, Portkey cache |
| Model routing | LiteLLM router, RouteLLM | Not Diamond, OpenRouter |
| Async / bulk work | — | Batch APIs (Anthropic Message Batches, Bedrock batch inference, Vertex batch prediction) |

> 💡 Send non-interactive jobs (nightly summaries, bulk classification) through batch APIs, which are much cheaper than real-time calls.

**What breaks next:** with a cache, a router, retrieval and tools in the path, a bad, slow or expensive answer has a dozen possible causes, and nobody can tell which.

---

## Stage 7: Observability

**Why it exists:** you can't fix what you can't see. Every request now passes through many components, and each can fail or cost money on its own.

**What we add:**
- **End-to-end tracing** per request: prompt sent, retrieved chunks, which tools were called with which arguments, model chosen, tokens, latency, final response.
- **Cost attribution** per user, team and feature: showback/chargeback, budgets, quotas (enforced at the gateway). FinOps for AI.
- PII-redacted logs with retention rules.

**The system so far:**
![[agent-stage-07.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC, quotas"]
>     GW --> IG["Input guardrails"]
>     IG --> CACHE{"Semantic cache"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store")]
>     DOCS["Company docs"] --> KB
>     APP --> TOOLS["MCP tools + AuthZ"]
>     TOOLS --> SYS["Internal systems"]
>     APP --> ROUTER["Model router"]
>     ROUTER --> SM["Small model"]
>     ROUTER --> LG["Large model"]
>     APP --> OG["Output guardrails"]
>     OG --> U
>     OBS["Observability: traces, prompts, tool calls, tokens, cost per team"]
>     GW -.-> OBS
>     APP -.-> OBS
>     TOOLS -.-> OBS
>     ROUTER -.-> OBS
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class OBS,GW new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Telemetry standard | OpenTelemetry GenAI semantic conventions, OpenInference, OpenLLMetry | — |
| LLM tracing platform | Langfuse, Arize Phoenix, Comet Opik, MLflow Tracing | LangSmith, Datadog LLM Observability, Dynatrace (Arize AX), Braintrust, Grafana Cloud |
| Cost attribution | Gateway spend tracking (LiteLLM, Kong), OpenCost for the K8s side | Cloud billing export (FOCUS format) into BigQuery / your FinOps tool |

> 💡 Instrument with OpenTelemetry so you can change backends without re-instrumenting. Helicone went into maintenance mode after its 2026 acquisition, so avoid it for new builds.

**What breaks next:** you can now see *what* happened, but not whether it was *good*. A prompt tweak or a cheaper routing rule can quietly make answers worse.

---

## Stage 8: Evaluation

**Why it exists:** every change to a prompt, model, router or skill is a possible regression. Without evals, cutting costs in stage 6 is just guessing.

**What we add:**
- **Golden set:** real user questions with expected answers or behaviours.
- **Offline evals in CI:** run the golden set on every change.
- **LLM-as-judge** for scale, with periodic human review to keep the judge honest.
- **Judged from the user's side:** thumbs up/down, "did this solve it?", escalation rate. Bad answers are fed back into the golden set.

**The system so far:**
![[agent-stage-08.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC, quotas"]
>     GW --> IG["Input guardrails"]
>     IG --> CACHE{"Semantic cache"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store")]
>     DOCS["Company docs"] --> KB
>     APP --> TOOLS["MCP tools + AuthZ"]
>     TOOLS --> SYS["Internal systems"]
>     APP --> ROUTER["Model router"]
>     ROUTER --> SM["Small model"]
>     ROUTER --> LG["Large model"]
>     APP --> OG["Output guardrails"]
>     OG --> U
>     OBS["Observability"]
>     GW -.-> OBS
>     APP -.-> OBS
>     TOOLS -.-> OBS
>     ROUTER -.-> OBS
>     EVAL["Evaluation: golden set, LLM judge, CI regression"]
>     OBS -.->|sampled traces| EVAL
>     U -.->|thumbs up/down| EVAL
>     EVAL -.->|improves| PER
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class EVAL new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Eval framework | Promptfoo, DeepEval, Ragas (RAG metrics), Inspect AI, MLflow Evaluate | Braintrust, LangSmith, Vertex AI Gen AI evaluation, Bedrock model evaluation |
| Online evals and scores | Langfuse evals and scores, Arize Phoenix, Opik | Datadog, Dynatrace (Arize AX) |
| Human review | Langfuse annotation queues, Argilla, Label Studio | — |

> 💡 Ragas-style metrics (faithfulness, context precision) tell you whether retrieval or generation is the weak part.

**What breaks next:** quality is good *today*, but the documents underneath keep changing. The index built on launch day slowly becomes wrong.

---

## Stage 9: Knowledge freshness

**Why it exists:** a confident answer from last year's policy is worse than no answer.

**What we add:**
- **Ingestion pipeline:** incremental, triggered on change, not a one-off bulk load.
- **Source metadata:** owner, last updated, status (current/deprecated), access scope (feeds the ACL filter).
- Expire or flag stale sources; never retrieve deprecated docs.

**The system so far:**
![[agent-stage-09.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC, quotas"]
>     GW --> IG["Input guardrails"]
>     IG --> CACHE{"Semantic cache"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store + metadata")]
>     DOCS["Company docs"] --> ING["Ingestion pipeline: incremental, owner, expiry"]
>     ING --> KB
>     APP --> TOOLS["MCP tools + AuthZ"]
>     TOOLS --> SYS["Internal systems"]
>     APP --> ROUTER["Model router"]
>     ROUTER --> SM["Small model"]
>     ROUTER --> LG["Large model"]
>     APP --> OG["Output guardrails"]
>     OG --> U
>     OBS["Observability"]
>     GW -.-> OBS
>     APP -.-> OBS
>     TOOLS -.-> OBS
>     ROUTER -.-> OBS
>     EVAL["Evaluation"]
>     OBS -.-> EVAL
>     U -.->|feedback| EVAL
>     EVAL -.-> PER
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class ING,KB new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Connectors | Airbyte, LlamaIndex readers, Unstructured connectors | Bedrock Knowledge Bases / Vertex RAG Engine data sources |
| Pipeline orchestration | Argo Workflows + Argo Events, Airflow, Dagster, Temporal | Cloud Composer, Amazon MWAA |
| Change triggers | Kafka + Debezium (CDC for databases) | Pub/Sub, EventBridge, Drive / Confluence webhooks |
| Metadata / ownership | DataHub, OpenMetadata | Google Dataplex, AWS Glue Data Catalog |

> 💡 Ingestion is a plain data pipeline. Argo Workflows triggered by Argo Events (doc changed → re-chunk → re-embed → upsert) fits teams already running Argo.

**What breaks next:** now that answers are trustworthy, people trust the agent with bigger actions, and one wrong tool call can delete, send or pay.

---

## Stage 10: Human-in-the-loop

**Why it exists:** being allowed to do something (stage 5) is not the same as it being safe to do without a second look.

**What we add:**
- **Tools tiered by risk:** reads run freely; writes need confirmation; destructive or financial actions need a dry run and explicit approval.
- Idempotency keys on write tools.
- Audit trail of every action: who, what, on whose behalf, approved by whom.

**The system so far:**
![[agent-stage-10.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC, quotas"]
>     GW --> IG["Input guardrails"]
>     IG --> CACHE{"Semantic cache"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store + metadata")]
>     DOCS["Company docs"] --> ING["Ingestion pipeline"]
>     ING --> KB
>     APP --> TOOLS["MCP tools + AuthZ"]
>     TOOLS --> HITL{"Risky action?"}
>     HITL -->|no| SYS["Internal systems"]
>     HITL -->|yes| APPROVE["User confirms or dry run"]
>     APPROVE --> SYS
>     APP --> ROUTER["Model router"]
>     ROUTER --> SM["Small model"]
>     ROUTER --> LG["Large model"]
>     APP --> OG["Output guardrails"]
>     OG --> U
>     OBS["Observability"]
>     GW -.-> OBS
>     APP -.-> OBS
>     TOOLS -.-> OBS
>     ROUTER -.-> OBS
>     EVAL["Evaluation"]
>     OBS -.-> EVAL
>     U -.->|feedback| EVAL
>     EVAL -.-> PER
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class HITL,APPROVE new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Approval in the agent loop | LangGraph interrupts, Claude Agent SDK permission modes and hooks, MCP elicitation, Temporal signals | AWS Bedrock AgentCore, Vertex AI Agent Engine |
| Approval UX | Slack interactive messages (Bolt), Teams Adaptive Cards | — |
| Risk-tier policy | OPA, Cerbos | — |
| Audit trail | Append-only tables (ClickHouse, Postgres) | Cloud Audit Logs, BigQuery, CloudTrail |

**What breaks next:** the whole company now depends on one model provider. An outage or a rate limit, and the agent is down for everyone.

---

## Stage 11: Reliability

**Why it exists:** once people depend on it, the agent is production infrastructure and needs the same resilience.

**What we add:**
- **LLM gateway:** retries, timeouts, circuit breakers, fallback to other models or a backup provider.
- Graceful degradation: e.g. answer from RAG only when tools are down.

**The system so far:**
![[agent-stage-11.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC, quotas"]
>     GW --> IG["Input guardrails"]
>     IG --> CACHE{"Semantic cache"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store + metadata")]
>     DOCS["Company docs"] --> ING["Ingestion pipeline"]
>     ING --> KB
>     APP --> TOOLS["MCP tools + AuthZ"]
>     TOOLS --> HITL{"Risky action?"}
>     HITL -->|no| SYS["Internal systems"]
>     HITL -->|yes| APPROVE["User confirms"]
>     APPROVE --> SYS
>     APP --> ROUTER["Model router"]
>     ROUTER --> LLMGW["LLM gateway: retries, timeouts, fallback"]
>     LLMGW --> SM["Small model"]
>     LLMGW --> LG["Large model"]
>     LLMGW --> ALT["Backup provider"]
>     APP --> OG["Output guardrails"]
>     OG --> U
>     OBS["Observability"]
>     GW -.-> OBS
>     APP -.-> OBS
>     TOOLS -.-> OBS
>     ROUTER -.-> OBS
>     EVAL["Evaluation"]
>     OBS -.-> EVAL
>     U -.->|feedback| EVAL
>     EVAL -.-> PER
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class LLMGW,ALT new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| LLM gateway | LiteLLM, Envoy AI Gateway, agentgateway, Bifrost (Go), Apache APISIX, Portkey gateway (open-sourced 2026) | Kong AI Gateway (Konnect), Cloudflare AI Gateway, Apigee, Azure API Management, OpenRouter |
| Resilience | Envoy circuit breakers, K8s HPA for self-hosted models | Bedrock cross-region inference, provider-level fallback |

> 💡 A gateway sits on the hot path for every request, so it needs patching like any internet-facing service. LiteLLM had a SQL-injection CVE in its proxy in 2026.

**What breaks next:** long sessions overflow the context window, and users expect the agent to remember yesterday's conversation.

---

## Stage 12: Memory and context management

**Why it exists:** context windows are finite, and starting every conversation from zero frustrates users.

**What we add:**
- Summarize or compact long conversations.
- Per-user long-term memory, **scoped and permission-checked** like everything else.
- Clear retention rules and a user-facing "forget this".

**The system so far:**
![[agent-stage-12.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC, quotas"]
>     GW --> IG["Input guardrails"]
>     IG --> CACHE{"Semantic cache"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP <--> MEM["Memory: compaction, scoped per-user memory"]
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store + metadata")]
>     DOCS["Company docs"] --> ING["Ingestion pipeline"]
>     ING --> KB
>     APP --> TOOLS["MCP tools + AuthZ"]
>     TOOLS --> HITL{"Risky action?"}
>     HITL -->|no| SYS["Internal systems"]
>     HITL -->|yes| APPROVE["User confirms"]
>     APPROVE --> SYS
>     APP --> ROUTER["Model router"]
>     ROUTER --> LLMGW["LLM gateway"]
>     LLMGW --> SM["Small model"]
>     LLMGW --> LG["Large model"]
>     LLMGW --> ALT["Backup provider"]
>     APP --> OG["Output guardrails"]
>     OG --> U
>     OBS["Observability"]
>     GW -.-> OBS
>     APP -.-> OBS
>     TOOLS -.-> OBS
>     ROUTER -.-> OBS
>     EVAL["Evaluation"]
>     OBS -.-> EVAL
>     U -.->|feedback| EVAL
>     EVAL -.-> PER
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class MEM new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Memory layer | Mem0, Zep / Graphiti, Letta, Cognee, LangMem | Bedrock AgentCore Memory, Vertex AI Agent Engine Memory Bank, Anthropic memory tool, Mem0 / Zep cloud |
| Session state | Redis, Postgres (e.g. LangGraph checkpointers) | Memorystore, ElastiCache, Cloud SQL / RDS |
| Context compaction | Summarization step in the orchestrator | Provider context-management features (e.g. Anthropic context editing / compaction) |

**What breaks next:** the agent now stores conversations, memories, traces and audit logs. Legal and compliance ask where that data goes, how long it's kept, and whether it leaves the country.

---

## Stage 13: Governance and compliance

**Why it exists:** a company agent touches personal and financial data, so it must satisfy the same rules as every other system.

**What we add:**
- Vendor data agreements (zero-retention options), data residency.
- Local regulation: UU PDP; for fintech, OJK rules.
- Central audit log, retention policies.
- Approval process for new data sources and tools.

**The system so far:**
![[agent-stage-13.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC, quotas"]
>     GW --> IG["Input guardrails"]
>     IG --> CACHE{"Semantic cache"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP <--> MEM["Memory"]
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store + metadata")]
>     DOCS["Company docs"] --> ING["Ingestion pipeline"]
>     ING --> KB
>     APP --> TOOLS["MCP tools + AuthZ"]
>     TOOLS --> HITL{"Risky action?"}
>     HITL -->|no| SYS["Internal systems"]
>     HITL -->|yes| APPROVE["User confirms"]
>     APPROVE --> SYS
>     APP --> ROUTER["Model router"]
>     ROUTER --> LLMGW["LLM gateway"]
>     LLMGW --> SM["Small model"]
>     LLMGW --> LG["Large model"]
>     LLMGW --> ALT["Backup provider"]
>     APP --> OG["Output guardrails"]
>     OG --> U
>     OBS["Observability"]
>     GW -.-> OBS
>     APP -.-> OBS
>     TOOLS -.-> OBS
>     ROUTER -.-> OBS
>     EVAL["Evaluation"]
>     OBS -.-> EVAL
>     U -.->|feedback| EVAL
>     EVAL -.-> PER
>     GOV["Governance: audit log, retention, residency, UU PDP and OJK"]
>     OBS -.-> GOV
>     APPROVE -.-> GOV
>     MEM -.-> GOV
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class GOV new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Frameworks | OWASP Top 10 for LLM Applications, OWASP agentic AI guidance, NIST AI RMF, ISO/IEC 42001 | — |
| Local regulation | UU PDP (Law 27/2022), OJK rules for fintech | — |
| Data residency | Self-hosted open-weight models in-country | GCP Jakarta (asia-southeast2), AWS Jakarta (ap-southeast-3), Alibaba Cloud Indonesia. Check which models are actually served in-region. |
| Audit / SIEM | OpenSearch, Wazuh | Google SecOps, Splunk, Elastic Cloud |
| Vendor terms | — | Zero-data-retention agreements, DPAs with model providers |

> 💡 Many model APIs are not served from Jakarta regions. If strict residency is required, the realistic option may be open-weight models self-hosted in-country for sensitive workloads.

**What breaks next:** many teams now edit prompts, skills, tools and routing rules. When quality drops, nobody knows what changed or who changed it.

---

## Stage 14: Change management (everything as code)

**Why it exists:** an agent's behaviour is defined by config as much as by code, so that config needs the same discipline as code.

**What we add:**
- Prompts, personas, skills, tool definitions and routing rules **versioned and reviewed in PRs**.
- Staged rollout (canary / A-B), **gated by evals** from stage 8.
- A clear owner for each component.

**The system so far:**
![[agent-stage-14.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["User"] --> GW["Gateway: SSO, RBAC, quotas"]
>     GW --> IG["Input guardrails"]
>     IG --> CACHE{"Semantic cache"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP <--> MEM["Memory"]
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store + metadata")]
>     DOCS["Company docs"] --> ING["Ingestion pipeline"]
>     ING --> KB
>     APP --> TOOLS["MCP tools + AuthZ"]
>     TOOLS --> HITL{"Risky action?"}
>     HITL -->|no| SYS["Internal systems"]
>     HITL -->|yes| APPROVE["User confirms"]
>     APPROVE --> SYS
>     APP --> ROUTER["Model router"]
>     ROUTER --> LLMGW["LLM gateway"]
>     LLMGW --> SM["Small model"]
>     LLMGW --> LG["Large model"]
>     LLMGW --> ALT["Backup provider"]
>     APP --> OG["Output guardrails"]
>     OG --> U
>     OBS["Observability"]
>     GW -.-> OBS
>     APP -.-> OBS
>     TOOLS -.-> OBS
>     ROUTER -.-> OBS
>     EVAL["Evaluation"]
>     OBS -.-> EVAL
>     U -.->|feedback| EVAL
>     GOV["Governance"]
>     OBS -.-> GOV
>     APPROVE -.-> GOV
>     MEM -.-> GOV
>     CM["Change management: prompts, skills, tools, routing as code"]
>     EVAL -.->|gates rollout| CM
>     CM -.->|versioned release| PER
>     CM -.-> TOOLS
>     CM -.-> ROUTER
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class CM new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| GitOps and rollout | Argo CD, Flux, Argo Rollouts, Flagger | — |
| Feature flags | OpenFeature, Unleash, GrowthBook, Flagsmith | LaunchDarkly (AI Configs) |
| CI eval gates | Promptfoo / DeepEval in GitHub Actions or GitLab CI | Braintrust, LangSmith CI |
| Prompt and config registry | Git, Langfuse, MLflow Prompt Registry | LangSmith |

**What breaks next:** the system is solid, but a solid system nobody uses, or uses wrong, delivers nothing.

---

## Stage 15: Adoption (the complete system)

**Why it exists:** the value of the agent is in real usage and real outcomes, not in the architecture.

**What we add:**
- Meet users where they work: Slack, IDE, internal portal.
- Onboarding examples, "what can I ask?", a feedback channel.
- **Outcome metrics:** tickets deflected, time saved, adoption per team. Not message counts.
- **Closes the loop:** usage → feedback → evals → better agent → more usage.

**The complete system:**
![[agent-stage-15.excalidraw]]

> [!abstract]- Diagram as text (Mermaid)
> ```mermaid
> flowchart TD
>     U["Users via Slack, IDE, Portal"] --> GW["Gateway: SSO, RBAC, quotas"]
>     GW --> IG["Input guardrails: classifier, jailbreak, injection, PII"]
>     IG --> CACHE{"Semantic cache, permission-scoped"}
>     CACHE -->|hit| OG
>     CACHE -->|miss| APP["Agent orchestrator"]
>     PER["Persona and skills"] -.-> APP
>     APP <--> MEM["Memory: compaction, per-user"]
>     APP --> RAG["Retriever + ACL filter"]
>     RAG --> KB[("Vector store + metadata")]
>     DOCS["Company docs"] --> ING["Ingestion pipeline"]
>     ING --> KB
>     APP --> TOOLS["MCP tools + AuthZ, on-behalf-of"]
>     TOOLS --> HITL{"Risky action?"}
>     HITL -->|no| SYS["Internal systems"]
>     HITL -->|yes| APPROVE["User confirms or dry run"]
>     APPROVE --> SYS
>     APP --> ROUTER["Model router + prompt caching"]
>     ROUTER --> LLMGW["LLM gateway: retries, fallback"]
>     LLMGW --> SM["Small model"]
>     LLMGW --> LG["Large model"]
>     LLMGW --> ALT["Backup provider"]
>     APP --> OG["Output guardrails: sensitive data, citations"]
>     OG --> U
>     OBS["Observability: traces, cost per team"]
>     GW -.-> OBS
>     APP -.-> OBS
>     TOOLS -.-> OBS
>     ROUTER -.-> OBS
>     EVAL["Evaluation"]
>     OBS -.-> EVAL
>     U -.->|feedback| EVAL
>     GOV["Governance"]
>     OBS -.-> GOV
>     APPROVE -.-> GOV
>     MEM -.-> GOV
>     CM["Change management"]
>     EVAL -.->|gates rollout| CM
>     CM -.-> PER
>     CM -.-> TOOLS
>     CM -.-> ROUTER
>     ADOPT["Outcome metrics: time saved, tickets deflected"]
>     OBS -.-> ADOPT
>     ADOPT -.->|priorities| EVAL
>     classDef new fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#000
>     class U,ADOPT new
> ```

**Tool options** *(as of Nov 2026)*

| Need | Open source / self-host | Managed / cloud |
|---|---|---|
| Channels | Slack Bolt, Microsoft Teams, Google Chat apps; Open WebUI, LibreChat | — |
| Developer surfaces | MCP-capable IDE clients (Claude Code, Cursor, VS Code); Backstage plugin for the dev portal | — |
| Product analytics | PostHog | Amplitude, Mixpanel |
| Feedback capture | Thumbs up/down written as scores into Langfuse / your eval store | — |

### One request through the complete system
1. User asks in Slack → gateway authenticates, checks RBAC and quotas.
2. Input guardrails classify, check for jailbreaks and injection, redact PII.
3. Cache lookup within the user's permission scope.
4. Orchestrator loads persona, skills and memory, then plans.
5. Retrieves only documents the user may see; calls only tools the user may use, with the user's own token.
6. Risky actions pause for confirmation.
7. Router picks a model; the LLM gateway handles caching, retries and fallback.
8. Output guardrails filter and check citations → response to user.
9. Everything is traced, costed per team, sampled into evals and audit-logged.

---

## A starter stack (one reasonable starting point)
Biased toward a Go + Kubernetes team on GCP/AWS that prefers self-hostable, open-standard tools. A starting point to argue with, not a recommendation.

| Layer | Starter pick | Why |
|---|---|---|
| Models | Claude via Bedrock or Vertex | Existing cloud contract, IAM and billing |
| Orchestrator | LangGraph or Claude Agent SDK | Durable state and human-in-the-loop built in |
| Tools | MCP servers (Go SDK) behind an MCP gateway | Open protocol; central auth and logging |
| AuthN / AuthZ | Company SSO + OpenFGA | Documented RAG permission pattern |
| Guardrails | Cloud guardrail (Bedrock Guardrails / Model Armor) + Presidio with custom Indonesian recognizers | Managed coverage plus local PII |
| RAG | Docling → multilingual embeddings → pgvector or Qdrant + reranker | Simple to run; hybrid search |
| Ingestion | Argo Workflows + Argo Events | Already runs on K8s |
| Cache | Provider prompt caching + Redis semantic cache (permission-scoped) | Biggest savings first |
| Gateway | LiteLLM or agentgateway / Kong | Routing, fallback, spend per team |
| Observability | OpenTelemetry → self-hosted Langfuse | Open standard, open-source backend |
| Evals | Promptfoo / DeepEval in CI + Langfuse scores | Gates every change |
| Memory | Postgres / Redis first; Mem0 or Zep when needed | Avoid a new system until it pays off |
| Rollout | Argo CD + Argo Rollouts + OpenFeature flags | GitOps, staged releases |
| Channel | Slack app | Where people already are |

## Gotchas
- **Teaching order ≠ build order.** The chain is great for explaining. In production, design identity and authorization from day one, because retrofitting permissions onto a RAG index and tools is painful.
- **Permissions on retrieval leak most often.** One vector store with no ACL filter means any user can pull any document through a clever question.
- **Caches leak too.** An answer cached for a manager must never be served to an intern.
- **Guardrails on output alone aren't enough.** Prompt injection arrives through *inputs*: docs, tool results, emails.
- **No evals → no safe cost cuts.** Routing to cheaper models without evals is guessing.
- **Persona honesty.** A custom name is fine, but never let it claim to be human. Check the model vendor's terms on how it should answer a sincere "what model are you?"
- **Service accounts are a trap.** An agent with god-mode credentials turns every prompt injection into a full breach.

## Open questions
- Build vs buy for each layer (gateway, guardrails, evals, vector store)?
- Where does the agent platform team's ownership end and each tool owner's begin?
- How to set cost budgets per team without blocking adoption?
- Which models are actually available in Jakarta regions, and is that enough for workloads that must stay in-country?

## Links
- [[RAG]]
- [[MCP]]
- [[Prompt injection]]
- [[LLM evaluation]]
- [[FinOps for AI]]
- [[OAuth token exchange]]
- [[LLM gateway]]
- [[OpenFGA]]
- [[Argo Workflows]]
- [[AI Agents MOC]]
