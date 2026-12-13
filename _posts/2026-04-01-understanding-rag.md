---
layout: insight
title: "Understanding RAG: Retrieval-Augmented Generation"
date: 2026-04-01
tags: [Tutorial, AI]
permalink: /insights/understanding-rag/
thumbnail: https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=2000&q=90&auto=format&fit=crop
excerpt: "How retrieval-augmented generation works, why it usually beats fine-tuning for questions about your own documents, how to build a pipeline that holds up in real use, and how to test it."
---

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

