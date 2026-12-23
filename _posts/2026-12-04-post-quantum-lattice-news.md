---
layout: insight
title: "Four AI-Found Lattice Papers and What They Mean for Encryption"
date: 2026-12-04
updated: 2026-12-23
tags: [AI, Security]
permalink: /insights/post-quantum-lattice-news/
thumbnail: https://ytsang.com/images/insights/pq-news/thumb.png
hero_image: https://ytsang.com/images/insights/pq-news/hero.png
excerpt: "A rumour said AI had cracked the lock behind online banking. What came out was something else. What the papers say, how reviewers and governments responded, and what you should do."
---

On Sunday 29 November 2026, a post on X said a frontier AI lab had cracked 2048-bit RSA, one of the locks behind online banking and a large share of the web. If true, the damage would have been enormous. Elon Musk replied "I've heard this from a few people", the claim spread, and Germany's cybersecurity agency began looking into it.

The next evening, US time, Anthropic published four mathematics papers. They had nothing to do with RSA. They dealt with another family of locks called lattice cryptography, the family the industry plans to use as RSA's replacement. A rumour and an announcement one day apart led plenty of people to assume they were the same story.

This post covers what the papers say, how independent experts and governments responded, and whether you need to do anything. The short answer is that nothing in use today has been broken, and every organisation that has commented advises carrying on with the planned move to the new locks.

<figure>
  <img decoding="async" src="/images/insights/pq-news/timeline-en.svg" width="440" height="540" alt="Timeline of 2026 events: 28 July HAWK attack reported, 16 November results shared with CIRG, 29 November RSA rumour, 30 November four papers published, 1 December NCSC and Cloudflare statements, 2 December US joint statement.">
  <figcaption>The order of events, all dates in 2026</figcaption>
</figure>

## Why there are new locks at all

The locks used online today, RSA and elliptic curves, share one weakness. A large enough quantum computer could open them. No such machine exists yet. Someone can, however, record encrypted traffic now and open it years later once the machine is built, a tactic known as "harvest now, decrypt later". Anything that has to stay secret for ten years or more cannot wait until the machine arrives.

In August 2024 the US standards body NIST published its first standards meant to hold up against quantum computers. Two matter here. ML-KEM lets two parties agree on a shared secret key, and ML-DSA produces digital signatures. Both rest on hard lattice problems, and both belong to what is called post-quantum cryptography.

The new locks are already in use. Cloudflare said that as of 1 December 2026, 73% of human traffic to its network was protected with post-quantum encryption. Signal added a similar layer in 2023 and iMessage in 2024. Opening a website in early December 2026, your browser may well have used ML-KEM to set up the connection.

## What was published on 30 November 2026

Anthropic posted four papers on GitHub, together with a formal proof in Lean 4 that a computer can check step by step. An internal Claude research model found the results, and AI models wrote the formal proof.

The main paper describes a quantum algorithm for certain lattice problems. Its authors call it galactic: it works on paper, but the computation it needs is far too large to use. Anthropic says the results have no practical consequence for security systems today, and that it found no faster classical (non-quantum) attacks. The other three papers connect different lattice problems to one another.

The standards use a version called structured lattices, which gives smaller keys and faster operations. A heavier version, unstructured lattices, also exists. The review group introduced below reads the other three papers as strengthening the theory behind the unstructured kind. Anthropic itself says the results lower its long-term confidence in the structured kind.

<figure class="post-figure" style="max-width:480px"><img decoding="async" width="480" height="462" src="/images/posts/pq-mapping.svg" alt="A map in three boxes. RSA and elliptic curves, used online today, could be opened by a large enough quantum computer, which does not exist yet. NIST standards from August 2024 replace them with ML-KEM and ML-DSA, built on structured lattices and already deployed. Cloudflare said 73 percent of human traffic to its network was protected with post-quantum encryption as of 1 December 2026. Separately, the 30 November 2026 papers describe a galactic quantum algorithm for certain lattice problems. It works on paper but is far too large to use, needing billions of logical qubits where today there are thousands of physical qubits. Anthropic says it has no practical consequence for security systems today." loading="lazy"><figcaption>A map, not a chart. The 73% figure and the qubit counts are Cloudflare's statements, and the line about no practical consequence is Anthropic's own.</figcaption></figure>

## What independent experts said

On 16 November 2026 Anthropic gave its results to several members of the Cryptography Incident Review Group (CIRG). CIRG has 21 cryptographers from universities including Stanford, MIT and Johns Hopkins, who take part in a personal capacity. Its first assessment, dated 30 November 2026, says that against ML-KEM and ML-DSA the attack needs vastly more computation than the best earlier attacks, which were already far beyond practical reach. It also needs large-scale quantum computing, which costs much more than classical computing of the same size. The group expects the algorithm to improve soon. Whether improvements would really lower the cost of breaking the standards is, in its words, an open question.

CIRG's advice has four main points. Keep migrating, because delay means relying longer on old locks that a quantum computer could break with far fewer resources than this attack needs. Pick the highest security level an application supports. Consider combining schemes built on different mathematics. Design systems so that one algorithm can be swapped out quickly.

Cloudflare's team wrote on 1 December 2026 that the research is purely theoretical and does not affect deployed systems. Carrying out the attack in the most direct way would take billions of logical qubits, while today's quantum computers have thousands of physical qubits. The UK's National Cyber Security Centre (NCSC) said the same day that the work is no threat to ML-KEM and ML-DSA as standardised and deployed. Its advice is unchanged, with 2031 still the target for high-priority systems.

Some people criticised how the release was handled. One academic called it a scare campaign and said no embargo was needed. Scott Aaronson thought the problem was that the results stayed an open secret in the field for weeks.

## The US government statement

On 2 December 2026 the US Office of the National Cyber Director, the NSA and CISA issued a joint statement. It says American AI companies have disclosed discoveries that affect the security of some cryptography in use, that the agencies judge these advances to pose no immediate and widespread threat, and that government and industry should upgrade quickly. It names no company, algorithm or finding, so there is no telling whether it refers to these four papers.

## AI is getting faster at cryptanalysis

On 28 July 2026 Anthropic reported that Claude had found a better attack on HAWK, a lattice signature scheme then in NIST's process for additional signature standards. The attack halved the effective key length, so HAWK would need keys twice as long to restore the same security. Anthropic put the effort at about 60 hours and roughly $100,000 in API usage. HAWK was not deployed anywhere, and press reports say its team withdrew it the next day.

Aaronson told NPR that cryptography is in "a period of enormous volatility". All of the above are Anthropic's own accounts. CIRG has given the November results an initial review, and a full check by other researchers will take longer.

## What it means for you

### Bank accounts and passwords

Nothing published so far suggests the research touches them. The claim that RSA had been cracked has no evidence behind it, and no AI company has made it.

### What to change

Nothing, for most people. New algorithms reach you through software updates, so keeping your phone, browser and apps up to date is the useful thing to do. If you run a company's systems, list where encryption is used and make sure one algorithm can be replaced quickly when needed. Banks can look at the post-quantum toolkit the HKMA released on 2 November.

### Why not wait for quantum computers

Traffic recorded today cannot be locked again afterwards. CIRG puts it directly: delay would prolong reliance on existing systems that can be broken with far fewer quantum resources than this new attack requires.

### Reading the next "encryption cracked" headline

Ask two things. Which lock is it about, and at what size: a break of RSA, of elliptic curves and of a lattice scheme are three different stories, and a result that only works at sizes nobody uses is another. Then ask who besides the publisher has checked it. This time the papers themselves say the algorithms are not practical for the standard parameter sets, and an outside group of 21 cryptographers published an assessment two weeks after receiving the results. The rumour about RSA offered neither.

## What to watch next

One is whether researchers make the algorithm faster, which CIRG expects. The other is whether NIST and other bodies add standards built on different mathematics, which CIRG recommends. NIST has already picked a backup key-exchange scheme, HQC, that does not use lattices. Cloudflare, for its part, has moved its own target for a full post-quantum transition from 2029 forward to 2027.

## Sources

- CIRG, [Initial Assessment of Anthropic's Findings on Lattice Cryptography](https://cirg.org/statements/1/)
- Anthropic, [four lattice papers and Lean proofs](https://github.com/anthropics/formal-math/tree/main/lattices)
- Anthropic, [HAWK and AES results, 28 July 2026](https://www.anthropic.com/research/discovering-cryptographic-weaknesses)
- Cloudflare, [Post-quantum cryptography is still safe](https://blog.cloudflare.com/pq-is-still-safe/)
- UK NCSC, [Statement on recent post-quantum cryptography research](https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research)
- ONCD, NSA and CISA, [Joint statement on recent advances in cryptographic and cybersecurity capabilities](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities)
- Fortune, [the RSA rumour and what followed](https://fortune.com/2026/12/01/elon-musk-rsa-encryption-rumor-anthropic-claude-post-quantum-lattice-cryptography/)
- MIT Technology Review, [Anthropic's bombshell cryptography breakthrough is kind of fine, actually](https://www.technologyreview.com/2026/12/01/1150237/anthropics-bombshell-cryptography-breakthrough-is-kind-of-fine-actually/)
- NPR, [Anthropic finds a way to crack lattice-based encryption in theory](https://www.npr.org/2026/11/30/nx-s1-6058206/anthropic-ai-lattice-advanced-encryption)
- PostQuantum.com, [AI broke a NIST candidate, not your encryption](https://postquantum.com/security-pqc/ai-cryptanalysis-hawk-aes/)
- Apple, [iMessage with PQ3](https://security.apple.com/blog/imessage-pq3/)
- HKMA, [PQC Toolkit launch](https://www.hkma.gov.hk/eng/news-and-media/press-releases/2026/11/20261102-6/)

