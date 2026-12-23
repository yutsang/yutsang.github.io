---
layout: insight
title: "Kimi K3 and the Two Kinds of Open Model"
date: 2026-07-19
updated: 2026-12-23
tags: [AI, LLM, Open Source]
permalink: /insights/kimi-k3-local-model-ecosystem/
hero_image: https://ytsang.com/images/og/kimi-k3-local-model-ecosystem.png
excerpt: "Moonshot's Kimi K3 is a 2.8-trillion-parameter open-weight model that scores close to the best closed models. Open weights do not make it something you can run at home, and that gap matters more than the benchmark table."
---

When Moonshot AI announced Kimi K3 in mid-July 2026, the headline was size: [2.8 trillion parameters](https://tomshardware.com/tech-industry/artificial-intelligence/moonshot-releases-2-8-trillion-parameter-kimi-k3), the largest open-weight model anyone had released. The second headline was the benchmarks, which put it close to Claude and GPT at the top of the table. Both are worth looking at. But the point that matters more for most readers is simpler. "Open-weight" and "runnable on your own machine" are two different properties, and K3 has only the first.

## What K3 is

Moonshot described K3 at its announcement on 16 July 2026 as a sparse mixture-of-experts model with a 1M-token context window, native vision and an always-on thinking mode. It uses two techniques Moonshot had already published: Kimi Delta Attention, a hybrid linear attention scheme that speeds up decoding on very long contexts, and Attention Residuals, which Moonshot says improve training efficiency. At launch it was available only through Moonshot's own API, with the weights promised for 27 July.

On [Artificial Analysis's Intelligence Index](https://artificialanalysis.ai/articles/kimi-k3-achieves-3-in-the-artificial-analysis-intelligence-index-comparable-to-opus-4-8-and-gpt-5-5) it came third on 17 July 2026, behind Claude Fable 5 and GPT-5.6 Sol and just ahead of Claude Opus 4.8. On Artificial Analysis's long-horizon knowledge-work evaluation it was second only to Fable 5, and Moonshot's own figures have it leading several agentic coding and browsing benchmarks. [Simon Willison's "SVG of a pelican riding a bicycle" test](https://simonwillison.net/2026/Jul/16/kimi-k3/), which he himself calls a weak benchmark, showed a visible improvement over K2.5.

Two things temper that. Most of the numbers available in mid-July 2026 were Moonshot's own or came from a single evaluator, so treat them as directional. And [Artificial Analysis](https://artificialanalysis.ai/articles/kimi-k3-achieves-3-in-the-artificial-analysis-intelligence-index-comparable-to-opus-4-8-and-gpt-5-5) measured K3's hallucination rate on its knowledge test going up from 39% to 51% compared with K2.6, even as its accuracy rose from 33% to 46%; [The Decoder](https://the-decoder.com/kimis-open-model-k3-nears-gpt-5-6-sol-and-fable-5-while-signaling-the-end-of-super-cheap-chinese-ai/) reported the same trade-off.

The price changed too. K3 was listed at $3 per million input tokens and $15 per million output, against $0.95 and $4 for K2.6, on Moonshot's [K3 pricing page](https://kimi.com/resources/kimi-k3-pricing) and [K2.6 pricing page](https://kimi.com/resources/kimi-k2-6-pricing) as checked in December 2026. Moonshot has released newer variants since, such as [K3.1 Pro in October 2026](https://simonwillison.net/2026/Oct/23/), so check the current rates before relying on these. Chinese open-weight labs have usually priced below the closed labs, so a move from $0.95 and $4 to $3 and $15 is a shift. This post did not compare it with a closed model's price on a given date.

## What it means for Claude and Codex

When K3 launched, the effect on Claude looked small in the short run. Fable 5 was still ahead on the evaluations Artificial Analysis weights most heavily. Writing, conversation and the product around the model (Projects, Artifacts, Cowork) do not show up in a benchmark, so the numbers say little about them. K3's gains are concentrated in agentic coding and tool use, which is what Moonshot optimised for.

What had changed was the distance. A year before the launch, "open-weight Chinese model" and "frontier lab model" were separate conversations. With K3 they became the same conversation, and a $3/$15 alternative that was mostly competitive made premium pricing harder to defend, whatever the leaderboard said in a given week.

OpenAI's [April 2026 Codex update](https://openai.com/index/codex-for-almost-everything/) added background computer use on the Mac, an in-app browser, more than 90 plugins and a memory preview. One reading is that, once a credible open model gets close enough on raw coding, per-token intelligence stops being a moat, because anyone with the hardware can fine-tune and deploy open weights. An agent that can see your screen, drive your apps and remember how you work is much harder to copy. That is an interpretation, not something OpenAI has said.

## Open weights, but whose hardware?

This is the part most of the K3 coverage skipped.

Local inference is limited by memory. The model has to fit in VRAM (or unified memory), and once it fits, speed depends mostly on memory bandwidth, because generating each token means reading the model's active weights from memory again. A dense model reads all of its weights for every token. A mixture-of-experts model reads only the experts it routes that token to, but every expert still has to sit in memory, so the memory requirement follows the total size and the speed follows the active size. Raw compute matters less. In practice that gives four rough tiers, as of mid-2026. A consumer GPU with 8 to 12 GB is comfortable with 3 to 8B models. A high-end card with 24 to 32 GB, an RTX 5090 for example, runs quantised 30B-class models well and is about the ceiling for one person's single-GPU desk. Machines with large unified memory, such as high-end Macs with 128 GB or more, can hold bigger quantised models, at lower memory bandwidth and therefore slower generation than a GPU. Beyond that, the 70B-plus dense models and large MoE models need data-centre cards with 80 GB or more each, usually several of them in one server or across servers.

K3 is 2.8 trillion parameters. Even squeezed to 2 bits per weight, that is about 700 GB before the KV cache. When the weights did come out on 27 July 2026, as promised, [the native MXFP4 checkpoint needed roughly 1.4 TB of memory](https://thenewstack.io/kimi-k3-open-weights/), which means a multi-node cluster, not a workstation. Moonshot's [Kimi K3 License](https://github.com/MoonshotAI/Kimi-K3/blob/main/LICENSE) is a bespoke licence, not the modified MIT licence K2 used. Reporting by [VentureBeat](https://venturebeat.com/technology/kimi-k3s-full-weights-are-here-but-theyre-open-with-a-caveat-what-enterprises-should-know) and [Simon Willison](https://simonwillison.net/2026/jul/27/kimi-k3) says it reads like MIT for most of its length, allowing download, self-hosting and fine-tuning, but requires the "Kimi K3" name to be shown prominently above a scale threshold (reported as 100 million users or $20 million in monthly revenue) and requires a separate agreement for larger companies and for model-as-a-service businesses. This post did not read the full licence text, so read it before relying on any of that. The hardware rules out almost everyone anyway.

<figure class="post-figure" style="max-width:480px"><img decoding="async" width="480" height="388" src="/images/posts/kimi-memory.svg" alt="Horizontal bar chart on a log scale. A consumer GPU has 8 to 12 GB. A high-end GPU has 24 to 32 GB. A Mac with large unified memory has 128 GB or more. Kimi K3 at 2 bits per weight needs about 700 GB before the KV cache. The native MXFP4 checkpoint needs about 1.4 TB." loading="lazy"><figcaption>Sizes as stated in the text, as of mid-2026. Each gridline is ten times the one before. The lighter part of a bar is the range the text gives, and the dashed arrow means 128 GB or more.</figcaption></figure>

What K3's open weights give in practice, then, is self-hosting for organisations that already run large GPU clusters: deployment on their own infrastructure, fine-tuning without depending on one vendor's API, and a frontier-class option that is neither American nor tied to a single provider. That is worth a lot to those organisations. It does nothing for an individual developer with a laptop.

## Two tracks

The local-model world in 2026 is really two separate things that share the label "open".

The first is small models, roughly 1 to 9B parameters, and it is the one that does reach ordinary hardware. Gemma, Qwen and Phi all have small variants that run on machines people already own, and 4-bit quantisation (GGUF, EXL2) gets a 7B model into 4 to 6 GB. A pattern practitioners describe is to run the agent loop on a local small model and send only the hard turns to a cloud model: a light router watches for low-confidence answers or malformed tool calls and escalates those. A lot of routine work, such as classification, extraction and summarisation, never needed a trillion-parameter model.

The second is frontier-class open-weight models, K3 and its peers, which keep getting larger faster than consumer hardware improves. Open here means open to whoever already has the infrastructure: cloud providers, large enterprises and well-funded labs. Hobbyists and most startups use these through an API like anything else.

Reading K3 as good news for the small-model story gets it the wrong way round. It shows frontier capability moving further from what one person can run.

## What reaches everyone anyway

Even if you never touch K3's weights, some of it spreads. The techniques are published (Kimi Delta Attention, Moonshot's Muon-based training recipe, the Agent Swarm orchestration pattern), and smaller open models tend to pick up ideas like these within months. A credible open model at $3/$15 may also put some pressure on closed-model pricing at every tier. For most people, though, K3 is a model they will use through an API, if at all.

## Background: how Moonshot got here

Moonshot moved quickly. In July 2025 it released Kimi K2 and committed to open weights after DeepSeek had taken most of the attention. K2.6 in April 2026 was the first open-weight model to lead SWE-bench Pro outright, at 58.6% against GPT-5.4's 57.7% and Claude Opus 4.6's 53.4%, according to Moonshot's [K2.6 release post](https://www.kimi.com/blog/kimi-k2-6). Those are vendor-reported figures. K3 arrived in July, just before the World Artificial Intelligence Conference in Shanghai.

Related posts: [the AI agents overview](/insights/ai-agents-overview/) and [the loop engineering notes](/insights/loop-engineering-agent-stack/).

## Sources

Figures are as reported in July 2026 unless a date is given, and prices and rankings have moved since.

- [Tom's Hardware: Moonshot releases the 2.8-trillion-parameter Kimi K3](https://tomshardware.com/tech-industry/artificial-intelligence/moonshot-releases-2-8-trillion-parameter-kimi-k3)
- [Artificial Analysis: Kimi K3 on the Intelligence Index](https://artificialanalysis.ai/articles/kimi-k3-achieves-3-in-the-artificial-analysis-intelligence-index-comparable-to-opus-4-8-and-gpt-5-5) and [The Decoder's coverage](https://the-decoder.com/kimis-open-model-k3-nears-gpt-5-6-sol-and-fable-5-while-signaling-the-end-of-super-cheap-chinese-ai/)
- [Simon Willison on K3 and the pelican test](https://simonwillison.net/2026/Jul/16/kimi-k3/)
- [Moonshot pricing: K3](https://kimi.com/resources/kimi-k3-pricing) and [K2.6](https://kimi.com/resources/kimi-k2-6-pricing)
- [The New Stack: K3 open weights](https://thenewstack.io/kimi-k3-open-weights/)
- [OpenAI: Codex for (almost) everything](https://openai.com/index/codex-for-almost-everything/)
- [Moonshot: Kimi K2.6 release post](https://www.kimi.com/blog/kimi-k2-6)
- [Simon Willison on K3.1 Pro, October 2026](https://simonwillison.net/2026/Oct/23/)
- [Moonshot: Kimi K3 License (GitHub)](https://github.com/MoonshotAI/Kimi-K3/blob/main/LICENSE)
- [VentureBeat: K3 weights are open, with a caveat](https://venturebeat.com/technology/kimi-k3s-full-weights-are-here-but-theyre-open-with-a-caveat-what-enterprises-should-know)
- [Simon Willison on the K3 weights release, 27 July 2026](https://simonwillison.net/2026/jul/27/kimi-k3)
