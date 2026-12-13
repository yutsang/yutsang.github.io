---
layout: insight
title: "MarkItDown, MinerU, PaddleOCR, or Docling? Choosing a Document-Parsing Stack in 2026"
date: 2026-07-06
tags: [AI, Tutorial, Engineering]
permalink: /insights/ocr-tools-comparison/
thumbnail: database
excerpt: "A comparison of MarkItDown, PaddleOCR, MinerU, and Docling, focusing on their output, failure cases, and the workloads each tool suits."
---

## Why "OCR" doesn't mean what it used to

Ten years ago, OCR meant one thing: pixels in, characters out. Tesseract read a scanned page and gave you a text file, and you were happy if the word error rate stayed in the single digits.

By 2026 the job has changed. The extracted text usually goes to an LLM pipeline instead of a person: RAG indexing, agent tool calls, fine-tuning data, key-information extraction. That raises the bar. The model needs the **structure** as well as the characters. Headings must still be headings and tables still tables. Formulas should come out as LaTeX instead of Unicode soup, multi-column pages should be read in the right order, and running headers and footers should be stripped so they don't end up in every chunk.

"PDF to Markdown" has become a product category of its own, and four open-source names come up again and again: **MarkItDown** (Microsoft), **PaddleOCR** (Baidu), **MinerU** (OpenDataLab / Shanghai AI Lab) and **Docling** (IBM Research). People compare them as if they were interchangeable. They sit at three different layers of the stack, and the busiest layer has two quite different answers to the same problem.

The short version first:

- **MarkItDown** is a *format converter*. It reads the digital structure a file already has and re-serializes it as Markdown. It does almost no OCR of its own.
- **PaddleOCR** is an *OCR engine and toolkit*. It's the layer that actually turns pixels into text, plus an optional document-parsing pipeline on top.
- **MinerU** is an *end-to-end document-parsing pipeline*. It chains layout detection, OCR, formula and table recognition into one opinionated PDF → Markdown machine.
- **Docling** is *also* an end-to-end pipeline and MinerU's most direct rival. It gives up some of MinerU's table and formula accuracy, and in return has an MIT license instead of AGPL-3.0, runs well on CPU, and accepts more input formats than any of the others.

## MarkItDown: the format converter

[MarkItDown](https://github.com/microsoft/markitdown) is a small Python library with a simple promise. Feed it almost anything (DOCX, PPTX, XLSX, PDF, HTML, CSV, JSON, EPUB, images, even audio) and it returns Markdown meant for an LLM to read, without trying to reproduce the layout pixel for pixel.

```python
# pip install "markitdown[all]"
from markitdown import MarkItDown

md = MarkItDown()
result = md.convert("quarterly_report.docx")
print(result.text_content)
```

That is the whole API, and for files created digitally it works very well. A DOCX keeps its heading hierarchy, an XLSX becomes readable tables, a PPTX becomes one section per slide. It is fast, runs anywhere Python runs, is MIT-licensed, and ships an MCP server (`markitdown-mcp`) that agents can call directly.

The catch is the word *digitally*. For PDFs, MarkItDown extracts the **existing text layer**. Give it a scanned contract, a PDF that is really photographs of paper, and you get little or nothing back, because there is no text layer to extract. It also throws away most positional information, so complex multi-column PDFs can come out in a shuffled reading order, and PDF tables usually turn into flat text.

There are two ways around this. You can plug in an LLM client so images get AI-written captions, or point it at **Azure Document Intelligence** for real OCR. Either way the heavy work has moved to a paid cloud service, and MarkItDown is back to being a thin, well-designed converter.

**Use it when** your inputs are Office documents, HTML, or clean digital PDFs, and you want one dependency-light front door for an LLM pipeline.

**Don't use it** as your only tool when scans, photos, or complex PDF layouts are in the mix.

## PaddleOCR: the engine room

[PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) sits at the other end: Baidu's industrial OCR toolkit, built on the PaddlePaddle framework and licensed under Apache-2.0. It is probably the most widely deployed open-source OCR engine in production.

The 3.0 release (mid-2025) improved both of its layers:

- **PP-OCRv5**: the core detection and recognition models. One model now covers Simplified Chinese, Traditional Chinese, English, Japanese and handwriting. Mobile-sized variants run comfortably on CPU, server variants aim for accuracy, and further models cover dozens of other languages.
- **PP-StructureV3**: a document-parsing pipeline on top of the engine, covering layout analysis, tables, formulas, charts and the text on seals and stamps, with Markdown and JSON export.
- **PP-ChatOCRv4**: key-information extraction that pairs the OCR output with an LLM.

Raw OCR is a few lines:

```python
# pip install paddlepaddle paddleocr
from paddleocr import PaddleOCR

ocr = PaddleOCR(lang="ch")          # detection + recognition
result = ocr.predict("scanned_invoice.png")
```

And the document-parsing pipeline is equally direct:

```python
from paddleocr import PPStructureV3

pipeline = PPStructureV3()
for res in pipeline.predict("annual_report.pdf"):
    res.save_to_markdown("out/")
```

PaddleOCR's strengths are engineering strengths. It runs on CPU when it must and GPU when it can. It has serving, C++ and on-device deployment paths, its models are small enough to embed in a product, and the Apache-2.0 license lets you ship it inside commercial software without involving lawyers. For Chinese documents, especially mixed Traditional and Simplified text or handwriting, it is the open-source recognizer I would try first.

The cost is assembly. PaddleOCR gives you superb components and a capable pipeline, but *you* own the system: choosing models, pinning versions (the 2.x → 3.x API change broke plenty of scripts), pre-processing and post-processing. Think of it as a toolkit with batteries included.

**Use it when** you're building OCR *into* something such as a product, a service or an internal platform, and you need control, a permissive license, strong CJK recognition or edge deployment.

**Don't use it** if you just want to drop a folder of PDFs into a tool and get beautiful Markdown out with zero decisions.

## MinerU: the document-parsing pipeline

[MinerU](https://github.com/opendatalab/MinerU) came out of a specific problem. Teams at Shanghai AI Lab needed to turn millions of messy real-world PDFs, such as academic papers, textbooks and reports, into clean training data for LLMs. MinerU is the tool they built for it, released as open source.

It is a *pipeline* through and through. In the classic mode, a document passes through layout detection (DocLayout-YOLO), OCR (PaddleOCR's models, so MinerU literally runs PaddleOCR inside), formula recognition (UniMERNet-family models producing LaTeX) and table recognition (producing HTML). The pieces are then stitched back together in reading order, with headers, footers and page numbers removed. Since version 2.x there is also a **VLM backend**, a compact vision-language model that reads the whole page at once. On document-parsing benchmarks such as OmniDocBench it has matched or beaten general-purpose VLMs many times its size.

Usage is deliberately boring:

```bash
# pip install "mineru[core]"
mineru -p paper.pdf -o out/
```

Out comes Markdown with LaTeX formulas, HTML tables, extracted images in a folder, plus structured JSON if you want to build on top of it.

On the hardest inputs, say a two-column scanned paper with display equations, footnotes and floating figures, MinerU gives the best output of the four by a clear margin. The reading order is right, the formulas are real LaTeX and the tables survive.

The trade-offs are real too. First, **weight**: the first run downloads several models, and although CPU inference works, you want a GPU for any volume. Second, **scope**: it handles PDFs and images and nothing else. Third, and most often overlooked, the **license**: MinerU is **AGPL-3.0**. If you embed it in a service you offer to others, you may have to open your own source code. For a batch tool that prepares data this is usually fine. For a commercial SaaS, talk to your lawyers first.

**Use it when** quality of PDF → Markdown is the point: RAG over technical documents, building corpora, digitizing papers and reports.

**Don't use it** as a lightweight library inside a proprietary product, or for Office-format documents it was never designed for.

## Docling: the other pipeline

[Docling](https://github.com/docling-project/docling) comes from IBM Research and is hosted by the LF AI & Data Foundation. It works at the same layer as MinerU, as a full document-parsing pipeline. The difference lies in what it optimizes for.

```python
# pip install docling
from docling.document_converter import DocumentConverter

converter = DocumentConverter()
result = converter.convert("annual_report.pdf")
print(result.document.export_to_markdown())
```

Three things set it apart from MinerU. The **license** is MIT, so there is no AGPL question for your legal team. The **range of formats** is wider than any of the other three, MarkItDown included: PDF, DOCX, PPTX, XLSX, HTML, EPUB, email, audio, video, even XBRL. And on **hardware**, it runs on CPU alone by default, with an optional `--pipeline vlm` mode that uses IBM's own compact Granite-Docling-258M vision-language model for harder pages.

Underneath, it does real document understanding: layout, reading order, table structure, formulas, code blocks, even turning charts into tables. It ships integrations for LangChain, LlamaIndex, Haystack and CrewAI, an MCP server and a hosted API mode (`docling-serve`). Of the four, it comes most ready for agents.

The catch is where you would expect for a tool built for breadth. On the hardest documents, dense multi-column scans and complex nested tables, the comparisons published so far put MinerU ahead on table and formula accuracy. Docling reliably *detects* a table, but the rows and cells inside come out intact less consistently than with MinerU's dedicated table model. Docling also has fewer published benchmark results. MinerU reports its scores on the OmniDocBench leaderboard, and Docling is not in the headline rankings there, so you will have to test it on your own documents.

**Use it when** license cleanliness matters, your inputs span many formats, you want CPU-only operation, or you're building directly on LangChain / LlamaIndex / Haystack.

**Don't use it** when you need every last point of table or formula accuracy from the hardest scanned PDFs. MinerU still does that better.

## Side by side

| | **MarkItDown** | **PaddleOCR** | **MinerU** | **Docling** |
|---|---|---|---|---|
| What it really is | Format converter | OCR engine + toolkit | PDF-parsing pipeline | PDF-parsing pipeline |
| Made by | Microsoft | Baidu | OpenDataLab (Shanghai AI Lab) | IBM Research |
| Real OCR (scans) | ✗ (needs Azure DI plug-in) | ✓ core competency | ✓ (via PaddleOCR / VLM) | ✓ (own VLM: Granite-Docling-258M) |
| Input formats | Office, PDF, HTML, images, audio, EPUB… | Images, PDF | PDF, images | Broadest: PDF, Office, HTML, EPUB, email, audio, video, XBRL |
| Tables | Good from Office; poor from PDF | ✓ PP-StructureV3 | ✓ HTML in Markdown, strongest fidelity | ✓ detected, structure less consistent on hard cases |
| Formulas → LaTeX | ✗ | ✓ (formula module) | ✓ best of the four | ✓ |
| Reading order on complex layouts | Weak for PDF | ✓ | ✓ strongest | ✓ good, not MinerU-best |
| Chinese / CJK | Pass-through only | Excellent (incl. Traditional, handwriting) | Very good (inherits PaddleOCR) | Not CJK-specialized |
| Hardware | Any laptop | CPU OK, GPU faster | GPU strongly recommended | CPU by default, GPU optional (VLM mode) |
| License | MIT | Apache-2.0 | **AGPL-3.0** | MIT |
| RAG framework integrations | ✗ | ✗ | Partial (JSON output) | ✓ LangChain, LlamaIndex, Haystack, CrewAI, MCP |
| Feels like | A utility | A toolkit | A product | A platform |

## How I'd actually choose

In practice these tools complement each other:

1. **Mostly Office docs and clean digital PDFs, feeding an LLM?** MarkItDown alone. One `pip install`, done. Route the occasional scan to something else.
2. **Technical PDFs, scans, papers, anything with tables and math, and license isn't a constraint?** MinerU for the batch conversion. Accept the GPU and model downloads; the output quality pays for them.
3. **Same hard documents, but you need a permissive license, CPU-only deployment, or inputs that go well beyond PDF?** Docling. You trade a slice of MinerU's peak table/formula accuracy for MIT licensing, the widest format coverage of the four, and native RAG-framework integrations.
4. **Building OCR into a product, or shipping to customers?** PaddleOCR. Apache-2.0, deployable from server to edge, and PP-StructureV3 gets you surprisingly close to MinerU-grade parsing without the AGPL question.
5. **A general-purpose ingestion service?** Use MarkItDown as the front door for everything digital-native, and route PDFs/scans to MinerU or Docling (whichever license and accuracy trade-off fits) or PP-StructureV3 (commercial products). This two-tier setup, a cheap converter first and a heavy parser only when needed, is where most production RAG pipelines end up anyway.

One closing caveat: whichever you pick, **evaluate on your own documents**. Every benchmark in this space is dominated by academic papers and clean reports; your invoices, forms, and 1990s fax-quality scans are a different distribution. Twenty representative files and an afternoon of eyeballing the Markdown will tell you more than any leaderboard.

