---
layout: insight
title: "Common AI Agent Patterns"
date: 2026-04-08
tags: [AI, Agents, Tutorial]
permalink: /insights/ai-agents-overview/
thumbnail: sparkles
excerpt: "Defines AI agents, summarizes common framework and workflow patterns, and discusses where these systems can fail in production."
---

## What people actually mean by "AI agent"

"Agent" is one of the most overloaded words in AI right now. Depending on who's talking, it means anything from a chatbot with a calculator tool to a system that writes and deploys code with no supervision. With a word that loose, most discussions go nowhere, so here is a definition I'll defend:

> An **AI agent** is a system where a language model drives a loop of plan → act → observe → revise, using tools to interact with the world instead of just producing text, and where the model itself decides what to do next.

Three pieces matter:

1. **A loop.** A single round of tool use is a function call. An agent keeps going until the task is done or it gives up.
2. **Tools.** The model can do more than emit tokens. It can read files, run code, query a database, call an API or talk to another agent.
3. **The model decides.** If a human or a hardcoded state machine picks the next step, it's a workflow, not an agent. The autonomy is the point.

By this definition, coding assistants such as Claude Code and Cursor's Agent mode are agents. A retrieval chain with a fixed sequence isn't. A chatbot with function calling is borderline, because one call doesn't make a loop.

Anthropic's essay [Building effective agents](https://www.anthropic.com/research/building-effective-agents) is the clearest recent framing I've seen. Its main finding is that the teams doing well were building with simple, composable patterns, and the elaborate multi-agent frameworks were mostly getting in their way.

## The architectural patterns that actually work

Drawing on Anthropic's post, three years of watching other people ship agents and my own prototypes, these are the patterns that survive real use:

### 1. Augmented LLM

The simplest pattern: one LLM, a handful of tools, and a loop that runs until the model stops calling tools. It covers most useful "agentic" behaviour without any multi-agent gymnastics.

```
while True:
    response = llm.call(messages, tools=tools)
    if not response.tool_calls:
        return response.text
    for call in response.tool_calls:
        result = run_tool(call)
        messages.append({"role": "tool", "content": result})
```

Claude Code, Cursor and most internal company agents are variants of this loop with a carefully chosen set of tools.

### 2. Prompt chaining

Split a task into a fixed sequence of LLM calls, each building on the last. Strictly this is a workflow, yet it solves a surprising number of problems that look like they need agents. "Extract → validate → summarise → format" is a chain, and it is easier to debug and cheaper to run than an autonomous agent.

### 3. Routing

An LLM picks which specialised handler to call, then that handler (which can be another LLM, a classical ML model, or a database lookup) does the work. Customer-support triage is the canonical example.

### 4. Parallelisation

Run the same task N times with different prompts and take a vote, or split a task into independent sub-tasks and run them in parallel. Cheaper than it sounds, especially with small reasoning models.

### 5. Orchestrator–worker

One "planner" LLM splits the task and hands pieces to worker LLMs. Here things become properly agentic, and here most production systems break. Use it when the sub-tasks cannot be known at planning time. If a prompt chain would work, use the chain.

### 6. Evaluator–optimiser

One LLM writes a draft, another critiques it, and the first revises. It feels wasteful, but it pays off when the task has clear evaluation criteria, such as translation, code that has tests, or writing against a rubric. [Self-Refine](https://arxiv.org/abs/2303.17651) is the closest research reference, though it has one model play both roles. [Reflexion](https://arxiv.org/abs/2303.11366) is a related idea in which an agent keeps written lessons from failed attempts. Don't expect it to work everywhere. [Huang et al.](https://arxiv.org/abs/2310.01798) found that models struggle to correct their own reasoning without outside feedback and sometimes get worse, so give the evaluator something external to check against, such as test results or a spec.

My rule of thumb: **use the simplest pattern that works, and add complexity only when you can show the simpler one failing.** Many teams jump straight to multi-agent orchestration because it sounds impressive, and end up with a slower, pricier and less reliable version of the augmented LLM.

## The frameworks worth knowing in 2026

There are a lot of agent frameworks and a lot of noise around them. These are the ones worth your time:

| Framework | Maintainer | Strengths | When to use |
| --- | --- | --- | --- |
| [LangGraph](https://www.langchain.com/langgraph) | LangChain | Explicit state graphs, good observability | Production agents where you need to debug every transition |
| [Claude Agent SDK](https://docs.claude.com/en/api/agent-sdk/overview) | Anthropic | Same harness as Claude Code, built-in file/bash/web tools | Coding agents, dev workflows, anything Claude-first |
| [OpenAI Agents SDK](https://platform.openai.com/docs/guides/agents) | OpenAI | Handoffs, guardrails, built-in tracing, small footprint | OpenAI ecosystem, production with compliance needs |
| [CrewAI](https://www.crewai.com/) | CrewAI | Role-based multi-agent, fast prototyping | Content pipelines, research, when multi-agent genuinely helps |
| [AutoGen](https://microsoft.github.io/autogen/) | Microsoft Research | Multi-agent conversation, good async core in v0.4+ | Research, experimentation |
| [Pydantic AI](https://ai.pydantic.dev/) | Pydantic | Type-safe agents, first-class Pydantic models | Python shops that already use Pydantic |
| [smolagents](https://huggingface.co/docs/smolagents/index) | Hugging Face | Tiny, minimalist, code-as-action | When you want to actually read your agent's source code |

A few observations:

- **LangChain and LangGraph now sell on observability.** Since LangSmith arrived, the main reason to use LangGraph is the tracing.
- **The labs' own SDKs are winning.** OpenAI, Anthropic and Google all ship agent SDKs, and for their own models these match or beat third-party frameworks. If you only use one vendor, start with its SDK.
- **"No framework" is still a valid answer.** The augmented-LLM loop above is 20 lines of Python. For simple cases a framework only adds overhead.

## A closer look at Claude Agent SDK

The [Claude Agent SDK](https://docs.claude.com/en/api/agent-sdk/overview) started life as the "Claude Code SDK" and was renamed in September 2025. It is the cleanest example of a modern agent harness I know, because it is the *same* harness that runs Claude Code, Anthropic's coding agent for end users. It has been tested at scale on one specific workload, and the design shows the scars.

Four things stand out:

**1. A few sharp tools.** The SDK ships with a small set of built-in tools: `Bash`, `Edit`, `Read`, `Write`, `Glob`, `Grep`, `WebFetch`, `WebSearch` and `Task` (start a sub-agent). Every serious coding task Claude Code does is some combination of these. *You don't need 50 tools.* Ten good ones that cover a domain are enough, and the model combines them.

**2. File-based permissions and sandboxes.** The SDK assumes the user has granted specific tool permissions, possibly per directory, and that destructive actions can be blocked. That is what the harness is for. The model is the brain, and the harness is the hands plus the spinal cord that refuses to put the hands in the fire.

**3. Subagents built in.** The `Task` tool lets the main agent start a separate Claude instance with its own context window, one job and a short report to return. It is the only form of multi-agent orchestration I've seen work reliably in production: subagents take the expensive searches and long tool chains that would otherwise clutter the parent's context.

**4. Memory and skills.** Later versions added file-based memory (Claude writes Markdown notes to disk that persist across sessions) and skills, folders of instructions the model loads when a task calls for them. Both replace glue code that teams used to write themselves.

If you're building on Claude, reading the SDK source is the fastest way to see what a good agent loop looks like in practice. Much of what it teaches is what to leave out.

## OpenHands: the open-source general agent

Claude Code and the Claude Agent SDK focus on coding. [OpenHands](https://github.com/All-Hands-AI/OpenHands), formerly OpenDevin, is the leading *open-source* attempt at a general software-engineering agent. Study it if you want to know what a Devin-class agent involves when you can't lean on a proprietary tool suite.

What stands out:

- **Runtime isolation by default.** OpenHands runs the agent's actions inside a Docker sandbox with its own filesystem and shell. You do *not* want an autonomous agent running arbitrary shell commands on your machine, yet few open agents isolate it by default.
- **Model-agnostic.** Through [LiteLLM](https://github.com/BerriAI/litellm) it can drive Claude, GPT, Gemini, DeepSeek, Qwen, Llama, Hermes or any other model with tool use, which makes it one of the best places to test how new open models cope with real agent work.
- **A built-in browser.** OpenHands bundles Playwright, so the agent can read and use web pages instead of only fetching HTML. That opens up form filling, documentation lookups and logged-in portals, which a pure bash-and-edit agent cannot handle.
- **Public results.** OpenHands has regularly been among the top open-source entries on [SWE-bench Verified](https://www.swebench.com/), a concrete sign that the harness works.

The cost is complexity. OpenHands does a lot, so it has more moving parts, more configuration and a steeper learning curve than writing a loop yourself. Still, if you want to study a real agent harness end to end without signing an NDA, it is the best material available.

Two more worth a look: [Aider](https://aider.chat/), much simpler and built for pair programming, which handles small and medium edits very well; and [Cline](https://github.com/cline/cline), a popular VS Code agent that works much like Claude Code but inside the editor.

## Agent chaining in depth (and where open models like Hermes fit)

"Agent chaining" is a fuzzy term that usually means one of three different things, and mixing them up causes a lot of confusion:

### 1. Tool-call chaining inside a single agent

The model calls tool A, reads the result, decides to call tool B with it, and so on. This is simply the agent loop, with no extra "chaining" layer. How well it goes depends on three things: whether the model can hold the plan across turns, whether the tool outputs are clean and easy to parse, and whether the context stays coherent as it grows. Reasoning models (Claude Opus 4.x, GPT-5 and the o-series, Gemini 2.x Thinking) handle long chains much better than non-reasoning models, and the gap widens on tasks that need ten or more tool calls.

### 2. Prompt / workflow chaining across multiple LLM calls

A fixed sequence such as extract → validate → summarise → translate. Each step is a separate LLM call with its own prompt, and the control flow is hardcoded, so nothing here is agentic. When you know the steps in advance it is still the right choice: cheaper, faster and far easier to debug than letting an agent "figure it out". LangChain's `RunnableSequence`, LangGraph's fixed edges and plain Python functions all express the same pattern.

### 3. Multi-agent handoffs

Agent A finishes its part and hands the state to agent B, which carries on with a different role, prompt and possibly different tools. OpenAI's Agents SDK made this a built-in feature called `handoffs`, and CrewAI is built entirely around role-based agents passing work along. In production this is the pattern that most often backfires. The handoff is where information gets lost, responsibilities blur and delays pile up. Use it sparingly, and only when the agents need roles or tools that cannot live in one context.

### Where open models fit: the Nous Hermes line

If you want to build agents on *open* models, for cost, privacy or customisation, the question is which of them actually handle tool use and chaining well. For the last two years the most consistent answer has been [Nous Research's Hermes series](https://nousresearch.com/). Hermes 3 (built on Llama 3.1) and the newer [Hermes 4](https://nousresearch.com/hermes-4/) (the 70B version is also built on Llama 3.1) are fine-tuned for function calling, structured output and long, coherent agent chains, with an XML-style tool-call format similar to Claude's. On agent benchmarks for open-weight models they usually sit near the top.

Practical notes on Hermes for agents:

- **Function calling is native and reliable.** A JSON schema goes in and a well-formed tool call comes out. Most fine-tuned Llama variants are far less consistent.
- **It takes the system prompt seriously.** Hermes was trained to follow system-prompt constraints in agent settings, which matters more than people expect with open models.
- **Serve it with [vLLM](https://github.com/vllm-project/vllm) or [SGLang](https://github.com/sgl-project/sglang).** Both handle the tool-call grammar properly and run 5 to 10 times faster than plain Hugging Face `transformers`.
- **It still trails the frontier on hard multi-step tool use.** For an agent that has to close a SWE-bench ticket, Claude and GPT-5 are comfortably ahead. Hermes fits the "capable open model for in-house agents" slot.

If Hermes doesn't fit, the other open models worth benchmarking for agent work in April 2026 are [Qwen 3](https://github.com/QwenLM/Qwen3) (especially the 32B and the MoE variants), [DeepSeek V3.1](https://api-docs.deepseek.com/news/news250821), and [Llama 3.3 / 4](https://www.llama.com/) with Meta's tool-calling prompt format. The field moves fast, so re-benchmark every quarter.

## Where agents are actually being used (April 2026)

Leave out the demos and the LinkedIn hype, and agents are doing real work in four areas.

### Software engineering

Coding is by far the most mature area. [Claude Code](https://docs.claude.com/en/docs/claude-code/overview), [Cursor](https://www.cursor.com/) Agent mode, [Aider](https://aider.chat/), [Devin](https://devin.ai/), [OpenHands](https://github.com/All-Hands-AI/OpenHands) and a dozen others now close real tickets end to end: they read the repo, edit files, run tests and open PRs. The best score on [SWE-bench](https://www.swebench.com/) was about 2% in late 2023, on the full test set; in 2026 the top agents pass over 70% of the smaller, human-checked Verified set. The two sets differ, so the comparison is rough, but the jump is real. Coding is the one area where agents are clearly useful in production.

### Deep research

Agents that browse, read and write long reports over tens of minutes. OpenAI's Deep Research, Google's Gemini Deep Research and Anthropic's equivalent are useful for market scans, literature reviews and due diligence. The report is rarely final, but it can turn an afternoon of searching into twenty minutes of checking.

### Customer support triage

First-line support, refund eligibility checks, knowledge-base lookups. There is almost always a human in the loop: the agent does the search and drafts a reply, and a person sends it. With enough ticket volume the economics are excellent.

### Data workflows

Agents that write SQL, run it, look at the result and try again. Text-to-SQL has finally become useful here, because the agent can recover from a wrong schema or a misread column instead of stopping at the first error.

### Not really working yet

- **"The agent does my whole job."** Demos exist; production deployments don't.
- **Long-horizon autonomous planning.** Anything beyond a few hours of autonomous action drifts badly.
- **Open-ended browsing for non-research tasks.** Fine for deep research, unreliable for anything that needs a specific outcome.

## The honest caveats

Some things that don't get said enough:

### Latency and cost compound

An agent that calls the model 20 times costs 20 times as much as one call, and a careless agent can easily spend $5 to $50 on a single task. Plan for this while designing the prompts: cache, prune the context and use smaller models for intermediate steps.

### Evaluation is still a mess

Agents are hard to unit-test because there is usually more than one correct path to the answer. The main tools today are [LangSmith](https://smith.langchain.com/), [Braintrust](https://www.braintrust.dev/), [Arize Phoenix](https://phoenix.arize.com/) and [Langfuse](https://langfuse.com/). All are young and none has solved the problem, so you still need evaluation sets graded by people.

### Security is an underrated problem

Every tool an agent can call is an attack surface. Prompt injection through retrieved documents has been exploited in shipped products. Read [Simon Willison's writing on prompt injection](https://simonwillison.net/tags/prompt-injection/) before you let an agent touch anything important.

### Multi-agent orchestration is almost always premature

If one well-prompted agent with good tools can't do the job, a "team of agents" usually can't either, and when it can, it is slower, more expensive and harder to debug. Start with a single agent every time. Split only when you have specific evidence that specialisation helps.

## Where this is going

Two things I'd bet on for the next 12 months:

1. **Agents become "just how you use LLMs".** Every serious LLM interface now has tools, so the line between chat and agent will blur. The design question moves from "should this be an agent?" to "what tools should it have?"
2. **The evaluation gap closes, slowly.** Proper agent benchmarks, better tracing and the first QA tools built for agents will arrive, and they will separate the teams that ship from the teams that demo.

What I would *not* bet on: fully autonomous long-horizon agents replacing knowledge workers, swarms of specialised agents solving general problems, or one framework to rule them all. The useful agents of April 2026 are narrow, well-scoped systems with carefully chosen tools, each replacing a specific workflow.

## Further reading

- [Anthropic, Building effective agents](https://www.anthropic.com/research/building-effective-agents): the best recent framing
- [OpenAI, A practical guide to building agents](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)
- [A Survey on LLM-based Autonomous Agents](https://arxiv.org/abs/2308.11432)
- [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651)
- [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366)
- [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798)
- [SWE-bench](https://www.swebench.com/): the benchmark driving coding agents
- [Simon Willison, prompt injection archive](https://simonwillison.net/tags/prompt-injection/)

