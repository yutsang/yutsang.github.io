---
layout: insight
title: "How Lauren Tan Works with Coding Agents"
title_zh: "Lauren Tan 怎樣用 coding agents"
date: 2026-12-02
tags: [AI, Agents, Engineering]
permalink: /insights/all-code-is-slop/
thumbnail: terminal
excerpt: "Drawn from the talk All Code Is Slop (Except Mine) and the skills Tan publishes. What to do after correcting an agent, how to brief one, and what has to be true before leaving it running overnight."
excerpt_zh: "整理自演講《All Code Is Slop (Except Mine)》和 Tan 公開的 skills。糾正 agent 之後做什麼，怎樣交代工作，以及讓它通宵運行之前要先做到什麼。"
---

<div data-lang="en" markdown="1">

## Sources for these notes

On November 11, 2026, Lauren Tan spoke at AI Engineer CODE in San Francisco under the title All Code Is Slop (Except Mine). Tan works on Grok Bot at SpaceXSI, goes by poteto online, and reported more than 3,000 pull requests shipped to production in October. The talk puts it down to trust, built by investing in the environment an agent works in until you can rely on it to do the right thing. Getting there took Tan six months.

Tan also publishes a plugin of skills called [pstack](https://github.com/cursor/plugins/tree/main/pstack) and describes them as the ones used every day. What follows draws on the [talk](https://www.youtube.com/live/O_zcc6Xl12g), with help from [a third party's slides and cleaned transcript](https://shared.btbytes.com/2026/all-code-is-slop-except-mine.html), and on the pstack documentation as read on December 3, which is newer than the talk.

## After you correct an agent

The rule in the talk is to turn each correction into a deterministic check, or into a design change that makes the mistake impossible to write, instead of adding a line to `AGENTS.md`. Code behaves the same way every time. Tan also warns about two habits. Agents use markdown, whether documentation, comments, rules or skills, to write down why they did not do the right thing. They can also over-rotate on a small correction and treat it as a rule that may never be broken again.

On the team, `useEffect` is banned in product code and allowed only inside some APIs of Dune, their Electron framework. Main-process and renderer code sit in separate top-level directories, and a dependency analyser with lint rules rejects imports between them. About 99% of comments are banned, after agents in Cursor justified timer-based quick fixes in comments and the timers spread. Lint errors now tell the agent to fix the root cause.

pstack turns the habit into a skill called `/correct`. It reads commits, reverts, review comments and agent instruction files, groups the mistakes into classes, and counts a class once it has happened twice. Each class is fixed at the highest level that works:

1. Architecture, so the wrong way cannot be written
2. Types, or a lint or CI check whose error names what to use instead
3. A test of behaviour
4. Documentation or agent rules, kept for judgement calls

A new check has to fail on a real past mistake. A table in the instruction file records what enforces each rule, and any exception needs a reason, an expiry date and a human's approval. The skill assumes an agent sees only the files it opened, copies the nearest example and takes the shortest path that compiles.

## How to brief it

The pstack guide says a useful prompt carries up to five things, a sentence each:

- The goal
- A done check that can pass or fail
- The proof you want to see
- What you already know, such as a log line or a repro step
- Real constraints, such as "repro first"

Its example:

```text
/poteto-mode the csv export drops its
last row since yesterday's deploy.
failing job id is 4812.
repro first, then fix.
done means the 60k-row fixture exports
every row.
show me the row counts before and after.
```

The guide would leave two things out. One is the method, so the agent has room to find a better one. The other is your theory of the cause, at least until the agent has restated the problem in its own words. `/poteto-mode` then matches the task to one of 22 playbooks. pstack has no planning skill, since Tan holds that the best spec is code, and open questions are settled by building prototypes.

## Letting it check its own work

Tan says code review on the team has largely shrunk to looking at verification artifacts: videos, screenshots, diagrams, formal verification. The basic layer is letting the agent run the application and debug it through the Chrome DevTools Protocol. The team's verification skills include a feature map of everything the app does from the user's point of view, so "the thingy in the left sidebar" has a name. They also ship custom CLIs, which let agents reuse one driver, spend fewer tokens and keep the driver testable. Most of Tan's tokens go into verification.

`/create-verification-skill` in pstack writes such a skill for your project, covering launch, health check, driving, evidence and cleanup, and has to run it end to end once before handing over. Because feature maps drift, the guide says to run the companion maintenance skill at least daily. The evidence should match the change. Run the real command for a CLI, walk the flow for a UI, and read back the stored value for a storage change. A green build only shows that the code compiles.

Beyond runtime checks, the team model-checks flows such as multi-device notifications with TLA+, uses Lean on its own virtualisation library, and has started property-based UI testing with Bombadil. Tan finds formal methods useful for seeing whether an agent understood the intent.

## Running many at once

Every engineer, Tan says, is now a team of hundreds or even thousands of agents. pstack puts one condition first, which is that you can trust a single agent before you multiply it. After that:

- Each task gets a cloud agent or its own worktree, because agents sharing one overwrite each other
- `/arena` gives several agents the same brief, picks one result as the base and grafts in the best of the others
- `/swarm` splits work into slices, one worker each, and returns one report
- `/interrogate` has other models try to break a diff and keeps only findings that a run proves

For larger work, a Cursor Project gives one coordinator agent, which writes no code, a set of cloud subagents to direct.

Some delegation habits recur through the documents. Bulk reading goes to subagents and only summaries come back. A retry gets a fresh subagent. Whoever delegated reads the diff. When changes are landed, the agent judging one is never the agent that wrote it. Even comments go to a reviewer that did not write them, on the grounds that an author will defend its own.

## Leaving it running

In the talk, routines start Cursor cloud agents. Each new release makes Grok Bot open a Cursor project that fuzzes the build by using it like a real user, opens fix PRs for the bugs and merges them automatically. Most product code no longer needs deep human review. Tan is firm about the order, though. Fix the codebase first and make verification strong, because automating a loop that produces slop gives you more slop and a bigger token bill.

The pstack guide to overnight runs wants four things true before a loop runs alone:

1. You have done the task by hand once, or watched an agent do it
2. The agent has the tools and signals you would use
3. Every stage proves its work and can stop the line
4. You have read some transcripts and turned repeated failures into tools, skills or checks

The handoff states the goal, the finish condition, the permissions and when to give up. "Work on this for four hours" gives nothing to check. Each round makes one change, verifies it, keeps or discards it, and logs a row. Before the morning summary, a reviewer on a different model family reads that trail.

On permissions, Tan's mode lets reversible work and some external actions go ahead unasked, including team chat messages, ticket updates and starting evals. It always stops for force-pushes to shared branches, deploys, data deletion and messages to customers.

## Scale and limits

These figures are Tan's own, about Tan's own team. Merged PRs went from 809 in June to 10,926 in October while monthly contributors rose from 15 to 227, with reverted commits near 0.5% since August. The talk says startup, typing and chat switching got faster. The same slide also lists measures that got worse, such as JavaScript and CSS loaded at startup growing from 2.0 MB to 7.7 MB. Grok Bot is the team's own product.

## Borrowing it for a smaller project

Start with one agent. Put a done check and the proof you expect into the prompt. The second time you correct the same thing, write a check whose error says what to do instead, and give the agent a command that runs what it has just written. Hold off on parallel or overnight runs until the four conditions are met. Write your own list of actions that need approval, since unasked posts to team chat will be too loose for many places.

The bans were chosen for one codebase. A comment recording why a business rule exists holds something no linter can rebuild, so think hard before copying the 99% figure. An [earlier note here](/insights/agent-cant-grade-itself/) reached a related conclusion from the evaluation side: whatever checks an agent's work should sit outside the model.

</div>

<div data-lang="zh" markdown="1">

## 出處

2026 年 11 月 11 日，Lauren Tan 在 San Francisco 的 AI Engineer CODE 演講，題目是 All Code Is Slop (Except Mine)。Tan 網名 poteto，在 SpaceXSI 做 Grok Bot，說自己 10 月有超過 3,000 個 PR 上了 production。演講把關鍵歸結為信任（trust），方法是投資 agent 的工作環境，直到信得過它會做對的事。Tan 花了六個月才做到。

Tan 亦公開了一個 skills plugin，名叫 [pstack](https://github.com/cursor/plugins/tree/main/pstack)，自述是每天在用的那一套。以下筆記取自[演講](https://www.youtube.com/live/O_zcc6Xl12g)（參考了[第三方整理的投影片和修訂逐字稿](https://shared.btbytes.com/2026/all-code-is-slop-except-mine.html)），以及 12 月 3 日讀到的 pstack 文件，後者比演講新。

## 糾正過 agent 之後

演講的原則是，每次糾正 agent，都把糾正變成 deterministic 的檢查，或者改動設計，令同一個錯根本寫不出來，不要只在 `AGENTS.md` 多加一行。寫進 code 的規則，每次反應都一樣。Tan 亦提醒兩個毛病。Agent 會借 markdown（文件、註解、rules、skills）寫下自己沒有做對的理由。它又可能把一次小糾正放大，從此當成絕不能破的規矩。

在團隊裡，product code 禁用 `useEffect`，只容許它出現在自家 Electron framework Dune 的部分 API 內部。Main process 和 renderer 的 code 分放兩個頂層 directory，互相 import 會由 dependency analyzer 和 lint rules 擋下。註解禁掉約 99%，起因是 Cursor 的 agent 用 timer 做 quick fix，再寫註解說明合理，timer 越抄越多。現在 lint 的錯誤訊息直接叫 agent 修根本原因。

pstack 把這個習慣寫成 `/correct` skill。它翻查 commit、revert、review 意見和 agent 指引檔，把錯誤分類，同一類出現兩次就算數，然後在可行的最高一層修正。

1. Architecture，令錯的寫法寫不出來
2. Types，或者加 lint / CI 檢查，錯誤訊息指明應該改用什麼
3. 針對行為的測試
4. 文件或 agent rules，只留給需要判斷的事

每個新檢查都要證明能抓到一個過往的真實錯誤。指引檔裡另有一張表，記錄每項規則由什麼執行。要豁免就寫明理由和到期日，並由人批准。Skill 的假設是，agent 只看過自己打開的檔案，照抄最近的例子，走最短而又 compile 得過的路。

## 怎樣交代工作

pstack 的指南說，有用的 prompt 最多帶五樣東西，每樣一句就夠。

- 目標
- 完成條件（done check），必須能判定合格與否
- 想看到的證據
- 已知線索，例如一行 log 或重現步驟
- 真正的限制，例如先 repro

指南的例子如下。

```text
/poteto-mode the csv export drops its
last row since yesterday's deploy.
failing job id is 4812.
repro first, then fix.
done means the 60k-row fixture exports
every row.
show me the row counts before and after.
```

有兩樣東西建議不寫。一是做法，留空間讓 agent 找更好的路。二是你對原因的猜測，最少等它用自己的話複述問題之後才講。`/poteto-mode` 會按任務在 22 套 playbook 之中揀一套。pstack 沒有 planning skill，Tan 認為最好的 spec 就是 code，拿不定的問題做 prototype 解決。

## 讓它自己驗證

Tan 說團隊的 code review 已大致變成查看驗證產物（verification artifacts），即錄影、截圖、diagram 和 formal verification 結果。最基本一層是讓 agent 自己運行程式，用 Chrome DevTools Protocol 除錯。團隊的驗證 skill 附一份 feature map，從用戶角度列出程式的功能，「左邊欄那個東西」從此有名可叫。Skill 亦帶自家 CLI，agent 每次沿用同一個 driver，既省 token，driver 本身又能測試。Tan 的 token 大部分花在驗證上。

pstack 的 `/create-verification-skill` 可以替你的項目生成這類 skill，涵蓋啟動、健康檢查、操作、取證和清理，交付前要完整跑通一次。Feature map 日子久了會和程式脫節，指南建議配套的維護 skill 最少每天跑一次。證據要配合改動類型。CLI 就跑真指令，UI 就在程式裡走一次流程，改了儲存邏輯就把寫入的值讀回來。Build 通過只代表 compile 得過。

Runtime 檢查以外，團隊用 TLA+ 檢查跨裝置通知一類流程，用 Lean 檢查自家 virtualization library，最近亦開始用 Bombadil 做 UI 的 property-based testing。Tan 認為 formal methods 亦有助看出 agent 有沒有理解你的意圖。

## 同時跑多個 agent

Tan 說現在每個工程師等於一支數百甚至數千個 agent 的隊伍。pstack 先設一個前提，信得過一個 agent，才談增加數量。之後的做法如下。

- 每個任務用 cloud agent 或獨立 worktree，共用一個會互相覆蓋
- `/arena` 讓幾個 agent 做同一份任務，揀一份做底，再併入其他版本的長處
- `/swarm` 把工作切開，每個 worker 負責一塊，最後出一份報告
- `/interrogate` 讓其他 model 嘗試攻破一份 diff，只保留跑得出證明的問題

大型工作可以開 Cursor Project，由一個不寫 code 的 coordinator agent 指揮多個雲端 subagent。

文件裡反覆出現幾條分工習慣。大量閱讀交給 subagent，主對話只收摘要。重試就換一個全新的 subagent。派工的一方要親自看 diff。到了 merge 階段，判斷改動是否過關的 agent 一定不是寫它的那個。連註解亦交給沒有參與撰寫的 reviewer 處理，理由是作者總會替自己的註解辯護。

## 放手讓它跑

演講提到，團隊的 routine 會啟動 Cursor cloud agents。每次出新版本，Grok Bot 開一個 Cursor project，像真用戶一樣操作整個 build 做 fuzzing，找到 bug 就開 PR 修理，再自動 merge。大部分 product code 已不需要深入的人手 review。不過 Tan 很重視先後次序，要先整理好 codebase、打穩 verification。一個本身產出 slop 的 loop，自動化之後只會有更多 slop 和更大的 token 帳單。

pstack 的通宵運行指南要求四件事成立，才讓 loop 自行運作。

1. 這件事你親手做過一次，或者看著 agent 做過
2. Agent 拿到你自己會用的工具和訊號
3. 每一步都要交證明，未達標可以停線
4. 讀過一些 transcript，把重複的失敗變成工具、skill 或檢查

交代時寫清楚目標、完成條件、權限，以及什麼情況下放棄。「做四小時」沒有東西可以檢查。每一輪只改一處，驗證，保留或丟棄，再記一行決定紀錄（decision log）。早上出摘要之前，另一個 model 系列的 reviewer 會先審一遍紀錄。

權限方面，Tan 的模式容許可還原的工作和部分對外動作不用先問，包括在團隊聊天發訊息、更新 ticket、啟動 eval。向共用 branch force push、deploy、刪除數據和向客戶發訊息，則一定停下來。

## 規模和限制

以下是 Tan 就自己團隊公布的數字。每月 merged PR 由 6 月的 809 個升至 10 月的 10,926 個，貢獻人數由 15 增至 227，8 月起 commit revert 比率約 0.5%。演講說啟動、打字和切換 chat 都快了。同一張投影片亦列出轉差的指標，例如啟動時載入的 JavaScript 和 CSS 由 2.0 MB 增至 7.7 MB。Grok Bot 是團隊自己的產品。

## 小型項目可以借什麼

由一個 agent 開始，prompt 寫明完成條件和想看的證據。同一件事要糾正第二次，就寫一個檢查，錯誤訊息講清楚應該怎樣改，再給 agent 一條指令運行自己剛寫的東西。四個條件未齊，先不要並行或通宵運行。哪些動作需要批准，自己列一張清單，不經詢問就在團隊聊天發言，很多地方未必接受。

那幾項禁令是針對一個 codebase 的選擇。記錄某條業務規則由來的註解，linter 無法重建，照搬 99% 之前要想清楚。這裡[之前一篇](/insights/agent-cant-grade-itself/)從評估角度得出相近結論，檢查 agent 工作的東西應該放在 model 以外。

</div>
