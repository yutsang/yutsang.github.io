---
layout: insight
title: "An AI Found a New Attack on Next-Generation Encryption. Should You Worry?"
title_zh: "AI 在下一代加密上找到新攻擊，要擔心嗎"
date: 2026-12-04
tags: [AI, Security]
permalink: /insights/post-quantum-lattice-news/
thumbnail: https://ytsang.com/images/insights/pq-news/thumb.png
hero_image: https://ytsang.com/images/insights/pq-news/hero.png
excerpt: "A rumour said AI had cracked the lock behind online banking. What came out was something else. What the papers say, how reviewers and governments responded, and what you should do."
excerpt_zh: "先有傳言說 AI 破解了網上銀行的鎖，結果公布的是另一件事。論文說了什麼、各方怎樣回應，以及你要不要做點什麼。"
---

<div data-lang="en" markdown="1">

On Sunday 29 November, a post on X said a frontier AI lab had cracked 2048-bit RSA, one of the locks behind online banking and a large share of the web. If true, the damage would have been enormous. Elon Musk replied "I've heard this from a few people", the claim spread, and Germany's cybersecurity agency began looking into it.

The next evening, US time, Anthropic published four mathematics papers. They had nothing to do with RSA. They dealt with another family of locks called lattice cryptography, the family the industry plans to use as RSA's replacement. A rumour and an announcement one day apart led plenty of people to assume they were the same story.

This post covers what the papers say, how independent experts and governments responded, and whether you need to do anything. The short answer is that nothing in use today has been broken, and every organisation that has commented advises carrying on with the planned move to the new locks.

<figure>
  <img src="/images/insights/pq-news/timeline-en.svg" width="440" alt="Timeline: 28 July HAWK attack reported, 16 November results shared with CIRG, 29 November RSA rumour, 30 November four papers published, 1 December NCSC and Cloudflare statements, 2 December US joint statement.">
  <figcaption>The order of events</figcaption>
</figure>

## Why there are new locks at all

The locks used online today, RSA and elliptic curves, share one weakness. A large enough quantum computer could open them. No such machine exists yet. Someone can, however, record encrypted traffic now and open it years later once the machine is built, a tactic known as "harvest now, decrypt later". Anything that has to stay secret for ten years or more cannot wait until the machine arrives.

In August 2024 the US standards body NIST published its first standards meant to hold up against quantum computers. Two matter here. ML-KEM lets two parties agree on a shared secret key, and ML-DSA produces digital signatures. Both rest on hard lattice problems, and both belong to what is called post-quantum cryptography.

The new locks are already in use. Cloudflare said that as of 1 December, 73% of human traffic to its network was protected with post-quantum encryption. Signal added a similar layer in 2023 and iMessage in 2024. If you opened a website today, your browser may well have used ML-KEM to set up the connection.

## What was published on 30 November

Anthropic posted four papers on GitHub, together with a formal proof in Lean 4 that a computer can check step by step. An internal Claude research model found the results, and AI models wrote the formal proof.

The main paper describes a quantum algorithm for certain lattice problems. Its authors call it galactic: it works on paper, but the computation it needs is far too large to use. Anthropic says the results have no practical consequence for security systems today, and that it found no faster classical (non-quantum) attacks. The other three papers connect different lattice problems to one another.

The standards use a version called structured lattices, which gives smaller keys and faster operations. A heavier version, unstructured lattices, also exists. The review group introduced below reads the other three papers as strengthening the theory behind the unstructured kind. Anthropic itself says the results lower its long-term confidence in the structured kind.

## What independent experts said

On 16 November Anthropic gave its results to several members of the Cryptography Incident Review Group (CIRG). CIRG has 21 cryptographers from universities including Stanford, MIT and Johns Hopkins, who take part in a personal capacity. Its first assessment, dated 30 November, says that against ML-KEM and ML-DSA the attack needs vastly more computation than the best earlier attacks, which were already far beyond practical reach. It also needs large-scale quantum computing, which costs much more than classical computing of the same size. The group expects the algorithm to improve soon. Whether improvements would really lower the cost of breaking the standards is, in its words, an open question.

CIRG's advice has four main points. Keep migrating, because delay means relying longer on old locks that a quantum computer could break with far fewer resources than this attack needs. Pick the highest security level an application supports. Consider combining schemes built on different mathematics. Design systems so that one algorithm can be swapped out quickly.

Cloudflare's team wrote on 1 December that the research is purely theoretical and does not affect deployed systems. Carrying out the attack in the most direct way would take billions of logical qubits, while today's quantum computers have thousands of physical qubits. The UK's National Cyber Security Centre (NCSC) said the same day that the work is no threat to ML-KEM and ML-DSA as standardised and deployed. Its advice is unchanged, with 2031 still the target for high-priority systems.

Some people criticised how the release was handled. One academic called it a scare campaign and said no embargo was needed. Scott Aaronson thought the problem was that the results stayed an open secret in the field for weeks.

## The US government statement

On 2 December the US Office of the National Cyber Director, the NSA and CISA issued a joint statement. It says American AI companies have disclosed discoveries that affect the security of some cryptography in use, that the agencies judge these advances to pose no immediate and widespread threat, and that government and industry should upgrade quickly. It names no company, algorithm or finding, so there is no telling whether it refers to these four papers.

## AI is getting faster at cryptanalysis

On 28 July Anthropic reported that Claude had found a better attack on HAWK, a lattice signature scheme then in NIST's process for additional signature standards. The attack halved the effective key length, so HAWK would need keys twice as long to restore the same security. Anthropic put the effort at about 60 hours and roughly $100,000 in API usage. HAWK was not deployed anywhere, and press reports say its team withdrew it the next day.

Aaronson told NPR that cryptography is in "a period of enormous volatility". All of the above are Anthropic's own accounts. CIRG has given the November results an initial review, and a full check by other researchers will take longer.

## Should you worry?

### Are my bank account and passwords safe?

Nothing published so far suggests the research touches them. The claim that RSA had been cracked has no evidence behind it, and no AI company has made it.

### Do I need to change anything?

No. New algorithms reach you through software updates, so keeping your phone, browser and apps up to date is the useful thing to do. If you run a company's systems, list where encryption is used and make sure one algorithm can be replaced quickly when needed. Banks can look at the post-quantum toolkit the HKMA released on 2 November.

### Why not wait until quantum computers exist?

Traffic recorded today cannot be locked again afterwards. CIRG puts it directly: delay would prolong reliance on existing systems that can be broken with far fewer quantum resources than this new attack requires.

### How to read the next "encryption cracked" headline

Ask two things. Which lock is it about, and at what size: a break of RSA, of elliptic curves and of a lattice scheme are three different stories, and a result that only works at sizes nobody uses is another. Then ask who besides the publisher has checked it. This time the papers themselves say the algorithms are not practical for the standard parameter sets, and an outside group of 21 cryptographers published an assessment two weeks after receiving the results. The rumour about RSA offered neither.

## What to watch next

Two things. One is whether researchers make the algorithm faster, which CIRG expects. The other is whether NIST and other bodies add standards built on different mathematics, which CIRG recommends. NIST has already picked a backup key-exchange scheme, HQC, that does not use lattices. Cloudflare, for its part, has moved its own target for a full post-quantum transition from 2029 forward to 2027.

## Sources

- CIRG, [Initial Assessment of Anthropic's Findings on Lattice Cryptography](https://cirg.org/statements/1/)
- Anthropic, [four lattice papers and Lean proofs](https://github.com/anthropics/formal-math/tree/main/lattices)
- Anthropic, [HAWK and AES results, 28 July](https://www.anthropic.com/research/discovering-cryptographic-weaknesses)
- Cloudflare, [Post-quantum cryptography is still safe](https://blog.cloudflare.com/pq-is-still-safe/)
- UK NCSC, [Statement on recent post-quantum cryptography research](https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research)
- ONCD, NSA and CISA, [Joint statement on recent advances in cryptographic and cybersecurity capabilities](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities)
- Fortune, [the RSA rumour and what followed](https://fortune.com/2026/12/01/elon-musk-rsa-encryption-rumor-anthropic-claude-post-quantum-lattice-cryptography/)
- MIT Technology Review, [Anthropic's bombshell cryptography breakthrough is kind of fine, actually](https://www.technologyreview.com/2026/12/01/1150237/anthropics-bombshell-cryptography-breakthrough-is-kind-of-fine-actually/)
- NPR, [Anthropic finds a way to crack lattice-based encryption in theory](https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption)
- PostQuantum.com, [AI broke a NIST candidate, not your encryption](https://postquantum.com/security-pqc/ai-cryptanalysis-hawk-aes/)
- Apple, [iMessage with PQ3](https://security.apple.com/blog/imessage-pq3/)
- HKMA, [PQC Toolkit launch](https://www.hkma.gov.hk/eng/news-and-media/press-releases/2026/11/20261102-6/)

</div>

<div data-lang="zh" markdown="1">

11 月 29 日星期日，X 上有一則帖文說，某家 AI 公司已經破解 2048 位元的 RSA。RSA 是網上銀行和大量網站用來上鎖的方法之一，這事若屬實，影響會非常大。Elon Musk 回了一句「I've heard this from a few people」，傳言隨即擴散，德國的網絡安全機構也開始查證。

翌日晚上（美國時間），Anthropic 公布了四篇數學論文。論文與 RSA 無關，講的是另一類加密，叫 lattice（格）密碼學，也就是業界打算用來接替 RSA 的新鎖。傳言和公布只差一天，不少人以為是同一件事。

下面整理論文說了什麼、獨立專家和各國政府怎樣回應，以及你該不該做點什麼。先說結論，現時在用的加密沒有攻破，每個公開表態的機構都建議照原定計劃繼續換新鎖。

<figure>
  <img src="/images/insights/pq-news/timeline-zh.svg" width="440" alt="時間線：7 月 28 日報告 HAWK 攻擊，11 月 16 日結果交給 CIRG，11 月 29 日 RSA 傳言，11 月 30 日四篇論文公開，12 月 1 日 NCSC 和 Cloudflare 發表聲明，12 月 2 日美國聯合聲明。">
  <figcaption>事件的先後次序</figcaption>
</figure>

## 為什麼要換新鎖

現在網上用的鎖，無論 RSA 還是橢圓曲線（elliptic curve），都有同一個弱點，夠大的量子電腦（quantum computer）可以把它們打開。這樣的機器現在還沒有。可是有人可以先把加密的通訊記錄下來，等機器造好了再打開，這種做法叫 harvest now, decrypt later。要保密十年以上的東西，不能等到機器出現才換鎖。

2024 年 8 月，美國的標準機構 NIST 公布了第一批能抵抗量子電腦的標準。其中兩個跟今次的事有關，ML-KEM 讓雙方協議出一條共用的密鑰，ML-DSA 用來做數碼簽名。兩者都建基於 lattice 的數學難題，屬於後量子密碼學（post-quantum cryptography）。

新鎖已經在用。Cloudflare 說，截至 12 月 1 日，流入它網絡的真人流量有 73% 用上後量子加密。Signal 在 2023 年、iMessage 在 2024 年都加了同類保護。你今天打開一個網站，瀏覽器很可能已經用 ML-KEM 建立連線。

## 11 月 30 日公布了什麼

Anthropic 在 GitHub 公開了四篇論文，另附一套用 Lean 4 寫成的形式化證明，電腦可以逐步檢查。研究結果由 Anthropic 內部的一個 Claude 研究模型找出，形式化證明則由 AI 模型寫成。

主要一篇講的是針對某類 lattice 問題的 quantum 算法。作者自己形容這個算法是 galactic，意思是理論上成立，但所需的計算量大到無法實際使用。Anthropic 表示結果對現今的保安系統沒有實際影響，也沒有找到更快的傳統（非量子）攻擊方法。其餘三篇把不同的 lattice 問題連繫起來。

現行標準用的是 structured lattice，換來較細的密鑰和較快的速度。另有一種較笨重的 unstructured lattice。CIRG（下一節介紹）認為其餘三篇論文加強了後者的理論基礎。Anthropic 則承認，這批結果令它對 structured lattice 的長期信心下降。

## 獨立專家怎樣說

Anthropic 在 11 月 16 日先把結果交給 Cryptography Incident Review Group（CIRG）的幾位成員。CIRG 有 21 位密碼學家，來自斯坦福、MIT、約翰霍普金斯等大學，以個人身份參與。它在 11 月 30 日發表的初步評估說，針對 ML-KEM 和 ML-DSA，這個攻擊所需的計算量遠超以往最好的攻擊，而那些攻擊本身已經遠在實際可行的範圍以外。攻擊還需要大規模的量子計算，成本比同樣規模的傳統計算高得多。CIRG 預料算法短期內會再改進，關鍵問題是改進後會不會真的拉低攻破現行標準的成本，目前沒有答案。

CIRG 的建議有四點。照樣推行遷移，因為拖延會令我們更長時間倚賴舊鎖，而量子電腦攻破舊鎖所需的資源，比今次的攻擊少得多。選用應用能支援的最高安全等級。考慮把數學基礎不同的方案混合使用。系統要設計得可以快速換掉其中一個算法。

Cloudflare 的團隊在 12 月 1 日寫道，研究純屬理論，不影響已部署的系統。照最直接的做法，攻擊要數以十億計的 logical qubit，現時的量子電腦只有數以千計的 physical qubit。英國的 National Cyber Security Centre（NCSC）同日表示，這項研究對已標準化和已部署的 ML-KEM、ML-DSA 不構成威脅，建議不變，高優先系統仍以 2031 年為遷移目標。

事件也引來批評。有學者批評整件事在製造恐慌，認為根本不需要保密期。Scott Aaronson 認為問題出在結果在圈內成了公開的秘密，持續了好幾個星期。

## 美國政府的聲明

12 月 2 日，美國國家網絡總監辦公室（ONCD）、NSA 和 CISA 發表聯合聲明，指美國的 AI 公司披露了一些影響現時部分密碼學安全的發現，評估這些進展沒有構成即時而廣泛的威脅，但政府和業界都應盡快升級。聲明沒有點名任何公司、算法或發現，所以看不出它指的是不是這四篇論文。

## AI 做密碼分析愈來愈快

今年 7 月 28 日，Anthropic 報告 Claude 找到對 HAWK 的更好攻擊。HAWK 是一個 lattice 簽名方案，當時仍在 NIST 的額外簽名標準候選名單內。攻擊令有效密鑰長度減半，要回復同樣的安全程度，密鑰便要加倍。Anthropic 說整個過程用了約 60 小時，API 費用約 10 萬美元。HAWK 沒有部署在任何系統上，據報道，它的團隊翌日已撤回參選。

Aaronson 對 NPR 說，密碼學現在處於「enormous volatility」的時期。以上都是 Anthropic 自己的說法，CIRG 對 11 月的結果做了初步審查，其他研究者要全面核實，還需要時間。

## 你要擔心嗎

### 我的網上銀行和密碼安全嗎

目前公開的內容都沒有顯示今次的研究影響這些。RSA 已經破解的傳言沒有證據，也沒有任何 AI 公司這樣說過。

### 要更改什麼嗎

不用。新的算法靠軟件更新送到你手上，手機、瀏覽器和 app 保持更新，就是你能做的事。如果你負責公司的系統，可以先盤點哪些地方用了加密，並確保需要時能很快換掉其中一個算法。銀行業者可以參考金管局 11 月 2 日推出的後量子密碼 toolkit。

### 為什麼不等量子電腦出現才換

已經記錄下來的舊通訊，之後沒法補鎖。CIRG 也講明，拖延會令我們更長時間倚賴舊系統，而量子電腦攻破舊系統所需的資源，遠比今次的攻擊少。

### 下次再見到「加密已破解」的標題

可以問兩件事。說的是哪一種鎖，用的是現實中的規模還是理論上的規模。RSA、橢圓曲線和 lattice 方案各是一回事，只在無人使用的規模下才成立的結果，又是另一回事。然後問除了發布的人，有沒有其他人檢查過。這次論文自己寫明，算法對標準的參數並不實用，由 21 位密碼學家組成的外界審查組在收到結果兩個星期後發表了評估。RSA 的傳言兩樣都沒有。

## 接下來看什麼

有兩件事。一是有沒有研究者把算法改得更快，CIRG 預期會有。二是 NIST 和其他機構會不會增加採用不同數學設計的標準，這正是 CIRG 的建議。NIST 已經揀了一個不用 lattice 的後備密鑰交換方案 HQC。Cloudflare 則已把自己全面遷移的目標由 2029 年提前到 2027 年。

## 出處

- CIRG：[Initial Assessment of Anthropic's Findings on Lattice Cryptography](https://cirg.org/statements/1/)
- Anthropic：[四篇 lattice 論文和 Lean 證明](https://github.com/anthropics/formal-math/tree/main/lattices)
- Anthropic：[HAWK 和 AES 的結果（7 月 28 日）](https://www.anthropic.com/research/discovering-cryptographic-weaknesses)
- Cloudflare：[Post-quantum cryptography is still safe](https://blog.cloudflare.com/pq-is-still-safe/)
- 英國 NCSC：[Statement on recent post-quantum cryptography research](https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research)
- ONCD、NSA、CISA：[聯合聲明](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities)
- Fortune：[RSA 傳言和後續](https://fortune.com/2026/12/01/elon-musk-rsa-encryption-rumor-anthropic-claude-post-quantum-lattice-cryptography/)
- MIT Technology Review：[Anthropic's bombshell cryptography breakthrough is kind of fine, actually](https://www.technologyreview.com/2026/12/01/1150237/anthropics-bombshell-cryptography-breakthrough-is-kind-of-fine-actually/)
- NPR：[Anthropic finds a way to crack lattice-based encryption in theory](https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption)
- PostQuantum.com：[AI broke a NIST candidate, not your encryption](https://postquantum.com/security-pqc/ai-cryptanalysis-hawk-aes/)
- Apple：[iMessage with PQ3](https://security.apple.com/blog/imessage-pq3/)
- 金管局：[PQC Toolkit 發布](https://www.hkma.gov.hk/eng/news-and-media/press-releases/2026/11/20261102-6/)

</div>
