---
layout: insight
title: "The Agent Can't Grade Its Own Work"
date: 2026-09-10
tags: [AI, Agents, Engineering]
permalink: /insights/agent-cant-grade-itself/
thumbnail: https://images.unsplash.com/photo-1564457461758-8ff96e439e83?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1564457461758-8ff96e439e83?w=2000&q=90&auto=format&fit=crop
excerpt: "This year's agent-trust debate keeps reaching for the same fix: have one LLM grade another's output. A 2026 paper tested that at scale and found the best LLM judge barely beat a coin flip on the harder benchmark, while a small classifier on decades-old TF-IDF word features beat it easily. A look at what Anthropic, OpenAI, AWS, and one production team are actually converging on instead, and how a pipeline already built here fits the same pattern."
---

## Trust became this year's actual bottleneck

Gartner published its first standalone Hype Cycle for Agentic AI on April 2, 2026, breaking it out from the general AI hype cycle for the first time. Twenty-seven agentic technologies made the list. Most sit at the Peak of Inflated Expectations, on their way down.

The adoption numbers back that up. Gartner's own CIO survey found 17% of organizations had actually deployed an AI agent, 42% planning to within a year, and 22% more within two. Gartner is forecasting that more than 40% of agentic AI projects get canceled by the end of 2027, for three reasons that keep recurring: cost overruns, unclear ROI, governance failures.

The failures behind that forecast are concrete. Agents hallucinating approvals inside procurement workflows. A single multi-agent loop burning through a five-figure API bill overnight. Write operations against a production system going out with no human ever in the loop.

## The obvious fix doesn't hold up

The instinctive answer to "how do we know the agent's output is right" is to have a second model check the first one's work. It's cheap to build, and it scales the way the rest of the system does. It also feels like verification, which is exactly the problem.

A [2026 paper](https://arxiv.org/abs/2606.09863) out of the University of Colorado, submitted to an ICML workshop, tested that instinct at scale. The authors ran 9,876 tau2-bench trajectories and 1,879 AppWorld trajectories through five LLM judges, each tried with five prompting strategies. The judges had to spot false success, where the agent says it finished and the environment shows it didn't. The best combination scored an AUROC of 0.65 on tau2-bench and 0.54 on AppWorld, which on the harder benchmark is barely better than a coin flip.

Buried in the same paper: lightweight detectors built on TF-IDF word features and an ordinary classifier, with no LLM involved, scored 0.83 AUROC on tau2-bench and 0.95 on AppWorld, at 3,300 times lower latency than the judges. They have to be trained for each domain, so they aren't free. Still, a word-weighting scheme from the 1970s beat every judge built on a frontier model.

## A number worth being suspicious of

A "37% gap between benchmark scores and real-world performance" figure has been circulating in agent-reliability writing all year. Tracing it back, the primary source is a Kili Technology blog post introducing their own in-house evaluation framework. It's a real number from a real company, but it comes from a vendor blog with an undisclosed methodology and no peer review. A second site citing the same "roughly 37%" doesn't show independent methodology either, and reads more like a re-citation than a second measurement.

The same source's other number is more usable precisely because it's disclosed: 56.6% task success across 6,259 real agent trajectories, a stated sample against a stated outcome.

Numbers that get repeated often enough start to feel verified without ever being checked. I've caught myself doing exactly that, more than once.

## What's actually converging

Anthropic's own "Building Effective Agents" guide runs guardrails as a separate model instance from the one producing the output, and recommends a second call evaluating the first only when there are clear evaluation criteria. It also says an agent needs "ground truth" from the environment at each step, such as tool-call results or code execution, to assess its own progress.

OpenAI's 2026 Agents SDK reframes the whole problem around safely running a loop, with sandboxed execution, permission boundaries, durable resumable state, and human approval gates in front of anything sensitive. OpenAI is also shutting down its own static Evals platform this year, read-only from October 31 and gone by November 30. I read that as a quiet admission that a fixed benchmark harness isn't the long-term answer either.

AWS shipped something more structural in August: Dogwood, a runtime policy layer built on their Cedar authorization language, extended with temporal logic so a rule can reference a sequence of past actions as well as the current one. A rule can block a tool once an agent has touched sensitive data, evaluated deny-by-default, and the agent never sees the policy logic, so no amount of clever prompting routes around a rule it can't read.

And from an actual production team: Replit has written about deliberately moving away from a single agent handling many tools, specifically because that raised the error rate, toward many agents each scoped to the smallest task that makes sense.

## What this already looks like, built

None of this is hypothetical for me. The [equity-research pipeline](/insights/fail-closed-equity-research/) I wrote up last month already does a version of most of the patterns above, and I built it before reading any of these papers. Its validation module, which the model can't see or influence, follows the same idea as Dogwood's policy separation. Before the pipeline runs at all, a human sees the assumptions. That is the one deliberate pause in an otherwise automatic process, and about as close to staged autonomy as a personal project gets. Every run also leaves behind a point-in-time, immutable snapshot, which is what a durable checkpoint looks like without the enterprise tooling around it.

## The actual question

"How capable is this agent" is the wrong first question. The one worth asking is narrower: what, other than another copy of the same model, is checking its work? Every source here disagrees with the others on plenty. Different architecture, different vendor, different idea of what problem they're even solving. All the same, they land on the same answer. Something outside the model. Something the model can't argue with.

