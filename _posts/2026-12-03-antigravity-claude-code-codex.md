---
layout: insight
title: "Antigravity, Claude Code and Codex: Three AIs That Write Programs for You"
title_zh: "Antigravity、Claude Code、Codex，三個替你寫程式的 AI"
date: 2026-12-03
tags: [AI, Agents, Engineering]
permalink: /insights/antigravity-claude-code-codex/
thumbnail: https://ytsang.com/images/insights/coding-agents/thumb.png
hero_image: https://ytsang.com/images/insights/coding-agents/hero.png
excerpt: "What these tools do, how well they score, what they cost, whether they can wreck your files and where Hong Kong stands."
excerpt_zh: "它們做得到什麼、考試拿多少分、要花多少錢、會不會亂改你的檔案，香港又用不用得到。"
---

<style>
.post-body table.compare td:first-child { white-space: nowrap; }
@media (max-width: 480px) {
  .post-body table.compare { font-size: 0.8125rem; }
  .post-body table.compare th, .post-body table.compare td { padding: 0.45rem 0.4rem; }
}
</style>

<div data-lang="en" markdown="1">

Someone who runs a small shop and wants to take cake orders online used to have two choices: ask a friend who knows computers, or pay somebody. There is now a third. You type "Make me a page where customers can order a cake, pick a date and choose a style," and watch an AI open files, write the program, test it and put the page in front of you.

Tools that do this are called coding agents. This post compares three of them: Antigravity from Google, Claude Code from Anthropic and Codex from OpenAI. The names sound like engineers' business, yet someone who has never written a line of code can ask them for things. It helps to know first how far they get, what they charge and where to be careful.

## How this differs from a chatbot

With a chatbot such as ChatGPT you ask, and it replies with text. If the answer is a piece of program, you copy it, paste it into a file, work out how to run it and, when it breaks, paste the error back. A few rounds of that and giving up looks tempting.

A coding agent takes over that legwork. You point it at a folder. It reads what is there, creates and edits files, then runs commands to see what happens. Often it also opens a web browser to look at the page it made, and if a button does nothing it goes back and fixes it. What is left for you is saying clearly what you want and checking the result.

<figure>
  <img src="/images/insights/coding-agents/flow-en.svg" width="520" alt="Five steps: you ask, it reads your files, it builds, it tests and fixes errors, you check">
  <figcaption>Roughly how one request travels from you and back</figcaption>
</figure>

All three understand pictures and PDFs, so a hand-drawn sketch or a photo of an old menu can serve as a reference. They run on Mac, Windows and Linux, and you can check progress from your phone. Paying users can also hand work to the cloud, where it carries on with your own computer switched off.

## What to ask for if you do not code

Web pages are only part of it. Any chore that means treating a pile of files by a rule is worth a try: renaming a few hundred event photos by date and sorting them into folders, merging twelve months of sales records into one sheet with a trend chart, or building a sign-up page for a parents' group.

The more exact you are, the closer the result. "Tidy my photos" leaves it guessing. "Make one folder per month and put the date at the front of each file name" does not.

## Meet the three

### Antigravity

Google's offering comes as a desktop app, a web version, a command-line tool and its own code editor. It runs mainly on Google's Gemini models, and paid plans can switch to Claude models.

It puts effort into letting you follow along. Before starting it can write out a plan for you to comment on. Afterwards you get a before-and-after view of the changes, screenshots, and even a recording of it working in the browser. A short clip is much easier to judge than a screen full of code.

It can also take in video, so you could hand it a screen recording of the thing that goes wrong on your phone. It makes pictures and can talk a job through with you by voice. There is a free plan with a weekly allowance.

### Claude Code

Anthropic's Claude Code runs in a terminal, in editors such as VS Code, in a desktop app, on the web and on phones, using the Claude models.

When it drives your Chrome browser it can use sites you are already signed in to, for instance to fill in a form in your shop's back office. The desktop app can also operate other programs on your computer, clicking through them to test. You can speak instead of typing, though the documentation describes voice only as dictation. It has no built-in picture maker and no free plan. In the test below it scores highest at changing existing programs.

### Codex

Codex belongs to the ChatGPT family. You sign in with a ChatGPT account and it sits inside the ChatGPT desktop app, with web, phone, command-line and editor versions as well. It runs on OpenAI's GPT models.

On paid plans it can draw, which is handy when a web page needs a banner, and you can talk with it aloud and change direction as you go. The desktop app has its own browser. It can operate other programs too, in some regions only. The free version is limited to the desktop app and is still rolling out.

Side by side, the differences you would notice are these. Video means watching a clip you give it, control apps means operating other programs, and "not found" means the official documents do not mention it.

| | Antigravity | Claude Code | Codex |
|---|---|---|---|
| Video | Yes | Not found | Not found |
| Pictures | Yes | Not built in | Paid |
| Voice | Two-way talk | Speak to type | Two-way, paid |
| Control apps | Not found | Yes | Some regions |
{: .compare}

## Test scores

Each company's own figures use different questions and scoring, so they are hard to line up. These come from Artificial Analysis, an independent testing firm. It gives each tool more than 300 tasks of three kinds: changing real open-source projects well enough for the change to be merged, getting jobs done by typing commands, and reading a large body of code and then answering questions about it.

<figure>
  <img src="/images/insights/coding-agents/scores-en.svg" width="520" alt="Antigravity 58.6, 30 minutes, US$6.86. Claude Code 58.5, 53 minutes, US$15.47. Codex 53.5, 25 minutes, US$5.12.">
  <figcaption>Each tool at its highest-scoring setting</figcaption>
</figure>

Antigravity scores 58.6 and Claude Code 58.5, as good as level. Codex has 53.5, about five points behind, and is both the quickest and the cheapest to run. Claude Code pays for its score here, with 53 minutes a task on average and more than twice the computing cost of Antigravity. On changing existing programs alone, Claude Code gets 49, against 43 for Antigravity and 42 for Codex.

Those are the top-scoring settings. One notch down in reasoning effort, scores slip only a little while time and cost fall a lot. Claude Code then gets 58.2 in 31 minutes for US$7.51, and Codex 53.1 in 17 minutes for US$3.20. The data has just one setting for Antigravity's best model.

The best score is under 60 out of 100. The tasks are hard, and none of the three can be left to hand in work unchecked. When one says it is done, click through the thing yourself.

The running cost in the chart is the price at pay-as-you-go rates. Subscribers do not pay per task, but heavier work reaches a plan's limit sooner. One more thing to know: in about 6% of Claude Code's attempts at this setting, the original model declined for safety reasons and another Claude model finished the job, which still counted. When the other two declined, that attempt scored zero.

## What it costs

The main personal plan is US$20 a month at all three, about HK$156. Heavy users have plans from US$100 (about HK$780). Prices below are in US dollars, before tax and card exchange fees.

| Plan | Antigravity | Claude Code | Codex |
|---|---|---|---|
| Free | Yes | No | Limited |
| Main | $20 | $20 | $20 |
| Heavy use | From $100 | From $100 | From $100 |
{: .compare}

All three cap how much you can use. When the allowance runs out you wait for it to reset or pay more. None of them promises a number of jobs per month, because what a job consumes depends on how long it runs and how much it reads.

## Could it wreck my files?

A fair worry. A coding agent can change files and run commands, so its mistakes land on your own computer. Know this first: inside the folder you give it, the usual settings let it edit files without asking each time. The three differ in what happens at the edge.

Codex and Antigravity's desktop app keep commands inside a restricted area called a sandbox. Codex has no internet access there by default and asks before stepping outside, and Antigravity likewise needs your approval before a command reaches a website. Claude Code takes another route. In newer versions of its terminal and VS Code forms, a second model reviews its actions by default, blocks the risky ones and lets the rest go ahead. It therefore stops to ask you even less often, and the sandbox is something you switch on yourself. All three can be set to be stricter.

No protection is complete. On a first try, give it a new, empty folder to work in, keep a separate copy of anything important, and read permission prompts before approving them.

## Privacy, and using them in Hong Kong

Region first. Google's list for Antigravity includes Hong Kong and Macau, for users aged 18 or over. Neither place is on the official lists of Anthropic or OpenAI, and OpenAI states that use from an unlisted place may get an account blocked or suspended. Readers in Hong Kong should weigh this before paying.

On privacy, what you type and the files you let a tool read may be used to improve its models, depending on your settings. With training switched on, Claude keeps records for five years, and with it off, thirty days. Antigravity's terms say Google staff and contractors may read what you submit and ask you not to include confidential material; a setting lets you opt out of that use. ChatGPT also lets you turn training use off. Check this setting the first day. Whichever you choose, keep company secrets, customer records and identity card numbers away from it.

## Which one

If you are only curious, Antigravity has a free plan and lists Hong Kong. It also suits people who would rather look at screenshots and recordings than at code.

For someone in a supported region who already pays for ChatGPT, Codex is already there with nothing extra to sign up for. It is also worth a look if you want pictures made along the way, or like to talk while it works.

If you are in a supported region and look after a program over a long period, Claude Code scores highest on that kind of change. At its top setting, allow for more time and more of your allowance.

Having picked one, try it for a week on a small job you needed to do anyway, then decide whether to keep paying.

## Sources

Written from official pages and Artificial Analysis test results, read December 3, 2026. No separate hands-on test was run.

Test scores: [Artificial Analysis](https://artificialanalysis.ai/agents/coding-agents), [how it tests](https://artificialanalysis.ai/methodology/coding-agents-benchmarking)

Antigravity: [plans](https://antigravity.google/docs/plans), [prices](https://antigravity.google/blog/changes-to-antigravity-plans/), [features](https://antigravity.google/docs/features), [plan review](https://antigravity.google/docs/implementation-plan), [artifacts](https://antigravity.google/docs/artifacts), [attaching video](https://antigravity.google/docs/cli/prompting), [image tool](https://antigravity.google/docs/hooks), [voice](https://antigravity.google/docs/voice-mode), [browser](https://antigravity.google/docs/browser), [sandbox](https://antigravity.google/docs/sandbox), [permission presets](https://antigravity.google/docs/agent-settings), [system requirements](https://antigravity.google/docs/getting-started), [cloud](https://antigravity.google/docs/remote-agents), [phone](https://antigravity.google/docs/remote-control), [Hong Kong](https://antigravity.google/docs/faq), [terms](https://antigravity.google/terms)

Claude Code: [prices](https://claude.com/pricing), [platforms](https://code.claude.com/docs/en/platforms), [what Claude models accept](https://platform.claude.com/docs/en/models/overview), [PDF](https://platform.claude.com/docs/en/build-with-claude/pdf-support), [browser](https://code.claude.com/docs/en/chrome), [computer use](https://code.claude.com/docs/en/desktop), [voice](https://code.claude.com/docs/en/voice-dictation), [permission modes](https://code.claude.com/docs/en/permission-modes), [sandbox](https://code.claude.com/docs/en/sandboxing), [system requirements](https://code.claude.com/docs/en/setup), [cloud](https://code.claude.com/docs/en/claude-code-on-the-web), [data use](https://code.claude.com/docs/en/data-usage), [supported countries](https://www.anthropic.com/supported-countries)

Codex: [prices](https://learn.chatgpt.com/docs/pricing), [what GPT models accept](https://developers.openai.com/api/docs/models/gpt-6.2-astra), [PDF](https://developers.openai.com/api/docs/guides/file-inputs), [images](https://learn.chatgpt.com/docs/image-generation), [voice](https://learn.chatgpt.com/docs/features/voice), [browser](https://learn.chatgpt.com/docs/browser), [computer use](https://learn.chatgpt.com/docs/computer-use), [sandbox](https://learn.chatgpt.com/docs/sandboxing), [permission modes](https://learn.chatgpt.com/docs/permission-modes), [Linux](https://learn.chatgpt.com/docs/linux/linux-app), [cloud](https://learn.chatgpt.com/docs/cloud), [phone](https://learn.chatgpt.com/docs/remote-connections), [data use](https://help.openai.com/en/articles/5722486-how-your-data-is-used-to-improve-model-performance), [supported countries](https://help.openai.com/en/articles/7947663-chatgpt-supported-countries), [terms](https://openai.com/policies/services-agreement/)

</div>

<div data-lang="zh" markdown="1">

開小店的人想在網上收蛋糕訂單，以前多數要找懂電腦的朋友幫忙，或者花錢請人做。現在多了一個做法。打開電腦，寫一句「幫我做一個讓客人預訂蛋糕的網頁，要可以選日期和款式」，然後看着一個 AI 自己開檔案、寫程式、測試，最後把網頁放到你面前。

做這種事的工具叫 coding agent。本文比較其中三個，分別是 Google 的 Antigravity、Anthropic 的 Claude Code 和 OpenAI 的 Codex。三個名字聽起來都像工程師的東西，其實從未寫過程式的人一樣可以開口叫它們做事，只是要先知道它們做到什麼地步、收多少錢，還有哪些地方要小心。

## 和平時的聊天 AI 差在哪裡

用 ChatGPT 這類聊天 AI，你問一句，它答一段文字。答案如果是一段程式，你要自己複製，貼進檔案，想辦法執行；出錯了，再把錯誤訊息貼回去問。幾個來回下來，很容易就想算了。

Coding agent 把這些手腳功夫接了過去。你指定一個資料夾，它自己讀裡面的檔案，新增、修改，再執行指令看結果。很多時候它還會打開瀏覽器檢查做出來的頁面，發現按鈕按下去沒反應，就回頭改。你要做的剩下兩件事，講清楚想要什麼，最後親自驗收。

<figure>
  <img src="/images/insights/coding-agents/flow-zh.svg" width="520" alt="五個步驟，你講要求、它讀檔案、動手寫、自己測試並修正、交給你看">
  <figcaption>一個要求由提出到交貨的大致過程</figcaption>
</figure>

三個工具都看得懂圖片和 PDF，手畫的草圖、舊餐牌的照片都可以拿給它參考。Mac、Windows 和 Linux 都有支援，出門時可以用手機看進度。付費用戶更可以把工作放到雲端，家裡的電腦關掉了，它仍然繼續做。

## 不懂寫程式，可以叫它做什麼

做網頁只是其中一樣。凡是電腦裡有一堆檔案要照規則處理，都可以試着交給它。例如把幾百張活動照片按日期改名，再分到不同資料夾；把十二個月的營業紀錄合併成一張總表，順手畫一幅走勢圖；又或者替家長會做一個活動報名頁。

要求說得愈具體，結果愈接近你想要的。只講「幫我整理照片」，它只能猜。改成「每個月開一個資料夾，檔名前面加上拍攝日期」，就沒有什麼好猜了。

## 三家各有什麼特色

### Antigravity

Google 的版本有桌面 app、網頁版、指令視窗工具和自家的程式編輯器。背後主要是 Gemini 模型，付費版亦可以改用 Claude 的模型。

它很着重讓人看得懂過程。動手之前可以先列一份計劃給你提意見，做完之後有改動前後的對照、截圖，甚至一段它操作瀏覽器的錄影。看一小段片，比看滿屏代碼容易判斷得多。

它亦看得懂影片。手機頁面哪裡出問題，把過程錄下來交給它就行。它能自己畫圖，也能用語音和你一來一回地商量。不付錢也有每週額度可以用。

### Claude Code

Anthropic 的 Claude Code 可以在指令視窗、VS Code 一類編輯器、桌面 app、網頁和手機上使用，背後是 Claude 模型。

它操作你的 Chrome 瀏覽器時，可以沿用已經登入的網站，例如替你在網店後台填表。桌面版還可以控制電腦上其他程式，逐個按鈕試一遍。懶得打字可以用講的，不過官方文件提到的語音功能只限輸入。它沒有內置畫圖，亦沒有免費版。下面的測試裡，修改現有程式那一類題目由它拿最高分。

### Codex

Codex 和 ChatGPT 是一家人。用 ChatGPT 帳戶登入，桌面版就放在 ChatGPT 的 app 裡面，另外有網頁、手機、指令視窗和編輯器版本。背後是 OpenAI 的 GPT 模型。

付費版可以畫圖，做網頁要一張橫額圖片時很方便；亦可以開語音和它對話，邊講邊改方向。桌面版內置瀏覽器。控制其他程式的功能同樣有，只是限部分地區。免費版只限桌面 app，仍在逐步推出。

把平日會感覺到的分別放在一起看。表中的影片指能否看你給它的片段，控制電腦指能否操作其他程式，未見即官方文件沒有提到。

| | Antigravity | Claude Code | Codex |
|---|---|---|---|
| 影片 | 可以 | 未見 | 未見 |
| 畫圖 | 可以 | 沒有內置 | 付費版有 |
| 語音 | 能對話 | 口述輸入 | 付費能對話 |
| 控制電腦 | 未見 | 可以 | 部分地區 |
{: .compare}

## 考試成績

各家公司自己公布的分數，題目和算法都不同，很難放在一起比。下面用的是獨立測試機構 Artificial Analysis 的結果。他們讓每個工具做三百多道題。一類是在真實的開源項目上改程式，改得夠好、可以併入項目才算數；一類是靠打指令完成各種電腦工作；還有一類是讀完一大堆程式之後回答問題。

<figure>
  <img src="/images/insights/coding-agents/scores-zh.svg" width="520" alt="Antigravity 58.6 分、30 分鐘、US$6.86。Claude Code 58.5 分、53 分鐘、US$15.47。Codex 53.5 分、25 分鐘、US$5.12。">
  <figcaption>各工具分數最高的設定</figcaption>
</figure>

Antigravity 拿 58.6 分，Claude Code 58.5 分，幾乎打平。Codex 53.5 分，落後五分左右，但做得最快，運算成本亦最低。Claude Code 在這一檔的代價不輕，平均每題要做 53 分鐘，成本是 Antigravity 的兩倍多。只看修改現有程式那一類，Claude Code 有 49 分，Antigravity 43 分，Codex 42 分。

上面取的是各家分數最高的一檔。把思考力度（reasoning effort）調低一級，分數只差少許，時間和成本卻省很多。Claude Code 低一級有 58.2 分，每題 31 分鐘、US$7.51。Codex 低一級有 53.1 分，17 分鐘、US$3.20。Antigravity 最高分的那個模型只有一檔數據。

滿分一百，最高也不到六十。題目難是一回事，三個都未到可以交了就算的地步。它說做好了之後，你還是要親手按一遍、試一次。

圖中的運算成本按用多少付多少的價錢計算。付月費的人不會逐題付款，但做得愈重，愈快碰到上限。另外要說清楚一點，Claude Code 在這個設定下約有百分之六的嘗試，原本的模型因安全理由拒絕作答，改由另一個 Claude 模型完成，照樣計分。另外兩個拒絕作答時，那一次計零分。

## 要花多少錢

三個的主力個人計劃都是每月 20 美元，約港幣 156 元。用得兇的人有 100 美元（約港幣 780 元）起的計劃。下表以美元計，未計稅項和信用卡兌換費。

| 計劃 | Antigravity | Claude Code | Codex |
|---|---|---|---|
| 免費 | 有 | 沒有 | 有限度 |
| 主力 | $20 | $20 | $20 |
| 大量使用 | $100 起 | $100 起 | $100 起 |
{: .compare}

三個都按用量設限。額度用完，要等它重置，或者另外加錢。三家都沒有保證每個月能替你做多少件事，因為一件事耗多少，要看它做了多久、讀了多少東西。

## 它會不會亂改我的檔案

會這樣擔心很正常。Coding agent 能改檔案、能執行指令，做錯了，受影響的是你電腦裡的東西。先要知道，在你交給它的資料夾裡面，按常見的預設，它改檔案不會逐次問你。三家的分別在於走到界線時怎樣處理。

Codex 和 Antigravity 的桌面 app 會把指令圈在一個受限的範圍裡（術語叫 sandbox）。Codex 預設連不上網，要做範圍以外的事會先問你。Antigravity 的指令想連某個網站，同樣要先得你批准。Claude Code 走另一條路。在指令視窗和 VS Code 的較新版本裡，預設由第二個模型審查它的動作，危險的擋下，其餘照做。所以它停下來問你的次數更少，sandbox 亦要自己打開。三個都可以調得更嚴。

保護再多也有漏網的時候。第一次試，開一個新的空資料夾讓它在裡面做事，重要檔案另外留一份副本，彈出權限提示時看清楚才按同意。

## 私隱和香港用戶

先講地區。Google 的 Antigravity 使用地區包括香港和澳門，用戶要滿 18 歲。Anthropic 和 OpenAI 的官方支援名單都沒有香港和澳門，OpenAI 更寫明在名單以外地區使用，帳戶可能遭封鎖或停用。身在香港的讀者，付款之前要想清楚這一點。

至於私隱，你輸入的內容、讓它讀的檔案，都可能用來改進模型，視乎各自的設定。Claude 開了訓練選項的話，紀錄保留五年，關掉就是三十天。Antigravity 的條款寫明 Google 的員工和承辦商可能看到你提交的內容，亦提醒用戶不要放機密內容。不想內容這樣使用，可以在設定裡更改。ChatGPT 同樣可以關閉訓練用途。第一天用就先看看這項設定。無論用哪一個，公司機密、客戶紀錄和身分證號碼都不要交給它。

## 挑哪一個

只是好奇想試，Antigravity 有免費版，香港亦在它的使用地區之內。看截圖和錄影比看代碼自在的人，用它也合適。

身處支援地區、本身已付 ChatGPT 月費的人，Codex 就在手邊，不用另外申請。想順便出圖，或者喜歡邊講邊做，亦可以考慮它。

身處支援地區、手上有一個要長期維護的程式，Claude Code 在這類修改上分數最高。用最高那一檔的話，時間和用量要預多一些。

揀好之後，拿一件手頭上本來就要做的小事試一星期，再決定要不要續費。

## 出處

本文根據官方網頁和 Artificial Analysis 的測試寫成，2026 年 12 月 3 日查閱，沒有另行實測。

測試分數：[Artificial Analysis](https://artificialanalysis.ai/agents/coding-agents)、[測試方法](https://artificialanalysis.ai/methodology/coding-agents-benchmarking)

Antigravity：[計劃](https://antigravity.google/docs/plans)、[收費](https://antigravity.google/blog/changes-to-antigravity-plans/)、[功能](https://antigravity.google/docs/features)、[審閱計劃](https://antigravity.google/docs/implementation-plan)、[成果檔案](https://antigravity.google/docs/artifacts)、[附加影片](https://antigravity.google/docs/cli/prompting)、[畫圖工具](https://antigravity.google/docs/hooks)、[語音](https://antigravity.google/docs/voice-mode)、[瀏覽器](https://antigravity.google/docs/browser)、[sandbox](https://antigravity.google/docs/sandbox)、[權限設定](https://antigravity.google/docs/agent-settings)、[系統要求](https://antigravity.google/docs/getting-started)、[雲端](https://antigravity.google/docs/remote-agents)、[手機](https://antigravity.google/docs/remote-control)、[香港](https://antigravity.google/docs/faq)、[條款](https://antigravity.google/terms)

Claude Code：[收費](https://claude.com/pricing)、[平台](https://code.claude.com/docs/en/platforms)、[Claude 模型接收的內容](https://platform.claude.com/docs/en/models/overview)、[PDF](https://platform.claude.com/docs/en/build-with-claude/pdf-support)、[瀏覽器](https://code.claude.com/docs/en/chrome)、[控制電腦](https://code.claude.com/docs/en/desktop)、[語音](https://code.claude.com/docs/en/voice-dictation)、[權限模式](https://code.claude.com/docs/en/permission-modes)、[sandbox](https://code.claude.com/docs/en/sandboxing)、[系統要求](https://code.claude.com/docs/en/setup)、[雲端](https://code.claude.com/docs/en/claude-code-on-the-web)、[數據使用](https://code.claude.com/docs/en/data-usage)、[支援國家](https://www.anthropic.com/supported-countries)

Codex：[收費](https://learn.chatgpt.com/docs/pricing)、[GPT 模型接收的內容](https://developers.openai.com/api/docs/models/gpt-6.2-astra)、[PDF](https://developers.openai.com/api/docs/guides/file-inputs)、[圖片](https://learn.chatgpt.com/docs/image-generation)、[語音](https://learn.chatgpt.com/docs/features/voice)、[瀏覽器](https://learn.chatgpt.com/docs/browser)、[控制電腦](https://learn.chatgpt.com/docs/computer-use)、[sandbox](https://learn.chatgpt.com/docs/sandboxing)、[權限模式](https://learn.chatgpt.com/docs/permission-modes)、[Linux](https://learn.chatgpt.com/docs/linux/linux-app)、[雲端](https://learn.chatgpt.com/docs/cloud)、[手機](https://learn.chatgpt.com/docs/remote-connections)、[數據使用](https://help.openai.com/en/articles/5722486-how-your-data-is-used-to-improve-model-performance)、[支援國家](https://help.openai.com/en/articles/7947663-chatgpt-supported-countries)、[條款](https://openai.com/policies/services-agreement/)

</div>
