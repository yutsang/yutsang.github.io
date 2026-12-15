---
layout: insight
title: "MarkItDown, MinerU, PaddleOCR, or Docling? Choosing a Document-Parsing Stack in 2026"
date: 2026-07-06
updated: 2026-12-15
tags: [AI, Tutorial, Engineering]
permalink: /insights/ocr-tools-comparison/
hero_image: https://ytsang.com/images/og/ocr-tools-comparison.png
thumbnail: database
excerpt: "A comparison of MarkItDown, PaddleOCR, MinerU and Docling: what each one outputs, where it fails, and which workloads it suits."
---

## OCR is not the job any more

Ten years ago OCR meant pixels in, characters out. Tesseract read a scanned page and gave you a text file, and you were happy if the word error rate stayed in single digits.

In 2026 the extracted text usually goes to an LLM pipeline rather than a person: RAG indexing, agent tool calls, fine-tuning data, key-information extraction. That raises the bar. The model needs the structure as well as the characters. Headings should still be headings and tables still tables, formulas should come out as LaTeX rather than Unicode soup, multi-column pages should be read in the right order, and running headers and footers should be stripped so they don't turn up in every chunk.

"PDF to Markdown" has become a category of its own, and four open-source names come up again and again: MarkItDown (Microsoft), PaddleOCR (Baidu), MinerU (OpenDataLab at Shanghai AI Lab) and Docling (IBM Research). People compare them as if they were interchangeable, but they sit at different layers. MarkItDown is a format converter: it reads the digital structure a file already has and writes it out as Markdown, with almost no OCR of its own. PaddleOCR is an OCR engine and toolkit, the layer that actually turns pixels into text, with document-parsing pipelines on top. MinerU and Docling are both end-to-end parsing pipelines that chain layout detection, OCR, and table and formula recognition into one PDF-to-Markdown process, and they make different trade-offs.

## MarkItDown

[MarkItDown](https://github.com/microsoft/markitdown) is a small Python library with a simple promise. Give it almost anything (DOCX, PPTX, XLSX, PDF, HTML, CSV, JSON, EPUB, images, even audio) and it returns Markdown meant for an LLM to read, without trying to reproduce the layout.

```python
# pip install "markitdown[all]"
from markitdown import MarkItDown

md = MarkItDown()
result = md.convert("quarterly_report.docx")
print(result.text_content)
```

That is the whole API, and for files created digitally it works very well. A DOCX keeps its heading hierarchy, an XLSX becomes readable tables, a PPTX becomes one section per slide. It is fast, runs anywhere Python runs, is MIT-licensed, and ships an MCP server (`markitdown-mcp`) that agents can call directly.

The limit is in the word digitally. For PDFs, MarkItDown extracts the existing text layer. A scanned contract, which is really a photograph of paper, gives you little or nothing back because there is no text layer to read. It also discards most positional information, so multi-column PDFs can come out in the wrong reading order and PDF tables usually collapse into flat text. You can plug in an LLM client to caption images, or point it at Azure Document Intelligence for real OCR, but at that point the heavy lifting is happening in a paid cloud service and MarkItDown is just the wrapper.

## PaddleOCR

[PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) is at the other end: Baidu's industrial OCR toolkit, built on PaddlePaddle and licensed under Apache-2.0. It is one of the most widely used open-source OCR engines.

The 3.0 release in May 2025 rebuilt both layers. PP-OCRv5 put Simplified Chinese, Traditional Chinese, English, Japanese and handwriting into one recognition model. PP-StructureV3 added a document-parsing pipeline on top, covering layout, tables, formulas, charts and seal text, with Markdown and JSON export, and PP-ChatOCRv4 pairs OCR output with an LLM for key-information extraction. The 3.x line has kept moving since. PaddleOCR-VL, a 0.9B vision-language model for whole-page parsing, arrived in October 2025, and PP-OCRv6 in June 2026 covers 50 languages with a single model in tiers small enough for edge devices.

Raw OCR takes a few lines:

```python
# pip install paddlepaddle paddleocr
from paddleocr import PaddleOCR

ocr = PaddleOCR(lang="ch")          # detection + recognition
result = ocr.predict("scanned_invoice.png")
```

The document-parsing pipeline is just as short:

```python
from paddleocr import PPStructureV3

pipeline = PPStructureV3()
for res in pipeline.predict("annual_report.pdf"):
    res.save_to_markdown("out/")
```

Its strengths are engineering ones. It runs on CPU when it must and GPU when it can, has serving, C++ and on-device deployment paths, has models small enough to embed in a product, and its licence lets you ship it inside commercial software without a conversation with lawyers. For Chinese documents, especially mixed Traditional and Simplified text or handwriting, it is the open-source recogniser to try first.

What you pay is assembly. PaddleOCR gives you capable components and pipelines, but you own the system: choosing models, pinning versions (the 2.x to 3.x API change broke plenty of scripts), and the pre- and post-processing. If you want to drop a folder of PDFs somewhere and get good Markdown back without making decisions, look at the next two.

## MinerU

[MinerU](https://github.com/opendatalab/MinerU) came out of a specific need. Teams at Shanghai AI Lab had to turn millions of messy real-world PDFs (papers, textbooks, reports) into clean LLM training data, and MinerU is the tool they built and open-sourced.

It has two main ways of working. The pipeline backend runs a page through layout detection, OCR (PaddleOCR's models, so MinerU literally runs PaddleOCR inside), formula recognition into LaTeX and table recognition into HTML, then stitches the result back together in reading order with headers, footers and page numbers removed. Since 2.0 there has also been a VLM backend, a compact vision-language model of around 1B parameters that reads the whole page at once, and on OmniDocBench it has matched or beaten general-purpose VLMs many times its size.

Usage is deliberately boring:

```bash
# Pinned below 4 because this post was written against MinerU 3.x. Version 4.0 renamed
# the command to `mineru-kit parse`, so on a fresh install check its docs and drop the pin.
pip install "mineru[core]<4"
mineru -p paper.pdf -o out/
```

Out comes Markdown with LaTeX formulas, HTML tables and extracted images, plus structured JSON if you want to build on top of it. On the hardest inputs, say a two-column scanned paper with display equations, footnotes and floating figures, MinerU is the tool its own documentation and some write-ups describe as strongest: the reading order is right, the formulas come out as LaTeX and the tables survive. This post did not run those comparisons, so treat that as the project's claim, not a result.

Two things used to count against it, and both changed in 2026. Version 3.0 added native DOCX parsing and 3.1 added PPTX and XLSX, so it is no longer PDF-and-images only. And in April 2026 (version 3.1) MinerU moved from AGPL-3.0 to the [MinerU Open Source License](https://github.com/opendatalab/MinerU/blob/master/LICENSE.md), which is Apache 2.0 with extra terms: free commercial use below 100 million monthly active users or USD 20 million monthly revenue, and an obligation to say you use MinerU if you offer an online service built on it. That is far easier to live with than AGPL, but it is not a standard permissive licence, so read it before you embed MinerU in a product. What remains is weight. The first run downloads several models, and although the pipeline backend runs on CPU, you want a GPU for the VLM backend or for any volume.

## Docling

[Docling](https://github.com/docling-project/docling) comes from IBM Research and is hosted by the LF AI & Data Foundation. It works at the same layer as MinerU but optimises for different things.

```python
# pip install docling
from docling.document_converter import DocumentConverter

converter = DocumentConverter()
result = converter.convert("annual_report.pdf")
print(result.document.export_to_markdown())
```

Its licence is plain MIT. It accepts the widest range of inputs of the four: PDF, DOCX, PPTX, XLSX, HTML, EPUB, email, audio (through speech recognition) and even XBRL financial reports. It runs on CPU by default. On scanned pages its standard pipeline calls a separate OCR engine (EasyOCR unless you choose another), and there is an optional second pipeline, built on a vision-language model (VLM), that uses IBM's compact [Granite-Docling-258M](https://huggingface.co/ibm-granite/granite-docling-258M) to read whole pages instead. Underneath it does real document understanding: layout, reading order, table structure, formulas, code blocks, and turning charts into tables. It also comes the most ready for agents, with integrations for LangChain, LlamaIndex, Haystack and CrewAI, an MCP server and an API server (`docling-serve`).

Where it may give ground is the hardest documents. On dense multi-column scans and complex nested tables, the claims this post relies on put MinerU ahead on table and formula accuracy, though that was not tested here. Docling reliably detects that a table is there, but the rows and cells come out intact less consistently than with MinerU's dedicated table model. It also has fewer published benchmark results: MinerU reports its scores on OmniDocBench, and Docling is not in the headline rankings there, so you will need to test it on your own documents.

## Side by side

<figure class="post-figure"><img decoding="async" width="860" height="240" src="/images/posts/ocr-pipeline.svg" alt="Schematic of the OCR path: a PDF or scan goes through layout and text recognition, then table and formula handling, and comes out as Markdown or JSON for an LLM or search index." loading="lazy"><figcaption>A schematic of the path, not a real output. The tools below differ mostly in the middle steps.</figcaption></figure>

Versions, licences and features are as of July 2026, when this post was written, and may have changed since. "Reported" in the table means stated in the projects' own documentation or in published comparisons, not measured here. The quality notes come from the same sources; no controlled test on the same documents was run for this post.

<table>
<caption>Four document-parsing tools compared. Entries come from project documentation and published comparisons, not from my own tests.</caption>
<thead><tr>
<th scope="col">Criterion</th>
<th scope="col">MarkItDown</th>
<th scope="col">PaddleOCR</th>
<th scope="col">MinerU</th>
<th scope="col">Docling</th>
</tr></thead>
<tbody>
<tr>
<th scope="row">What it really is</th>
<td>Format converter</td>
<td>OCR engine + toolkit</td>
<td>Parsing pipeline</td>
<td>Parsing pipeline</td>
</tr>
<tr>
<th scope="row">Made by</th>
<td>Microsoft</td>
<td>Baidu</td>
<td>OpenDataLab (Shanghai AI Lab)</td>
<td>IBM Research</td>
</tr>
<tr>
<th scope="row">Real OCR (scans)</th>
<td>No (needs Azure DI or an LLM plug-in)</td>
<td>Yes, core competency</td>
<td>Yes (via PaddleOCR / VLM)</td>
<td>Yes. The standard pipeline runs a separate OCR engine (EasyOCR by default); the optional VLM pipeline uses Granite-Docling-258M instead</td>
</tr>
<tr>
<th scope="row">Input formats</th>
<td>Office, PDF, HTML, images, audio, EPUB…</td>
<td>Images, PDF</td>
<td>PDF, images, DOCX, PPTX, XLSX</td>
<td>Widest range listed: PDF, Office, HTML, EPUB, email, audio, XBRL</td>
</tr>
<tr>
<th scope="row">Tables</th>
<td>Good from Office; poor from PDF</td>
<td>Yes, PP-StructureV3</td>
<td>Yes, HTML in Markdown; reported to keep structure well</td>
<td>Yes, detected, structure less consistent on hard cases</td>
</tr>
<tr>
<th scope="row">Formulas → LaTeX</th>
<td>No</td>
<td>Yes (formula module)</td>
<td>Yes, reported strong</td>
<td>Yes</td>
</tr>
<tr>
<th scope="row">Reading order on complex layouts</th>
<td>Weak for PDF</td>
<td>Yes</td>
<td>Yes, reported strong</td>
<td>Yes, good</td>
</tr>
<tr>
<th scope="row">Chinese / CJK</th>
<td>Text layer only, no OCR of its own</td>
<td>Strong support (incl. Traditional, handwriting), per its documentation</td>
<td>Good (uses PaddleOCR's models)</td>
<td>Not a stated focus in its documentation (not checked)</td>
</tr>
<tr>
<th scope="row">Hardware</th>
<td>Any laptop</td>
<td>CPU OK, GPU faster</td>
<td>CPU for pipeline, GPU for VLM / volume</td>
<td>CPU by default, GPU optional (VLM mode)</td>
</tr>
<tr>
<th scope="row">Licence</th>
<td>MIT</td>
<td>Apache-2.0</td>
<td>Apache-2.0 + extra terms (MinerU Open Source License)</td>
<td>MIT</td>
</tr>
<tr>
<th scope="row">RAG framework integrations (LangChain, LlamaIndex and similar)</th>
<td>None found</td>
<td>None found</td>
<td>Partial (JSON output)</td>
<td>Yes: LangChain, LlamaIndex, Haystack, CrewAI</td>
</tr>
<tr>
<th scope="row">MCP server (lets an agent call the tool directly)</th>
<td>Yes, the official <code>markitdown-mcp</code> package</td>
<td>Not checked</td>
<td>Not checked</td>
<td>Yes</td>
</tr>
</tbody></table>

## How to choose

These tools complement each other more than they compete.

For mostly Office documents and clean digital PDFs feeding an LLM, MarkItDown alone is enough: one `pip install`, and the occasional scan can go somewhere else.

For technical PDFs, scans and papers with tables and maths, where output quality matters most, MinerU suits batch conversion. The GPU and the model downloads are the cost, and since the licence change it is a realistic option for most commercial use.

For the same hard documents with a plain MIT licence, CPU-only deployment, inputs well beyond PDF or ready-made RAG framework integrations, Docling is the alternative, which may mean a little less table and formula accuracy than MinerU claims (not tested here).

For OCR built into a product you ship to customers, or deployed to edge devices, PaddleOCR is the usual starting point: Apache-2.0, deployable from server to device, and PP-StructureV3 is Baidu's answer to MinerU-style parsing. How close it gets on your own documents is worth testing rather than assuming.

A general-purpose ingestion service can put MarkItDown at the front for everything digital-native and route PDFs and scans to MinerU, Docling or PP-StructureV3, depending on the licence and accuracy trade-off. Putting a cheap converter first and a heavy parser only where needed is a common pattern.

Whichever you pick, test it on your own documents. Benchmarks in this space are dominated by academic papers and clean reports, and your invoices, forms and fax-quality scans from the 1990s are a different distribution. Twenty representative files and an afternoon of reading the Markdown will tell you more than any leaderboard.

Related posts: [the RAG guide](/insights/understanding-rag/) and [the prompt engineering guide](/insights/prompt-engineering-guide/).

## Sources

Project pages, repositories and licences cited above. None of them is an independent benchmark, so the table's quality notes rest on the projects' own documentation, not on a measurement.

- [MarkItDown repository on GitHub](https://github.com/microsoft/markitdown)
- [PaddleOCR repository on GitHub](https://github.com/PaddlePaddle/PaddleOCR)
- [MinerU repository on GitHub](https://github.com/opendatalab/MinerU)
- [MinerU Open Source License (LICENSE.md in the repository)](https://github.com/opendatalab/MinerU/blob/master/LICENSE.md)
- [Docling repository on GitHub](https://github.com/docling-project/docling)
- [Docling pipelines reference](https://docling-project.github.io/docling/examples/agent_skill/docling-document-intelligence/pipelines/), for the default OCR engine and the VLM pipeline
- [Granite-Docling-258M model page on Hugging Face](https://huggingface.co/ibm-granite/granite-docling-258M)
