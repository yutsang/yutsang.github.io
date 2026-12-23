---
layout: insight
title: "Prompt Structure and Task Design"
date: 2026-04-05
updated: 2026-12-23
tags: [Tutorial, AI]
permalink: /insights/prompt-engineering-guide/
hero_image: https://ytsang.com/images/og/prompt-engineering-guide.png
thumbnail: terminal
excerpt: "How to structure prompts: being specific, few-shot examples, structured output and task breakdown, and what reasoning models changed about those habits."
---

## Prompt engineering hasn't gone away

Every few months someone declares prompt engineering dead. The models are so capable now, the argument goes, that you can just ask for what you want. That argument gets stronger with each model release, and it is still wrong.

What has changed is the set of tricks. "Let's think step by step" was a magic phrase in 2022. Reasoning models now think step by step on their own, so the phrase adds nothing. The underlying question hasn't moved: how do I describe a task so the model understands it the way I mean it? Small changes in wording still change the output a lot.

Below are the techniques to try when a prompt isn't working, roughly in order from "always do this" to "use when needed". The three big labs each publish an official guide that is worth bookmarking: [Anthropic's prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview), [OpenAI's prompt engineering guide](https://platform.openai.com/docs/guides/prompt-engineering) and [Google's guide to prompting Gemini](https://ai.google.dev/gemini-api/docs/prompting-intro).

## The prompt is only one of the things you control

Once you build anything bigger than a one-off prompt, the wording is one lever among several. The model also sees retrieved documents, earlier tool outputs, conversation history and memory files, and all of that is chosen by the code around the model call: the loop, the tools and their permissions, how history gets trimmed. Anthropic's posts on [context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) and [building effective agents](https://www.anthropic.com/engineering/building-effective-agents) cover this well, and I wrote about the layers above the prompt in [Loop engineering](/insights/loop-engineering-agent-stack/).

Two points from that side matter even for prompt work. First, a long context is not a free one. Frontier models accept hundreds of thousands of tokens, some a million or more, but quality drops well before the window is full (see [Lost in the Middle](https://arxiv.org/abs/2307.03172)). Put lasting instructions at the start, the current task at the end, and wrap documents in tags such as `<document index="3" source="policy.pdf">` so the model can tell them apart. Second, when something breaks, work out which part failed before you rewrite the instructions. If the model doesn't understand what you want, that is a prompt problem. If it drifts, forgets or contradicts itself over many turns, the context is usually the cause. If it does something it should never have been able to do, the guardrail only existed in prose and belongs in code.

The rest of this post is about the prompt itself.

## Be specific

Models are not mind-readers. They will happily produce a plausible answer to a vague question, and that answer will usually be close to what you wanted but not quite. The fix is almost never a cleverer prompt. It's a more specific one.

Compare these two:

> "Write a summary of this report."

> "Write a 150-word summary of this report for a finance director who has 30 seconds. Focus on the three biggest risks, quantify them, and end with a recommendation."

The second names the reader, sets a length, picks a focus, gives a structure and says how to end. Each of those narrows the range of plausible answers.

When a prompt isn't working, ask what you left implicit. It is usually the audience, the format, the length, the tone, or what to do in the ambiguous case.

## Few-shot examples

The [GPT-3 paper](https://arxiv.org/abs/2005.14165) demonstrated few-shot prompting at scale and popularised it. Two to five worked examples before the real query teach the model the format, tone and edge cases more reliably than any description.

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

The examples cover the categories you care about, include the edge cases worth showing, and use one consistent format, which the model will copy. Anthropic's guide suggests three to five diverse examples, and variety among them matters more than the count.

## Ask for structured output

If code reads the output, don't parse prose. Ask for JSON, XML or a delimited format and give the schema. [OpenAI's structured outputs](https://platform.openai.com/docs/guides/structured-outputs) and [Anthropic's structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) both constrain the response to a JSON schema at the API level, as does strict [tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview), so you get a typed object back instead of parsing and hoping.

When you can't use a schema feature, you can still guide the model with a plain-text schema sketch. It is shorthand, not valid JSON Schema, and the comments and type names are there for the model to read:

```
Respond in JSON with exactly these keys:
{
  "summary": string,       // 1-2 sentences
  "risks": string[],       // 3 items, ranked
  "recommendation": string // one clear action
}
Do not include any text outside the JSON object.
```

With Claude, XML tags work very well. Anthropic recommends them in its [prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) for prompts that mix instructions, context and examples:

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

The tags make it clear which part is the instruction, which is the data and which is the expected output, and the model can refer back to each by name.

## System prompts

The system prompt holds lasting behaviour: the persona, the rules, the things that never change. The user prompt holds the actual task. Mixing the two is a common mistake.

A good system prompt is short and concrete, for example: "You are a cautious financial analyst writing for a CFO. Favour specific numbers over adjectives. Refuse to speculate beyond the data provided." It doesn't contradict itself ("be concise but thorough" gives the model permission to do neither), and it avoids vague adjectives. "Professional" means little; "use formal English, no contractions, no emoji" is something the model can follow.

Keep user data out of the system prompt. It breaks caching and blurs the line between instruction and input.

## Chain of thought after reasoning models

"Let's think step by step", from [Kojima et al. (2022)](https://arxiv.org/abs/2205.11916), was the best-known prompting trick of the early LLM years. Reasoning models now do this internally, so you no longer need to ask.

The principle still holds for models without built-in reasoning, and for any model on a multi-step problem: it is more accurate if it works through the problem before committing to an answer.

```
Before answering, first write out:
- What is actually being asked?
- What information is available?
- What are the relevant rules or constraints?
- What's the chain of reasoning?

Then give your final answer inside <answer> tags.
```

What helps is the pause before the answer. Any wording that produces it will do. Whether writing the reasoning out improves accuracy or only makes mistakes easier to spot depends on the task, and the only way to find out is to test it.

## Prefilling no longer works on newer Claude models

Older Claude models let you write the first part of the reply yourself: start the assistant turn with `{` and the model continues in JSON. Anthropic dropped this. Its [Claude Sonnet 5.5 migration guide](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide) says a request that ends with a prefilled assistant message returns a 400 error on Claude Sonnet 5.5, as it does on Sonnet 5 and Sonnet 4.6, while Sonnet 4.5, Haiku 4.5 and older models still accept one (checked December 2026). To control the format on these models, use [structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) when you need guaranteed JSON, or state the format in the system prompt and show it in an example.

## Putting it together

A typical set-up for anything that isn't trivial has four parts: a system prompt with the role and the rules that never change; a user prompt split into XML tags such as `<context>`, `<examples>` and `<task>`; a step where the model writes its reasoning before answering (unless it is a reasoning model that does this anyway); and a fixed place for the answer, either an `<answer>` tag or a JSON schema. Setting that up takes a few minutes and saves a lot of tinkering with phrasing later.

<figure class="post-figure" style="max-width:460px"><img decoding="async" width="460" height="424" src="/images/posts/prompt-anatomy.svg" alt="Four stacked boxes with arrows between them. System prompt: the role and the rules that never change. User prompt, split into three tags: context, examples and task. Reasoning: the model writes its reasoning before answering, unless a reasoning model does this on its own. Answer: a fixed place for it, either an answer tag or a JSON schema." loading="lazy"><figcaption>One typical arrangement, as described in the text. The tag names are examples.</figcaption></figure>

## Before you ship a prompt

This is the one list in the post, and it stays a list because it is meant to be worked through item by item before a prompt goes live.

1. Does the model have all the context it needs, or am I assuming knowledge it lacks?
2. Have I shown at least one example of the exact output I want?
3. Is the task bounded by length, format and audience, or open enough to drift?
4. What should the model do when it doesn't know? Say so explicitly.
5. If the output is wrong, will I be able to tell why? Structured output makes this much easier.
6. Does the same prompt give different answers on the same input? Add a tie-breaking rule or tighten the format.
7. Am I spending the first part of the prompt on boilerplate that never changes? Put it at the start of the system prompt so it can be cached. Caching only applies above a minimum prompt length, and that minimum differs by model and provider, so check [Anthropic's prompt caching docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) and [OpenAI's prompt caching guide](https://platform.openai.com/docs/guides/prompt-caching) for the current figure.

## Common mistakes

A negative instruction is a common thing to find when debugging a prompt. "Don't mention pricing" sometimes ends with the model mentioning pricing anyway, and rewriting it as what you do want ("answer only about features and availability") is a fix to try. That is practitioner experience, not a measured effect.

Very long system prompts get partly ignored. Five thousand tokens of rules means most of them lose out; prune to the ten that matter.

For classification, extraction and parsing, people often reach for temperature 0 to make the output consistent. That still works on APIs that expose temperature, but according to the same migration guide, Sonnet 5.5 returns an error for sampling parameters (temperature, top_p and top_k), and anyone moving to it from Sonnet 4.6 or earlier has to remove them. On that model the consistency has to come from structured outputs, clear rules and good examples.

Look at how the model actually failed before blaming the prompt. Did it misread the input, make something up, or pick the wrong format? Each needs a different fix.

Finally, don't test on one example. A prompt that works on one input and fails on the next only got lucky once. Test on a varied set.

Related posts: [the RAG guide](/insights/understanding-rag/), [the AI agents overview](/insights/ai-agents-overview/) and [the loop engineering notes](/insights/loop-engineering-agent-stack/).

## Further reading

- [Prompt Engineering Guide](https://www.promptingguide.ai/), the most complete community reference
- [Learn Prompting](https://learnprompting.org/), a free course from basics to advanced
- [Anthropic Cookbook](https://github.com/anthropics/anthropic-cookbook), runnable Claude examples
- [OpenAI Cookbook](https://cookbook.openai.com/), runnable GPT examples
- [The Prompt Report](https://arxiv.org/abs/2406.06608), a systematic survey of more than 200 prompting techniques
