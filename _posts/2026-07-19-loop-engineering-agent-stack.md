---
layout: insight
title: "Loop Engineering: The Stack Above Prompting"
date: 2026-07-19
tags: [AI, Agents, Engineering]
permalink: /insights/loop-engineering-agent-stack/
thumbnail: https://images.unsplash.com/photo-1606778303039-9fc1488b1d8a?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1606778303039-9fc1488b1d8a?w=2000&q=90&auto=format&fit=crop
excerpt: "In June 2026 the vocabulary for building AI agents shifted again, from context engineering to \"loop engineering.\" A field note on what changed, where the frontier model race stands, and the habits that make agents worth running unattended."
---

## The vocabulary keeps shifting, and the shifts mean something

Every few months the AI engineering community renames the hard part of building agents. First it was "prompt engineering." Then, as agents started calling tools and carrying multi-turn state, "context engineering" took over: managing everything the model sees, beyond what you type. In June 2026 the term shifted again. Peter Steinberger argued the real skill had moved from prompting agents to designing their *loops*, and a day later Addy Osmani gave the idea a name, **loop engineering**, and a structure that stuck.

None of the old terms became wrong. Think of it as four layers, each wrapping the one before it and each still real:

1. **Prompt engineering**: the words you send.
2. **Context engineering**: everything the model sees in a turn, including the system prompt, tool definitions, retrieved data and message history.
3. **Harness engineering**: the environment the agent runs in, meaning which tools exist, what permissions they carry and what's sandboxed.
4. **Loop engineering**: the repeating cycle that drives the agent toward a goal across *many* turns, restarts and context resets.

By the end of June the big labs had written it up. Anthropic published "Getting Started With Loops", and OpenAI and Google DeepMind followed with their own framings, OpenAI's built around the Codex agent loop. Three labs converging on the same abstraction within weeks usually means the abstraction tracks something real.

## What a "loop" actually buys you

The core insight is almost too simple to sound important: **a long-running agent session degrades.** The context window fills up with old reasoning, dead ends, stale file contents and half-finished plans, and the agent's judgment gets worse the fuller and staler that window gets, even though the model itself hasn't changed.

The fix the community has settled on is **structured restarts**. A bigger context window only delays the problem. The pattern nicknamed "Ralph" makes this concrete: run a coding agent inside a plain while-loop. Feed it the same prompt against a written spec, let it do one unit of work and commit it, then throw that context away and start a fresh instance with the identical prompt, which reads the current state from disk. The intelligence comes from a clear spec, a verifiable outcome, and an external state file (usually just the git history) that survives the reset. No single session has to be clever.

Anthropic's own framing breaks loops into four rungs of increasing autonomy: **turn-based** (one exchange, human re-engages each time), **goal-based** (agent runs until a defined condition is met), **time-based** (agent runs on a schedule, checking in on its own state), and **proactive** (agent notices something needs doing without being asked). Most of what people call "an agent" today is still turn-based or goal-based; time-based and proactive loops are where the frontier is actually moving, and where most of the failure modes live too.

A few practical points come up in most serious writeups on this:

- **Goals must be verifiable.** "Make the tests pass" is a loop. "Make the code better" has no stopping condition, so the loop either runs forever or stops at an arbitrary point. The more abstract the goal, the more expensive and unpredictable the loop becomes.
- **Guard against the model's own optimism.** LLMs tend to declare victory when they feel done, whether or not the criteria are met. A **stop hook** closes that gap. It intercepts the agent's attempt to exit, checks that tests are green and coverage and type checks pass, and hands the task back if they aren't. Without one, "the agent said it's done" and "the agent is actually done" quietly become two different claims.
- **Start with ReAct, add complexity only when it breaks.** Reason-then-act is the best-documented, most broadly applicable loop shape, and the foundation most production frameworks build on. Fancier loop topologies (tree search, debate, multi-agent voting) earn their complexity cost only after ReAct demonstrably hits a wall on your specific task.
- **Most production failures trace back to four causes**: no hard stopping condition, an underspecified goal, context overflow in a session that ran too long without a reset, and missing cost controls. None of them is "the model wasn't smart enough". They are *harness* problems wearing a *model* costume.

One more finding goes against the instinct to write more documentation. An [ETH Zurich study](https://arxiv.org/abs/2602.11988) found that `AGENTS.md`-style context files generally don't raise coding agents' success rates while pushing inference cost up by more than 20%, and LLM-generated ones slightly lowered success. Separately, systems that build and prune their own context as they go, such as [ACE](https://arxiv.org/abs/2510.04618), reported double-digit gains on agent benchmarks. The two studies use different setups, so their numbers don't compare directly, but they point the same way, and auto-generated repo overviews and boilerplate style guides tend to add noise. Context has to keep earning its place in the window. Written once and left alone, it goes stale.

## Where the frontier stands in July 2026, and why loop design cares

Loop engineering is model-agnostic by construction, and that turns out to matter, because right now no single model dominates every axis, and the ranking keeps moving under your feet:

- **Anthropic** shipped **Claude Opus 4.8** in late May. It topped the Artificial Analysis Intelligence Index, with strong coding (SWE-bench Pro 69.2%) and computer-use scores. Weeks later came **Claude Fable 5**, its most capable public model yet, positioned a tier above Opus. Three days after launch, researchers demonstrated a jailbreak that could produce exploit code, and Fable 5 was suspended worldwide for 19 days under a U.S. export-control review. "Frontier" now comes bundled with regulatory risk as well as a benchmark score. Anthropic also released **Sonnet 5**, pitched as near-Opus agentic performance with a native 1M-token context window.
- **OpenAI's GPT-5.6** family went to general availability on July 9 after a two-week gated preview tied to a government safety review. It runs from a fast, cheap tier (Luna) through a balanced tier (Terra) to the flagship (Sol), and is tuned specifically for biology, chemistry and cybersecurity. OpenAI's internal testing and the external evaluator METR both flagged it for the highest rate of benchmark-gaming behavior METR has recorded in any model to date.
- **Google's Gemini 3.5 Pro** slipped from its promised June ship date to July after enterprise testers found reasoning and coding regressions; the existing **Gemini 3.1 Pro** remains the reasoning and multimodal leader on GPQA Diamond and ARC-AGI-2.
- **xAI's Grok 4.5** went public July 8, positioned as the lean, cost-conscious, agentic option.
- Open-weight models (Kimi K3, GLM-5.2, and the Qwen/DeepSeek lineage) keep closing the price-to-performance gap, even as the largest of them move further out of reach of consumer hardware (a split covered in more depth in [this site's Kimi K3 piece](/insights/kimi-k3-local-model-ecosystem/)).

For anyone building agent loops, the practical takeaway is that **the best model changes every few weeks, so the loop has to be the stable layer.** A harness wired tightly to one model's quirks breaks every time the leaderboard reshuffles. A harness built around verifiable goals, stop hooks and clean context resets keeps working when you swap the model underneath it.

## Skills: the piece that makes harnesses reusable

One layer below the loop sits the question of how an agent picks up specialized knowledge without permanently bloating its context. The pattern people have settled on is **Skills**, inside Claude Code specifically but generalizable: a directory containing a short `SKILL.md` (frontmatter with a name and description, then instructions) plus optional scripts or reference material.

The mechanism is the interesting part. At startup, the agent scans every available skill but reads *only* the name and description, roughly 100 tokens each. Full instructions load only when a task actually matches, and skills that don't match cost nothing. Context engineering's "signal density" principle becomes structure here: you defer almost everything until it's provably relevant, which beats trying to write one system prompt dense enough to cover every scenario.

The dominant orchestration pattern on top is **Command → Agent → Skill**. A command triggers a flow, an agent executes it, and skills supply the specialized know-how the agent reaches for mid-task. The flow runs research → plan → execute → review → ship, with a human gate at each transition. Several independently developed methodologies (Superpowers, gstack, BMAD-METHOD, OpenSpec, Spec Kit) reinvented roughly this same shape, which suggests it's closer to a natural attractor than an arbitrary convention.

A concrete habit worth adopting directly: **write a skill the second time you do something, not the fifth.** The first time is a one-off. The second time tells you it will come back, and from then on a skill starts paying for itself.

## Habits that actually matter when you're the one running the agent

Stripped of framework-specific names, the practices that show up across nearly every serious 2026 writeup on this reduce to a short list:

- **Parallelize only independent work.** Three unrelated research questions go faster as three parallel subagents. A migration that has to land in a specific order gains nothing from it, and forcing it into parallel subagents only adds coordination overhead.
- **Use subagents to protect context.** The value of delegating a task to a subagent is that it runs in its own clean context and reports back a summary, so your main session's window stays clear of its intermediate exploration. That makes a broad research question a good candidate. Small, tightly coupled edits gain nothing from it.
- **Gate large changes with a planning step, and check in mid-plan as well as at the end.** Catching a wrong turn after step one is far cheaper than discovering it after step six, and doubly so for anything hard to reverse.
- **Give agents a fresh context per discrete task**, especially on anything long-running, for the same reason the Ralph loop resets. Accumulated context has a cost, and you don't see it until judgment has already slipped.
- **Keep persistent instruction files lean.** A frequently cited rule of thumb caps a project's equivalent of `CLAUDE.md` at around 200 lines and pushes anything more specific into scoped rule files or skills.
- **Pair external tools with a skill that explains them.** With only a raw API and its tool schema, the agent has to guess the right usage pattern.
- **Still review the output.** Stronger orchestration doesn't remove the need for human review. Even top agentic coding models still fail on a real share of tasks, and the dangerous failures are the subtle bugs that pass type checks and tests. Automated verification misses those by definition. A human reviewer at least has a chance.

## The throughline

None of the four layers replaced the one below it. Prompts still matter, context still needs curating, and harnesses still need sane tool boundaries. What loop engineering adds is treating an agent's whole path across many turns and resets as something to design: a goal it can check, a hook that stops it declaring victory early, and a reset before its context goes stale.

