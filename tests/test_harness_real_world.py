"""
Harness Real World (Spec HRW-1, revised 9 October 2026): the browser leg of the estate harness, walked on the screens' double.

The screens' double (tests/real_world_double.py and tests/real_world_screens.py) stands in for Playwright and renders the pages the browser leg
walks as their TSX renders them at aeredium/AERAccounts 9d347790 (version 0.203; Spec HRW-3), making the calls each press makes into the estate's own
double (tests/test_aer360_double.py), extended for the roads the screens use. Every test below walks the leg as it runs on the operator's Mac — the
one-time link, the passkey behind the prompt, the presses, the sentences — and asserts what a founder would have read and what the store holds.
"""
from __future__ import annotations

import builtins
import contextlib
import io
import json
import os
import re
import stat
import sys
import tempfile
import unittest
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aer360_answers as A  # noqa: E402
import aer360_harness as E  # noqa: E402
import aer360_passkey as PK  # noqa: E402
import aer360_real_world as R  # noqa: E402
import aer360_screens as S  # noqa: E402
import aer360_tables as T  # noqa: E402
from tests import real_world_double as W  # noqa: E402
from tests import real_world_screens as SC  # noqa: E402
from tests import test_aer360_double as D  # noqa: E402
from tests.the_change_log import out_of_order  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL_PASS = {"S%d" % n: E.PASS for n in range(1, 8)}
# Every station passing on the book as the brief leaves it: R7s-1 stops by name, since the SOL amount is the owner's figure and none is written (Spec T29 §0a.3)
ALL_PASS_ON_THE_BOOK = dict({s: E.PASS for s in R.STATION_IDS}, **{"R7s-1": E.FAILED_PREREQUISITE})
REPLAY_SENTENCE = "A different payment run already carries this reference. Open it, or change the reference."


def write_api_report(folder: str, outcomes: Dict[str, str], company: str = A.ESTATE["company"], name: str = "aer360-harness-2026-10-09.md") -> str:
    """The API leg's report as aer360_harness.py writes it: its title naming the estate, and the closing table R8 reads."""
    path = os.path.join(folder, name)
    rows = "".join("| %s Station | %s | a line |\n" % (station, E.outcome_cell(outcome)) for station, outcome in sorted(outcomes.items()))
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("%s%s — 2026-10-09T10:00:00+11:00\n\n## The closing table\n\n| Station | Outcome | Line |\n|---|---|---|\n%s" % (E.REPORT_TITLE, company, rows))
    return path


class Setting:
    """One estate on the screens' double, born by the CLI road, with the operator's store beside it: payee.env, admin.env, the API leg's report."""

    def __init__(self, estate: Optional[W.ScreensEstate] = None, birth_email: Optional[str] = T.REAL_WORLD_BIRTH_EMAIL, admin_env: bool = True,
                 payee_env: bool = True, api_outcomes: Optional[Dict[str, str]] = ALL_PASS, printout: Optional[Callable[[str], str]] = None, **estate_kw: Any):
        self.tmp = tempfile.mkdtemp(prefix="hrw-")
        self.estate = estate if estate is not None else W.ScreensEstate(**estate_kw)
        self.world = W.World(self.estate)
        self.link = self.estate.mint_founder_link("Harriet Founder", email=birth_email)
        text = self.estate.birth_printout(self.link, email=birth_email)
        self.birth = os.path.join(self.tmp, "birth.txt")
        with open(self.birth, "w", encoding="utf-8") as handle:
            handle.write(printout(text) if printout else text)
        self.store = os.path.join(self.tmp, "store")
        os.makedirs(self.store)
        if payee_env:
            D.file_the_owner_payee(self.store)
        if admin_env:
            with open(os.path.join(self.store, T.ADMIN_ENV_FILE), "w", encoding="utf-8") as handle:
                handle.write("%s=%s\n%s=%s\n" % (T.ADMIN_ENV_URL_KEY, D.PLATFORM_BASE, T.ADMIN_ENV_KEY_KEY, self.estate.platform.admin_key))
        if api_outcomes is not None:
            write_api_report(self.tmp, api_outcomes)
        self.legs = 0

    def leg(self, start_at: Optional[str] = None, birth: bool = True) -> R.RealWorld:
        self.legs += 1
        said: List[str] = []
        leg = R.RealWorld(base=D.BASE, store_root=self.store, birth=self.birth if birth else None, start_at=start_at,
                          runs_root=os.path.join(self.tmp, "runs-%d" % self.legs), api_reports=self.tmp, driver=self.world.driver(),
                          transport=self.estate, say=said.append, sleep=lambda seconds: None, time_scale=0.001)
        leg.said = said  # type: ignore[attr-defined]
        return leg

    def walk(self, **kw: Any) -> R.RealWorld:
        leg = self.leg(**kw)
        leg.run()
        leg.report_path = leg.write_report()  # type: ignore[attr-defined]
        return leg


def changed(was: Any, now: Any, at: str = "") -> set:
    """
    WHERE two records of a key differ, by the names of their fields and never by what the fields hold: a red prints both sides of what it compares, and one of
    these holds the key itself (the security reading of pull request 46, finding 5).
    """
    if isinstance(was, dict) and isinstance(now, dict):
        return set().union(*[changed(was.get(k), now.get(k), "%s.%s" % (at, k) if at else str(k)) if k in was and k in now else {"%s.%s" % (at, k) if at else str(k)}
                             for k in set(was) | set(now)]) if (was or now) else set()
    return set() if was == now else {at}


def outcomes(leg: R.RealWorld) -> Dict[str, str]:
    return {o.station: o.outcome for o in leg.outcomes}


def line_of(leg: R.RealWorld, station: str) -> str:
    return next(o.line for o in leg.outcomes if o.station == station)


def probes(leg: R.RealWorld, station: Optional[str] = None) -> List[str]:
    return [f.probe for f in leg.findings if station is None or f.station == station]


def evidence_of(leg: R.RealWorld) -> List[Dict[str, Any]]:
    with open(os.path.join(leg.folder.path, "evidence.jsonl"), "r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def read(path: str) -> str:
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def everything_written(leg: R.RealWorld) -> str:
    """Every word the run folder holds: the report, the evidence, and the text beside each screenshot."""
    texts = []
    for name in sorted(os.listdir(leg.folder.path)):
        if name.endswith((".md", ".jsonl", ".txt")):
            texts.append(read(os.path.join(leg.folder.path, name)))
    return "\n".join(texts)


class ReplayRefusingEstate(W.ScreensEstate):
    """The estate before Spec AER360-RUN-ROAD §3.2: a second run of the day under a reference already carried is refused as a replay."""

    def review_or_create(self, headers, body, create):  # type: ignore[no-untyped-def]
        reference = "S-" + str((body or {}).get("reference"))
        if create and any(row["reference"] == reference for row in self.sets.values()):
            return 409, {"error": {"code": S.IDEMPOTENCY_KEY_REUSED, "message": REPLAY_SENTENCE, "detail": {"reference": reference}}}
        return super().review_or_create(headers, body, create)


class WaitingEstate(W.ScreensEstate):
    """An estate whose runs each wait for one approval: the run stands pending in the Approver inbox until a seated approver presses."""

    def review(self, caller, charter, rows, acknowledged, source_address=None):  # type: ignore[no-untyped-def]
        out = super().review(caller, charter, rows, acknowledged, source_address)
        out["approvalsRequired"] = max(1, out["approvalsRequired"])
        out["payload"]["approval"]["approvalsRequired"] = out["approvalsRequired"]
        return out


class DraftLeavingEstate(W.ScreensEstate):
    """An estate that refuses the submission, so the run the press created stands a draft — the founder's 6 October, met at the screen."""

    def submit_set(self, headers, set_id):  # type: ignore[no-untyped-def]
        raise D.Refusal("SET_NOT_EDITABLE", detail={"cause": "this double refuses every submission"})


@contextlib.contextmanager
def each_row_looked_for() -> Iterator[List[Any]]:
    """Each payment whose row of a run's page is looked for, with the payments it is looked for among, by their references."""
    real, told = R.the_row_of, []

    def listening(rows: Any, payment: Dict[str, Any], of_the_run: Any = ()) -> str:
        told.append((payment.get("invoiceRef"), [p.get("invoiceRef") for p in of_the_run]))
        return real(rows, payment, of_the_run)

    with mock.patch.object(R, "the_row_of", listening):
        yield told


class SigningRefusingEstate(W.ScreensEstate):
    """A platform that refuses every payment at the signing: the run executes and each payment fails, the platform's sentence its reason."""

    SAID = "SIGNING_REFUSED: The signing platform refused this payment: the policy denied it (legacy_limit_zero)."

    def drive_payment(self, caller, instruction):  # type: ignore[no-untyped-def]
        self.fail_instruction(caller, instruction, self.SAID, {"said": self.SAID})


class RefusingCancelEstate(DraftLeavingEstate):
    """An estate that leaves the run a draft and refuses its cancellation too: R9's Cancel is refused, and R9 must say so."""

    def cancel_set(self, headers, set_id):  # type: ignore[no-untyped-def]
        raise D.Refusal("SET_NOT_EDITABLE", detail={"cause": "this double refuses every cancellation"})


class RefusingApprovalEstate(WaitingEstate):
    """A run that waits, whose approval the estate refuses: the run stands waiting for an approval at the end of the run."""

    def approval(self, headers, set_id, action, body):  # type: ignore[no-untyped-def]
        if action == "approve":
            raise D.Refusal("SET_NOT_APPROVABLE", detail={"cause": "this double refuses every approval"})
        return super().approval(headers, set_id, action, body)


class DoubledInboxEstate(WaitingEstate):
    """An Approver inbox listing each waiting run twice, the second under another id — two cards that read alike, as a run an earlier attempt left would."""

    def inbox(self, headers):  # type: ignore[no-untyped-def]
        status, answer = super().inbox(headers)
        answer["sets"] = [card for row in answer["sets"] for card in (row, dict(row, id=row["id"] + "-twin"))]
        return status, answer


# ======================================================================================================================
# The whole walk, R1 to R9, on an estate born by the CLI road with --email.
# ======================================================================================================================
class TheWalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.s = Setting()
        cls.estate = cls.s.estate
        cls.minted: List[str] = []  # every one-time link the People page was answered with, kept here to prove none reaches the run folder
        mint = cls.estate.mint_invite

        def recording(headers, body):  # type: ignore[no-untyped-def]
            status, answer = mint(headers, body)
            cls.minted.append(answer["url"])
            return status, answer

        cls.estate.mint_invite = recording  # type: ignore[assignment]
        cls.leg = cls.s.walk()
        cls.written = everything_written(cls.leg)

    def test_every_station_passes_in_order(self) -> None:
        self.assertEqual([o.station for o in self.leg.outcomes], R.STATION_IDS)
        self.assertEqual(outcomes(self.leg), ALL_PASS_ON_THE_BOOK, "\n".join(self.leg.said))
        self.assertEqual(self.leg.findings, [])
        self.assertIn("R7s-1 — %s — sol payment: %s — %s" % (E.FAILED_PREREQUISITE, R.SOLANA_AMOUNT_NOT_WRITTEN, T.SOLANA_AMOUNT_NOT_WRITTEN_SENTENCE), self.leg.said)
        wallets = self.leg.facts["solana_wallets"]
        self.assertIn(T.SOLANA_FUNDS_LINE % (wallets[0]["address"], A.SOLANA_AMOUNT_PLACEHOLDER, "0.01 SOL"), self.leg.notes["R7s-1"])

    def test_r1_enrols_by_the_one_time_link_and_reads_the_register_and_the_session(self) -> None:
        line = line_of(self.leg, "R1")
        self.assertIn("enrolled by the one-time link: the page said \"%s" % S.ENROLMENT_KEY_EXISTS, line)
        self.assertIn("invitee_email %s" % T.REAL_WORLD_BIRTH_EMAIL, line)
        self.assertIn("the passkey's row stands", line)
        row = next(r for r in self.estate.invites.values() if r["credentialId"] == self.estate.founder_credential)
        self.assertIsNotNone(row["redeemedAt"])
        self.assertTrue(any(p["credentialId"] == self.estate.founder_credential for p in self.estate.passkeys.values()))

    def test_the_authenticator_is_a_ctap2_platform_key_that_verifies_the_user(self) -> None:
        cdp = [c for b in self.s.world.browsers for c in b.contexts]
        self.assertGreaterEqual(len(cdp), 4)  # the founder (R1, then a fresh context at R2), Ada and Ben, each in a context of their own
        for page in self.s.world.pages():
            self.assertEqual(len(page.authenticators), 1)
            options = page.authenticators[0].options
            self.assertEqual((options["protocol"], options["hasResidentKey"], options["hasUserVerification"], options["isUserVerified"]),
                             ("ctap2", True, True, True))

    def test_r2_signs_in_from_a_fresh_context_and_reads_the_estate_named_in_the_sidebar(self) -> None:
        line = line_of(self.leg, "R2")
        self.assertIn("signed in from a fresh context with the stored credential; the page names %s first" % A.ESTATE["company"], line)
        self.assertIn("signed out, and opened again from the sign-in page by the company's name", line)
        self.assertIn("; it lands on \"Onboarding\"; ", line)  # the landing law: a new estate is sent to its journey's first stage

    def test_r3_reads_the_entries_at_zero_before_and_at_the_estates_own_limit_after_in_limited_mode(self) -> None:
        self.assertEqual([(e["name"], e["perPaymentUsd"], e["perDayUsd"]) for e in self.leg.facts["entries_before"]],
                         [("aer-accounts", 0, 0), ("Harriet Founder (author)", 0, 0)])
        self.assertEqual([(e["name"], e["perPaymentUsd"], e["perDayUsd"]) for e in self.leg.facts["entries_after"]],
                         [("aer-accounts", 2, 1000), ("Harriet Founder (author)", 2, 1000)])
        ceilings = self.leg.facts["receipt_ceilings"]
        self.assertEqual((ceilings["perPaymentUsd"], ceilings["perDayUsd"], ceilings["charterPerPaymentUsd"], ceilings["charterPerDayUsd"]), (2, 1000, 100, 1000))
        self.assertEqual(sorted(e["name"] for e in ceilings["entries"]), ["Harriet Founder (author)", "aer-accounts"])
        self.assertIn("the signing entries before the interview: aer-accounts 0/0, Harriet Founder (author) 0/0", line_of(self.leg, "R3"))
        self.assertIn("the signing entries after the write: aer-accounts 2/1000, Harriet Founder (author) 2/1000", line_of(self.leg, "R3"))
        self.assertIn("the write's receipt: US$2 per payment and US$1000 per day written onto aer-accounts, Harriet Founder (author); the charter's own US$100 and US$1000 "
                      "recorded beside them for production mode", line_of(self.leg, "R3"))
        # the platform's read road, read-only, under the admin credential, for this estate's own account and no other
        reads = [r for r in self.estate.platform.requests if r["path"].endswith("/policies")]
        self.assertEqual(len(reads), 2)
        self.assertTrue(all(r["method"] == "GET" and r["path"] == S.ADMIN_POLICIES_ROUTE % self.estate.aap_account_id for r in reads))

    def test_r3_tries_a_zero_at_c2_once_and_reads_the_refusal_in_the_estates_words(self) -> None:
        zeros = [x for x in self.leg.exchanges if x.route.endswith("/answers") and '"cents": "0"' in json.dumps(x.sent)]
        self.assertEqual(len(zeros), 1)
        self.assertEqual(zeros[0].status, 400)
        self.assertEqual(R.kind_of(zeros[0].status, zeros[0].json), R.MALFORMED_QUESTION)
        self.assertIn("a zero at C2 was refused at the page", line_of(self.leg, "R3"))
        self.assertIn(S.CEILING_ZERO_REFUSED, line_of(self.leg, "R3"))
        self.assertIn(("C2's refusal", next(s for w, s in self.leg.next_steps["R3"] if w == "C2's refusal")), self.leg.next_steps["R3"])

    def test_r3_reads_the_two_ceiling_lines_of_the_read_back_and_what_stands_beside_c2_and_c3(self) -> None:
        line = line_of(self.leg, "R3")
        for which, (_, prompt) in E.CEILING_READBACK_LINES.items():
            cents = A.MONEY["company_ceiling_cents"] if which == "perPayment" else A.MONEY["daily_total_cents"]
            partner = A.MONEY["daily_total_cents"] if which == "perPayment" else A.MONEY["company_ceiling_cents"]
            # Spec T31: the double speaks Spec AER360-CAT-16 in its sandbox, and the book with it — each ceiling recorded as the production figure
            self.assertIn("the read-back says %r: %r" % (prompt, E.ceiling_read_back_sentence(which, cents, partner, False, sandbox=True)), line)
        for qid, typed in (("C2", "100.00"), ("C3", "1,000.00")):
            self.assertIn("beside %s the page says 'Required, and above zero.'" % qid, line)
            self.assertIn("beside %s, once %s was typed, the page says 'Recorded for production mode. Until then, one transaction may not exceed your estate’s limit of US$2.'" % (
                qid, typed), line)

    def test_r3_types_the_untidy_spellings_and_the_estate_folds_the_roster(self) -> None:
        interview = next(iv for iv in self.estate.interviews.values() if iv["interviewType"] == "policy")
        latest = {qid: row["value"] for qid, row in self.estate.latest(interview["id"]).items()}
        census = [e["email"] for e in latest["A8"]["entries"]]
        self.assertIn("Harriet.Founder@aeredium.io ", census)
        self.assertIn(" ADA.Approver@aeredium.io", census)
        self.assertEqual(latest["C2"], {"cents": A.MONEY["company_ceiling_cents"]})
        self.assertEqual(latest["C3"], {"cents": A.MONEY["daily_total_cents"]})
        self.assertIn("harriet.founder@aeredium.io", [s["user_id"] for s in self.estate.whitelist_seats])
        self.assertIn("ada.approver@aeredium.io", [s["user_id"] for s in self.estate.whitelist_seats])
        self.assertTrue(all(s["user_id"] == s["user_id"].strip().lower() for s in self.estate.whitelist_seats))

    def test_r4_invites_ada_from_her_seat_and_ben_from_the_form_each_redeeming_in_a_context_of_their_own(self) -> None:
        line = line_of(self.leg, "R4")
        self.assertIn("Ada Approver invited from the seat and enrolled in a context of their own: \"%s" % S.ENROLMENT_KEY_AND_SEAT_GRANTED, line)
        self.assertIn("Ben Signatory invited from the form and enrolled in a context of their own: \"%s" % S.ENROLMENT_KEY_EXISTS, line)
        self.assertIn("Ada Approver: 'Seated' on the page; the seat view reads seated", line)
        self.assertIn("Ben Signatory: 'Redeemed' on the register at harness+ben@aeredium.io (an approver of changes, so no seat), standing author", line)
        minted = {r["displayName"]: r for r in self.estate.invites.values() if r.get("role") == "author"}
        # the seat's address is the one the charter carries: C11's people are chosen from the page's own list, each by the work email the estate folded
        self.assertEqual(minted["Ada Approver"]["email"], "ada.approver@aeredium.io")
        self.assertEqual(minted["Ben Signatory"]["email"], A.PEOPLE["ben"].email)
        self.assertTrue(all(r["state"] == "redeemed" for r in minted.values()))
        self.assertIn("the seat's Invite filled the address and left 'Full name' empty", " ".join(self.leg.notes["R4"]))

    def test_r5_gives_the_funding_wallet_then_presses_a_new_wallet_on_group_100(self) -> None:
        line = line_of(self.leg, "R5")
        self.assertIn("the page first offered %r" % S.GIVE_FUNDING_WALLET, line)
        # the press asks the network first (Spec AER360-SOL-114), then whose wallet it is, then who its principal is (Spec AER360-PRINCIPAL-1), and never a limit
        self.assertIn("the press asked \"%s\" and \"%s\" and \"%s\" and no limit" % (S.NETWORK_LEGEND, S.WHOSE_WALLET_LEGEND, S.PRINCIPAL_LEGEND), line)
        ben = A.PEOPLE["ben"].email
        self.assertIn("its principal Ben Signatory (%s) was chosen, and it was pressed" % ben, line)
        self.assertIn("its principal: \"Principal: Ben Signatory · successor: not yet decided\"", line)
        for route in ("/v1/workspace/funding-wallet/options", "/v1/workspace/funding-wallet", "/v1/workspace/wallets/options", "/v1/workspace/wallets"):
            sent = [x.sent for x in self.leg.exchanges if x.station == "R5" and x.route == "POST %s" % route]
            self.assertEqual([(s["principalEmail"], s["successorEmail"]) for s in sent], [(ben, None)], route)  # both steps of both presses name the same person
        wallet = self.leg.facts["wallet"]
        self.assertEqual(wallet["walletNumber"], "2")
        self.assertIn("the page says \"Wallet 2 is born: %s. It is counted below.\"" % wallet["address"], line)
        self.assertIn("keyed True", line)
        self.assertIn("the account stands on group-100", line)

    def test_r6_adds_the_owners_wallet_twice_and_two_approvers_whitelist_each_in_their_own_contexts(self) -> None:
        line = line_of(self.leg, "R6")
        self.assertIn("Contoso Legal's address was typed with a trailing space and the estate stored %s" % D.OWNER_WALLET_FOR_TESTS.lower(), line)
        # the two payees stand at the owner's one wallet: the first is approved by the pair, and the second, at an address already approved, stands approved at once
        self.assertEqual(line.count("Ada Approver: pending_promotion (1 of 2)"), 1)
        self.assertEqual(line.count("Ben Signatory: whitelisted"), 1)
        self.assertIn("1 of 2 approvals recorded for this address.", line)
        self.assertIn("Contoso Legal, added at an address already approved for Northwind Supplies, stands approved at once and nobody is asked twice", line)
        self.assertEqual([p["status"] for p in self.leg.facts["payees"]], ["whitelisted", "whitelisted"])
        typed = [x for x in self.leg.exchanges if x.route == "POST /v1/payees" and x.station == "R6"]  # R6's two; R6s adds the Solana payee at its own station (Spec HRW-2)
        self.assertEqual(len(typed), 2)
        self.assertEqual(typed[1].sent["addresses"][0]["address"], D.OWNER_WALLET_FOR_TESTS + " ")  # sent as typed; the estate trims it
        self.assertTrue(all(x.sent["defaultChain"] == T.PAYEE_CHAIN for x in typed))  # the registry's id behind the name chosen from the page's list
        # R6's approvals are the pair's, once; the Solana payee stands beside R6's payees, not among them, so its pair is R6s's own (Spec HRW-2)
        approvals = [x for x in self.leg.exchanges if x.route.endswith("/approve") and "/payees/" in x.route and x.station == "R6"]
        self.assertEqual([x.who for x in approvals], ["Ada Approver", "Ben Signatory"])
        self.assertEqual([x.who for x in self.leg.exchanges if x.route.endswith("/approve") and "/payees/" in x.route and x.station == "R6s"], ["Ada Approver", "Ben Signatory"])

    def test_r7_and_r7b_pay_the_one_dollar_book_between_them_to_the_owners_wallet_and_nothing_else(self) -> None:
        runs = self.leg.facts["runs"]
        self.assertEqual([(r["station"], r["invoices"]) for r in runs], [("R7", ["HH-0001", "HH-0002"]), ("R7b", ["HH-0003"])])
        self.assertEqual(runs[0]["reference"], runs[1]["reference"])
        self.assertEqual(runs[0]["reference"], "S-" + S.DEFAULT_REFERENCE)
        self.assertNotEqual(runs[0]["id"], runs[1]["id"])
        self.assertEqual(self.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), sum(int(p.amount_minor) for p in A.payments()))
        self.assertEqual(self.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 1000000)  # one dollar of USDC, six decimals
        self.assertIn("the owner's wallet US$0.00 → US$0.51", line_of(self.leg, "R7"))
        self.assertIn("the owner's wallet US$0.51 → US$1.00", line_of(self.leg, "R7b"))
        self.assertIn("a second, different run (%s) under the same reference 'S-Payment run' as R7's (%s), the same day" % (runs[1]["id"], runs[0]["id"]),
                      line_of(self.leg, "R7b"))

    def test_the_screen_creates_and_submits_and_nobody_calls_execute(self) -> None:
        routes = [(x.station, x.who, x.method, re.sub(r"set-[0-9a-f]+", "<id>", x.path)) for x in self.leg.exchanges]
        for station in ("R7", "R7b"):
            self.assertIn((station, "Harriet Founder", "POST", "/v1/sets"), routes)
            self.assertIn((station, "Harriet Founder", "POST", "/v1/sets/<id>/submit"), routes)
        self.assertFalse(any(path.endswith("/execute") for _, _, _, path in routes))
        self.assertFalse(any(c["path"].endswith("/execute") for c in self.estate.calls))
        created = [x for x in self.leg.exchanges if x.route == "POST /v1/sets"]
        self.assertTrue(all(x.sent["reference"] == S.DEFAULT_REFERENCE and x.sent["walletId"] == self.leg.facts["wallet"]["walletId"] for x in created))

    def test_the_gas_account_is_credited_once_on_the_reviews_shortfall_sized_as_t26_sizes_it(self) -> None:
        credits = [r for r in self.estate.platform.requests if r["path"].endswith("/gas-account/credits")]
        self.assertEqual(len(credits), 1)
        self.assertEqual(json.loads(credits[0]["body"])["amount_usd_cents"], E.Runner.gas_credit_for(80))
        self.assertEqual(len(self.leg.facts["gas_credits"]), 1)
        self.assertIn("the review refused GAS_SHORTFALL", line_of(self.leg, "R7"))
        self.assertNotIn("GAS_SHORTFALL", line_of(self.leg, "R7b"))  # R7's credit covers R7b: no second cure without a second refusal

    def test_r8_finds_the_two_legs_agree_and_holds_each_walked_step_against_the_manual(self) -> None:
        line = line_of(self.leg, "R8")
        self.assertIn("the legs agree on R1/S1 pass, R2/S2 pass, R3/S3 pass, R4/S4 pass, R5/S5 pass, R6/S6 pass, R7/S7 pass, R7b/S7 pass", line)
        # HRW-1's fifteen, and the Solana road's six: R5s's two, R6s's two, R7s-2's one and R7s-3's one (R7s-1 stopped by name, so its three are not held)
        self.assertIn("the pages' next steps held against 21 of the Client Manual's words, for the steps this run walked", line)
        self.assertTrue(any(n.startswith("R1, beside the manual: the manual says 'Open the invitation link.") for n in self.leg.notes["R8"]))

    def test_r9_cancels_nothing_where_every_run_landed(self) -> None:
        self.assertIn("cancelled: none; left as they stand: %s settled, %s settled" % tuple(r["id"] for r in self.leg.facts["runs"]), line_of(self.leg, "R9"))
        self.assertFalse(any(c["path"].endswith("/cancel") for c in self.estate.calls))

    def test_every_station_records_the_pages_own_next_step(self) -> None:
        for station in ("R1", "R2", "R3", "R4", "R5", "R6", "R7", "R7b"):
            self.assertTrue(self.leg.next_steps[station], station)
        self.assertIn("What to do next, in the page's words", read(self.leg.report_path))

    def test_each_station_ends_with_a_screenshot_and_its_text(self) -> None:
        names = os.listdir(self.leg.folder.path)
        for station in R.STATION_IDS:
            if station == "R8":
                continue
            self.assertTrue(any(n.startswith("%s-" % station) and n.endswith("-end.png") for n in names), station)
            self.assertTrue(any(n.startswith("%s-" % station) and n.endswith("-end.txt") for n in names), station)

    def test_no_secret_reaches_the_run_folder(self) -> None:
        self.assertEqual(len(self.minted), 2)
        secrets = [self.s.link.split("#", 1)[1]] + [u.split("#", 1)[1] for u in self.minted]
        secrets += [row["csrfToken"] for row in self.estate.sessions.values()] + list(self.estate.sessions) + [self.estate.platform.admin_key]
        for name in ("harriet", "ada", "ben"):
            secrets.append(json.loads(read(os.path.join(self.leg.store_dir, "%s.json" % name)))["credential"]["privateKey"])
        for secret in secrets:
            self.assertNotIn(secret, self.written)
            self.assertNotIn(secret, "\n".join(self.leg.said))
        logged = [x.json["url"] for x in self.leg.exchanges if x.route == "POST /v1/invites"]
        self.assertEqual(logged, ["%s#%s" % (u.split("#", 1)[0], R.last4(u.split("#", 1)[1])) for u in self.minted])  # the token kept to its last four
        assertions = [x for x in self.leg.exchanges if x.route == "POST /v1/auth/login/verify"]
        self.assertTrue(assertions and all(len(x.sent["response"]["response"]["signature"]) <= 5 for x in assertions))

    def test_each_persons_credential_is_kept_0600_and_moves_with_its_signature_counter(self) -> None:
        for name in ("harriet", "ada", "ben"):
            path = os.path.join(self.leg.store_dir, "%s.json" % name)
            self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600, name)
            record = json.loads(read(path))
            self.assertEqual((record["kind"], record["person"], record["rpId"]), (R.CREDENTIAL_KIND, name, self.estate.rp_id))
            self.assertEqual(record["workspace"]["accountId"], self.estate.aap_account_id)
            raw = W.unb64(record["credential"]["credentialId"])
            row = next(r for k, r in self.estate.passkeys.items() if PK.b64url_decode(k) == raw)
            self.assertEqual(record["credential"]["signCount"], row["signCount"], name)  # saved after every ceremony, so the estate's counter and the file agree
        path = os.path.join(self.leg.store_dir, R.STATE_FILE)
        state = json.loads(read(path))
        self.assertEqual(state["estate"]["accountId"], self.estate.aap_account_id)
        self.assertEqual(state["wallet"]["walletNumber"], "2")
        self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)

    def test_the_report_is_the_api_legs_shape_with_the_pages_words_beside_the_store(self) -> None:
        text = read(self.leg.report_path)
        self.assertTrue(text.startswith("# AER 360 browser leg run — Harness Real World — %s — " % A.ESTATE["company"]))
        self.assertIn("| Station | Outcome | Line |", text)
        self.assertIn("| R7b The second press | pass |", text)
        self.assertIn("## Every request the browser made", text)
        self.assertIn("Came back, verbatim:", text)
        self.assertIn("The page said:", text)
        self.assertIn("Findings in this run: 0.", text)


# ======================================================================================================================
# Untidy births: without --email, and a page naming another estate.
# ======================================================================================================================
class TheBirthWithoutEmail(unittest.TestCase):
    def test_the_warning_stops_r1_naming_the_record_script_and_the_rerun_after_it_passes(self) -> None:
        s = Setting(birth_email=None)
        self.assertIn(S.NO_EMAIL_LINE, read(s.birth))
        first = s.walk()
        self.assertEqual(outcomes(first)["R1"], E.FAILED_PREREQUISITE)
        self.assertIn(R.EMAIL_NOT_RECORDED, line_of(first, "R1"))
        self.assertIn("dist-deploy/record-founder-emails.mjs", line_of(first, "R1"))
        self.assertIn("rerun with --from S1", line_of(first, "R1"))
        # the whole run stops there: a founder whose presses carry no name walks nothing more, and nothing is paid
        self.assertTrue(all(outcomes(first)[st] == E.NOT_RUN for st in R.STATION_IDS[1:]))
        self.assertEqual([(f.probe, f.kind) for f in first.findings], [(R.EMAIL_NOT_RECORDED, R.SCREEN)])
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 0)
        # the founder enrolled before the register was read, so the rerun signs in; the record script fills the blank row
        s.estate.record_founder_emails()
        second = s.walk(start_at="S1")
        self.assertEqual(outcomes(second)["R1"], E.PASS, line_of(second, "R1"))
        self.assertIn("signed in with the credential stored at", line_of(second, "R1"))
        self.assertIn("invitee_email %s — recorded by the record script after a birth without --email, whose one-line warning this run's printout carried: %r" % (
            T.REAL_WORLD_BIRTH_EMAIL, S.NO_EMAIL_LINE), line_of(second, "R1"))
        self.assertEqual(outcomes(second), ALL_PASS_ON_THE_BOOK, "\n".join(second.said))

    def test_a_blank_email_stops_the_run_even_where_the_printout_lost_the_warning(self) -> None:
        # invite.mjs prints its warning to standard error (invite.ts:159), so a printout saved with > alone lacks it: the stop does not depend on it
        s = Setting(birth_email=None, printout=lambda text: text.replace(S.NO_EMAIL_LINE + "\n", ""))
        leg = s.leg()
        leg.run()
        self.assertEqual(outcomes(leg)["R1"], E.FAILED_PREREQUISITE)
        self.assertIn("the printout this run read carries no warning that --email was left out (invite.mjs prints it to standard error, so a printout "
                      "saved without 2>&1 leaves it out): run the record script", line_of(leg, "R1"))
        self.assertTrue(all(outcomes(leg)[st] == E.NOT_RUN for st in R.STATION_IDS[1:]))

    def test_a_birth_under_another_address_is_a_finding(self) -> None:
        s = Setting(birth_email="someone.else@aeredium.io")
        leg = s.leg()
        leg.run()
        self.assertIn("the founder was born with another address", probes(leg, "R1"))


class TheStoredCredentials(unittest.TestCase):
    def test_a_printout_naming_no_estate_opens_no_link(self) -> None:
        s = Setting(printout=lambda text: "\n".join(l for l in text.splitlines() if not l.startswith("Invite for ")))
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R1"], E.FAILED_PREREQUISITE)
        self.assertIn("the printout names no estate", line_of(leg, "R1"))
        self.assertEqual(s.estate.calls, [])
        self.assertNotIn(s.link.split("#", 1)[1], everything_written(leg))

    def test_a_store_folder_of_its_own_for_every_base_but_production(self) -> None:
        tmp = tempfile.mkdtemp(prefix="hrw-store-")
        live = R.RealWorld(base=R.DEFAULT_BASE, store_root=tmp, runs_root=tmp, dry_folder=True, say=lambda t: None)
        other = R.RealWorld(base="https://estate.test:8443", store_root=tmp, runs_root=tmp, dry_folder=True, say=lambda t: None)
        self.assertEqual(live.store_dir, os.path.join(tmp, R.STORE_FOLDER))
        self.assertEqual(other.store_dir, os.path.join(tmp, R.STORE_FOLDER, "estate.test-8443"))

    def test_a_resume_with_nothing_stored_says_so_and_each_station_names_its_prerequisite(self) -> None:
        s = Setting()
        leg = s.walk(start_at="S5")
        self.assertIn("resume — Harriet Founder has no stored credential for this estate; the stations needing Harriet Founder say so", leg.said)
        self.assertEqual(outcomes(leg)["R5"], E.FAILED_PREREQUISITE)
        self.assertIn(R.NO_FOUNDER_SESSION, line_of(leg, "R5"))
        self.assertEqual(s.estate.calls, [])

    def test_a_credential_of_an_earlier_estate_is_set_aside_never_used_and_never_deleted(self) -> None:
        first = Setting()
        self.assertEqual(outcomes(first.walk())["R1"], E.PASS)
        reborn = W.ScreensEstate(aap_account_id="aap-account-reborn", platform=first.estate.platform, chain=first.estate.chain)
        later = Setting(estate=reborn)
        later.store = first.store  # the operator's one store, across a rebirth of the estate on the same platform
        leg = later.walk()
        self.assertEqual(outcomes(leg), ALL_PASS_ON_THE_BOOK, "\n".join(leg.said))
        self.assertTrue(any(n.startswith("the browser leg's state was of account %s and this birth's estate is account aap-account-reborn, so this run starts "
                                         "afresh (the earlier state kept at " % first.estate.aap_account_id) for n in leg.notes["start"]))
        self.assertIn("enrolled by the one-time link", line_of(leg, "R1"))
        self.assertTrue(any("was made on account %s, and this run's estate is account aap-account-reborn; it is not used" % first.estate.aap_account_id in n
                            for n in leg.notes["R1"]))
        folder = leg.store_dir
        for name in ("harriet", "ada", "ben", "state"):
            self.assertEqual(len([n for n in os.listdir(folder) if n.startswith(name + ".") and n != name + ".json"]), 1, name)
        aside = [n for n in os.listdir(folder) if n.startswith("harriet.") and n != "harriet.json"]
        self.assertEqual(json.loads(read(os.path.join(folder, aside[0])))["workspace"]["accountId"], first.estate.aap_account_id)
        self.assertEqual(json.loads(read(os.path.join(folder, "harriet.json")))["workspace"]["accountId"], "aap-account-reborn")


class TheWrongEstate(unittest.TestCase):
    def test_a_page_naming_an_estate_not_the_harnesss_own_stops_the_run_before_any_press(self) -> None:
        s = Setting(company="Someone Else Pty Ltd")
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R1"], E.FAIL)
        self.assertIn(R.WRONG_ESTATE, probes(leg, "R1"))
        self.assertIn("'Someone Else Pty Ltd', which is not one of the harness's own", line_of(leg, "R1"))
        self.assertTrue(all(outcomes(leg)[st] == E.NOT_RUN for st in R.STATION_IDS[1:]))
        self.assertFalse(any(e["kind"] == "press" for e in evidence_of(leg)))
        self.assertFalse(os.path.exists(os.path.join(leg.store_dir, "harriet.json")))
        self.assertEqual(s.estate.calls, [])  # the printout named another estate: the link was never opened

    def test_a_page_naming_the_other_harness_estate_than_the_printout_stops_the_run(self) -> None:
        s = Setting(printout=lambda text: text.replace("Invite for %s" % A.ESTATE["company"], "Invite for Harness Treasury Pty Ltd"))
        leg = s.walk()
        self.assertIn("the page names the estate %r, and this run's estate is 'Harness Treasury Pty Ltd'" % A.ESTATE["company"], line_of(leg, "R1"))
        self.assertTrue(all(outcomes(leg)[st] == E.NOT_RUN for st in R.STATION_IDS[1:]))

    def test_the_guard_admits_the_harnesss_own_estates_only(self) -> None:
        for name in ("Harness Holdings Pty Ltd", "Harness Treasury", "Harness Treasury Pty Ltd"):
            self.assertTrue(T.is_harness_estate(name), name)
        for name in ("Harness Holdings", "Someone Else Pty Ltd", "", None, "Harness Treasury-like Pty Ltd"):
            self.assertFalse(T.is_harness_estate(name), name)


# ======================================================================================================================
# The second leg on the same estate: --from, the duplicate screen, the replay, the wait.
# ======================================================================================================================
class TheResume(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.s = Setting()
        cls.first = cls.s.walk()
        cls.s.estate.age_runs(1)  # a day passes; the first run's payments stand within the screen's seven days
        cls.second = cls.s.walk(start_at="S7")

    def test_the_first_walk_passed(self) -> None:
        self.assertEqual(outcomes(self.first), ALL_PASS_ON_THE_BOOK)

    def test_from_s7_skips_r1_to_r6_and_signs_every_person_in_with_their_stored_credential(self) -> None:
        got = outcomes(self.second)
        self.assertEqual([got[s] for s in R.STATION_IDS[:6]], [E.SKIPPED] * 6)
        self.assertIn("resume — Harriet Founder signed in with the stored credential", self.second.said)
        self.assertIn("resume — Ada Approver signed in with the stored credential", self.second.said)
        self.assertIn("resume — Ben Signatory signed in with the stored credential", self.second.said)

    def test_the_duplicate_screen_is_confirmed_as_a_founder_confirms_it_naming_the_earlier_runs_payments(self) -> None:
        self.assertEqual((outcomes(self.second)["R7"], outcomes(self.second)["R7b"]), (E.PASS, E.PASS), "\n".join(self.second.said))
        ticks = [e for e in evidence_of(self.second) if e["kind"] == "tick" and S.ACKNOWLEDGE_REPEATS_WORDS in e["what"]]
        self.assertEqual([e["station"] for e in ticks], ["R7", "R7b"])
        again = [x for x in self.second.exchanges if x.route == "POST /v1/sets/review" and x.sent.get("duplicatesAcknowledged") is True]
        self.assertEqual(len(again), 2)
        created = [x for x in self.second.exchanges if x.route == "POST /v1/sets"]
        self.assertTrue(all(x.sent["duplicatesAcknowledged"] is True for x in created))
        self.assertIn("the page warns, word for word: \"", line_of(self.second, "R7"))
        self.assertIn(E.DUPLICATE_UNACKNOWLEDGED_SENTENCE, line_of(self.second, "R7"))
        notes = " ".join(self.second.notes["R7"])
        first_run = self.first.facts["runs"][0]["id"]
        self.assertIn("(Spec T28)", notes)
        self.assertIn(first_run, json.dumps([f for f in self.s.estate.sets.values()]))
        self.assertTrue(any(n.startswith("R7, beside the manual: the manual's word for the founder's confirmation of a repeat") for n in self.second.notes["R8"]))
        self.assertEqual(outcomes(self.second)["R8"], E.PASS, line_of(self.second, "R8"))

    def test_the_second_dollar_goes_to_the_owners_wallet_and_nowhere_else(self) -> None:
        self.assertEqual(self.s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 2 * 1000000)

    def test_a_step_the_rerun_did_not_walk_is_not_held_against_the_manual(self) -> None:
        # R7's Submit and landed, R7b's Submit and its replay sentence set beside the page, R7s-2's belt sentence and R7s-3's Re-read: the charter's, the wallets'
        # and the payees' steps not walked
        self.assertIn("held against 6 of the Client Manual's words, for the steps this run walked", line_of(self.second, "R8"))


class TheSecondPress(unittest.TestCase):
    def test_a_replay_refusal_of_the_second_run_is_a_finding_in_the_estates_words(self) -> None:
        s = Setting(estate=ReplayRefusingEstate())
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.PASS)
        self.assertEqual(outcomes(leg)["R7b"], E.FAIL)
        self.assertIn("R7b: the second run was refused as a replay", probes(leg, "R7b"))
        finding = next(f for f in leg.findings if f.probe == "R7b: the second run was refused as a replay")
        self.assertIn(REPLAY_SENTENCE, finding.page)
        self.assertEqual(finding.kind, R.REFUSED)
        self.assertIn("Submit this run created no run", line_of(leg, "R7b"))
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 510000)  # R7's half dollar and a cent, nothing more
        self.assertIn("a SCREEN fault at R7b", probes(leg, "R8"))

    def test_a_duplicate_naming_a_payment_of_this_run_is_a_finding_and_nothing_is_pressed(self) -> None:
        with mock.patch.object(T, "REAL_WORLD_SECOND_PRESS", ("P1",)):
            s = Setting()
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.PASS)
        self.assertEqual(outcomes(leg)["R7b"], E.FAIL)
        self.assertIn(E.REPEAT_WITHIN_RUN_PROBE % "R7b", probes(leg, "R7b"))
        self.assertIn("nothing was acknowledged and nothing created (Spec T28's bound)", line_of(leg, "R7b"))
        self.assertFalse(any(e["kind"] == "tick" and e["station"] == "R7b" for e in evidence_of(leg)))
        self.assertEqual(len([x for x in leg.exchanges if x.route == "POST /v1/sets"]), 1)
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 510000)


class TheRunThatDidNotLand(unittest.TestCase):
    def test_a_run_left_a_draft_is_a_finding_in_the_pages_words_and_r9_cancels_it_from_its_own_page(self) -> None:
        s = Setting(estate=DraftLeavingEstate())
        leg = s.walk()
        self.assertEqual((outcomes(leg)["R7"], outcomes(leg)["R7b"]), (E.FAIL, E.FAIL))
        self.assertIn("R7: the run stays a draft", probes(leg, "R7"))
        self.assertIn("not submitted (SET_NOT_EDITABLE", line_of(leg, "R7"))
        drafts = [r["id"] for r in leg.facts["runs"]]
        self.assertEqual(len(drafts), 2)
        self.assertEqual(outcomes(leg)["R9"], E.PASS)
        self.assertIn("cancelled: %s draft → cancelled (the page's Cancel), %s draft → cancelled (the page's Cancel)" % tuple(drafts), line_of(leg, "R9"))
        self.assertEqual([s.estate.sets[i]["status"] for i in drafts], ["cancelled", "cancelled"])
        presses = [e for e in evidence_of(leg) if e["station"] == "R9" and e["kind"] == "press"]
        self.assertEqual([e["what"].split(" on ")[0] for e in presses], ["pressed %r" % S.CANCEL_RUN] * 2)
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 0)

    def test_a_payment_refused_at_the_signing_is_read_on_the_runs_page_in_the_platforms_words(self) -> None:
        s = Setting(estate=SigningRefusingEstate())
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.FAIL)
        finding = next(f for f in leg.findings if f.probe == "R7: HH-0001 failed was not landed")
        self.assertEqual(finding.kind, R.ANSWERED_WITH_ERROR)
        self.assertIn(SigningRefusingEstate.SAID, finding.page)
        self.assertEqual(finding.store, SigningRefusingEstate.SAID)
        self.assertIn("0 of 2 payment(s) landed (no hash); the owner's wallet US$0.00 → US$0.00", line_of(leg, "R7"))
        self.assertNotIn("the owner's wallet moved by another figure", " ".join(probes(leg)))


class StrangerReviewingEstate(W.ScreensEstate):
    """An estate whose review names another address for the first row than the payee the page chose: the harness must press nothing."""

    STRANGER = T.checksum_address("0x" + "1234" * 10)

    def review(self, caller, charter, rows, acknowledged, source_address=None):  # type: ignore[no-untyped-def]
        out = super().review(caller, charter, rows, acknowledged, source_address)
        if out["payload"]["rows"]:
            out["payload"]["rows"][0]["address"] = self.STRANGER
        return out


class TheOwnersWallet(unittest.TestCase):
    def test_a_review_naming_another_address_stops_the_run_before_submit_and_nothing_moves(self) -> None:
        s = Setting(estate=StrangerReviewingEstate())
        leg = s.walk()
        self.assertEqual((outcomes(leg)["R7"], outcomes(leg)["R7b"]), (E.FAIL, E.NOT_RUN))
        self.assertIn(R.LITERAL_BOUND_ADDRESS % (StrangerReviewingEstate.STRANGER, D.OWNER_WALLET_FOR_TESTS, S.SUBMIT_RUN), line_of(leg, "R7"))
        self.assertEqual([(f.probe, f.kind) for f in leg.findings if f.station == "R7"], [("the run stopped", R.SCREEN)])
        self.assertFalse(any(x.route == "POST /v1/sets" for x in leg.exchanges))
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 0)
        self.assertEqual(s.estate.chain.balance_of(StrangerReviewingEstate.STRANGER), 0)

    def test_two_payees_that_read_alike_are_a_finding_and_neither_is_chosen(self) -> None:
        estate = W.ScreensEstate()
        estate.hold_payee("Northwind Supplies", T.PAYEE_CHAIN, T.checksum_address("0x" + "4321" * 10))  # an earlier payee of the same name elsewhere
        s = Setting(estate=estate)
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R6"], E.PASS, line_of(leg, "R6"))
        self.assertEqual(outcomes(leg)["R7"], E.FAIL)
        self.assertIn("R7: two payees read alike", probes(leg, "R7"))
        self.assertFalse(any(x.route == "POST /v1/sets" and x.station == "R7" for x in leg.exchanges))


class TwiceWrittenPaymentEntry(SC.PaymentEntry):
    """A Payee list that writes each approved payee twice, by its network's name and by its key: a page half brought over to the names."""

    def render(self) -> Any:
        page = super().render()
        for pull in [e for e in page.walk() if e.tag == "select" and e.label == S.PAYEE_LABEL]:
            by_name = "— %s —" % T.network_name(T.PAYEE_CHAIN)
            pull.children.extend(W.h("option", o.text().replace(by_name, "— %s —" % T.PAYEE_CHAIN), attrs=dict(o.attrs)) for o in list(pull.children) if by_name in o.text())
        return page


class TheNamesOfTheKeys(unittest.TestCase):
    """Spec HRW-6: a passkey is named once, when it is made; the sign-in page lists a browser's companies by their names; one payee is one line."""

    def test_the_name_is_read_and_kept_before_the_one_button_is_pressed(self) -> None:
        s = Setting()
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R1"], E.PASS, line_of(leg, "R1"))
        steps = [e["page"] for e in evidence_of(leg) if "the invitation page before the key" in str(e.get("what"))]
        self.assertEqual(len(steps), 3)  # the founder, then Ada and Ben, each before their own key
        self.assertEqual([k["called"] for k in s.estate.keys_made], [A.ESTATE["company"]] * 3)

    def test_an_invitation_page_that_offers_another_name_is_a_finding_and_the_walk_goes_on(self) -> None:
        class OtherName(SC.Invite):
            def mount(self) -> None:
                super().mount()
                self.called.value = "AERWallet"

        with mock.patch.object(SC, "Invite", OtherName):
            s = Setting()
            leg = s.walk()
        self.assertIn("the invitation page offers another name than the company's", probes(leg, "R1"))
        self.assertEqual(outcomes(leg)["R1"], E.PASS, line_of(leg, "R1"))
        self.assertEqual(s.estate.keys_made[0]["called"], "AERWallet")

    def test_an_invitation_page_that_names_no_company_is_never_pressed_and_its_link_is_not_spent(self) -> None:
        """
        As the first walk met it on 27 December 2026: an invitation made before its company was written in AER 360, whose page then knew no name. AER 360
        asks the platform for it since; a page that names none cannot be held to this run's estate, so its button is not pressed (Spec HRW-7).
        """
        estate = W.ScreensEstate()
        answered = estate.invite_options

        def nameless(body: Any) -> Any:
            status, page = answered(body)
            return status, dict(page, company=None)

        with mock.patch.object(estate, "invite_options", nameless):
            leg = Setting(estate=estate).walk()
        self.assertEqual(outcomes(leg)["R1"], E.FAIL)
        self.assertIn("the invitation page names no company", line_of(leg, "R1"))
        self.assertIn("nothing was pressed", line_of(leg, "R1"))
        self.assertIn(R.THE_LINK_STANDS, line_of(leg, "R1"))
        self.assertFalse(any(x.route == "POST /v1/auth/invite/verify" for x in leg.exchanges))
        self.assertEqual(estate.keys_made, [])

    def test_an_invitation_page_that_names_another_estate_is_never_pressed_and_its_link_is_not_spent(self) -> None:
        estate = W.ScreensEstate()
        answered = estate.invite_options

        def another(body: Any) -> Any:
            status, page = answered(body)
            return status, dict(page, company="Rehearsal House")

        with mock.patch.object(estate, "invite_options", another):
            s = Setting(estate=estate)
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R1"], E.FAIL)
        self.assertIn(R.NOT_PINNED_ESTATE % ("Rehearsal House", ", ".join(T.HARNESS_ESTATE_NAMES)), line_of(leg, "R1"))
        # What the guard has just refused, nobody is told to use (the security reading of pull request 43, finding 3).
        self.assertIn(R.ANOTHERS_LINK_STANDS, line_of(leg, "R1"))
        self.assertNotIn("use its link", line_of(leg, "R1"))
        self.assertFalse(any(x.route == "POST /v1/auth/invite/verify" for x in leg.exchanges))
        self.assertEqual(estate.keys_made, [])

    def test_the_company_is_opened_again_by_its_name_with_the_passkey_that_opened_it_and_no_other(self) -> None:
        s = Setting()
        asked: List[Tuple[str, ...]] = []
        real = W.Page.credentials_get

        def listening(page: Any, challenge: str, allow: Any = (), user_verification: str = "required") -> Any:
            asked.append(tuple(allow))
            return real(page, challenge, allow, user_verification)

        with mock.patch.object(W.Page, "credentials_get", listening):
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R2"], E.PASS, line_of(leg, "R2"))
        self.assertEqual(asked[0], ())  # a browser that has opened no company asks for any passkey of the site
        self.assertEqual(asked[1], (s.estate.keys_made[0]["passkey"],))  # and one that has opened it asks for the passkey that did, alone

    def stopped_before_anything_more(self, leg: Any, words: str) -> None:
        """
        R2 stops in those words, its browser is closed, and no later station walks signed out or in a session nobody vouched for (the security reading of pull
        request 42, finding 2): until Spec HRW-8 the fault was counted and the walk went on.
        """
        self.assertIn(words, line_of(leg, "R2"))
        self.assertTrue(leg.visitors[A.FOUNDER].closed)
        for station in ("R3", "R5", "R6", "R7"):
            self.assertIn("the founder has no session in this run", line_of(leg, station))
        self.assertFalse([x.route for x in leg.exchanges if x.station not in ("R1", "R2") and x.route.startswith("POST ")])

    def test_a_companys_button_that_opens_it_under_another_sign_in_stops_the_station_and_that_sign_in_is_not_kept(self) -> None:
        kept: List[Tuple[Any, Any]] = []
        with self.what_is_kept(kept):
            leg = self.opened_again_with(credentialId="00000000-0000-4000-8000-00000000beef")
        self.assertEqual(outcomes(leg)["R2"], E.FAIL)
        self.stopped_before_anything_more(leg, "the company's button opened it under another sign-in")
        self.assertTrue(kept)
        self.assertNotIn("00000000-0000-4000-8000-00000000beef", [sign_in for sign_in, _ in kept])

    def test_two_sign_ins_that_neither_answer_names_are_not_taken_for_one(self) -> None:
        estate = W.ScreensEstate()
        real = estate.login_verify

        def unnamed(body: Any, set_cookie: Any) -> Any:
            status, session = real(body, set_cookie)
            return status, dict(session, credentialId=None)

        with mock.patch.object(estate, "login_verify", unnamed):
            leg = Setting(estate=estate).walk()
        self.assertEqual(outcomes(leg)["R2"], E.FAIL)
        self.stopped_before_anything_more(leg, "the company's button opened it under another sign-in")

    def test_a_second_sign_in_that_names_no_company_stops_the_station_and_nothing_of_it_is_kept(self) -> None:
        """It repeats the sign-in that was signed out, so that alone would have written it over the stored one (the security reading of pull request 42, finding 1)."""
        for unnamed in ({}, None, {"name": ""}, {"name": "  "}):
            with self.subTest(workspace=unnamed):
                estate = W.ScreensEstate()
                real, times = estate.login_verify, []

                def answered(body: Any, set_cookie: Any, real: Any = real, times: List[int] = times, unnamed: Any = unnamed) -> Any:
                    status, session = real(body, set_cookie)
                    times.append(status)
                    return (status, dict(session, workspace=unnamed)) if len(times) == 2 else (status, session)

                kept: List[Tuple[Any, Any]] = []
                with self.what_is_kept(kept), mock.patch.object(estate, "login_verify", answered):
                    leg = Setting(estate=estate).walk()
                self.assertEqual(outcomes(leg)["R2"], E.FAIL)
                self.stopped_before_anything_more(leg, "the company's button opened a session that names no company")
                self.assertTrue(kept)
                self.assertEqual({company for _, company in kept}, {T.HARNESS_ESTATE_NAMES[0]})

    def test_a_companys_button_that_the_estate_refuses_or_fails_stops_the_station_and_closes_its_browser(self) -> None:
        """Two stops left the browser open, signed out, with the first sign-in still in hand (the security reading of pull request 43, finding 1)."""
        for answer, said in (((401, {"error": {"code": "NOT_AUTHENTICATED", "message": "That passkey did not open this company."}}), "NOT_AUTHENTICATED: That passkey did not open"),
                             ((500, {"error": {"code": "INTERNAL_ERROR", "message": "Something went wrong."}}), "INTERNAL_ERROR: Something went wrong")):
            with self.subTest(answer=answer[0]):
                estate = W.ScreensEstate()
                real, times = estate.login_verify, []

                def answered(body: Any, set_cookie: Any, real: Any = real, times: List[int] = times, answer: Any = answer) -> Any:
                    times.append(1)
                    return answer if len(times) == 2 else real(body, set_cookie)

                with mock.patch.object(estate, "login_verify", answered):
                    leg = Setting(estate=estate).walk()
                self.assertEqual(outcomes(leg)["R2"], E.FAIL)
                self.stopped_before_anything_more(leg, said)

    def test_the_keys_counter_is_kept_whatever_stops_the_second_sign_in(self) -> None:
        """The key was used, so its counter moved: a later run that came back with the older one would be refused by an estate that counts (finding 4)."""
        counts: List[Tuple[int, Any]] = []
        written: List[Dict[str, Any]] = []
        real_write = R.PK.write_private

        def listening(path: str, record: Any) -> Any:
            if isinstance(record, dict) and "estateCredentialId" in record:
                counts.append((int(record["credential"]["signCount"]), record["estateCredentialId"]))
                written.append(json.loads(json.dumps(record)))
            return real_write(path, record)

        estate = W.ScreensEstate()
        real, times = estate.login_verify, []

        def answered(body: Any, set_cookie: Any) -> Any:
            status, session = real(body, set_cookie)
            times.append((len(counts), session.get("credentialId")))
            return (status, dict(session, workspace={})) if len(times) == 2 else (status, session)

        with mock.patch.object(R.PK, "write_private", listening), mock.patch.object(estate, "login_verify", answered):
            leg = Setting(estate=estate).walk()
        self.stopped_before_anything_more(leg, "the company's button opened a session that names no company")
        before, after = counts[:times[1][0]], counts[times[1][0]:]
        self.assertTrue(after)
        self.assertGreater(after[0][0], before[-1][0])
        self.assertEqual({sign_in for _, sign_in in after}, {times[0][1]})  # under the sign-in it was stored under
        # THE COUNTER AND NOTHING ELSE: the record is what it was, but for the key as the authenticator holds it and the moment it was kept
        # (the security reading of pull request 45, finding 4).
        was, now = written[times[1][0] - 1], written[times[1][0]]
        self.assertEqual(changed(was, now), {"savedAt", "credential.signCount"})

    def test_nothing_of_the_session_that_stands_after_the_sign_out_comes_into_the_record_with_the_counter(self) -> None:
        """What a browser holds of a session once it was signed out is nobody's: here it names another sign-in and another company, and the record names neither."""
        written: List[Dict[str, Any]] = []
        real_write, real_press = R.PK.write_private, R.Visitor.press

        def listening(path: str, record: Any) -> Any:
            if isinstance(record, dict) and "estateCredentialId" in record:
                written.append(json.loads(json.dumps(record)))
            return real_write(path, record)

        def signed_out(self: Any, name: Any, *args: Any, **more: Any) -> Any:
            found = real_press(self, name, *args, **more)
            if name == S.SIGN_OUT:
                self.session = {"credentialId": "of-somebody-else", "workspace": {"id": "elsewhere", "name": "Another Company", "aapAccountId": "elsewhere"}}
            return found

        estate = W.ScreensEstate()
        real, times = estate.login_verify, []

        def answered(body: Any, set_cookie: Any) -> Any:
            status, session = real(body, set_cookie)
            times.append(len(written))
            return (status, dict(session, workspace={})) if len(times) == 2 else (status, session)

        with mock.patch.object(R.PK, "write_private", listening), mock.patch.object(R.Visitor, "press", signed_out), mock.patch.object(estate, "login_verify", answered):
            Setting(estate=estate).walk()
        was, now = written[times[1] - 1], written[times[1]]
        self.assertGreater(now["credential"]["signCount"], was["credential"]["signCount"])
        self.assertEqual(changed(was, now), {"savedAt", "credential.signCount"})

    def test_a_counter_is_kept_of_the_key_that_is_stored_and_of_no_other_and_no_session_is_read_for_it(self) -> None:
        leg = Setting(estate=W.ScreensEstate()).walk()
        path = leg.credential_path("harriet")
        with open(path, encoding="utf-8") as handle:
            stored = json.load(handle)
        key = stored["credential"]

        class Holds:
            """A person whose authenticator holds what this trial says, with no session at all."""
            key, name, session = "harriet", "Harriet Founder", None

            def __init__(self, *held: Any) -> None:
                self.held = list(held)

            def credentials(self) -> List[Dict[str, Any]]:
                return self.held

        def on_file() -> Dict[str, Any]:
            with open(path, encoding="utf-8") as handle:
                return json.load(handle)

        self.assertEqual(leg.keep_the_counter(Holds(dict(key, credentialId="another", signCount=99), dict(key, signCount=41, userHandle="what the browser says now"))), "")
        kept = on_file()
        self.assertEqual(kept["credential"]["signCount"], 41)
        self.assertEqual(changed(stored, kept), {"savedAt", "credential.signCount"})
        for held in ((), (dict(key, credentialId="another", signCount=99),)):
            self.assertEqual(leg.keep_the_counter(Holds(*held)), "their authenticator does not hold the key that is stored")
        # A COUNTER ONLY RISES, and is a whole number: nothing else is written over the only record there is of a key (the reading of 46, finding 2).
        for counter, words in ((40, "40"), (None, "null"), ("42", '"42"'), (True, "true"), (4.5, "4.5")):
            self.assertEqual(leg.keep_the_counter(Holds(dict(key, signCount=counter))), "their authenticator gives the counter %s, and 41 is stored" % words)
        self.assertEqual(changed(kept, on_file()), set())
        self.assertEqual(leg.keep_the_counter(Holds(dict(key, signCount=41))), "")  # it did not move, and stands
        os.remove(path)
        self.assertEqual(leg.keep_the_counter(Holds(dict(key, signCount=42))), "no key of theirs is stored")
        self.assertFalse(os.path.exists(path))

    def test_the_counter_is_kept_where_the_press_on_the_company_met_no_answer_and_one_that_is_not_kept_is_said(self) -> None:
        """The security reading of pull request 46, findings 2 and 3: the keeping stood after the press, and what it answered was dropped."""
        real, kept = R.Visitor.press, []
        real_keep = R.RealWorld.keep_the_counter

        def lost(self: Any, name: Any, *args: Any, **more: Any) -> Any:
            found = real(self, name, *args, **more)
            if more.get("why") == "the company, by its name":
                raise R.HarnessFault("the press on the company met no answer in time")
            return found

        def listening(self: Any, v: Any) -> str:
            kept.append(real_keep(self, v))
            return kept[-1]

        with mock.patch.object(R.Visitor, "press", lost), mock.patch.object(R.RealWorld, "keep_the_counter", listening):
            Setting(estate=W.ScreensEstate()).walk()
        self.assertEqual(kept, [""])
        with mock.patch.object(R.RealWorld, "keep_the_counter", lambda self, v: "their authenticator does not hold the key that is stored"):
            leg = Setting(estate=W.ScreensEstate()).walk()
        said = [f.said for f in leg.findings if "counter" in f.probe]
        self.assertEqual(said, ["their authenticator does not hold the key that is stored; the next run may come back with a counter the estate has seen already"])
        self.assertEqual(outcomes(leg)["R2"], E.PASS)  # it is the harness's own record, and no fault of the estate's
        self.assertEqual([line.split(": ")[0].strip() for line in leg.said if "counter of" in line], ["R2 finding"])

    def test_a_sign_out_that_met_no_answer_closes_the_browser_too(self) -> None:
        """The press stood before the place where whatever stops the station closes it (the security reading of pull request 45, finding 3)."""
        real = R.Visitor.press

        def lost(self: Any, name: Any, *args: Any, **more: Any) -> Any:
            found = real(self, name, *args, **more)
            if name == S.SIGN_OUT:
                raise R.StationStop("the press on Sign out met no answer in time")
            return found

        with mock.patch.object(R.Visitor, "press", lost):
            leg = Setting(estate=W.ScreensEstate()).walk()
        self.assertEqual(outcomes(leg)["R2"], E.FAIL)
        self.stopped_before_anything_more(leg, "the press on Sign out met no answer in time")

    def test_a_companys_button_that_opens_another_company_stops_the_run_and_nothing_of_it_is_kept(self) -> None:
        kept: List[Tuple[Any, Any]] = []
        with self.what_is_kept(kept):
            leg = self.opened_again_with(company="Rehearsal House")
        self.assertEqual(outcomes(leg)["R2"], E.FAIL)
        self.assertIn(R.NOT_PINNED_ESTATE % ("Rehearsal House", ", ".join(T.HARNESS_ESTATE_NAMES)), line_of(leg, "R2"))
        self.assertTrue(kept)
        self.assertNotIn("Rehearsal House", [company for _, company in kept])

    @staticmethod
    def what_is_kept(into: List[Tuple[Any, Any]]) -> Any:
        """Every credential the leg writes to its folder, by the sign-in and the company it is written under."""
        real = R.PK.write_private

        def listening(path: str, record: Any) -> Any:
            if isinstance(record, dict) and "estateCredentialId" in record:
                into.append((record["estateCredentialId"], (record.get("workspace") or {}).get("name")))
            return real(path, record)

        return mock.patch.object(R.PK, "write_private", listening)

    def test_a_company_whose_name_only_begins_as_this_ones_is_not_taken_for_it(self) -> None:
        """"Harness Holdings Two" begins as "Harness Holdings" does: the name is held whole, up to who signs in."""
        kept = SC.remember_company

        def another(app: Any, session: Dict[str, Any], passkey: str) -> None:
            kept(app, session, passkey)
            app.page.context.companies = [dict(c, company=c["company"] + " Two") for c in app.page.context.companies]

        with mock.patch.object(SC, "remember_company", another):
            leg = Setting().walk()
        self.assertEqual(outcomes(leg)["R2"], E.FAIL)
        self.stopped_before_anything_more(leg, "the sign-in page does not offer the company by its name, once")

    def opened_again_with(self, company: Optional[str] = None, credentialId: Optional[str] = None) -> Any:
        """A walk in which the second sign-in, the one by the company's own button, is answered with another company or another credential."""
        estate = W.ScreensEstate()
        real, times = estate.login_verify, []

        def answered(body: Any, set_cookie: Any) -> Any:
            status, session = real(body, set_cookie)
            times.append(status)
            if len(times) != 2:
                return status, session
            session = dict(session, credentialId=credentialId or session["credentialId"])
            return status, dict(session, workspace=dict(session["workspace"], name=company)) if company else session

        with mock.patch.object(estate, "login_verify", answered):
            return Setting(estate=estate).walk()

    def test_a_sign_in_page_that_lists_the_company_under_its_number_is_a_finding(self) -> None:
        def by_its_number(app: Any, session: Dict[str, Any], passkey: str) -> None:
            app.page.context.companies = [{"passkey": passkey, "estate": "e", "signIn": "s", "company": "195ef8e5-f3b4", "person": session.get("displayName")}]

        with mock.patch.object(SC, "remember_company", by_its_number):
            leg = Setting().walk()
        self.assertEqual(outcomes(leg)["R2"], E.FAIL)
        self.stopped_before_anything_more(leg, "the sign-in page does not offer the company by its name, once")

    def test_a_company_listed_twice_is_a_finding(self) -> None:
        kept = SC.remember_company

        def twice(app: Any, session: Dict[str, Any], passkey: str) -> None:
            kept(app, session, passkey)
            app.page.context.companies = app.page.context.companies * 2

        with mock.patch.object(SC, "remember_company", twice):
            leg = Setting().walk()
        self.assertEqual(outcomes(leg)["R2"], E.FAIL)
        self.stopped_before_anything_more(leg, "the sign-in page does not offer the company by its name, once")

    def test_a_payee_written_twice_in_the_list_is_a_finding_and_nothing_is_chosen(self) -> None:
        with mock.patch.object(SC, "PaymentEntry", TwiceWrittenPaymentEntry):
            leg = Setting().walk()
        self.assertEqual(outcomes(leg)["R7"], E.FAIL)
        self.assertIn("R7: one payee written twice", probes(leg, "R7"))
        self.assertIn("offers Northwind Supplies twice, by its network's name and by its key", line_of(leg, "R7"))
        self.assertIn("so nothing was chosen and nothing submitted", line_of(leg, "R7"))
        self.assertFalse(any(x.route == "POST /v1/sets" and x.station == "R7" for x in leg.exchanges))


class AFormInItsPlace(unittest.TestCase):
    """A form that opens beneath the button that asks for it (AER 360's Spec AER360-ELEVEN-1), used as a person uses it."""

    def founder_at(self, route: str) -> Any:
        """The founder on a page of an estate that has been walked: people were invited and payees added, so each list has something on it."""
        leg = Setting().walk()
        leg.open_browser()
        self.addCleanup(leg.close_browser)
        v = leg.visitor(A.FOUNDER)
        leg.sign_in(v)
        v.goto(route)
        return v

    @staticmethod
    def with_no_payee() -> Any:
        read = SC.Payees.load

        def none_yet(page: Any) -> None:
            read(page)
            page.payees = []

        return mock.patch.object(SC.Payees, "load", none_yet)

    def test_folded_it_is_opened_and_asked_for_again_it_is_not_folded(self) -> None:
        for route, opener in ((S.PEOPLE_ROUTE, S.INVITE_OPENS), (S.PAYEES_ROUTE, S.ADD_PAYEE_OPENS)):
            with self.subTest(opener=opener):
                v = self.founder_at(route)
                self.assertFalse(v.has(opener, role="group"))  # the list comes first
                self.assertTrue(v.opened(opener).count())
                self.assertTrue(v.opened(opener).count())

    def test_where_the_list_is_empty_the_page_opened_it_and_it_is_not_folded(self) -> None:
        with self.with_no_payee():
            v = self.founder_at(S.PAYEES_ROUTE)
            self.assertTrue(v.has(S.ADD_PAYEE_OPENS, role="group"))
            self.assertTrue(v.opened(S.ADD_PAYEE_OPENS).count())

    def test_a_press_that_met_the_page_opening_it_itself_is_made_again(self) -> None:
        """The page reads its list and opens the form; a press made in that moment folds it."""
        with self.with_no_payee():
            v = self.founder_at(S.PAYEES_ROUTE)
            looked: List[int] = []
            real = v.appears

            def late(locator: Any, seconds: float = R.ACTION_TIMEOUT_SECONDS) -> bool:
                looked.append(1)
                return False if len(looked) == 2 else real(locator, seconds)  # the button is there; the form, looked for in that moment, is not yet

            with mock.patch.object(v, "appears", late):
                self.assertTrue(v.opened(S.ADD_PAYEE_OPENS).count())


class ARefusedPaymentsRow(unittest.TestCase):
    """The row a finding quotes is the payment's own, by what the run's page shows of it (the security readings of pull requests 42, finding 3, and 43, finding 2)."""

    TOLD = "Your charter refused this payment. Change the amount and enter it again."
    NORTHWIND = "Northwind Supplies Approved payee 0x1a2b…3c4d 0.2 USDC Arbitrum One Failed — %s The exact words" % TOLD
    NORTHWIND_TWO = "Northwind Supplies Two Approved payee 0x5e6f…7a8b 0.2 USDC Arbitrum One Failed — %s The exact words" % TOLD
    CONTOSO = "Contoso Legal Approved payee 0x9c0d…1e2f 10.2 USDC Arbitrum One Failed — denied: policy"
    ROWS = ("Failed", NORTHWIND_TWO, NORTHWIND, CONTOSO)

    @classmethod
    def payment(cls, payee: str, minor: str, reason: str = "denied: policy", told: str = TOLD, asset: str = "USDC") -> Dict[str, Any]:
        return {"payeeName": payee, "amountMinor": minor, "asset": asset, "failureReason": reason, "founderSaid": told, "invoiceRef": "INV-1"}

    def test_it_is_found_by_its_payee_and_its_amount_each_held_whole(self) -> None:
        self.assertEqual(R.the_row_of(self.ROWS, self.payment("Northwind Supplies", "200000")), self.NORTHWIND)
        self.assertEqual(R.the_row_of(self.ROWS, self.payment("Northwind Supplies Two", "200000")), self.NORTHWIND_TWO)
        self.assertEqual(R.the_row_of(self.ROWS, self.payment("Contoso Legal", "10200000")), self.CONTOSO)
        # "10.2 USDC" is no payment of 0.2, and one refused for the same cause and quoted in the same sentence is not taken for another.
        self.assertEqual(R.the_row_of(self.ROWS, self.payment("Contoso Legal", "200000")), "")
        self.assertEqual(R.the_row_of(self.ROWS, self.payment("Tailspin Offices", "200000")), "")

    def test_two_rows_that_show_the_same_payee_and_amount_are_told_apart_by_the_payments_own_words_or_not_at_all(self) -> None:
        twice = ("Failed", self.NORTHWIND, self.NORTHWIND.replace(self.TOLD, "The network did not answer.").replace("The exact words", "timeout: no answer"))
        self.assertEqual(R.the_row_of(twice, self.payment("Northwind Supplies", "200000", "", self.TOLD)), twice[1])
        self.assertEqual(R.the_row_of(twice, self.payment("Northwind Supplies", "200000", "timeout: no answer", "")), twice[2])
        self.assertEqual(R.the_row_of(twice, self.payment("Northwind Supplies", "200000", "", "")), "")
        self.assertEqual(R.the_row_of(("Failed", self.NORTHWIND, self.NORTHWIND), self.payment("Northwind Supplies", "200000")), "")

    def test_an_amount_and_a_name_are_looked_for_in_their_own_columns_and_nowhere_else_in_the_row(self) -> None:
        """The security reading of pull request 45, finding 1: a sentence that says "0.2 USDC" is no amount, and a payee named after a badge is no other payee."""
        spoken = "Northwind Supplies Approved payee 0x1a2b…3c4d 5 USDC Arbitrum One Failed — A payment of 0.2 USDC was refused before it."
        self.assertEqual(R.the_row_of(("Failed", spoken), self.payment("Northwind Supplies", "200000")), "")
        self.assertEqual(R.the_row_of(("Failed", spoken, self.NORTHWIND), self.payment("Northwind Supplies", "200000")), self.NORTHWIND)
        self.assertEqual(R.the_row_of(("Failed", spoken), self.payment("Northwind Supplies", "5000000")), spoken)
        # A NAME THAT SPELLS EVERY COLUMN BEFORE ITS OWN (the security reading of pull request 46, finding 1): the row is of a payment of 5 to a payee so named.
        spells = "Northwind Supplies One-off 0x1a2b3c…9f8e7d 0.2 USDC"
        theirs = "%s Approved payee 0x5e6f7a…1b2c3d 5 USDC Arbitrum One Failed — denied: policy" % spells
        run = [self.payment("Northwind Supplies", "200000"), self.payment(spells, "5000000")]
        self.assertEqual(R.the_row_of(("Failed", theirs), run[0], run), "")
        self.assertEqual(R.the_row_of(("Failed", theirs, self.NORTHWIND), run[0], run), self.NORTHWIND)
        self.assertEqual(R.the_row_of(("Failed", theirs, self.NORTHWIND), run[1], run), theirs)
        # And one word of a name is no address, whoever else is in the run.
        self.assertEqual(R.the_row_of(("Failed", theirs.replace("0x1a2b3c…9f8e7d", "0xdead")), run[0]), "")
        named_after = "Northwind Supplies One-off Approved payee 0x9c0d…1e2f 0.2 USDC Arbitrum One Failed — denied: policy"
        self.assertEqual(R.the_row_of(("Failed", named_after), self.payment("Northwind Supplies", "200000")), "")
        self.assertEqual(R.the_row_of(("Failed", named_after, self.NORTHWIND), self.payment("Northwind Supplies", "200000")), self.NORTHWIND)

    def test_words_that_point_at_different_rows_name_none_and_a_payees_name_is_not_a_reason(self) -> None:
        first = "Denied Holdings Approved payee 0x1a2b…3c4d 0.2 USDC Arbitrum One Failed — The network did not answer."
        second = "Denied Holdings Approved payee 0x1a2b…3c4d 0.2 USDC Arbitrum One Failed — %s" % self.TOLD
        both = ("Failed", first, second)
        self.assertEqual(R.the_row_of(both, self.payment("Denied Holdings", "200000", "The network did not answer.", self.TOLD)), "")
        self.assertEqual(R.the_row_of(both, self.payment("Denied Holdings", "200000", "Denied Holdings", self.TOLD)), second)
        self.assertEqual(R.the_row_of(both, self.payment("Denied Holdings", "200000", "The network did not answer.", "")), first)
        # A SHORT REASON THAT IS A BADGE TOO: it is looked for in what the row says of the payment, and not beside the payee's name.
        badge = "Denied Holdings One-off 0x9c0d…1e2f 0.2 USDC Arbitrum One Failed — The network did not answer."
        reason = "Denied Holdings Approved payee 0x1a2b…3c4d 0.2 USDC Arbitrum One Failed — refused: One-off"
        self.assertEqual(R.the_row_of(("Failed", badge, reason), self.payment("Denied Holdings", "200000", "One-off", "")), reason)

    def test_a_payment_the_store_says_too_little_of_names_no_row(self) -> None:
        for less in ({"payeeName": ""}, {"amountMinor": None}, {"amountMinor": "x"}, {"amountMinor": "2²"}, {"amountMinor": "9" * 5000}, {"amountMinor": "٢٠٠٠٠٠"}, {"asset": "NONE"}):
            with self.subTest(less=less):
                self.assertEqual(R.the_row_of(self.ROWS, dict(self.payment("Northwind Supplies", "200000"), **less)), "")

    def test_an_amount_is_written_as_the_page_writes_it_in_its_column(self) -> None:
        for minor, asset, shown in (("300000", "USDC", "0.3"), ("1000000", "USDC", "1"), ("1", "USDC", "0.000001"), ("10000000", "USDC", "10"), ("1500000", "SOL", "0.0015")):
            self.assertEqual(R.amount_in_its_column(minor, asset), shown)

    def test_the_rows_of_the_pages_own_double_are_found(self) -> None:
        """The double draws the row as Runs.tsx does: both payments of a run refused for one cause, each with its own row."""
        with each_row_looked_for() as told:
            leg = Setting(estate=SigningRefusingEstate()).walk()
        # Each is looked for among the payments of its own run, and is one of them.
        self.assertTrue(told and all(mine in run for mine, run in told), told)
        shown = {f.probe.split(" ")[1]: f.page for f in leg.findings if f.probe.startswith("R7: ") and f.probe.endswith("was not landed")}
        self.assertEqual(len(shown), 2)
        self.assertEqual(len(set(shown.values())), 2)
        for page in shown.values():
            self.assertRegex(page, r"^\S.* USDC Arbitrum One ")

class TheWaitingRun(unittest.TestCase):
    """A run that waits for an approval is approved only on an inbox card that names it (the owner's second change of 9 October 2026)."""

    def test_a_card_that_names_no_run_is_never_pressed_a_finding_and_r9_cancels_the_waiting_runs(self) -> None:
        s = Setting(estate=WaitingEstate())  # the inbox as ApproverInbox.tsx renders it at b523cbf: no card names its run
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.FAIL)
        finding = next(f for f in leg.findings if f.probe == "R7: no card in the Approver inbox names this run")
        self.assertEqual(finding.kind, R.SCREEN)
        self.assertIn("Ada Approver's inbox lists 1 run(s) waiting — 1 naming no run, 0 naming another — and none names run %s" % leg.facts["runs"][0]["id"],
                      finding.said)
        self.assertIn("a card that names no run is never pressed", finding.said)
        self.assertFalse(any(c["method"] == "POST" and c["path"].startswith("/v1/approvals/") for c in s.estate.calls))
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 0)
        self.assertEqual(outcomes(leg)["R9"], E.PASS, line_of(leg, "R9"))
        self.assertTrue(all(s.estate.sets[r["id"]]["status"] == "cancelled" for r in leg.facts["runs"]))

    def test_a_card_that_links_to_its_run_is_approved_and_the_run_executes_on_that_press(self) -> None:
        with mock.patch.object(SC.Inbox, "CARD_NAMES_ITS_RUN", "link"):
            s = Setting(estate=WaitingEstate())
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.PASS, "\n".join(leg.said))
        self.assertIn("the page says \"Submitted: waiting for 1 approval.\"", line_of(leg, "R7"))
        self.assertIn("Ada Approver approved it in the Approver inbox", line_of(leg, "R7"))
        approvals = [x for x in leg.exchanges if x.route.startswith("POST /v1/approvals/") and x.route.endswith("/approve")]
        self.assertEqual([(x.station, x.who) for x in approvals], [("R7", "Ada Approver"), ("R7b", "Ada Approver")])
        self.assertEqual([x.path.split("/")[3] for x in approvals], [r["id"] for r in leg.facts["runs"]])
        self.assertFalse(any(c["path"].endswith("/execute") for c in s.estate.calls))
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 1000000)

    def test_the_card_the_runs_own_page_links_to_is_approved(self) -> None:
        with mock.patch.object(SC.Inbox, "CARD_NAMES_ITS_RUN", "anchor"):
            s = Setting(estate=WaitingEstate())
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.PASS, "\n".join(leg.said))
        self.assertIn("Ada Approver approved it in the Approver inbox", line_of(leg, "R7"))

    def test_a_card_that_names_another_run_is_never_pressed(self) -> None:
        with mock.patch.object(SC.Inbox, "CARD_NAMES_ITS_RUN", "link"):
            s = Setting(estate=DoubledInboxEstate())  # each run listed twice, the twin under another id
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.PASS, "\n".join(leg.said))
        pressed = [c["path"] for c in s.estate.calls if c["method"] == "POST" and c["path"].startswith("/v1/approvals/")]
        self.assertTrue(pressed)
        self.assertFalse(any("-twin" in p for p in pressed))


# ======================================================================================================================
# Money: the wallet the owner funds, the gas the review asks for.
# ======================================================================================================================
class TheMoney(unittest.TestCase):
    def test_a_wallet_short_of_the_book_stops_r7_naming_the_address_and_the_figure_and_the_harness_funds_nothing(self) -> None:
        s = Setting(new_wallet_usdc_cents=0)
        leg = s.walk()
        self.assertEqual((outcomes(leg)["R7"], outcomes(leg)["R7b"]), (E.FAILED_PREREQUISITE, E.FAILED_PREREQUISITE))
        wallet = leg.facts["wallet"]
        self.assertIn(R.WALLET_NOT_FUNDED, line_of(leg, "R7"))
        # asked once, for the whole of this run's book: R7's rows and R7b's
        self.assertIn("fund wallet 2 (%s) with US$1.00 of USDC on %s — this run's book needs US$1.00 from here and the chain reads US$0.00 there — then "
                      "rerun with --from S7" % (wallet["address"], T.C9_NETWORK_CHOICE), line_of(leg, "R7"))
        self.assertIn("with US$0.49 of USDC", line_of(leg, "R7b"))
        self.assertIn("then rerun with --from S7b", line_of(leg, "R7b"))
        self.assertIn("the harness funds no wallet, because funding a wallet is the owner's act", line_of(leg, "R7"))
        self.assertFalse(any(x.route == "POST /v1/sets" for x in leg.exchanges))
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 0)
        rpc = [e for e in evidence_of(leg) if e["kind"] == "outside" and "rpc" in e["route"]]
        self.assertTrue(rpc and all('"eth_call"' in json.dumps(e["sent"]) for e in rpc))

    def test_where_the_gas_covers_the_run_no_credit_is_made(self) -> None:
        s = Setting(initial_gas_cents=1000)
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.PASS, line_of(leg, "R7"))
        self.assertEqual(leg.facts["gas_credits"], [])
        self.assertFalse(any(r["path"].endswith("/gas-account/credits") for r in s.estate.platform.requests))

    def test_without_admin_env_the_entries_are_said_unread_and_the_receipt_speaks_for_them(self) -> None:
        s = Setting(admin_env=False, initial_gas_cents=1000)
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R3"], E.PASS, line_of(leg, "R3"))
        self.assertIn("the signing entries were not read before the interview: %s is not filed" % os.path.join(s.store, T.ADMIN_ENV_FILE), " ".join(leg.notes["R3"]))
        self.assertIn("the write's receipt: US$2 per payment and US$1000 per day written onto aer-accounts, Harriet Founder (author)", line_of(leg, "R3"))
        self.assertEqual(s.estate.platform.requests, [])

    def test_a_shortfall_without_admin_env_stops_r7_naming_the_missing_credential(self) -> None:
        s = Setting(admin_env=False)
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.FAILED_PREREQUISITE)
        self.assertIn(E.NO_ADMIN_CREDENTIAL, line_of(leg, "R7"))
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 0)

    def test_without_payee_env_r6_stops_and_nothing_is_paid(self) -> None:
        s = Setting(payee_env=False)
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R6"], E.FAILED_PREREQUISITE)
        self.assertIn(R.OWNER_PAYEE_NOT_FILED, line_of(leg, "R6"))
        self.assertEqual(outcomes(leg)["R7"], E.FAILED_PREREQUISITE)
        self.assertFalse(any(x.route == "POST /v1/payees" and x.station == "R6" for x in leg.exchanges))
        # the Solana payee is the harness's own second wallet, not an address from payee.env, so R6s adds it all the same (Spec T29 §0a.2) — and nothing is paid
        self.assertEqual([x.sent["displayName"] for x in leg.exchanges if x.route == "POST /v1/payees"], [A.SOLANA_PAYEE_NAME])
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 0)
        self.assertEqual(s.estate.solana.transfers, [])


# ======================================================================================================================
# The entries never set by hand (Spec HRW-1 §4, the fixture of 9 October).
# ======================================================================================================================
class TheEntries(unittest.TestCase):
    def test_an_entry_set_by_hand_before_the_interview_is_a_finding(self) -> None:
        estate = W.ScreensEstate()
        estate.platform.entries[estate.aap_account_id][0]["max_amount_per_tx_usd"] = 250
        s = Setting(estate=estate)
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R3"], E.FAIL)
        self.assertIn("a signing entry stood above zero before the interview", probes(leg, "R3"))

    def test_an_estate_before_version_15_asks_no_ceiling_and_writes_none(self) -> None:
        s = Setting(catalog_version=14)
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R3"], E.FAIL)
        self.assertIn("the interview did not ask C2 and C3", probes(leg, "R3"))
        self.assertIn("the write's receipt names no ceilings", probes(leg, "R3"))
        self.assertIn("an estate entry does not carry the estate's two figures", probes(leg, "R3"))

    def test_an_estate_in_production_mode_carries_the_charters_own_figures(self) -> None:
        estate = W.ScreensEstate()
        estate.workspace["realm"] = A.LIVE_REALM
        leg = Setting(estate=estate).walk()
        self.assertEqual(outcomes(leg)["R3"], E.PASS, line_of(leg, "R3"))
        line = line_of(leg, "R3")
        self.assertIn("the write's receipt: US$100 per payment and US$1000 per day written onto aer-accounts, Harriet Founder (author)", line)
        self.assertIn("the signing entries after the write: aer-accounts 100/1000, Harriet Founder (author) 100/1000", line)
        self.assertNotIn("once 100.00 was typed", line)  # no sentence of a limit stands beside a figure in production mode

    def test_an_estate_whose_receipt_names_the_charters_figure_in_limited_mode_is_a_finding(self) -> None:
        class Loose(W.ScreensEstate):
            """An estate in limited mode that writes the charter's own per-payment figure onto its entries: the hundred dollars of the charter, where its limit is two."""

            def write_interview(self, *args, **kw):  # type: ignore[no-untyped-def]
                status, answer = super().write_interview(*args, **kw)
                if status == 200 and (answer.get("receipt") or {}).get("ceilings"):
                    answer["receipt"]["ceilings"]["perPaymentUsd"] = 100
                    for entry in self.platform.entries[self.aap_account_id]:
                        entry["max_amount_per_tx_usd"] = 100
                return status, answer

        leg = Setting(estate=Loose()).walk()
        self.assertEqual(outcomes(leg)["R3"], E.FAIL, line_of(leg, "R3"))
        self.assertIn("an estate entry does not carry the estate's two figures", probes(leg, "R3"))


# ======================================================================================================================
# R8 on its own: the comparison with the API leg, the report fault, the manual.
# ======================================================================================================================
class TheTwoLegs(unittest.TestCase):
    def leg_with(self, mine: Dict[str, str], theirs: Optional[Dict[str, str]], company: str = A.ESTATE["company"]) -> R.RealWorld:
        tmp = tempfile.mkdtemp(prefix="hrw-r8-")
        if theirs is not None:
            write_api_report(tmp, theirs, company=company)
        leg = R.RealWorld(base=D.BASE, store_root=tmp, runs_root=os.path.join(tmp, "runs"), api_reports=tmp, say=lambda s: None, dry_folder=True)
        leg.estate_name = A.ESTATE["company"]
        walked = [st for st in R.STATION_IDS if st not in ("R8", "R9")]  # every station before R8, the Solana five among them (Spec HRW-2)
        leg.outcomes = [R.Outcome(st, mine.get(st, E.PASS), "a line") for st in walked]
        for st in walked:
            leg.next_steps[st].append(("a page", "a sentence"))
        leg.current = "R8"
        return leg

    def test_the_server_can_and_the_screen_cannot_is_a_screen_fault(self) -> None:
        leg = self.leg_with({"R4": E.FAIL}, ALL_PASS)
        outcome = leg.station_r8()
        self.assertEqual(outcome.outcome, E.FAIL)
        finding = next(f for f in leg.findings if f.probe == "a SCREEN fault at R4")
        self.assertIn("the server can; the screen cannot: the API leg passed S4 and the browser leg fail R4", finding.said)
        self.assertEqual(finding.kind, R.SCREEN)

    def test_the_reverse_is_a_report_fault_and_stops_the_run(self) -> None:
        leg = self.leg_with({}, dict(ALL_PASS, S6=E.FAIL))
        with self.assertRaises(R.RunStop) as stop:
            leg.station_r8()
        self.assertIn("a report fault in one of the legs: the browser leg passed R6 and the API leg fail S6", stop.exception.sentence)
        self.assertEqual(stop.exception.kind, R.HARNESS)
        leg.outcomes = [o for o in leg.outcomes if o.station != "R8"]
        outcome = leg.run_station("R8", "The two legs agree")
        self.assertEqual(outcome.outcome, E.FAIL)
        self.assertTrue(leg.stopped)

    def test_no_report_for_this_estate_is_a_prerequisite(self) -> None:
        leg = self.leg_with({}, ALL_PASS, company="Harness Treasury Pty Ltd")
        outcome = leg.run_station("R8", "The two legs agree")
        self.assertEqual(outcome.outcome, E.FAILED_PREREQUISITE)
        self.assertIn(R.NO_API_LEG_REPORT, outcome.line)

    def test_a_station_stopped_on_a_prerequisite_on_either_side_is_not_compared(self) -> None:
        leg = self.leg_with({"R6": E.FAILED_PREREQUISITE}, dict(ALL_PASS, S7=E.FAILED_PREREQUISITE))
        outcome = leg.station_r8()
        self.assertEqual(outcome.outcome, E.PASS, outcome.line)
        # the Solana five are absent from HRW-1's API report, so they are not compared either (Spec HRW-2)
        self.assertIn("not compared: R5s/S5s (pass, absent), R6/S6 (FAILED — prerequisite, pass), R6s/S6s (pass, absent), R7/S7 (pass, FAILED — prerequisite), "
                      "R7b/S7 (pass, FAILED — prerequisite), R7s-1/S7s-1 (pass, absent), R7s-2/S7s-2 (pass, absent), R7s-3/S7s-3 (pass, absent)", outcome.line)
        self.assertFalse(leg.findings)

    def test_nothing_compared_is_a_prerequisite_not_a_pass(self) -> None:
        leg = self.leg_with({}, ALL_PASS)
        leg.outcomes = [R.Outcome(st, E.SKIPPED, "resumed at R8") for st in R.STATION_IDS[:8]]
        outcome = leg.run_station("R8", "The two legs agree")
        self.assertEqual(outcome.outcome, E.FAILED_PREREQUISITE)
        self.assertIn(R.NOTHING_COMPARED, outcome.line)

    def test_a_station_the_api_leg_did_not_run_is_not_compared(self) -> None:
        leg = self.leg_with({}, {"S1": E.PASS, "S2": E.PASS})
        outcome = leg.station_r8()
        self.assertIn("not compared: R3/S3 (pass, absent)", outcome.line)
        self.assertEqual(outcome.outcome, E.PASS)

    def test_a_passing_station_that_left_no_next_step_is_a_finding(self) -> None:
        leg = self.leg_with({}, ALL_PASS)
        leg.next_steps["R5"] = []
        outcome = leg.station_r8()
        self.assertEqual(outcome.outcome, E.FAIL)
        self.assertIn("R5 left the founder no next step", probes(leg))

    def test_a_walked_step_whose_page_did_not_say_the_manuals_words_is_a_finding(self) -> None:
        leg = self.leg_with({}, ALL_PASS)
        leg.exchanges.append(R.Exchange("R5", "Harriet Founder", "POST", "/v1/workspace/wallets/options", 200, None, "{}", R.now_iso()))
        outcome = leg.station_r8()
        self.assertEqual(outcome.outcome, E.FAIL)
        finding = next(f for f in leg.findings if f.probe == "the manual and the page disagree at R5")
        self.assertEqual(finding.expected, S.WHOSE_WALLET_LEGEND)

    def test_a_walked_step_whose_control_is_named_otherwise_is_a_finding(self) -> None:
        leg = self.leg_with({}, ALL_PASS)
        leg.current = "R6"
        leg.exchanges.append(R.Exchange("R6", "Harriet Founder", "POST", "/v1/payees", 201, None, "{}", R.now_iso()))
        leg.step("press", "Harriet Founder", "pressed 'Add a payee' on /payees")
        leg.current = "R8"
        leg.station_r8()
        finding = next(f for f in leg.findings if f.probe == "the manual and the page disagree at R6")
        self.assertIn("and names 'Add payee'; the founder pressed [\"Add a payee\"]", finding.said)


# ======================================================================================================================
# The review of the code (9 October 2026): each defect it found, held here.
# ======================================================================================================================
class TheReviewOfTheCode(unittest.TestCase):
    def test_a_link_in_a_browser_error_is_never_printed_whole(self) -> None:
        s = Setting()
        token = s.link.split("#", 1)[1]
        real_goto = W.Page.goto

        def goto(page, url, **kw):  # type: ignore[no-untyped-def]
            if "/invite#" in url:
                raise W.FakeError("net::ERR_CONNECTION_RESET at %s" % url)
            return real_goto(page, url, **kw)

        with mock.patch.object(W.Page, "goto", goto):
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R1"], E.FAIL)
        self.assertIn("ERR_CONNECTION_RESET", line_of(leg, "R1"))
        self.assertNotIn(token, line_of(leg, "R1"))
        self.assertNotIn(token, "\n".join(leg.said))
        self.assertNotIn(token, everything_written(leg))

    def test_a_run_that_would_wait_is_not_submitted_where_no_approver_of_payments_is_here(self) -> None:
        s = Setting(estate=WaitingEstate())
        with mock.patch.object(SC.Inbox, "CARD_NAMES_ITS_RUN", "link"):
            first = s.walk()
        self.assertEqual(outcomes(first)["R7"], E.PASS, "\n".join(first.said))
        os.remove(os.path.join(first.store_dir, "ada.json"))
        s.estate.age_runs(1)
        second = s.walk(start_at="S7")
        self.assertEqual(outcomes(second)["R7"], E.FAILED_PREREQUISITE)
        self.assertIn("this run would wait for 1 approval(s), and no approver the charter names at C11 (Ada Approver) has a session in this run", line_of(second, "R7"))
        self.assertFalse(any(x.route == "POST /v1/sets" for x in second.exchanges))

    def test_a_refused_approval_leaves_the_run_waiting_and_r9_cancels_it(self) -> None:
        with mock.patch.object(SC.Inbox, "CARD_NAMES_ITS_RUN", "link"):
            s = Setting(estate=RefusingApprovalEstate())
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.FAIL)
        self.assertIn("Ada Approver's approval was refused", probes(leg, "R7"))
        self.assertTrue(all(s.estate.sets[r["id"]]["status"] == "cancelled" for r in leg.facts["runs"]))

    def test_a_refused_cancellation_fails_r9_in_the_estates_words(self) -> None:
        s = Setting(estate=RefusingCancelEstate())
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R9"], E.FAIL)
        finding = next(f for f in leg.findings if f.probe == "R9: a run this run made was not cancelled")
        self.assertEqual(finding.kind, R.REFUSED)
        self.assertIn("SET_NOT_EDITABLE", finding.said)

    def test_a_stop_while_resuming_is_said_and_classified_never_a_traceback(self) -> None:
        s = Setting()
        first = s.walk()
        path = os.path.join(first.store_dir, R.STATE_FILE)
        state = json.loads(read(path))
        state["estate"]["company"] = "Harness Treasury Pty Ltd"  # the state of another of the harness's estates
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(state, handle)
        second = s.walk(start_at="S5", birth=False)
        self.assertIn(R.WRONG_ESTATE, probes(second, "resume"))
        self.assertEqual([outcomes(second)[st] for st in R.STATION_IDS[4:]], [E.NOT_RUN] * len(R.STATION_IDS[4:]))
        self.assertTrue(os.path.isfile(second.report_path))

    def test_chromium_that_will_not_launch_is_the_harnesss_own_failure_with_its_install_sentence(self) -> None:
        s = Setting()

        class NoChromium:
            def launch(self, headless: bool = True, **_: Any) -> Any:
                raise W.FakeError("Executable doesn't exist at ~/Library/Caches/ms-playwright/chromium-1228/chrome-mac/Chromium.app")

        class Started:
            chromium = NoChromium()

            def stop(self) -> None:
                pass

        leg = R.RealWorld(base=D.BASE, store_root=s.store, birth=s.birth, runs_root=os.path.join(s.tmp, "runs-x"), api_reports=s.tmp,
                          driver=R.Driver(Started, W.FakeTimeout, W.FakeError), transport=s.estate, say=lambda t: None, time_scale=0.001)
        with self.assertRaises(R.HarnessFault) as fault:
            leg.run()
        self.assertIn("Chromium would not launch through Playwright (Executable doesn't exist", str(fault.exception))
        self.assertIn("-m playwright install chromium. Nothing was opened and nothing was sent", str(fault.exception))
        self.assertEqual(s.estate.calls, [])

    def test_an_entry_superseded_at_zero_is_not_the_estates_own(self) -> None:
        estate = W.ScreensEstate()
        estate.platform.entries[estate.aap_account_id].append({"id": "pe-old", "name": "aer-accounts", "access_type": "sign+audit", "active": True,
                                                               "superseded_by": "pe-new", "max_amount_per_tx_usd": 0, "max_amount_per_day_usd": 0})
        s = Setting(estate=estate)
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R3"], E.PASS, line_of(leg, "R3"))
        self.assertIn("the signing entries after the write: aer-accounts 2/1000, Harriet Founder (author) 2/1000 (and 1 not in force)", line_of(leg, "R3"))

    def test_a_page_that_refuses_the_typed_space_itself_sends_nothing_and_the_address_is_typed_again(self) -> None:
        refuses = SC.payee_address_refusal

        def strict(chain: str, address: str) -> Optional[Dict[str, Any]]:
            if address != address.strip():
                return {"code": "ADDRESS_MALFORMED", "message": "That is not an address Arbitrum One can pay, so nothing was saved."}
            return refuses(chain, address)

        with mock.patch.object(SC, "payee_address_refusal", strict):
            s = Setting()
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R6"], E.PASS, line_of(leg, "R6"))
        self.assertIn("the page refused the address typed with a trailing space before anything was sent", line_of(leg, "R6"))
        self.assertEqual(len([x for x in leg.exchanges if x.route == "POST /v1/payees" and x.station == "R6"]), 2)
        # R6s meets the same strict page with the Solana address pasted with a trailing space, and pastes it again too
        self.assertIn("the page refused the address pasted with a trailing space before anything was sent", line_of(leg, "R6s"))
        self.assertEqual(len([x for x in leg.exchanges if x.route == "POST /v1/payees" and x.station == "R6s"]), 1)

    def test_a_payee_an_earlier_attempt_left_proposed_is_taken_on_never_added_again(self) -> None:
        estate = W.ScreensEstate()
        estate.hold_payee("Northwind Supplies", T.PAYEE_CHAIN, D.OWNER_WALLET_FOR_TESTS, whitelist_status="proposed")
        s = Setting(estate=estate)
        leg = s.walk()
        self.assertEqual(outcomes(leg)["R6"], E.PASS, line_of(leg, "R6"))
        self.assertIn("Northwind Supplies stands proposed at the owner's wallet (an earlier attempt's), taken on from there and not added again", line_of(leg, "R6"))
        self.assertEqual([x.sent["displayName"] for x in leg.exchanges if x.route == "POST /v1/payees" and x.station == "R6"], ["Contoso Legal"])

    def test_every_stop_is_classified(self) -> None:
        s = Setting(estate=ReplayRefusingEstate())
        leg = s.walk()
        stop = next(f for f in leg.findings if f.probe == "R7b stopped")
        self.assertEqual(stop.kind, R.REFUSED)
        self.assertIn("Submit this run created no run", stop.said)


# ======================================================================================================================
# The owner's three changes of 9 October 2026: the guard inside the shell, the inbox card that names its run, the literal bound.
# ======================================================================================================================
class TheGuardInsideTheShell(unittest.TestCase):
    def visitor_on(self, render: Callable[[], Any], path: str) -> R.Visitor:
        """The founder's context on a page of the test's own making: what the guard reads is what the page renders, at the path given."""
        s = Setting()
        leg = R.RealWorld(base=D.BASE, store_root=s.store, runs_root=os.path.join(s.tmp, "runs-g"), api_reports=s.tmp, driver=s.world.driver(),
                          transport=s.estate, say=lambda t: None, time_scale=0.001, dry_folder=True)
        leg.estate_name = A.ESTATE["company"]
        leg.open_browser()
        v = leg.visitor(A.FOUNDER)
        v.page.app = mock.Mock(csrf=None, render=render)
        v.page.url = s.estate.origin + path
        return v

    @staticmethod
    def shell(brand: Any) -> Any:
        return W.h("html", W.h("header", W.h("p", SC.hidden("Company: "), brand, cls="brand-banner-company"), "AER 360", attrs={"role": "banner"}),
                   W.h("div", W.h("nav", W.h("a", "Payees", attrs={"href": "/payees"}), attrs={"aria-label": "Sections"}),
                       W.h("main", W.h("h1", "Payees and counterparties"), W.h("button", "Add payee", click=lambda: None))))

    def test_a_page_inside_the_shell_that_names_no_estate_stops_the_run(self) -> None:
        v = self.visitor_on(lambda: self.shell(None), "/payees")
        with self.assertRaises(R.RunStop) as stop:
            v.guard()
        self.assertEqual(stop.exception.prerequisite, R.WRONG_ESTATE)
        self.assertEqual(stop.exception.sentence, R.NO_ESTATE_IN_THE_SHELL % "/payees")
        with self.assertRaises(R.RunStop):
            v.press("Add payee")

    def test_a_page_inside_the_shell_that_names_the_harnesss_estate_passes(self) -> None:
        v = self.visitor_on(lambda: self.shell(A.ESTATE["company"]), "/payees")
        v.guard()

    def test_only_the_sign_in_and_invitation_pages_may_name_no_estate(self) -> None:
        sign_in = self.visitor_on(lambda: W.h("html", W.h("main", W.h("h1", S.SIGN_IN_HEADING))), "/")
        sign_in.guard()
        invitation = self.visitor_on(lambda: W.h("html", W.h("main", W.h("h1", "Harriet Founder, create your key"))), S.INVITE_ROUTE)
        invitation.guard()
        elsewhere = self.visitor_on(lambda: W.h("html", W.h("main", W.h("h1", "Loading…"))), "/entry")
        with self.assertRaises(R.RunStop) as stop:
            elsewhere.guard()
        self.assertEqual(stop.exception.sentence, R.NOT_A_PAGE_WITHOUT_THE_SHELL % ("/entry", "Loading…"))

    def test_a_walk_whose_shell_names_no_estate_stops_at_the_first_press_inside_it(self) -> None:
        with mock.patch.object(SC.App, "BANNER_NAMES_COMPANY", False):
            s = Setting()
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R1"], E.FAIL)
        self.assertIn(R.NO_ESTATE_IN_THE_SHELL % "/onboarding", line_of(leg, "R1"))
        self.assertTrue(all(outcomes(leg)[st] == E.NOT_RUN for st in R.STATION_IDS[1:]))
        self.assertEqual([(f.probe, f.kind) for f in leg.findings], [(R.WRONG_ESTATE, R.SCREEN)])


def book_with(**amounts: str) -> Callable[[], List[A.Payment]]:
    """The book in force with some payments' amounts changed (P1="1.50"): what a book changed past the one-dollar law would ask."""
    book = A.payments
    return lambda: [p._replace(amount=amounts[p.key]) if p.key in amounts else p for p in book()]


class TheLiteralBound(unittest.TestCase):
    def test_the_bound_is_a_literal_in_the_module_beside_the_books(self) -> None:
        self.assertEqual(R.RUN_CEILING_CENTS, 100)
        self.assertEqual(T.ONE_DOLLAR_MINOR, R.RUN_CEILING_CENTS * 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2))
        source = read(os.path.join(ROOT, "aer360_real_world.py"))
        self.assertIn("\nRUN_CEILING_CENTS = 100\n", source)

    def test_a_press_above_one_dollar_is_never_submitted_and_the_run_stops(self) -> None:
        with mock.patch.object(A, "payments", book_with(P1="1.50")):
            s = Setting()
            leg = s.walk()
        self.assertEqual((outcomes(leg)["R7"], outcomes(leg)["R7b"]), (E.FAIL, E.NOT_RUN))
        self.assertIn(R.LITERAL_BOUND_TOTAL % (151, 0, 100, S.SUBMIT_RUN), line_of(leg, "R7"))
        self.assertEqual([(f.probe, f.kind) for f in leg.findings if f.station == "R7"], [("the run stopped", R.HARNESS)])
        self.assertFalse(any(x.route == "POST /v1/sets" for x in leg.exchanges))
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 0)

    def test_the_two_presses_together_are_held_to_one_dollar(self) -> None:
        with mock.patch.object(A, "payments", book_with(P1="0.60")):  # R7 pays 61 cents, so R7b's 49 would take the run to 110
            s = Setting()
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R7"], E.PASS, line_of(leg, "R7"))
        self.assertEqual(leg.facts["submitted_cents"], 61)
        self.assertEqual(outcomes(leg)["R7b"], E.FAIL)
        self.assertIn(R.LITERAL_BOUND_TOTAL % (49, 61, 100, S.SUBMIT_RUN), line_of(leg, "R7b"))
        self.assertEqual(len([x for x in leg.exchanges if x.route == "POST /v1/sets"]), 1)
        self.assertEqual(s.estate.chain.balance_of(D.OWNER_WALLET_FOR_TESTS), 610000)

    def test_the_book_as_it_stands_is_within_the_bound(self) -> None:
        s = Setting()
        leg = s.walk()
        self.assertEqual([r["cents"] for r in leg.facts["runs"]], [51, 49])
        self.assertEqual(leg.facts["submitted_cents"], R.RUN_CEILING_CENTS)


class TheQueryRedacted(unittest.TestCase):
    def test_a_routes_query_string_is_redacted_and_nothing_else(self) -> None:
        self.assertEqual(R.redact_query("GET /v1/aer360/wallets?holder=0xabc&min=100"), "GET /v1/aer360/wallets?<redacted>")
        self.assertEqual(R.redact_query("POST https://platform.test/v1/admin/accounts/a/policies?key=value"), "POST https://platform.test/v1/admin/accounts/a/policies?<redacted>")
        self.assertEqual(R.redact_query("POST /v1/sets"), "POST /v1/sets")
        self.assertEqual(R.redact_query("GET /v1/aer360/wallets?"), "GET /v1/aer360/wallets?")

    def test_no_query_reaches_evidence_jsonl_or_the_report(self) -> None:
        held = "0xfeedface0held0in0the0query"

        def load(page: Any) -> None:
            page.payload = page.app.get("/v1/aer360/wallets?holder=%s&min=100" % held)

        with mock.patch.object(SC.Wallets, "load", load):
            s = Setting()
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R5"], E.PASS, line_of(leg, "R5"))
        self.assertTrue(any(x.path == "/v1/aer360/wallets?holder=%s&min=100" % held for x in leg.exchanges))  # the page asked it so
        routes = [e["route"] for e in evidence_of(leg) if e.get("route")]
        self.assertIn("GET /v1/aer360/wallets?<redacted>", routes)
        self.assertFalse(any("?" in r and not r.endswith("?<redacted>") and not r.endswith("?") for r in routes), routes)
        self.assertNotIn(held, read(os.path.join(leg.folder.path, "evidence.jsonl")))
        self.assertNotIn(held, read(leg.report_path))


# ======================================================================================================================
# The command line, the plan, and the harness's own failures.
# ======================================================================================================================
class TheCommandLine(unittest.TestCase):
    def run_main(self, argv: List[str]) -> Tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = R.main(argv)
        return code, out.getvalue()

    def test_without_i_mean_it_nothing_is_opened_and_the_plan_is_printed(self) -> None:
        with mock.patch.object(R, "live_driver", side_effect=AssertionError("no browser without --i-mean-it")):
            code, said = self.run_main([])
        self.assertEqual(code, 2)
        self.assertIn(R.I_MEAN_IT % R.DEFAULT_BASE, said)
        for station, title in R.STATIONS:
            self.assertIn("%s %s — " % (station, title), said)
        self.assertIn("The book on %s: US$1.00 in all, every payment to the owner's wallet (Spec T24)." % T.PAYEE_CHAIN, said)
        self.assertIn("Ada Approver from the seat the charter gives them (its Invite), Ben Signatory from the form", said)

    def test_from_names_the_api_legs_stations_too(self) -> None:
        self.assertEqual([R.normalise_station(x) for x in ("S5", "R5", "s7b", "R7b", "S7")], ["R5", "R5", "R7b", "R7b", "R7"])
        # Spec HRW-2: the Solana five by the API leg's names
        self.assertEqual([R.normalise_station(x) for x in ("S5s", "R5S", "s6s", "S7s-1", "r7s-2", "R7s-3")], ["R5s", "R5s", "R6s", "R7s-1", "R7s-2", "R7s-3"])
        self.assertEqual(R.STATION_IDS, ["R1", "R2", "R3", "R4", "R5", "R5s", "R6", "R6s", "R7", "R7b", "R7s-1", "R7s-2", "R7s-3", "R8", "R9"])
        self.assertEqual([R.API_LEG_STATION[s] for s in ("R5s", "R6s", "R7s-1", "R7s-2", "R7s-3")], ["S5s", "S6s", "S7s-1", "S7s-2", "S7s-3"])
        with self.assertRaises(R.HarnessFault) as fault:
            R.normalise_station("S12")
        self.assertIn("no station called S12", str(fault.exception))
        code, said = self.run_main(["--from", "S5"])
        self.assertEqual(code, 2)
        self.assertIn("R4 People — skipped: resumed at R5", said)
        code, said = self.run_main(["--from", "S12", "--i-mean-it"])
        self.assertEqual((code, said.strip()), (2, "no station called S12; the stations are %s (S<n> names the same station as R<n>)" % ", ".join(R.STATION_IDS)))

    def test_playwright_missing_is_the_harnesss_own_failure_with_the_install_sentence(self) -> None:
        real_import = builtins.__import__

        def no_playwright(name, *args, **kwargs):  # type: ignore[no-untyped-def]
            if name.startswith("playwright"):
                raise ImportError("No module named 'playwright'")
            return real_import(name, *args, **kwargs)

        with mock.patch.object(builtins, "__import__", no_playwright):
            with self.assertRaises(R.HarnessFault) as fault:
                R.live_driver()
            self.assertIn("Playwright for Python is not importable", str(fault.exception))
            self.assertIn("-m pip install --user playwright, then", str(fault.exception))
            self.assertIn("-m playwright install chromium. Nothing was opened and nothing was sent", str(fault.exception))
            tmp = tempfile.mkdtemp(prefix="hrw-cli-")
            estate = W.ScreensEstate()
            link = estate.mint_founder_link()
            with open(os.path.join(tmp, "birth.txt"), "w", encoding="utf-8") as handle:
                handle.write(estate.birth_printout(link))
            code, said = self.run_main(["--i-mean-it", "--store", tmp, "--out", tmp, "--birth", os.path.join(tmp, "birth.txt")])
        self.assertEqual(code, 2)
        self.assertIn("The harness could not start — its own failure, not the estate's: Playwright for Python is not importable", said)
        self.assertNotIn(link.split("#", 1)[1], said)

    def test_a_control_not_found_is_named_as_the_harnesss_own_failure_with_its_screenshot(self) -> None:
        with mock.patch.object(S, "CREATE_IT", "Create it now"):
            s = Setting()
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R5"], E.FAIL)
        finding = next(f for f in leg.findings if f.station == "R5")
        self.assertEqual((finding.probe, finding.kind), ("the harness's own failure", R.HARNESS))
        self.assertIn("the harness found no button 'Create it now' on /wallets within 180 s (as Harriet Founder; screenshot R5-", finding.said)
        self.assertIn("the harness could not complete this station — its own failure, not the estate's", line_of(leg, "R5"))


# ======================================================================================================================
# The pure helpers: the vocabulary, the figures, the birth printout.
# ======================================================================================================================
class TheHelpers(unittest.TestCase):
    def test_every_answer_is_classified_in_the_api_legs_vocabulary(self) -> None:
        refusal = {"error": {"code": "X", "message": "no"}}
        self.assertEqual([R.kind_of(st, refusal) for st in (401, 403, 404, 409, 422, 429)], [R.REFUSED] * 6)
        self.assertEqual(R.kind_of(502, refusal), R.REFUSED)
        self.assertEqual(R.kind_of(502, None), R.UNREACHABLE)
        self.assertEqual(R.kind_of(400, refusal), R.MALFORMED_QUESTION)
        self.assertEqual([R.kind_of(st, None) for st in (0, 500, 503)], [R.UNREACHABLE] * 3)
        self.assertEqual(R.kind_of(200, {"failureReason": "x"}), R.ANSWERED_WITH_ERROR)

    def test_a_refusal_is_told_in_the_other_partys_words(self) -> None:
        body = {"error": {"code": "SIGNATURE_NOT_COUNTED", "message": "The access platform did not count your approval.", "detail": {"platformSaid": "not authorized"}}}
        self.assertEqual(R.refusal_words(body), "SIGNATURE_NOT_COUNTED: The access platform did not count your approval. (not authorized)")
        self.assertEqual(R.refusal_words({"ok": True}), "")

    def test_figures_are_typed_as_a_person_types_them(self) -> None:
        self.assertEqual((R.cents_text("10000"), R.cents_text("100000"), R.cents_text("5")), ("100.00", "1,000.00", "0.05"))
        self.assertEqual((R.money_text(500000), R.money_text(10000), R.money_text(490000)), ("0.50", "0.01", "0.49"))
        self.assertEqual(R.fold(" ADA.Approver@aeredium.io"), "ada.approver@aeredium.io")

    def test_the_birth_printout_is_read_for_its_facts(self) -> None:
        estate = W.ScreensEstate()
        link = estate.mint_founder_link()
        facts = R.parse_birth(estate.birth_printout(link))
        self.assertEqual((facts["link"], facts["account_id"], facts["founder_credential"], facts["company"], facts["display_name"], facts["email"], facts["no_email_warning"]),
                         (link, estate.aap_account_id, estate.founder_credential, A.ESTATE["company"], "Harriet Founder", T.REAL_WORLD_BIRTH_EMAIL, None))
        bare = R.parse_birth(estate.birth_printout(link, email=None))
        self.assertEqual((bare["email"], bare["no_email_warning"]), (None, S.NO_EMAIL_LINE))

    def test_a_pattern_matched_control_is_said_by_its_visible_word(self) -> None:
        self.assertEqual((R.shown(S.SEAT_INVITE), R.shown(S.SEAT_WITHDRAW), R.shown(S.ADD_PAYEE)), ("Invite …", "Withdraw it …", "Add payee"))


# ======================================================================================================================
# The tables: the untidy fixtures beside their rulings, the split of the book, the manual's words.
# ======================================================================================================================
class TheTables(unittest.TestCase):
    def test_every_untidy_fixture_names_the_ruling_or_spec_that_made_it_a_rule(self) -> None:
        self.assertEqual(len(T.UNTIDY_FIXTURES), 10)  # HRW-1's eight, and HRW-2 §4's two of the Solana road
        for fixture, source in T.UNTIDY_FIXTURES:
            self.assertTrue(fixture and source, fixture)
            self.assertRegex(source, r"Spec|ruling|Manual|owner", fixture)
        words = " ".join(f for f, _ in T.UNTIDY_FIXTURES)
        for habit in ("--email", "capitals", "display name", "twice", "trailing space", "default", "never set by hand"):
            self.assertIn(habit, words)

    def test_the_typed_addresses_carry_capitals_and_surrounding_spaces_and_fold_to_the_book(self) -> None:
        self.assertEqual(T.REAL_WORLD_TYPED_ADDRESSES["harriet"], "Harriet.Founder@aeredium.io ")
        self.assertEqual(T.REAL_WORLD_TYPED_ADDRESSES["ada"], " ADA.Approver@aeredium.io")
        self.assertEqual(R.fold(T.REAL_WORLD_TYPED_ADDRESSES["harriet"]), T.REAL_WORLD_BIRTH_EMAIL)
        ben = A.PEOPLE[T.REAL_WORLD_NAME_NOT_ADDRESS]
        self.assertNotEqual(R.fold(ben.name), R.fold(ben.email).split("@")[0])

    def test_the_two_presses_pay_the_one_dollar_book_between_them_and_nothing_else(self) -> None:
        keys = [p.key for p in A.payments()]
        self.assertEqual(sorted(T.REAL_WORLD_FIRST_PRESS + T.REAL_WORLD_SECOND_PRESS), sorted(keys))
        self.assertFalse(set(T.REAL_WORLD_FIRST_PRESS) & set(T.REAL_WORLD_SECOND_PRESS))
        self.assertEqual(sum(int(p.amount_minor) for p in A.payments()), 1000000)

    def test_the_manual_words_are_held_by_station_each_with_its_source_and_its_step(self) -> None:
        self.assertEqual(sorted(S.MANUAL_WORDS), sorted(st for st in R.STATION_IDS if st not in ("R8", "R9")))
        for station, items in S.MANUAL_WORDS.items():
            for item in items:
                self.assertIn(item["check"], ("pressed", "said", "duplicate", "none"), station)
                self.assertTrue(item["source"].startswith(S.LIBRARY), station)
                if item["check"] == "said":
                    self.assertTrue(item["words"], station)
                if item["check"] == "pressed":
                    self.assertTrue(item["control"], station)
                if item["check"] != "duplicate":
                    self.assertIn(item["walked"][0], ("GET", "POST"), station)

    def test_the_screens_double_restates_the_words_the_harness_pins(self) -> None:
        # the words a founder reads on the seats, as the screens render them and as the harness reads them
        self.assertEqual(S.SEAT_WORDS, SC.SEAT_STATE_WORDS)
        self.assertEqual(S.SEAT_STATE_MEANING_SEATED, SC.SEAT_STATE_MEANING["seated"])
        self.assertEqual(S.ENROLMENT_KEY_EXISTS_SEAT_PENDING, SC.ENROLMENT_KEY_EXISTS_SEAT_PENDING)
        self.assertEqual(S.DEFAULT_LIST_FIELDS, SC.DEFAULT_LIST_FIELDS)
        # Spec HRW-2: the Solana road's words, restated by the screens from d369926
        self.assertEqual((S.NETWORK_LEGEND, S.EVM_NETWORK, S.SOLANA_NETWORK), (SC.NETWORK_LEGEND, SC.EVM_NETWORK, SC.SOLANA_NETWORK))
        self.assertEqual(S.WALLET_NOT_READ_YET, SC.WALLET_NOT_READ_YET)
        self.assertEqual(S.WALLET_NOT_READ_YET, T.SOLANA_REFUSAL_SENTENCES.get("absence", S.WALLET_NOT_READ_YET))
        for action, words in S.TRAIL_WORDS.items():
            self.assertEqual(SC.TRAIL_WORDS[action], words, action)
        self.assertEqual(SC.CHAIN_NAMES["solana"], T.SOLANA_DISPLAY_NAME)
        self.assertEqual(SC.CHAIN_NAMES[T.PAYEE_CHAIN], T.C9_NETWORK_CHOICE, "the payee door names the chain as the registry does")


# ======================================================================================================================
# The one-time link is never photographed.
# ======================================================================================================================
class TheLinkOnTheScreen(unittest.TestCase):
    def test_no_screenshot_is_taken_while_a_one_time_link_stands_on_the_page(self) -> None:
        s = Setting()
        leg = s.walk()
        leg.open_browser()
        v = leg.visitor("harriet")
        leg.sign_in(v)
        v.goto(S.PEOPLE_ROUTE)
        form = v.opened(S.INVITE_OPENS)
        v.fill(S.INVITE_NAME_LABEL, A.PEOPLE["cora"].name, within=form)
        v.fill(S.INVITE_EMAIL_LABEL, A.PEOPLE["cora"].email, within=form)
        v.choose(S.LEVEL_ONE_EXECUTIVE, within=form)  # the estate stands at level 1, so the page names the standing so
        v.tick(S.PEN_LABEL_WORDS, within=form, exact=False)
        v.press(S.INVITE_SUBMIT, within=form, answer=("POST", r"^/v1/invites$"))
        self.assertTrue(v.value_of(S.INVITE_LINK_LABEL))
        before = set(os.listdir(leg.folder.path))
        self.assertIsNone(leg.screenshot(v, "the link"))
        self.assertEqual(set(os.listdir(leg.folder.path)), before)
        v.press(S.HIDE_THE_LINK)
        self.assertIsNotNone(leg.screenshot(v, "after"))
        leg.close_browser()


# ======================================================================================================================
# The documents: the CHANGELOG's line, word for word (Spec HRW-1 §8), and the README's section.
# ======================================================================================================================
SECTION_8 = ("Harness Real World (Spec HRW-1, revised 9 October): the browser leg of the estate harness — a real browser, the real pages, a passkey behind "
             "the real prompt, the presses a founder makes and the sentences a founder reads, the chain read afterwards, with untidy fixtures shaped like "
             "real clients (entries never set by hand among them), the duplicate screen confirmed as a founder confirms it, and a station that compares it "
             "with the API leg. Named by the owner on 7 October 2026 after a founder could not send a payment the API harness had been sending for days.")


SECTION_6_T29 = ("Spec T29 and HRW-2: the two legs walk the Solana road, a Solana wallet, a base58 payee, one SOL payment under a dollar to the owner's own Solana "
                 "address, the curve belt and the holdings, and record a closed road by name.")


class TheDocuments(unittest.TestCase):
    def test_the_changelog_carries_section_8s_line_word_for_word_above_t28(self) -> None:
        text = read(os.path.join(ROOT, "CHANGELOG.md"))
        self.assertIn("## Spec HRW-1 — Harness Real World: the browser leg of the estate harness (7 October 2026, revised 9 October 2026)\n\n%s\n" % SECTION_8, text)
        self.assertLess(text.index("## Spec T29 and HRW-2"), text.index("## Spec HRW-1 "), "Spec T29's entry above it, the newest")
        self.assertLess(text.index("## Spec HRW-1 "), text.index("## Spec T28"))
        entry = text.split("## Spec HRW-1 ", 1)[1].split("## Spec T28", 1)[0]
        for words in ("`aer360_real_world.py` (new)", "`aer360_screens.py` (new)", "`aer360_tables.py`", "`tests/test_harness_real_world.py`",
                      "`tests/real_world_double.py`", "`tests/real_world_screens.py`", "**Auditor**", "**Attacker**", "**Optimiser**", "**Implementer**",
                      "**Customer Support**", "**Where the spec and the code part company**", "Not touched"):
            self.assertIn(words, entry, words)

    def test_the_readme_says_what_the_leg_needs_how_it_runs_and_what_it_will_not_do(self) -> None:
        text = read(os.path.join(ROOT, "README.md"))
        section = text.split("## Harness Real World, the browser leg of the estate harness", 1)[1].split("## Pathfinder", 1)[0]
        for words in ("python3 -m pip install --user playwright", "python3 -m playwright install chromium", "--i-mean-it", "--from S7", "--headed",
                      "~/.aer360-harness/", "real-world/", "0600", "**R1 Enrol**", "**R9 Teardown.**", "UNTIDY_FIXTURES", "**Safety.**",
                      "`Harness Holdings Pty Ltd` and `Harness Treasury`", "**Where the spec and the code part company**", "tests/real_world_screens.py"):
            self.assertIn(words, section, words)

    def test_the_changelog_carries_the_t29_line_word_for_word_as_the_newest_entry(self) -> None:
        text = read(os.path.join(ROOT, "CHANGELOG.md"))
        title = "## Spec T29 and HRW-2 — The two legs of the estate harness learn the Solana road (24 October 2026, amended 30 October 2026)"
        self.assertIn("%s\n\n%s\n" % (title, SECTION_6_T29), text)
        self.assertEqual(out_of_order(text), [])  # the newest first (tests/the_change_log.py)
        entry = text.split(title, 1)[1].split("## Spec HRW-1 ", 1)[0]
        for words in ("`aer360_real_world.py`", "`aer360_screens.py`", "`aer360_tables.py`", "`aer360_answers.py`", "`aer360_harness.py`", "`tests/real_world_double.py`",
                      "`tests/real_world_screens.py`", "`tests/test_the_harness_walks_the_solana_road.py`", "`tests/test_harness_real_world.py`", "**Auditor**", "**Attacker**",
                      "**Optimiser**", "**Implementer**", "**Customer Support**", "**Where the spec and the code part company**", "Not touched", "No secret.",
                      "`SOLANA_PAYEE`", "the owner's ruling of 29 October", "`--funds-wait`", "240 → 281", "`SOLANA_PAYMENT_SOL = None`", "group-100",
                      "policy evaluation on party 0 rejected the request: denied" if "party 0" in entry else "Group 100"):
            self.assertIn(words, entry, words)

    def test_the_readme_says_how_the_browser_leg_walks_the_solana_road(self) -> None:
        text = read(os.path.join(ROOT, "README.md"))
        section = text.split("## Harness Real World, the browser leg of the estate harness", 1)[1].split("## Pathfinder", 1)[0]
        for words in ("**R5s Solana wallet**", "**R6s Solana payee**", "**R7s-1 SOL payment**", "**R7s-2 The curve belt**", "**R7s-3 Solana holdings**",
                      "*Which network does the wallet stand on?*", "*Re-read every wallet now*", "`--funds-wait SECONDS`", "`SOLANA_PAYEE`", "has not received USDC yet",
                      "`WALLET_CURVE_MISMATCH`", "`SOLANA_ROAD_CLOSED`", "a Solana address pasted in the EVM field of an EVM payee", "`aer360_answers.SOLANA_PAYMENT_SOL`",
                      "the owner's ruling of 29 October 2026", "Spec HRW-2"):
            self.assertIn(words, section, words)
        estate = text.split("## The estate harness", 1)[1].split("## Harness Real World", 1)[0]
        for words in ("S5s Solana wallet", "S6s Solana payee", "S7s-1 SOL payment", "S7s-2 the curve belt", "S7s-3 Solana holdings", "`--funds-wait SECONDS`",
                      "**The two legs walk the Solana road:", "python3 aer360_harness.py --out ~/Downloads/harness-runs"):
            self.assertIn(words, estate, words)



# ======================================================================================================================
# The Solana road (Spec T29 and HRW-2): R5s, R6s, R7s-1, R7s-2 and R7s-3 on the screens' double, open and closed.
# ======================================================================================================================
SOL_FIGURE = "0.002"          # the test's stand-in for the owner's figure: 2,000,000 lamports, twenty cents at the double's US$100.00 a SOL
SOL_LAMPORTS = 2_000_000
SOLANA_BOOK = [A.PAYMENTS_ON_A_REAL_CHAIN[0]._replace(amount="0.40"), A.PAYMENTS_ON_A_REAL_CHAIN[1], A.PAYMENTS_ON_A_REAL_CHAIN[2]._replace(amount="0.39")]
SOLANA_STATIONS = ("R5s", "R6s", "R7s-1", "R7s-2", "R7s-3")


def the_solana_book(figure: Optional[str] = SOL_FIGURE, book: Optional[List[A.Payment]] = None) -> Any:
    """The owner's figure written and the USDC book lowered to eighty cents, so the dollar has room for the twenty (Spec T29 §0a.3)."""
    return mock.patch.multiple(A, SOLANA_PAYMENT_SOL=figure, PAYMENTS_ON_A_REAL_CHAIN=list(SOLANA_BOOK if book is None else book))


def exchanges_at(leg: R.RealWorld, station: str, route: str) -> List[R.Exchange]:
    return [x for x in leg.exchanges if x.station == station and x.route == route]


def solana_wallets_of(estate: W.ScreensEstate) -> List[Dict[str, Any]]:
    return sorted([w for w in estate.pressed_wallets.values() if w["chain"] == T.SOLANA_CHAIN], key=lambda w: int(w["walletNumber"]))


class TheSolanaRoad(unittest.TestCase):
    """The five stations with the owner's figure written: two wallets pressed with the network Solana, the second the payee, one SOL payment landing from the screen."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.s = Setting()
        cls.estate = cls.s.estate
        with the_solana_book():
            cls.leg = cls.s.walk()
        cls.written = everything_written(cls.leg)
        cls.wallets = solana_wallets_of(cls.estate)

    def test_every_station_passes_with_the_owners_figure_written(self) -> None:
        self.assertEqual(outcomes(self.leg), {s: E.PASS for s in R.STATION_IDS}, "\n".join(self.leg.said))
        self.assertEqual(self.leg.findings, [])

    def test_r5s_presses_two_solana_wallets_with_the_network_first_and_reads_each_back(self) -> None:
        line = line_of(self.leg, "R5s")
        self.assertEqual(len(self.wallets), 2)
        known = self.leg.facts["solana_wallets"]
        self.assertEqual([w["address"] for w in known], [w["address"] for w in self.wallets])
        self.assertEqual([w["walletNumber"] for w in known], ["3", "4"])  # wallet 2 is R5's EVM wallet
        self.assertTrue(all(T.is_solana_address(w["address"]) for w in known))
        self.assertIn("Solana wallet: the press asked \"%s\" and \"%s\" and \"%s\" and no limit; %r and the principal Ben Signatory (%s) chosen; the page says "
                      "\"Wallet 3 is born: %s. It is counted below.\"" % (
                          S.NETWORK_LEGEND, S.WHOSE_WALLET_LEGEND, S.PRINCIPAL_LEGEND, S.SOLANA_NETWORK, A.PEOPLE["ben"].email, known[0]["address"]), line)
        self.assertIn("the register: wallet 4 on solana, keyed True, address %s" % known[1]["address"], line)
        for route in ("POST /v1/workspace/wallets/options", "POST /v1/workspace/wallets"):
            presses = exchanges_at(self.leg, "R5s", route)
            self.assertEqual(len(presses), 2, route)
            self.assertTrue(all(x.sent["chain"] == "solana" and x.sent["whose"] == "estate" and x.sent["principalEmail"] == A.PEOPLE["ben"].email for x in presses))
        with open(os.path.join(self.leg.store_dir, R.STATE_FILE), "r", encoding="utf-8") as handle:
            state = json.load(handle)
        self.assertEqual([w["address"] for w in state["solana_wallets"]], [w["address"] for w in self.wallets])
        self.assertNotIn("key", json.dumps(state["solana_wallets"]).lower().replace("walletid", "").replace("keyed", ""))
        self.assertIn(T.SOLANA_FUNDS_LINE % (known[0]["address"], "0.002 SOL", "0.01 SOL"), self.leg.notes["R5s"])
        self.assertNotIn("recover", line.lower(), "nothing about recovery on Solana (the owner's ruling of 23 October 2026)")
        self.assertEqual([f.probe for f in self.leg.findings if "recovery" in f.probe], [])

    def test_r6s_adds_the_second_wallet_as_the_payee_pasted_with_a_space_and_every_slip_sends_nothing(self) -> None:
        line = line_of(self.leg, "R6s")
        payee = self.leg.facts["solana_payee"]
        self.assertEqual((payee["name"], payee["address"], payee["status"]), (A.SOLANA_PAYEE_NAME, self.wallets[1]["address"], "whitelisted"))
        self.assertIn("%s's address was pasted with a trailing space and the estate stored it trimmed and verbatim, %s" % (A.SOLANA_PAYEE_NAME, self.wallets[1]["address"]), line)
        typed = exchanges_at(self.leg, "R6s", "POST /v1/payees")
        self.assertEqual(len(typed), 1, "the payee alone was sent: the page refused the four slips itself")
        self.assertEqual(typed[0].sent["addresses"][0]["address"], self.wallets[1]["address"] + " ")
        self.assertEqual([x.who for x in exchanges_at(self.leg, "R6s", "POST /v1/payees/addresses/%s/approve" % payee["addressId"])], ["Ada Approver", "Ben Signatory"])
        for words in ('the wrong shape (a 0x address) (shape): refused at the page before anything was sent — "%s"' % T.solana_address_malformed_sentence("shape"),
                      'base58 of thirty-one bytes (length): refused at the page before anything was sent — "%s"' % T.solana_address_malformed_sentence("length"),
                      'thirty-two bytes off the curve (off_curve): refused at the page before anything was sent — "%s"' % T.solana_address_malformed_sentence("off_curve"),
                      "a Solana address in an EVM payee's field (shape): refused at the page before anything was sent — \"%s\"" % T.evm_address_malformed_sentence(T.C9_NETWORK_CHOICE),
                      "none of the four written", "solanaUsdcAccount false — has not received USDC yet (solanaUsdcAccount false)", S.HAS_NOT_RECEIVED_USDC):
            self.assertIn(words, line, words)
        rows = [a for a in self.estate.addresses.values() if a["chain"] == "solana"]
        self.assertEqual([(a["address"], a["whitelistStatus"]) for a in rows], [(self.wallets[1]["address"], "whitelisted")])
        self.assertIs(self.leg.facts["solana_usdc_signal"], False)

    def test_r7s_1_pays_the_sol_from_the_first_wallet_to_the_second_and_reads_the_trail_and_the_ledger(self) -> None:
        line = line_of(self.leg, "R7s-1")
        payer, payee = self.wallets
        self.assertEqual([(t["from"], t["to"], t["lamports"]) for t in self.estate.solana.transfers], [(payer["address"], payee["address"], SOL_LAMPORTS)])
        self.assertEqual(self.estate.solana.balance_of(payee["address"]), SOL_LAMPORTS)
        run = next(r for r in self.leg.facts["runs"] if r["station"] == "R7s-1")
        self.assertEqual((run["asset"], run["cents"], run["landed"], run["invoices"]), ("SOL", 20, 1, ["HH-S001"]))
        self.assertEqual(len(T.base58_decode(run["hashes"][0])), T.SIGNATURE_BYTES)
        created = exchanges_at(self.leg, "R7s-1", "POST /v1/sets")
        self.assertEqual(len(created), 1)
        self.assertEqual((created[0].sent["walletId"], created[0].sent["pays"][0]["asset"], created[0].sent["pays"][0]["chain"], created[0].sent["pays"][0]["amountMinor"]),
                         (payer["walletId"], "SOL", "solana", str(SOL_LAMPORTS)))
        for words in ("the estate's limit for one transaction is US$2 (perTransactionLimitUsdCents, from its own row)", "the book's SOL amount: 0.002 SOL (HH-S001, the owner's figure)",
                      "the payee: this run's %s on solana" % A.SOLANA_PAYEE_NAME, "before: wallet 3 holds 0.05 SOL",
                      "the estate values the payment at US$0.20; with the book's US$0.80 on arbitrum that is US$1.00 of the one-dollar total (Spec T24); one transaction may come to US$2.00",
                      "1 of 1 payment(s) landed (%s)" % run["hashes"][0], "Payment 1 is being signed", "Payment 1 was paid: %s" % run["hashes"][0], "the payee wallet 0 SOL → 0.002 SOL"):
            self.assertIn(words, line, words)
        self.assertEqual(self.leg.facts["submitted_cents"], 100, "eighty cents of USDC and twenty of SOL at the estate's valuation: the literal bound met exactly")
        self.assertTrue(any(w == "the run's Trail card" for w, _ in self.leg.next_steps["R7s-1"]))
        presses = exchanges_at(self.leg, "R7s-1", "POST /v1/aer360/refresh")
        self.assertEqual(len(presses), 3, "the payer's SOL before, the payee's before, the payee's after — each a press of Re-read every wallet now, never a node of the harness's own")

    def test_r7s_2_meets_the_curve_belt_on_the_page_and_dials_nothing(self) -> None:
        line = line_of(self.leg, "R7s-2")
        review = exchanges_at(self.leg, "R7s-2", "POST /v1/sets/review")
        self.assertEqual(len(review), 1)
        self.assertEqual(review[0].status, 422)
        self.assertIsNone(review[0].sent.get("walletId"), "the funding wallet: an EVM key")
        self.assertIn("refused WALLET_CURVE_MISMATCH, 422 — \"%s\" (curve secp256k1, required ed25519: %s)" % (T.SOLANA_REFUSAL_SENTENCES[T.WALLET_CURVE_MISMATCH], T.CURVE_MISMATCH_CAUSE_SOLANA), line)
        self.assertIn("Refused: %s" % T.SOLANA_REFUSAL_SENTENCES[T.WALLET_CURVE_MISMATCH], line)  # the notice's own words, after its glyph (Refusals.tsx)
        self.assertIn("'Submit this run' is not offered; nothing dialled", line)
        self.assertFalse(any(i.get("invoiceRef") == "HH-S002" for s in self.estate.sets.values() for i in s["instructions"]))

    def test_r7s_3_reads_each_wallets_row_group_in_the_ledger_beside_the_overview(self) -> None:
        line = line_of(self.leg, "R7s-3")
        self.assertIn("wallet 3 holds 0.047995 SOL and US$0.00 of USDC (the ledger: \"%s" % S.wallet_row_group("3", "Wallet 3"), line)
        self.assertIn("wallet 4 holds 0.002 SOL and US$0.00 of USDC", line)
        self.assertIn("SOL on solana 0.002 SOL", line)
        self.assertIn("the Solana payee's USDC signal unchanged: solanaUsdcAccount false", line)
        self.assertEqual([(h["wallet"], h["lamports"]) for h in self.leg.facts["solana_holdings"]], [("3", 50_000_000 - SOL_LAMPORTS - D.SOLANA_BASE_FEE_LAMPORTS), ("4", SOL_LAMPORTS)])
        self.assertTrue(any(w.startswith("the Consolidation ledger, wallet 4") for w, _ in self.leg.next_steps["R7s-3"]))

    def test_r8_holds_the_five_against_the_manual_and_the_report_sums_them_up(self) -> None:
        self.assertEqual(outcomes(self.leg)["R8"], E.PASS, line_of(self.leg, "R8"))
        notes = " ".join(self.leg.notes["R8"])
        for station in ("R5s", "R6s", "R7s-1"):  # the stations whose manual words name no control are set beside the page's as notes; R7s-2's and R7s-3's are held outright
            self.assertIn("%s, beside the manual" % station, notes)
        self.assertEqual([f for f in self.leg.findings if "the manual and the page disagree" in f.probe], [])
        self.assertIn("not compared: ", line_of(self.leg, "R8"))
        report = read(self.leg.report_path)  # type: ignore[attr-defined]
        for words in ("- The Solana wallets this leg made or took on: wallet 3, %s; wallet 4, %s (the first pays, the second is its payee; Spec T29)." % (self.wallets[0]["address"], self.wallets[1]["address"]),
                      "- The Solana payee: %s on solana at %s" % (A.SOLANA_PAYEE_NAME, self.wallets[1]["address"]), "- R7s-1: run ", "- The Solana holdings after R7s-1: wallet 3 0.047995 SOL; wallet 4 0.002 SOL.",
                      "| R5s Solana wallet | pass |", "| R7s-1 SOL payment | pass |", "## R7s-3 — Solana holdings"):
            self.assertIn(words, report, words)
        self.assertEqual(E.read_report(self.leg.report_path)["outcomes"]["R7s-1"], "pass")  # type: ignore[attr-defined]


class TheSolanaRoadResumed(unittest.TestCase):
    """A run resumed at R6s on an estate whose Solana wallets and payee stand: taken on, not pressed for again; the SOL paid again, the repeat confirmed as T28 bounds it."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.s = Setting()
        cls.estate = cls.s.estate
        with the_solana_book():
            cls.first = cls.s.walk()
            cls.s.estate.age_runs(1)  # a day passes; the first run's payments stand within the screen's seven days
            cls.second = cls.s.walk(start_at="R6s", birth=False)
        cls.wallets = solana_wallets_of(cls.estate)

    def test_the_first_walk_passed_and_the_second_takes_the_road_on(self) -> None:
        self.assertEqual(outcomes(self.first), {s: E.PASS for s in R.STATION_IDS}, "\n".join(self.first.said))
        self.assertEqual(outcomes(self.second)["R5s"], E.SKIPPED)
        for station in ("R6s", "R7s-1", "R7s-2", "R7s-3"):
            self.assertEqual(outcomes(self.second)[station], E.PASS, line_of(self.second, station))
        self.assertEqual(len(self.wallets), 2, "nothing pressed for again")
        self.assertIn("%s stands whitelisted on solana at %s (an earlier run's); taken on, not added again" % (A.SOLANA_PAYEE_NAME, self.wallets[1]["address"]), line_of(self.second, "R6s"))
        self.assertEqual([(t["from"], t["to"], t["lamports"]) for t in self.estate.solana.transfers], [(self.wallets[0]["address"], self.wallets[1]["address"], SOL_LAMPORTS)] * 2,
                         "the second run pays the owner's figure again, as the book says")
        self.assertTrue(any("Spec T28" in n for n in self.second.notes["R7s-1"]), self.second.notes["R7s-1"])
        self.assertEqual(self.second.facts["solana_wallets"][0]["walletId"], self.first.facts["solana_wallets"][0]["walletId"], "state.json's wallets, found again in the register")


class TheClosedSolanaRoad(unittest.TestCase):
    """
    SOLANA_RPC_URLS names fewer than two endpoints: the wallets are born all the same, and every reading says the road is closed by name. Since the network is
    chosen from the estate's own list (Specs AER360-CHAIN-SELECT-1 and 1b) a closed road leaves that list, so the payee's form offers no Solana: R6s is a
    SCREEN finding, for the charter names the network and the page says nowhere why it is gone; and with no payee there is nothing for R7s-1 and R7s-2 to pay.
    The walk of 26 December 2026 over the estate's own code with its road closed said the same (Spec HRW-3).
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.s = Setting(solana_road="closed")
        cls.estate = cls.s.estate
        with the_solana_book():
            cls.leg = cls.s.walk()

    def test_the_payee_cannot_be_added_and_every_other_station_passes_as_truth_told_and_nothing_moves(self) -> None:
        self.assertEqual(outcomes(self.leg), dict({s: E.PASS for s in R.STATION_IDS}, **{"R6s": E.FAIL, "R7s-1": E.FAILED_PREREQUISITE, "R7s-2": E.FAILED_PREREQUISITE}),
                         "\n".join(self.leg.said))
        self.assertEqual([(f.station, f.kind) for f in self.leg.findings], [("R6s", R.SCREEN)])
        self.assertEqual(self.estate.solana.transfers, [])
        self.assertEqual([r["station"] for r in self.leg.facts["runs"]], ["R7", "R7b"], "no Solana run was created")
        self.assertEqual(len(solana_wallets_of(self.estate)), 2, "the birth goes through the gateway, not the road")

    def test_r6s_names_the_network_the_list_does_not_offer_and_sends_nothing(self) -> None:
        self.assertIn("solana payee: the page's list of networks offers no 'Solana' (it offers [\"Choose a network\", \"Arbitrum One\"]); the estate's charter names it at C9, so nothing "
                      "was sent", line_of(self.leg, "R6s"))
        self.assertEqual(exchanges_at(self.leg, "R6s", "POST /v1/payees"), [])
        for station in ("R7s-1", "R7s-2"):
            self.assertIn("no Solana payee of the harness's", line_of(self.leg, station))
            self.assertEqual(exchanges_at(self.leg, station, "POST /v1/sets/review"), [], station)

    def test_r7s_3_reads_the_absence_rows(self) -> None:
        line = line_of(self.leg, "R7s-3")
        self.assertIn("the refresh skipped it, SOLANA_ROAD_CLOSED", line)
        self.assertIn(S.WALLET_NOT_READ_YET, line)
        self.assertIn(T.CLOSED_ROAD_TRUTH_TOLD % ("%s: %s" % (T.SOLANA_ROAD_CLOSED, T.SOLANA_REFUSAL_SENTENCES[T.SOLANA_ROAD_CLOSED])), line)


class TheOwnersFigureOnTheScreen(unittest.TestCase):
    def test_on_the_one_dollar_book_as_t24_left_it_there_is_no_room_and_nothing_is_submitted(self) -> None:
        s = Setting()
        with mock.patch.object(A, "SOLANA_PAYMENT_SOL", SOL_FIGURE):
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R7s-1"], E.FAILED_PREREQUISITE, line_of(leg, "R7s-1"))
        self.assertIn(T.NO_ROOM_UNDER_THE_DOLLAR_SENTENCE % (T.PAYEE_CHAIN, "US$1.00", "US$0.20", "US$1.20"), line_of(leg, "R7s-1"))
        self.assertIn("this run has submitted 100 cents of USDC and the literal bound is 100 cents (RUN_CEILING_CENTS), so 'Submit this run' was not pressed", line_of(leg, "R7s-1"))
        self.assertEqual(exchanges_at(leg, "R7s-1", "POST /v1/sets"), [])
        self.assertEqual(s.estate.solana.transfers, [])
        self.assertEqual([r["station"] for r in leg.facts["runs"]], ["R7", "R7b"])
        for station in ("R7s-2", "R7s-3"):
            self.assertEqual(outcomes(leg)[station], E.PASS, line_of(leg, station))

    def test_a_wallet_the_owner_has_not_funded_is_waited_for_on_the_page_and_nothing_is_entered(self) -> None:
        s = Setting(solana_wallet_lamports=0)
        with the_solana_book():
            leg = s.walk()
        wallets = solana_wallets_of(s.estate)
        self.assertEqual(outcomes(leg)["R7s-1"], E.FAILED_PREREQUISITE, line_of(leg, "R7s-1"))
        self.assertIn(T.WAITING_FOR_SOL_SENTENCE % (wallets[0]["address"], "0 SOL", "0.002 SOL", "0.01 SOL", "0.012 SOL", 180), line_of(leg, "R7s-1"))
        self.assertEqual(len(exchanges_at(leg, "R7s-1", "POST /v1/aer360/refresh")), 13, "one reading, then twelve more under the default --funds-wait of 180 s every 15 s")
        self.assertEqual(exchanges_at(leg, "R7s-1", "POST /v1/sets/review"), [])
        self.assertEqual(s.estate.solana.transfers, [])
        self.assertEqual(outcomes(leg)["R7s-3"], E.PASS, line_of(leg, "R7s-3"))

    def test_funds_wait_bounds_the_readings(self) -> None:
        s = Setting(solana_wallet_lamports=0)
        with the_solana_book():
            leg = s.leg()
            leg.funds_wait = 30.0
            leg.run()
        self.assertEqual(outcomes(leg)["R7s-1"], E.FAILED_PREREQUISITE)
        self.assertEqual(len(exchanges_at(leg, "R7s-1", "POST /v1/aer360/refresh")), 3)
        self.assertIn("the wait of 30 s under --funds-wait ran out and nothing was sent", line_of(leg, "R7s-1"))


class TheClusterDeniedOnTheScreen(unittest.TestCase):
    def test_the_refusal_is_a_group_100_finding_read_on_the_runs_page(self) -> None:
        s = Setting(solana_fault="denied")
        with the_solana_book(), each_row_looked_for() as told:
            leg = s.walk()
        self.assertTrue(told and all(mine in run for mine, run in told), told)
        self.assertEqual(outcomes(leg)["R7s-1"], E.FAIL, line_of(leg, "R7s-1"))
        group_100 = [f for f in leg.findings if f.probe.startswith(T.GROUP_100_FINDING_WORDS)]
        self.assertEqual(len(group_100), 1, [(f.station, f.probe) for f in leg.findings])
        self.assertEqual((group_100[0].station, group_100[0].kind), ("R7s-1", R.REFUSED))
        self.assertIn(T.PARTY_0_DENIED, group_100[0].said)
        self.assertIn("filed under the Group 100 findings, not the estate's (Spec T29 §0a.5)", group_100[0].said)
        self.assertEqual(s.estate.solana.transfers, [])
        self.assertIn("0 of 1 payment(s) landed", line_of(leg, "R7s-1"))


class TheSolanaPayeeKeyIsIgnoredOnTheScreen(unittest.TestCase):
    def test_the_key_is_ignored_and_said_and_the_payee_is_the_second_wallet(self) -> None:
        s = Setting(payee_env=False)
        elsewhere = D.solana_address_for_tests("an address outside the estate")
        D.file_the_owner_payee(s.store, text="%s=%s\n%s=%s\n%s=%s\n" % (T.OWNER_PAYEE_ADDRESS_KEY, D.OWNER_WALLET_FOR_TESTS, T.OWNER_PAYEE_CHAIN_KEY, T.PAYEE_CHAIN, T.SOLANA_PAYEE_KEY, elsewhere))
        with the_solana_book():
            leg = s.walk()
        self.assertEqual(outcomes(leg)["R6s"], E.PASS, line_of(leg, "R6s"))
        self.assertIn(T.SOLANA_PAYEE_IGNORED_SENTENCE, leg.notes["R6s"])
        self.assertIn("SOLANA_PAYEE in payee.env is present and ignored (Spec T29 §0a.2)", line_of(leg, "R6s"))
        self.assertEqual(leg.facts["solana_payee"]["address"], solana_wallets_of(s.estate)[1]["address"])
        self.assertEqual([t["to"] for t in s.estate.solana.transfers], [solana_wallets_of(s.estate)[1]["address"]])
        self.assertNotIn(elsewhere, everything_written(leg), "the address outside the estate reaches nothing")


if __name__ == "__main__":
    unittest.main()
