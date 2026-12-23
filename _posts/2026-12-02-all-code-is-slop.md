---
layout: insight
title: "How Lauren Tan Works with Coding Agents"
date: 2026-12-02
updated: 2026-12-23
tags: [AI, Agents, Engineering]
permalink: /insights/all-code-is-slop/
hero_image: https://ytsang.com/images/og/all-code-is-slop.png
thumbnail: terminal
excerpt: "Drawn from the talk All Code Is Slop (Except Mine) and the skills Tan publishes. What to do after correcting an agent, how to brief one, and what has to be true before leaving it running overnight."
---

## Sources for these notes

These are reading notes on a conference talk, an interview and a published set of skills. Everything here is Tan's own account, as reported in the sources below, and none of it has been tested independently.

On 11 November 2026, Lauren Tan spoke at AI Engineer CODE in San Francisco under the title All Code Is Slop (Except Mine). Tan goes by poteto online and works on Grok Bot at SpaceXAI. SpaceX announced on 16 June 2026 that it would buy Cursor for $60 billion in stock ([TechCrunch](https://techcrunch.com/2026/06/16/spacex-to-acquire-cursor-for-60b-in-stock-days-after-blockbuster-ipo/)); I have not checked whether that deal has closed. In the talk Tan reports personally shipping 3,000 pull requests to production the month before. Tan puts that down to trust, built by investing in the environment an agent works in until you can rely on it to do the right thing. Getting there took Tan six months.

Tan later went over much of the same ground in a longer [video interview on YouTube](https://www.youtube.com/watch?v=6hxp0SpGxz8), which I followed through [a third-party transcript](https://sozai.app/transcript/lauren-tan-30-ai-agents-ship-prs/). The points that add to the talk are in their own section near the end.

Tan also publishes a plugin of skills called [pstack](https://github.com/cursor/plugins/tree/main/pstack) and describes them as the ones used every day. What follows draws on the [recording of the talk on YouTube](https://www.youtube.com/live/O_zcc6Xl12g), with help from [a third party's slides and cleaned transcript](https://shared.btbytes.com/2026/all-code-is-slop-except-mine.html), and on the pstack documentation as it stood at the time of writing, which is newer than the talk.

## After you correct an agent

The rule in the talk is to turn each correction into a deterministic check, or into a design change that makes the mistake impossible to write, instead of adding a line to `AGENTS.md`. Code behaves the same way every time. Tan also warns about two habits. Agents use markdown, whether documentation, comments, rules or skills, to write down why they did not do the right thing. They can also over-rotate on a small correction and treat it as a rule that may never be broken again.

On the team, `useEffect` is banned in product code and allowed only inside some APIs of Dune, their Electron framework. Main-process and renderer code sit in separate top-level directories, and a dependency analyser with lint rules rejects imports between them. About 99% of comments are banned, after agents in Cursor justified timer-based quick fixes in comments and the timers spread. Lint errors now tell the agent to fix the root cause.

pstack turns the habit into a skill called `/correct`. It reads commits, reverts, review comments and agent instruction files, groups the mistakes into classes, and counts a class once it has happened twice. Each class is fixed at the highest level that works. The order, from best to last resort, is architecture (so the wrong way cannot be written), then types or a lint or CI check whose error names what to use instead, then a test of behaviour, and only then documentation or agent rules, which are kept for judgement calls.

<figure class="post-figure" style="max-width:480px"><img decoding="async" width="480" height="372" src="/images/posts/code-enforcement-ladder.svg" alt="A ladder of four levels, strongest first. 1 Architecture, so the wrong way cannot be written. 2 Types, a lint rule or a CI check whose error names what to use instead. 3 A test of behaviour. 4 Documentation or agent rules, kept for judgement calls." loading="lazy"><figcaption>The order pstack's /correct skill uses, from best to last resort, as described above. It is Tan's own account and has not been tested independently.</figcaption></figure>

A new check has to fail on a real past mistake. A table in the instruction file records what enforces each rule, and any exception needs a reason, an expiry date and a human's approval. The skill assumes an agent sees only the files it opened, copies the nearest example and takes the shortest path that compiles.

## How to brief it

The pstack guide says a useful prompt carries up to five things, a sentence each: the goal, a done check that can pass or fail, the proof you want to see, what you already know (a log line or a repro step, say), and any real constraints, such as "repro first".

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

Every engineer, Tan says, is now a team of hundreds or even thousands of agents. pstack puts one condition first, which is that you can trust a single agent before you multiply it. After that, each task gets a cloud agent or its own worktree, because agents sharing one overwrite each other. `/arena` gives several agents the same brief, picks one result as the base and grafts in the best of the others. `/swarm` splits work into slices, one worker each, and returns one report. `/interrogate` has other models try to break a diff and keeps only findings that a run proves.

For larger work, a Cursor Project gives one coordinator agent, which writes no code, a set of cloud subagents to direct.

Some delegation habits recur through the documents. Bulk reading goes to subagents and only summaries come back. A retry gets a fresh subagent. Whoever delegated reads the diff. When changes are landed, the agent judging one is never the agent that wrote it. Even comments go to a reviewer that did not write them, on the grounds that an author will defend its own.

## Leaving it running

In the talk, routines start Cursor cloud agents. Each new release makes Grok Bot open a Cursor project that fuzzes the build by using it like a real user, opens fix PRs for the bugs and merges them automatically. Most product code no longer needs deep human review. Tan is firm about the order, though. Fix the codebase first and make verification strong, because automating a loop that produces slop gives you more slop and a bigger token bill.

The pstack guide to overnight runs wants four things true before a loop runs alone. This is the one list in these notes, and it stays a list because the guide treats it as a gate: all four have to hold.

1. You have done the task by hand once, or watched an agent do it
2. The agent has the tools and signals you would use
3. Every stage proves its work and can stop the line
4. You have read some transcripts and turned repeated failures into tools, skills or checks

The handoff states the goal, the finish condition, the permissions and when to give up. "Work on this for four hours" gives nothing to check. Each round makes one change, verifies it, keeps or discards it, and logs a row. Before the morning summary, a reviewer on a different model family reads that trail.

On permissions, Tan's mode lets reversible work and some external actions go ahead unasked, including team chat messages, ticket updates and starting evals. It always stops for force-pushes to shared branches, deploys, data deletion and messages to customers.

## Scale and limits

These figures are Tan's own, about Tan's own team. The team shipped about 11,000 pull requests to production in October 2026, from roughly 227 contributors, with reverts steady at about half a percent. The talk says startup, typing and chat switching got faster, and the slides also list measures that got worse, such as the amount of JavaScript and CSS loaded at startup. Grok Bot is the team's own product, so nobody outside has checked any of this.

## What the later interview adds

Tan describes the first months as micromanaging one agent for hours and having no good way to tell whether a skill helped. The turning point was verification. Tan had been the go-between, copying what Chrome DevTools showed back to the agent, and automating that step is what made the rest possible. Agents, even the strongest ones, take shortcuts, so the aim of a skill is to make the easy path the correct one.

The split between scripts and agents is sharper here. Anything mechanical goes into a script or a CLI, such as the verification tool built on Playwright and the Chrome DevTools Protocol, or a codemod for a migration. The agent keeps the judgement calls. A shared CLI also stops every agent from rebuilding the same setup and burning context on it.

On structure, each feature in Dune gets its own directory. Early versions of Grok Bot had eight files of at least 10,000 lines each, and the directory rule is there so that never happens again. Tan sums up the approach with the management line "context, not control".

Tan dislikes calling this a software factory, because the phrase suggests nobody cares about craft. The comparison Tan prefers is a restaurant kitchen, where the head chef organises the cooks and keeps the knives sharp instead of cooking every dish, and still answers for what leaves the pass.

There are two loops. The inner one is a Cursor project, where a coordinator hands work to subagents. The outer one is Grok Bot, which pulls in context from Slack, Linear, email and X. Tan runs more than ten agents that each look after one area, such as performance or user bug reports. When about 30 performance issues arrived at once, one coordinator took them all, which avoided several agents fixing the same thing.

The numbers are different from the talk because they cover a different month: roughly 2,000 to 2,500 pull requests, much of it tidying rather than new features. Tan no longer reads them all. Tan samples the output during the day, reads the commit history each morning, and reverts or adds a lint rule when something looks wrong. In full autopilot, verifier agents click through and fuzz the app and fix what they find before merging, which costs a lot of tokens, so the number of verifiers can be turned down. Tan admits the first night of leaving it running was frightening, and says sleep has been better since.

Tan draws a line between changes that can be undone and changes that cannot, such as anything that loses data. Reversible work is fine to automate. For the rest, it depends on how well the result can be checked, and software is easier to check than most fields.

Two last points. Tan thinks domain experts, doctors and lawyers for example, gain the most now that the hard part is stating what you want clearly, and has noticed that particular words, such as "TDD", change how an agent reasons. Tan's skills are also getting shorter as models improve, describing the process rather than the implementation, and one of them reads Tan's past agent transcripts for corrections and turns the repeated ones into new skills or lint rules.

## Borrowing it for a smaller project

Start with one agent. Put a done check and the proof you expect into the prompt. The second time you correct the same thing, write a check whose error says what to do instead, and give the agent a command that runs what it has just written. Hold off on parallel or overnight runs until the four conditions are met. Write your own list of actions that need approval, since unasked posts to team chat will be too loose for many places.

The bans were chosen for one codebase. A comment recording why a business rule exists holds something no linter can rebuild, so think hard before copying the 99% figure. An [earlier note here](/insights/agent-cant-grade-itself/) reached a related conclusion from the evaluation side: whatever checks an agent's work should sit outside the model.

