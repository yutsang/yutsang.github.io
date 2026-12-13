---
layout: insight
title: "Marketing with AI Agents: The Claude Way vs the Hermes Way"
date: 2026-07-20
published: false   # HOLD: flip to true (and refresh the date) when the case-study results are in
tags: [AI, Agents, Marketing]
permalink: /insights/ai-agent-marketing/
thumbnail: https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=2000&q=90&auto=format&fit=crop
excerpt: "Two ways to put AI agents to work on a marketing campaign: rent a managed frontier agent (the Claude way) or run a steerable open-weight model yourself (the Hermes way). What each gives you and what each costs."
---

<!-- DRAFT NOTE: the case study section below has no campaign data yet. Do not publish until it has real results (acceptance rates, costs, failure rates). Do not fill it with estimates. -->

> This write-up runs alongside a real campaign. The case-study section is filled in as the campaign produces data, and sections marked *[in progress]* will change. See the revision log at the end.

## Marketing is agent-shaped work

Take the verbs of a marketing campaign: research the audience, watch the conversation, draft many variants, localise them, schedule them, measure what happened, adjust. The work is repetitive, uses many tools, runs to deadlines, and nearly every step produces or reads text.

That fits LLM agents with tools well: one that queries your analytics, one that drafts and revises copy against a brand guide, one that watches mentions and drafts responses, one that assembles the Monday report nobody wants to write. Pasting briefs into a chatbot gets you none of that.

The real decision is one most teams make without noticing: rent a managed frontier agent, or run a steerable open model yourself. I'll call these the Claude way and the Hermes way, after the tools that best represent each.

## The Claude way: rent the frontier

This means building on a managed frontier model through its agent tooling: the Claude Agent SDK, MCP connectors into your marketing stack (CMS, analytics, ad platforms, social schedulers), and computer use for tools that have no API.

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

The main thing you get is judgement on long, multi-step work. "Analyse, then decide, then draft, then check against the brand guide" is where frontier models drop fewer steps, fumble fewer tool calls and follow instructions better over long contexts. The copy is better too, especially bilingual copy where tone has to survive translation; put drafts side by side and the gap is easy to see. MCP turns the connectors to analytics, CMS and ad platforms into configuration, with no GPUs or serving stack to run. The model's own guardrails also stop the worst failures, such as slurs or harmful claims, before a human sees a draft, though off-brand or plain wrong copy still needs a person to catch it.

The costs:

- Per-token pricing. Bursty creative work is cheap; always-on work such as round-the-clock social listening or comment triage adds up quickly.
- Data residency. Briefs, performance data and unreleased product details go to a vendor API. Enterprise agreements reduce the concern but do not remove it.
- A bounded persona. Safety training flattens edgy voices. If the campaign wants an irreverent, slightly chaotic brand voice, you will feel the model pulling copy back toward polite.
- Dependency. Rate limits, model deprecations and price changes all come from someone else's roadmap.

## The Hermes way: own the model

This means running an open-weight, deliberately steerable model (Nous Research's Hermes line is the obvious example) on your own hardware, inside your own agent scaffolding.

```bash
# Serve an open-weight Hermes model locally
vllm serve NousResearch/Hermes-4-70B --max-model-len 32768
```

```python
# The system prompt sets the persona; nothing else overrides it
messages = [
    {"role": "system", "content": BRAND_PERSONA + TOOL_SPEC},
    {"role": "user", "content": "Draft five tweet variants for the drop. "
                                "Keep the playful, slightly chaotic energy."},
]
```

Hermes-family models are trained to follow the system prompt closely, so the brand voice you write is the voice you get, including registers a safety-tuned frontier model resists, and fine-tuning on your own copy archive puts that voice into the weights. Nothing leaves your infrastructure, which for unannounced products or client NDAs can settle the question on its own. A rented GPU box costs the same at 3 a.m. as at noon, so always-on listening and high-volume variant generation get much cheaper under sustained load. And the model never changes under you mid-campaign.

The costs:

- You are the platform team. Serving, monitoring, context management and tool-calling glue are built from open components and maintained by you.
- A reasoning gap. On single drafts you often cannot tell the difference. On long multi-step runs the smaller open model skips steps, malforms tool calls and writes confident wrong summaries, and you compensate with smaller steps, more validation and more retries.
- You own the guardrails. A very obedient model will follow a bad prompt straight into a public mistake in your brand's name. Content filters, human approval gates and audit logs become your job.

## Head to head

| | Claude way | Hermes way |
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

The campaign is a real one we are running agents against; numbers and conclusions go here once they exist.

Setup: a bilingual (English and Chinese), social-first campaign with a distinctive, playful brand voice. The working hypothesis is a split pipeline. The Claude side handles campaign strategy, audience analysis, weekly performance reads and the long multi-tool runs (pull numbers, interpret, recommend, draft the report). The Hermes side handles high-volume variant generation in the brand voice and always-on social listening, where persona fidelity and flat-rate costs matter most.

What we are measuring: draft acceptance rate by human editors, voice consistency across languages, tool-call failure rate per agent run, cost per accepted asset, and turnaround from brief to scheduled post.

Early observations: *[To be filled in from campaign data.]*

Corrections to the framework above: *[Reserved. Where the campaign contradicts the theory, the theory gets edited and the change is logged below.]*

## Working rules until the numbers are in

1. Start with the Claude way if your bottleneck is judgement (strategy, analysis, complex multi-step automation) and you would rather ship this quarter than build a platform.
2. Go the Hermes way when the constraint is voice, volume or data: a persona that must not be flattened, always-on workloads where token pricing bites, or briefs that legally cannot leave the building.
3. A split pipeline is probably the answer: frontier judgement where reasoning is the bottleneck, owned weights where voice and volume are. The campaign is meant to test exactly this.

## Revision log

- 2026-07-20: Framework drafted. Case study opened, awaiting first campaign data.
