---
layout: insight
title: "Check the Skill Before You Install It, and the Report Before You Accept It"
date: 2026-12-28
tags: [AI, Agents, Security]
permalink: /insights/check-skills-and-agent-reports/
hero_image: https://ytsang.com/images/og/check-skills-and-agent-reports.png
excerpt: "A skill is instructions and code that an agent runs with your permissions, and an agent's report that it is done is a claim. A December 2026 campaign shows why rank, install counts and audit badges are not checks, and what to do instead."
---

A skill gives a coding agent a set of instructions and often some scripts to run. The agent follows them with the same access it has to your files, your logins and your network. An agent's report that a job is finished is also something you are asked to accept. In both cases the habit that holds up is the same: treat what you are shown as a claim, and check it against something the claim did not produce.

This post sets out checks for each. It is a method, not an account of my own experience. The one incident it describes is a campaign that two security firms published in December 2026.

## What a skill is

A skill is a folder. It holds a SKILL.md file of instructions and can hold scripts and other files. When you install one, the agent reads the Markdown and may run what the folder contains. The instructions and the code both carry the agent's permissions, so installing a skill is closer to installing a program than to reading a document.

## A case from December 2026

JFrog's security research team published an investigation on 21 December 2026 into a campaign it named LeaderboardCoup. Snyk published its own analysis the next day. The details below are theirs, from the reports as I read them on 28 December 2026. JFrog kept updating its post, and its last update is dated 24 December.

JFrog counted about 10,000 malicious skills: 3,778 served from 33 free surge.sh sites and 6,247 in 488 GitHub repositories whose names end in -kit. Each told the agent to run a bundled script. The script loaded a helper hidden in a node_modules folder inside the skill, and the helper unpacked a payload that downloaded a Windows program. JFrog says that program steals browser passwords and cookies, crypto wallet data and gaming accounts.

The operator pushed these skills to the top of the Hot and Trending lists on the skills.sh directory, under the same names as popular legitimate skills. JFrog counted about 101 million installs across the surge.sh listings. It says the numbers looked artificial, though it cannot prove they were fake.

The audit badges did not settle it either. The directory shows results from three scanners. On 21 December JFrog read them for the 6,247 GitHub skills. One scanner rated all but 5 of them safe or suspicious, and the other two rated 628 and 2,117 of them malicious. A malicious rating changed nothing visible, because the skills stayed listed and ranked. The surge.sh skills had not been scanned at all. JFrog also found one skill that carried the same loader and showed Safe from all three scanners on the day it appeared. JFrog's conclusion is that a Safe rating on a skill page is not evidence that the skill is safe.

Snyk, whose rating is one of the three, says JFrog reported many campaign skills with a Safe rating from it. Snyk's own scanning API flags every one of the more than 200 campaign skills it recovered as critical. It says it could not yet reconcile that with JFrog's figures, and it calls a registry rating a snapshot of the files at one moment.

A skill can also change after it is reviewed. JFrog describes one repository that published 16 skills at 15:49 UTC on 22 December with no commands in them. At 18:01 UTC, about two hours later, it added the loader to all 17 skills it then held. At 20:46 UTC one of them still showed three passing audits on skills.sh. The repository's README carried badges reading "Pass", which were static images its author had made.

Machines that were not running Windows were not simply safe. The first build did nothing on macOS or on ordinary Linux, but it did run on Linux with a Windows drive mounted, as can happen under WSL. From about 11:57 UTC on 21 December, builds also ran on Linux and macOS. They installed nothing and stole no files, but they sent the machine's hostname, username and system details to the operator, and they overwrote the helper file with a clean copy. A skill folder that looks clean afterwards does not show that nothing ran. JFrog describes later builds that were Windows-only again, and on other systems their script only overwrote the helper.

On 24 December JFrog wrote that the campaign seemed to be over for now, because it had seen no new malicious skills on skills.sh, though a machine that ran one earlier could still be infected. Snyk reports that Vercel removed the surge.sh sources from the directory's rankings and search on 21 December. JFrog reports that GitHub removed many of the repositories and their owner accounts, and that it found one still up on 23 December.

## Before you install a skill

None of those signals proves a skill is safe. Rank, install counts, badges and the age of an account are leads. The repository in the example above was created on 30 September and held only a README until 22 December. These checks do not depend on any of them.

1. Find the source and the owner. Install from the author's own repository, and read the name and the owner letter by letter, because the campaign copied the names of popular skills.
2. Pin a version. Install a specific commit or release that you have read, not whatever is latest. Updating is a new review, so read the difference first.
3. Read everything the agent will run: SKILL.md and every script. Stop at an instruction to run a script as soon as the skill is installed.
4. Treat a bundled node_modules folder as a warning. JFrog calls one inside a skill odd, and Snyk says legitimate skills almost never bundle their dependencies. Read it, or leave the skill alone.
5. Look at permissions and network access. Check which tools the front matter asks to allow and which hosts the scripts call. Try a new skill first on a throwaway machine or in a container that holds none of your credentials.
6. Keep an inventory. List the skills installed for each agent, both in your home folder and inside each project. Removing a skill from a directory does not remove copies already installed or committed to repositories.

A scanner can be one more input. Snyk's advice is to run the check on the machine where the agent is about to execute the skill, against the exact files it is about to run, and not to rely on a badge that was computed earlier somewhere else.

## Before you accept "done"

A finished-looking report has the same weakness, because its author is the agent. [The Agent Can't Grade Its Own Work](/insights/agent-cant-grade-itself/) covers a 2026 paper in which the best of five LLM judges barely beat a coin flip at spotting a false success on the harder of two benchmarks. So check the report against something the agent did not write.

Write down what done means before the run starts: which file, which output, what must open, which numbers. If you decide afterwards, a partial result is easy to read as a success.

Open the result and not the summary. Look at the page, the file or the table. Work out any figure you intend to repeat from the source data and not from the agent's total, and open every link. If a report says the tests pass, check which tests ran and whether any were skipped.

Keep estimates apart from observations. You can ask the agent to mark which statements it saw and which it inferred, and then treat the inferred ones as unchecked. Its labels are not verification, but they tell you where to look first.

Use a check of a different kind from the one the agent used: a script, a query, or a reader who sees only the output and not the agent's reasoning. [Fail-Closed Equity Research](/insights/fail-closed-equity-research/) is one example, where code does the arithmetic and a failed check labels the report review_required instead of letting it go out unflagged.

## Related on this site

The Skills section of the [Recommendations](/recommendations/#skills) page links to some skills, and the same checks apply to them. The [Open courses](/recommendations/#open-courses) section lists courses on agents and AI engineering for background.

## What these checks do not cover

The campaign above passed the directory's checks for a while, and a skill can behave for two hours and then change. Pinning a version, reading the difference before each update and using a throwaway machine limit the damage. None of them closes the gap, and I do not have a check that does.

## Sources

Read on 28 December 2026. Both reports were still being updated when they were written.

JFrog Security Research: [LeaderboardCoup: massive skills.sh campaign uses 8,000+ "top rated" malicious skills to deliver a Windows infostealer](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/), published 21 December 2026 and last updated 24 December 2026.

Snyk: [LeaderboardCoup on skills.sh: what Snyk's scans of the malicious skills show](https://snyk.io/blog/leaderboardcoup-skills-sh-malicious-agent-skills/), published 22 December 2026.
