---
layout: insight
title: "Loop Engineering: The Stack Above Prompting"
date: 2026-07-19
updated: 2026-12-23
tags: [AI, Agents, Engineering]
permalink: /insights/loop-engineering-agent-stack/
hero_image: https://ytsang.com/images/og/loop-engineering-agent-stack.png
excerpt: "In June 2026 the vocabulary for building AI agents moved from context engineering to loop engineering. A field note on what the term means and the habits that make agents worth running unattended."
---

## Another new name for the hard part

Every few months the AI engineering community renames the hard part of building agents. First it was prompt engineering. Then, as agents started calling tools and carrying state across turns, context engineering took over: managing everything the model sees, not only what you type. In June 2026 it moved again. Peter Steinberger put it as "You shouldn't be prompting coding agents anymore. You should be designing loops that prompt your agents", and Addy Osmani wrote it up as [loop engineering](https://addyosmani.com/blog/loop-engineering/), describing it as sitting one floor above the harness.

None of the old terms became wrong. A useful way to lay it out is four layers, each wrapping the one before. Prompt engineering is the words you send. Context engineering is everything the model sees in a turn, including the system prompt, tool definitions, retrieved data and message history. Harness engineering is the environment the agent runs in: which tools exist, what permissions they carry and what is sandboxed. Loop engineering is the repeating cycle that drives the agent toward a goal across many turns, restarts and context resets.

<figure class="post-figure" style="max-width:480px"><img decoding="async" width="480" height="330" src="/images/posts/loop-layers.svg" alt="Four nested boxes. Prompt, the words you send, sits inside Context, everything the model sees in a turn. Context sits inside Harness, the environment the agent runs in. Harness sits inside Loop, the repeating cycle that drives the agent toward a goal across many turns, restarts and context resets." loading="lazy"><figcaption>Each layer wraps the one before it, and none of the older terms became wrong.</figcaption></figure>

By the end of June 2026 Anthropic had published its own guide, [Getting started with loops](https://claude.com/blog/getting-started-with-loops), which defines loops as agents repeating cycles of work until a stop condition is met.

## Why restart at all

A long-running agent session degrades. The context window fills with old reasoning, dead ends, stale file contents and half-finished plans, and the agent's judgement gets worse as that window gets fuller, even though the model itself has not changed.

A bigger context window only delays this. What people have settled on instead is structured restarts. The pattern nicknamed "Ralph" is the plainest version: run a coding agent inside a while-loop, give it the same prompt against a written spec, let it do one unit of work and commit it, then throw the context away and start a fresh instance that reads the current state from disk. No single session needs to be clever. The work holds together because of a clear spec, an outcome you can check, and state that survives the reset, which is usually just the git history.

Anthropic's guide sorts loops into four types by how much autonomy they have. Turn-based loops start from a prompt and end when Claude thinks the task is done. Goal-based loops (`/goal`) run until a defined condition is met or a turn limit is hit. Time-based loops (`/loop`, `/schedule`) rerun a prompt on an interval. Proactive loops are triggered by an event or a schedule. Whether anyone watches a loop is a deployment choice, not a property of its type: any of the four can run unattended. Time-based and proactive loops are the ones usually left that way, and an unwatched loop leaves the least room to catch a mistake.

Goals have to be checkable. "Make the tests pass" is a loop. "Make the code better" has no stopping condition, so the loop either runs forever or stops at an arbitrary point.

[Anthropic's guide](https://claude.com/blog/getting-started-with-loops) describes a turn-based loop as stopping when Claude judges the task complete. A model can judge that wrongly, so something outside the model has to check. In Claude Code that can be a stop hook that intercepts the agent's attempt to exit, runs the tests and type checks, and hands the task back if they fail; the `/goal` evaluator does a similar job by checking the condition each time Claude tries to stop.

Common advice in agent writing, which this post has not traced to one source, is to start with ReAct (reason, then act), the best-documented loop shape and the base most frameworks build on. Tree search, debate and multi-agent voting are worth their complexity only once ReAct has clearly hit a wall on your task. Anthropic's guide ties every loop type to a stop condition and says model and effort choices are among the biggest levers on what a loop costs. That makes a missing stop condition, a vague goal, a session that runs too long without a reset and unchecked cost sensible first suspects when a loop misbehaves. It is a design suggestion, not a measured ranking of why loops fail.

One finding goes against the instinct to write more documentation. An [ETH Zurich study](https://arxiv.org/abs/2602.11988) found that `AGENTS.md`-style context files generally did not raise coding agents' success rates and pushed inference cost up by more than 20%. The authors also found that repository overviews did not help, while the files were useful for spelling out non-standard coding practices. Separately, systems that build and prune their own context as they go, such as [ACE](https://arxiv.org/abs/2510.04618), reported double-digit gains on agent benchmarks. The two studies use different setups, so the numbers do not compare directly. Context has to keep earning its place, and context written once and left alone goes stale.

## Why the loop should outlast the model

In July 2026 the top of the leaderboard was changing hands every few weeks between Anthropic, OpenAI and Google, with open-weight models such as Kimi K3 close behind (more on that in [the Kimi K3 piece](/insights/kimi-k3-local-model-ecosystem/)). A harness tied closely to one model's quirks breaks each time that happens. One built around checkable goals, stop checks and clean resets keeps working when you swap the model underneath.

## Skills

One layer below the loop is the question of how an agent picks up specialised knowledge without bloating its context for good. The answer in Claude Code is Skills, which [Anthropic describes in its engineering write-up](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills), and an open [Agent Skills specification](https://agentskills.io/) now exists for other tools: a directory with a short `SKILL.md` (front matter with a name and description, then instructions) plus optional scripts or reference files.

The mechanism is what makes it work. At startup the agent reads only each skill's name and description, on the order of tens to about a hundred tokens apiece, depending on which Anthropic page and which skill you read. The full instructions load only when a task matches, so skills that are not needed cost almost nothing. Instead of one system prompt dense enough to cover every case, you defer nearly everything until it is relevant.

A common way to arrange this in community Claude Code setups is command, agent, skill: a command starts a flow, an agent carries it out, and skills supply the specialised know-how the agent reaches for along the way, typically moving through research, plan, execute, review and ship with a human check between stages. Several published methodologies (Superpowers, BMAD-METHOD, Spec Kit and others) use a broadly similar shape.

One habit worth copying: write a skill the second time you do something, not the fifth. The first time is a one-off. The second time tells you it will come back.

## Habits when you are the one running the agent

Leaving out framework-specific names, the practices that come up again and again are fairly short:

- Run work in parallel only when the pieces are independent. Three unrelated research questions go faster as three subagents. A migration that has to land in order gains nothing and picks up coordination overhead.
- Use subagents to protect context. A subagent works in its own clean context and reports back a summary, so your main session does not fill up with its exploration. Broad research suits this; small, tightly coupled edits do not.
- Put a planning step in front of large changes, and check in partway through as well as at the end. A wrong turn caught after step one is much cheaper than one found after step six.
- Give each discrete task a fresh context, for the same reason the Ralph loop resets.
- Keep persistent instruction files short. Claude Code's own [memory documentation](https://code.claude.com/docs/en/memory) suggests keeping each `CLAUDE.md` under about 200 lines, because longer files use more context and are followed less reliably, and moving anything that applies to only part of the codebase into path-scoped rules.
- When you give an agent an external tool, give it a skill that explains how to use it. With only a raw API and its schema, it has to guess.
- Review the output yourself. Better orchestration does not remove the need for it. Even the best coding agents still fail on a real share of tasks, and the worrying failures are subtle bugs that pass type checks and tests, which automated verification cannot catch by definition.

None of the four layers replaced the one below it. Prompts still matter, context still needs curating, and harnesses still need sensible tool boundaries. Loop engineering adds one thing: designing the agent's whole path across many turns and resets, with a goal it can check, something that stops it declaring victory early, and a reset before its context goes stale.

What this post cannot say is how long a given loop can run unattended before it needs a person. That depends on the task and has to be measured on your own work.

Related posts: [the AI agents overview](/insights/ai-agents-overview/), [why an agent cannot grade itself](/insights/agent-cant-grade-itself/) and [the prompt engineering guide](/insights/prompt-engineering-guide/).
