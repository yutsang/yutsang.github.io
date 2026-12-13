---
layout: insight
title: "Common AI Agent Patterns"
date: 2026-04-08
updated: 2026-12-13
tags: [AI, Agents, Tutorial]
permalink: /insights/ai-agents-overview/
thumbnail: sparkles
excerpt: "What an AI agent is, the handful of patterns that hold up in practice, and where these systems still fail in production."
---

## What people mean by "agent"

"Agent" is one of the most overloaded words in AI. Depending on who is talking, it means anything from a chatbot with a calculator tool to a system that writes and deploys code with no supervision. With a word that loose most discussions go nowhere, so here is the definition I use:

> An AI agent is a system where a language model drives a loop of plan, act, observe and revise, using tools to interact with the world instead of only producing text, and where the model itself decides what to do next.

The loop is what separates an agent from a function call: a single round of tool use is just a call, while an agent keeps going until the task is done or it gives up. The tools let it read files, run code, query a database or call an API. And the model has to be the one choosing the next step. If a person or a hardcoded state machine picks it, you have a workflow.

By this definition, coding assistants such as Claude Code and Cursor's Agent mode are agents. A retrieval chain with a fixed sequence isn't. A chatbot with function calling is borderline, because one call doesn't make a loop.

Anthropic's essay [Building effective agents](https://www.anthropic.com/research/building-effective-agents) is the clearest framing I've read. Its main finding is that the teams doing well were building with simple, composable patterns, and the elaborate multi-agent frameworks were mostly getting in their way.

## Patterns that hold up

These are the patterns from Anthropic's post that I've seen survive real use, in other people's systems and in my own prototypes.

### The augmented LLM

One model, a handful of tools, and a loop that runs until the model stops calling tools. This covers most useful agent behaviour.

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

### Chaining, routing and parallel calls

Three patterns are strictly workflows, not agents, and they solve a surprising number of problems that look like they need one.

Prompt chaining splits a task into a fixed sequence of calls, each building on the last. "Extract, validate, summarise, format" is a chain, and it is easier to debug and cheaper to run than an autonomous agent. When you know the steps in advance, this is the right choice.

Routing has a model pick which specialised handler to call. The handler can be another LLM, a classical ML model or a database lookup. Customer-support triage is the usual example.

Parallelisation runs the same task several times with different prompts and takes a vote, or splits a task into independent pieces that run at once. It is cheaper than it sounds, especially with small models.

### Orchestrator and workers

One planner model splits the task and hands pieces to worker models. This is where systems become properly agentic, and where most production systems break. Use it when the sub-tasks cannot be known at planning time. If a chain would work, use the chain.

### Evaluator and optimiser

One model writes a draft, another critiques it, and the first revises. It pays off when the task has clear criteria to check against, such as a translation, code with tests, or writing against a rubric. [Self-Refine](https://arxiv.org/abs/2303.17651) is the closest research reference, though it has one model play both roles, and [Reflexion](https://arxiv.org/abs/2303.11366) is a related idea in which an agent keeps written lessons from failed attempts. Don't expect it to work everywhere. [Huang et al.](https://arxiv.org/abs/2310.01798) found that models struggle to correct their own reasoning without outside feedback and sometimes get worse, so give the evaluator something external to check, such as test results or a spec.

My rule of thumb is to use the simplest pattern that works and add complexity only when you can show the simpler one failing. Many teams jump straight to multi-agent orchestration because it sounds impressive, and end up with a slower, pricier and less reliable version of the augmented LLM.

## Frameworks

There are a lot of agent frameworks. These were the ones I thought worth knowing at the time of writing:

| Framework | Maintainer | Strengths | When to use |
| --- | --- | --- | --- |
| [LangGraph](https://www.langchain.com/langgraph) | LangChain | Explicit state graphs, good observability | Production agents where you need to debug every transition |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | Anthropic | Same harness as Claude Code, built-in file, shell and web tools | Coding agents, dev workflows, anything Claude-first |
| [OpenAI Agents SDK](https://platform.openai.com/docs/guides/agents) | OpenAI | Handoffs, guardrails, built-in tracing, small footprint | OpenAI-based systems, production with compliance needs |
| [CrewAI](https://www.crewai.com/) | CrewAI | Role-based multi-agent, fast prototyping | Content pipelines and research, when multiple agents genuinely help |
| [Microsoft Agent Framework](https://devblogs.microsoft.com/foundry/introducing-microsoft-agent-framework-the-open-source-engine-for-agentic-ai-apps/) | Microsoft | Successor to AutoGen and Semantic Kernel, Python and .NET | Microsoft and Azure shops; AutoGen users should migrate here |
| [Pydantic AI](https://ai.pydantic.dev/) | Pydantic | Type-safe agents built on Pydantic models | Python teams that already use Pydantic |
| [smolagents](https://huggingface.co/docs/smolagents/index) | Hugging Face | Tiny and minimal, code as action | When you want to be able to read your agent's whole source |

The model vendors' own SDKs are strong. OpenAI, Anthropic and Google all ship one, and for their own models they match or beat third-party frameworks, so if you use one vendor, start there. LangGraph's main draw now is the tracing that comes with LangSmith. And using no framework is still a reasonable answer: the loop above is twenty lines of Python, and for simple cases a framework only adds overhead.

## The Claude Agent SDK as a reference harness

The [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) started as the Claude Code SDK and was renamed in September 2025. It is the cleanest example of a modern agent harness I know, because it is the same harness that runs Claude Code. It has been tested at scale on one specific workload, and the design shows it.

It ships with a small set of built-in tools: `Bash`, `Edit`, `Read`, `Write`, `Glob`, `Grep`, `WebFetch`, `WebSearch` and `Task`, which starts a sub-agent. Every serious coding task Claude Code does is some combination of these. Ten good tools that cover a domain are enough, and the model combines them.

Permissions live in the harness. The user grants specific tool permissions, possibly per directory, and destructive actions can be blocked in code regardless of what the model decides.

Sub-agents are built in. The `Task` tool starts a separate Claude instance with its own context window, one job and a short report to return. It is the only form of multi-agent orchestration I've seen work reliably in production, because the sub-agents absorb the long searches and tool chains that would otherwise clutter the parent's context.

Later versions added file-based memory, where Claude writes Markdown notes that persist across sessions, and skills, folders of instructions the model loads when a task calls for them. Both replace glue code that teams used to write themselves. If you build on Claude, reading the SDK is the quickest way to see what a good agent loop looks like, including what it leaves out.

On the open-source side, [OpenHands](https://github.com/All-Hands-AI/OpenHands) is the most complete general software-engineering agent to study. It runs every action inside a Docker sandbox, works with any model that supports tool use, and has regularly been among the top open-source entries on [SWE-bench Verified](https://www.swebench.com/). It also has far more moving parts than a loop you write yourself. [Aider](https://aider.chat/) and [Cline](https://github.com/cline/cline) are simpler options for pair programming in the terminal and in VS Code.

## What "agent chaining" can mean

The term is used for three different things, and mixing them up causes confusion.

The first is tool calls chained inside one agent: the model calls tool A, reads the result, then calls tool B with it. That is simply the agent loop. How well it goes depends on whether the model can hold the plan across turns, whether the tool outputs are clean, and whether the context stays coherent as it grows. Reasoning models handle long chains much better than models without built-in reasoning, and the gap widens past about ten tool calls.

The second is a fixed sequence of LLM calls, such as extract, validate, summarise, translate. The control flow is hardcoded, so nothing here is agentic, and as above it is often the better choice.

The third is handing off between agents: agent A finishes its part and passes the state to agent B, which has a different role, prompt and perhaps different tools. OpenAI's Agents SDK has this built in as `handoffs`, and CrewAI is built around it. In production this is the pattern that most often backfires, because the handoff is where information gets lost and responsibilities blur. Use it only when the agents need roles or tools that cannot live in one context.

If you want to run agents on open-weight models for cost or privacy reasons, tool-calling reliability matters more than general benchmark scores. Nous Research's [Hermes](https://nousresearch.com/hermes-4/) models are fine-tuned specifically for function calling and structured output, and the larger Qwen, DeepSeek and Llama models also support tool use. Serve them with [vLLM](https://github.com/vllm-project/vllm) or [SGLang](https://github.com/sgl-project/sglang), which handle the tool-call formats properly. At the time of writing, open models still trailed the closed frontier models on hard multi-step tool use, and the rankings changed often enough that I would re-test every few months.

## Where agents are doing real work

Coding is by far the most mature area. [Claude Code](https://code.claude.com/docs/en/overview), [Cursor](https://www.cursor.com/), [Aider](https://aider.chat/), [Devin](https://devin.ai/), OpenHands and others close real tickets end to end: they read the repository, edit files, run tests and open pull requests. The best score on [SWE-bench](https://www.swebench.com/) was about 2% in late 2023 on the full test set. By early 2026 the top agents passed more than 70% of the smaller, human-checked Verified set. The two sets differ, so the comparison is rough, but the jump is real.

Deep research is the second. Agents that browse, read and write a long report over tens of minutes, such as OpenAI's Deep Research and Google's Gemini Deep Research, are useful for market scans, literature reviews and early due diligence. The report is rarely final, but it can turn an afternoon of searching into twenty minutes of checking.

Customer support triage works when a person stays in the loop: the agent searches the knowledge base, checks eligibility and drafts a reply, and a person sends it. With enough ticket volume the economics are good.

Data work is the fourth. Agents that write SQL, run it, look at the result and try again have made text-to-SQL useful, because they can recover from a wrong schema or a misread column instead of stopping at the first error.

What doesn't work yet: agents that do a whole job, long-horizon autonomous planning (anything beyond a few hours drifts badly), and open-ended browsing for tasks that need a specific outcome rather than a report.

## Caveats

Cost and latency compound. An agent that calls the model twenty times costs twenty times as much as one call, and a careless agent can easily spend $5 to $50 on a single task. Plan for this from the start: cache, prune the context, and use smaller models for intermediate steps.

Evaluation is hard. There is usually more than one correct path to the answer, so agents are difficult to unit-test. [LangSmith](https://smith.langchain.com/), [Braintrust](https://www.braintrust.dev/), [Arize Phoenix](https://phoenix.arize.com/) and [Langfuse](https://langfuse.com/) help with tracing and scoring, but you still need evaluation sets graded by people.

Every tool is an attack surface. Prompt injection through retrieved documents has been exploited in shipped products. Read [Simon Willison's writing on prompt injection](https://simonwillison.net/tags/prompt-injection/) before you let an agent touch anything important.

Multi-agent orchestration is almost always premature. If one well-prompted agent with good tools can't do the job, a team of agents usually can't either, and when it can, it is slower, more expensive and harder to debug. Start with a single agent and split only when you have evidence that specialisation helps.

When I wrote this, the agents that earned their keep were narrow systems with carefully chosen tools, each replacing one specific workflow. Since most LLM interfaces now come with tools, the more useful design question is usually which tools a system should have, not whether it should be called an agent.

## Further reading

- [Anthropic, Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- [OpenAI, A practical guide to building agents](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)
- [A Survey on LLM-based Autonomous Agents](https://arxiv.org/abs/2308.11432)
- [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651)
- [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366)
- [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798)
- [SWE-bench](https://www.swebench.com/)
- [Simon Willison, prompt injection archive](https://simonwillison.net/tags/prompt-injection/)
