---
layout: insight
title: "Common AI Agent Patterns"
title_zh: "AI Agent 常見設計模式"
date: 2026-04-08
tags: [AI, Agents, Tutorial]
permalink: /insights/ai-agents-overview/
thumbnail: sparkles
excerpt: "Defines AI agents, summarizes common framework and workflow patterns, and discusses where these systems can fail in production."
excerpt_zh: "介紹 AI agent 的定義、常見框架和工作流程，並整理系統在實際部署時可能遇到的問題。"
---

<div data-lang="en" markdown="1">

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

</div>

<div data-lang="zh" markdown="1">

## 大家說「AI agent」到底在說什麼

「Agent」是目前 AI 圈用得最濫的詞。視乎說話的人，它可以指一個有計算機工具的聊天機械人，也可以指一個自己寫程式、自己部署、無人監督的系統。詞義這麼鬆散，大部分討論都談不出結果，所以我先給一個願意為它辯護的定義。

> **AI agent** 指由語言模型驅動「規劃 → 行動 → 觀察 → 修正」循環的系統。它用工具和外界互動，不只輸出文字，而且**由模型自己決定下一步做甚麼**。

重點有三個。

1. **一個循環。** 只呼叫一次工具，那叫 function call。Agent 會一直跑，直到任務完成或放棄。
2. **工具。** 模型能做「輸出文字」以外的事，例如讀檔、執行程式、查詢數據庫、呼叫 API、和另一個 agent 對話。
3. **模型決定。** 如果下一步由人或寫死的 state machine 選，那是 workflow，不是 agent。自主性才是重點。

照這個定義，Claude Code、Cursor Agent 模式這些 coding 助手是 agent，固定序列的檢索鏈不是。有 function calling 的聊天機械人在邊緣，因為呼叫一次算不上循環。

Anthropic 的 [Building effective agents](https://www.anthropic.com/research/building-effective-agents) 是我看過最清楚的近期整理。它的主要發現是，做得好的團隊都在用簡單、可組合的模式，複雜的多 agent 框架反而多數礙手礙腳。

## 實戰中真正有效的架構模式

綜合 Anthropic 的文章、過去三年看別人推出 agent 的經驗，以及我自己的原型，以下是真正撐得住實際使用的模式。

### 1. 強化型 LLM（Augmented LLM）

最簡單的模式，一個 LLM、幾個工具、一個跑到模型不再呼叫工具為止的循環，不用多 agent 雜耍。大部分有用的「agentic」行為都屬於這一類。

```
while True:
    response = llm.call(messages, tools=tools)
    if not response.tool_calls:
        return response.text
    for call in response.tool_calls:
        result = run_tool(call)
        messages.append({"role": "tool", "content": result})
```

Claude Code、Cursor 和大多數公司內部的 agent，都是這個循環的變體，再配上精心挑選的工具。

### 2. 提示鏈（Prompt chaining）

把任務拆成固定的一串 LLM 呼叫，每一步接着上一步。嚴格來說它是 workflow，卻解決得了很多看似需要 agent 的問題。「抽取 → 驗證 → 摘要 → 格式化」就是一條鏈，比自主 agent 容易除錯，也便宜。

### 3. 路由（Routing）

由 LLM 選擇要呼叫哪個專用 handler，handler 可以是另一個 LLM、傳統 ML 模型或數據庫查詢。客服分流是經典例子。

### 4. 平行化（Parallelisation）

同一個任務跑 N 次、投票；或把任務拆成獨立子任務並行執行。配合小型推理模型，成本比想像中低。

### 5. 編排者–工作者（Orchestrator–Worker）

一個「規劃者」LLM 拆解任務，分派給工作者 LLM。到這一步才算真正 agentic，大多數生產系統也在這裏崩潰。只有規劃時真的無法預知子任務才用。prompt chain 能解決的，就用 prompt chain。

### 6. 評估者–優化者（Evaluator–Optimiser）

一個 LLM 寫草稿，另一個批評，第一個再改。聽起來浪費，但任務有清晰的評估準則時就很值得，例如翻譯、有測試的程式碼，或按評分準則寫作。[Self-Refine](https://arxiv.org/abs/2303.17651) 是最接近的研究文獻，不過它讓同一個模型分飾兩角。[Reflexion](https://arxiv.org/abs/2303.11366) 是相關的做法，agent 會把失敗嘗試的教訓寫下來留給下一次。別期望它處處有效。[Huang 等人](https://arxiv.org/abs/2310.01798)發現，沒有外部回饋時，模型很難自行修正推理，有時還會越改越差，所以要讓評估者有外部的東西可以對照，例如測試結果或規格。

我的經驗法則是，**先用最簡單、行得通的模式，能證明它失敗了才加複雜度。** 很多團隊因為多 agent 編排聽起來厲害，一開始就跳過去，結果做出一個更慢、更貴、更不可靠的強化型 LLM。

## 2026 年值得認識的框架

Agent 框架多，噪音也多，以下是真正值得花時間的幾個。

| 框架 | 維護者 | 強項 | 何時使用 |
| --- | --- | --- | --- |
| [LangGraph](https://www.langchain.com/langgraph) | LangChain | 明確的狀態圖、良好的可觀測性 | 生產級 agent、需要除錯每一步 |
| [Claude Agent SDK](https://docs.claude.com/en/api/agent-sdk/overview) | Anthropic | 跟 Claude Code 同一套框架、內建檔案/bash/web 工具 | Coding agent、開發流程、Claude 優先 |
| [OpenAI Agents SDK](https://platform.openai.com/docs/guides/agents) | OpenAI | handoffs、guardrails、內建 tracing、體積小 | OpenAI 生態、需要合規的生產環境 |
| [CrewAI](https://www.crewai.com/) | CrewAI | 角色式多 agent、原型做得快 | 內容流程、研究、多 agent 確實有用時 |
| [AutoGen](https://microsoft.github.io/autogen/) | Microsoft Research | 多 agent 對話，0.4 版起 async 核心不錯 | 研究與實驗 |
| [Pydantic AI](https://ai.pydantic.dev/) | Pydantic | 型別安全、一等 Pydantic 模型 | 已在用 Pydantic 的 Python 團隊 |
| [smolagents](https://huggingface.co/docs/smolagents/index) | Hugging Face | 極簡、code-as-action | 想親手讀完 agent 原始碼的人 |

幾個觀察：

- **LangChain 和 LangGraph 現在主打可觀測性。** LangSmith 出現之後，用 LangGraph 的主要理由就是 tracing。
- **各大 AI 公司自家的 SDK 正在勝出。** OpenAI、Anthropic、Google 都推出了自家 agent SDK，用在自家模型上，表現與第三方框架相若甚至更好。只用一家供應商的話，就從它的 SDK 開始。
- **「不用框架」依然是合理答案。** 上面的強化型 LLM 循環只有 20 行 Python，簡單場景用框架只會添負擔。

## 深入看 Claude Agent SDK

[Claude Agent SDK](https://docs.claude.com/en/api/agent-sdk/overview) 最初叫 Claude Code SDK，2025 年 9 月改名。它是我知道最乾淨的現代 agent harness 範例，因為它跟 Anthropic 推出給終端用戶的 coding agent，即 Claude Code，用的是*同一套* harness。它在一種特定工作上經過大規模實戰，設計裏處處留着實戰的痕跡。

有四點值得留意。

**1. 少而精的工具。** SDK 內建的工具很少，但每個都好用，包括 `Bash`、`Edit`、`Read`、`Write`、`Glob`、`Grep`、`WebFetch`、`WebSearch`、`Task`（開一個子 agent）。Claude Code 做過的每一個正經 coding 任務，都只是這些工具的組合。你**不需要 50 個工具**，10 個能覆蓋一個領域的好工具已經足夠，其餘交給模型去組合。

**2. 基於檔案的權限與沙盒。** SDK 假設用戶已經授權了特定工具權限，可能細分到目錄，破壞性操作也可以攔下來。harness 層存在的理由就在這裏。**模型是大腦，harness 是手腳，也是拒絕把手伸進火裏的那條脊髓**。

**3. 內建子 agent。** `Task` 工具讓主 agent 開出一個獨立的 Claude 實例，有自己的脈絡視窗、一項專屬任務和一份簡短的回報。我在生產環境見過**唯一穩定 work 的多 agent 編排**就是這種，把昂貴的搜尋和會弄亂主脈絡的長工具鏈交給子 agent。

**4. 記憶與技能（skills）。** 後來的版本加入了基於檔案的記憶（Claude 把 Markdown 筆記寫進磁碟，跨 session 保留），以及 skills，即模型在任務需要時才載入的指引資料夾。兩者都取代了團隊以往要自己寫的黏合程式。

如果你在 Claude 上開發，讀 SDK 原始碼是最快看懂一個好 agent loop 實際樣子的方法，從中學到的很多是「甚麼可以不要」。

## OpenHands：開源的通用 agent

Claude Code 和 Claude Agent SDK 專注寫程式。[OpenHands](https://github.com/All-Hands-AI/OpenHands)（前身 OpenDevin）則是目前最具代表性的**開源**通用軟件工程 agent。想知道在不能倚賴專有工具的情況下，建一個 Devin 級 agent 要做甚麼，就該研究它。

它有幾個亮點。

- **預設 runtime 隔離。** OpenHands 把 agent 的動作放在 Docker 沙盒裏執行，有自己的檔案系統和 shell。你**絕對不**想讓自主 agent 在自己的電腦上跑任意 shell 指令，但預設做到隔離的開源 agent 少得出奇。
- **模型無關。** 透過 [LiteLLM](https://github.com/BerriAI/litellm)，它可以驅動 Claude、GPT、Gemini、DeepSeek、Qwen、Llama、Hermes 或任何支援 tool use 的模型，因此很適合用來測試新開源模型做真實 agent 工作的表現。
- **內建瀏覽器。** OpenHands 附帶 Playwright，agent 可以真正閱讀和操作網頁，不只是抓 HTML。表單填寫、查文件、登入後的後台，純 bash 加 edit 的 agent 做不到，它做得到。
- **公開成績。** OpenHands 經常是 [SWE-bench Verified](https://www.swebench.com/) 上排名最前的開源項目之一，足以說明 harness 做得不錯。

代價是複雜。OpenHands 功能多，零件多、設定多，學習曲線也比自己寫個 loop 陡。不過，想**不簽 NDA** 就從頭到尾研究一個真實的 agent harness，它是目前最好的教材。

同一領域還有兩個值得一看。[Aider](https://aider.chat/) 簡單得多，專注結對編程，處理中小型修改特別順手。[Cline](https://github.com/cline/cline) 是在 VS Code 裏運作的熱門 agent，做法跟 Claude Code 相似，只是嵌在編輯器中。

## Agent 鏈結（chaining）的深度剖析，以及開源模型 Hermes 的位置

「Agent chaining」是個模糊的詞，通常指三件不同的事，混為一談就很容易混亂。

### 1. 單一 agent 內部的 tool call 鏈結

模型呼叫工具 A，拿到結果，決定把結果交給工具 B，如此類推。這就是 agent loop 本身，不需要另一層「chaining」。效果好壞取決於三件事：模型能否跨輪次記住計劃，工具輸出是否乾淨易解析，脈絡膨脹時是否仍然連貫。推理模型（Claude Opus 4.x、GPT-5 和 o 系列、Gemini 2.x Thinking）處理長鏈遠比非推理模型好，任務需要十次以上工具呼叫時差距更大。

### 2. 跨多次 LLM 呼叫的 prompt / workflow chaining

固定的序列，例如抽取 → 驗證 → 摘要 → 翻譯。每一步是獨立的 LLM 呼叫，各有自己的提示詞，控制流程寫死，所以不算 agentic。事先知道步驟時，它仍然是**正確解法**，更便宜、更快，也比讓 agent「自己想辦法」容易除錯得多。LangChain 的 `RunnableSequence`、LangGraph 的固定邊，或普通 Python 函數，表達的都是同一個模式。

### 3. 多 agent 之間的 handoff

Agent A 完成自己的部分，把狀態交給 agent B，agent B 以不同的角色、提示詞，甚至不同的工具繼續。OpenAI Agents SDK 把這個做成內建功能 `handoffs`，CrewAI 整個設計就是角色式 agent 互相傳遞工作。在生產環境，這是**最常出事**的模式。交接的地方，資訊會遺失，責任會混淆，延遲會累積。盡量少用，只在 agent 真的需要放不進同一脈絡的角色或工具時才用。

### 開源模型的位置：Nous Hermes 系列

如果你要在**開源**模型上建 agent，為了成本、私隱或客製化，問題就是哪些開源模型在 tool use 和 chaining 上真的夠穩。過去兩年最一致的答案是 [Nous Research 的 Hermes 系列](https://nousresearch.com/)。Hermes 3（基於 Llama 3.1）和較新的 [Hermes 4](https://nousresearch.com/hermes-4/)（70B 版本同樣基於 Llama 3.1）都針對 function calling、結構化輸出和長而連貫的 agent chain 做過專門微調，工具呼叫採用類似 Claude 的 XML 風格格式。在開放權重模型的 agent 基準上，它們通常排在前列。

用 Hermes 做 agent 的幾個實務重點：

- **Function calling 原生而且可靠。** 給它一個 JSON schema，就會得到格式正確的工具呼叫。大多數微調過的 Llama 變體在這方面差得遠。
- **它認真遵守 system prompt。** Hermes 專門訓練過在 agent 情境下遵守 system prompt 的限制，這點在開源模型上比想像中重要。
- **用 [vLLM](https://github.com/vllm-project/vllm) 或 [SGLang](https://github.com/sgl-project/sglang) 部署。** 兩者都正確支援工具呼叫的 grammar，速度是直接用 Hugging Face `transformers` 的 5 至 10 倍。
- **困難的多步工具使用仍然落後前沿。** 要一個真能關 SWE-bench ticket 的 agent，Claude 和 GPT-5 仍然遙遙領先。Hermes 適合「公司內部 agent 需要一個能幹的開源模型」這個位置。

如果 Hermes 不合用，2026 年 4 月其他值得拿來 benchmark 的開源模型有 [Qwen 3](https://github.com/QwenLM/Qwen3)（特別是 32B 和 MoE 版本）、[DeepSeek V3.1](https://api-docs.deepseek.com/news/news250821)，以及配合 Meta 工具呼叫 prompt 格式的 [Llama 3.3 / 4](https://www.llama.com/)。這個領域變化很快，建議每季重新 benchmark。

## Agent 真正用在哪裏（2026 年 4 月）

扣除 demo 和 LinkedIn 上的炒作，agent 真正在做事的有四個範疇。

### 軟件工程

論成熟程度，寫程式遠遠拋離其他範疇。[Claude Code](https://docs.claude.com/en/docs/claude-code/overview)、[Cursor](https://www.cursor.com/) Agent 模式、[Aider](https://aider.chat/)、[Devin](https://devin.ai/)、[OpenHands](https://github.com/All-Hands-AI/OpenHands) 和十多個同類產品，已經能從頭到尾處理真實 ticket，讀 repo、改檔案、跑測試、開 PR。[SWE-bench](https://www.swebench.com/) 的最高分在 2023 年底約為 2%，用的是完整題組。2026 年，頂尖 agent 在題目較少、經人工核實的 Verified 題組上超過 70%。兩個題組不同，只能粗略比較，但進步確實巨大。軟件工程是 agent 唯一明確在生產環境證明有用的範疇。

### 深度研究（Deep Research）

可以瀏覽、閱讀、整合內容，花幾十分鐘寫出長篇報告的 agent。OpenAI Deep Research、Google Gemini Deep Research 和 Anthropic 的同類產品，用來做市場掃描、文獻整理和盡職調查都很有用。報告很少能直接定稿，但可以把一個下午的搜尋，變成二十分鐘的核對。

### 客服分流

第一線支援、退款資格檢查、知識庫查詢。幾乎一定有人在流程之中，agent 負責搜尋和起草回覆，再由人按下發送。ticket 量夠大，經濟效益就很好。

### 數據工作流程

會寫 SQL、執行、檢查結果、再修改的 agent。text-to-SQL 終於變得有用，原因就在於 agent 遇到錯誤的 schema 或看錯欄位時能自行修正，不會在第一個錯誤就放棄。

### 還沒真正 work 的方向

- **「Agent 把我的工作由頭做到尾」。** demo 很多，實際部署沒有。
- **長時間自主規劃。** 自主行動超過幾小時就會嚴重偏離。
- **非研究用途的開放式瀏覽。** 做深度研究還可以，要達成特定結果就靠不住。

## 誠實的附註

有幾件事很重要，卻很少人提。

### 延遲和成本會疊加

呼叫模型 20 次的 agent，就要付 20 倍的錢。粗心寫成的 agent，一個任務花 5 至 50 美元很平常。設計提示時就要計劃好，盡量用快取、裁剪脈絡、中間步驟用小模型。

### 評估還是一團亂

Agent 很難做單元測試，因為通往正確答案的路徑通常不只一條。目前主要的工具有 [LangSmith](https://smith.langchain.com/)、[Braintrust](https://www.braintrust.dev/)、[Arize Phoenix](https://phoenix.arize.com/) 和 [Langfuse](https://langfuse.com/)，全部都還年輕，沒有一個真正解決問題。你仍然需要由人評分的測試集。

### 安全問題受到低估

Agent 能呼叫的每個工具都是攻擊面。透過檢索文件進行 prompt injection，已經在真實產品上發生過。讓 agent 碰任何重要系統之前，先讀 [Simon Willison 關於 prompt injection 的文章](https://simonwillison.net/tags/prompt-injection/)。

### 多 agent 編排幾乎總是太早做

如果一個提示寫得好、工具齊全的 agent 都做不到，一群 agent 通常也做不到。就算做得到，也會更慢、更貴、更難除錯。永遠**先用單一 agent**，有具體證據顯示分工有幫助，才拆開。

## 接下來會走向哪裡

未來 12 個月我願意下注的兩件事：

1. **Agent 會變成「就是 LLM 的用法」。** 每個正經的 LLM 介面都已經有工具，聊天和 agent 的界線會變得模糊。設計問題會由「要不要做成 agent？」變成「它應該有甚麼工具？」
2. **評估的落差會慢慢收窄。** 像樣的 agent benchmark、更好的 tracing，以及第一批專為 agent 而設的 QA 工具會陸續出現，決定誰能推出產品、誰只能做 demo。

我**不會**下注的是，完全自主、長時間運作的 agent 取代知識工作者，一群特化 agent 解決通用問題，或者出現一個統一所有 agent 的框架。2026 年 4 月真正有用的 agent，範圍明確，工具經過精心挑選，各自取代一個特定的工作流程。

## 延伸閱讀

- [Anthropic, Building effective agents](https://www.anthropic.com/research/building-effective-agents)，近期最清楚的整理
- [OpenAI, A practical guide to building agents](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)
- [A Survey on LLM-based Autonomous Agents](https://arxiv.org/abs/2308.11432)
- [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651)
- [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366)
- [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798)
- [SWE-bench](https://www.swebench.com/)，驅動 coding agent 的基準測試
- [Simon Willison, prompt injection 專欄](https://simonwillison.net/tags/prompt-injection/)

</div>
