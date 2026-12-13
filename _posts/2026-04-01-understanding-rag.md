---
layout: insight
title: "Understanding RAG: Retrieval-Augmented Generation"
date: 2026-04-01
updated: 2026-12-13
tags: [Tutorial, AI]
permalink: /insights/understanding-rag/
thumbnail: https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=1600&q=90&auto=format&fit=crop
hero_image: https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=2000&q=90&auto=format&fit=crop
excerpt: "How retrieval-augmented generation works, why it usually beats fine-tuning for questions about your own documents, and how to build and test a pipeline that holds up in real use."
---

## Why RAG exists

Ask a chatbot about a document your team wrote last week and it will guess, confidently. Ask about a library version released after its training cut-off and you get code that looks right and calls functions that don't exist. Language models write fluently, but they only know what was in their training data.

Retrieval-augmented generation (RAG), introduced by [Lewis et al. (2020)](https://arxiv.org/abs/2005.11401), is the usual fix. When a question comes in, the system searches a separate store of documents, pulls out the most relevant passages and puts them into the prompt. The model then answers by reading instead of remembering.

That one change has several useful effects. You can update what the system knows in seconds by re-indexing a document, with no retraining. Answers can cite sources, because you know exactly which chunks went to the model. Smaller models become competitive: a 7B model with good retrieval often beats a 70B model answering from memory. And private documents stay in your own database instead of being trained into model weights, where they could leak.

Most company LLM projects I have come across since 2023 are built on RAG: customer support, legal research, internal wikis, medical Q&A, code help over private repositories. When the answer depends on specific documents, retrieval is usually cheaper than fine-tuning and much easier to keep current.

## The pipeline, end to end

<figure class="post-figure"><img src="/images/posts/rag-pipeline.svg" alt="Four-stage RAG pipeline: documents are chunked and embedded into an index once; each question is embedded, matched against the index, and the best passages go to the model." loading="lazy"><figcaption>The pipeline in two rows. The top row runs once per document set; the bottom row runs for every question.</figcaption></figure>

A RAG system in real use has more parts than the usual "vector database plus LLM" diagram shows. There are four stages.

### 1. Ingestion

You start with raw documents such as PDFs, web pages, Slack exports, Notion pages and Markdown files. Each one has to be parsed into plain text (with tools such as [Unstructured](https://unstructured.io/), [Apache Tika](https://tika.apache.org/), [pdfplumber](https://github.com/jsvine/pdfplumber) or [Docling](https://github.com/docling-project/docling)), cleaned of boilerplate such as navigation and repeated headers, and chunked into passages small enough for the embedding model and focused enough that each is about one thing.

Chunking is where most RAG systems lose quality without anyone noticing. The default is a fixed 512-token window that cuts sentences in half. Splitting on headings, on meaning (semantic chunking) or around single sentences (sentence-window retrieval) usually finds the right passage more often. [LlamaIndex's chunking guide](https://docs.llamaindex.ai/en/stable/optimizing/basic_strategies/basic_strategies/) is a good place to start.

### 2. Embedding and indexing

An embedding model turns each chunk into a fixed-length list of numbers (a vector), usually between 384 and 3,072 of them. This is probably the most important choice in the pipeline, and most people make it by copying whatever their tutorial used. These were the main options at the time of writing. New models appear every few months, so treat the tables as a starting list and check prices and the leaderboard before you choose.

Hosted embedding APIs:

| Model | Dim | Context | Price (per 1M tokens) | When to pick it |
| --- | --- | --- | --- | --- |
| [OpenAI `text-embedding-3-large`](https://platform.openai.com/docs/guides/embeddings) | 3072 (Matryoshka) | 8,191 | $0.13 | Strong English all-rounder and a safe default |
| [OpenAI `text-embedding-3-small`](https://platform.openai.com/docs/guides/embeddings) | 1536 (Matryoshka) | 8,191 | $0.02 | Most of the quality at a fraction of the cost |
| [Cohere `embed-multilingual-v3`](https://cohere.com/blog/introducing-embed-v3) | 1024 | 512 | $0.10 | Corpora that aren't mostly English |
| [Voyage `voyage-3-large`](https://blog.voyageai.com/2025/01/07/voyage-3-large/) | 1024 (Matryoshka) | 32k | $0.18 | Retrieval quality matters more than cost; long chunks |
| [Voyage `voyage-code-3`](https://blog.voyageai.com/2024/12/04/voyage-code-3/) | 1024 (Matryoshka) | 32k | $0.18 | Source code and technical documentation |
| [Jina `jina-embeddings-v3`](https://jina.ai/news/jina-embeddings-v3-a-frontier-multilingual-embedding-model/) | 1024 | 8,192 | $0.05 | Multilingual at a good price, also available as open weights |

"Matryoshka" means you can cut the vector down, say from 3,072 numbers to 512, and lose only a little quality, which helps when storage is tight.

Open models you can host yourself, all of which run with `pip install sentence-transformers`. With a GPU, or a decent CPU for the smaller ones, they are very good and often beat the paid APIs within a particular field:

| Model | Dim | Context | Size | Notes |
| --- | --- | --- | --- | --- |
| [`BAAI/bge-m3`](https://huggingface.co/BAAI/bge-m3) | 1024 | 8,192 | 2.3 GB | Multilingual (100+ languages), dense, sparse and multi-vector in one model; the usual open default |
| [`BAAI/bge-large-en-v1.5`](https://huggingface.co/BAAI/bge-large-en-v1.5) | 1024 | 512 | 1.3 GB | English, competitive with paid APIs, well proven |
| [`intfloat/e5-mistral-7b-instruct`](https://huggingface.co/intfloat/e5-mistral-7b-instruct) | 4096 | 32k | 14 GB | Instruction-tuned, high MTEB scores, needs a GPU |
| [`nomic-embed-text-v2`](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 768 | 8,192 | 1.3 GB | Mixture of experts, fully open training data, Apache 2.0 |
| [`mixedbread-ai/mxbai-embed-large-v1`](https://huggingface.co/mixedbread-ai/mxbai-embed-large-v1) | 1024 (Matryoshka) | 512 | 1.3 GB | Strong English retrieval, supports binary and int8 quantisation |
| [`sentence-transformers/all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) | 384 | 256 | 90 MB | The classic fast, cheap baseline; runs on a phone, weak on hard queries |
| [`Alibaba-NLP/gte-Qwen2-7B-instruct`](https://huggingface.co/Alibaba-NLP/gte-Qwen2-7B-instruct) | 3584 | 32k | 14 GB | High open MTEB scores, instruction-tuned |
| [`jinaai/jina-embeddings-v3`](https://huggingface.co/jinaai/jina-embeddings-v3) | 1024 | 8,192 | 2.2 GB | Open weights of Jina's v3, multilingual |

For most projects, `bge-m3` is the free model to start with. It handles many languages and long chunks, and one model gives you both dense and sparse retrieval. For English only, on the cheapest setup that still works, `bge-large-en-v1.5` holds up well.

The [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard) is the standard reference, and rankings shift every few months. Look past the top spot: the leading models often have 7B or more parameters and run slowly, and in production the practical choice is usually a 300M to 1.5B model a few places down.

A few things the tutorials tend to skip. Never mix embedding models in one index; changing models means embedding everything again, so plan for that from the start. Quantise the vectors: storing each number as an 8-bit integer costs very little accuracy on most models, and binary quantisation cuts storage 32 times while keeping most of the quality if you re-score the top results with the full vectors ([Mixedbread's post](https://www.mixedbread.com/blog/binary-mrl) explains how). Test on your own data, because MTEB scores average many kinds of task and a model ranked tenth there can come first in your field; a small test set built from real queries is enough. And for code, use a code-specific model. General text embeddings do poorly at code search. [Voyage code-3](https://blog.voyageai.com/2024/12/04/voyage-code-3/) is built for it, and an open model such as [`Alibaba-NLP/gte-large-en-v1.5`](https://huggingface.co/Alibaba-NLP/gte-large-en-v1.5) does much better once fine-tuned on code.

The vectors then go into a vector database. [Pinecone](https://www.pinecone.io/) is fully managed with very low latency, and expensive at scale. [Weaviate](https://weaviate.io/) is open source with strong hybrid search. [Qdrant](https://qdrant.tech/) is open source, written in Rust, fast and good at filtering. [Milvus](https://milvus.io/), maintained by Zilliz, handles billions of vectors. [pgvector](https://github.com/pgvector/pgvector) is a Postgres extension: unexciting, compatible with everything, and usually the right default below about ten million documents.

### 3. Retrieval

At query time:

```python
query = "How do we handle refund requests older than 90 days?"
query_vector = embed(query)
results = index.search(query_vector, top_k=20, filter={"doc_type": "policy"})
```

Two things matter here that most tutorials skim over.

The first is hybrid search. Pure vector search misses exact matches on product names, error codes and SKU numbers. Combining dense retrieval with a keyword method such as BM25, and merging the two rankings with [Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf), reliably beats either on its own. Weaviate, Qdrant and Elasticsearch all support it natively.

The second is reranking. After vector search returns, say, 20 candidates, a cross-encoder reranker such as [Cohere Rerank](https://cohere.com/rerank), the [BGE reranker](https://huggingface.co/BAAI/bge-reranker-large) or [Voyage rerank-2](https://docs.voyageai.com/docs/reranker) scores each pair of query and chunk directly, and only the top three to five go to the LLM. Of all the single changes you can make, this one usually helps the final answers most, and it is worth the extra latency.

### 4. Generation

The retrieved chunks are stitched into a prompt like this:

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

The wording matters more than beginners expect. Telling the model to use only the context, and giving it an explicit "I don't know" way out, cuts down on made-up answers. Anthropic's [long-context guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#long-context-prompting) also suggests putting the question after the context.

## Techniques beyond the basic pipeline

Anthropic's [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) (September 2024) is the biggest practical improvement to RAG I have seen in years. Before each chunk is embedded, a model writes 50 to 100 tokens on where the chunk sits in the document, and that note is stored with the chunk. Anthropic reports 49% fewer failed retrievals when the note is added to both the embeddings and BM25, and 67% fewer with reranking on top. It is cheap and easy to add, so I would switch it on by default.

HyDE, from [Gao et al. (2022)](https://arxiv.org/abs/2212.10496), turns the search around. Instead of embedding the user's question, you ask the model to write a plausible answer, embed that, and search with it. It sounds backwards, but it works well when users phrase questions very differently from the way the documents are written.

Query decomposition helps with compound questions such as "What changed in our refund policy between Q1 and Q3, and which rule caused the most tickets?" The system splits the question into sub-questions, retrieves for each and combines the results. LangChain's [MultiQueryRetriever](https://python.langchain.com/docs/how_to/MultiQueryRetriever/) and LlamaIndex's [SubQuestionQueryEngine](https://docs.llamaindex.ai/en/stable/examples/query_engine/sub_question_query_engine/) both do this.

Agentic RAG lets the model decide when and how to search. Retrieval becomes a tool the model calls, using [Claude's tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview) or [OpenAI function calling](https://platform.openai.com/docs/guides/function-calling). Answers take longer, but questions that need several searches in a row get much better answers.

## Testing a RAG system

Most RAG systems in production are never properly tested, so they get worse without anyone noticing. You need at least three measures: whether the retrieved chunks are relevant to the query, whether the answer sticks to what is in the context (faithfulness), and whether the final answer is correct, which needs known correct answers to compare against.

[Ragas](https://github.com/explodinggradients/ragas) and [TruLens](https://www.trulens.org/) score these by using a second model as a judge. Run them against a labelled test set; fifty hand-written pairs of question and good answer are enough to catch big regressions. Re-run the tests whenever you change the chunker, the embedding model or the prompt. It takes effort to set up, and skipping it is how quality quietly slips.

## Common failures

These are the problems I see most often once a RAG prototype meets real users.

- Too much context. Three to five good chunks beat twenty noisy ones. Long-context models accept more, but accuracy still drops (see [Lost in the Middle](https://arxiv.org/abs/2307.03172)).
- No chunk overlap. A fact that straddles two chunks gets lost; an overlap of 10 to 20% fixes it.
- A static index. Documents change, so rebuild the index on a schedule instead of waiting for something to break.
- Ignoring metadata. Filtering by `doc_type`, `date`, `author` or `version` before the vector search improves accuracy at no cost.
- No fallback. If retrieval finds nothing, the model will happily make something up unless you tell it to say "I don't know".

## Learning the basics

If embeddings and attention still feel like magic, RAG advice will feel like folklore. These free resources fix that:

- [Andrej Karpathy, Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html), video lectures that build a GPT from scratch in PyTorch
- [Karpathy, Deep Dive into LLMs like ChatGPT](https://www.youtube.com/watch?v=7xTGNNLPyMI), a three-and-a-half-hour introduction to how these models work
- [Sebastian Raschka, LLMs from scratch](https://github.com/rasbt/LLMs-from-scratch), the companion code to his book, with good chapters on embeddings and attention
- [Pinecone Learning Center](https://www.pinecone.io/learn/), practical articles on vector search, hybrid retrieval and RAG in production
- [sentence-transformers documentation](https://www.sbert.net/), the library behind most of the open embedding models above

## Further reading

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), the original paper
- [Anthropic, Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)
- [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172), on why a longer context window isn't a fix by itself
- [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832), late interaction, still one of the strongest retrievers on hard queries
- [Text Embeddings by Weakly-Supervised Contrastive Pre-training (E5)](https://arxiv.org/abs/2212.03533), the paper behind many modern open embedding models
- [Matryoshka Representation Learning](https://arxiv.org/abs/2205.13147), the technique that lets you truncate vectors without retraining
