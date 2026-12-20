# bulletproofsoftware-ai

**Open-source infrastructure for building reliable, governed, self-hostable AI-agent systems.**

A suite of composable, self-hosted building blocks for AI agents — persistent memory,
multi-agent orchestration, governance, compliance, authorization and runtime security,
and the developer tooling that ties them together. The services are self-hosted; the
plugins run inside Claude Code.

🌐 [bulletproofsoftware.ai](https://bulletproofsoftware.ai)

---

## 🚀 Install

| Repo | What it does |
|------|--------------|
| [bulletproofsoftware](https://github.com/BulletproofSoftwareAI/bulletproofsoftware) | Bulletproof Software services as one private Docker Compose stack; only the front door is published, on local port 8080. |
| [bulletproof-marketplace](https://github.com/BulletproofSoftwareAI/bulletproof-marketplace) | The Claude Code plugin marketplace for Bulletproof Software. |

## 🎼 Orchestration

| Repo | What it does |
|------|--------------|
| [bulletproof-conductor-dev](https://github.com/BulletproofSoftwareAI/bulletproof-conductor-dev) | Multi-agent workflow orchestrator with phase gates checked by code, requirement tracking and saved state. |
| [bulletproof-conductor-kernel](https://github.com/BulletproofSoftwareAI/bulletproof-conductor-kernel) | An orchestration kernel for multi-agent workflows in Claude Code, not tied to any one domain. |
| [bulletproof-orchestrator](https://github.com/BulletproofSoftwareAI/bulletproof-orchestrator) | A lightweight orchestrator posture for Claude Code, built around three delegated subagents. |

## 🛡️ Governance, Security & Compliance

| Repo | What it does |
|------|--------------|
| [bulletproof-validation-gate](https://github.com/BulletproofSoftwareAI/bulletproof-validation-gate) | A Claude Code Stop hook that refuses unverified "done" claims from an AI coding assistant. |
| [bulletproof-governance-plugin](https://github.com/BulletproofSoftwareAI/bulletproof-governance-plugin) | An agent-governance framework for Claude Code: identity, trust, audit, policy and memory governance. |
| [bulletproof-context-guard](https://github.com/BulletproofSoftwareAI/bulletproof-context-guard) | Measures where your context window goes and warns before you run out. |
| [bulletproof-runtime-security](https://github.com/BulletproofSoftwareAI/bulletproof-runtime-security) | Runtime security and SOC2-style evidence for AI agents: identity, behavior, threats and memory integrity. |
| [bulletproof-authz-broker](https://github.com/BulletproofSoftwareAI/bulletproof-authz-broker) | Decides and enforces what an authenticated agent may do, with a signed record of every decision. |
| [bulletproof-agentxdr](https://github.com/BulletproofSoftwareAI/bulletproof-agentxdr) | Agent Extended Detection and Response, formerly AgentDR. |
| [bulletproof-compliance](https://github.com/BulletproofSoftwareAI/bulletproof-compliance) | A central compliance system for a team developing many projects, including with AI coding agents. |
| [bulletproof-codehardener](https://github.com/BulletproofSoftwareAI/bulletproof-codehardener) | Runs 69 security, quality and testing analyzers behind one interface that AI coding agents can call through MCP. |

## 🧠 Memory & Knowledge

| Repo | What it does |
|------|--------------|
| [bulletproof-memory](https://github.com/BulletproofSoftwareAI/bulletproof-memory) | Self-hosted memory system for AI agents: an MCP server, a web dashboard and scheduled maintenance workflows. |
| [bulletproof-process-knowledge-mcp](https://github.com/BulletproofSoftwareAI/bulletproof-process-knowledge-mcp) | An MCP server that exposes a Qdrant collection of process knowledge through three tools. |
| [bulletproof-markdown-for-agents](https://github.com/BulletproofSoftwareAI/bulletproof-markdown-for-agents) | A self-hosted proxy that turns web pages and documents into clean Markdown for AI agents. |
| [bulletproof-docs-portal](https://github.com/BulletproofSoftwareAI/bulletproof-docs-portal) | A small local web app for browsing project documentation and exporting it as PDF. |

## 🔌 Agent Infrastructure

| Repo | What it does |
|------|--------------|
| [bulletproof-a2a-gateway](https://github.com/BulletproofSoftwareAI/bulletproof-a2a-gateway) | A gateway that lets one software agent call another, with caller checks, rate limits and an audit record. |
| [bulletproof-event-router](https://github.com/BulletproofSoftwareAI/bulletproof-event-router) | Central event dispatcher: receives events, matches routing rules, fans out to n8n, state or actions. |
| [bulletproof-metrics-engine](https://github.com/BulletproofSoftwareAI/bulletproof-metrics-engine) | Turns an event stream into outcome metrics and demand forecasts. |
| [bulletproof-agent-economics](https://github.com/BulletproofSoftwareAI/bulletproof-agent-economics) | Cost metering, budget monitoring, model routing and chargeback for multi-agent systems. |

---

## Getting started

**[bulletproofsoftware](https://github.com/BulletproofSoftwareAI/bulletproofsoftware)** installs the whole suite
as one Docker Compose stack; its `docs/install.md` walks through a release install. Each
component repository also ships its own README for running it on its own.

The component repositories are licensed **Apache-2.0**.
