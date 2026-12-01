#!/usr/bin/env python3
"""Measure a draft for Humanizer.

Counts what is hard to judge by eye: how even the rhythm is, where watched
patterns sit, how far a draft is from the writer's own sample, and whether a
rewrite kept the original's facts.

    python3 scripts/measure.py draft.md
    python3 scripts/measure.py draft.md --sample my-writing.md
    python3 scripts/measure.py rewrite.md --against original.md
    cat draft.md | python3 scripts/measure.py -

Standard library only. The numbers direct an editor's attention. They do not
say who or what wrote a text, and no number here is a target to hit.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

# ---------------------------------------------------------------------------
# Reading the text
# ---------------------------------------------------------------------------

ABBREVIATIONS = (
    "Mr. Mrs. Ms. Dr. Prof. Sr. Jr. St. vs. etc. e.g. i.e. cf. approx. No. Fig. "
    "Inc. Ltd. Co. U.S. U.K. a.m. p.m. Jan. Feb. Mar. Apr. Jun. Jul. Aug. Sep. "
    "Sept. Oct. Nov. Dec."
).split()
DOT = "\u2024"  # stands in for a full stop that does not end a sentence

WORD = re.compile(r"[^\W_]+(?:['\u2019][^\W\d_]+)?")
SENTENCE_END = re.compile(r"(?<=[.!?])[\"'\u201d\u2019)\]]*\s+(?=[\"'\u201c\u2018(\[]?[A-Z0-9])")


def blank(match: re.Match[str]) -> str:
    """Replace a span with spaces but keep its line breaks, so line numbers hold."""
    return re.sub(r"[^\n]", " ", match.group(0))


def strip_non_prose(text: str) -> str:
    """Blank out metadata, code, link targets and URLs. Line numbers stay the same."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"\A---\n.*?\n---\n", blank, text, flags=re.DOTALL)
    text = re.sub(r"(?ms)^(```|~~~).*?^\1[^\n]*$", blank, text)
    text = re.sub(r"`[^`\n]+`", blank, text)
    text = re.sub(r"\]\([^)\n]*\)", lambda m: "]" + " " * (len(m.group(0)) - 1), text)
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.DOTALL)
    text = re.sub(r"https?://\S+", blank, text)
    return text


def block_kind(first_line: str) -> str:
    stripped = first_line.lstrip("> ").lstrip()
    if stripped.startswith("#"):
        return "heading"
    if stripped.startswith("|"):
        return "table"
    if re.match(r"(?:[-*+]|\d+[.)])\s", stripped):
        return "list"
    if re.fullmatch(r"(?:-{3,}|\*{3,}|_{3,})", stripped):
        return "rule"
    return "prose"


def blocks(text: str) -> list[dict]:
    """Split cleaned text into blocks. Each has a kind, a first line number and its text."""
    found: list[dict] = []
    current: list[str] = []
    start = 0
    lines = text.split("\n")
    for number, line in enumerate(lines + [""], start=1):
        bare = line.strip().lstrip(">").strip()
        heading = bare.startswith("#")
        if (not bare or heading) and current:
            found.append({"kind": block_kind(current[0]), "line": start, "text": "\n".join(current)})
            current = []
        if heading:
            found.append({"kind": "heading", "line": number, "text": line})
        elif bare:
            if not current:
                start = number
            current.append(line)
    return found


def plain(block_text: str) -> str:
    """Drop quote markers, list markers and emphasis marks from a block."""
    lines = []
    for line in block_text.split("\n"):
        line = re.sub(r"^\s*(?:>\s*)+", "", line)
        line = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line)
        lines.append(line)
    return re.sub(r"[*_]{1,3}", "", " ".join(lines)).strip()


def sentences(paragraph: str) -> list[str]:
    protected = paragraph
    for abbreviation in ABBREVIATIONS:
        protected = protected.replace(abbreviation, abbreviation.replace(".", DOT))
    protected = re.sub(r"\b([A-Z])\.(?=\s+[A-Z])", lambda m: m.group(1) + DOT, protected)
    parts = [part.replace(DOT, ".").strip() for part in SENTENCE_END.split(protected)]
    return [part for part in parts if WORD.search(part)]


def words(text: str) -> list[str]:
    return WORD.findall(text)


# ---------------------------------------------------------------------------
# Rhythm and voice
# ---------------------------------------------------------------------------

CONNECTIVE_OPENERS = (
    "additionally", "moreover", "furthermore", "however", "ultimately", "overall",
    "importantly", "notably", "indeed", "consequently", "thus", "therefore", "hence",
    "in conclusion", "in summary", "in addition", "in essence", "in short",
    "that said", "as a result", "on the other hand", "at the same time",
    "by contrast", "in contrast", "similarly", "likewise", "crucially", "essentially",
)
FUNCTION_WORDS = (
    "a about after all also although an and any are as at be because been but by can "
    "could did do does even every for from had has have he her his how i if in into is "
    "it its just like may me might more most much my no not of on one only or our out "
    "over she should so some such than that the their them then there these they this "
    "those though to too up very was we were what when where which while who why will "
    "with would you your"
).split()
FUNCTION_SET = set(FUNCTION_WORDS)
NOT_PARTICIPLES = {
    "including", "during", "according", "regarding", "something", "anything", "nothing",
    "everything", "morning", "evening", "following", "concerning", "considering",
    "depending", "excluding", "barring", "pending",
}
NOMINAL = re.compile(r"[a-z]{4,}(?:tion|sion|ment|ness|ity|ance|ence|ism)s?$")


def per_thousand(count: int, total: int) -> float:
    return round(1000 * count / total, 1) if total else 0.0


def spread(values: list[int]) -> tuple[float, float, float]:
    """Mean, standard deviation, and their ratio (the coefficient of variation)."""
    if not values:
        return 0.0, 0.0, 0.0
    mean = statistics.fmean(values)
    deviation = statistics.pstdev(values) if len(values) > 1 else 0.0
    return round(mean, 1), round(deviation, 1), round(deviation / mean, 2) if mean else 0.0


def longest_run(flags: list[bool]) -> tuple[int, int]:
    """Length and start index of the longest run of true values."""
    best = (0, 0)
    start = None
    for index, flag in enumerate(flags + [False]):
        if flag and start is None:
            start = index
        elif not flag and start is not None:
            if index - start > best[0]:
                best = (index - start, start)
            start = None
    return best


def skeleton(sentence: str) -> str:
    """Keep the function words, turn each run of other words into a blank.

    "A career can look promising and fail" and "A skill can take years and
    remain useless" share the skeleton "a _ can _ and _". Repeats show a
    sentence template reused with the content swapped.
    """
    shape: list[str] = []
    for token in words(sentence.lower()):
        item = token if token in FUNCTION_SET else "_"
        if item != "_" or not shape or shape[-1] != "_":
            shape.append(item)
    return " ".join(shape)


def profile(text: str) -> dict:
    """Numbers that describe rhythm and voice. Prose paragraphs only."""
    prose = [block for block in blocks(strip_non_prose(text)) if block["kind"] == "prose"]
    paragraphs = [(block["line"], sentences(plain(block["text"]))) for block in prose]
    paragraphs = [(line, parts) for line, parts in paragraphs if parts]
    listed = [(line, sentence) for line, parts in paragraphs for sentence in parts]
    all_sentences = [sentence for _, sentence in listed]
    lengths = [len(words(sentence)) for sentence in all_sentences]
    tokens = [token.lower() for sentence in all_sentences for token in words(sentence)]
    joined = " ".join(all_sentences)
    total = len(tokens)

    mean, deviation, variation = spread(lengths)
    steps = [abs(a - b) for a, b in zip(lengths, lengths[1:])]
    same_size = [abs(a - b) <= max(2, round(0.15 * max(a, b))) for a, b in zip(lengths, lengths[1:])]
    run, run_start = longest_run(same_size)
    short_run, short_start = longest_run([length <= 5 for length in lengths])

    closers = 0
    judged = 0
    for _, parts in paragraphs:
        sizes = [len(words(part)) for part in parts]
        if len(sizes) >= 3:
            judged += 1
            if sizes[-1] == min(sizes) and sizes[-1] <= 10:
                closers += 1

    short_openers = sum(
        1 for _, parts in paragraphs if len(parts) >= 2 and len(words(parts[0])) <= 5)
    openers = [sentence.lower() for sentence in all_sentences]
    connective = sum(
        1 for sentence in openers
        if any(re.match(rf"{re.escape(opener)}\b", sentence) for opener in CONNECTIVE_OPENERS)
    )
    conjunction = sum(1 for sentence in openers if re.match(r"(?:and|but|so|or|yet)\b", sentence))
    tails = sum(
        1 for sentence in all_sentences
        if any(word.lower() not in NOT_PARTICIPLES for word in re.findall(r", (\w{3,}ing)\b", sentence))
    )
    counts = Counter(tokens)
    stems = Counter(re.split(r"['\u2019]", token)[0] for token in tokens)  # "I'm" counts as "i"
    paragraph_sizes = [len(parts) for _, parts in paragraphs]
    paragraph_mean, _, paragraph_variation = spread(paragraph_sizes)

    return {
        "words": total,
        "sentences": len(lengths),
        "paragraphs": len(paragraphs),
        "sentence_mean": mean,
        "sentence_sd": deviation,
        "sentence_cv": variation,
        "neighbour_step": round(statistics.fmean(steps), 1) if steps else 0.0,
        "mid_band_pct": round(100 * sum(1 for n in lengths if 8 <= n <= 20) / len(lengths)) if lengths else 0,
        "same_size_run": run + 1 if run else 0,
        "same_size_run_line": listed[run_start][0] if run else None,
        "short_run": short_run,
        "short_run_line": listed[short_start][0] if short_run else None,
        "paragraph_mean": paragraph_mean,
        "paragraph_cv": paragraph_variation,
        "one_sentence_paragraphs": sum(1 for size in paragraph_sizes if size == 1),
        "short_closers": closers,
        "short_openers": short_openers,
        "paragraphs_judged_for_closers": judged,
        "connective_openers_pct": round(100 * connective / len(lengths), 1) if lengths else 0.0,
        "conjunction_openers_pct": round(100 * conjunction / len(lengths), 1) if lengths else 0.0,
        "participle_tails_pct": round(100 * tails / len(lengths), 1) if lengths else 0.0,
        "word_length": round(statistics.fmean(len(token) for token in tokens), 2) if tokens else 0.0,
        "nominalisations": per_thousand(sum(1 for token in tokens if NOMINAL.search(token)), total),
        "contractions": per_thousand(sum(1 for token in tokens if "'" in token or "\u2019" in token), total),
        "first_person": per_thousand(sum(counts[w] for w in ("i", "me", "my", "we", "us", "our")) + sum(
            count for token, count in counts.items() if re.match(r"(?:i|we)['\u2019]", token)), total),
        "second_person": per_thousand(sum(counts[w] for w in ("you", "your")) + sum(
            count for token, count in counts.items() if re.match(r"you['\u2019]", token)), total),
        "commas_per_sentence": round(joined.count(",") / len(lengths), 2) if lengths else 0.0,
        "dashes": per_thousand(len(re.findall(r"[\u2014\u2013]|\s--\s", joined)), total),
        "semicolons": per_thousand(joined.count(";"), total),
        "colons": per_thousand(len(re.findall(r":(?=\s)", joined)), total),
        "parentheses": per_thousand(joined.count("("), total),
        "questions": per_thousand(joined.count("?"), total),
        "exclamations": per_thousand(joined.count("!"), total),
        "function_words": {word: per_thousand(stems[word], total) for word in FUNCTION_WORDS},
        "_listed": listed,
    }


def repeated_shapes(listed: list[tuple[int, str]]) -> list[dict]:
    """Sentence skeletons used three times, or twice within three sentences."""
    seen: dict[str, list[int]] = {}
    for index, (_, sentence) in enumerate(listed):
        shape = skeleton(sentence)
        parts = shape.split()
        if len(parts) >= 4 and sum(1 for part in parts if part != "_") >= 2:
            seen.setdefault(shape, []).append(index)
    found = []
    for shape, indexes in seen.items():
        close = any(b - a <= 3 for a, b in zip(indexes, indexes[1:]))
        if len(indexes) >= 3 or (len(indexes) == 2 and close):
            found.append({"shape": shape, "lines": [listed[i][0] for i in indexes], "count": len(indexes)})
    return sorted(found, key=lambda item: -item["count"])


RHYTHM_NOTES = (
    # (test, note). Thresholds are rough guides from corpus studies; see references/research.md.
    (lambda p: p["sentences"] >= 10 and p["sentence_cv"] < 0.35,
     "Sentence lengths bunch together. Look for one thought chopped into equal beats. "
     "Do not join separate facts to fix this: a join can invent a cause."),
    (lambda p: p["same_size_run"] >= 4,
     "A run of {same_size_run} same-size sentences starts at line {same_size_run_line}."),
    (lambda p: p["short_run"] >= 3,
     "A run of {short_run} very short sentences starts at line {short_run_line}. Check for staged fragments (\u00a72)."),
    (lambda p: p["paragraphs_judged_for_closers"] >= 3
     and p["short_closers"] / p["paragraphs_judged_for_closers"] >= 0.5,
     "{short_closers} of {paragraphs_judged_for_closers} paragraphs end on their shortest sentence. "
     "Check each for a closer that repeats the paragraph (\u00a72)."),
    (lambda p: p["paragraphs"] >= 4 and p["paragraph_cv"] < 0.25,
     "Paragraphs are all about the same size. Break where the subject changes, not every few sentences."),
    (lambda p: p["words"] >= 300 and not any(
        p[mark] for mark in ("dashes", "semicolons", "colons", "parentheses", "questions", "exclamations")),
     "Only commas and full stops in {words} words: no colon, parenthesis, question, or dash. Newer models "
     "often punctuate this evenly (\u00a78). Leave it if it suits the text."),
    (lambda p: p["sentences"] >= 12 and p["mid_band_pct"] >= 90,
     "{mid_band_pct}% of sentences are 8 to 20 words long, so none is short or long."),
    (lambda p: p["short_openers"] >= 2,
     "{short_openers} paragraphs open on a sentence of five words or fewer. Check each for a signpost "
     "that announces the paragraph (\u00a74) and keep the ones that state a fact."),
    (lambda p: p["sentences"] >= 8 and p["connective_openers_pct"] >= 15,
     "{connective_openers_pct}% of sentences open with a connective such as However or Additionally."),
    (lambda p: p["sentences"] >= 8 and p["participle_tails_pct"] >= 20,
     "{participle_tails_pct}% of sentences carry a trailing -ing phrase after a comma (\u00a715)."),
    (lambda p: p["words"] >= 150 and p["nominalisations"] >= 60,
     "Noun-heavy: {nominalisations} abstract nouns in -tion, -ment, -ity per 1,000 words. "
     "Turn the ones that hide an action back into verbs (\u00a711)."),
)


def rhythm_notes(measured: dict) -> list[str]:
    return [note.format(**measured) for test, note in RHYTHM_NOTES if test(measured)]


# ---------------------------------------------------------------------------
# Watched patterns
# ---------------------------------------------------------------------------

def phrases(*items: str) -> str:
    return r"\b(?:" + "|".join(items) + r")\b"


A = r"['\u2019]"  # straight or curly apostrophe
# Each entry: pattern number in SKILL.md, short name, regular expression.
# Names must match the SKILL.md headings; test_measure.py checks this.
PATTERNS: list[tuple[int, str, str]] = [
    (1, "Not X but Y", rf"\bnot (?:just|only|merely|simply)\b[^.?!\n]{{0,90}}\b(?:but|it{A}s|it is)\b"),
    (1, "Not X but Y", rf"\b(?:is|was|are|were)(?:n{A}t| not) (?:just|only|merely|simply|about)\b"),
    (1, "Not X but Y", rf"\b(?:it|this|that){A}?s? (?:is )?not\b[^.?!\n]{{2,60}}[,;.\u2014\u2013]\s*(?:it|this|that){A}?s\b"),
    (1, "Not X but Y", rf"\b(?:does not|doesn{A}t|did not|didn{A}t) mean\b[^.?!\n]*[.?!]\s+(?:It|This|That) means\b"),
    (1, "Not X but Y", r"\bnot because\b[^.?!\n]{0,90}\bbut because\b"),
    (1, "Not X but Y", rf"\b(?:do|does|did)(?: not|n{A}t) (?:make|mean|imply|suggest|prove|show)\b[^.?!\n]*[.?!]\s+"
        r"(?:They|It|This|These|That) (?:reveal|show|mean|suggest|point|make)s?\b"),
    (1, "Not X but Y", r"\b(?:less about\b[^.?!\n]{0,60}\bmore about|more than just)\b"),
    (1, "Not X but Y", r", no (?:\w+ing|\w+ (?:needed|required))[.!]"),
    (1, "Not X but Y", r"\b(?:not simply|rather than (?:merely|simply|just)|less like an? [^.?!\n]{1,40} and more like|"
        r"should be (?:treated|seen|understood) as [^.?!\n]{1,60} rather than|no \w+, no \w+, just|"
        r"(?:alone|by itself|on its own) do(?:es)? not (?:establish|prove|show|mean|settle)|"
        r"do(?:es)? not by itself|rather than relying on)\b"),
    (2, "One-line closers and dramatic fragments", phrases(
        "that is the real win", rf"that{A}s the real win", "let that sink in", "read that again",
        "that distinction matters", "the message was clear", "this shows the importance",
        "it was a lesson in", rf"and that{A}s okay", "that changes everything", "full stop",
        rf"that{A}s the point", "and that makes all the difference", "so, to answer your question", rf"that{A}s it\. that{A}s the")),
    (2, "One-line closers and dramatic fragments", r"(?m)^\s*(?:Overall|Ultimately|In the end|At the end of the day),"),
    (2, "One-line closers and dramatic fragments", r"\b\w+\. \w+\. \w+\.(?= |$)"),
    (3, "Sayings that sound deep", phrases(
        "the real question is", "at its core", "what really matters", "the deeper issue",
        "the heart of the matter", "the language of", "the currency of", "the architecture of",
        "becomes a trap", "fundamentally", "matters because")),
    (4, "Staged run-up before the point", phrases(
        rf"let{A}s dive in(?:to)?", rf"let{A}s explore", rf"let{A}s break (?:this|it) down",
        rf"here{A}s what you need to know", rf"now let{A}s look at", "without further ado",
        rf"here{A}s the thing", "the thing is", rf"let{A}s be honest", "real talk",
        r"the (?:hard|hardest|tricky|trickiest|interesting|important|best|worst|real|new|slow|fun|biggest) part(?: is| was)?",
        "the part (?:that|worth)", "think of it as", r"but the biggest \w+ is",
        r"(?:two|three|four|five) \w+ (?:shape|drive|define|stand out)", "another dimension")),
    (4, "Staged run-up before the point", r"(?m)^(?:Start|Begin) with [^.?!\n]{3,40}\.(?= )|^(?:Consider|Take) [^.?!\n]{3,30}\.(?= )"),
    (4, "Staged run-up before the point", r"(?:^|[.!?]\s+)(?:Honestly|Look|And the \w+(?: \w+)?|The (?:result|catch|upside|kicker|twist|verdict))\?"),
    (5, "Arguing with no one", phrases(
        rf"this isn{A}t (?:mainly |really |just )?about", rf"i{A}m not saying", "to be clear",
        rf"don{A}t get me wrong", "this is not to say", "a tempting approach would be",
        "one might be tempted to", "an obvious approach would be", "it would be easy to just")),
    (6, "Forced triads", r"\b\w+(?: \w+)?, \w+(?: \w+)?,? and \w+(?: \w+)?\b"),
    (8, "Dashes as the universal connector", r"[\u2014\u2013]|\s--\s"),
    (9, "Stacked qualifiers", phrases(
        "could potentially", "might arguably", "it could be argued", "in some cases it may",
        "may potentially", "could possibly", "this is an inference")),
    (10, "Hyphenated pairs everywhere", r"\b(?:is|are|was|were|be|been|remains?|stays?|seems?) (?:\w+ )?(?:high-quality|well-known|well-documented|long-term|real-time|client-facing|user-friendly|cutting-edge|well-established|data-driven)\b"),
    (11, "Missing subjects and nouns doing a verb's work", r"(?:^|[.!?]\s+)No [^.?!\n]{3,40} (?:needed|required|necessary)\."),
    (11, "Missing subjects and nouns doing a verb's work", phrases(
        r"the (?:implementation|utili[sz]ation|establishment|introduction|adoption|optimi[sz]ation|facilitation) of",
        "a reduction in", "an increase in", r"provides? an? (?:explanation|overview|description) of",
        r"ha(?:s|ve) the ability to", r"resulted in an? \w+ (?:in|of)")),
    (12, "Overused AI words", phrases(
        "additionally", r"align(?:s|ed|ing)? with", "bolster(?:s|ed|ing)?", "comprehensive", "crucial",
        "deep dive", "delv(?:e|es|ed|ing)", "dependable", "enduring", "foster(?:s|ed|ing)?", "furthermore",
        "garner(?:s|ed|ing)?", "genuinely", "interplay", "intricate", "intricacies",
        "leverag(?:e|es|ed|ing)", "meticulous(?:ly)?", "multifaceted", "pivotal", r"(?<!said )(?<!asked )(?<!spoke )quietly",
        "showcas(?:e|es|ed|ing)", "tapestry", "testament", "underscor(?:e|es|ed|ing)",
        "utili[sz](?:e|es|ed|ing)", "vibrant", "landscape", "robust")),
    (13, "Inflated significance", phrases(
        "stands as a testament", "pivotal moment", "crucial moment", "plays a (?:key|crucial|vital|pivotal) role",
        "underscores (?:its|the) importance", "reflects a broader", "lasting legacy", "enduring legacy",
        "setting the stage for", "evolving landscape", "indelible mark", "despite these challenges",
        "continues to thrive", "the future looks bright", "exciting times", "a step in the right direction")),
    (14, "Vague connection or association", phrases("associated with", "in association with", "in connection with")),
    (15, "Shallow -ing phrases", r", (?:highlighting|underscoring|emphasizing|emphasising|ensuring|reflecting|symbolizing|symbolising|contributing to|cultivating|fostering|encompassing|showcasing|demonstrating|illustrating|signaling|signalling)\b"),
    (16, "Sales language", phrases(
        "nestled", "in the heart of", "breathtaking", "must-visit", "must-see", "stunning", "renowned",
        "diverse array", "rich (?:cultural|history|heritage|tradition|tapestry)", "hidden gem",
        "natural beauty", "commitment to", "seamless(?:ly)?", "without sacrificing",
        rf"in today{A}s fast-paced world")),
    (17, "Borrowed authority", phrases(
        "experts (?:argue|believe|say|agree)", "observers have", "industry reports", "some critics",
        "several publications", "studies show", "research suggests", "active social media presence")),
    (18, "Avoiding is, are, and has", phrases("serves? as", "stands? as", "functions? as", "boasts?")),
    (19, "Bold as decoration", r"(?m)^\s*(?:[-*+]|\d+[.)])\s+\*\*[^*\n]+\*\*:?"),
    (20, "Decorative headings", r"(?m)^#{2,6}\s+(?:\W*[A-Z][\w'-]*:?\s+)+(?:(?:and|of|the|for|to|in|a|an|or|on|with)\s+)*[A-Z][\w'-]*[?!:.]?\s*$"),
    (20, "Decorative headings", "[\U0001F300-\U0001FAFF\u2600-\u27bf\u2b50\u2192]"),
    (22, "Chatbot residue", phrases(
        "i hope this (?:\\w+ )?helps", "great question", rf"you{A}re absolutely right", "would you like me to",
        "want me to", "should i continue", rf"let me know if you{A}d like", rf"here(?: is|{A}s) (?:a|an|the|your)\b[^.\n]{{0,40}}:")),
    (22, "Chatbot residue", r"(?m)^\s*(?:Certainly|Of course|Sure|Absolutely)!"),
    (22, "Chatbot residue", r"i hope this (?:message|email) finds you well|\[Your Name\]|\b\d{4}-XX-XX\b|contentReference\[oaicite"),
    (23, "Knowledge-limit disclaimers and guesses", phrases(
        "as of my (?:last|latest)", "up to my last training", "specific details (?:are|is) limited",
        "based on available information", "not publicly available", "not widely documented",
        "maintains a low profile", "it is believed that")),
    (25, "Writing about the document instead of its subject", phrases(
        "the table below", "this section (?:covers|describes|outlines|is organized)", "was added to replace",
        "compiled from", "generated from", "as mentioned (?:above|earlier)", "in this (?:article|post|guide), we",
        "improved (?:the )?clarity", "while preserving the original meaning")),
    (27, "Saying one thing several ways", phrases(
        "in other words", "put simply", "simply put", "in short", "to put it another way", "that is to say")),
    # Number 0 marks a genre list from references/genres.md, not a numbered pattern.
    (0, "Stock email and post phrases (see references/genres.md)", phrases(
        "incredibly (?:proud|talented)", "passionate about",
        rf"let{A}s connect", "thank you for your understanding", "the biggest unlock",
        "thrilled to (?:announce|share)", "excited to (?:announce|share)")),
    (0, "Stock fiction (see references/genres.md)", phrases(
        "elara", "kael", "lyra", "aldric", "eldoria", "oakhaven", "barely above a whisper", "took a deep breath",
        "heart pound(?:ed|ing)", "voice steady", "brow furrowed", "eyes never leaving", "casting long shadows",
        "the air was thick with", "dust motes", "hues of", "thrummed", "maybe, just maybe",
        "for now, that was enough", "was only just beginning", "a breath (?:she|he|they) didn(?:'|\u2019)t know")),
]
WEAK_ALONE = {6, 8, 9, 10, 11, 14, 18}


def around(text: str, start: int, end: int, margin: int = 30) -> str:
    """The match with a few whole words on each side."""
    floor = text.rfind("\n", 0, start) + 1
    ceiling = text.find("\n", end)
    ceiling = len(text) if ceiling == -1 else ceiling
    left = max(floor, start - margin)
    right = min(ceiling, end + margin)
    while left > floor and not text[left - 1].isspace():
        left -= 1
    while right < ceiling and not text[right].isspace():
        right += 1
    return " ".join(text[left:right].split())


def find_patterns(text: str) -> list[dict]:
    clean = strip_non_prose(text)
    found: list[dict] = []
    taken: dict[int, list[tuple[int, int]]] = {}
    for number, name, expression in PATTERNS:
        for match in re.finditer(expression, clean, flags=re.IGNORECASE if number != 20 else 0):
            line = clean.count("\n", 0, match.start()) + 1
            spans = taken.setdefault(number, [])
            if any(match.start() < end and start < match.end() for start, end in spans):
                continue  # two forms of one pattern matched the same words
            spans.append((match.start(), match.end()))
            if number == 6 and re.search(r", (\w+),? and \1$", match.group(0)):
                continue  # "again and again" is a repeat, not a list
            parts = re.split(r",? and |, ", match.group(0)) if number == 6 else []
            if parts and all(part[:1].isupper() for part in parts):
                continue  # "Diamond, McQuade and Qian" is a list of names
            if len(parts) == 3 and parts[1].istitle() and not parts[0].istitle():
                continue  # "our lead engineer, Odile Marchetti, and the team" names one person
            excerpt = around(clean, match.start(), match.end())
            found.append({"pattern": number, "name": name, "line": line, "text": excerpt})
    found.extend(structural_patterns(clean))
    return sorted(found, key=lambda item: (item["pattern"], item["line"]))


def structural_patterns(clean: str) -> list[dict]:
    """Tells that sit in the layout: repeated openings and a heading echoed below it."""
    found: list[dict] = []
    all_blocks = blocks(clean)
    listed = [
        (block["line"], sentence)
        for block in all_blocks if block["kind"] == "prose"
        for sentence in sentences(plain(block["text"]))
    ]
    firsts = [(words(sentence) or [""])[0].lower() for _, sentence in listed]
    index = 0
    while index < len(firsts):
        end = index
        while end + 1 < len(firsts) and firsts[end + 1] == firsts[index]:
            end += 1
        needed = 4 if firsts[index] in ("the", "a") else 3
        if end - index + 1 >= needed:
            found.append({
                "pattern": 7, "name": "Repeated sentence openings", "line": listed[index][0],
                "text": f"{end - index + 1} sentences in a row open with \"{firsts[index].capitalize()}\"",
            })
        index = end + 1
    for heading, following in zip(all_blocks, all_blocks[1:]):
        if heading["kind"] == "heading" and following["kind"] == "prose":
            text = " ".join(plain(following["text"]).split())
            if len(words(text)) <= 4 and not text.endswith(":"):  # "Install with:" leads into a block
                found.append({
                    "pattern": 24, "name": "A heading repeated in the first sentence",
                    "line": following["line"], "text": text,
                })
    return found


# ---------------------------------------------------------------------------
# Facts kept between an original and its rewrite
# ---------------------------------------------------------------------------

UNITS = {word: value for value, word in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {word: 10 * value for value, word in enumerate(
    "twenty thirty forty fifty sixty seventy eighty ninety".split(), start=2)}
SCALES = {"hundred": 100, "thousand": 1000, "million": 10 ** 6, "billion": 10 ** 9}
CALENDAR = set(
    "monday tuesday wednesday thursday friday saturday sunday january february march april "
    "may june july august september october november december".split())


PRONOUN_FORMS = {"he": ("he", "him", "his", "himself"), "she": ("she", "her", "hers", "herself")}


def normal_number(raw: str) -> str:
    try:
        value = Decimal(raw.replace(",", "")).normalize()
    except InvalidOperation:
        return raw
    return format(value, "f")


def spelled_numbers(text: str) -> set[str]:
    """Numbers written as words. A lone "one" is skipped because it is usually a pronoun."""
    found: set[str] = set()
    total = current = 0
    length = 0
    lone_one = False

    def close() -> None:
        nonlocal total, current, length, lone_one
        if length and not lone_one:
            found.add(str(total + current))
        total = current = length = 0
        lone_one = False

    for token in re.findall(r"[a-z]+|[^a-z\s]", text.lower().replace("-", " ")):
        if token in UNITS or token in TENS:
            current += UNITS.get(token, TENS.get(token, 0))
            lone_one = token == "one" and length == 0
            length += 1
        elif token in SCALES and (length or token == "hundred"):
            current = max(current, 1) * SCALES[token]
            if SCALES[token] >= 1000:
                total, current = total + current, 0
            lone_one = False
            length += 1
        elif token == "and" and length:
            continue
        else:
            close()
    close()
    return found


def facts(text: str) -> dict[str, set[str]]:
    """The checkable details in a text: numbers, names, quotations, and literal strings."""
    literals = set(re.findall(r"`([^`\n]+)`", text)) | set(re.findall(r"https?://[^\s)>\]]+", text))
    clean = strip_non_prose(text)
    clean = re.sub(r"(?m)^\s*(?:>\s*)*\d+[.)]\s", " ", clean)
    literals |= set(re.findall(r"\b[\w-]+\.[A-Za-z][A-Za-z0-9]{1,4}\b", clean))
    literals |= set(re.findall(r"\b[A-Za-z]+_[\w]+\b", clean))

    numbers = {normal_number(raw) for raw in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", clean)}
    numbers |= spelled_numbers(clean)

    # A citation such as "(Diamond et al., 2019)" must survive exactly as written.
    literals |= {" ".join(found.split()) for found in re.findall(r"\([^()\n]{0,60}\b(?:1[5-9]|20)\d{2}[a-z]?[^()\n]{0,20}\)", clean)}

    quotes = set()
    for quote in re.findall(r"[\"\u201c]([^\"\u201c\u201d\n]{6,300})[\"\u201d]", clean):
        if len(quote.split()) >= 2:
            quotes.add(squash(quote))

    names: set[str] = set()
    unlabelled = re.sub(r"(?m)^(\s*(?:>\s*)*(?:[-*+]|\d+[.)])\s+)\*\*[^*\n]+\*\*:?", r"\1", clean)
    for block in blocks(unlabelled):
        if block["kind"] == "heading":
            continue
        for sentence in sentences(plain(block["text"])):
            tokens = re.findall(r"[^\W\d_][\w'\u2019-]*", sentence)
            for position, token in enumerate(tokens):
                bare = re.sub(r"['\u2019]s$", "", token)
                acronym = len(bare) > 1 and (bare.isupper() or re.search(r"[a-z][A-Z]", bare))
                capital = bare[0].isupper() and bare not in ("I",) and not re.match(r"I['\u2019]", token)
                follower = tokens[position + 1] if position + 1 < len(tokens) else ""
                followed = (
                    follower[:1].isupper() and not re.match(r"I(?:['\u2019]|$)", follower)
                    and bare.lower() not in FUNCTION_SET
                )
                if acronym or (capital and (position > 0 or followed)):
                    names.add(bare)
    names |= {word.capitalize() for word in words(clean.lower()) if word in CALENDAR and word != "may"}
    return {"numbers": numbers, "names": names, "quotes": quotes, "literals": literals}


def squash(text: str) -> str:
    text = text.lower().replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"[^a-z0-9' ]+", " ", text).strip().replace("  ", " ")


def compare_facts(original: str, rewrite: str) -> dict:
    before, after = facts(original), facts(rewrite)
    def holds(text: str, name: str) -> bool:
        return re.search(rf"(?<!\w){re.escape(name)}(?!\w)", text, flags=re.IGNORECASE) is not None

    after_text, before_text = squash(rewrite), squash(original)
    missing: list[str] = []
    added: list[str] = []
    for number in sorted(before["numbers"] - after["numbers"]):
        missing.append(f"number {number}")
    for number in sorted(after["numbers"] - before["numbers"]):
        added.append(f"number {number}")
    for name in sorted(before["names"]):
        if not holds(rewrite, name):
            missing.append(f"name {name}")
    for name in sorted(after["names"]):
        if not holds(original, name):
            added.append(f"name {name}")
    for quote in sorted(before["quotes"]):
        if quote not in after_text:
            missing.append(f'quotation "{quote[:60]}"')
    for quote in sorted(after["quotes"]):
        if quote not in before_text:
            added.append(f'quotation "{quote[:60]}"')
    flat = " ".join(rewrite.split())
    for literal in sorted(before["literals"]):
        if literal not in rewrite and literal not in flat:
            missing.append(f"literal {literal}")
    for pronoun in ("he", "she"):
        # A rewrite that turns "Odile does" into "she does" has guessed something the writer never said.
        if holds(rewrite, pronoun) and not any(holds(original, form) for form in PRONOUN_FORMS[pronoun]):
            added.append(f'pronoun "{pronoun}" (the original never says it)')
    total = sum(len(group) for group in before.values())
    return {"checked": total, "missing": missing, "added": added}


def stems(text: str) -> set[str]:
    """Content words, roughly stemmed, so "moves" and "moving" count as one."""
    found = set()
    for word in words(text.lower()):
        word = re.split(r"['\u2019]", word)[0]  # "tomorrow's" counts as "tomorrow"
        if word in FUNCTION_SET or len(word) < 3 or word.isdigit():
            continue
        found.add(re.sub(r"(?:ing|ed|es|ly|s)$", "", word) if len(word) > 5 else word)
    return found


def cuts(original: str, rewrite: str) -> dict:
    """Original sentences whose content words are mostly or partly gone from the rewrite.

    A cut is often right. This list exists so that each one is a decision:
    the reader may have lost a position, a limit, or an acknowledgement.
    """
    kept = stems(strip_non_prose(rewrite))
    listed = [
        (block["line"], sentence)
        for block in blocks(strip_non_prose(original)) if block["kind"] in ("prose", "list")
        for sentence in sentences(plain(block["text"]))
    ]
    found = []
    for line, sentence in listed:
        content = stems(sentence)
        lost = sorted(content - kept)
        if len(content) < 3 or not lost:
            continue
        share = len(lost) / len(content)
        if share >= 0.6:
            found.append({"kind": "cut", "line": line, "text": sentence, "lost": lost})
        elif share >= 0.15 and len(lost) >= 2:
            found.append({"kind": "thinned", "line": line, "text": sentence, "lost": lost})
    return {"sentences": len(listed), "changed": found, "reworded": reworded(listed, found, rewrite)}


def reworded(listed: list[tuple[int, str]], cut_or_thinned: list[dict], rewrite: str) -> dict:
    """Original sentences that were changed although no watched phrase sits in them.

    Some of these failed the swap test or the guess test, which no list can see.
    The rest were sound, and a sound sentence should come back word for word.
    """
    def flat(text: str) -> str:
        text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
        return " ".join(re.sub(r"[*_`]", "", text).split())

    whole = flat(plain(strip_non_prose(rewrite)))
    gone = {item["text"] for item in cut_or_thinned if item["kind"] == "cut"}
    kept = 0
    unexplained = []
    for line, sentence in listed:
        if flat(sentence) in whole:
            kept += 1
        elif sentence not in gone and not find_patterns(sentence):
            unexplained.append({"line": line, "text": sentence})
    return {"kept": kept, "unexplained": unexplained}


SUBSTITUTES = (
    # (label, expression). Each is a common stand-in for a pattern an edit removed.
    ("semicolons", r";"),
    ("colons", r":(?=\s)"),
    ("parentheses", r"\("),
    ('"rather than" / "instead of"', r"\b(?:rather than|instead of)\b"),
    ('"X, not Y"', r", not\b"),
    ("questions", r"\?"),
    ("sentences opening And/But/So", r"(?:^|[.!?]\s+)(?:And|But|So)\b"),
)


def substitutes(original: str, rewrite: str) -> list[dict]:
    """Stand-ins that became at least twice as frequent in the rewrite.

    Removing a habit often moves it: dashes come back as semicolons, and
    "not X but Y" comes back as "rather than". Rates are per 1,000 words.
    """
    before, after = strip_non_prose(original), strip_non_prose(rewrite)
    before_words, after_words = len(words(before)), len(words(after))
    grown = []
    for label, expression in SUBSTITUTES:
        count = len(re.findall(expression, after))
        was = per_thousand(len(re.findall(expression, before)), before_words)
        now = per_thousand(count, after_words)
        if count >= 3 and now >= 2 * was and now - was >= 4:
            grown.append({"what": label, "before": was, "after": now, "count": count})
    return grown


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

VOICE_ROWS = (
    ("sentence_mean", "words per sentence"),
    ("sentence_sd", "sentence length spread (SD)"),
    ("paragraph_mean", "sentences per paragraph"),
    ("commas_per_sentence", "commas per sentence"),
    ("contractions", "contractions per 1,000 words"),
    ("first_person", "I/we words per 1,000"),
    ("second_person", "you/your per 1,000"),
    ("conjunction_openers_pct", "% sentences opening And/But/So"),
    ("connective_openers_pct", "% sentences opening However/Additionally"),
    ("dashes", "dashes per 1,000"),
    ("semicolons", "semicolons per 1,000"),
    ("colons", "colons per 1,000"),
    ("parentheses", "parentheses per 1,000"),
    ("questions", "question marks per 1,000"),
    ("exclamations", "exclamation marks per 1,000"),
    ("word_length", "letters per word"),
)


def voice_gap(draft: dict, sample: dict) -> dict:
    rows = [{"measure": label, "draft": draft[key], "sample": sample[key]} for key, label in VOICE_ROWS]
    gaps = []
    for word in FUNCTION_WORDS:
        ours, theirs = draft["function_words"][word], sample["function_words"][word]
        long_enough = min(draft["words"], sample["words"]) >= 300  # below that, small words are noise
        if long_enough and max(ours, theirs) >= 4 and abs(ours - theirs) >= 0.5 * max(ours, theirs):
            gaps.append({"word": word, "draft": ours, "sample": theirs})
    gaps.sort(key=lambda gap: -abs(gap["draft"] - gap["sample"]))
    return {"rows": rows, "function_words": gaps[:10]}


def build_report(text: str, sample: str | None, original: str | None) -> dict:
    measured = profile(text)
    listed = measured.pop("_listed")
    report = {
        "profile": {key: value for key, value in measured.items() if key != "function_words"},
        "rhythm_notes": rhythm_notes(measured),
        "repeated_shapes": repeated_shapes(listed),
        "patterns": find_patterns(text),
    }
    if sample is not None:
        sample_profile = profile(sample)
        sample_profile.pop("_listed")
        report["voice"] = voice_gap(measured, sample_profile)
        report["voice"]["sample_words"] = sample_profile["words"]
    if original is not None:
        report["facts"] = compare_facts(original, text)
        report["substitutes"] = substitutes(original, text)
        report["cuts"] = cuts(original, text)
        before = find_patterns(original)
        report["patterns_before"] = len(before)
    return report


def render(report: dict, name: str) -> str:
    measured = report["profile"]
    out = [
        f"Humanizer measure: {name} "
        f"({measured['words']} words, {measured['sentences']} sentences, {measured['paragraphs']} paragraphs)",
        "",
        "Rhythm",
        f"  sentence length    mean {measured['sentence_mean']}, SD {measured['sentence_sd']}, "
        f"CV {measured['sentence_cv']}, average step between neighbours {measured['neighbour_step']}",
        f"  paragraphs         mean {measured['paragraph_mean']} sentences, CV {measured['paragraph_cv']}, "
        f"{measured['one_sentence_paragraphs']} of one sentence",
    ]
    out += [f"  - {note}" for note in report["rhythm_notes"]] or ["  nothing stands out"]
    if measured["sentences"] < 8:
        out.append("  (under 8 sentences: too short for the rhythm numbers to mean much)")

    if report["repeated_shapes"]:
        out += ["", "Repeated sentence shapes (same frame, content swapped; check \u00a76 and \u00a77)"]
        for item in report["repeated_shapes"][:6]:
            lines = ", ".join(f"L{line}" for line in item["lines"])
            out.append(f"  {item['count']}x  \"{item['shape']}\"  {lines}")

    out += ["", "Watched patterns (a count is a place to look, not a verdict)"]
    grouped: dict[tuple[int, str], list[dict]] = {}
    for item in report["patterns"]:
        grouped.setdefault((item["pattern"], item["name"]), []).append(item)
    if not grouped:
        out.append("  none found")
    for (number, label), items in grouped.items():
        weak = " (weak alone)" if number in WEAK_ALONE else ""
        head = f"\u00a7{number} {label}" if number else label
        out.append(f"  {head}{weak}: {len(items)}")
        for item in items[:4]:
            out.append(f"      L{item['line']}  {item['text'][:110]}")
        if len(items) > 4:
            out.append(f"      and {len(items) - 4} more")
    if "patterns_before" in report:
        out.append(f"  total: {len(report['patterns'])} here, {report['patterns_before']} in the original")

    if report.get("cuts", {}).get("changed"):
        changed = report["cuts"]["changed"]
        gone = sum(1 for item in changed if item["kind"] == "cut")
        out += ["", f"Cut or thinned sentences: {gone} cut, {len(changed) - gone} thinned, "
                    f"of {report['cuts']['sentences']} in the original",
                "  For each, say what the reader loses. Restore a position, a limit, a nuance, or an acknowledgement."]
        changed = sorted(changed, key=lambda item: item["kind"] != "cut")  # outright cuts first
        for item in changed[:30]:
            lost = "" if item["kind"] == "cut" else "   lost: " + ", ".join(item["lost"][:6])
            out.append(f"  {item['kind']:<8}L{item['line']}  {item['text'][:90]}{lost}")
        if len(changed) > 30:
            out.append(f"  and {len(changed) - 30} more thinned (use --json for the full list)")

    if report.get("cuts", {}).get("reworded", {}).get("unexplained"):
        info = report["cuts"]["reworded"]
        out += ["", f"Sentences kept word for word: {info['kept']} of {report['cuts']['sentences']}",
                f"  Reworded although no watched phrase is in them: {len(info['unexplained'])}",
                "  Name the tell each one had (a pattern, the swap test, or the guess test), or put the original back."]
        for item in info["unexplained"][:30]:
            out.append(f"  L{item['line']}  {item['text'][:110]}")
        if len(info["unexplained"]) > 30:
            out.append(f"  and {len(info['unexplained']) - 30} more (use --json for the full list)")

    if report.get("substitutes"):
        out += ["", "Possible substitutes (a removed habit often comes back in another form)"]
        for item in report["substitutes"]:
            out.append(
                f"  {item['what']}: {item['before']} per 1,000 words in the original, "
                f"{item['after']} here ({item['count']} in all)")

    if "voice" in report:
        voice = report["voice"]
        out += ["", f"Voice: draft against the writer's sample ({voice['sample_words']} words)"]
        if voice["sample_words"] < 300:
            out.append("  (sample under 300 words: read these as rough directions)")
        out.append(f"  {'measure':<42}{'draft':>8}{'sample':>8}")
        for row in voice["rows"]:
            out.append(f"  {row['measure']:<42}{row['draft']:>8}{row['sample']:>8}")
        if voice["function_words"]:
            out.append("  small words used at a different rate (per 1,000 words, draft / sample):")
            out.append("    " + ", ".join(
                f"{gap['word']} {gap['draft']}/{gap['sample']}" for gap in voice["function_words"]))
        out.append("  A gap is a place to look. Close it only where the writer's habit suits the sentence.")

    if "facts" in report:
        checked = report["facts"]
        out += ["", f"Facts: rewrite against the original ({checked['checked']} details checked)"]
        if checked["missing"]:
            out.append("  missing from the rewrite (restore each unless a pattern called for the cut):")
            out += [f"    {item}" for item in checked["missing"]]
        if checked["added"]:
            out.append("  new in the rewrite (keep only what the writer or the source supplied):")
            out += [f"    {item}" for item in checked["added"]]
        if not checked["missing"] and not checked["added"]:
            out.append("  every number, name, quotation and literal string survived, and none was added")
        out.append("  This check cannot see a changed claim, a lost 'because', or a swapped order. Read for those.")
    return "\n".join(out)


def read(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError as error:
        raise SystemExit(f"Cannot read {path}: {error}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("text", help="file to measure, or - for standard input")
    parser.add_argument("--sample", help="the writer's own writing, to compare voice")
    parser.add_argument("--against", help="the original text, to check the rewrite kept its facts")
    parser.add_argument("--json", action="store_true", help="print the full report as JSON")
    arguments = parser.parse_args()

    report = build_report(
        read(arguments.text),
        read(arguments.sample) if arguments.sample else None,
        read(arguments.against) if arguments.against else None,
    )
    if arguments.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(render(report, "standard input" if arguments.text == "-" else arguments.text))


if __name__ == "__main__":
    main()
