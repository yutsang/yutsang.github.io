---
layout: insight
title: "The Agent Can't Grade Its Own Work"
date: 2026-09-10
updated: 2026-12-23
tags: [AI, Agents, Engineering]
permalink: /insights/agent-cant-grade-itself/
hero_image: https://ytsang.com/images/og/agent-cant-grade-itself.png
excerpt: "The usual fix for agent reliability is to have one LLM grade another. A 2026 paper found the best LLM judge barely beat a coin flip on the harder benchmark, while a plain TF-IDF classifier beat it easily. What Anthropic, OpenAI, AWS and Replit do instead."
---

## Trust is the bottleneck

Gartner put out its first Hype Cycle for Agentic AI in [April 2026](https://www.gartner.com/en/articles/hype-cycle-for-agentic-ai), with agentic AI as a whole sitting at the Peak of Inflated Expectations. The same piece cites Gartner's 2026 CIO survey: only 17% of organisations had deployed AI agents, though more than 60% expected to within two years. A year earlier Gartner had [predicted in a June 2025 press release](https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027) that more than 40% of agentic AI projects would be cancelled by the end of 2027, citing rising costs, unclear business value and weak risk controls.

Most of those reasons come back to one problem: nobody can say with confidence whether the agent did what it claims.

## The obvious fix doesn't hold up

<figure class="post-figure"><img decoding="async" width="640" height="350" src="/images/posts/agent-checks.svg" alt="Two ways to judge agent output: a second model checking the first one's work, or tests, rules and a human sample outside the model." loading="lazy"><figcaption>A diagram of the two set-ups, not a chart of data. The paper's judge accuracy figures (AUROC) are in the text below.</figcaption></figure>

The instinctive answer to "how do we know the agent's output is right" is to have a second model check the first one's work. It's cheap to build and it scales the way the rest of the system does. It also feels like verification, which is the trouble.

A [2026 paper](https://arxiv.org/abs/2606.09863), accepted to the FAGEN workshop at ICML 2026, tested that instinct at scale. It ran 9,876 tau2-bench trajectories and 1,879 AppWorld trajectories through five LLM judges, each with five prompting strategies. The judges had to spot false success, where the agent says it finished and the environment shows it didn't. No combination beat an AUROC of 0.65 on tau2-bench, and on AppWorld the best was 0.54, barely better than a coin flip.

The same paper also built lightweight detectors from TF-IDF word features and an ordinary classifier, with no LLM involved. They scored 0.83 AUROC on tau2-bench and 0.95 on AppWorld, at about 1/3,300 the latency of the judges. They have to be trained for each domain, so they aren't free. Still, a word-weighting scheme from the 1970s beat every judge built on a frontier model.

<figure class="post-figure" style="max-width:440px"><img decoding="async" width="440" height="316" src="/images/posts/agent-auroc.svg" alt="Grouped bar chart of AUROC. On tau2-bench the best LLM judge scores 0.65 and the TF-IDF classifier 0.83. On AppWorld the best LLM judge scores 0.54 and the TF-IDF classifier 0.95. A dashed line at 0.50 marks coin-flip level." loading="lazy"><figcaption>AUROC, higher is better. The figures are the ones quoted in the text above, as reported in the paper. The judge bars show the best result across five judges and five prompting strategies.</figcaption></figure>

## A number worth being suspicious of

A "37% gap between benchmark scores and real-world performance" figure has been circulating in agent-reliability writing all year. Traced back, it comes from a [Kili Technology blog post](https://kili-technology.com/blog/ai-agent-benchmarks), which attributes it to "aggregated enterprise deployment data" with no sample, method or source. Other sites quoting "roughly 37%" are re-citing the same post, not measuring it again.

Numbers that get repeated often enough start to feel verified without ever being checked.

## What's converging instead

Anthropic's [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) guide runs guardrails as a separate model instance from the one producing the output, and recommends a second call evaluating the first only when there are clear evaluation criteria. It also says an agent needs "ground truth" from the environment at each step, such as tool-call results or code execution, to judge its own progress.

OpenAI's [2026 update to the Agents SDK](https://openai.com/index/the-next-evolution-of-the-agents-sdk/) frames the problem as running a loop safely: sandboxed execution, permission boundaries, resumable state and human approval in front of anything sensitive. OpenAI is also [retiring its Evals API and dashboard](https://developers.openai.com/api/docs/deprecations), announced on 3 June 2026, with existing evals read-only from 31 October 2026 and the shutdown scheduled for 30 November 2026, and pointing users to Promptfoo. That date has now passed, and this post has not checked whether the shutdown went ahead as scheduled. I read that as a quiet admission that a fixed benchmark harness isn't the long-term answer either.

AWS went further in August 2026 with [Dogwood](https://aws.amazon.com/blogs/opensource/introducing-dogwood-runtime-verification-for-ai-agents/), an open-source extension of its Cedar policy language. Cedar judges each request on its own; Dogwood adds temporal operators so a rule can look at the agent's recent history, for example blocking a tool once the agent has touched sensitive data, or capping a running total. It keeps Cedar's deny-by-default semantics, and the policy is enforced at runtime outside the model, so the agent can't talk its way past it.

Replit, running agents in production, [moved away](https://langchain.com/breakoutagents/replit) from one agent managing many tools because "the chance of error increased", and limited each agent to the smallest task it could do.

## What this looks like in a small project

The [equity-research pipeline](/insights/fail-closed-equity-research/) described in an earlier post already does a version of most of this. Its validation module, which the model can't see or influence, works on the same idea as Dogwood's policy separation. Before the pipeline runs, a human sees the assumptions: the one deliberate pause in an otherwise automatic process. The December 2026 rerun of the SK hynix example skipped that pause and listed its assumptions in the report instead, as the [earlier post](/insights/fail-closed-equity-research/) now says. Every run also leaves a point-in-time snapshot that is never edited, which is what a durable checkpoint looks like without enterprise tooling around it.

The division of labour in that project is simple: the model researches and writes the prose, Python produces every number, the validation module can stop the run, and a person approves the assumptions.

## The question to ask first

"How capable is this agent?" is the wrong first question. The better one is narrower: what, other than another copy of the same model, is checking its work? The sources above disagree on plenty, from architecture to what problem they think they are solving. They still end up in the same place. Anthropic uses environment feedback, OpenAI uses sandboxes and approval gates, AWS uses a policy engine, Replit uses narrow scopes, and in each case the check is something the model's output cannot change.
