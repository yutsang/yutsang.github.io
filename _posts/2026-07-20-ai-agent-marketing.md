---
layout: insight
title: "Marketing with AI Agents: The Claude Way vs the Hermes Way"
date: 2026-07-20
published: false   # HOLD: flip to true (and refresh the date) when the case-study results are in
tags: [AI, Agents, Marketing]
permalink: /insights/ai-agent-marketing/
thumbnail: https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=2000&q=90&auto=format&fit=crop
excerpt: "Two very different ways to put AI agents to work on a marketing campaign: rent a managed frontier agent (the Claude way) or own a steerable open-weight model (the Hermes way). A working comparison, grounded in a live campaign, of what each buys you and what each costs you."
---

> **A living write-up.** This article runs alongside a real, ongoing campaign, and the case-study sections below are being filled in and corrected as the campaign produces data. Sections marked *[in progress]* will change. See the revision log at the end.

## Marketing is agent-shaped work

Strip a marketing campaign down to its verbs and you get: research the audience, watch the conversation, draft many variants, localize them, schedule them, measure what happened, and adjust. It's repetitive, multi-tool, deadline-driven, and every step either produces text or reads text.

That is close to a textbook definition of work suited to LLM agents, meaning agents with tools: one that queries your analytics, one that drafts and revises copy against a brand guide, one that watches mentions and drafts responses, one that assembles the Monday report nobody wants to write. Pasting briefs into a chatbot gets you none of that.

By 2026 the interesting question is an architecture choice most teams stumble into without noticing they're making it: **do you rent a managed frontier agent, or own a steerable open model?** I'll call these the **Claude way** and the **Hermes way**, after the tools that best embody each philosophy.

## The Claude way: rent the frontier

The Claude approach means building on a managed frontier model through its agent tooling: the Claude Agent SDK, MCP connectors into your marketing stack (CMS, analytics, ad platforms, social schedulers), and computer use where needed for tools that have no API.

```python
# pip install claude-agent-sdk
from claude_agent_sdk import query, ClaudeAgentOptions

options = ClaudeAgentOptions(
    system_prompt=open("brand_voice.md").read(),
    mcp_servers={"analytics": analytics_server, "cms": cms_server},
    allowed_tools=["mcp__analytics__*", "mcp__cms__draft_post"],
)

async for message in query(
    prompt="Pull last week's engagement by channel, then draft three "
           "Instagram variants for the July drop, HK bilingual.",
    options=options,
):
    ...
```

What you're buying:

- **Frontier judgment.** Long-horizon, multi-step campaign work ("analyze, then decide, then draft, then check against the brand guide") is where frontier models are simply more reliable. Fewer dropped steps, fewer tool-call fumbles, better instruction-following over long contexts.
- **Writing quality.** For the copy itself, especially bilingual work where tone has to survive translation, the gap to frontier models is still easy to see when you put drafts side by side.
- **Turnkey plumbing.** MCP turns the connectors to your analytics, CMS and ad platforms into configuration work. No GPUs, no serving stack, no model ops.
- **Brand safety by default.** The model's own guardrails stop the worst failures, such as slurs or harmful claims, before a human sees the draft. Off-brand or plain wrong copy still needs a human.

What it costs you:

- **Per-token economics.** Bursty creative work is cheap. Always-on work, such as social listening or comment triage running 24/7, meters up fast.
- **Data residency.** Briefs, performance data, and unreleased product details go to a vendor API. Enterprise agreements mitigate this; they don't make it disappear.
- **Bounded persona.** Safety training flattens edgy voices. If the campaign calls for irreverent, borderline-chaotic brand energy, you will feel the model gently pulling copy back toward polite.
- **Dependency.** Rate limits, model deprecations, price changes: someone else's roadmap is load-bearing for your stack.

## The Hermes way: own the model

The Hermes approach means running an open-weight, deliberately steerable model (Nous Research's Hermes line is the archetype) on your own hardware, wrapped in your own agent scaffolding.

```bash
# Serve an open-weight Hermes model locally
vllm serve NousResearch/Hermes-4-70B --max-model-len 32768
```

```python
# The system prompt is law; persona lives entirely in your hands
messages = [
    {"role": "system", "content": BRAND_PERSONA + TOOL_SPEC},
    {"role": "user", "content": "Draft five tweet variants for the drop. "
                                "Keep the playful, slightly chaotic energy."},
]
```

What you're buying:

- **Total persona control.** Hermes-family models are trained to treat the system prompt as law. The brand voice you write is the brand voice you get, including registers a safety-tuned frontier model resists. Fine-tune on your own copy archive and the voice becomes *yours* in the weights.
- **Data sovereignty.** Nothing leaves your infrastructure. For campaigns with unannounced products or client NDAs, this alone can decide it.
- **Flat-rate economics.** A rented GPU box costs the same at 3 a.m. as at noon. Always-on listening and high-volume variant generation get much cheaper at sustained load.
- **Version stability.** The model never changes under you mid-campaign. Reproducibility is a `sha256`, not a changelog.

What it costs you:

- **You are the platform team.** Serving, monitoring, context management and tool-calling glue are assembled from open components and maintained by you.
- **A reasoning gap.** On single drafts you'll often struggle to tell the difference. On long multi-step agent runs, the smaller open model drops more balls. It skips steps, malforms tool calls and writes confident wrong summaries. You compensate with tighter scaffolding: smaller steps, more validation, more retries.
- **You own the guardrails.** A maximally obedient model will follow a bad prompt off a cliff, in public, in your brand's name. The safety layer a frontier vendor bundles is now a system *you* must design: content filters, human gates, audit logs.

## Head to head

| | **Claude way** | **Hermes way** |
|---|---|---|
| Model quality (long agentic runs) | Strongest | Good, needs scaffolding |
| Copy quality ceiling | Frontier | High with fine-tuning |
| Persona steerability | Bounded by safety training | Near-total |
| Data residency | Vendor API (enterprise terms) | Fully on-prem |
| Cost shape | Per token: cheap bursts, pricey always-on | Fixed infra: pricey idle, cheap at volume |
| Plumbing | MCP / Agent SDK, mostly config | DIY from open components |
| Brand safety | Baseline built in | Your responsibility |
| Ops burden | ~None | Real MLOps |
| Best at | Strategy, analysis, complex multi-step work | Voice-heavy volume work, sensitive data, 24/7 listening |

## Case study: a live bilingual campaign *[in progress]*

This is the live part of the article. The campaign is a real one we're running agents against right now; numbers and verdicts land here as they firm up.

**Setup.** The campaign is bilingual (EN / 中文) social-first marketing with a distinctive, playful brand voice. The working hypothesis is a split pipeline that plays each approach to its strength:

- **Claude side**: campaign strategy, audience analysis, weekly performance reads, and the long multi-tool runs (pull numbers → interpret → recommend → draft the report).
- **Hermes side**: high-volume voice-locked variant generation and always-on social listening, where persona fidelity and flat-rate economics matter most.

**What we're measuring.** Draft acceptance rate by human editors, voice-consistency scores across languages, tool-call failure rates per agent run, cost per accepted asset, and turnaround time from brief to scheduled post.

**Early observations.** *[To be filled in as the campaign runs. First results expected within the first two sprint cycles.]*

**Corrections to the framework above.** *[Reserved. Where the campaign contradicts the theory, the theory gets edited, and the change is logged below.]*

## The decision framework, for now

Pending real numbers from the campaign, the working rules:

1. **Default to the Claude way** if your bottleneck is judgment: strategy, analysis, complex multi-step automation, and you'd rather ship this quarter than build a platform.
2. **Go the Hermes way** when the constraint is voice, volume, or data: an edgy persona that must not be flattened, always-on workloads where token pricing bites, or briefs that legally cannot leave the building.
3. **The split pipeline is probably the answer.** Use frontier judgment where reasoning is the bottleneck and owned weights where voice and volume are. The campaign's numbers will test exactly this.

## Revision log

- **2026-07-20**: Initial framework published. Case study opened, awaiting first campaign data.

