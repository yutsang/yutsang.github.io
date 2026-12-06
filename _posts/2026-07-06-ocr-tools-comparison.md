---
layout: insight
title: "MarkItDown, MinerU, PaddleOCR, or Docling? Choosing a Document-Parsing Stack in 2026"
title_zh: "MarkItDown、MinerU、PaddleOCR 還是 Docling？如何選擇文件解析工具"
date: 2026-07-06
tags: [AI, Tutorial, Engineering]
permalink: /insights/ocr-tools-comparison/
thumbnail: database
excerpt: "A comparison of MarkItDown, PaddleOCR, MinerU, and Docling, focusing on their output, failure cases, and the workloads each tool suits."
excerpt_zh: "比較 MarkItDown、PaddleOCR、MinerU 和 Docling 的輸出結果、常見失誤，以及各自適合處理的工作。"
---

<div data-lang="en" markdown="1">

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

</div>

<div data-lang="zh" markdown="1">

## 為什麼「OCR」已經不是以前的意思

十年前，OCR 只有一個意思：像素進、文字出。Tesseract 讀一頁掃描稿、吐一個文字檔，字元錯誤率壓在個位數就謝天謝地。

到了 2026 年，工作的性質變了。讀抽取結果的，通常已經換成 LLM pipeline，例如 RAG 索引、agent 工具呼叫、微調語料、關鍵資訊抽取。門檻因此提高，模型除了字元，還需要**結構**。標題要仍然是標題，表格要仍然是表格，公式要輸出成 LaTeX，不能是一堆 Unicode 亂碼。多欄版面要按正確次序讀，頁首頁尾要刪掉，免得混進每一個 chunk。

「PDF 轉 Markdown」已經自成一個產品類別，有四個開源名字經常出現：**MarkItDown**（微軟）、**PaddleOCR**（百度）、**MinerU**（OpenDataLab／上海人工智能實驗室）、**Docling**（IBM Research）。很多人把它們當作可以互換的同類工具來比較。其實它們分屬技術棧的三個層次，競爭最激烈的那一層，現在有兩個截然不同的答案。

先說簡短版本。

- **MarkItDown** 是*格式轉換器*：讀取檔案本來就有的數位結構，重新序列化成 Markdown，本身幾乎不做 OCR。
- **PaddleOCR** 是 *OCR 引擎與工具箱*：真正把像素變成文字的那一層，上面再加一條可選的文件解析 pipeline。
- **MinerU** 是*端對端文件解析 pipeline*：把版面偵測、OCR、公式與表格辨識串成一台立場鮮明的 PDF → Markdown 機器。
- **Docling** *同樣*是端對端 pipeline，也是 MinerU 最直接的對手。它在表格和公式上的準確度稍遜 MinerU，換來 MIT 授權（MinerU 是 AGPL-3.0）、單靠 CPU 也跑得順，以及四者之中最廣的輸入格式。

## MarkItDown：格式轉換器

[MarkItDown](https://github.com/microsoft/markitdown) 是一個小巧的 Python library，承諾很簡單。給它幾乎任何檔案（DOCX、PPTX、XLSX、PDF、HTML、CSV、JSON、EPUB、圖片，甚至音訊），它就交回 Markdown，目的是讓 LLM 好讀，不追求像素級還原。

```python
# pip install "markitdown[all]"
from markitdown import MarkItDown

md = MarkItDown()
result = md.convert("quarterly_report.docx")
print(result.text_content)
```

整個 API 就這樣。用電腦直接產生的數碼原生檔案，它處理得很好。DOCX 保留標題層級，XLSX 變成可讀的表格，PPTX 逐張投影片變成小節。它很快，有 Python 的地方就能跑，MIT 授權，還附帶 MCP 伺服器（`markitdown-mcp`），agent 可以直接呼叫。

問題就在「數碼原生」這個前提。處理 PDF 時，MarkItDown 抽取的是**現有的文字層**。給它一份掃描合約，即實際上只是紙張照片的 PDF，你只會拿到很少甚至甚麼都沒有，因為根本沒有文字層。它也丟掉大部分位置資訊，所以複雜的多欄 PDF 可能以錯亂的次序輸出，PDF 表格通常變成一堆平面文字。

有兩個補救方法。接上 LLM client，讓圖片得到 AI 寫的描述，或者交給 **Azure Document Intelligence** 做真正的 OCR。不過這樣一來，重活就搬到了付費雲端服務，MarkItDown 依然只是一個輕巧而設計良好的轉換器。

**適合**：輸入以 Office 文件、HTML、乾淨的數位 PDF 為主，想給 LLM pipeline一個依賴極輕的統一入口。

**不適合**：掃描件、照片或複雜 PDF 版面混在輸入裡時，把它當唯一工具。

## PaddleOCR：機房裡的引擎

[PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) 在光譜的另一端：百度的工業級 OCR 工具箱，建立在 PaddlePaddle 框架上，Apache-2.0 授權，大概是全世界生產環境部署最廣的開源 OCR 引擎。

3.0 版（2025 年中）同時改進了它的兩層。

- **PP-OCRv5**，核心的偵測和辨識模型。單一模型同時涵蓋簡體中文、繁體中文、英文、日文與手寫。流動裝置尺寸的模型在 CPU 上也跑得動，伺服器版追求精度，另有模型支援數十種語言。
- **PP-StructureV3**，架在引擎上的文件解析 pipeline，處理版面分析、表格、公式、圖表和印章文字，可輸出 Markdown 與 JSON。
- **PP-ChatOCRv4**，把 OCR 輸出交給 LLM 做關鍵資訊抽取。

原始 OCR 幾行搞定：

```python
# pip install paddlepaddle paddleocr
from paddleocr import PaddleOCR

ocr = PaddleOCR(lang="ch")          # 偵測 + 辨識
result = ocr.predict("scanned_invoice.png")
```

文件解析 pipeline 同樣直接：

```python
from paddleocr import PPStructureV3

pipeline = PPStructureV3()
for res in pipeline.predict("annual_report.pdf"):
    res.save_to_markdown("out/")
```

PaddleOCR 的強項在工程上。沒有 GPU 時跑 CPU，有就跑 GPU。它有 serving、C++ 和端側部署的方案，模型小得可以嵌進產品，Apache-2.0 授權讓你放進商業軟件也不用先找律師。處理中文文件，尤其繁簡混排或手寫，它是我會第一個試的開源辨識器。

代價是要自己組裝。PaddleOCR 給你頂級的元件和一條能用的 pipeline，但整個*系統*由你負責，包括選模型、固定版本（2.x → 3.x 的 API 變動弄壞過不少腳本）、前處理和後處理。把它看成一個配件齊全的工具箱就對了。

**適合**：你要把 OCR *做進*產品、服務或內部平台，又需要控制權、寬鬆授權、中日韓文精度或端側部署。

**不適合**：你只想把一整個資料夾的 PDF 丟進工具，甚麼都不用決定就拿到漂亮的 Markdown。

## MinerU：文件解析 pipeline

[MinerU](https://github.com/opendatalab/MinerU) 源於一個很具體的難題。上海人工智能實驗室的團隊，要把數以百萬計、雜亂的真實 PDF，例如論文、教科書和報告，變成乾淨的 LLM 訓練數據。MinerU 就是他們為此造的工具，後來開源了。

它徹頭徹尾是一條 *pipeline*。在經典模式下，文件依次經過版面偵測（DocLayout-YOLO）、OCR（用的是 PaddleOCR 的模型，所以 MinerU 裏面真的在跑 PaddleOCR）、公式辨識（UniMERNet 系列模型，輸出 LaTeX）和表格辨識（輸出 HTML），再按閱讀次序拼回來，同時刪去頁首、頁尾與頁碼。2.x 版之後還多了 **VLM 後端**，用一個小型視覺語言模型一次讀完整頁。在 OmniDocBench 這類文件解析基準上，它的表現與體積大它許多倍的通用 VLM 相若，甚至更好。

用法刻意地無聊：

```bash
# pip install "mineru[core]"
mineru -p paper.pdf -o out/
```

出來的是帶 LaTeX 公式、HTML 表格的 Markdown，圖片抽取到資料夾，想在此基礎上開發，還有結構化 JSON。

遇上最難的輸入，例如帶行間公式、腳註和浮動圖表的雙欄掃描論文，MinerU 的輸出是四者之中最好的，而且拋離得很遠。閱讀次序正確，公式是真正的 LaTeX，表格完整保留。

取捨也是真的。第一是**體積**，首次執行要下載好幾個模型，CPU 推論可行，但處理量大就需要 GPU。第二是**範圍**，它只處理 PDF 和圖片，不是萬用的檔案轉換器。第三是最常忽略的**授權**。MinerU 採用 **AGPL-3.0**，把它嵌進對外提供的服務，你可能有義務公開自己的原始碼。用來批次準備數據通常沒問題，做商業 SaaS 就要先問律師。

**適合**：PDF → Markdown 的質素正是重點，例如技術文件 RAG、建立語料、論文與報告數碼化。

**不適合**：當作閉源產品裏的輕量 library，或處理它本來就不是為此而設的 Office 格式。

## Docling：另一條 pipeline

[Docling](https://github.com/docling-project/docling) 出自 IBM Research，由 LF AI & Data Foundation 託管。它和 MinerU 處於同一層，是完整的文件解析 pipeline，分別在於優化的方向。

```python
# pip install docling
from docling.document_converter import DocumentConverter

converter = DocumentConverter()
result = converter.convert("annual_report.pdf")
print(result.document.export_to_markdown())
```

與 MinerU 相比，有三點分別。第一是**授權**，Docling 採用 MIT，不用向法務部門解釋 AGPL。第二是**格式廣度**，PDF、DOCX、PPTX、XLSX、HTML、EPUB、email、音訊、影片，甚至 XBRL 都能處理，比其餘三者（連 MarkItDown 在內）都廣。第三是**硬件**，預設純 CPU 就能運行，另有可選的 `--pipeline vlm` 模式，用 IBM 自家的小型視覺語言模型 Granite-Docling-258M 處理較難的頁面。

底層做的是真正的文件理解，包括版面、閱讀次序、表格結構、公式、code block，甚至把圖表轉成表格。它原生支援 LangChain、LlamaIndex、Haystack、CrewAI，另有 MCP 伺服器與託管 API 模式（`docling-serve`）。四者之中，它最適合直接交給 agent 使用。

代價出在意料之中的地方。追求廣度的工具，到了最難的文件就見真章。遇上密集的多欄掃描和複雜的巢狀表格，目前公開的比較都顯示 MinerU 在表格與公式準確度上領先。Docling 穩定地「偵測到」表格，但表格內的行列能否完整保留，就不及 MinerU 專用的表格模型穩定。Docling 公開的基準成績也較少，MinerU 在 OmniDocBench 排行榜上有成績，Docling 則不在主要排名之中。用不用它，要靠你自己的文件去測。

**適合**：授權要乾淨、輸入格式多元、想要純 CPU 運行，或者直接在 LangChain／LlamaIndex／Haystack 之上構建。

**不適合**：要在最難的掃描 PDF 上榨盡每一分表格或公式準確度。這方面 MinerU 仍然較強。

## 並排比較

| | **MarkItDown** | **PaddleOCR** | **MinerU** | **Docling** |
|---|---|---|---|---|
| 本質 | 格式轉換器 | OCR 引擎＋工具箱 | PDF 解析 pipeline | PDF 解析 pipeline |
| 出品方 | 微軟 | 百度 | OpenDataLab（上海 AI Lab） | IBM Research |
| 真 OCR（掃描件） | ✗（需外掛 Azure DI） | ✓ 核心能力 | ✓（經 PaddleOCR／VLM） | ✓（自家 VLM：Granite-Docling-258M） |
| 輸入格式 | Office、PDF、HTML、圖片、音訊、EPUB… | 圖片、PDF | PDF、圖片 | 四者最闊：PDF、Office、HTML、EPUB、email、音訊、影片、XBRL |
| 表格 | Office 佳；PDF 差 | ✓ PP-StructureV3 | ✓ Markdown 內嵌 HTML，準確度最強 | ✓ 偵測到，較難案例的結構穩定度較低 |
| 公式 → LaTeX | ✗ | ✓（公式模組） | ✓ 四者最強 | ✓ |
| 複雜版面閱讀順序 | PDF 偏弱 | ✓ | ✓ 最強 | ✓ 好，但未及 MinerU |
| 中文／CJK | 只能透傳 | 優異（含繁體、手寫） | 很好（繼承 PaddleOCR） | 未有 CJK 專項優化 |
| 硬體 | 任何筆電 | CPU 可用，GPU 更快 | 強烈建議 GPU | 預設純 CPU，VLM 模式可選 GPU |
| 授權 | MIT | Apache-2.0 | **AGPL-3.0** | MIT |
| RAG 框架整合 | ✗ | ✗ | 部分（JSON 輸出） | ✓ LangChain、LlamaIndex、Haystack、CrewAI、MCP |
| 用起來像 | 一個小工具 | 一個工具箱 | 一個產品 | 一個平台 |

## 我實際上會如何選

實際上，這四個工具互補多於競爭。

1. **主要是 Office 文件和乾淨的數位 PDF，餵給 LLM？** 只用 MarkItDown。一個 `pip install` 完事，偶爾出現的掃描件另外處理。
2. **技術 PDF、掃描件、論文、帶表格和數學，而授權不是限制？** 用 MinerU 做批次轉換。接受 GPU 和模型下載的成本，輸出質素對得起它。
3. **同樣是難搞的文件，但要授權乾淨、CPU-only 部署，或者輸入格式遠超 PDF？** 用 Docling。以放棄 MinerU 頂尖的表格／公式準確度為代價，換取 MIT 授權、四者之中最廣的格式覆蓋，以及原生 RAG 框架整合。
4. **在產品裡內建 OCR，或要出貨給客戶？** PaddleOCR。Apache-2.0、從伺服器到端側都能部署，PP-StructureV3 能讓你在沒有 AGPL 問題的前提下，逼近 MinerU 級的解析質素。
5. **通用的文件攝取服務？** MarkItDown 作為所有數位原生檔案的前門，PDF／掃描件則路由至 MinerU 或 Docling（視乎你重視授權還是準確度）或 PP-StructureV3（商業產品）。便宜的轉換器先處理，有需要才出動重型解析器，多數實際運作的 RAG pipeline 最後都會走到這種兩層架構。

最後提醒一句，無論選哪個，都要**用你自己的文件來評測**。這個領域的基準測試全部以學術論文和乾淨的報告為主，你的發票、表單和 1990 年代傳真質素的掃描件，是另一回事。挑二十份有代表性的檔案，花一個下午親眼看輸出的 Markdown，比任何排行榜都更有用。

</div>
