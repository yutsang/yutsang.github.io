---
layout: insight
title: "When a small language model earns its place"
date: 2026-12-21
tags: [AI, Engineering]
permalink: /insights/small-language-model-engineering-choice/
hero_image: https://ytsang.com/images/og/small-language-model-engineering-choice.png
excerpt: "A small model is not a selling point, it is an engineering choice. When the pressures that justify one are present, when a large model is enough, and why the escalation rule in a cascade is the part to design."
---

This is mostly a concept and trade-off piece. I have not run the comparison it describes. The only measurements in it are one set of results from a friend's tests, set out in their own section, and there is no case study.

A small language model is not a selling point. It is an engineering choice, and like most engineering choices it is worth making only when something pushes you towards it. Most organisations can deploy a large model, either through a hosted API or on their own hardware, so "a large model will not run on our device" is usually not the real reason. The better question is why you would pick the small one when the large one is available.

## When a small model is worth it

Five pressures make a small model worth considering. One strong pressure can be enough. With none of them, there is little reason to choose it.

Volume. A single model call costs little. The same call made on every document in a large backlog, or on every message in a live stream, adds up, and a model that costs less per call changes the total. The question is how much of that volume is routine enough for the cheaper model to handle.

Latency. If a response has to arrive inside a tight time budget, as part of a user interaction or another system's request, a smaller model usually answers sooner. Usually, not always: the serving setup and the length of the output matter as much as the model size.

Cost sensitivity. This is volume seen from the budget side. If the work only makes sense below a certain cost per item, that ceiling can decide the model for you.

Data that cannot leave the institution. Sometimes the rule is that the text may not be sent to an outside provider. That points to running a model yourself, and a smaller model is easier to host on hardware you already have. It is the hosting requirement doing the work here, not the size as such. A large open-weight model run in-house satisfies the same rule if you can afford the hardware. My note on [the open-weight model landscape](/insights/kimi-k3-local-model-ecosystem/), written in July 2026 and updated in December, covers some of the options.

A version that does not change. Hosted model versions are retired on the provider's schedule, and results can shift when you move to the replacement. A model whose weights you hold does not change unless you change it. That helps when you need to reproduce an earlier result or show an auditor the exact system that produced a decision. Again this is about holding the weights, which a large open-weight model also gives you.

## When the large model is enough

If none of these pressures applies, use the large model. A small model is not free. Someone has to build an evaluation set, test it, decide what it is allowed to handle, host it or arrange hosting, and keep doing that as the work and the models change. That is engineering time spent to save money or meet a constraint. With no money to save and no constraint to meet, the time is wasted, and the large model is also the safer default on the cases nobody thought to test.

A reasonable order is to start with the large model to learn what the task needs, then ask whether a stable, repetitive part of it can move to a small one. Moving down later is easier than discovering, after a build, that the small model was never going to be enough.

## The cascade

The usual way to get the saving without taking all the risk is a cascade. The small model handles the everyday cases. Hard ones go up to a large model or to a person. The saving comes from the share that never goes up, and the safety comes from the ones that do.

The part to design carefully is the rule that decides what goes up. Several signals are available, and none is enough alone. The model's own confidence is cheap to read but can be poorly calibrated, so a wrong answer may arrive sounding sure. Checks on the output catch a different kind of error: whether it matches the expected format, whether the figures add up, whether a second pass gives the same answer. Features of the input, such as an unusual document type, a language the small model handles badly or an unusually long text, can send a case up before the model tries it. And the consequence of a mistake matters as much as the difficulty. A case that is easy but costly to get wrong may belong with the large model or a person anyway.

The rule has a cost at both ends. If it sends too much up, the saving disappears and you have built a more complicated way to run the large model. If it sends too little, wrong answers pass through unchecked, and they are the hardest errors to see because nobody looked.

## One friend's measurements

I did not run these numbers. A friend tested local models on a workstation with a modified RTX 4090 with 48GB of memory and 64GB of RAM, using 560 coding questions that are graded automatically. The weights were community releases and the inference engine was one the friend built. Each configuration was run once with a single seed, and the runs were made on different days with different builds of the inference software, so the speeds do not come from one identical setup. The figures describe that machine and nothing else. They do not describe the official releases or other hardware.

The highest score came from a 30B dense model, at 521 of 560 (93.0%). The next best settings tied at 517, so the lead is four questions, which I would not call a clear difference in quality. It generated at a median of 184 tokens per second but wrote about 1,800 tokens per answer, and the full run took 101 minutes. That was the slowest of the models at their default or baseline settings, although two higher effort settings of other models took longer. The fastest setting on the same 560 questions was a mixture-of-experts model, which activates only a fraction of its parameters for each token. Its median was 407 tokens per second and it finished in 23.5 minutes, but it scored 485 of 560 (86.6%).

Quality, speed and output length trade against each other, and a dense model and a mixture-of-experts model have different shapes. A model like the first one suits unhurried review work, such as checking another model's output. It is a poor fit as the main workhorse. Either way, this is one machine's results and not a rule.

## What I cannot tell you

I cannot say what escalation rate to expect, or how good the rule will be. That depends on your cases, and it has to be measured on a labelled sample of them. Three numbers are worth tracking once you have one: the share of cases escalated, the wrong answers that were not escalated, and the full cost per case, including the time of the people who handle the escalations. Without the second number a cascade can look cheap and fine while errors go through.

Whether the small model fails often enough, and in ways it cannot recognise itself, to make a cascade not worth building is something only that sample will show.
