"""
The words AER 360 corrected on 27 December 2026 (its Spec AER360-SEVEN-1) are read as it says them now, and as it said them before, so that the harness
walks the estate on either side of that ship (Spec HRW-5).
"""
import unittest
from unittest import mock

import aer360_answers as A
import aer360_harness as H
import aer360_screens as S
from tests import real_world_screens as W
from tests.test_aer360_hats import findings_of, fixture_answers, fixture_readback
from tests.test_harness_real_world import Setting, line_of, outcomes


class AFigureInTheReadBack(unittest.TestCase):
    def test_a_whole_figure_has_no_cents_and_one_with_cents_has_two_places(self) -> None:
        self.assertEqual([H.usd_spoken(c) for c in (0, 1, 250, "100", 2500000)], ["US$0", "US$0.01", "US$2.50", "US$1", "US$25,000"])
        self.assertEqual([H.usd_spoken(c, before=True) for c in (250, 2500000)], ["US$2 and 50 cents", "US$25,000 and 00 cents"])

    def test_the_read_back_of_an_estate_before_the_correction_is_no_finding_and_a_wrong_figure_is_one_in_either_form(self) -> None:
        answers, lines = fixture_answers("wallet_account"), fixture_readback("wallet_account")
        before = [dict(l) for l in lines]
        for qid, value, _, kind in answers:
            if kind == "money":
                next(l for l in before if l["questionId"] == qid)["spoken"] = H.spoken_for(kind, qid, value, before=True)
        self.assertNotEqual(before, lines)
        for said in (lines, before):
            self.assertEqual(findings_of(H.audit_readback("wallet_account", answers, said)), [])
        for wrong in ("US$3.", "US$3 and 00 cents."):
            moved = [dict(l, spoken=wrong) if l["questionId"] == "WO3" else l for l in lines]
            self.assertEqual([f["said"] for f in findings_of(H.audit_readback("wallet_account", answers, moved))], ["the read-back says %r" % wrong])
        for written in (H.WRITTEN_DOLLAR_SPOKEN, H.WRITTEN_DOLLAR_SPOKEN_BEFORE):
            moved = [dict(l, spoken=written) if l["questionId"] == "WO3" else l for l in lines]
            self.assertEqual([f["said"] for f in findings_of(H.audit_readback("wallet_account", answers, moved))],
                             ["the read-back says %r — the figure the field arrived written with, not the 'US$2.' the book wrote" % written])

    def test_the_floor_for_arriving_transfers_speaks_its_figure_the_same_way(self) -> None:
        qid = A.INCOMING_FLOOR_QUESTION_ID
        self.assertTrue(H.spoken_for("money", qid, {"cents": "250"}).startswith("US$2.50. An arriving transfer"))
        self.assertTrue(H.spoken_for("money", qid, {"cents": "250"}, before=True).startswith("US$2 and 50 cents. An arriving transfer"))


class AnApprovedAddressOnThePage(unittest.TestCase):
    def walked(self) -> str:
        leg = Setting().walk()
        self.assertEqual(outcomes(leg)["R6"], H.PASS, line_of(leg, "R6"))
        self.assertEqual(leg.findings, [])
        return line_of(leg, "R6")

    def test_the_page_that_says_approved_and_the_one_that_said_whitelisted_are_both_walked(self) -> None:
        self.assertEqual(S.STATUS_WORDS["whitelisted"], "Approved")
        self.walked()
        with mock.patch.dict(W.STATUS_WORDS, {"whitelisted": "Whitelisted"}):
            self.walked()


if __name__ == "__main__":
    unittest.main()
