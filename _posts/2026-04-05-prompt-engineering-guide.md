---
layout: insight
title: "Prompt Structure and Task Design"
date: 2026-04-05
tags: [Tutorial, AI]
permalink: /insights/prompt-engineering-guide/
thumbnail: terminal
excerpt: "A guide to prompt structure, examples, and task breakdown, with notes on how newer reasoning models affect those choices."
---

## Does prompt engineering still matter in 2026?

Every few months someone declares prompt engineering dead. "The models are so smart now, you just ask them what you want." That argument gets better with every model release, and it's still wrong.

What has changed is the set of tricks. "Let's think step by step" was a magic phrase in 2022. Today's reasoning models already think step by step on their own, so the phrase adds nothing. The core question has not moved: *how do I describe a task so the model understands it the way I mean it?* Small changes in wording still change the output a lot.

The principles are stable, the techniques combine well, and most of them seem obvious once written down. Below is what I reach for when a prompt isn't working, ordered from "always do this" to "use when needed".

The three big labs each publish an official guide worth bookmarking:

- [Anthropic: Prompt engineering overview](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview)
- [OpenAI: Prompt engineering guide](https://platform.openai.com/docs/guides/prompt-engineering)
- [Google: Prompting with Gemini](https://ai.google.dev/gemini-api/docs/prompting-intro)

## Prompts, context, and harness: the three things you actually control

The most useful rethink of "prompt engineering" I've read recently comes from Anthropic's engineering posts, such as [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) and [Claude Code best practices](https://www.anthropic.com/engineering/claude-code-best-practices). Once you build anything bigger than a one-off prompt, you are tuning three things at once, and they pull against each other.

### 1. The prompt

This is what people have always called "prompt engineering": the instructions, role, examples and output format you write as text. Everyone works on it first, and it is the last thing that can save a broken system. Wrap a perfect prompt around broken context or a broken harness and the system stays broken.

### 2. The context

*Everything else* the model sees when it generates: retrieved documents, tool outputs from earlier turns, conversation history, memory files, files the agent has opened. In an agent loop this grows every turn, and this is where most real failures happen.

Context engineering means choosing on purpose what ends up in the window. The rules of thumb I use:

- **Budget the context like RAM.** Frontier models accept 200k to 2M tokens, but quality drops long before the window is full (see [Lost in the Middle](https://arxiv.org/abs/2307.03172)). Keep the window lean, and put the material that decides the answer at the start or the end, where the model pays most attention.
- **Prune between turns.** Summarise or drop old tool outputs, stale search results and finished sub-tasks. Keep everything and the agent's attention spreads thin, until it acts on a fact that went stale ten turns ago.
- **Order matters.** Models attend more to the start and end of the window than to the middle. Put lasting instructions at the start, the current task at the end, and noisy intermediate tool output in the middle, where weaker attention does less harm.
- **Use structured delimiters.** `<document index="3" source="policy.pdf">...</document>` is far easier for the model to work with than text pasted end to end, and the model can refer back by tag or index.
- **Separate facts from opinions.** If the context contains both source documents and the agent's own notes, label them. Otherwise the agent starts treating its own guesses as fact.

My rule of thumb is that the longer an agent runs, the more the context decides the outcome. For a one-off task the prompt is nearly everything. In a 20-turn agent it is a small part. Anthropic's [building effective agents](https://www.anthropic.com/engineering/building-effective-agents) post, tellingly, spends more space on designing tools than on wording prompts.

### 3. The harness

The code around the model call: the loop, the tool definitions and permissions, how context gets trimmed, retries, streaming and cancellation, reading and writing memory. People who have shipped real agents obsess over this part, and almost nobody blogs about it because it is "just engineering".

A good harness does things the model cannot do for itself:

- **Enforces invariants.** The model is told "don't delete files outside the project directory" in the prompt; the harness actually blocks the `rm` call at the tool layer. Two defences are better than one, and the hard defence is the one in code.
- **Shapes the context.** The harness decides what counts as "conversation history," what gets truncated, what gets summarised, what gets dropped. The model never sees the full raw history.
- **Recovers from errors.** The harness handles tool timeouts, malformed tool calls and rate limits before the model has to think about them. Don't make the model debug your HTTP client.
- **Gates the dangerous actions.** Every destructive, external, or user-visible tool call should pass through a permission layer. Claude Code's "ask before running" default is a good template.
- **Gives the model a way to give up.** If the agent detects it's stuck, it should be able to call a `report_blocked` tool (or similar) instead of flailing for another 15 turns burning your API budget.

### How the three interact

An example. You're building a code-review agent and want it to be more cautious, so you write a longer, stricter prompt. Nothing changes. You add more rules. Still nothing. Meanwhile the harness stuffs the diff, the old review comments *and* the full file contents into the context every turn. By turn 5 the model is buried under 40k tokens of mostly irrelevant text and ignores your careful instructions. The fix belongs in the harness (trim the context) or in the shape of the context (put the task *last*).

So when something breaks, work out which layer failed before you rewrite any instructions. A prompt problem usually looks like the model not understanding what you want. A context problem looks like drifting, forgetting or contradicting itself. A harness problem looks like the model doing things it should never have been able to do, because the guardrails exist only in prose.

## The core: specificity beats cleverness

If I could teach one thing about prompting it would be this: models are not mind-readers. They will happily produce a plausible-looking answer to a vague question, and that answer will usually be *close* to what you wanted but not quite. The fix is almost never a cleverer prompt. It's a more specific one.

Compare these two prompts:

> "Write a summary of this report."

> "Write a 150-word summary of this report for a finance director who has 30 seconds. Focus on the three biggest risks, quantify them, and end with a recommendation."

The second prompt names the reader, sets a length, picks a focus, gives a structure and says how to end. Those constraints narrow the range of plausible answers, which is why the output improves.

When a prompt isn't working, the first question should always be: *what did I leave implicit?* Usually it's the audience, the format, the length, the tone, or what to do in the ambiguous case.

## Few-shot examples: still the best return on effort

The [GPT-3 paper](https://arxiv.org/abs/2005.14165) introduced the idea, and it is still underused. Two to five worked examples before the real query teach the model the format, tone and edge cases more reliably than any description.

```
Classify each customer message as: BILLING, TECHNICAL, ACCOUNT, or OTHER.

Message: "Why was I charged twice this month?"
Category: BILLING

Message: "The app crashes whenever I open the settings screen."
Category: TECHNICAL

Message: "How do I change the email on my account?"
Category: ACCOUNT

Message: "{user_message}"
Category:
```

A few things to notice:

- The examples cover the categories you care about.
- They include edge cases worth demonstrating.
- The format is consistent, and the model will copy it.

Rules of thumb: 3 examples usually beats 1 by a lot; 5 usually beats 3 by a little; 10 usually doesn't beat 5. Diversity matters more than count.

## Structured output: always ask for it explicitly

If the downstream is code, never parse prose. Ask for JSON, XML, or a delimited format, and specify the schema. Both [OpenAI Structured Outputs](https://platform.openai.com/docs/guides/structured-outputs) and [Anthropic tool use](https://docs.anthropic.com/en/docs/build-with-claude/tool-use) enforce a JSON schema at the API level, which turns "parse the response and hope" into "get a typed object."

When you can't use a schema API, you can still guide the model:

```
Respond in JSON with exactly these keys:
{
  "summary": string,       // 1-2 sentences
  "risks": string[],       // 3 items, ranked
  "recommendation": string // one clear action
}
Do not include any text outside the JSON object.
```

With Claude, XML tags work very well. Anthropic recommends them in its [XML tags guide](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/use-xml-tags), and I use them by default for anything complex:

```
<instructions>
Analyse the document in <document> and produce a report in <output_format>.
</instructions>

<document>
{document}
</document>

<output_format>
<summary>...</summary>
<risks>...</risks>
<recommendation>...</recommendation>
</output_format>
```

The tags make it unambiguous which part is the instruction, which is the data and which is the expected output, and the model can refer back to each by name.

## Role and system prompts

The system prompt holds *lasting* behaviour: the persona, the rules, the things that never change. The user prompt holds the actual task. Mixing the two is the most common mistake I see.

A good system prompt is:

- **Short and concrete.** "You are a cautious financial analyst writing for a CFO. Favour specific numbers over adjectives. Refuse to speculate beyond the data provided."
- **Free of contradictions.** "Be concise but thorough" gives the model permission to do neither.
- **Free of vague adjectives.** "Professional" means nothing; "use formal English, no contractions, no emoji" is actionable.

Keep user data out of the system prompt. It breaks caching, and it blurs the line between instruction and input.

## Chain-of-thought: what reasoning models changed

"Let's think step by step", from [Kojima et al. (2022)](https://arxiv.org/abs/2205.11916), was the most famous prompting trick of the early LLM years. Reasoning models such as OpenAI's o-series, Claude Opus 4.x and Gemini 2.x Thinking now do this internally, so you no longer need to ask.

The *principle* still holds. Non-reasoning models still benefit from explicit step-by-step instructions, and any model is more accurate on multi-step problems if it works through its reasoning *before* it commits to an answer:

```
Before answering, first write out:
- What is actually being asked?
- What information is available?
- What are the relevant rules or constraints?
- What's the chain of reasoning?

Then give your final answer inside <answer> tags.
```

The forced pause to reflect is what helps. Any wording that produces it will do.

## Prefilling the response

This one is mostly specific to Claude, and very effective. You write the first part of the model's reply yourself. Want JSON? Start the reply with `{`. Want a fixed format? Write the first few tokens. It does not work while extended thinking is switched on. Anthropic's [prefill docs](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/prefill-claudes-response) have the details.

## The XML + examples + reflection stack

For any task that isn't trivial, I stack four things:

1. **System prompt:** role, rules, non-negotiables.
2. **User prompt in XML tags:** `<context>`, `<examples>`, `<task>`.
3. **A reflection step:** "Before answering, write down your reasoning inside `<thinking>`."
4. **A structured output tag:** `<answer>` or JSON.

Five minutes of stacking these usually beats hours of fiddling with phrasing.

## A mental checklist before you ship

1. **Specificity.** Does the model have all the context it needs, or am I assuming knowledge it lacks?
2. **Examples.** Have I shown at least one example of the exact output I want?
3. **Constraints.** Is the task bounded by length, format and audience, or is it open-ended enough to drift?
4. **Escape hatches.** What should the model do when it doesn't know? Say so explicitly.
5. **Failure mode.** If the output is wrong, will I be able to tell *why*? Structured output makes this much easier.
6. **Variability.** Does the same prompt give different answers on identical inputs? Lower the temperature, or add a tie-breaking rule.
7. **Token budget.** Am I spending the first 2000 tokens on boilerplate that never changes? Put it in the system prompt so it can be cached.

## Common anti-patterns

- **Negative instructions that boomerang.** "Don't mention pricing" often leads to the model mentioning pricing. State what you *do* want instead.
- **Over-long system prompts.** 5000 tokens of rules means the model ignores most of them. Prune to the 10 rules that actually matter.
- **Using temperature > 0 for structured tasks.** Classification, extraction, and parsing should run at temperature 0. Creative writing needs variance; parsing does not.
- **Ignoring how the model actually fails.** Before you blame the prompt, check what went wrong. Did the model misread the input, make something up, or pick the wrong format? Each one needs a different fix.
- **Testing on one example.** A prompt that works on one input and fails on the next got lucky once. Test on a varied set.

## Further reading

- [Prompt Engineering Guide](https://www.promptingguide.ai/), the most complete community reference
- [Learn Prompting](https://learnprompting.org/), a free course from basics to advanced
- [Anthropic Cookbook](https://github.com/anthropics/anthropic-cookbook), runnable Claude examples
- [OpenAI Cookbook](https://cookbook.openai.com/), runnable GPT examples
- [The Prompt Report](https://arxiv.org/abs/2406.06608), a systematic survey of 200+ prompting techniques

