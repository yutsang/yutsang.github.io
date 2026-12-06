---
layout: insight
title: "Prompt Structure and Task Design"
title_zh: "提示結構與任務設計"
date: 2026-04-05
tags: [Tutorial, AI]
permalink: /insights/prompt-engineering-guide/
thumbnail: terminal
excerpt: "A guide to prompt structure, examples, and task breakdown, with notes on how newer reasoning models affect those choices."
excerpt_zh: "介紹提示的結構、示例和任務拆分，並整理推理模型普及後需要重新考慮的做法。"
---

<div data-lang="en" markdown="1">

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

</div>

<div data-lang="zh" markdown="1">

## 2026 年還需要提示工程嗎

每隔幾個月就有人宣告提示工程已死：「模型那麼聰明了，直接問就好。」每次新模型發布這個說法都更有說服力，但它依然是錯的。

真正改變的是技巧。「Let's think step by step」在 2022 年是神咒，今天的推理模型自己會一步步想，寫出來反而多餘。核心問題卻沒有變，就是*怎樣把任務描述清楚，讓模型照我的意思理解*。措辭稍有改動，輸出仍然可以差很遠。

原則很穩定，技巧可以疊加，寫下來之後大多一看就懂。以下是提示詞不 work 時我會用的方法，由「一定要做」排到「有需要才用」。

三大 AI 公司都有值得收藏的官方指南。

- [Anthropic: Prompt engineering overview](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview)
- [OpenAI: Prompt engineering guide](https://platform.openai.com/docs/guides/prompt-engineering)
- [Google: Prompting with Gemini](https://ai.google.dev/gemini-api/docs/prompting-intro)

## Prompt、Context、Harness：你真正能控制的三件事

最近讀過對「提示工程」最有用的重新定義，來自 Anthropic 的工程文章，例如 [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) 和 [Claude Code best practices](https://www.anthropic.com/engineering/claude-code-best-practices)。只要你做的東西比一次性 prompt 複雜，就是同時在調三樣東西，而且三者會互相拉扯。

### 1. Prompt（提示詞）

即是一向所說的「prompt engineering」，包括你用文字寫下的指令、角色、範例和輸出格式。人人最先處理它，但系統壞了，它是最後才救得回來的一層。脈絡或 harness 出了問題，prompt 寫得再完美也沒用。

### 2. Context（脈絡）

模型生成時看到的**其他所有東西**，包括檢索回來的文件、前幾輪的工具輸出、對話紀錄、記憶檔、agent 開過的檔案。在 agent loop 裏，它每一輪都在膨脹，**大部分真正的失敗都在這裏發生**。

脈絡工程（context engineering）就是刻意決定甚麼東西會進入 context window。我實際用的經驗法則如下。

- **把 context 當成 RAM 來分配。** 前沿模型的視窗有 20 萬至 200 萬 token，但**質素在視窗未滿之前就會下降**（參見 [Lost in the Middle](https://arxiv.org/abs/2307.03172)）。視窗盡量保持精簡，決定答案的材料放在開頭或結尾，那兩處模型最留意。
- **每一輪都裁剪。** 舊的工具輸出、過期的搜尋結果、已完成的子任務，摘要或刪走。甚麼都留着，agent 的注意力就會分散，最後根據十輪前已過期的事實行事。
- **次序有影響。** 模型對視窗頭尾的注意力比中間強。長期指令放開頭，當前任務放結尾，雜訊較多的中間工具輸出放中間，注意力較弱的地方造成的損害最小。
- **用結構化分隔符。** `<document index="3" source="policy.pdf">...</document>` 比一大段黏在一起的文字容易處理得多，模型也可以用 tag 或 index 回指。
- **事實與意見分開。** 如果脈絡同時包含原始文件與 agent 自己的筆記，**要標示清楚**，否則 agent 會把自己的猜測當成事實。

我自己的經驗法則是，agent 跑得愈久，結果就愈由脈絡決定。單次任務裏 prompt 幾乎就是全部，20 輪的 agent 裏它只佔一小部分。Anthropic 的 [building effective agents](https://www.anthropic.com/engineering/building-effective-agents) 花在工具設計上的篇幅，也比花在 prompt 措辭上多。

### 3. Harness

包在模型呼叫外面的程式碼，包括 loop、工具定義和權限、裁剪脈絡的方法、重試、串流與取消、記憶的讀寫。真正推出過 agent 的人最在意這部分，卻幾乎沒人寫文章談它，因為大家覺得「這只是工程」。

好的 harness 會做模型自己做不到的事。

- **強制執行規則。** 提示詞寫「不要刪除專案目錄以外的檔案」，harness 則在工具層**真的**擋下 `rm`。兩層防線比一層好，而真正擋得住的是程式碼那一層。
- **決定脈絡的形狀。** 甚麼算「對話紀錄」、甚麼要截短、甚麼要摘要、甚麼要刪走，全部由 harness 決定，模型**從來不會**看到原始的完整紀錄。
- **從錯誤中恢復。** 工具逾時、格式錯誤的工具呼叫、rate limit，harness 會在模型需要思考之前處理掉。不要叫模型替你 debug HTTP client。
- **危險動作要過關卡。** 凡是會破壞、會連外、用戶看得到的工具呼叫，都應該先經過權限檢查。Claude Code 預設「執行前先問」就是很好的範本。
- **給模型一條放棄的路。** agent 發覺自己卡住時，應該可以呼叫 `report_blocked` 一類的工具，不必再亂試 15 輪，把你的 API 預算燒光。

### 三層怎樣互相拉扯

舉個例子。你在做一個 code review agent，想它更謹慎，於是把提示詞寫得更長、更嚴格。沒有變化。再加規則，還是沒有變化。原來 **harness 每一輪都把 diff、舊的 review 留言和整個檔案一起塞進 context**，到第 5 輪，模型已經埋在 40k token 的無關內容裏，你寫的細緻指令它全部忽略了。要改的是 harness（裁剪脈絡）或脈絡的形狀（把任務放在**最後**）。

所以出問題時，先找出**三層之中哪一層壞了**，再動手改指令。Prompt 有問題，通常是模型不明白你要甚麼。Context 有問題，通常是模型離題、遺忘或自相矛盾。Harness 有問題，通常是模型做了根本不應做得到的事，因為護欄只寫在文字裏。

## 核心：具體勝過聰明

如果只能教一件事，我會教：模型不會讀心。問題模糊，它就會很自然地生出一個看起來合理、但和你想要的*差一點*的答案。解法幾乎從來不是「更聰明的提示」，而是「更具體的提示」。

比較以下兩種寫法：

> 「幫我把這份報告做個摘要。」

> 「用 150 字以內幫我摘要這份報告，對象是只有 30 秒時間的財務總監。聚焦於最大的三個風險，用數字量化，最後以一項建議結尾。」

第二版指定了讀者、字數、重點、結構和結尾。這些限制收窄了可能答案的範圍，輸出因此變好。

提示詞不 work 時，第一個要問的永遠是：*我有什麼沒明講？* 通常是對象、格式、長度、語氣，或模稜兩可情境的處理方式。

## 少樣本示例：仍然最划算的技巧

[GPT-3 論文](https://arxiv.org/abs/2005.14165) 提出這個方法，到今天仍然少人善用。在真正的問題之前示範 2 至 5 個完整例子，比任何描述都更能讓模型掌握格式、語氣和邊界情況。

```
請把每則客戶訊息分類為：BILLING、TECHNICAL、ACCOUNT、OTHER。

訊息：「為什麼我這個月被扣款兩次？」
類別：BILLING

訊息：「每次我打開設定頁 app 就閃退。」
類別：TECHNICAL

訊息：「我要怎麼改帳號的 email？」
類別：ACCOUNT

訊息：「{user_message}」
類別：
```

注意幾點：

- 例子涵蓋了你關心的類別。
- 包含值得示範的邊界情況。
- 格式一致，模型會照抄。

經驗法則：3 個例子通常比 1 個好很多；5 個通常比 3 個好一點；10 個通常沒比 5 個好。多樣性比數量重要。

## 結構化輸出：一定要明確要求

如果下游是程式，永遠不要去解析散文。要求 JSON、XML 或有分隔符的格式，並指定 schema。[OpenAI Structured Outputs](https://platform.openai.com/docs/guides/structured-outputs) 和 [Anthropic tool use](https://docs.anthropic.com/en/docs/build-with-claude/tool-use) 都能在 API 層強制 JSON schema，把「解析後祈禱」變成「直接拿到有型別的物件」。

如果沒法用 schema API，還是可以引導模型：

```
請以下列 JSON 格式回答，鍵值完全如下：
{
  "summary": string,       // 1 至 2 句
  "risks": string[],       // 3 項，由高到低排序
  "recommendation": string // 一條明確的行動
}
JSON 物件以外不要輸出任何文字。
```

對 Claude 來說，XML 標籤的效果特別好。Anthropic 在 [XML tags 指南](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/use-xml-tags) 中推薦這種做法，我處理複雜任務時也會預設使用：

```
<instructions>
請分析 <document> 中的內容，並依 <output_format> 產出報告。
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

標籤把指令、數據和預期輸出清楚分開，模型也可以按名稱回指。

## 角色與系統提示

系統提示（system prompt）放**長期不變的行為**，即角色、規則和底線。使用者提示（user prompt）放真正的任務。兩者混在一起，是我最常見到的錯誤。

好的系統提示應該：

- **簡短、具體。**「你是一位謹慎的金融分析師，對象是 CFO。用具體數字取代形容詞，不要超出提供的數據作推論。」
- **沒有自相矛盾。**「簡潔但完整」等於放任模型兩者都不做。
- **沒有模糊形容詞。**「專業」沒有意義；「使用正式英文、不用縮寫、不用 emoji」才可執行。

用戶數據不要寫進 system prompt。這樣會破壞快取，也會令指令和輸入的界線變得模糊。

## 思維鏈：推理模型改變了什麼

[Kojima 等人（2022）](https://arxiv.org/abs/2205.11916) 的「Let's think step by step」，是 LLM 早期最出名的技巧。OpenAI o 系列、Claude Opus 4.x、Gemini 2.x Thinking 這些推理模型已經內建這一步，不用再寫。

**原則**仍然適用。非推理模型得到明確的逐步指示，表現仍會好些。任何模型在**下結論之前**先寫出思路，多步驟任務的準確率都會提高。

```
回答之前，請先寫出：
- 問題實際在問甚麼？
- 有哪些可用資訊？
- 相關的規則或限制是什麼？
- 推理鏈是什麼？

然後在 <answer> 標籤內給出最終答案。
```

有用的是先停下來反思這一步，怎樣措辭都可以。

## 預填模型回應（Prefill）

這一招主要適用於 Claude，而且很有效。你可以**替模型寫好回應的開頭**。想要 JSON，就把回應的第一個字元設成 `{`。想固定格式，就先寫好開頭幾個 token。開啟 extended thinking 時不能用。詳見 Anthropic 的 [prefill 文件](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/prefill-claudes-response)。

## XML + 範例 + 反思的堆疊

稍為複雜的任務，我會疊這四樣東西。

1. **System prompt**：角色、規則、底線。
2. **User prompt 用 XML 包起來**：`<context>`、`<examples>`、`<task>`。
3. **反思步驟**：「回答前請在 `<thinking>` 標籤內寫下你的推理。」
4. **結構化輸出標籤**：`<answer>` 或 JSON。

花五分鐘堆這個結構，通常勝過花幾小時微調用字。

## 上線前的檢查清單

1. **具體度。** 模型是否拿到所有需要的脈絡？我有沒有假設它知道一些它根本不知道的事？
2. **範例。** 我有沒有示範至少一個期望的輸出？
3. **限制。** 任務有沒有明確邊界（長度、格式、對象）？還是太開放，容易跑題？
4. **後路。** 模型不知道答案時該怎樣做？要明確告訴它。
5. **失敗模式。** 輸出錯了，我能不能看出**為甚麼**錯？結構化輸出會令這件事容易得多。
6. **穩定性。** 同一輸入、同一提示，會不會得出不同答案？調低 temperature，或加一條打和時的判定規則。
7. **Token 預算。** 前 2000 個 token 是否都花在不會變的樣板上？放進 system prompt，才能用上快取。

## 常見反模式

- **反向指令反彈。**「不要提到價格」經常讓模型反而提到價格。請改講你**要**什麼。
- **系統提示過長。** 5000 token 的規則等於叫模型忽略大多數。只保留真正重要的 10 條。
- **結構化任務用 temperature > 0。** 分類、抽取、解析都該用 temperature 0。創意寫作需要變異，解析不需要。
- **不理會模型實際怎樣出錯。** 怪責提示之前，先看清楚問題出在哪裏。是讀錯輸入、自己編造，還是選錯格式？三種情況的解法都不同。
- **只測一個例子。** 一個輸入過關、下一個就失敗的提示，只是碰巧好運。要用多樣的數據測試。

## 延伸閱讀

- [Prompt Engineering Guide](https://www.promptingguide.ai/)，最完整的社群資源
- [Learn Prompting](https://learnprompting.org/)，由淺入深的免費課程
- [Anthropic Cookbook](https://github.com/anthropics/anthropic-cookbook)，可直接執行的 Claude 範例
- [OpenAI Cookbook](https://cookbook.openai.com/)，可直接執行的 GPT 範例
- [The Prompt Report](https://arxiv.org/abs/2406.06608)，系統性整理了 200+ 種提示技巧

</div>
