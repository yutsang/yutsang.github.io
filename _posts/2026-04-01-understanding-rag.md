---
layout: insight
title: "Understanding RAG: Retrieval-Augmented Generation"
title_zh: "認識 RAG：檢索增強生成"
date: 2026-04-01
tags: [Tutorial, AI]
permalink: /insights/understanding-rag/
thumbnail: https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=2000&q=90&auto=format&fit=crop
excerpt: "How retrieval-augmented generation works, why it usually beats fine-tuning for questions about your own documents, how to build a pipeline that holds up in real use, and how to test it."
excerpt_zh: "檢索增強生成（RAG）怎樣運作、為何多數知識型任務用它比純微調好、怎樣搭一條撐得住實際使用的流程，以及怎樣評估。"
---

<div data-lang="en" markdown="1">

## Why RAG exists

Ask a chatbot about a document your team wrote last week and it will guess, confidently. Ask about a library version released after its training cut-off and you get code that looks right and calls functions that don't exist. Language models write fluently, but they only know what was in their training data.

Retrieval-Augmented Generation (RAG), introduced by [Lewis et al. (2020)](https://arxiv.org/abs/2005.11401), is the usual fix. The model gets an **open book**. When a question comes in, the system searches a separate store of documents, pulls out the most relevant passages and puts them into the prompt. The model then answers by reading instead of remembering.

That one change has several useful effects:

- **You can update knowledge in seconds** by re-indexing a document. No retraining.
- **Answers can cite sources.** The exact chunks fed to the model are known.
- **Smaller models can compete.** A 7B model with good retrieval often beats a 70B model answering from memory.
- **Private documents stay in your own database.** They are never trained into model weights, so they cannot leak from there.

Most company LLM projects I have come across since 2023 are built on RAG: customer support, legal research, internal wikis, medical Q&A, code help over private repositories. When the answer depends on specific documents, retrieval is usually cheaper than fine-tuning the model and much easier to keep current.

## The standard pipeline, end to end

A RAG system in real use has more parts than the usual "vector database + LLM" diagram shows. The flow has four stages.

### 1. Ingestion

You start with raw documents such as PDFs, web pages, Slack exports, Notion pages and Markdown files. Each one has to be:

- **Parsed** into plain text (tools: [Unstructured](https://unstructured.io/), [Apache Tika](https://tika.apache.org/), [pdfplumber](https://github.com/jsvine/pdfplumber), [Docling](https://github.com/docling-project/docling)).
- **Cleaned** of boilerplate, nav chrome, repeated headers.
- **Chunked** into passages small enough that the embedding model can handle them and focused enough that each chunk is about one thing.

Chunking is where most RAG systems lose quality without anyone noticing. The default is a fixed 512-token window that cuts sentences in half. Splitting on headings, on meaning (semantic chunking) or around single sentences (sentence-window retrieval) usually finds the right passage more often. [LlamaIndex's chunking guide](https://docs.llamaindex.ai/en/stable/optimizing/basic_strategies/basic_strategies/) is a good place to start.

### 2. Embedding and indexing

An embedding model turns each chunk into a fixed-length list of numbers (a vector), usually 384 to 3072 of them. Picking this model is probably the most important choice in the pipeline, and most people make it by copying whatever their tutorial used. These are the main options in 2026.

#### Paid / hosted embedding APIs

| Model | Dim | Context | Price (per 1M tokens) | MTEB rank (approx) | When to pick it |
| --- | --- | --- | --- | --- | --- |
| [OpenAI `text-embedding-3-large`](https://platform.openai.com/docs/guides/embeddings) | 3072 (Matryoshka) | 8,191 | $0.13 | Top 10–15 | Strong English all-rounder; the boring safe default |
| [OpenAI `text-embedding-3-small`](https://platform.openai.com/docs/guides/embeddings) | 1536 (Matryoshka) | 8,191 | $0.02 | Solid | 80% of the quality at ~15% of the cost |
| [Cohere `embed-multilingual-v3`](https://cohere.com/blog/introducing-embed-v3) | 1024 | 512 | $0.10 | Top for multilingual | The best option if your corpus isn't mostly English |
| [Voyage `voyage-3-large`](https://blog.voyageai.com/2025/01/07/voyage-3-large/) | 1024 (Matryoshka) | 32k | $0.18 | Top 5 | Best-in-class on retrieval; long context; the right choice when quality matters more than cost |
| [Voyage `voyage-code-3`](https://blog.voyageai.com/2024/12/04/voyage-code-3/) | 1024 (Matryoshka) | 32k | $0.18 | SOTA on code retrieval | Source code, documentation, and tech docs |
| [Jina `jina-embeddings-v3`](https://jina.ai/news/jina-embeddings-v3-a-frontier-multilingual-embedding-model/) | 1024 | 8,192 | $0.05 | Competitive multilingual | Good quality/price mix for multilingual and also available open |

"Matryoshka" means you can cut the vector down (say from 3072 numbers to 512) and lose only a little quality, which helps when storage is tight.

#### Free / self-hostable embedding models

If you have a GPU, or a decent CPU for the smaller models, the open models are very good in 2026 and often beat paid APIs in a specific field. All of these run with `pip install sentence-transformers`:

| Model | Dim | Context | Size | Notes |
| --- | --- | --- | --- | --- |
| [`BAAI/bge-m3`](https://huggingface.co/BAAI/bge-m3) | 1024 | 8,192 | 2.3 GB | Multilingual (100+ languages), dense + sparse + multi-vector in one; the usual open default |
| [`BAAI/bge-large-en-v1.5`](https://huggingface.co/BAAI/bge-large-en-v1.5) | 1024 | 512 | 1.3 GB | English, competitive with paid APIs, proven |
| [`intfloat/e5-mistral-7b-instruct`](https://huggingface.co/intfloat/e5-mistral-7b-instruct) | 4096 | 32k | 14 GB | Instruction-tuned, near-SOTA on MTEB; needs a GPU |
| [`nomic-embed-text-v2`](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 768 | 8,192 | 1.3 GB | MoE, fully open training data, Apache 2.0 |
| [`mixedbread-ai/mxbai-embed-large-v1`](https://huggingface.co/mixedbread-ai/mxbai-embed-large-v1) | 1024 (Matryoshka) | 512 | 1.3 GB | Strong English retrieval with binary/int8 quantisation support |
| [`sentence-transformers/all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | 384 | 256 | 90 MB | The classic fast, cheap baseline. Runs on a phone, weak on hard queries |
| [`Alibaba-NLP/gte-Qwen2-7B-instruct`](https://huggingface.co/Alibaba-NLP/gte-Qwen2-7B-instruct) | 3584 | 32k | 14 GB | Top open MTEB scores, instruction-tuned |
| [`jinaai/jina-embeddings-v3`](https://huggingface.co/jinaai/jina-embeddings-v3) | 1024 | 8,192 | 2.2 GB | Open weights of Jina's v3, multilingual |

For most projects, `bge-m3` is the free model to start with. It handles many languages and long chunks, and one model gives you both dense and sparse retrieval. For English only, on the cheapest setup that still works, `bge-large-en-v1.5` holds up well.

The [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard) is the standard reference. Rankings shift every few months, so check it before you commit. **Look past the #1 spot.** The top models often have 7B or more parameters and run slowly. For production, the practical choice is usually a 300M to 1.5B model a few places down.

#### Practical notes that tutorials skip

- **Never mix embedding models in a single index.** Changing models means embedding everything again, so plan for it from the start.
- **Quantise the vectors.** Storing each number as an 8-bit integer costs very little accuracy on most models. Binary quantisation cuts storage 32× and keeps most of the quality if you re-score the top results with the full vectors. [Mixedbread's binary quantisation post](https://www.mixedbread.com/blog/binary-mrl) explains how.
- **Test on your own data.** MTEB scores are averages across many kinds of task. A model ranked 10th on MTEB can come first in your field. Build a small test set from real queries before you commit.
- **For code, use a code-specific model.** General text embeddings do poorly at code search. [Voyage code-3](https://blog.voyageai.com/2024/12/04/voyage-code-3/) is built for it, and an open model such as [`Alibaba-NLP/gte-large-en-v1.5`](https://huggingface.co/Alibaba-NLP/gte-large-en-v1.5) does much better once you fine-tune it on code.

The vectors then go into a vector database. The main ones in 2026:

- **[Pinecone](https://www.pinecone.io/)**: fully managed, very low latency, expensive at scale.
- **[Weaviate](https://weaviate.io/)**: open source, strong hybrid search, built-in ML modules.
- **[Qdrant](https://qdrant.tech/)**: open source, written in Rust, fast, good filtering.
- **[Milvus](https://milvus.io/)**: open source, handles billions of vectors, maintained by Zilliz.
- **[pgvector](https://github.com/pgvector/pgvector)**: a Postgres extension. Boring, works with everything, and usually the right default below 10 million documents.

### 3. Retrieval

At query time:

```python
query = "How do we handle refund requests older than 90 days?"
query_vector = embed(query)
results = index.search(query_vector, top_k=20, filter={"doc_type": "policy"})
```

Two things matter here that most tutorials skim over:

**Hybrid search.** Pure vector search misses exact matches on product names, error codes, and SKU numbers. Combining dense retrieval with sparse/BM25 and fusing the scores with [Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf) reliably beats either alone. Weaviate, Qdrant, and Elasticsearch all support it natively.

**Reranking.** After vector search returns, say, 20 candidates, a cross-encoder reranker ([Cohere Rerank](https://cohere.com/rerank), [BGE reranker](https://huggingface.co/BAAI/bge-reranker-large), [Voyage rerank-2](https://docs.voyageai.com/docs/reranker)) scores each pair of query and chunk directly. Only the top 3 to 5 after reranking go to the LLM. Of all the single changes you can make, this one usually helps the final answers most, and it is worth the extra wait.

### 4. Generation

The retrieved chunks are stitched into a prompt like:

```
You are a policy assistant. Answer the question using ONLY the context below.
If the context doesn't contain the answer, say "I don't know."

<context>
[chunk 1]
[chunk 2]
[chunk 3]
</context>

Question: {user_query}
```

The wording matters more than beginners expect. Telling the model to use only the context, and giving it an explicit "I don't know" way out, cuts down on made-up answers. Anthropic's [long context tips](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/long-context-tips) also suggest putting the question *after* the context.

## Advanced patterns worth knowing

### Contextual retrieval

Anthropic's [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) (September 2024) is the biggest improvement to RAG I have seen in years. Before each chunk is embedded, a model writes 50 to 100 tokens on where the chunk sits in the document, and that note is stored with the chunk. Anthropic reports 49% fewer failed retrievals when the note is added to both the embeddings and BM25, and 67% fewer with reranking on top. It is cheap and easy to add, so I would switch it on by default.

### HyDE (Hypothetical Document Embeddings)

From [Gao et al. (2022)](https://arxiv.org/abs/2212.10496). Instead of embedding the user's question, ask the LLM to *hallucinate* a plausible answer, then embed that answer and search with it. It sounds backwards, but it works well when users phrase questions very differently from the documents.

### Query decomposition

For complex questions ("What changed in our refund policy between Q1 and Q3, and which rule caused the most tickets?"), decompose into sub-questions, retrieve for each, and synthesise. LangChain's [MultiQueryRetriever](https://python.langchain.com/docs/how_to/MultiQueryRetriever/) and LlamaIndex's [SubQuestionQueryEngine](https://docs.llamaindex.ai/en/stable/examples/query_engine/sub_question_query_engine/) both do this out of the box.

### Agentic RAG

The newer approach lets the LLM *decide* when and how to search. Retrieval becomes a tool the model calls, which [Claude's tool use](https://docs.anthropic.com/en/docs/build-with-claude/tool-use) and [OpenAI function calling](https://platform.openai.com/docs/guides/function-calling) both support. Answers take longer, but questions that need several searches in a row get much better answers.

## Evaluation: the part everyone skips

Most RAG systems in production are never properly tested, so they get worse without anyone noticing. You need at least three measures:

1. **Context relevance.** Are the retrieved chunks about the query?
2. **Faithfulness.** Does the answer stick to what is in the context, with nothing made up?
3. **Answer correctness.** Is the final answer right? This one needs known correct answers.

[Ragas](https://github.com/explodinggradients/ragas) and [TruLens](https://www.trulens.org/) both score these with a second model acting as judge (LLM-as-judge). Run them against a labelled test set; 50 hand-written pairs of question and good answer are enough to catch big regressions. Re-run the tests on every change to the chunker, the embedding model or the prompt.

## Common pitfalls

These are the failures I see most often once a RAG prototype meets real users:

- **Too much context.** Three to five good chunks beat twenty noisy ones. Long-context models accept more, but accuracy still drops (see [Lost in the Middle](https://arxiv.org/abs/2307.03172)).
- **No chunk overlap.** A fact that straddles two chunks gets lost. An overlap of 10 to 20% fixes it.
- **A static index.** Documents change. Rebuild the index on a schedule instead of waiting for something to break.
- **Ignoring metadata.** Filtering by `doc_type`, `date`, `author` or `version` before the vector search improves accuracy at no cost.
- **No fallback.** If retrieval finds nothing, the model will happily make something up. Make it say "I don't know".
- **Skipping evaluation because it's hard.** It is hard. It's still mandatory.

## Free learning resources worth your time

Before paying for a course or adopting a framework, try the free material below. It can take you from "I've heard of embeddings" to building and debugging a RAG system yourself. I've listed it roughly in the order I would follow.

### Start with the fundamentals

- **[Andrej Karpathy, Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html)**. Nine long video lectures that build GPT from scratch in PyTorch. Without a real grasp of *why* transformers and embeddings work, RAG advice feels like folklore, and this free series is the best fix I know. Start with `micrograd`, then go through `makemore` → `nanoGPT` → `GPT-2` → `Let's reproduce GPT-2` → [`Deep Dive into LLMs like ChatGPT`](https://www.youtube.com/watch?v=7xTGNNLPyMI) (a 3.5-hour introduction he released in early 2025).
- **[Karpathy, Let's build the GPT Tokenizer](https://www.youtube.com/watch?v=zduSFxRajkE)**. A two-hour video that makes tokenisation and BPE click. Many strange embedding bugs turn out to be tokenisation bugs.
- **[Karpathy, nanoGPT](https://github.com/karpathy/nanoGPT)**. A GPT in about 300 lines that you can train on a laptop. After this, LLMs stop looking like magic.
- **[Karpathy, llm.c](https://github.com/karpathy/llm.c)**. The same thing in pure C/CUDA, for people who want to see every byte.

### Then move to embeddings and retrieval specifically

- **[Cohere LLM University: Embeddings & Semantic Search](https://cohere.com/llmu)**. Free, well organised, lots of code. It carries a vendor's name, but the ideas carry over to any stack.
- **[Hugging Face NLP Course, chapter on embeddings](https://huggingface.co/learn/nlp-course/)**. Free and practical, built on sentence-transformers.
- **[Sebastian Raschka, Build a Large Language Model (From Scratch), free GitHub repo](https://github.com/rasbt/LLMs-from-scratch)**. Companion code to his book. The embedding and attention chapters are especially good.
- **[Pinecone Learning Center](https://www.pinecone.io/learn/)**. The most useful set of practical articles I know on vector search, hybrid retrieval and RAG in production. A vendor publishes it, but the articles don't push its product.
- **[Vespa RAG blog series](https://blog.vespa.ai/)**. The deepest writing I know on retrieval at large scale, especially the posts on hybrid search and ColBERT.

### Reference material to keep open in a tab

- **[MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard)**. Check it before picking any embedding model.
- **[sentence-transformers documentation](https://www.sbert.net/)**. The Python library behind every open embedding model above.
- **[LlamaIndex documentation](https://docs.llamaindex.ai/)**. The RAG framework with the strongest opinions about production use.
- **[RAGatouille](https://github.com/AnswerDotAI/RAGatouille)**. The easiest way to run ColBERT-style late-interaction retrieval, and very effective on hard queries.

If you only have time for one, watch Karpathy's [Deep Dive into LLMs](https://www.youtube.com/watch?v=7xTGNNLPyMI) from start to finish. It does not cover RAG, but it explains enough about how these models work that you can reason about *why* a retrieval pipeline behaves the way it does.

## Further reading

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), the original paper
- [Anthropic, Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval): the biggest practical improvement in years
- [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172): why "just use a longer context window" isn't a fix
- [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832): late interaction, still one of the strongest retrievers on hard queries
- [Text Embeddings by Weakly-Supervised Contrastive Pre-training (E5)](https://arxiv.org/abs/2212.03533): the paper behind most modern open embedding models
- [Matryoshka Representation Learning](https://arxiv.org/abs/2205.13147): the trick that lets you truncate vectors without retraining

</div>

<div data-lang="zh" markdown="1">

## 為什麼需要 RAG

問聊天機械人一份團隊上星期寫的文件，它會很有自信地亂猜。問它訓練截止日之後才推出的 library 版本，它會給你一段看似正確的程式，呼叫的函數卻根本不存在。語言模型文筆流暢，但它只知道訓練數據裏有的東西。

[Lewis 等人（2020）](https://arxiv.org/abs/2005.11401) 提出的檢索增強生成（Retrieval-Augmented Generation，RAG），是現在最常用的解法。做法是給模型一本**打開的參考書**。問題一來，系統先到另一個文件庫搜尋最相關的段落，再把段落放進 prompt。模型不用靠記憶，讀完再答就可以。

只改這一步，就有幾個好處。

- **知識幾秒就能更新。** 重建索引即可，不用重新訓練。
- **回答可以附上來源**，因為送進模型的 chunk 都有紀錄。
- **小模型也有競爭力。** 7B 模型配上好的檢索，常常勝過單靠記憶的 70B 模型。
- **私有文件留在自己手上。** 文件放在自己的向量數據庫，不會訓練進模型權重，也就不會從權重洩漏出去。

2023 年以來，我接觸過的公司 LLM 項目大多以 RAG 為核心，包括客服、法律研究、內部知識庫、醫療問答，以及在私有程式庫上協助寫程式。答案要靠特定文件的時候，檢索通常比微調模型便宜，也容易保持最新。

## 完整的 RAG 流程

實際運作的 RAG 系統，比常見的「向量數據庫 + LLM」示意圖複雜得多，整條流程分四步。

### 1. 文件匯入（Ingestion）

原始文件可能是 PDF、HTML、Slack 匯出、Notion 頁面、Markdown。每一份都要：

- **解析**成純文字（工具：[Unstructured](https://unstructured.io/)、[Apache Tika](https://tika.apache.org/)、[pdfplumber](https://github.com/jsvine/pdfplumber)、[Docling](https://github.com/docling-project/docling)）。
- **清理**掉樣板、導覽列、重複的頁首。
- **切片（Chunking）**成嵌入模型能吃得下、且每一塊只講一件事的段落。

大多數 RAG 系統的質素，在切片這一步就不知不覺流失了。預設做法是固定 512 token 一塊，常常在句子中間切斷。按標題切、按語意切（semantic chunking），或者圍繞單句檢索（sentence-window retrieval），通常更容易找到對的段落。[LlamaIndex 的切片指南](https://docs.llamaindex.ai/en/stable/optimizing/basic_strategies/basic_strategies/) 是很好的起點。

### 2. 嵌入與索引

嵌入模型（embedding model）把每塊 chunk 轉成一串固定長度的數字，即向量，通常有 384 至 3072 個數。揀哪個嵌入模型，大概是整條流程裏**最關鍵的決定**，偏偏多數人直接照抄教學範例。以下是 2026 年的主要選項。

#### 付費 / 託管嵌入 API

| 模型 | 維度 | 脈絡 | 價格（每百萬 token） | MTEB 排名 | 何時選它 |
| --- | --- | --- | --- | --- | --- |
| [OpenAI `text-embedding-3-large`](https://platform.openai.com/docs/guides/embeddings) | 3072（Matryoshka） | 8,191 | $0.13 | 前 10–15 | 英文全能型、保守的預設選項 |
| [OpenAI `text-embedding-3-small`](https://platform.openai.com/docs/guides/embeddings) | 1536（Matryoshka） | 8,191 | $0.02 | 扎實 | 約 80% 品質、約 15% 成本 |
| [Cohere `embed-multilingual-v3`](https://cohere.com/blog/introducing-embed-v3) | 1024 | 512 | $0.10 | 多語第一梯隊 | 若語料不是以英文為主，這是首選 |
| [Voyage `voyage-3-large`](https://blog.voyageai.com/2025/01/07/voyage-3-large/) | 1024（Matryoshka） | 32k | $0.18 | 前 5 | 檢索品質最頂、長脈絡；品質比成本重要時就選它 |
| [Voyage `voyage-code-3`](https://blog.voyageai.com/2024/12/04/voyage-code-3/) | 1024（Matryoshka） | 32k | $0.18 | 程式檢索 SOTA | 原始碼、文件、技術說明 |
| [Jina `jina-embeddings-v3`](https://jina.ai/news/jina-embeddings-v3-a-frontier-multilingual-embedding-model/) | 1024 | 8,192 | $0.05 | 多語有競爭力 | 多語且性價比佳，也有開源版本 |

「Matryoshka」指向量可以截短（例如由 3072 減到 512），質素只會輕微下降，儲存空間緊張時特別好用。

#### 免費 / 可自架的嵌入模型

如果你有 GPU（較小的模型用普通 CPU 也行），2026 年的開源嵌入模型已經很強，在個別領域經常勝過付費 API。以下全部用 `pip install sentence-transformers` 就能跑。

| 模型 | 維度 | 脈絡 | 體積 | 備註 |
| --- | --- | --- | --- | --- |
| [`BAAI/bge-m3`](https://huggingface.co/BAAI/bge-m3) | 1024 | 8,192 | 2.3 GB | 多語（100+）、單一模型同時提供 dense + sparse + multi-vector，開源首選 |
| [`BAAI/bge-large-en-v1.5`](https://huggingface.co/BAAI/bge-large-en-v1.5) | 1024 | 512 | 1.3 GB | 英文、品質媲美付費 API、歷經考驗 |
| [`intfloat/e5-mistral-7b-instruct`](https://huggingface.co/intfloat/e5-mistral-7b-instruct) | 4096 | 32k | 14 GB | 指令微調、MTEB 接近 SOTA；需 GPU |
| [`nomic-embed-text-v2`](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 768 | 8,192 | 1.3 GB | MoE、訓練數據完全公開、Apache 2.0 |
| [`mixedbread-ai/mxbai-embed-large-v1`](https://huggingface.co/mixedbread-ai/mxbai-embed-large-v1) | 1024（Matryoshka） | 512 | 1.3 GB | 英文檢索強、支援二值 / int8 量化 |
| [`sentence-transformers/all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | 384 | 256 | 90 MB | 經典的快又便宜 baseline，手機也能跑，難題會輸 |
| [`Alibaba-NLP/gte-Qwen2-7B-instruct`](https://huggingface.co/Alibaba-NLP/gte-Qwen2-7B-instruct) | 3584 | 32k | 14 GB | 開源 MTEB 頂尖、指令微調 |
| [`jinaai/jina-embeddings-v3`](https://huggingface.co/jinaai/jina-embeddings-v3) | 1024 | 8,192 | 2.2 GB | Jina v3 的開源權重、多語 |

多數情況下，**免費模型先由 `bge-m3` 開始**。它支援多種語言，處理得了長 chunk，一個模型就能同時做 dense 和 sparse 檢索。只做英文又想用最便宜的方案，`bge-large-en-v1.5` 到現在仍然好用。

[MTEB 排行榜](https://huggingface.co/spaces/mteb/leaderboard) 是標準參考，排名每隔幾個月就變，選模型前要先看。**不要只看榜首**。排頭的模型常常有 7B 以上參數，跑得很慢。實際上線，通常揀排在後面幾位、300M 至 1.5B 參數的模型。

#### 教學不會講的實戰細節

- **永遠不要在單一索引內混用嵌入模型。** 換模型就得從零重新 embed，這件事要從第一天就規劃。
- **把向量量化。** 多數嵌入模型改用 int8 儲存，準確度幾乎不變。二值量化可以把儲存量減到三十二分之一，只要用完整向量為前幾名重新評分，質素大致保得住，[Mixedbread 的二值量化文章](https://www.mixedbread.com/blog/binary-mrl) 有詳細說明。
- **用自己的數據測試。** MTEB 的分數是多種任務的平均。在 MTEB 排第 10 的模型，在你的領域可能排第 1。動手前先用真實查詢做一組小測試集。
- **程式碼用專用模型。** 通用的文字嵌入搜尋程式碼表現平平。[Voyage code-3](https://blog.voyageai.com/2024/12/04/voyage-code-3/) 專為程式碼而設，開源的 [`Alibaba-NLP/gte-large-en-v1.5`](https://huggingface.co/Alibaba-NLP/gte-large-en-v1.5) 用程式碼微調後也好得多。

向量最後存進向量數據庫，2026 年的主要選擇如下。

- **[Pinecone](https://www.pinecone.io/)**，全託管，延遲極低，規模大時很貴。
- **[Weaviate](https://weaviate.io/)**，開源，混合搜尋強，內建 ML 模組。
- **[Qdrant](https://qdrant.tech/)**，開源，用 Rust 寫成，速度快，過濾功能好。
- **[Milvus](https://milvus.io/)**，開源，能處理數十億向量，由 Zilliz 維護。
- **[pgvector](https://github.com/pgvector/pgvector)**，Postgres 擴充，容易接入現有系統，一千萬份文件以下通常選它就對。

### 3. 檢索（Retrieval）

查詢時：

```python
query = "如何處理超過 90 天的退款申請？"
query_vector = embed(query)
results = index.search(query_vector, top_k=20, filter={"doc_type": "policy"})
```

有兩個細節教學常常略過，卻非常重要。

**混合搜尋。** 純向量搜尋對商品名、錯誤碼、SKU 這類精確比對會漏。把 dense 檢索和 sparse/BM25 結合，用 [Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf) 融合分數，穩定比兩者單獨表現都好。Weaviate、Qdrant、Elasticsearch 都原生支援。

**重排（Reranking）。** 用向量搜尋拿到 20 個候選後，丟進 cross-encoder 重排器（[Cohere Rerank](https://cohere.com/rerank)、[BGE reranker](https://huggingface.co/BAAI/bge-reranker-large)、[Voyage rerank-2](https://docs.voyageai.com/docs/reranker)）重新打分，只把重排後的前 3 至 5 名送進 LLM。在各種單一改動之中，這一步通常對最終答案幫助最大，多等一點時間也值得。

### 4. 生成（Generation）

把檢索到的 chunk 組進提示詞，例如：

```
你是一位政策助理，只能根據以下脈絡回答問題。
如果脈絡裡沒有答案，請回答「我不知道」。

<context>
[chunk 1]
[chunk 2]
[chunk 3]
</context>

問題：{user_query}
```

措辭的影響比新手想像中大。要求模型「只能根據脈絡」，再給它一條「我不知道」的後路，亂編答案的情況會明顯減少。Anthropic 的[長脈絡提示建議](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/long-context-tips)也建議把問題放在脈絡**之後**。

## 值得認識的進階技巧

### Contextual Retrieval

Anthropic 在 2024 年 9 月發表的 [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)，是我這幾年見過對 RAG 幫助最大的改進。嵌入每個 chunk 之前，先讓模型寫 50 至 100 個 token 的說明，交代這塊 chunk 在文件中的位置和背景，再連同 chunk 一起存起來。Anthropic 的數字是，嵌入和 BM25 都加上說明後，檢索失敗減少 49%，再加重排就減少 67%。做法簡單，我會預設開啟。

### HyDE（假設文件嵌入）

[Gao 等人（2022）](https://arxiv.org/abs/2212.10496) 提出：不要直接嵌入使用者的問題，而是讓 LLM 先「幻想」一個可能的答案，再把這個答案拿去嵌入與搜尋。聽起來反直覺，但對措辭與原文差距很大的查詢效果意外地好。

### 查詢分解（Query decomposition）

面對複雜問題（「退款政策在 Q1 到 Q3 之間改了什麼？哪一條規則造成最多客訴？」），把問題拆成子問題、分別檢索、再整合。LangChain 的 [MultiQueryRetriever](https://python.langchain.com/docs/how_to/MultiQueryRetriever/) 和 LlamaIndex 的 [SubQuestionQueryEngine](https://docs.llamaindex.ai/en/stable/examples/query_engine/sub_question_query_engine/) 都有現成實作。

### Agentic RAG

較新的做法是讓模型自己決定何時搜尋、怎樣搜尋。檢索變成模型可以呼叫的工具，[Claude 的 tool use](https://docs.anthropic.com/en/docs/build-with-claude/tool-use) 和 [OpenAI function calling](https://platform.openai.com/docs/guides/function-calling) 都支援。回答會慢一點，但要連續搜尋幾次才答得到的問題，答案會好很多。

## 評估：大家都跳過的部分

實際上線的 RAG 系統，大多從來沒有好好測試過，所以會在沒人察覺下愈變愈差。至少要看三個指標。

1. **脈絡相關性。** 檢索回來的 chunk 真的和查詢有關嗎？
2. **忠實度（Faithfulness）。** 答案是否只用了脈絡裏的內容，沒有自己編？
3. **答案正確性。** 最終答案對不對？這一項需要預先知道正確答案。

[Ragas](https://github.com/explodinggradients/ragas) 和 [TruLens](https://www.trulens.org/) 都用另一個模型當評判（LLM-as-judge）來計這些指標。準備一組標註好的測試題，即使只有 50 對問題和正確答案，也足以抓出明顯的退步。每次更換 chunker、嵌入模型或 prompt，都重跑一次。

## 常見陷阱

RAG 原型交到真實用戶手上之後，我最常見到這幾種失敗。

- **塞太多脈絡。** 3 至 5 個好的 chunk 勝過 20 個雜訊。長脈絡模型吞得下更多，但準確率依然會下降（見 [Lost in the Middle](https://arxiv.org/abs/2307.03172)）。
- **切片不重疊。** 跨越切點的內容會漏掉，加 10% 至 20% 的重疊就能解決。
- **索引建好就不理。** 文件會變，索引要定期重建，不要等出事才做。
- **忽略 metadata。** 先用 `doc_type`、`date`、`author`、`version` 過濾，再做向量搜尋，準確率提高又不用多花錢。
- **沒有 fallback。** 檢索找不到東西時，LLM 會很樂意自己編。要讓它明確回答「我不知道」。
- **嫌麻煩就不做評估。** 確實麻煩，但一定要做。

## 值得投入時間的免費學習資源

報讀付費課程或採用框架之前，先看看下面的免費資源。它們足以把你從「聽過 embeddings」帶到自己搭建和除錯 RAG 系統。次序大致是我自己會走的路線。

### 從基礎開始

- **[Andrej Karpathy, Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html)**。九段長影片，用 PyTorch 從零寫出 GPT。不明白 transformer 和 embedding **為什麼**有效，RAG 的種種建議聽起來就像民間傳說。這套免費課程正好補上，也是我看過最好的 ML 教材。由 `micrograd` 開始，依次看 `makemore` → `nanoGPT` → `GPT-2` → `Let's reproduce GPT-2` → [`Deep Dive into LLMs like ChatGPT`](https://www.youtube.com/watch?v=7xTGNNLPyMI)（他在 2025 年初推出的約 3.5 小時入門）。
- **[Karpathy, Let's build the GPT Tokenizer](https://www.youtube.com/watch?v=zduSFxRajkE)**。兩小時的獨立影片，看完就會明白 tokenisation 和 BPE。很多古怪的 embedding bug，追查下去其實是 tokenisation 的問題。
- **[Karpathy, nanoGPT](https://github.com/karpathy/nanoGPT)**。約 300 行的極簡 GPT，手提電腦就能從頭訓練。看完之後，LLM 不再像魔法。
- **[Karpathy, llm.c](https://github.com/karpathy/llm.c)**。同一件事用純 C/CUDA 再寫一次，給想看清每一個 byte 的人。

### 再進到嵌入與檢索

- **[Cohere LLM University：Embeddings & Semantic Search](https://cohere.com/llmu)**。免費、結構清楚、大量程式碼。雖然掛着廠商名字，概念可以套用到任何技術棧。
- **[Hugging Face NLP Course，嵌入章節](https://huggingface.co/learn/nlp-course/)**。免費、實用，以 sentence-transformers 為基礎。
- **[Sebastian Raschka, Build a Large Language Model (From Scratch) 免費 GitHub repo](https://github.com/rasbt/LLMs-from-scratch)**。他著作的配套程式碼，嵌入與 attention 兩章特別值得一讀。
- **[Pinecone Learning Center](https://www.pinecone.io/learn/)**。講向量搜尋、混合檢索和 RAG 上線實務，是我知道最實用的一批文章。雖然由廠商出版，內容沒有推銷自家產品。
- **[Vespa RAG 網誌系列](https://blog.vespa.ai/)**。我看過講大規模檢索最深入的文章，尤其是混合搜尋和 ColBERT 那幾篇。

### 一直開着的參考網頁

- **[MTEB 排行榜](https://huggingface.co/spaces/mteb/leaderboard)**。選嵌入模型前一定要看。
- **[sentence-transformers 官方文件](https://www.sbert.net/)**。上面所有開源模型都靠這個 Python library 來跑。
- **[LlamaIndex 官方文件](https://docs.llamaindex.ai/)**。對上線實務最有主見的 RAG 框架。
- **[RAGatouille](https://github.com/AnswerDotAI/RAGatouille)**。跑 ColBERT 式 late-interaction 檢索最簡單的方法，對難題效果很好。

如果只能揀一個，就把 Karpathy 的 [Deep Dive into LLMs](https://www.youtube.com/watch?v=7xTGNNLPyMI) 由頭看到尾。它沒有講 RAG，但會讓你明白這類模型怎樣運作，之後你就能推斷一條檢索流程**為什麼**會這樣表現。

## 延伸閱讀

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401)，原始論文
- [Anthropic, Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)，幾年來 RAG 最大的實務進展
- [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172)，為什麼「直接用更長的 context」不是解法
- [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832)，late interaction，至今仍是難題上最強的檢索器之一
- [Text Embeddings by Weakly-Supervised Contrastive Pre-training (E5)](https://arxiv.org/abs/2212.03533)，多數現代開源嵌入模型背後的論文
- [Matryoshka Representation Learning](https://arxiv.org/abs/2205.13147)，不用重訓就能截短向量的關鍵技巧

</div>
