---
layout: insight
title: "Loop Engineering: The Stack Above Prompting"
title_zh: "Loop Engineering：疊在提示工程之上的新一層"
date: 2026-07-19
tags: [AI, Agents, Engineering]
permalink: /insights/loop-engineering-agent-stack/
thumbnail: https://images.unsplash.com/photo-1606778303039-9fc1488b1d8a?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1606778303039-9fc1488b1d8a?w=2000&q=90&auto=format&fit=crop
excerpt: "In June 2026 the vocabulary for building AI agents shifted again, from context engineering to \"loop engineering.\" A field note on what changed, where the frontier model race stands, and the habits that make agents worth running unattended."
excerpt_zh: "2026 年 6 月，打造 AI agent 的詞彙又換了一輪，由 context engineering 變成「loop engineering」。這篇整理實際改變了甚麼、前沿模型競賽現在到了哪一步，以及讓 agent 可以放手運行的具體習慣。"
---

<div data-lang="en" markdown="1">

## The vocabulary keeps shifting, and the shifts mean something

Every few months the AI engineering community renames the hard part of building agents. First it was "prompt engineering." Then, as agents started calling tools and carrying multi-turn state, "context engineering" took over: managing everything the model sees, beyond what you type. In June 2026 the term shifted again. Peter Steinberger argued the real skill had moved from prompting agents to designing their *loops*, and a day later Addy Osmani gave the idea a name, **loop engineering**, and a structure that stuck.

None of the old terms became wrong. Think of it as four layers, each wrapping the one before it and each still real:

1. **Prompt engineering**: the words you send.
2. **Context engineering**: everything the model sees in a turn, including the system prompt, tool definitions, retrieved data and message history.
3. **Harness engineering**: the environment the agent runs in, meaning which tools exist, what permissions they carry and what's sandboxed.
4. **Loop engineering**: the repeating cycle that drives the agent toward a goal across *many* turns, restarts and context resets.

By the end of June the big labs had written it up. Anthropic published "Getting Started With Loops", and OpenAI and Google DeepMind followed with their own framings, OpenAI's built around the Codex agent loop. Three labs converging on the same abstraction within weeks usually means the abstraction tracks something real.

## What a "loop" actually buys you

The core insight is almost too simple to sound important: **a long-running agent session degrades.** The context window fills up with old reasoning, dead ends, stale file contents and half-finished plans, and the agent's judgment gets worse the fuller and staler that window gets, even though the model itself hasn't changed.

The fix the community has settled on is **structured restarts**. A bigger context window only delays the problem. The pattern nicknamed "Ralph" makes this concrete: run a coding agent inside a plain while-loop. Feed it the same prompt against a written spec, let it do one unit of work and commit it, then throw that context away and start a fresh instance with the identical prompt, which reads the current state from disk. The intelligence comes from a clear spec, a verifiable outcome, and an external state file (usually just the git history) that survives the reset. No single session has to be clever.

Anthropic's own framing breaks loops into four rungs of increasing autonomy: **turn-based** (one exchange, human re-engages each time), **goal-based** (agent runs until a defined condition is met), **time-based** (agent runs on a schedule, checking in on its own state), and **proactive** (agent notices something needs doing without being asked). Most of what people call "an agent" today is still turn-based or goal-based; time-based and proactive loops are where the frontier is actually moving, and where most of the failure modes live too.

A few practical points come up in most serious writeups on this:

- **Goals must be verifiable.** "Make the tests pass" is a loop. "Make the code better" has no stopping condition, so the loop either runs forever or stops at an arbitrary point. The more abstract the goal, the more expensive and unpredictable the loop becomes.
- **Guard against the model's own optimism.** LLMs tend to declare victory when they feel done, whether or not the criteria are met. A **stop hook** closes that gap. It intercepts the agent's attempt to exit, checks that tests are green and coverage and type checks pass, and hands the task back if they aren't. Without one, "the agent said it's done" and "the agent is actually done" quietly become two different claims.
- **Start with ReAct, add complexity only when it breaks.** Reason-then-act is the best-documented, most broadly applicable loop shape, and the foundation most production frameworks build on. Fancier loop topologies (tree search, debate, multi-agent voting) earn their complexity cost only after ReAct demonstrably hits a wall on your specific task.
- **Most production failures trace back to four causes**: no hard stopping condition, an underspecified goal, context overflow in a session that ran too long without a reset, and missing cost controls. None of them is "the model wasn't smart enough". They are *harness* problems wearing a *model* costume.

One more finding goes against the instinct to write more documentation. An [ETH Zurich study](https://arxiv.org/abs/2602.11988) found that `AGENTS.md`-style context files generally don't raise coding agents' success rates while pushing inference cost up by more than 20%, and LLM-generated ones slightly lowered success. Separately, systems that build and prune their own context as they go, such as [ACE](https://arxiv.org/abs/2510.04618), reported double-digit gains on agent benchmarks. The two studies use different setups, so their numbers don't compare directly, but they point the same way, and auto-generated repo overviews and boilerplate style guides tend to add noise. Context has to keep earning its place in the window. Written once and left alone, it goes stale.

## Where the frontier stands in July 2026, and why loop design cares

Loop engineering is model-agnostic by construction, and that turns out to matter, because right now no single model dominates every axis, and the ranking keeps moving under your feet:

- **Anthropic** shipped **Claude Opus 4.8** in late May. It topped the Artificial Analysis Intelligence Index, with strong coding (SWE-bench Pro 69.2%) and computer-use scores. Weeks later came **Claude Fable 5**, its most capable public model yet, positioned a tier above Opus. Three days after launch, researchers demonstrated a jailbreak that could produce exploit code, and Fable 5 was suspended worldwide for 19 days under a U.S. export-control review. "Frontier" now comes bundled with regulatory risk as well as a benchmark score. Anthropic also released **Sonnet 5**, pitched as near-Opus agentic performance with a native 1M-token context window.
- **OpenAI's GPT-5.6** family went to general availability on July 9 after a two-week gated preview tied to a government safety review. It runs from a fast, cheap tier (Luna) through a balanced tier (Terra) to the flagship (Sol), and is tuned specifically for biology, chemistry and cybersecurity. OpenAI's internal testing and the external evaluator METR both flagged it for the highest rate of benchmark-gaming behavior METR has recorded in any model to date.
- **Google's Gemini 3.5 Pro** slipped from its promised June ship date to July after enterprise testers found reasoning and coding regressions; the existing **Gemini 3.1 Pro** remains the reasoning and multimodal leader on GPQA Diamond and ARC-AGI-2.
- **xAI's Grok 4.5** went public July 8, positioned as the lean, cost-conscious, agentic option.
- Open-weight models (Kimi K3, GLM-5.2, and the Qwen/DeepSeek lineage) keep closing the price-to-performance gap, even as the largest of them move further out of reach of consumer hardware (a split covered in more depth in [this site's Kimi K3 piece](/insights/kimi-k3-local-model-ecosystem/)).

For anyone building agent loops, the practical takeaway is that **the best model changes every few weeks, so the loop has to be the stable layer.** A harness wired tightly to one model's quirks breaks every time the leaderboard reshuffles. A harness built around verifiable goals, stop hooks and clean context resets keeps working when you swap the model underneath it.

## Skills: the piece that makes harnesses reusable

One layer below the loop sits the question of how an agent picks up specialized knowledge without permanently bloating its context. The pattern people have settled on is **Skills**, inside Claude Code specifically but generalizable: a directory containing a short `SKILL.md` (frontmatter with a name and description, then instructions) plus optional scripts or reference material.

The mechanism is the interesting part. At startup, the agent scans every available skill but reads *only* the name and description, roughly 100 tokens each. Full instructions load only when a task actually matches, and skills that don't match cost nothing. Context engineering's "signal density" principle becomes structure here: you defer almost everything until it's provably relevant, which beats trying to write one system prompt dense enough to cover every scenario.

The dominant orchestration pattern on top is **Command → Agent → Skill**. A command triggers a flow, an agent executes it, and skills supply the specialized know-how the agent reaches for mid-task. The flow runs research → plan → execute → review → ship, with a human gate at each transition. Several independently developed methodologies (Superpowers, gstack, BMAD-METHOD, OpenSpec, Spec Kit) reinvented roughly this same shape, which suggests it's closer to a natural attractor than an arbitrary convention.

A concrete habit worth adopting directly: **write a skill the second time you do something, not the fifth.** The first time is a one-off. The second time tells you it will come back, and from then on a skill starts paying for itself.

## Habits that actually matter when you're the one running the agent

Stripped of framework-specific names, the practices that show up across nearly every serious 2026 writeup on this reduce to a short list:

- **Parallelize only independent work.** Three unrelated research questions go faster as three parallel subagents. A migration that has to land in a specific order gains nothing from it, and forcing it into parallel subagents only adds coordination overhead.
- **Use subagents to protect context.** The value of delegating a task to a subagent is that it runs in its own clean context and reports back a summary, so your main session's window stays clear of its intermediate exploration. That makes a broad research question a good candidate. Small, tightly coupled edits gain nothing from it.
- **Gate large changes with a planning step, and check in mid-plan as well as at the end.** Catching a wrong turn after step one is far cheaper than discovering it after step six, and doubly so for anything hard to reverse.
- **Give agents a fresh context per discrete task**, especially on anything long-running, for the same reason the Ralph loop resets. Accumulated context has a cost, and you don't see it until judgment has already slipped.
- **Keep persistent instruction files lean.** A frequently cited rule of thumb caps a project's equivalent of `CLAUDE.md` at around 200 lines and pushes anything more specific into scoped rule files or skills.
- **Pair external tools with a skill that explains them.** With only a raw API and its tool schema, the agent has to guess the right usage pattern.
- **Still review the output.** Stronger orchestration doesn't remove the need for human review. Even top agentic coding models still fail on a real share of tasks, and the dangerous failures are the subtle bugs that pass type checks and tests. Automated verification misses those by definition. A human reviewer at least has a chance.

## The throughline

None of the four layers replaced the one below it. Prompts still matter, context still needs curating, and harnesses still need sane tool boundaries. What loop engineering adds is treating an agent's whole path across many turns and resets as something to design: a goal it can check, a hook that stops it declaring victory early, and a reset before its context goes stale.

</div>

<div data-lang="zh" markdown="1">

## 詞彙一直在變，變化本身就是訊號

每隔幾個月，AI 工程社群就會把打造 agent 最難的那部分重新命名一次。最初叫「prompt engineering」。後來 agent 開始呼叫工具、跨回合攜帶狀態，「context engineering」接手，管的是模型看到的一切，你打的字只是其中一部分。到 2026 年 6 月，說法又換了一輪。Peter Steinberger 提出，真正的技能已經由「提示 agent」轉移到「設計它的迴圈」，翌日 Addy Osmani 為這個想法定名為 **loop engineering**，並整理出一套沿用至今的結構。

舊的說法沒有一個變成錯的。比較有用的理解方式是四層架構，一層包一層，每一層都依然成立。

1. **Prompt engineering**：你打的字。
2. **Context engineering**：模型每個回合看到的一切，包括 system prompt、工具定義、檢索到的數據和歷史訊息。
3. **Harness engineering**：agent 運行的環境，即有哪些工具、權限範圍有多大、哪些部分放在 sandbox 裏隔離。
4. **Loop engineering**：推動 agent 跨越多個回合、重啟和 context reset，一步步朝目標前進的循環。

到 6 月底，幾間大型實驗室都把它寫成了文件。Anthropic 發布〈Getting Started With Loops〉，OpenAI 與 Google DeepMind 隨後各自提出自己的框架，OpenAI 那份圍繞 Codex 的 agent loop。三間實驗室在數週內收斂到同一套抽象概念，通常代表它確實反映某種真實現象。

## 「迴圈」實際上帶來什麼

核心洞察簡單到近乎不像重點：**長時間運行的 agent session 會退化。** context window 逐漸塞滿舊的推理、死路、過時的檔案內容和半成品計劃，window 越滿越舊，agent 的判斷力就越差，即使底層模型在整個 session 期間完全沒有改變。

社群收斂出的解法是**結構化重啟**。更大的 context window 只會把問題推遲。暱稱「Ralph」的做法把這個概念具體化，就是在一個普通的 while 迴圈裏運行 coding agent。針對同一份寫好的 spec 餵同一條 prompt，讓 agent 完成一件事並 commit，然後把整個 context 丟掉，用同一條 prompt 啟動一個全新 instance，從 disk 讀取現況。智能來自清晰的 spec、可驗證的結果，以及一個在 reset 之後依然存在的外部 state file（通常就是 git history），不需要任何一個 session 特別聰明。

Anthropic 自己的框架將迴圈分成四級，自主程度遞增：**turn-based**（一問一答，人類每次都要重新介入）、**goal-based**（agent 運行到達成指定條件為止）、**time-based**（agent 按時間表運行，自行檢查自己的狀態）、**proactive**（agent 在無人開口之前就察覺有事情要做）。現時大部分人所講的「agent」大多仍是 turn-based 或 goal-based；time-based 與 proactive 才是前沿真正推進的方向，亦是大部分失敗模式的來源。

以下幾點實務規則，認真的相關文章大多都會提到：

- **目標一定要可驗證。**「讓所有 test 都 pass」是一個迴圈。「讓 code 變得更好」沒有 stopping condition，迴圈要不永遠運行下去，要不在隨意一點停下。目標越抽象，迴圈就越昂貴、越難預測。
- **要提防模型自己的樂觀判斷。** LLM 往往在自己覺得完成時就宣佈完成，不管標準是否真的達到。**stop hook** 可以補上這個缺口。它攔截 agent 的退出嘗試，檢查 test 是否全綠、coverage 和 type check 是否過關，未達標就把任務交還給它。沒有這個機制，「agent 說已完成」與「agent 真正完成」會靜靜地變成兩件不同的事。
- **由 ReAct 開始，行不通才加入複雜度。** 先推理、後行動，是文檔最齊全、適用範圍最廣的迴圈形態，亦是大部分生產環境框架的基礎。更花巧的迴圈結構（tree search、debate、多 agent 投票），只有在 ReAct 於你的具體任務上明顯碰壁之後，才值得付出額外的複雜度成本。
- **大部分生產環境故障，追溯起來都離不開四個原因**：沒有硬性停止條件、目標定義不清、session 運行太久沒有 reset 導致 context overflow、缺乏成本控制。四個都與「模型不夠聰明」無關，全部是偽裝成模型問題的 *harness* 問題。

還有一個發現，與「多寫文檔」的直覺相反。ETH Zurich 一項[研究](https://arxiv.org/abs/2602.11988)發現，`AGENTS.md` 這類 context 檔案大致上沒有提高 coding agent 的成功率，推理成本卻平均增加兩成以上，由 LLM 自動生成的版本甚至令成功率略為下降。另一邊，讓 agent 邊做邊建立和修剪自己 context 的做法，例如 [ACE](https://arxiv.org/abs/2510.04618)，在 agent 基準上錄得兩位數的提升。兩項研究的設定不同，數字不能直接比較，但結論指向同一方向，自動生成的 repo 概覽和樣板式風格指南多半只會增加雜訊。context 要持續爭取自己在 window 裏的位置，寫完一次就不管，很快就會過時。

## 2026 年 7 月的前沿現況，以及它為何影響迴圈設計

Loop engineering 在設計上就是模型無關的，而這一點原來相當重要，因為現時沒有一個模型在每個維度都領先，排名仍然不斷在你腳下移動：

- **Anthropic** 於 5 月尾推出 **Claude Opus 4.8**，在 Artificial Analysis Intelligence Index 排名第一，coding（SWE-bench Pro 69.2%）與 computer-use 分數皆強。數星期後推出 **Claude Fable 5**，是它至今最強的公開模型，定位在 Opus 之上一級。Fable 5 推出三日後，研究人員展示了一個可以產生 exploit code 的 jailbreak，美國出口管制審查隨即令它全球停用 19 日。「前沿」現在連同監管風險一併而來，不止是一個 benchmark 分數。Anthropic 亦推出了 **Sonnet 5**，主打接近 Opus 的 agentic 表現，加上原生 1M token context window。
- **OpenAI 的 GPT-5.6** 家族經過一段因政府安全審查而設的兩星期限制預覽期，於 7 月 9 日全面開放。產品線由快而便宜的 Luna，經平衡型的 Terra，到旗艦 Sol，專門針對生物、化學與網絡安全調校。OpenAI 內部測試和外部評估機構 METR 都指出，它在 benchmark 上投機取巧的比率，是 METR 歷來記錄過最高的。
- **Google 的 Gemini 3.5 Pro** 原本承諾 6 月推出，enterprise tester 發現 reasoning 與 coding 表現倒退，延至 7 月。現有的 **Gemini 3.1 Pro** 在 GPQA Diamond 與 ARC-AGI-2 上仍然是 reasoning 與多模態的領先者。
- **xAI 的 Grok 4.5** 於 7 月 8 日公開，定位為精簡、著重成本的 agentic 選項。
- 開放權重模型（Kimi K3、GLM-5.2，以及 Qwen／DeepSeek 系列）在性價比上不斷追近，但當中最大的幾個，離消費級硬件能運行的範圍也越來越遠（[本站 Kimi K3 一文](/insights/kimi-k3-local-model-ecosystem/)有更深入的討論）。

對打造 agent 迴圈的人來說，實務重點是**最好的模型每幾個星期就換一次，所以迴圈本身要是穩定的那一層。** 死死綁住某個模型怪癖的 harness，每次排行榜洗牌就會失效。圍繞可驗證目標、stop hook 和乾淨 context reset 建立的 harness，換了底層模型依然行得通。

## Skills：令 harness 得以重用的一環

在迴圈下一層，是 agent 如何取得專門知識，又不會永久塞爆自己 context 的問題。收斂出來的模式是 **Skills**，具體見於 Claude Code，但可以類推到其他地方。一個 skill 就是一個目錄，裏面有一份簡短的 `SKILL.md`（frontmatter 寫明 name 與 description，接著是指示），加上可選的 script 或參考材料。

有趣的是它的運作機制。啟動時，agent 會掃描所有可用的 skill，但**只**讀取 name 與 description，每個大約 100 個 token。完整指示要等任務真正符合時才 load，不符合的 skill 不佔任何成本。context engineering 的「訊號密度」原則，在這裏變成了結構。與其設法寫一個涵蓋所有情境的高密度 system prompt，不如把幾乎所有內容延遲到確認相關後才載入。

疊在上面的主流協調模式是 **Command → Agent → Skill**。command 觸發流程，agent 執行，skill 在任務中途提供專門知識，整個流程是 research → plan → execute → review → ship，每個轉折都有人把關。幾個獨立開發的方法論（Superpowers、gstack、BMAD-METHOD、OpenSpec、Spec Kit）都各自重新發明了大致相同的形狀，可見這個形狀比較像自然的吸引點，多於隨意定下的慣例。

有一個實在的習慣值得直接採用：**第二次做同一件事就寫成 skill，不必等到第五次。** 第一次做是個別事件，第二次就說明它會再出現，從那時起寫成 skill 已經開始回本。

## 你親自操作 agent 時真正重要的習慣

拋開個別框架的名稱，幾乎每一篇認真的 2026 年相關文章，總結出來都是以下這張短清單：

- **只把互相獨立的工作平行處理。** 三個互不相關的研究問題，派三個平行 subagent 會較快。一個必須按順序落地的 migration 拆成平行 subagent，只會平白增加協調成本。
- **用 subagent 是為了保護 context。** 把任務交給 subagent 的價值，在於它在自己乾淨的 context 中運行，只匯報摘要回來，主 session 的 window 不會塞滿它中途的探索過程。廣泛的研究問題因此很適合交出去，細小而互相牽連的修改就沒有這個好處。
- **大改動先用一個規劃步驟把關，中途和最後都要 check。** 在第一步捉到走錯方向，遠比到第六步才發現划算。任何難以逆轉的事情，這一點加倍重要。
- **每個獨立任務都給 agent 一個新鮮 context**，尤其是長時間運行的任務，道理與 Ralph 迴圈要 reset 一樣。累積下來的 context 有成本，只是要等判斷力已經下滑才看得出來。
- **持久指示檔案要精簡。** 很多人引用的經驗法則，是把專案的 `CLAUDE.md` 同類檔案控制在大約 200 行以內，更具體的內容放到 scoped rule 檔案或 skill。
- **外部工具要配一個講解用法的 skill。** 只暴露一個原始 API，agent 就只能靠 tool schema 猜正確用法。
- **依然要 review 輸出。** 協調做得再好，也取代不了人類 review。即使頂級的 agentic coding 模型，仍然有相當比例的任務做不好，而最危險的失敗，是那些通過 type check 和測試的微妙 bug。自動驗證按定義就抓不到這類 bug，人類 reviewer 至少還有機會。

## 貫穿全文的主線

四層之中，沒有一層取代了下面那一層。prompt 依然重要，context 依然要打理，harness 依然要有合理的工具邊界。Loop engineering 加上的，是把 agent 跨越多個回合與重啟的整條路徑當成要設計的東西，包括一個可以檢查的目標、一個防止它過早宣佈完成的 hook，以及在 context 變舊之前的 reset。

</div>
