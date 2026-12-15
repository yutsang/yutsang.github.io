---
layout: insight
title: "Understanding RAG: Retrieval-Augmented Generation"
date: 2026-04-01
updated: 2026-12-15
tags: [Tutorial, AI]
permalink: /insights/understanding-rag/
hero_image: https://ytsang.com/images/og/understanding-rag.png
excerpt: "How retrieval-augmented generation works, why it usually beats fine-tuning for questions about your own documents, and how to build and test a pipeline that holds up in real use."
---

## Why RAG exists

Ask a chatbot about a document your team wrote last week and it will guess, confidently. Ask about a library version released after its training cut-off and you get code that looks right and calls functions that don't exist. Language models write fluently, but they only know what was in their training data.

Retrieval-augmented generation (RAG), introduced by [Lewis et al. (2020)](https://arxiv.org/abs/2005.11401), is the usual fix. When a question comes in, the system searches a separate store of documents, pulls out the most relevant passages and puts them into the prompt. The model then answers by reading instead of remembering.

That one change has several useful effects. You can update what the system knows in seconds by re-indexing a document, with no retraining. Answers can cite sources, because you know exactly which chunks went to the model. And private documents stay in your own database instead of being trained into model weights, where they could leak. They are still sent as text to whatever embeds, reranks and generates: with hosted APIs, a vendor receives your document text at each of those steps, and only self-hosted models keep it on your own machines.

RAG is the usual starting point for customer support, legal research, internal wikis, medical Q&A and code help over private repositories. When the answer depends on specific documents, retrieval is usually cheaper than fine-tuning and much easier to keep current.

## The pipeline, end to end

<figure class="post-figure"><img decoding="async" width="830" height="200" src="/images/posts/rag-pipeline.svg" alt="The four stages of a RAG system: 1 ingestion, 2 embedding and indexing, 3 retrieval, 4 generation. Stages 1 and 2 run once per document set; stages 3 and 4 run for every question." loading="lazy"><figcaption>A simplified picture. Real systems add steps such as query rewriting and reranking, covered under Techniques.</figcaption></figure>

A RAG system in real use has more parts than the usual "vector database plus LLM" diagram shows. There are four stages.

### 1. Ingestion

You start with raw documents such as PDFs, web pages, Slack exports, Notion pages and Markdown files. Each one has to be parsed into plain text (with tools such as [Unstructured](https://unstructured.io/), [Apache Tika](https://tika.apache.org/), [pdfplumber](https://github.com/jsvine/pdfplumber) or [Docling](https://github.com/docling-project/docling)), cleaned of boilerplate such as navigation and repeated headers, and chunked into passages small enough for the embedding model and focused enough that each is about one thing.

Chunking is a common place for a RAG system to lose quality without anyone noticing. The default is a fixed 512-token window that cuts sentences in half. Splitting on headings, on meaning (semantic chunking) or around single sentences (sentence-window retrieval) usually finds the right passage more often. [LlamaIndex's chunking guide](https://docs.llamaindex.ai/en/stable/optimizing/basic_strategies/basic_strategies/) is a good place to start.

### 2. Embedding and indexing

An embedding model turns each chunk into a fixed-length list of numbers (a vector), usually between 384 and 3,072 of them for the models in this section. The small open models sit at the low end and the largest hosted ones at the high end. The two 7-billion-parameter open models further down go higher, at 4,096 and 3,584. This is probably the most important choice in the pipeline, and most people make it by copying whatever their tutorial used. These were the main options when this post was first written, in April 2026. New models appear every few months, so treat the list as a starting point and check prices and the leaderboard before you choose.

Hosted embedding APIs:

<table>
<caption>Embedding models: dimensions, context length and price per million tokens, April 2026, not rechecked</caption>
<thead><tr>
<th scope="col">Model</th>
<th scope="col">Dimensions</th>
<th scope="col">Context length (tokens)</th>
<th scope="col">Price per million tokens (April 2026, not rechecked)</th>
<th scope="col">When to pick it</th>
</tr></thead>
<tbody>
<tr>
<th scope="row"><a href="https://platform.openai.com/docs/guides/embeddings">OpenAI <code>text-embedding-3-large</code></a></th>
<td>3,072 (Matryoshka)</td>
<td>8,191</td>
<td>$0.13</td>
<td>Strong English all-rounder and a safe default</td>
</tr>
<tr>
<th scope="row"><a href="https://platform.openai.com/docs/guides/embeddings">OpenAI <code>text-embedding-3-small</code></a></th>
<td>1,536 (Matryoshka)</td>
<td>8,191</td>
<td>$0.02</td>
<td>Most of the quality at a fraction of the cost</td>
</tr>
<tr>
<th scope="row"><a href="https://cohere.com/blog/introducing-embed-v3">Cohere <code>embed-multilingual-v3</code></a></th>
<td>1,024</td>
<td>512</td>
<td>$0.10</td>
<td>Corpora that aren't mostly English</td>
</tr>
<tr>
<th scope="row"><a href="https://blog.voyageai.com/2025/01/07/voyage-3-large/">Voyage <code>voyage-3-large</code></a></th>
<td>1,024 (Matryoshka)</td>
<td>32,000</td>
<td>$0.18</td>
<td>Retrieval quality matters more than cost; long chunks</td>
</tr>
<tr>
<th scope="row"><a href="https://blog.voyageai.com/2024/12/04/voyage-code-3/">Voyage <code>voyage-code-3</code></a></th>
<td>1,024 (Matryoshka)</td>
<td>32,000</td>
<td>$0.18</td>
<td>Source code and technical documentation</td>
</tr>
<tr>
<th scope="row"><a href="https://jina.ai/news/jina-embeddings-v3-a-frontier-multilingual-embedding-model/">Jina <code>jina-embeddings-v3</code></a></th>
<td>1,024</td>
<td>8,192</td>
<td>$0.05</td>
<td>Multilingual at a good price, also available as open weights</td>
</tr>
</tbody></table>

"Matryoshka" means you can cut the vector down, say from 3,072 numbers to 512, and lose only a little quality, which helps when storage is tight.

Open models you can host yourself all run with `pip install sentence-transformers`. [`BAAI/bge-m3`](https://huggingface.co/BAAI/bge-m3) (1,024 dimensions, 8,192-token context, 2.3 GB) is multilingual across 100+ languages and gives dense, sparse and multi-vector retrieval in one model, which makes it the usual open default. [`BAAI/bge-large-en-v1.5`](https://huggingface.co/BAAI/bge-large-en-v1.5) (1,024 dimensions, 512-token context, 1.3 GB) is English only and well proven. [`nomic-embed-text-v2`](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) (768 dimensions, 8,192-token context, 1.3 GB) is a mixture-of-experts model with fully open training data under Apache 2.0. [`mixedbread-ai/mxbai-embed-large-v1`](https://huggingface.co/mixedbread-ai/mxbai-embed-large-v1) (1,024 dimensions, 512-token context, 1.3 GB) is strong on English and supports binary and int8 quantisation. [`jinaai/jina-embeddings-v3`](https://huggingface.co/jinaai/jina-embeddings-v3) (1,024 dimensions, 8,192-token context, 2.2 GB) is the open-weights release of Jina's multilingual v3. [`sentence-transformers/all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) (384 dimensions, 256-token context, 90 MB) is the classic fast baseline: it runs on a phone and is weak on hard queries. The two 7B models, [`intfloat/e5-mistral-7b-instruct`](https://huggingface.co/intfloat/e5-mistral-7b-instruct) (4,096 dimensions, 32,000-token context, 14 GB) and [`Alibaba-NLP/gte-Qwen2-7B-instruct`](https://huggingface.co/Alibaba-NLP/gte-Qwen2-7B-instruct) (3,584 dimensions, 32,000-token context, 14 GB), score highly on MTEB but need a GPU.

For most projects, `bge-m3` is the free model to start with. It handles many languages and long chunks, and one model gives you both dense and sparse retrieval. For English only, on the cheapest setup that still works, `bge-large-en-v1.5` holds up well.

The [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard) is the standard reference, and rankings shift every few months. Look past the top spot: the leading models often have 7B or more parameters and run slowly.

A few things the tutorials tend to skip. Never mix embedding models in one index; changing models means embedding everything again, so plan for that from the start. Quantise the vectors: storing each number as an 8-bit integer costs very little accuracy on most models, and binary quantisation cuts storage 32 times while keeping most of the quality if you re-score the top results with the full vectors ([Mixedbread's post](https://www.mixedbread.com/blog/binary-mrl) explains how). Test on your own data, because MTEB scores average many kinds of task and a model ranked tenth there can come first in your field; a small test set built from real queries is enough. And for code, use a code-specific model. General text embeddings do poorly at code search. [Voyage code-3](https://blog.voyageai.com/2024/12/04/voyage-code-3/) is built for it, and an open model such as [`Alibaba-NLP/gte-large-en-v1.5`](https://huggingface.co/Alibaba-NLP/gte-large-en-v1.5) does much better once fine-tuned on code.

The vectors then go into a vector database. [Pinecone](https://www.pinecone.io/) is fully managed with very low latency, and expensive at scale. [Weaviate](https://weaviate.io/) is open source with strong hybrid search. [Qdrant](https://qdrant.tech/) is open source, written in Rust, fast and good at filtering. [Milvus](https://milvus.io/), maintained by Zilliz, handles billions of vectors. [pgvector](https://github.com/pgvector/pgvector) is a Postgres extension: unexciting, compatible with everything, and usually the right default below about ten million documents.

### 3. Retrieval

At query time:

```python
# Pseudocode: embed() and index stand in for your embedding model and vector store.
query = "How do we handle refund requests older than 90 days?"
query_vector = embed(query)
results = index.search(query_vector, top_k=20, filter={"doc_type": "policy"})
```

Two things matter here that most tutorials skim over.

The first is hybrid search. Pure vector search misses exact matches on product names, error codes and SKU numbers. Combining dense retrieval with a keyword method such as BM25, and merging the two rankings with [Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf), usually beats either on its own. Weaviate, Qdrant and Elasticsearch all support it natively. For Chinese text, BM25 needs the text segmented into words first (for example with jieba) or split into character n-grams; split on spaces and every sentence becomes a single term that no query will match.

The second is reranking. After vector search returns, say, 20 candidates, a cross-encoder reranker such as [Cohere Rerank](https://cohere.com/rerank), the [BGE reranker](https://huggingface.co/BAAI/bge-reranker-large) or [Voyage rerank-2](https://docs.voyageai.com/docs/reranker) scores each pair of query and chunk directly, and only the top three to five go to the LLM. Anthropic's Contextual Retrieval test found that adding a reranker improved retrieval further, at the cost of extra latency; the figures are in the Techniques section below.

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

Anthropic's [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) (September 2024) adds context to each chunk before it is embedded: a model writes 50 to 100 tokens on where the chunk sits in the document, and that note is stored with the chunk. Anthropic reports that adding the note to both the embeddings and BM25 cut failed retrievals by 49% against standard embedding-based retrieval, and by 67% with reranking on top. It puts the one-time indexing cost at about $1.02 per million document tokens when prompt caching is used.

HyDE, from [Gao et al. (2022)](https://arxiv.org/abs/2212.10496), turns the search around. Instead of embedding the user's question, you ask the model to write a plausible answer, embed that, and search with it. It sounds backwards, but it works well when users phrase questions very differently from the way the documents are written.

Query decomposition helps with compound questions such as "What changed in our refund policy between Q1 and Q3, and which rule caused the most tickets?" The system splits the question into sub-questions, retrieves for each and combines the results. LangChain's [MultiQueryRetriever](https://python.langchain.com/docs/how_to/MultiQueryRetriever/) and LlamaIndex's [SubQuestionQueryEngine](https://docs.llamaindex.ai/en/stable/examples/query_engine/sub_question_query_engine/) both do this.

Agentic RAG lets the model decide when and how to search. Retrieval becomes a tool the model calls, using [Claude's tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview) or [OpenAI function calling](https://platform.openai.com/docs/guides/function-calling). Answers take longer, but questions that need several searches in a row get much better answers.

## Testing a RAG system

Many RAG systems are never properly tested, so they can get worse without anyone noticing. You need at least three measures: whether the retrieved chunks are relevant to the query, whether the answer sticks to what is in the context (faithfulness), and whether the final answer is correct, which needs known correct answers to compare against.

[Ragas](https://github.com/explodinggradients/ragas) and [TruLens](https://www.trulens.org/) score these by using a second model as a judge. Run them against a labelled test set; fifty hand-written pairs of question and good answer are enough to catch big regressions. Re-run the tests whenever you change the chunker, the embedding model or the prompt. It takes effort to set up, and skipping it is how quality quietly slips. Judge scores come from a model too, so they can be wrong in ways that are hard to see, and there is no agreed pass mark. Read the failed cases by hand instead of trusting one number.

## Common failures

These problems show up often once a RAG prototype meets real users.

Too much context is one. Three to five good chunks beat twenty noisy ones, and long-context models accept more but accuracy still drops (see [Lost in the Middle](https://arxiv.org/abs/2307.03172)). Without chunk overlap, a fact that straddles two chunks gets lost; an overlap of 10 to 20% reduces that. A static index goes stale as documents change, so rebuild it on a schedule instead of waiting for something to break.

Ignoring metadata wastes a cheap filter: narrowing by `doc_type`, `date`, `author` or `version` before the vector search costs little. And without a fallback, a model facing empty retrieval results will make something up unless you tell it to say "I don't know".

## Learning the basics

If embeddings and attention still feel like magic, RAG advice will feel like folklore. These free resources fix that:

- [Andrej Karpathy, Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html), video lectures that build a GPT from scratch in PyTorch
- [Karpathy, Deep Dive into LLMs like ChatGPT](https://www.youtube.com/watch?v=7xTGNNLPyMI), a three-and-a-half-hour introduction to how these models work
- [Sebastian Raschka, LLMs from scratch](https://github.com/rasbt/LLMs-from-scratch), the companion code to his book, with good chapters on embeddings and attention
- [Pinecone Learning Center](https://www.pinecone.io/learn/), practical articles on vector search, hybrid retrieval and RAG in production
- [sentence-transformers documentation](https://www.sbert.net/), the library behind most of the open embedding models above

Related posts: [the document-parser comparison](/insights/ocr-tools-comparison/), [the prompt engineering guide](/insights/prompt-engineering-guide/) and [the AI agents overview](/insights/ai-agents-overview/).

## Further reading

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), the original paper
- [Anthropic, Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)
- [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172), on why a longer context window isn't a fix by itself
- [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832), late interaction, still one of the strongest retrievers on hard queries
- [Text Embeddings by Weakly-Supervised Contrastive Pre-training (E5)](https://arxiv.org/abs/2212.03533), the paper behind many modern open embedding models
- [Matryoshka Representation Learning](https://arxiv.org/abs/2205.13147), the technique that lets you truncate vectors without retraining
