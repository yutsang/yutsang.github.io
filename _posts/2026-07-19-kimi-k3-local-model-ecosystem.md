---
layout: insight
title: "Kimi K3 and the Two Kinds of Open Model"
date: 2026-07-19
updated: 2026-12-13
tags: [AI, LLM, Open Source]
permalink: /insights/kimi-k3-local-model-ecosystem/
thumbnail: https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=2000&q=90&auto=format&fit=crop
excerpt: "Moonshot's Kimi K3 is a 2.8-trillion-parameter open-weight model that scores close to the best closed models. Open weights do not make it something you can run at home, and that gap matters more than the benchmark table."
---

When Moonshot AI announced Kimi K3 in mid-July 2026, the headline was size: [2.8 trillion parameters](https://tomshardware.com/tech-industry/artificial-intelligence/moonshot-releases-2-8-trillion-parameter-kimi-k3), the largest open-weight model anyone had released. The second headline was the benchmarks, which put it close to Claude and GPT at the top of the table. Both are worth looking at. But the thing I keep coming back to is simpler. "Open-weight" and "runnable on your own machine" are two different properties, and K3 has only the first.

## What K3 is

K3 is a sparse mixture-of-experts model with a 1M-token context window, native vision and an always-on thinking mode. It uses two techniques Moonshot had already published: Kimi Delta Attention, a hybrid linear attention scheme that speeds up decoding on very long contexts, and Attention Residuals, which Moonshot says improve training efficiency. At launch it was available only through Moonshot's own API, with the weights promised for 27 July.

On [Artificial Analysis's Intelligence Index](https://artificialanalysis.ai/articles/kimi-k3-achieves-3-in-the-artificial-analysis-intelligence-index-comparable-to-opus-4-8-and-gpt-5-5) it came third, behind Claude Fable 5 and GPT-5.6 Sol and just ahead of Claude Opus 4.8. On Artificial Analysis's long-horizon knowledge-work evaluation it was second only to Fable 5, and Moonshot's own figures have it leading several agentic coding and browsing benchmarks. Simon Willison's "SVG of a pelican riding a bicycle" test, informal but run against every major model for years, showed a visible improvement over K2.5.

Two things temper that. Most of the numbers at the time of writing were Moonshot's own or came from a single evaluator, so treat them as directional. And Artificial Analysis measured K3's hallucination rate going up compared with K2.6, even as its accuracy on the same knowledge test improved.

The price changed too. K3 costs $3 per million input tokens and $15 per million output, against $0.95 and $4 for K2.6. These are launch list prices; check the current rates before relying on them. That puts it in the same bracket as Claude's Sonnet line. Chinese open-weight labs have usually priced to undercut, so this is a change of posture: Moonshot is charging what a frontier model costs to serve, and no longer feels it has to win on price.

## What it means for Claude and Codex

For Claude, not much in the short run. Fable 5 is still ahead on the evaluations Artificial Analysis weights most heavily, and in my view Claude still wins on writing, on conversation, and on the product around the model (Projects, Artifacts, Cowork), none of which shows up in a benchmark. K3's gains are concentrated in agentic coding and tool use, which is what Moonshot optimised for.

What has changed is the distance. A year earlier, "open-weight Chinese model" and "frontier lab model" were separate conversations. With K3 they are the same conversation, and a $3/$15 alternative that is mostly competitive makes premium pricing harder to defend, whatever the leaderboard says in a given week.

OpenAI's direction with Codex during 2026 looks like a response to exactly this. Its April update added background computer use on the Mac, an in-app browser, more than 90 plugins and a memory preview. Once a credible open model gets close enough on raw coding, per-token intelligence stops being a moat, because anyone with the hardware can fine-tune and deploy open weights. An agent that can see your screen, drive your apps and remember how you work is much harder to copy, and that is where OpenAI seems to be putting its effort.

## Open weights, but whose hardware?

This is the part most of the K3 coverage skipped.

Local inference is limited by memory. The model has to fit in VRAM (or unified memory), and once it fits, speed depends mostly on memory bandwidth, because generating each token means streaming the weights through the GPU again. Raw compute matters less. In practice that gives three rough tiers. A consumer GPU with 8 to 12 GB is comfortable with 3 to 8B models. A high-end card with 24 to 32 GB, an RTX 5090 for example, runs quantised 30B-class models well and is about the ceiling for one person's desk. Anything bigger, the 70B-plus dense models and large MoE models, needs data-centre cards with 80 GB or more each, usually several of them.

K3 is 2.8 trillion parameters. Even squeezed to 2 bits per weight, that is about 700 GB before the KV cache. When the weights did come out on 27 July, as promised, the native MXFP4 checkpoint needed roughly 1.4 TB of memory, which means a multi-node cluster, not a workstation. The licence allows download, self-hosting and fine-tuning. The hardware rules out almost everyone.

What K3's open weights give in practice, then, is self-hosting for organisations that already run large GPU clusters: deployment on their own infrastructure, fine-tuning without depending on one vendor's API, and a frontier-class option that is neither American nor tied to a single provider. That is worth a lot to those organisations. It does nothing for an individual developer with a laptop.

## Two tracks

The local-model world in 2026 is really two separate things that share the label "open".

The first is small models, roughly 1 to 9B parameters, and it is the one that does reach ordinary hardware. Gemma, Qwen and Phi all have small variants that run on machines people already own, and 4-bit quantisation (GGUF, EXL2) gets a 7B model into 4 to 6 GB. A pattern practitioners describe is to run the agent loop on a local small model and send only the hard turns to a cloud model: a light router watches for low-confidence answers or malformed tool calls and escalates those. A lot of routine work, such as classification, extraction and summarisation, never needed a trillion-parameter model.

The second is frontier-class open-weight models, K3 and its peers, which keep getting larger faster than consumer hardware improves. Open here means open to whoever already has the infrastructure: cloud providers, large enterprises and well-funded labs. Hobbyists and most startups use these through an API like anything else.

Reading K3 as good news for the small-model story gets it the wrong way round. It shows frontier capability moving further from what one person can run.

## What reaches everyone anyway

Even if you never touch K3's weights, some of it spreads. The techniques are published (Kimi Delta Attention, Moonshot's Muon-based training recipe, the Agent Swarm orchestration pattern), and smaller open models tend to pick up ideas like these within months. A credible open model at $3/$15 also puts some pressure on closed-model pricing at every tier. For most people, though, K3 is a model they will use through an API, if at all.

## Background: how Moonshot got here

Moonshot moved quickly. In July 2025 it released Kimi K2 and committed to open weights after DeepSeek had taken most of the attention. K2.5 followed in January 2026 with Agent Swarm, which coordinates up to 100 sub-agents in parallel. K2.6 in April was the first open-weight model to lead SWE-bench Pro outright, at 58.6% against GPT-5.4's 57.7% and Claude Opus 4.6's 53.4%, and scaled Agent Swarm to 300 sub-agents. A coding-specialised K2.7-Code came in June, though without independent SWE-bench numbers. K3 arrived in July, just before the World Artificial Intelligence Conference in Shanghai.
