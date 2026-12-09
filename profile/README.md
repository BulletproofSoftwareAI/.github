# bulletproofsoftware-ai

**Open-source infrastructure for building reliable, governed, self-hostable AI-agent systems.**

A suite of composable, self-hosted building blocks for AI agents — persistent memory,
multi-agent orchestration, governance and runtime security, an agent data plane, and
the developer tooling that ties them together. Everything runs on your own
infrastructure.

🌐 [bulletproofsoftware.ai](https://bulletproofsoftware.ai)

---

## 🧠 Memory

| Repo | What it does |
|------|--------------|
| [**bulletproof-memory**](https://github.com/bulletproofsoftware-ai/bulletproof-memory) | Persistent, tiered memory for AI agents — an MCP server with semantic recall over Qdrant + Postgres. Includes the web dashboard and the turnkey stack. |
| [bulletproof-process-knowledge-mcp](https://github.com/bulletproofsoftware-ai/bulletproof-process-knowledge-mcp) | MCP server exposing a process-knowledge Qdrant collection: semantic query, exact lookup, record validation. |

## 🎼 Orchestration

| Repo | What it does |
|------|--------------|
| [bulletproof-conductor-kernel](https://github.com/bulletproofsoftware-ai/bulletproof-conductor-kernel) | Domain-agnostic multi-agent orchestration kernel: tier classification, agent dispatch, gate enforcement, state persistence. |
| [bulletproof-conductor-dev](https://github.com/bulletproofsoftware-ai/bulletproof-conductor-dev) | The dev-domain workflow orchestrator built on the kernel — tiered pipelines with programmatically enforced verification gates. |
| [bulletproof-event-router](https://github.com/bulletproofsoftware-ai/bulletproof-event-router) | Central event router: validate, route, and dispatch events to n8n webhooks, state, and actions, with a dead-letter queue. |
| [bulletproof-metrics-engine](https://github.com/bulletproofsoftware-ai/bulletproof-metrics-engine) | Outcome metrics and predictive scaling from an event stream. |

## 🛡️ Governance, Security & Compliance

| Repo | What it does |
|------|--------------|
| [bulletproof-governance-plugin](https://github.com/bulletproofsoftware-ai/bulletproof-governance-plugin) | Agent governance framework: identity manifests, trust broker, audit bus, policy engine, memory governor. |
| [bulletproof-runtime-security](https://github.com/bulletproofsoftware-ai/bulletproof-runtime-security) | Runtime security + SOC2 evidence for agents: identity, behavioral monitoring, threat detection, memory integrity. |
| [bulletproof-authz-broker](https://github.com/BulletproofSoftwareAI/bulletproof-authz-broker) | Agent authorization control plane: decides what an authenticated agent may do (four-axis grants, delegation, brokered credentials) and keeps a signed, hash-chained record of every decision. The A2A gateway enforces it. |
| [bulletproof-codehardener](https://github.com/bulletproofsoftware-ai/bulletproof-codehardener) | Code assurance platform: multi-tool security scanning, quality scoring, and hardening (MCP + dashboard). |
| [bulletproof-validation-gate](https://github.com/bulletproofsoftware-ai/bulletproof-validation-gate) | A Claude Code Stop hook that adversarially verifies completion claims and blocks unsupported "done" claims. |
| [bulletproof-compliance-portal](https://github.com/bulletproofsoftware-ai/bulletproof-compliance-portal) | Compliance & governance portal: DSR management, audit explorer, evidence packages, gate decisions, regulatory reports. |
| [bulletproof-compliance-service](https://github.com/bulletproofsoftware-ai/bulletproof-compliance-service) | Compliance backend: source-of-truth compliance data, JWKS signing, tamper-evident audit chain. |
| [bulletproof-compliance-jobs](https://github.com/bulletproofsoftware-ai/bulletproof-compliance-jobs) | Scheduled compliance jobs: data retention, DSR cascades, Merkle-chained audit signing. |

## 🔌 Agent Infrastructure

| Repo | What it does |
|------|--------------|
| [bulletproof-a2a-gateway](https://github.com/bulletproofsoftware-ai/bulletproof-a2a-gateway) | Agent-to-agent gateway: authenticated, rate-limited, audited capability invocation with an MCP bridge. |
| [bulletproof-agentic-data-plane](https://github.com/bulletproofsoftware-ai/bulletproof-agentic-data-plane) | A governed data plane for agents: GraphQL + REST with classification, access control, and audit. |
| [bulletproof-conductor-data-pipeline](https://github.com/bulletproofsoftware-ai/bulletproof-conductor-data-pipeline) | Data pipeline with masking/anonymization, JSON-schema contracts, lineage, and human approval gates. |
| [bulletproof-agent-economics](https://github.com/bulletproofsoftware-ai/bulletproof-agent-economics) | Cost metering, budget enforcement, model routing, and chargeback for multi-agent systems. |

## 🧰 Tooling

| Repo | What it does |
|------|--------------|
| [bulletproof-context-guard](https://github.com/bulletproofsoftware-ai/bulletproof-context-guard) | Claude Code plugin that measures where your context window goes — per-compartment usage over MCP, plus 4-tier escalation as the window fills. |
| [bulletproof-docs-portal](https://github.com/bulletproofsoftware-ai/bulletproof-docs-portal) | Minimal web app to browse and PDF-export project documentation. |

---

## Getting started

Most services are self-hostable via Docker and ship with an `.env.example` and a
README. The **[memory system](https://github.com/bulletproofsoftware-ai/bulletproof-memory)**
is a good place to start — one clone + `./install.sh` brings up the full stack.

All repositories are licensed **Apache-2.0**.
