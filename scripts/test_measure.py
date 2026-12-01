#!/usr/bin/env python3
"""Tests for measure.py. Run with: python3 scripts/test_measure.py"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import measure  # noqa: E402


def pattern_numbers(text: str) -> list[int]:
    return [item["pattern"] for item in measure.find_patterns(text)]


class Reading(unittest.TestCase):
    def test_code_and_metadata_are_not_prose(self) -> None:
        text = "---\ntitle: It's not just X, it's Y\n---\n\nPlain line.\n\n```\nnot just a test — but more\n```\n"
        self.assertEqual(pattern_numbers(text), [])

    def test_line_numbers_survive_a_code_block(self) -> None:
        text = "First line.\n\n```\ncode\ncode\n```\n\nLet that sink in.\n"
        found = measure.find_patterns(text)
        self.assertEqual([(item["pattern"], item["line"]) for item in found], [(2, 8)])

    def test_abbreviations_do_not_end_a_sentence(self) -> None:
        parts = measure.sentences("Dr. Okafor arrived at 9 a.m. on Tuesday. She left early.")
        self.assertEqual(len(parts), 2)

    def test_accented_words_stay_whole(self) -> None:
        self.assertEqual(measure.words("Pastéis de Belém"), ["Pastéis", "de", "Belém"])


class Patterns(unittest.TestCase):
    def test_contrast_forms(self) -> None:
        for text in (
            "It's not just a feature; it's a shift.",
            "This does not mean every choice is equal. It means nobody checks.",
            "The options come from the selected item, no guessing.",
            "We did it not because it was easy but because it was cheap.",
        ):
            self.assertIn(1, pattern_numbers(text), text)

    def test_split_contrast_and_superlative_part(self) -> None:
        self.assertIn(1, pattern_numbers("These findings do not make it simply good or bad. They reveal a trade-off."))
        self.assertIn(4, pattern_numbers("The hardest part was sync conflicts."))

    def test_newer_gpt_forms(self) -> None:
        self.assertIn(1, pattern_numbers("That figure alone does not establish how long people waited."))
        self.assertIn(4, pattern_numbers("Start with what investors pay. A typical fund charges 0.05%."))
        notes = measure.rhythm_notes(measure.profile(
            "Time compounds the difference. A pound taken in fees cannot earn a return next year.\n\n"
            "Fees come first. A typical index fund charges far less than an active one does.\n"))
        self.assertTrue(any("open on a sentence of five words or fewer" in note for note in notes))

    def test_self_answered_question(self) -> None:
        self.assertIn(4, pattern_numbers("We shipped it. The result? Fewer tickets."))

    def test_plain_sentence_is_clean(self) -> None:
        self.assertEqual(pattern_numbers("The server failed on Wednesday. We restarted it at noon."), [])

    def test_name_between_commas_is_not_a_triad(self) -> None:
        self.assertNotIn(6, pattern_numbers("Our lead engineer, Odile Marchetti, and the team decided together."))
        self.assertIn(6, pattern_numbers("Expect innovation, inspiration, and insights."))

    def test_repeat_is_not_a_triad(self) -> None:
        self.assertNotIn(6, pattern_numbers("I would go back, again and again."))

    def test_repeated_openings_need_three(self) -> None:
        self.assertIn(7, pattern_numbers("She noted the door. She noted the lock. She filed both away."))
        self.assertNotIn(7, pattern_numbers("She noted the door. She left."))

    def test_names_match_skill_headings(self) -> None:
        skill = (Path(measure.__file__).resolve().parent.parent / "SKILL.md").read_text(encoding="utf-8")
        for number, name, _ in measure.PATTERNS:
            if number:  # 0 marks a genre list, which has no numbered heading
                self.assertIn(f"### {number}. {name}\n", skill)


    def test_lead_in_before_a_block_is_not_a_heading_echo(self) -> None:
        self.assertNotIn(24, pattern_numbers("## Install\n\nInstall from PyPI:\n\n```\npip install x\n```\n"))
        self.assertIn(24, pattern_numbers("## Performance\n\nSpeed matters.\n\nSlow pages lose readers.\n"))

    def test_title_case_is_flagged_below_the_title(self) -> None:
        self.assertIn(20, pattern_numbers("## Does Rent Control Help Tenants?\n\nIt depends.\n"))
        self.assertNotIn(20, pattern_numbers("# The Marlowe Street Library\n\nIt opened in 1911.\n"))
        self.assertNotIn(20, pattern_numbers("## Does rent control help tenants?\n\nIt depends.\n"))


class Rhythm(unittest.TestCase):
    def test_shared_skeleton_is_reported(self) -> None:
        text = (
            "A career can look promising and fail. A relationship can feel important and end. "
            "A skill can take years and remain useless."
        )
        measured = measure.profile(text)
        shapes = measure.repeated_shapes(measured["_listed"])
        self.assertEqual(shapes[0]["count"], 3)

    def test_different_sentences_share_no_skeleton(self) -> None:
        text = "Traffic rose on Tuesday. By Wednesday the server had failed twice, and nobody could say why."
        self.assertEqual(measure.repeated_shapes(measure.profile(text)["_listed"]), [])

    def test_short_text_gets_no_rhythm_notes(self) -> None:
        self.assertEqual(measure.rhythm_notes(measure.profile("One sentence here. And another one.")), [])


class Voice(unittest.TestCase):
    def test_sample_comparison_reports_both_sides(self) -> None:
        draft = "The implementation was completed. Additionally, the results were satisfactory. " * 6
        sample = "We shipped it. But it broke (twice). Was it worth it? Yes. " * 6
        report = measure.build_report(draft, sample, None)
        rows = {row["measure"]: row for row in report["voice"]["rows"]}
        self.assertGreater(rows["words per sentence"]["draft"], rows["words per sentence"]["sample"])
        self.assertGreater(rows["parentheses per 1,000"]["sample"], 0)

    def test_substitute_growth_is_reported(self) -> None:
        original = "We tried it \u2014 it failed \u2014 and we moved on. " * 5
        rewrite = "We tried it; it failed; we moved on. " * 5
        grown = [item["what"] for item in measure.substitutes(original, rewrite)]
        self.assertIn("semicolons", grown)


class Facts(unittest.TestCase):
    def test_spelled_and_digit_numbers_match(self) -> None:
        result = measure.compare_facts(
            "We invited 18 students and twenty-five replied in forty minutes.",
            "Of the eighteen students invited, 25 replied within 40 minutes.",
        )
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["added"], [])

    def test_lone_one_is_not_a_number(self) -> None:
        self.assertEqual(measure.spelled_numbers("No one came, and one of them left."), set())
        self.assertEqual(measure.spelled_numbers("one hundred and five people"), {"105"})

    def test_dropped_number_and_name_are_reported(self) -> None:
        result = measure.compare_facts(
            "I checked QA: 123 past merges, only 6 rows wrong, per Priya.",
            "Only 6 rows are wrong.",
        )
        self.assertIn("number 123", result["missing"])
        self.assertIn("name QA", result["missing"])
        self.assertIn("name Priya", result["missing"])

    def test_invented_detail_is_reported(self) -> None:
        result = measure.compare_facts("She spoke to a newspaper.", "She spoke to the Guardian in 2024.")
        self.assertIn("name Guardian", result["added"])
        self.assertIn("number 2024", result["added"])

    def test_code_and_quotations_are_checked(self) -> None:
        original = 'Run `make test` first. He said "the project is on track" on Friday.'
        result = measure.compare_facts(original, "Run the tests first. He said things were fine on Friday.")
        self.assertIn("literal make test", result["missing"])
        self.assertTrue(any(item.startswith("quotation") for item in result["missing"]))

    def test_cut_and_thinned_sentences_are_listed(self) -> None:
        original = (
            "The migration moves to 2 June. I know this moves your plans, and I appreciate your patience. "
            "The advice is a guide rather than a rule, but falling short shows up in how we learn."
        )
        rewrite = "The migration moves to 2 June. The advice is a guide, but falling short shows up in how we learn."
        changed = measure.cuts(original, rewrite)["changed"]
        self.assertEqual([item["kind"] for item in changed], ["cut", "thinned"])
        self.assertIn("patience", " ".join(changed[0]["lost"]))
        self.assertIn("rule", changed[1]["lost"])
        thinned = measure.cuts("The famous hills are steep and the views are worth every single climb.",
                               "The hills are steep and the views are good.")["changed"]
        self.assertEqual(thinned[0]["kind"], "thinned")

    def test_reworded_sentence_is_not_a_cut(self) -> None:
        original = "Repeat site visits dropped from 14 a month to 3."
        self.assertEqual(measure.cuts(original, "Site visits that had to be repeated dropped from 14 a month to 3.")["changed"], [])

    def test_sound_sentence_reworded_is_listed(self) -> None:
        original = "We ran the beta for six weeks. It's not just a feature; it's a shift. The budget stays the same."
        rewrite = "The beta ran over a period of six weeks. It changes how teams work. The budget stays the same."
        info = measure.cuts(original, rewrite)["reworded"]
        self.assertEqual(info["kept"], 1)
        self.assertEqual([item["text"] for item in info["unexplained"]], ["We ran the beta for six weeks."])

    def test_changed_citation_is_reported(self) -> None:
        original = "Diamond, McQuade and Qian (2019) found a 15% fall in supply."
        kept = measure.compare_facts(original, "A 15% fall in supply followed, as Diamond, McQuade and Qian (2019) found.")
        self.assertEqual(kept["missing"], [])
        changed = measure.compare_facts(original, "Diamond, McQuade and Qian found in 2019 that supply fell 15%.")
        self.assertIn("literal (2019)", changed["missing"])

    def test_guessed_pronoun_is_reported(self) -> None:
        result = measure.compare_facts("Odile led the build, and Odile cares.", "Odile led the build, and she cares.")
        self.assertTrue(any(item.startswith('pronoun "she"') for item in result["added"]))
        kept = measure.compare_facts("Odile led the build. Her team is small.", "Odile led the build, and she cares.")
        self.assertEqual(kept["added"], [])

    def test_sentence_opening_word_is_not_a_name(self) -> None:
        result = measure.compare_facts("Would I go back? Caching cuts repeat work.", "I would. Caches cut work.")
        self.assertEqual(result["missing"], [])


if __name__ == "__main__":
    unittest.main()
