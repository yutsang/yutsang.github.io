---
layout: insight
title: "The Agent Can't Grade Its Own Work"
title_zh: "Agent 沒辦法給自己評分"
date: 2026-09-10
tags: [AI, Agents, Engineering]
permalink: /insights/agent-cant-grade-itself/
thumbnail: https://images.unsplash.com/photo-1564457461758-8ff96e439e83?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1564457461758-8ff96e439e83?w=2000&q=90&auto=format&fit=crop
excerpt: "This year's agent-trust debate keeps reaching for the same fix: have one LLM grade another's output. A 2026 paper tested that at scale and found the best LLM judge barely beat a coin flip on the harder benchmark, while a small classifier on decades-old TF-IDF word features beat it easily. A look at what Anthropic, OpenAI, AWS, and one production team are actually converging on instead, and how a pipeline already built here fits the same pattern."
excerpt_zh: "今年關於 agent 信任問題的討論，常常導向同一個解法：找另一個 LLM 去審查前一個的輸出。一篇 2026 年的論文大規模測試過這個做法，發現在較難的基準上，表現最好的 LLM judge 只是勉強贏過擲硬幣，還輕易輸給一個建基於幾十年前 TF-IDF 詞頻特徵的小型分類器。整理 Anthropic、OpenAI、AWS，與一個 production 團隊實際收斂到的方向，並對照已經跑在這裏的一套 pipeline。"
---

<div data-lang="en" markdown="1">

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

</div>

<div data-lang="zh" markdown="1">

## 信任成為今年真正的瓶頸

Gartner 今年 4 月 2 日發表首份獨立的《Hype Cycle for Agentic AI》，第一次將 agentic AI 從整體 AI hype cycle 中分拆出來。榜上 27 項 agentic 技術，大部分處於 Peak of Inflated Expectations，即將步入下跌段。

採用數字印證了這個判斷。Gartner 自己的 CIO 調查發現，只有 17% 機構已經部署 AI agent，42% 打算一年內部署，另外 22% 打算兩年內部署。Gartner 預測到 2027 年底，超過 40% 的 agentic AI 項目會被取消，原因離不開三個：成本超支、ROI 不明、治理出事。

這個預測背後的失敗都很具體。Agent 在 procurement workflow 中幻覺出批核。一個 multi-agent loop 一晚燒掉五位數美元的 API 費用。write operation 直接送到 production 系統，全程沒有人手審批。

## 直覺的解法經不起考驗

如何確認 agent 的輸出正確？最直覺的答案，是找第二個 model 去審查第一個的輸出。這個做法便宜，容易搭建，擴展方式同系統其餘部分一樣。感覺上也像驗證，其實只是樣子像。

University of Colorado 今年一篇提交 ICML workshop 的[論文](https://arxiv.org/abs/2606.09863)，實際大規模測試了這個做法。作者用五個不同的 LLM judge，每個再配五種 prompt 策略，跑過 9,876 條 tau2-bench 軌跡與 1,879 條 AppWorld 軌跡，要 judge 找出「假成功」，即 agent 說已完成、環境卻顯示沒有完成的情況。最好的組合，在 tau2-bench 拿到 AUROC 0.65，在 AppWorld 只有 0.54，後者跟擲硬幣的機率已經相差無幾。

同一篇論文裏面，用 TF-IDF 詞頻特徵加一個普通分類器做成的輕量檢測器，沒用到任何 LLM，在 tau2-bench 拿到 0.83、在 AppWorld 拿到 0.95 AUROC，延遲比 judge 低 3,300 倍。它要按領域分別訓練，不是零成本。但一套 1970 年代的詞頻加權方法，還是贏過每一個用前沿 model 做的 judge。

## 一個值得懷疑的數字

「benchmark 分數與真實表現相差 37%」這個數字，今年在討論 agent 可靠度的文章裏到處出現。追查下去，一手來源是 Kili Technology 自己發表的 blog post，介紹自家建立的一套評估框架。數字出自一間真實公司，但方法論沒有公開，也沒有經過 peer review。另一個網站引用同一個「約 37%」，同樣沒有展示獨立方法論，讀起來更像轉載，不算一次獨立的測量。

同一個來源另一個數字反而更值得用，正正因為它公開了細節：6,259 條真實 agent 軌跡裡面，任務成功率 56.6%，樣本數與結果都寫得清楚。

一個講法足夠合理，又被重複得足夠多次，就會開始讓人感覺已經查證過，其實從來沒有人查過。我自己都試過不止一次。

## 業界正在收斂的方向

Anthropic 自己發表的《Building Effective Agents》指引，把 guardrail 交給另一個獨立的 model instance 負責，與產生輸出的那個分開；至於讓第二次呼叫評審第一次的結果，指引只建議在有清晰評估準則時才用。它也強調 agent 每一步都要從環境取得「ground truth」，例如工具呼叫的結果或程式執行的輸出，才能判斷自己的進度。

OpenAI 2026 年推出的 Agents SDK，把整個問題重新定義為「安全地跑一個 loop」，包括 sandbox 隔離執行、permission boundary、可恢復的 durable state，以及敏感動作前面的人手批准。OpenAI 今年同時關閉自己的靜態 Evals 平台，10 月 31 日轉做 read-only，11 月 30 日徹底下線。我理解為一種低調的承認，固定的 benchmark harness 也不是長遠答案。

AWS 在 8 月推出一樣更根本的東西，叫 Dogwood。它是一個 runtime policy 層，建基於 AWS 自己的 Cedar authorization language。加上 temporal logic 之後，政策可以參照一連串過去的動作，不止當下這一步。一條規則可以要求「agent 一旦碰過敏感數據，就封鎖某個 tool」，全部 deny-by-default 執行。agent 本身看不到政策邏輯，再聰明的 prompt 都繞不過一條讀不到的規則。

再看一個真實 production 團隊的做法。Replit 寫過，他們刻意由一個負責眾多 tool 的單一 agent，轉去多個各自負責最小任務的獨立 agent，原因很直接，單一 agent 管太多 tool，error rate 會上升。

## 這套設計已經在運行

這一切對我來說都不是假設。上個月寫過的 [equity-research pipeline](/insights/fail-closed-equity-research/)，在我讀到這批論文之前，已經做到上面大部分做法。它的驗證模組 model 摸不到、看不到，與 Dogwood 的 policy 分離是同一個思路。Pipeline 執行之前一定會停一停，等人看過 assumptions。整個流程只在這裏刻意停頓，大概就是 staged autonomy 在個人項目裏落地的樣子。每一次 run 也留下一個 point-in-time、不可更改的快照，等於一個沒有企業級工具支撐的 durable checkpoint。

## 真正值得問的問題

「這個 agent 有多強」不應該是第一個問題。真正值得問的更窄：除了同一個 model 的另一個副本之外，還有甚麼在檢查它的工作？這裏引用的每一個來源，架構不同，廠商不同，甚至連自己在解決甚麼問題都講法不一，卻全部落在同一個答案上。Model 以外的東西。一種連 model 自己都駁不倒的東西。

</div>
