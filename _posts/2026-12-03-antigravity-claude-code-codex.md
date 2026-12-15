---
layout: insight
title: "Antigravity, Claude Code and Codex: Three AIs That Write Programs for You"
date: 2026-12-03
updated: 2026-12-14
tags: [AI, Agents, Engineering]
permalink: /insights/antigravity-claude-code-codex/
thumbnail: https://ytsang.com/images/insights/coding-agents/thumb.png
hero_image: https://ytsang.com/images/insights/coding-agents/hero.png
excerpt: "What these tools do, how well they score, what they cost, whether they can wreck your files and where Hong Kong stands."
---

<style>
.post-body table.compare td:first-child { white-space: nowrap; }
@media (max-width: 480px) {
  .post-body table.compare { font-size: 0.8125rem; }
  .post-body table.compare th, .post-body table.compare td { padding: 0.45rem 0.4rem; }
}
</style>

Someone who runs a small shop and wants to take cake orders online used to have two choices: ask a friend who knows computers, or pay somebody. There is now a third. You type "Make me a page where customers can order a cake, pick a date and choose a style," and watch an AI open files, write the program, test it and put the page in front of you.

Tools that do this are called coding agents. This post compares three of them: Antigravity from Google, Claude Code from Anthropic and Codex from OpenAI. The names sound like engineers' business, yet someone who has never written a line of code can ask them for things. It helps to know first how far they get, what they charge and where to be careful.

## How this differs from a chatbot

With a chatbot such as ChatGPT you ask, and it replies with text. If the answer is a piece of program, you copy it, paste it into a file, work out how to run it and, when it breaks, paste the error back. A few rounds of that and giving up looks tempting.

A coding agent takes over that legwork. You point it at a folder. It reads what is there, creates and edits files, then runs commands to see what happens. Often it also opens a web browser to look at the page it made, and if a button does nothing it goes back and fixes it. What is left for you is saying clearly what you want and checking the result.

<figure>
  <img decoding="async" src="/images/insights/coding-agents/flow-en.svg" width="520" height="544" alt="Five steps: you ask, it reads your files, it builds, it tests and fixes errors, you check">
  <figcaption>A simplified path. The three tools differ in how much they ask you to approve along the way.</figcaption>
</figure>

All three understand pictures and PDFs, so a hand-drawn sketch or a photo of an old menu can serve as a reference. They run on Mac, Windows and Linux, and you can check progress from your phone. Paying users can also hand work to the cloud, where it carries on with your own computer switched off. The section on phones below says what each tool needs for that.

## What to ask for if you do not code

Web pages are only part of it. Any chore that means treating a pile of files by a rule is worth a try: renaming a few hundred event photos by date and sorting them into folders, merging twelve months of sales records into one sheet with a trend chart, or building a sign-up page for a parents' group.

The more exact you are, the closer the result. "Tidy my photos" leaves it guessing. "Make one folder per month and put the date at the front of each file name" does not.

## The three tools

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

<table class="compare">
<caption>Features of Antigravity, Claude Code and Codex, from their official documents</caption>
<thead><tr>
<th scope="col">Feature</th>
<th scope="col">Antigravity</th>
<th scope="col">Claude Code</th>
<th scope="col">Codex</th>
</tr></thead>
<tbody>
<tr>
<th scope="row">Video</th>
<td>Yes</td>
<td>Not found</td>
<td>Not found</td>
</tr>
<tr>
<th scope="row">Pictures</th>
<td>Yes</td>
<td>Not built in</td>
<td>Paid</td>
</tr>
<tr>
<th scope="row">Voice</th>
<td>Two-way talk</td>
<td>Speak to type</td>
<td>Two-way, paid</td>
</tr>
<tr>
<th scope="row">Control apps</th>
<td>Not found</td>
<td>Yes</td>
<td>Some regions</td>
</tr>
</tbody></table>

## Test scores

Each company's own figures use different questions and scoring, so they are hard to line up. These come from Artificial Analysis, an independent testing firm. It gives each tool more than 300 tasks of three kinds: changing real open-source projects well enough for the change to be merged, getting jobs done by typing commands, and reading a large body of code and then answering questions about it.

<figure>
  <img decoding="async" src="/images/insights/coding-agents/scores-en.svg" width="520" height="489" alt="Antigravity 58.6, 30 minutes, US$6.86. Claude Code 58.5, 53 minutes, US$15.47. Codex 53.5, 25 minutes, US$5.12.">
  <figcaption>Each tool at its highest-scoring setting. This post did not record which model version or setting sat behind each score, so the linked results page is the place to check.</figcaption>
</figure>

These are the scores shown at the time of writing, in early December 2026, and the results page has moved on since. Antigravity scores 58.6 and Claude Code 58.5, as good as level. Codex has 53.5, about five points behind, and is both the quickest and the cheapest to run. Claude Code pays for its score here, with 53 minutes a task on average and more than twice the computing cost of Antigravity. On changing existing programs alone, Claude Code gets 49, against 43 for Antigravity and 42 for Codex.

Those are the top-scoring settings. One notch down in reasoning effort, scores slip only a little while time and cost fall a lot. Claude Code then gets 58.2 in 31 minutes for US$7.51, and Codex 53.1 in 17 minutes for US$3.20. The data has just one setting for Antigravity's best model.

The best score is under 60 out of 100. The tasks are hard, and none of the three can be left to hand in work unchecked. When one says it is done, click through the thing yourself.

The running cost in the chart is the price at pay-as-you-go rates. Subscribers do not pay per task, but heavier work reaches a plan's limit sooner. One more thing to know: in about 6% of Claude Code's attempts at this setting, the original model declined for safety reasons and another Claude model finished the job, which still counted. When the other two declined, that attempt scored zero.

## What it costs

Prices and plan details in this section are as they stood on 3 December 2026, and vendors change them often. The main personal plan is US$20 a month at all three, about HK$156. Heavy users have plans from US$100 (about HK$780). Antigravity has a free plan, Codex a limited free one, and Claude Code has none. Prices are in US dollars, before tax and card exchange fees, and are as they stood in early December 2026 when this post was written; check each pricing page before paying, because they change often.

All three cap how much you can use. When the allowance runs out you wait for it to reset or pay more. None of them promises a number of jobs per month, because what a job consumes depends on how long it runs and how much it reads.

## Checking in from your phone

All three tools can be watched and steered from a phone, and each comes in two forms that are easy to confuse. In the first, the work keeps running on your own computer and the phone is a window onto it, so the computer has to stay on. In the second, the work runs in the vendor's cloud and nothing on your desk needs to stay on, but the plan requirements differ and the files usually have to live somewhere the cloud can reach, such as a GitHub repository. This section comes from the vendors' own documentation, read on 15 December 2026, with no hands-on test. These features are still being rolled out, so check the pages in Sources before relying on any detail.

### Antigravity from a phone

Remote Control is a switch in the desktop app: Settings, then Application, then Enable Remote Control. Open antigravity.google.com in a browser on any device, sign in with the same Google account and pick the machine. From there you can read conversations, start new tasks, review plans and inspect artifacts, and Google describes it as a way to check in or approve steps from a phone. Adding the page to a phone's home screen turns on notifications for when an agent finishes or asks for input.

The documentation says the main computer must stay awake and online. If the network drops for a while, the web page reconnects, and tasks already running on the computer carry on as long as the computer itself still has internet. The command-line version is stricter: the link lasts only as long as the terminal session, and closing the terminal removes the machine from the dashboard. An always-on background service, started with `agy remote-control start`, avoids that. In the terminal version a tool confirmation can be answered from either the terminal or the browser.

The cloud form is called Remote Agents. It runs in a Google-managed environment, so closing the browser or putting the laptop to sleep does not stop the work. It is open to Google AI Pro and Ultra subscribers with a personal Google account, it is rolling out gradually, and it is not offered on the free plan, on Google AI Plus or on business accounts. Files come from attached GitHub repositories, Google Drive or uploads rather than from your computer. Its default permission setting runs commands inside the cloud sandbox without asking you first, which is worth changing if you want the phone to be the place you approve things.

### Claude Code from a phone

Remote Control starts with `claude remote-control` in a terminal, with `claude --remote-control`, or with `/remote-control` inside a session that is already running. The first form shows a link and, if you press the space bar, a QR code. It needs a claude.ai sign-in on Pro, Max, Ultra, Team or Enterprise, API keys are not supported, and on Team and Enterprise an owner has to switch it on.

The documentation is direct about the limit: the computer has to stay on and the `claude` process has to keep running. After the computer sleeps or the network drops, the session reconnects by itself, with exceptions. In server mode it gives up after roughly ten minutes without a network and the process exits. If you close the terminal or stop the process, the session goes offline until you bring it back, and a server stopped with Ctrl+C can be picked up again from the same folder for about four hours. Permission prompts forwarded to a connected device stay open until you answer them, and push notifications for them can be turned on with `/config`.

The cloud form is Claude Code on the web. From the Code tab of the Claude app you choose a GitHub repository and branch, describe the task and submit it, and the session keeps running after you close your laptop. It uses the same claude.ai sign-in, Enterprise plans need a Claude Code seat, and it shares rate limits with the rest of your Claude usage.

### Codex from a phone

On a Mac or Windows PC, open the ChatGPT desktop app, go to Settings, then Connections, then Control this Mac or PC, choose Set up and scan the QR code with your phone. The host then appears under Codex in the ChatGPT mobile app, which on some builds is still labelled Remote. From the phone you can start or continue chats, answer questions, steer active work, approve commands, review diffs and test results, and get notified when a task finishes or needs you. A workspace admin may have to enable Remote Control first.

The host must be awake, online and signed in to the same account and workspace. If it sleeps, loses the network or the app closes, remote access stops until it is available again. Choosing Sleep on a Mac still stops it, and the desktop app has a setting that keeps a plugged-in computer awake while remote access is on. OpenAI announced phone access on 14 May 2026 as a preview, with Windows hosts listed as coming soon. The documentation now lists both Mac and Windows hosts, and says availability can vary by rollout.

The cloud form is Codex Cloud. On the phone you open Codex, choose Cloud and an environment, and describe the task. If the default environment is available it needs no repository, and you can ask for any repository reachable through a connected GitHub or GitLab account. Each task has its own workspace and can keep working while your computer is asleep.

### What the documents leave out

None of the pages read for this section says how to stop a running task from the phone. The Codex pages say you can steer active work, the Claude Code pages name background subagents and workflows as the things you can stop from a device, and the Antigravity pages mention only disconnecting the link and cancelling a command in the cloud terminal. They also do not say what happens to a cloud task that fails, or how long a cloud session is kept. Those points are not checked here, and each is worth testing on a throwaway task before you rely on it.

## Your files

A coding agent can change files and run commands, so its mistakes land on your own computer. Inside the folder you give it, the usual settings let it edit files without asking each time. The three differ in what happens at the edge.

Codex and Antigravity's desktop app keep commands inside a restricted area called a sandbox. Codex has no internet access there by default and asks before stepping outside, and Antigravity likewise needs your approval before a command reaches a website. Claude Code takes another route. In newer versions of its terminal and VS Code forms, a second model reviews its actions by default, blocks the risky ones and lets the rest go ahead. It therefore stops to ask you even less often, and the sandbox is something you switch on yourself. All three can be set to be stricter.

No protection is complete. On a first try, give it a new, empty folder to work in, keep a separate copy of anything important, and read permission prompts before approving them.

## Privacy, and using them in Hong Kong

The region lists and privacy terms below are as they stood on 3 December 2026. Check the vendor pages in Sources before relying on them.

Region first. Google's list for Antigravity includes Hong Kong and Macau, for users aged 18 or over. Neither place is on the official lists of Anthropic or OpenAI, and OpenAI states that use from an unlisted place may get an account blocked or suspended. Readers in Hong Kong should weigh this before paying.

On privacy, what you type and the files you let a tool read may be used to improve its models, depending on your settings. With training switched on, Claude keeps records for five years, and with it off, thirty days. Antigravity's terms say Google staff and contractors may read what you submit and ask you not to include confidential material; a setting lets you opt out of that use. ChatGPT also lets you turn training use off. Check this setting the first day. Whichever you choose, keep company secrets, customer records and identity card numbers away from it.

## Which one

If you are only curious, Antigravity has a free plan and lists Hong Kong. It also suits people who would rather look at screenshots and recordings than at code.

For someone in a supported region who already pays for ChatGPT, Codex is already there with nothing extra to sign up for. It is also worth a look if you want pictures made along the way, or like to talk while it works.

If you are in a supported region and look after a program over a long period, Claude Code scores highest on that kind of change. At its top setting, allow for more time and more of your allowance.

Having picked one, try it for a week on a small job you needed to do anyway, then decide whether to keep paying.

## Sources

Written from official pages and Artificial Analysis test results as they stood at the time of writing. No separate hands-on test was run.

Test scores: [Artificial Analysis coding-agent results](https://artificialanalysis.ai/agents/coding-agents), [how Artificial Analysis tests coding agents](https://artificialanalysis.ai/methodology/coding-agents-benchmarking)

Antigravity: [Antigravity plans and usage limits](https://antigravity.google/docs/plans), [Antigravity plan changes and prices](https://antigravity.google/blog/changes-to-antigravity-plans/), [Antigravity feature overview](https://antigravity.google/docs/features), [Antigravity implementation plans](https://antigravity.google/docs/implementation-plan), [Antigravity artifacts](https://antigravity.google/docs/artifacts), [attaching video in the Antigravity CLI](https://antigravity.google/docs/cli/prompting), [Antigravity's image tool](https://antigravity.google/docs/hooks), [Antigravity voice mode](https://antigravity.google/docs/voice-mode), [Antigravity browser control](https://antigravity.google/docs/browser), [Antigravity sandbox](https://antigravity.google/docs/sandbox), [Antigravity permission presets](https://antigravity.google/docs/agent-settings), [Antigravity system requirements](https://antigravity.google/docs/getting-started), [Antigravity remote agents](https://antigravity.google/docs/remote-agents), [Antigravity remote control from a phone](https://antigravity.google/docs/remote-control), [Antigravity FAQ on supported regions](https://antigravity.google/docs/faq), [Antigravity terms](https://antigravity.google/terms), [Antigravity: working remotely](https://antigravity.google/docs/learn/working-remotely/)

Claude Code: [Claude pricing](https://claude.com/pricing), [Claude Code platforms](https://code.claude.com/docs/en/platforms), [what Claude models accept](https://platform.claude.com/docs/en/models/overview), [Claude PDF support](https://platform.claude.com/docs/en/build-with-claude/pdf-support), [Claude Code in Chrome](https://code.claude.com/docs/en/chrome), [Claude Code desktop and computer use](https://code.claude.com/docs/en/desktop), [Claude Code voice dictation](https://code.claude.com/docs/en/voice-dictation), [Claude Code permission modes](https://code.claude.com/docs/en/permission-modes), [Claude Code sandboxing](https://code.claude.com/docs/en/sandboxing), [Claude Code system requirements](https://code.claude.com/docs/en/setup), [Claude Code on the web](https://code.claude.com/docs/en/claude-code-on-the-web), [Claude Code data usage](https://code.claude.com/docs/en/data-usage), [Anthropic supported countries](https://www.anthropic.com/supported-countries), [Claude Code Remote Control](https://code.claude.com/docs/en/remote-control), [Claude Code on mobile](https://code.claude.com/docs/en/mobile)

Codex: [ChatGPT and Codex pricing](https://learn.chatgpt.com/docs/pricing), [what GPT models accept](https://developers.openai.com/api/docs/models/gpt-6.2-astra), [OpenAI file inputs and PDF](https://developers.openai.com/api/docs/guides/file-inputs), [Codex image generation](https://learn.chatgpt.com/docs/image-generation), [Codex voice](https://learn.chatgpt.com/docs/features/voice), [Codex in-app browser](https://learn.chatgpt.com/docs/browser), [Codex computer use](https://learn.chatgpt.com/docs/computer-use), [Codex sandboxing](https://learn.chatgpt.com/docs/sandboxing), [Codex permission modes](https://learn.chatgpt.com/docs/permission-modes), [Codex on Linux](https://learn.chatgpt.com/docs/linux/linux-app), [Codex cloud tasks](https://learn.chatgpt.com/docs/cloud), [Codex remote connections from a phone](https://learn.chatgpt.com/docs/remote-connections), [how OpenAI uses data to improve models](https://help.openai.com/en/articles/5722486-how-your-data-is-used-to-improve-model-performance), [ChatGPT supported countries](https://help.openai.com/en/articles/7947663-chatgpt-supported-countries), [OpenAI services agreement](https://openai.com/policies/services-agreement/), [Codex remote connections](https://developers.openai.com/codex/remote-connections), [Codex on mobile](https://learn.chatgpt.com/docs/mobile), [Codex Cloud](https://developers.openai.com/codex/cloud), [OpenAI: Work with Codex from anywhere, 14 May 2026](https://openai.com/index/work-with-codex-from-anywhere/)

