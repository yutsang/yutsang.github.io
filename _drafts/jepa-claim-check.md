---
layout: insight
title: "Someone says they solved JEPA. Here's how you'd check."
tags: [AI, Research]
permalink: /insights/jepa-claim-check/
hero_image: https://ytsang.com/images/og/jepa-claim-check.png
excerpt: "A PhD student says he has completely solved JEPA, with no paper, code or demo attached. This is what is public, what his earlier preprint does and does not show, and what would have to appear before the claim counts."
---

On 13 December 2026 Junhan Sun of Zhejiang University posted on X that he had "completely solved JEPA" and would open-source it. The post carries no paper, code or demo, and when I checked on 16 December none had appeared for that claim. This post is about how you would check a claim like this, and it takes no side on whether he is right.

## What was said, and what was not

The [post](https://x.com/DavidSunok47/status/2132123317746499813) went up on 13 December at 14:39 UTC. It has three sentences. One says he has completely solved JEPA, one says a new multimodal era is coming, and one says he will open-source it. It does not name a model, a benchmark or a result.

Yann LeCun, who proposed JEPA, replied that evening with [a single eyes emoji](https://x.com/ylecun/status/2132212969824227661). The next day he wrote ["4 years. There have been 4400 papers on JEPA since then."](https://x.com/ylecun/status/2132430622522036496) That was an answer to [another user](https://x.com/xucian_/status/2132378755733840042) who had asked whether he was cooking anything yet. It does not mention Sun's claim. Some write-ups also quote LeCun saying "we'll see the results". I did not find that in the replies of his that I could read, so I have left it out.

Chinese press reports, for example [this one from NetEase](https://www.163.com/dy/article/LE6RHESI0553T4Y3.html), say that Hao Zhao of Tsinghua, a co-author of Sun's earlier paper, publicly called the direction right and said the results beat several benchmarks. I could not find the original post and the reports give no numbers, so none of it counts as evidence below.

## What JEPA is

Suppose you cover part of a photograph of a street and ask someone what is under the cover. A good answer is "a bus stop with a queue". Nobody repaints every pixel. A JEPA, a Joint-Embedding Predictive Architecture, is built on that idea. An encoder turns the visible part of an input into a compact representation. A predictor then guesses the representation of the hidden part, or of the next moment, instead of its pixels or words. LeCun set the idea out in [a 2022 position paper](https://openreview.net/forum?id=BZ5a1r-kVsf), and the line since includes [I-JEPA](https://arxiv.org/abs/2301.08243) for images, [V-JEPA 2](https://arxiv.org/abs/2506.09985) for video, with an encoder of up to a billion parameters trained on more than a million hours of video, and [LeJEPA](https://arxiv.org/abs/2511.08544), which gives a theory and a training objective.

## Why collapse is the weak point

The target the predictor is aiming at comes from the same encoder that is being trained. If the encoder gives every input the same output, the predictor can match it perfectly and the error is zero. The score looks excellent and the representation is useless, like a student who writes the same answer to every question and then marks their own paper. That is representation collapse.

<figure class="post-figure"><img decoding="async" width="760" height="300" src="/images/posts/jepa-collapse.svg" alt="Schematic of representation collapse. Left, a healthy model: three different inputs go through an encoder and land at three different places in representation space, so the predictor has something to learn and its prediction error is above zero. Right, a collapsed model: the same three inputs all land on a single point, so the prediction error is zero, which looks like a perfect score but means nothing." loading="lazy"><figcaption>Illustration only, not data. The warning sign is a loss that looks too good.</figcaption></figure>

Pixel or token prediction cannot cheat this way, because the target is the real data. Methods that keep JEPAs from collapsing include slowly updated teacher networks and regularisers that force the representations to spread out. The LeWorldModel paper, which trains a small JEPA from pixels, describes existing methods as [fragile](https://arxiv.org/abs/2603.19312), relying on complex multi-term losses, moving averages, pre-trained encoders or extra supervision to avoid collapse.

## What is public on 16 December 2026

| Evidence | State | How I checked |
|---|---|---|
| Paper for the claim | None found. His latest JEPA preprint is SADL, submitted on 16 November, before the claim. | [arXiv author search](https://arxiv.org/search/?query=%22Junhan+Sun%22&searchtype=author&order=-announced_date_first) for the name. It is a common name, so I looked only at JEPA-related results. |
| Code | None found for the claim. Code for the earlier work is public: [the SADL repository](https://github.com/zju3dv/SADL) shows a push on 15 December, and I did not read its contents. | GitHub search of the zju3dv organisation for repositories created since 12 December, and a keyword search for new JEPA repositories. |
| Weights | None found. I could not query Hugging Face from where I work, so this row rests on web and GitHub searches. | Web search. |
| Independent reproduction | None found, for the claim or for SADL. Repositories with "solved JEPA" in the name exist, for example [a tracker of the claim](https://github.com/hhxpoint/solved-jepa). They are not the author's release. | GitHub search by keyword, and each repository's own description. |

A missing row on 16 December is not evidence either way. It only says there is nothing yet to check.

## What the earlier preprint does and does not show

Sun's [SADL paper](https://arxiv.org/abs/2611.21596) is the closest thing to evidence in the public record. It is a preprint with ten authors, including Hao Zhao and Guofeng Zhang as corresponding authors, and arXiv lists no journal or conference for it. It studies one specific failure. In a JEPA with a batch-normalised projector, the encoder's output can be dominated by a component shared by every input, and the projector then strips that component out, so regularisation placed after the projector cannot repair it. SADL adds a constraint on the encoder, but only when the encoder is not supplying the variation the regulariser demands.

Its headline result is that the collapse rate over ten random seeds falls from 50% to 0%. In the paper's diagnostic, which is four-task training with the SIGReg regulariser from LeJEPA, every baseline run came out degraded and five of ten collapsed outright, while every run with SADL came out normal. The experiments are control tasks (PushT, Cube, Reacher, TwoRoom) on two world-model methods, [LeWorldModel](https://arxiv.org/abs/2603.19312) and [INTACT](https://arxiv.org/abs/2607.26056), plus four image datasets.

The authors state the limits themselves. The analysis is specific to batch-normalised projectors. The models are ViT-Tiny and ViT-S. On CIFAR-10, where the baseline was already healthy, the gain is within seed noise. The paper compares against the same models without SADL, not against V-JEPA 2 or LeJEPA as full systems.

Fixing a training instability in small models is real work, and it is not the same as solving JEPA. Even a complete fix for collapse would leave open how these models behave at the scale of V-JEPA 2, and nothing in the paper addresses multimodality, which is what the post promises.

## What would count

A paper with experiments and limitations. A claim needs a scope: which tasks, which model sizes, which metrics. A limitations section shows the authors have looked for where it breaks, and a paper without one is a warning sign.

An open repository with the training and evaluation scripts. Downloadable weights alone let you run the model, not check how it was made. Scripts, configuration files and seeds let someone else regenerate the numbers.

Weights. They let anyone run the evaluation without retraining, which is the cheapest check there is. The licence matters too, because "open" can still forbid reuse.

A comparison with LeJEPA and V-JEPA 2 on the same protocol. Same data, same compute budget, same evaluation. A "state of the art" claim on a different protocol cannot be compared, and the scale gap is large: SADL reports encoders of ViT-Tiny and ViT-S size, V-JEPA 2 an encoder of up to a billion parameters.

A reproduction by someone else. Authors' numbers are the best case. A third party who gets the same result from the released code, ideally with their own seeds, is what turns a report into a finding.

One practical warning: repositories named after the claim already exist, so check who owns a repository before treating it as the release.

## Where this leaves the claim

The claim has not been refuted and it has not been shown. When the code is released I will check it against the list above and update this post.

## Sources

- [Sun's post, 13 December 2026](https://x.com/DavidSunok47/status/2132123317746499813)
- [LeCun's eyes-emoji reply, 13 December](https://x.com/ylecun/status/2132212969824227661) and [his "4 years" reply, 14 December](https://x.com/ylecun/status/2132430622522036496), to [a question from another user](https://x.com/xucian_/status/2132378755733840042)
- [SADL: On the Demand-Supply Geometry of Representation Collapse](https://arxiv.org/abs/2611.21596), arXiv, 16 November 2026, and [its project page](https://zju3dv.github.io/SADL/)
- [A Path Towards Autonomous Machine Intelligence](https://openreview.net/forum?id=BZ5a1r-kVsf), LeCun, 2022
- [I-JEPA](https://arxiv.org/abs/2301.08243), [V-JEPA 2](https://arxiv.org/abs/2506.09985), [LeJEPA](https://arxiv.org/abs/2511.08544), [LeWorldModel](https://arxiv.org/abs/2603.19312) and [INTACT](https://arxiv.org/abs/2607.26056)
- [NetEase report on the supervisor's comments](https://www.163.com/dy/article/LE6RHESI0553T4Y3.html), which I could not open, so treat the statement as unverified
