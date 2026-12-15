---
layout: insight
title: "Marketing with AI Agents: The Claude Way vs the Hermes Way"
date: 2026-12-14
tags: [AI, Agents, Marketing]
permalink: /insights/ai-agent-marketing/
hero_image: https://ytsang.com/images/og/ai-agent-marketing.png
excerpt: "A conceptual comparison of two ways to put AI agents on a marketing campaign: rent a managed frontier model, or run a steerable open-weight model yourself. There are no measurements here, only the trade-offs each approach should bring."
---

> This is a conceptual analysis. I have not run either approach on a campaign, so the post has no case study and no results. It argues from how each kind of tool is built and sold, and the last section says what a real test would have to measure.

## Marketing is agent-shaped work

Take the verbs of a marketing campaign: research the audience, watch the conversation, draft many variants, localise them, schedule them, measure what happened, adjust. The work is repetitive, uses many tools, runs to deadlines, and nearly every step produces or reads text.

That fits LLM agents with tools well: one that queries your analytics, one that drafts and revises copy against a brand guide, one that watches mentions and drafts responses, one that assembles the Monday report nobody wants to write. Pasting briefs into a chatbot gets you none of that.

The choice underneath is whether to rent a managed frontier model or run a steerable open model yourself. I'll call these the Claude way and the Hermes way, after the tools that best represent each. Hermes here means the open-weight line from Nous Research. Hermes 4 came out in August 2025 ([Nous Research announcement](https://forum.nousresearch.com/t/nous-research-presents-hermes-4-our-latest-line-of-open-source-models/270)), and the line has moved on since, so check their site for the current model before building on a specific one.

## The Claude way: rent the frontier

This means building on a managed frontier model through its agent tooling: the Claude Agent SDK, MCP connectors into your marketing stack (CMS, analytics, ad platforms, social schedulers), and computer use for tools that have no API.

```python
# Sketch only. analytics_server and cms_server stand in for your own MCP servers.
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

The case for it is judgement on long, multi-step work. "Analyse, then decide, then draft, then check against the brand guide" is the kind of run where larger models are generally expected to drop fewer steps, make fewer tool-call mistakes and follow instructions better over long contexts. I have not measured that here. Copy quality, especially bilingual copy where tone has to survive translation, is the other usual argument, and it is easy to test by putting drafts side by side. MCP turns the connectors to analytics, CMS and ad platforms into configuration, with no GPUs or serving stack to run. The model's own guardrails also stop the worst failures, such as slurs or harmful claims, before a human sees a draft, though off-brand or plain wrong copy still needs a person to catch it.

The costs are the usual ones for a rented model. Pricing is per token, so bursty creative work is cheap and always-on work, such as round-the-clock social listening or comment triage, adds up quickly. Briefs, performance data and unreleased product details go to a vendor API, and enterprise agreements reduce that concern without removing it. Safety training flattens edgy voices, so a campaign that wants an irreverent, slightly chaotic brand voice may find the model pulling copy back toward polite. And rate limits, model deprecations and price changes all come from someone else's roadmap.

## The Hermes way: own the model

This means running an open-weight, deliberately steerable model on your own hardware, inside your own agent scaffolding. Nous Research's Hermes line is the obvious example.

```bash
# Serve an open-weight Hermes model (Hermes 4 70B, the version this post names as of December 2026;
# check Nous Research for the current model before copying this)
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

Hermes-family models are trained to follow the system prompt closely, so the brand voice you write is the voice you should get, including registers a safety-tuned frontier model resists, and fine-tuning on your own copy archive puts that voice into the weights. On your own hardware, nothing leaves your infrastructure, which for unannounced products or client NDAs can settle the question on its own. If you rent GPUs from a cloud provider instead, your prompts sit on that provider's machines, so the data question moves to the rental contract and is no longer settled by the model choice. Either way a GPU box, owned or rented by the hour, costs the same at 3 a.m. as at noon, so always-on listening and high-volume variant generation should get much cheaper under sustained load. And the model never changes under you mid-campaign.

The costs fall on you. You are the platform team: serving, monitoring, context management and tool-calling glue are built from open components and maintained by you. The worry about reasoning is the usual one. On a single draft you may not be able to tell the difference, but on long multi-step runs a smaller open model is more likely to skip steps, malform tool calls or write a confident wrong summary, and you would compensate with smaller steps, more validation and more retries. You also own the guardrails. A very obedient model will follow a bad prompt straight into a public mistake in your brand's name, so content filters, human approval gates and audit logs become your job.

## Head to head

<table>
<caption>Expected differences between the two approaches. These are assumptions, not measurements.</caption>
<thead><tr>
<th scope="col">Criterion</th>
<th scope="col">Claude way</th>
<th scope="col">Hermes way</th>
</tr></thead>
<tbody>
<tr>
<th scope="row">Model quality (long agentic runs)</th>
<td>Expected to be stronger</td>
<td>Expected to need scaffolding</td>
</tr>
<tr>
<th scope="row">Copy quality ceiling</th>
<td>Frontier</td>
<td>High with fine-tuning</td>
</tr>
<tr>
<th scope="row">Persona steerability</th>
<td>Bounded by safety training</td>
<td>Near-total</td>
</tr>
<tr>
<th scope="row">Data residency</th>
<td>Vendor API (enterprise terms)</td>
<td>On-prem, or the GPU host's terms if rented</td>
</tr>
<tr>
<th scope="row">Cost shape</th>
<td>Per token: cheap bursts, pricey always-on</td>
<td>Fixed infra: pricey idle, cheap at volume</td>
</tr>
<tr>
<th scope="row">Plumbing</th>
<td>MCP / Agent SDK, mostly config</td>
<td>DIY from open components</td>
</tr>
<tr>
<th scope="row">Brand safety</th>
<td>Baseline built in</td>
<td>Your responsibility</td>
</tr>
<tr>
<th scope="row">Ops burden</th>
<td>Close to none</td>
<td>Real MLOps</td>
</tr>
<tr>
<th scope="row">Best at</th>
<td>Strategy, analysis, complex multi-step work</td>
<td>Voice-heavy volume work, sensitive data, 24/7 listening</td>
</tr>
</tbody></table>

Every cell is an expectation from how the tools are built, not a result from a test.

## A split pipeline, as a hypothesis

If both sets of strengths are real, the natural design is to split the work. Frontier judgement goes where reasoning is the bottleneck: campaign strategy, audience analysis, the weekly performance read and the long runs that pull numbers, interpret them and draft the report. Owned weights go where voice and volume matter most: high-volume variant generation in the brand voice and always-on social listening. A human editor approves before anything is posted.

<figure class="post-figure"><img src="/images/posts/marketing-agent-split.svg" width="760" height="300" decoding="async" loading="lazy" alt="Diagram of a hypothetical split pipeline. A rented frontier model handles strategy and audience analysis, the weekly performance read and long multi-tool runs. A self-hosted open-weight model handles high-volume variants in the brand voice and always-on social listening. Both feed a human editor who approves before anything is posted."><figcaption>The split as a drawing. It is a hypothesis, not something I have tested.</figcaption></figure>

If the campaign's bottleneck is judgement and you would rather ship this quarter than build a platform, the Claude way alone is the simpler start. If the constraint is a voice that must not be flattened, workloads where token pricing bites, or briefs that legally cannot leave the building, the Hermes way is the one to look at.

## What a real test would have to measure

To settle any of this you would run the same bilingual campaign brief through both set-ups and compare them on the share of drafts that human editors accept, how consistent the voice stays across English and Chinese, how often a tool call fails per agent run, the cost per accepted asset, and the turnaround from brief to scheduled post.

I have not done that, so I cannot say which side the numbers would favour. The open question is whether the reasoning gap on long runs is small enough that the cheaper always-on side makes up for it, and only a campaign's own data can answer that.

## Sources

- [Nous Research announcement of Hermes 4](https://forum.nousresearch.com/t/nous-research-presents-hermes-4-our-latest-line-of-open-source-models/270), August 2025.
- [Hermes-4-70B model repository](https://huggingface.co/NousResearch/Hermes-4-70B) on Hugging Face, the model named in the serving example.
- [claude-agent-sdk on PyPI](https://pypi.org/project/claude-agent-sdk/), the package in the first code sketch.
- [Model Context Protocol](https://modelcontextprotocol.io/), the connector standard the first sketch refers to.
- [vLLM documentation](https://docs.vllm.ai/), the serving tool in the second sketch.

Every comparison in the table is an expectation from how these tools are built and sold. None of these sources measures marketing work.
