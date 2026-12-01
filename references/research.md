# Research behind Humanizer

This file records the studies behind the [27 patterns](../README.md#the-27-patterns), the workflow, and `scripts/measure.py`. Each row gives a finding and what the skill does about it.

It is a targeted review of English-language sources through 1 December 2026. Rows marked *preprint* have not been peer reviewed. Rows marked *industry* come from a company with a product to sell. A corpus comparison shows that two sets of texts differ in frequency. It cannot say which sentence a particular writer should change, so every number here is a reason to look and none is a target.

## Six conclusions the skill is built on

1. **Model text varies less than human text at every level.** Sentence length, grammar, discourse structure, emotion, and plot all spread less. The skill measures spread and repeated sentence frames; it does not hunt single words first.
2. **What reads as human is information, not noise.** Model text is more predictable even when its words are rarer. Expert readers notice missing specifics and are not fooled by paraphrase. The swap test and the guess test come from this. Both find sentences to look at; neither is permission to cut a sentence that argues, limits a claim, or speaks to the reader.
3. **Rewriting tools damage text.** Commercial humanizers change facts, invent citations, and lower fluency. The skill checks every number, name, and quotation after a rewrite.
4. **A model is a poor judge of its own prose.** Models favour their own and other predictable text, and self-revision without an outside signal amplifies the bias. The skill uses counts, quoted spans, and a fresh reader.
5. **Signs move.** A sign fades once it is publicised, each model family has its own, and removing one invites a substitute. The word list is dated, and the skill checks for substitutes.
6. **Genre outweighs authorship.** The same construction is a tell in one kind of text and normal in another. The [genre notes](genres.md) hold the differences.

## 1. Measured differences between human and model text

| Finding | Source | What the skill does |
|---|---|---|
| GPT-4o used present-participle clauses at 5.3 times the human rate and nominalisations at 2.1 times, but agentless passives at about half. Base models sat near human rates, so instruction tuning is the likely cause. | [Reinhart and colleagues, PNAS 2025](https://arxiv.org/abs/2410.16107) | §15 treats the trailing -ing phrase as a strong sign. §11 covers nouns that hide an action and says passive voice is not a tell. |
| Student essays averaged 1.06 nominalisations per sentence, GPT-3.5 essays 1.56, and GPT-4 essays 1.73. The model essays had fewer modals and epistemic markers. | [Herbold and colleagues, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10616290/) | §11. Ordinary hedges stay (§9). |
| Model essays used fewer questions, asides, hedges, boosters, and attitude markers than student essays, and more noun and preposition bundles. | Jiang and Hyland, 2025 to 2026: [engagement](https://ueaeprints.uea.ac.uk/id/eprint/97952), [metadiscourse](https://ueaeprints.uea.ac.uk/id/eprint/99123), [bundles](https://ueaeprints.uea.ac.uk/id/eprint/96245) | The voice rules keep the writer's stance, questions, and asides. |
| In argumentative essays, four 2025 to 2026 models used three-part lists about twice as often as human experts (7.1 against 3.7 per essay) and rhetorical questions less than half as often (2.3 against 5.6). | [Bakhshi, 2026](https://arxiv.org/abs/2604.19768) (*preprint*, single author) | §6 on triads. A question the writer asked stays; §4 targets only the question answered at once. |
| Variation between neighbouring sentences separated human and model science writing better than average sentence length did. | [Desaire and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC10704924/) | The script reports the average step between neighbours and runs of same-size sentences. |
| Unprompted, eight of nine models wrote news with flatter sentence lengths than people. Told to vary them, five still did. | [Lanzo and Angelo, NeurIPS 2026 workshop](https://neurips.cc/virtual/2026/164820) | Step 5 joins and splits by sense. The skill warns against alternating lengths by formula. |
| Human writers used a broader range of sentence lengths and syntactic complexity in scientific abstracts. Human essays varied more in paragraph length. | [Like a Human?](https://aclanthology.org/2025.lm4dh-1.4/) · [Does the Thesis Still Make Sense?](https://www.mdpi.com/2227-7102/16/6/920) | The script reports the spread of sentence and paragraph sizes. |
| ChatGPT had lower sentence-length variance than a human sample while Claude was close to it. | [Reader Burden and Linguistic Register](https://www.mdpi.com/2227-7102/16/11/1993) | Rhythm notes are prompts to read, and short texts get none. |
| Between 83% and 100% of model texts contained a repeated part-of-speech template, against 36% to 46% of human texts. Most of the templates came from the training data. | [Shaib and colleagues, EMNLP 2024](https://arxiv.org/abs/2407.00211) | The script reduces each sentence to a skeleton of function words and reports frames used again with the content swapped. |
| Model text leans on background and elaboration; human text has more varied discourse structure. | [Kim and colleagues, 2024](https://arxiv.org/abs/2402.10586) | §27 on saying one thing several ways. |
| Rewriting by a model cut the variance of text complexity by 21% to 50% across 880,000 texts. Widespread AI assistance is linked to declining linguistic diversity. | [Sourati and colleagues, 2025](https://arxiv.org/abs/2502.11266) · [Linguistic diversity](https://www.nature.com/articles/s41562-026-02550-0) | The skill leaves sound sentences as the writer wrote them and compares a draft with the writer's sample. |
| Rephrasing by a model lowered both positive and negative sentiment in tweets, negative more. Model news and stories carry less negative emotion than human ones. | [Wang and colleagues, PNAS Nexus 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11852273) · [Muñoz-Ortiz and colleagues, 2024](https://arxiv.org/abs/2308.09067) | The stance check in step 4. Anger stays at full strength. |
| Certain style words rose abruptly in more than 15 million biomedical abstracts after LLM adoption. The excess words are stylistic, not content words. | [Kobak and colleagues](https://arxiv.org/abs/2406.07016) | §12. Keep the precise term even when it is on a watch list. |
| Word distributions, adjectives especially, estimated the share of AI-assisted conference reviews. The method works on a collection, not on one text. | [Liang and colleagues](https://arxiv.org/abs/2403.07183) | Keep the reviewer's stated reason and cut repeated approval. |
| Vocabulary richness goes both ways. GPT-3.5 used a narrower vocabulary than students and GPT-4 a wider one. | [Herbold and colleagues, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10616290/) · [Second-language essays](https://www.sciencedirect.com/science/article/pii/S2215039026000056) | No synonym rotation. Repeated technical names stay. |
| A model's revision of ACL paper paragraphs raised "utilize" about sevenfold and "additionally" about sixfold. | [Miletić and Falk, LREC 2026](https://aclanthology.org/2026.lrec-main.142/) | §12 lists both. |
| "Not X but Y" depends on genre. Three Claude models used it about twice as often as people in oratory and scientific abstracts, and less often than people in fiction and question answering. The samples were small and most differences were not statistically significant. | [Boggia, 2026](https://arxiv.org/abs/2607.21498) (*preprint*) | §1 keeps a contrast that corrects a real belief. The genre notes keep it in fiction and speech. |
| Em dash rates differ by model. In one test GPT-4.1 wrote about 10.6 per 1,000 words and GPT-5.4 about 1.4, around a human mean of 3.2 with a wide range. | [Freeburg, 2026](https://arxiv.org/abs/2603.27006) (*preprint*, eight human essays) | §8 is a house rule and calls one dash weak alone. A writer's sample overrides it. |
| In 20,000 generated stories one name appeared in 26.5% and a lighthouse in 51.2%. Generated plots converge on the same arcs and details. | [Hamilton and Mimno, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.2013/) · [Tian and colleagues, 2024](https://arxiv.org/abs/2407.13248) · [Xu and colleagues, 2025](https://arxiv.org/abs/2501.00273) | The fiction section of the genre notes. |
| Genre explained more of the variation in style than human or model source across 11 models. | [Rallapalli and colleagues, Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.1375/) | Genre notes. Informal text has its own rules. |
| A stylometric footprint is consistent for model drafts. Model edits of existing writing do not show it. | [AI Writers Have a Consistent Stylometric Footprint, but AI Editors Do Not](https://arxiv.org/abs/2608.27855) (*preprint*) | Edit what is on the page and do not guess who wrote it. |
| Parallel texts from GPT-4o and Llama 3 differed in grammatical and rhetorical choices, and instruction tuning amplified the differences. | [Do LLMs write like humans?](https://arxiv.org/abs/2410.16107) | In a message to a colleague, restore direct phrasing where formal exposition has crept in. |
| A comparison of 40 student and 40 ChatGPT essays found differences in how writers opened space for other views or pushed back on them. | [Engagement strategies](https://www.sciencedirect.com/science/article/pii/S2215039025000219) | Preserve which objection the author accepts, doubts, or rejects. |

## 2. What readers notice

| Finding | Source | What the skill does |
|---|---|---|
| Five people who use LLMs heavily misjudged 1 of 300 articles by majority vote, and paraphrased or "humanized" articles did not fool them. Their reasons named vocabulary (53%), sentence structure (36%), grammar and punctuation that were too clean (25%), lack of originality (24%), quotations in the narrator's voice (22%), over-explaining (20%), uniform formatting (15%), and tidy conclusions (13%). No single clue was enough. Vocabulary also caused 31% of their false alarms. | [Russell, Karpinska, and Iyyer, ACL 2025](https://arxiv.org/abs/2501.15654) | The order of the patterns, the two tests, and the rule that weak signs need company. |
| Untrained readers judged self-presentations at chance. They took first person, contractions, and personal topics as human, and those cues did not hold. Text tuned to their heuristics was judged human more often than real human text. | [Jakesch and colleagues, 2023](https://arxiv.org/abs/2206.07271) | Never add slang, contractions, or a memory to signal a person. |
| The best predictors of a "slop" verdict were relevance, information density, and tone. | [Shaib and colleagues, 2025](https://arxiv.org/abs/2509.19163) | §27 and the guess test. |
| Eighteen professional writers made 8,035 edits to 1,057 generated paragraphs. They fixed awkward word choice (28%), sentence structure (20%), unnecessary exposition (18%), and cliché (17%), then purple prose, missing specifics, and tense slips. They mostly deleted clichés and exposition, and adding specifics made text longer. Readers preferred the writers' edits to a model's edits. | [Chakrabarty, Laban, and Wu, CHI 2025](https://arxiv.org/abs/2409.14509) | Delete what repeats (§27, §2), choose the exact word (§12), and take specifics from the source. |
| Readers of abstracts already disliked ones that opened with "delve". | [Juzek and Ward, COLING 2025](https://arxiv.org/abs/2412.11385) | §12. |
| Readers penalise suspected AI text most in personal messages. | [Preprint, 2025](https://arxiv.org/abs/2510.24011) | Genre notes on email. |
| Professional writers working with a model found usable ideas among suggestions that fell back on familiar tropes. | [Wordcraft Writers Workshop](https://magenta.withgoogle.com/wordcraft-writers-workshop) | Recover a detail already present in the scene. |

## 3. What detectors and rewriting tools show

Humanizer edits for readers. It does not aim to get text past a detector, and these studies explain why that would be the wrong aim.

| Finding | Source | What the skill does |
|---|---|---|
| Detectors measure predictability. A model picks a top-ranked word almost every time, and its text sits at a likelihood peak, so nearly any rewording makes it less probable. | [GLTR, 2019](https://arxiv.org/abs/1906.04043) · [DetectGPT, 2023](https://arxiv.org/abs/2301.11305) · [Binoculars, 2024](https://arxiv.org/abs/2401.12070) | The guess test asks the editor's version of the same question. |
| Model rewrites use longer and rarer words and are still more predictable in context. Model abstracts spread information more evenly than human ones. | [Cekini and colleagues, 2026](https://arxiv.org/abs/2610.23715) (*preprint*) · [Bagdasarov and Alves, LREC 2026](https://aclanthology.org/2026.lrec-1.304/) | No fancier synonyms. Add information or cut. |
| All 11 commercial humanizers tested changed or dropped a number, date, name, or quotation in 35% to 65% of the documents that had one. | [Wang, Zhu, and Chen, 2026](https://arxiv.org/abs/2611.00359) (*preprint*) | The facts check, and `measure.py --against`. |
| An audit of 19 humanizers found invented citations, synonyms wrong for the context, grammar errors, and a drop to primary-school register. A judge rated the output more fluent than the input in at most 26% of cases. | [Masrour, Emi, and Spero, 2025](https://arxiv.org/abs/2501.03437) (*industry*: the authors sell a detector) | "Edits that make text worse". |
| Recursive paraphrasing lost content: 70% of paraphrases kept the content well. | [Sadasivan and colleagues](https://arxiv.org/abs/2303.11156) | One careful rewrite, then checks. No repeated passes. |
| Plain rewording by another model made text more detectable, not less. | [Cheng and colleagues, NeurIPS 2025](https://arxiv.org/abs/2506.07001) | The skill gives the model specific things to change. |
| Synonym-spinning tools turn terms of art into "tortured phrases" such as "counterfeit consciousness" for "artificial intelligence". | [Cabanac, Labbé, and Magazinov, 2021](https://arxiv.org/abs/2107.06751) | Use the exact word and repeat it. |
| Misspellings and odd whitespace barely moved modern detectors. Look-alike characters broke some and corrupt the text for search, screen readers, and copying. | [RAID, 2024](https://arxiv.org/abs/2405.07940) · [SilverSpeak, 2025](https://arxiv.org/abs/2406.11239) | No planted errors or odd characters. |
| A light AI polish of human writing raised one detector's false alarms from about 7% to about 41%, and detectors could not tell a light polish from a heavy one. | [Saha and Feizi, 2025](https://arxiv.org/abs/2502.15666) | A score cannot say which sentence to change. |
| Seven detectors wrongly flagged 61% of essays by non-native English writers on average. Formal abstracts and pre-2022 essays are flagged too. | [Liang and colleagues, Patterns 2023](https://doi.org/10.1016/j.patter.2023.100779) · [Bloomberg, 2024](https://www.bloomberg.com/news/features/2024-10-18/do-ai-detectors-work-students-face-false-cheating-accusations) | Leave clear, simple prose alone. |
| Expert human edits to machine text changed how it read; edits by another model did not. | [Beemo, NAACL 2025](https://arxiv.org/abs/2411.04032) | Work on substance: specifics, cuts, and structure. |

## 4. Why models write this way, and how to steer one

| Finding | Source | What the skill does |
|---|---|---|
| "Delve" did not come from training data or architecture. Comparing a base model with its chat version points to tuning on human feedback. | [Juzek and Ward, COLING 2025](https://arxiv.org/abs/2412.11385) | The opening section explains the cause, so the editor looks for the habit behind the words. |
| Human raters prefer typical text, which pushes a model toward one prototypical answer. Asking for several candidates raised diversity 1.6 to 2.1 times. | [Zhang and colleagues, 2025](https://arxiv.org/abs/2510.01171) | An earlier version of step 3 asked for three differently built versions of a stiff sentence. Editors skipped it in testing, so it was removed. |
| Diversity fell only in the text a feedback-tuned model contributed; the users' own sentences were largely unaffected. | [Padmakumar and He, ICLR 2024](https://arxiv.org/abs/2309.05196) | The "Changes" check: a sentence changed without a tell goes back word for word. In this skill's own tests, GPT 6.2 as editor kept 3 of 14 sentences of a clean draft word for word without that check and 10 with it. |
| AI suggestions pulled Indian and American writers toward Western styles. | [Agarwal and colleagues, CHI 2025](https://arxiv.org/abs/2409.11360) | Keep dialect and non-standard choices. |
| Models recognise and prefer their own output, judges favour low-perplexity text whoever wrote it, and self-refinement improves fluency while amplifying self-bias. Self-correction works when it has reliable outside feedback. | [Panickssery and colleagues, 2024](https://arxiv.org/abs/2404.13076) · [Wataoka and colleagues, 2024](https://arxiv.org/abs/2410.21819) · [Xu and colleagues, 2024](https://arxiv.org/abs/2402.11436) · [Kamoi and colleagues, TACL 2024](https://arxiv.org/abs/2406.01297) | Step 4 uses the script, quoted spans, and a fresh reader in place of "read it again". |
| "Do not use X" fails most when the context favours X, and the rebound comes right after the negation. | [Mann and colleagues, 2025](https://arxiv.org/abs/2511.12381) · [Rana, 2026](https://arxiv.org/abs/2601.08070) (*preprint*, one model) | Each pattern names what to write, with a before and after. The banned strings sit in the check, where the script counts them. |
| New stock phrases surface once the first set is suppressed, and overused words move as clusters. | [Paech and colleagues, 2025](https://arxiv.org/abs/2510.15061) · [Galpin, Anderson, and Juzek, 2025](https://arxiv.org/abs/2506.21817) | The substitutes check, and the script's count of stand-ins that grew. |
| With more than 400 everyday authors, a few writing samples beat none, but ten added little over two, and output drifted to an average, generic tone. Samples picked by topic hurt. | [Wang and colleagues, Findings of EMNLP 2025](https://arxiv.org/abs/2509.14543) | Samples in the same register, and measured contrasts in place of "sound like this". |
| Naming the measured feature to change worked better than a generic rewrite prompt. | [Shokri and colleagues, 2025](https://arxiv.org/abs/2505.12090) | `measure.py --sample` prints the draft and the sample side by side. |
| Rates of common function words identify authors. | [Hoover, 2004, on Burrows's Delta](https://mimno.infosci.cornell.edu/info3350/readings/delta.pdf) | The voice table lists the small words used at a different rate. |
| Reading time rises with surprisal, and human creative writing carries more uncertainty than the output of 28 models. | [Shain and colleagues, PNAS 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10927576) · [Sui, 2026](https://arxiv.org/abs/2602.16162) | Information over noise. |

## 5. Signs change with the model and the year

| Finding | Source | What the skill does |
|---|---|---|
| "Delve" fell in arXiv abstracts soon after it was publicised in early 2024, while unpublicised words kept rising. | [Geng and Trotta, 2025](https://arxiv.org/abs/2502.09606) | §12 carries a date. |
| People now say the flagged words. "Delve", "meticulous", and others rose in unscripted speech after ChatGPT. | [Yakura and colleagues](https://arxiv.org/abs/2409.01754) | One listed word proves nothing. |
| Wikipedia's page now files em dash overuse, sales language, and knowledge-cutoff statements as historical. It lists newer signs: corrective framing ("should be treated as X rather than Y"), a 2026 word set, and prose with no dashes at all. It warns that fixing only the listed signs can make text harder to recognise without making it better. | [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) | §1 covers corrective framing, §8 covers comma-only prose, and the two tests work without a list. |
| In about 10,000 matched topics, about two thirds of tells were unique to one model family, and the combined rate of nine well-known tells fell 41% to 86% between a family's first and latest model. People used exclamation marks and parentheses far more than current models. | [Graphite, 2026](https://graphite.io/five-percent/research/ai-tells) (*industry*, one prompt, not peer reviewed) | The script reports text punctuated with commas and full stops alone. |
| Most linguistic signals change with the model and the text type. | [El Attar and colleagues, 2026](https://arxiv.org/abs/2606.04177) | Look for several signs together. |

## Trying the rhythm rule

| Source passage | Edited passage | What to check |
|---|---|---|
| I can cover Thursday. Only the morning, though. I’ve got a lab at two. | I can cover Thursday morning, but I’ve got a lab at two. | The offer still excludes the afternoon. The voice fits a message. |
| We invited 18 students. Twelve replied. Of those twelve, four preferred Tuesday. | We invited 18 students. Of the 12 who replied, four preferred Tuesday. | The denominator survives. The first stop gives the reader time to register the invitation count. |
| Traffic rose on Tuesday. The server failed on Wednesday. | Traffic rose on Tuesday. The server failed on Wednesday. | Joining these with “so” would invent a cause. |
| “Did she ring?” “Twice.” | “Did she ring?” “Twice.” | The fragment belongs to a speaker. Expanding it would change the exchange. |

## Gaps

- No controlled study shows that banning em dashes produces semicolons, or that banning "delve" produces "dive into". The substitutes check rests on the Antislop finding and on editors' reports.
- No study shows that readers use sentence-length variation as a cue. The rhythm numbers rest on corpus differences.
- There is little phrase-level research on commit messages and READMEs. That part of the genre notes comes from practitioners' lists.
- Sam Kriss's New York Times Magazine essay on AI prose (December 2025) is behind a paywall and was not read.
