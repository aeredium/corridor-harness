"""
Spec HRW-13 (2 January 2027): in AER 360 a new wallet account waits for the people who may change the company's rules, as an amendment of its charter
does (its Spec AER360-RULES-1), and this harness finishes it as the people it names.

  S5    the compile answers 202 with a change of the kind `account_opening`; it is finished on the road a charter change has, and the line says who agreed.
  S14   the account whose list waits for its own approvers waits twice: first for the company's people, then for the list's (Spec 109).
  S3    an account an earlier run left waiting is finished before the interview is begun, and where its list waits next, S5's head finishes that.
  S7    Harness Treasury is born with one person who may change its rules, its founder: the book's two are Harness Holdings' people, and none of them is in it.
  An estate before that spec answers the compile with the account written, and is walked as it was.

And the same spec sends the link of an invitation to the person it is for, by email alone, where more than one person agrees to a change. This harness opens no
mailbox: where a link is not answered it says where the link went, in the place of the words of a refusal nobody gave.
"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aer360_answers as A  # noqa: E402
import aer360_harness as H  # noqa: E402
import aer360_passkey as PK  # noqa: E402
import aer360_real_world as RW  # noqa: E402
import aer360_screens as S  # noqa: E402
import aer360_tables as T  # noqa: E402
from tests.test_aer360_double import EstateDouble, runner_on  # noqa: E402


def run(double, tmp, invite=True):
    runner = runner_on(double, tmp, invite=double.mint_founder_link() if invite else None)
    return runner, {o.station: o for o in runner.run()}


def an_estate(**dials):
    return EstateDouble(currency_spoken_as_code=True, change_quorum=True, accounts_wait=True, **dials)


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class ANewAccountWaits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.double = an_estate()
        cls.runner, cls.outcomes = run(cls.double, tempfile.mkdtemp())

    def account(self, name):
        return next(iv for iv in self.double.interviews.values() if iv["interviewType"] == "wallet_account" and (iv.get("compiledCharter") or {}).get("name") == name)

    def test_s5_finishes_it_as_the_people_who_may_change_the_rules(self):
        o = self.outcomes["S5"]
        self.assertEqual(o.outcome, H.PASS, o.line)
        self.assertIn("the compile answered 202 — the new account waits for the people who may change the rules (Spec AER360-RULES-1)", o.line)
        self.assertIn("Ben Signatory approved and the change was written on that approval", o.line)
        self.assertNotIn("charter compiled (None", o.line, "no charter was answered, so none is printed as if it had been")
        self.assertIn("a limit for harness+cora@aeredium.io recorded on %s" % A.ACCOUNT_ANSWERS["WN"]["text"], o.line)
        self.assertIn("(PN2; the estate answered no compiled charter to read it in)", o.line)
        account = self.account(A.ACCOUNT_ANSWERS["WN"]["text"])
        self.assertEqual(account["state"], "written")
        change = next(c for c in self.double.charter_changes if c["interviewId"] == account["id"])
        self.assertEqual((change["state"], [a["email"] for a in change["approvals"]]), ("written", [A.PEOPLE["ben"].email]))

    def test_s14_walks_both_waits(self):
        o = self.outcomes["S14"]
        self.assertEqual(o.outcome, H.PASS, o.line)
        account = self.account(A.APPROVALS_ACCOUNT_NAME)
        change = next(c for c in self.double.charter_changes if c["interviewId"] == account["id"])
        self.assertEqual((account["state"], change["state"]), ("written", "written"))
        presses = [c.route.split("/")[-1] for c in self.runner.calls if c.station == "S14" and c.route.startswith("POST") and c.route.split("/")[-1] in ("approve", "sign")]
        self.assertEqual(presses[0], "approve", "the company's people first")
        self.assertIn("sign", presses[1:], "then the list's own")

    def test_the_rest_of_the_run_stands_as_it_did(self):
        plain = EstateDouble(currency_spoken_as_code=True, change_quorum=True)
        _, before = run(plain, tempfile.mkdtemp())
        self.assertEqual({s: o.outcome for s, o in self.outcomes.items()}, {s: o.outcome for s, o in before.items()})
        self.assertNotIn("202", before["S5"].line, "an estate before that spec writes the account at the compile")

    def test_the_treasury_is_born_with_one_who_may_change_its_rules(self):
        policy = H.Runner.treasury_overrides()["policy"]
        self.assertEqual(policy["C12"], {"choice": "1"})
        self.assertEqual(policy["A8"]["entries"][0]["email"], T.TREASURY["email"])
        self.assertEqual([e["email"] for e in policy["A8D"]["entries"]], [e["email"] for e in policy["A8"]["entries"]], "everybody of the census is placed in a department")


class AnEstateThatCallsItOtherwise(EstateDouble):
    """It holds the account, and calls it an amendment: what the card and the page before the passkey say is then wrong."""

    def charter_change_view(self, change, caller):
        view = super().charter_change_view(change, caller)
        return dict(view, kind="amendment")


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class WhatIsToldOfIt(unittest.TestCase):
    def test_a_kind_that_is_not_its_own_is_a_finding(self):
        double = AnEstateThatCallsItOtherwise(currency_spoken_as_code=True, change_quorum=True, accounts_wait=True)
        runner, outcomes = run(double, tempfile.mkdtemp())
        found = [f for f in runner.findings if f.station == "S5" and f.probe == "the kind of the change a new wallet account waits as"]
        self.assertEqual([(f.expected, f.said) for f in found], [("kind account_opening", 'kind "amendment"')])
        self.assertIn("written on that approval", outcomes["S5"].line, "it is finished all the same")

    def test_one_that_its_people_did_not_finish_stops_the_station_and_is_not_called_written(self):
        double = an_estate()
        runner = runner_on(double, tempfile.mkdtemp(), invite=double.mint_founder_link())
        finish = runner.finish_charter_change
        runner.finish_charter_change = lambda station, view, *rest, **more: (
            {"written": False, "said": "Ben Signatory has no session to press with"} if view.get("kind") == H.NEW_ACCOUNT_KIND else finish(station, view, *rest, **more))
        outcomes = {o.station: o for o in runner.run()}
        self.assertEqual(outcomes["S5"].outcome, H.FAILED_PREREQUISITE, outcomes["S5"].line)
        self.assertIn("the new wallet account waits for the people who may change the rules and could not be finished: Ben Signatory has no session to press with", outcomes["S5"].line)
        self.assertNotEqual(runner.facts["interview_state"].get("wallet_account"), "written")
        self.assertEqual([iv["state"] for iv in double.interviews.values() if iv["interviewType"] == "wallet_account"], ["awaiting_change_approvals"])

    def leave_an_account_pending(self, double, tmp, overrides=None):
        runner = runner_on(double, tmp)
        runner.load_passkeys()
        runner.station_s1()
        founder = runner.people[A.FOUNDER]
        if overrides:
            runner.answer_overrides = overrides
        interview_id, page, _ = runner.walk_interview("S5", "wallet_account", founder)
        runner.agree_to_the_account = lambda station, wait, who, accept: wait  # this run stops before anybody was asked
        waiting = runner.confirm_and_compile("S5", "wallet_account", interview_id, founder, page)
        self.assertEqual(waiting["change"]["kind"], "account_opening", json.dumps(waiting)[:200])
        return waiting

    def test_an_account_left_waiting_is_finished_before_s3_begins(self):
        double, tmp = an_estate(), tempfile.mkdtemp()
        run(double, tmp)
        left = self.leave_an_account_pending(double, tmp)
        _, outcomes = run(double, tmp, invite=False)
        self.assertEqual(outcomes["S3"].outcome, H.PASS, outcomes["S3"].line)
        self.assertTrue(outcomes["S3"].line.startswith("policy interview: a charter change from an earlier run stood pending and was finished first: "), outcomes["S3"].line)
        self.assertEqual(double.interviews[left["interviewId"]]["state"], "written")

    def test_and_where_its_list_waits_next_s5_finishes_that(self):
        double, tmp = an_estate(), tempfile.mkdtemp()
        run(double, tmp)
        overrides = {k: dict(v) for k, v in A.approvals_account_overrides().items()}
        overrides["wallet_account"]["WN"] = {"text": "A list that waits"}
        left = self.leave_an_account_pending(double, tmp, overrides)
        _, outcomes = run(double, tmp, invite=False)
        self.assertEqual(outcomes["S3"].outcome, H.PASS, outcomes["S3"].line)
        self.assertIn(outcomes["S5"].outcome, (H.PASS,), outcomes["S5"].line)
        self.assertEqual(double.interviews[left["interviewId"]]["state"], "written")


class AnEstateThatSendsTheLinkByEmail(EstateDouble):
    def mint_invite(self, headers, body):
        status, answer = super().mint_invite(headers, body)
        return status, dict(answer, url=None)


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class WhereTheLinkIsInALetter(unittest.TestCase):
    def test_the_station_says_where_it_went(self):
        double = AnEstateThatSendsTheLinkByEmail(currency_spoken_as_code=True, change_quorum=True, accounts_wait=True)
        _, outcomes = run(double, tempfile.mkdtemp())
        self.assertEqual(outcomes["S4"].outcome, H.FAIL, outcomes["S4"].line)
        for key in A.AUTHORS_INVITED:
            self.assertIn("no invitation: " + T.LINK_BY_EMAIL_ALONE_SENTENCE % A.PEOPLE[key].email, outcomes["S4"].line)

    def test_an_estate_that_makes_none_is_told_in_its_own_words(self):
        refused = H.Answer("POST", "/v1/invites", 409, {}, json.dumps({"error": {"code": "INVITE_ALREADY_STANDING", "message": "One stands."}}), 1)
        self.assertEqual(H.Runner.no_link_said("harness+ada@aeredium.io", refused), "INVITE_ALREADY_STANDING: One stands.")

    def test_the_browser_leg_says_it_before_it_types_anything(self):
        class APage:
            name = "Harriet Founder"
            def card(self, name): return name
            def has(self, name, role="button", within=None, seconds=0.0): return name == S.INVITE_SENDS
        leg = RW.RealWorld.__new__(RW.RealWorld)
        with self.assertRaises(H.StationStop) as stopped:
            leg.mint_from_the_form(APage(), "ada", "the form, typed")
        self.assertIn(T.LINK_BY_EMAIL_ALONE_SENTENCE % leg.address_of("ada"), str(stopped.exception))


if __name__ == "__main__":
    unittest.main()
