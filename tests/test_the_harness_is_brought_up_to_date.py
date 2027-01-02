"""
Spec HRW-3 (26 December 2026): the estate harness, both legs, brought up to date with AER 360 as it stood on production that day — aeredium/AERAccounts
9d347790, version 0.203, catalog version 26 — and the one command that says when it is out of date again.

WHAT IS HELD HERE AND WHAT WAS WALKED. Everything below stands on the doubles, and the doubles stand on what the estate's own code said when both legs
walked it on 25 and 26 December 2026 on a stand of the session's own: its server, its pages, its database, with stand-ins for the access platform and
the chains. The faults the walk met are dials of the double, so that the harness is held to saying each of them (the estate as it stands) and to
passing without a word where they are repaired (its Spec AER360-WALK-1).
"""
import contextlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aer360_actions as AC  # noqa: E402
import aer360_answers as A  # noqa: E402
import aer360_harness as H  # noqa: E402
import aer360_out_of_date as O  # noqa: E402
import aer360_passkey as PK  # noqa: E402
import aer360_real_world as R  # noqa: E402
import aer360_screens as S  # noqa: E402
import aer360_tables as T  # noqa: E402
from tests import real_world_double as W  # noqa: E402
from tests import test_harness_real_world as RW  # noqa: E402
from tests.test_aer360_double import EstateDouble, runner_on  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def frozen(name):
    with io.open(os.path.join(ROOT, "tests", "fixtures", name), "r", encoding="utf-8") as handle:
        return json.load(handle)


def walk(**dials):
    """One whole run of the API leg over the estate of today, born by its founder's link, with the money the book needs."""
    double = EstateDouble(catalog_version=A.CATALOG_VERSION_ANSWERED, holdings_usdc_cents=5000, holdings_gas_cents=1000, **dials)
    runner = runner_on(double, tempfile.mkdtemp(), invite=double.mint_founder_link())
    return double, runner, {o.station: o for o in runner.run()}


def findings_at(runner, station):
    return [f for f in runner.findings if f.station == station]


class TheBookAnswersCatalogVersion26(unittest.TestCase):
    """Group 1: what version 26 changed, what it left, and that no answer of the book moved."""

    def test_the_version_answered_is_the_version_read_at_the_commit(self):
        self.assertEqual((A.CATALOG_VERSION_ANSWERED, A.CATALOG_VERSION_READ, A.CATALOG_COMMIT), (26, 26, "9d347790"))
        self.assertIn("9d347790", A.CATALOG_SOURCE)
        self.assertIn("version 0.203", A.CATALOG_SOURCE)

    def test_what_it_changed_is_on_record_and_frozen_from_the_estates_own_code(self):
        record = frozen("aer360-version-26-changed.json")
        self.assertEqual((record["catalog"]["version"], record["catalog"]["commit"]), (A.CATALOG_VERSION_ANSWERED, A.CATALOG_COMMIT))
        self.assertEqual(record["catalog"]["addedByVersion"]["26"], {"policy": [], "wallet_account": []})
        self.assertEqual((record["catalog"]["retiredSinceVersion25"], A.RETIRED_SINCE_V25), ([], ()))
        self.assertEqual({qid: row["left"] for qid, row in record["changed"].items()}, {"C9": ["Blast"], "X1": ["Blast"]})
        self.assertEqual([n for n in record["offeredAtVersion25"] if n != "Blast"], record["offeredAtVersion26"], "forty-five of forty-six stay, in their order")
        self.assertEqual((len(record["offeredAtVersion25"]), len(record["offeredAtVersion26"])), (46, 45))
        self.assertEqual(list(A.CHANGED_SINCE_V25), [26])
        self.assertNotIn(26, [version for version, _ in A.ADDED_BY_VERSION], "no question joined")

    def test_the_networks_the_book_chooses_are_offered_still_on_the_page_the_estate_served(self):
        chosen = A.POLICY_ANSWERS["C9"]["choices"]
        served = frozen("aer360-served-2026-12-26.json")
        self.assertEqual(served["catalogVersion"], A.CATALOG_VERSION_ANSWERED)
        self.assertEqual(served["questions"]["C9"]["options"], frozen("aer360-version-26-changed.json")["offeredAtVersion26"])
        self.assertTrue(set(chosen) <= set(served["questions"]["C9"]["options"]), chosen)
        self.assertNotIn("Blast", chosen)

    def test_every_question_the_estate_served_is_in_the_book_in_its_kind(self):
        served = frozen("aer360-served-2026-12-26.json")["questions"]
        self.assertEqual(len(served), 32)
        for qid, page in served.items():
            question = A.question("policy", qid)
            self.assertIsNotNone(question, qid)
            self.assertEqual(question.kind, page["kind"], qid)

    def test_the_versions_that_came_since_were_read_before_they_shipped_and_none_is_left_out(self):
        self.assertEqual([one["version"] for one in A.CATALOG_SINCE], [A.CATALOG_VERSION_ANSWERED + n for n in range(1, len(A.CATALOG_SINCE) + 1)])
        self.assertIn("pull request 205", A.CATALOG_SINCE[0]["where"])
        self.assertIn("AER360-BSC-1", A.CATALOG_SINCE[1]["where"])

    def test_the_two_figures_an_account_must_have_are_compulsory_in_the_book_as_in_the_estate(self):
        for qid in ("P3", "O2"):
            self.assertIs(A.question("wallet_account", qid).required, True, qid)


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheNumberOfDepartments(unittest.TestCase):
    """The walk's second finding: the estate reads the number of departments back as a number of payments, and the harness agreed with it."""

    def test_the_estate_as_it_stands_is_said_at_fault_and_the_repaired_one_is_not(self):
        for faulty in (True, False):
            _, runner, outcomes = walk(departments_read_back_as_payments=faulty)
            said = [(f.probe, f.expected, f.said) for f in findings_at(runner, "S10") if "DP1" in f.probe]
            self.assertEqual(said, [("read-back (policy) of DP1", "1 department.", "the read-back says '1 payment in a day.'")] if faulty else [])
            self.assertEqual(outcomes["S10"].outcome, H.FAIL if faulty else H.PASS, outcomes["S10"].line)

    def test_the_founders_own_page_is_held_to_it_too(self):
        leg = RW.Setting(departments_read_back_as_payments=True).walk()
        self.assertEqual(RW.outcomes(leg)["R3"], H.FAIL)
        self.assertEqual(RW.probes(leg, "R3"), ["read-back (policy) of DP1"])


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class ASolanaWalletIsKnownByItsAddress(unittest.TestCase):
    """The walk's first finding: the estate files a Solana wallet under every Ethereum-style network at its first reading, and every run pressed for two more."""

    def test_a_row_is_a_solana_wallets_by_its_key_its_network_and_its_address_and_never_by_standing_alone(self):
        double = EstateDouble(catalog_version=A.CATALOG_VERSION_ANSWERED)
        solana, evm = double.solana_address() if hasattr(double, "solana_address") else T.base58_encode(bytes(range(32))), "0x" + "ab" * 20
        address = next(a for a in (solana, "4tqCwcBCH42mVnxZqjkT2NsbB7Rt15LX59c49YSN7TGb") if T.is_solana_address(a))
        for chains, keyed, at, known in ((["solana"], True, address, True), (["arbitrum", "base", "solana"], True, address, True), (["arbitrum", "solana"], True, evm, False),
                                         (["arbitrum"], True, evm, False), (["solana"], False, address, False), (["solana"], True, None, False)):
            self.assertIs(H.Runner.is_solana_row({"chains": chains, "keyed": keyed, "address": at}), known, (chains, keyed, at))

    def test_the_estate_as_it_stands_is_said_at_fault_and_no_wallet_more_is_pressed_for(self):
        double, runner, outcomes = walk(solana_rows_widened=True)
        self.assertEqual(outcomes["S5s"].outcome, H.PASS, outcomes["S5s"].line)
        rows = [w for w in double.pressed_wallets.values() if w["chain"] == T.SOLANA_CHAIN]
        self.assertEqual([w["chains"] for w in rows], [["arbitrum", "solana"]] * 2, "the estate's own reading of its wallets, at S7s-1, has widened them")
        again = runner_on(double, tempfile.mkdtemp(), start_at="S5s")
        again.people, again.facts = runner.people, runner.facts
        outcome = again.station_s5s()
        self.assertEqual(len([w for w in double.pressed_wallets.values() if w["chain"] == T.SOLANA_CHAIN]), 2, "no run bears a wallet it does not need")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertEqual([(f.expected, f.said) for f in findings_at(again, "S5s")], [("chains ['solana']", 'chains ["arbitrum", "solana"]')] * 2)

    def test_the_browser_leg_says_it_too_and_presses_for_none(self):
        s = RW.Setting(solana_rows_widened=True)
        with RW.the_solana_book():
            first = s.walk()
            self.assertEqual(RW.outcomes(first)["R5s"], H.PASS, RW.line_of(first, "R5s"))
            second = s.walk(birth=False, start_at="S5")
        self.assertEqual(len(RW.solana_wallets_of(s.estate)), 2, "no run bears a wallet it does not need")
        self.assertEqual(RW.outcomes(second)["R5s"], H.FAIL, RW.line_of(second, "R5s"))
        self.assertEqual(RW.exchanges_at(second, "R5s", "POST /v1/workspace/wallets"), [])


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheFirstQuoteOfAWallet(unittest.TestCase):
    """S10 counts every cent of the gas account, and a wallet's first quote on a network is charged for by the platform under no payment's name."""

    def test_the_charge_the_review_names_and_prices_nowhere_is_said_as_what_is_left(self):
        double, runner, outcomes = walk(delegation_usd_cents=10)
        self.assertEqual(outcomes["S10"].outcome, H.PASS, outcomes["S10"].line)
        (transaction,) = double.delegations_charged.values()
        self.assertEqual(runner.facts["delegated"], {transaction: T.PAYEE_CHAIN})
        money = next(n for n in runner.notes["S10"] if n.startswith("money moved"))
        self.assertIn("US$0.10 of it what is left once each payment's own debit is taken: the wallet was delegated in this run on arbitrum (transaction %s), "
                      "for which the estate states no figure" % transaction, money)

    def test_more_than_a_payments_own_reservation_is_a_finding_as_any_gap_is(self):
        _, runner, outcomes = walk(delegation_usd_cents=90)
        self.assertEqual(outcomes["S10"].outcome, H.FAIL, outcomes["S10"].line)
        self.assertTrue(any("gas account" in f.probe for f in findings_at(runner, "S10")), [f.probe for f in findings_at(runner, "S10")])

    def test_a_gap_beside_no_delegation_is_a_finding_as_before(self):
        double = EstateDouble(catalog_version=A.CATALOG_VERSION_ANSWERED, holdings_usdc_cents=5000, holdings_gas_cents=1000)
        double.platform.debit_gap_cents = 1
        runner = runner_on(double, tempfile.mkdtemp(), invite=double.mint_founder_link())
        outcomes = {o.station: o for o in runner.run()}
        self.assertEqual(outcomes["S10"].outcome, H.FAIL, outcomes["S10"].line)


class ThePrincipalsChapterCarried(unittest.TestCase):
    """A change of the charter that owes nothing at the principals' chapter is read back with the estate's wallets as they stand, which the book cannot know."""

    CARRIED = ("Wallet 1 — Funding wallet: principal harness+ben@aeredium.io, successor not yet decided; "
               "Wallet 2 — Wallet 2: principal harness+ben@aeredium.io, successor not yet decided")

    def heard(self, spoken, answers=()):
        line = {"questionId": A.PRINCIPAL_QUESTION_ID, "prompt": "Who would replace each wallet's principal?", "spoken": spoken}
        found = H.audit_readback("policy", list(answers), [line], amending=True)
        return [f for f in found if A.PRINCIPAL_QUESTION_ID in f["probe"]]

    def test_the_estates_own_wallets_are_printed_and_not_matched(self):
        (note,) = self.heard(self.CARRIED)
        self.assertIs(note["not_compared"], True)
        self.assertIn("carried from an earlier run", note["said"])

    def test_a_principal_who_is_nobodys_of_the_harness_and_a_row_of_another_form_are_findings(self):
        found = [f for f in self.heard(self.CARRIED.replace("harness+ben@aeredium.io", "stranger@example.com", 1)) if not f.get("not_compared")]
        self.assertEqual([f["probe"] for f in found], ["read-back (policy) of PS1, row 1"])
        found = [f for f in self.heard("Wallet 1 — Funding wallet") if not f.get("not_compared")]
        self.assertEqual(len(found), 1)

    def test_no_wallet_yet_says_nothing_to_hold(self):
        self.assertEqual(self.heard("No wallet yet; nothing to name."), [])


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class AnotherKeysProof(unittest.TestCase):
    """S7x-2: the estate names both addresses in its sentence, and the table's own entry for the code names neither."""

    def test_the_sentence_names_the_wallets_address_and_the_one_that_signed(self):
        said = T.external_wallet_other_address_sentence("0xAAA", "0xBBB")
        self.assertIn("this wallet’s address, 0xAAA, over the message asked", said)
        self.assertIn("it is the signature of the address 0xBBB", said)
        self.assertNotEqual(said, T.refusal_sentence(T.EXTERNAL_WALLET_PROOF_OTHER_ADDRESS))

    def test_the_station_passes_on_it_and_fails_on_the_tables_own_entry(self):
        _, _, outcomes = walk()
        self.assertEqual(outcomes["S7x-2"].outcome, H.PASS, outcomes["S7x-2"].line)
        _, _, outcomes = walk(december_dials={"other_key_said_plainly": True})
        self.assertEqual(outcomes["S7x-2"].outcome, H.FAIL, outcomes["S7x-2"].line)


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheBrowserLegOnTodaysPages(unittest.TestCase):
    """What the estate's own pages do that October's did not, each met by the leg as a founder meets it."""

    def test_a_page_that_never_falls_quiet_is_taken_as_answered_once_its_own_questions_are(self):
        s = RW.Setting()
        leg = s.leg()
        leg.run()
        asked = [r for page in s.world.pages() for r in page.unanswered]
        self.assertTrue(any(r.url.endswith("/v1/guide") for r in asked) and any(r.url.endswith("/wallets") for r in asked), "the pages asked, behind the founder's back, all the way")
        self.assertEqual({v.name: sorted(str(q) for q in v.in_flight) for v in leg.visitors.values() if v.in_flight}, {}, "and none of them is waited for")
        self.assertEqual(RW.outcomes(leg)["R3"], H.PASS, RW.line_of(leg, "R3"))

    def test_the_consolidation_is_reached_from_the_sidebar_where_the_journey_moves_the_person_on(self):
        s = RW.Setting()
        with RW.the_solana_book():
            leg = s.walk()
        journeys = [json.loads(x.text) for x in leg.exchanges if x.route == "GET /v1/journey" and x.station == "R7s-1"]
        self.assertTrue(journeys and all(j["landingRoute"] == "/identity" for j in journeys), "the journey of an estate in limited mode is not finished")
        self.assertEqual({k: v for k, v in RW.outcomes(leg).items() if v != H.PASS}, {}, leg.said)
        with io.open(leg.report_path, encoding="utf-8") as handle:
            report = handle.read()
        self.assertIn("pressed 'Consolidation' on / — the sidebar's road to it: an arrival is moved on to the journey's next step (/identity)", report)

    def test_a_receipt_that_records_another_figure_than_the_charters_beside_the_limit_is_a_finding(self):
        s = RW.Setting()
        s.estate.receipt_charter_per_payment_usd = 99
        leg = s.walk()
        self.assertEqual(RW.outcomes(leg)["R3"], H.FAIL, RW.line_of(leg, "R3"))
        self.assertTrue(any("the write did not put the estate's figures on its own entries" in f.probe and "US$99" in f.said for f in leg.findings), leg.findings)

    def test_a_wallet_whose_principal_is_not_among_those_offered_is_a_finding_and_nothing_is_pressed(self):
        class NobodySeated(W.ScreensEstate):
            def seated_people(self):
                return []

        leg = RW.Setting(estate=NobodySeated()).walk()
        self.assertEqual(RW.outcomes(leg)["R5"], H.FAIL, RW.line_of(leg, "R5"))
        self.assertEqual(RW.exchanges_at(leg, "R5", "POST /v1/workspace/funding-wallet"), [])

    def test_a_network_the_page_does_not_offer_is_a_finding_and_no_payee_is_sent(self):
        class NoArbitrum(W.ScreensEstate):
            def networks_offered(self):
                offered = super().networks_offered()
                return dict(offered, chains=[c for c in offered["chains"] if c["id"] != T.PAYEE_CHAIN])

        leg = RW.Setting(estate=NoArbitrum()).walk()
        self.assertEqual(RW.outcomes(leg)["R6"], H.FAIL, RW.line_of(leg, "R6"))
        self.assertIn("offers no 'Arbitrum One'", RW.line_of(leg, "R6"))
        self.assertEqual(RW.exchanges_at(leg, "R6", "POST /v1/payees"), [])

    def test_a_road_that_closes_after_the_payee_was_added_stops_the_payment_at_the_page(self):
        s = RW.Setting()
        with RW.the_solana_book():
            first = s.walk()
            self.assertEqual(RW.outcomes(first)["R7s-1"], H.PASS, RW.line_of(first, "R7s-1"))
            s.estate.solana_road = "closed"
            second = s.walk(birth=False, start_at="S7s-1")
        moved = len(s.estate.solana.transfers)
        self.assertEqual(moved, 1, "one payment, the first run's")
        self.assertNotEqual(RW.outcomes(second)["R7s-1"], H.PASS, RW.line_of(second, "R7s-1"))
        self.assertEqual(RW.exchanges_at(second, "R7s-1", "POST /v1/sets"), [])

    def test_a_payee_at_an_approved_address_that_is_asked_for_again_is_approved_by_the_pair(self):
        class AsksAgain(W.ScreensEstate):
            """An estate that asks the pair again for an address already approved: the leg walks the approvals as it does for the first."""

            def create_payee(self, headers, body):
                return EstateDouble.create_payee(self, headers, body)

        leg = RW.Setting(estate=AsksAgain()).walk()
        self.assertEqual(RW.outcomes(leg)["R6"], H.PASS, RW.line_of(leg, "R6"))
        approvals = [x for x in leg.exchanges if x.station == "R6" and x.route.endswith("/approve")]
        self.assertEqual([x.who for x in approvals], ["Ada Approver", "Ben Signatory"] * 2)

    def test_a_person_is_found_in_a_list_by_their_whole_address_and_never_by_a_guess(self):
        offered = ["Choose…", "Ada Approver — ada@x.io", "Another — not.ada@x.io", "Ben Signatory (ben@x.io)", "cora@x.io"]
        for email, option in ((" ADA@x.io", offered[1]), ("ben@x.io", offered[3]), ("cora@x.io", offered[4])):
            self.assertEqual(R.RealWorld.person_option(offered, email), option)
        for options, email in ((offered, "da@x.io"), (offered, "olive@x.io"), (offered + ["Ada again — ada@x.io"], "ada@x.io"), (offered, "")):
            with self.assertRaises(R.StationStop):
                R.RealWorld.person_option(options, email)

    def test_an_address_approved_that_nobody_approved_is_a_finding(self):
        class ApprovesByItself(W.ScreensEstate):
            def create_payee(self, headers, body):
                status, answer = super().create_payee(headers, body)
                for a in answer["payee"]["addresses"] if status == 201 else []:
                    self.addresses[a["id"]].update(whitelistStatus="whitelisted")
                return status, answer

        leg = RW.Setting(estate=ApprovesByItself()).walk()
        self.assertEqual(RW.outcomes(leg)["R6"], H.FAIL, RW.line_of(leg, "R6"))
        self.assertIn("Northwind Supplies stands approved and nobody approved it", RW.probes(leg, "R6"))

    def test_a_wallet_filed_under_another_principal_than_the_one_named_is_a_finding(self):
        class FilesAnother(W.ScreensEstate):
            def register(self):
                view = super().register()
                for row in view["wallets"]:
                    if (row.get("principal") or {}).get("email"):
                        row["principal"] = dict(row["principal"], email="harness+cora@aeredium.io", name="Cora Clerk")
                return view

        leg = RW.Setting(estate=FilesAnother()).walk()
        self.assertEqual(RW.outcomes(leg)["R5"], H.FAIL, RW.line_of(leg, "R5"))
        self.assertIn("wallet 2's principal is not the person the press named", RW.probes(leg, "R5"))

    def test_a_payment_whose_network_did_not_follow_its_payee_is_a_finding_and_is_put_right(self):
        from tests import real_world_screens as SC
        with unittest.mock.patch.object(SC.PaymentEntry, "choose_payee", lambda self, index, address_id: self.update(index, "payeeAddressId", address_id)):
            leg = RW.Setting().walk()
        self.assertEqual(RW.outcomes(leg)["R7"], H.FAIL, RW.line_of(leg, "R7"))
        self.assertIn("R7: the network did not follow the payee", RW.probes(leg, "R7"))
        self.assertEqual([r["station"] for r in leg.facts["runs"]], ["R7", "R7b"], "and the payments were made all the same, on the network the book names")

    def test_a_page_that_says_nothing_of_a_figure_above_the_limit_is_a_finding(self):
        from tests import real_world_screens as SC
        with unittest.mock.patch.object(SC.Onboarding, "above_the_limit", lambda self: ""):
            leg = RW.Setting().walk()
        self.assertEqual(RW.outcomes(leg)["R3"], H.FAIL, RW.line_of(leg, "R3"))
        self.assertEqual(RW.probes(leg, "R3"), ["%s: the page does not say what a figure above the limit does" % q for q in ("C2", "C3")])

    def test_a_sol_payment_above_the_estates_own_limit_is_never_offered_for_submission(self):
        # the estate refuses it at its own review, in its own sentence; and where an estate would let it through, the leg stops there itself
        for enforced, outcome, words in ((True, H.FAIL, "One transaction of your estate may not exceed US$0.10 while your estate is in limited mode."),
                                         (False, H.FAILED_PREREQUISITE, T.ABOVE_THE_ESTATE_LIMIT_SENTENCE % ("US$0.20", "US$0.10"))):
            s = RW.Setting(per_transaction_limit_usd_cents=10, estate_limit_enforced=enforced)
            with RW.the_solana_book():
                leg = s.walk()
            self.assertEqual(RW.outcomes(leg)["R7s-1"], outcome, RW.line_of(leg, "R7s-1"))
            self.assertIn(words, RW.line_of(leg, "R7s-1"))
            self.assertEqual(RW.exchanges_at(leg, "R7s-1", "POST /v1/sets"), [])
            self.assertEqual(s.estate.solana.transfers, [])

    def test_a_charter_the_store_says_is_written_and_the_page_does_not_is_a_finding(self):
        s = RW.Setting()
        s.walk()
        from tests import real_world_screens as SC
        was = SC.Onboarding.mount

        def forgets(self):
            was(self)
            self.charter = None

        with unittest.mock.patch.object(SC.Onboarding, "mount", forgets):
            again = s.walk(birth=False, start_at="S3")
        self.assertEqual(RW.outcomes(again)["R3"], H.FAIL, RW.line_of(again, "R3"))
        self.assertIn("the Onboarding room and the store disagree on the charter", RW.probes(again, "R3"))
        self.assertEqual(RW.exchanges_at(again, "R3", "POST /v1/onboarding/interviews"), [], "a charter that stands is never answered again by this leg")

    def refused_with(self, said):
        """The findings of a walk in which every payment is refused by the platform, and the estate says `said` of each."""

        class Refuses(RW.SigningRefusingEstate):
            def dispatch(self, method, path, headers, body, set_cookie):
                status, answer = super().dispatch(method, path, headers, body, set_cookie)
                for i in ((answer.get("set") or {}).get("instructions") or []) if isinstance(answer, dict) and isinstance(answer.get("set"), dict) else []:
                    if i.get("failureReason"):
                        i["founderSaid"] = said
                return status, answer

        leg = RW.Setting(estate=Refuses()).walk()
        return [f for f in leg.findings if f.probe.endswith("was not landed")]

    def test_the_plain_sentence_a_refused_payment_carries_is_quoted_from_the_page(self):
        """Spec AER360-LIST-1: the estate's sentence stands first on the run's page, and the platform's words are one press behind it."""
        said = "Your charter does not name this network. Nothing was sent."
        findings = self.refused_with(said)
        self.assertTrue(findings)
        for f in findings:
            self.assertIn("beside it, the estate's plain sentence %r" % said, f.said)
            self.assertIn(said, f.page)                                              # the payment's own row, though the platform's words are not in it
            self.assertIn("The exact words", f.page)
            self.assertNotIn(RW.SigningRefusingEstate.SAID, f.page)                   # not on the page before they are asked for
            self.assertIn(RW.SigningRefusingEstate.SAID, f.store)                    # and never lost from the record

    def test_where_the_estates_sentence_sends_the_founder_to_the_exact_words_they_stand_open_beside_it(self):
        said = "The signing platform refused this payment. Send us its exact words and we will tell you what to do."
        findings = self.refused_with(said)
        self.assertTrue(findings)
        for f in findings:
            self.assertIn("%s The exact words %s" % (said, RW.SigningRefusingEstate.SAID), f.page)


class TheEstatesOwnSentences(unittest.TestCase):
    """One sentence of the estate's, held in two places here, is one sentence (Spec HRW-7)."""

    def test_a_sentence_the_manual_carries_is_the_one_the_table_holds(self):
        """The manual's passage is held against the estate's own chapter by aer360_out_of_date.py; the table's words are held to the passage here."""
        held = []
        for items in S.MANUAL_WORDS.values():
            for item in items:
                code = item["quote"][1:].split("”", 1)[0] if item["quote"].startswith("“") else None
                if code in T.SOLANA_FOUNDER_SENTENCES:
                    held.append(code)
                    self.assertEqual(item["quote"], "“%s”: %s" % (code, T.SOLANA_FOUNDER_SENTENCES[code]))
        self.assertIn(T.SOLANA_ROAD_CLOSED, held)


class ThePaperEstate:
    """A checkout of AER 360 made of nothing but what the harness was taught: every pinned word in the file named beside it, every road, sentence, act and passage."""

    def __init__(self):
        self.root = tempfile.mkdtemp(prefix="paper-estate-")
        files = {}

        def add(path, text):
            files.setdefault(path, []).append(text)

        for pin in O.pins():
            for _, word in O.words_of(pin.name, pin.word):
                for path in pin.files:
                    add(path, "const w = `%s`;" % word.replace("%s", ":id"))
        for road in O.roads().values():
            add("%s/every.ts" % O.ROUTES, "app.get('%s', f);" % road.replace("%s", ":id"))
        for _, word, path in O.BITCOIN_WORDS:
            add(path, "const w = `%s`;" % word.replace("%s", ":id"))
        rows = []
        for q in list(A.POLICY_CATALOG) + list(A.ACCOUNT_CATALOG):
            rows.append("    questionId: '%s', part: 'A part', kind: '%s',%s" % (q.id, q.kind, " required: true," if q.required else ""))
        add(O.CATALOG, "export const CATALOG_VERSION = %d;\n%s" % (A.CATALOG_VERSION_ANSWERED, "\n".join(rows)))
        with io.open(os.path.join(ROOT, T.DECEMBER_ESTATE_REFERENCE, "packages", "shared", "src", "refusals.ts"), "r", encoding="utf-8") as handle:
            recorded = handle.read()
        for code, words in T.REFUSALS_WORDED_SINCE.items(): # the record is of an earlier day, and this estate says each sentence as the harness was taught it
            before = T.refusal_sentence(code, root=ROOT)
            if recorded.count(before) != 1:
                raise AssertionError("%s stands %d times in the record of the refusals" % (code, recorded.count(before)))
            recorded = recorded.replace(before, words)
        add(O.REFUSALS, recorded)
        with io.open(AC.actions_path(), "r", encoding="utf-8") as handle:
            add(O.ACTIONS, handle.read())
        for items in S.MANUAL_WORDS.values():
            for item in items:
                add("%s/%s" % (O.MANUAL, re.search(r"manual/([\w.-]+\.md)", item["source"]).group(1)), item["quote"])
        for page in S.WALKED_PAGES:
            files.setdefault("%s/%s" % (O.FOLDERS["web"], page), ["const nothing = 0;"])
        for path, texts in files.items():
            self.write(path, "\n".join(texts) + "\n")

    def at(self, path):
        return os.path.join(self.root, *path.split("/"))

    def write(self, path, text):
        os.makedirs(os.path.dirname(self.at(path)), exist_ok=True)
        with io.open(self.at(path), "w", encoding="utf-8") as handle:
            handle.write(text)

    def change(self, path, old, new):
        with io.open(self.at(path), "r", encoding="utf-8") as handle:
            text = handle.read()
        if old not in text:
            raise AssertionError("%r is not in %s" % (old, path))
        self.write(path, text.replace(old, new))

    def walked(self):
        """The ids of its own pages, as a walk of it would write them."""
        out = {}
        for page in S.WALKED_PAGES:
            with io.open(self.at("%s/%s" % (O.FOLDERS["web"], page)), "rb") as handle:
                out[page] = O.git_id(handle.read())
        return out

    def ask(self, *extra):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = O.main(["--estate", self.root] + list(extra))
        return code, said.getvalue()


class TheHarnessSaysWhenItIsOutOfDate(unittest.TestCase):
    """aer360_out_of_date.py: nothing moved is said, and each kind of thing that can move is named."""

    def setUp(self):
        self.estate = ThePaperEstate()
        patch = unittest.mock.patch.object(S, "WALKED_PAGES", self.estate.walked())
        patch.start()
        self.addCleanup(patch.stop)

    def moved(self, *expected):
        code, said = self.estate.ask()
        self.assertEqual(code, 1, said)
        lines = [line for line in said.split("\n") if line.startswith("  MOVED — ")]
        self.assertEqual(len(lines), len(expected), said)
        for words in expected:
            self.assertTrue(any(words in line for line in lines), "%s\n%s" % (words, said))
        self.assertIn("THE HARNESS IS OUT OF DATE: %d of its facts moved" % len(expected), said)
        return said

    def test_an_estate_that_has_not_moved_is_said_so_in_one_line(self):
        code, said = self.estate.ask()
        self.assertEqual(code, 0, said)
        self.assertTrue(said.endswith("THE HARNESS IS NOT OUT OF DATE.\n"), said)
        self.assertIn("the estate asks version 26 and the book answers version 26", said)

    def test_a_folder_that_is_no_checkout_is_refused(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(O.main(["--estate", tempfile.mkdtemp()]), 2)
        self.assertIn("is no checkout of AER 360", said.getvalue())

    def test_a_question_that_joined_is_named(self):
        self.estate.change(O.CATALOG, "    questionId: 'G1'", "    questionId: 'C21', part: 'A part', kind: 'money', required: true,\n    questionId: 'G1'")
        self.moved("C21: the estate asks it (money) and the book has no answer for it")

    def test_a_question_that_changed_its_kind_or_left_is_named(self):
        self.estate.change(O.CATALOG, "questionId: 'C10', part: 'A part', kind: 'single_choice'", "questionId: 'C10', part: 'A part', kind: 'multi_choice'")
        self.estate.change(O.CATALOG, "    questionId: 'R0', part: 'A part', kind: 'statement',\n", "")
        self.moved("C10: the estate asks it as multi_choice, compulsory and the book answers single_choice, compulsory", "R0: the book answers it and the estate's catalogue does not ask it")

    def test_a_later_version_is_named_by_its_own_title(self):
        self.estate.change(O.CATALOG, "export const CATALOG_VERSION = 26;", " * ─── VERSION 29: A QUESTION OF ITS OWN ─────\n */\nexport const CATALOG_VERSION = 29;")
        self.moved("the estate asks version 29 and the book answers version 26: version 29, a question of its own")

    def test_a_version_that_was_walked_before_it_shipped_moves_nothing_and_each_since_the_book_is_named(self):
        self.estate.change(O.CATALOG, "CATALOG_VERSION = 26;", "CATALOG_VERSION = 27;")
        code, said = self.estate.ask()
        self.assertEqual(code, 0, said)
        self.assertIn("version 27 was read and walked before it shipped", said)
        self.assertNotIn("version 28", said, "what does not stand there is not spoken of")
        self.estate.change(O.CATALOG, "CATALOG_VERSION = 27;", "CATALOG_VERSION = 28;")
        code, said = self.estate.ask()
        self.assertEqual(code, 0, said)
        for one in ("version 27 was read and walked before it shipped, and changes the options of C9 and X1", "version 28 was read and walked before it shipped, and changes one name"):
            self.assertIn(one, said)

    def test_a_version_after_the_last_one_walked_is_out_of_date_and_so_is_one_whose_road_there_has_a_gap(self):
        last = A.CATALOG_SINCE[-1]["version"]
        self.estate.change(O.CATALOG, "CATALOG_VERSION = 26;", "CATALOG_VERSION = %d;" % (last + 1))
        self.moved("the estate asks version %d and the book answers version 26" % (last + 1))
        self.estate.change(O.CATALOG, "CATALOG_VERSION = %d;" % (last + 1), "CATALOG_VERSION = %d;" % last)
        with unittest.mock.patch.object(O.A, "CATALOG_SINCE", A.CATALOG_SINCE[1:]):
            self.assertTrue(O.the_questions(O.Estate(self.estate.root)).moved, "version 27 was not walked, so 28 is not taken on trust")

    def test_the_next_version_that_carries_a_question_the_book_does_not_know_is_not_taken_on_trust(self):
        self.estate.change(O.CATALOG, "CATALOG_VERSION = 26;", "CATALOG_VERSION = %d;\n    questionId: 'C22', part: 'A part', kind: 'text'," % A.CATALOG_SINCE[0]["version"])
        self.moved("the estate asks version 27 and the book answers version 26", "C22: the estate asks it (text) and the book has no answer for it")

    def test_a_word_that_left_its_page_is_named_with_where_it_stands_now(self):
        path = O.FOLDERS["web"] + "/screens/Wallets.tsx"
        self.estate.change(path, S.CREATE_IT, "Bear it")
        self.estate.write(O.FOLDERS["web"] + "/screens/Another.tsx", "const w = `%s`;\n" % S.CREATE_IT)
        said = self.moved("CREATE_IT: 'Create it' is not in apps/web/src/screens/Wallets.tsx any more; it stands in apps/web/src/screens/Another.tsx")
        self.assertIn("  CHANGED SINCE IT WAS WALKED — screens/Wallets.tsx", said)

    def test_a_word_left_in_a_comment_alone_does_not_stand(self):
        path = O.FOLDERS["web"] + "/screens/Wallets.tsx"
        self.estate.change(path, "const w = `%s`;" % S.CREATE_IT, "/* it said %s */\n// %s\n" % (S.CREATE_IT, S.CREATE_IT))
        self.moved("CREATE_IT")

    def test_a_bitcoin_word_that_moved_is_named_with_where_it_stands_now(self):
        door = T.BITCOIN_DOOR_SAYS["review"]
        self.estate.change(O._PAY, door, "The run was let be.")
        self.moved("what the review did not do: %r is not in packages/shared/src/bitcoinpay.ts any more and stands nowhere in the estate" % door)
        self.estate.write("packages/shared/src/another.ts", "const w = `%s`;\n" % door)
        self.moved("it stands in packages/shared/src/another.ts")
        self.estate.change(O._PAY, "BITCOIN_PAID_DEPTH_BLOCKS = 6", "BITCOIN_PAID_DEPTH_BLOCKS = 3")
        self.moved("what the review did not do", "the depth a payment is called paid at")

    def test_a_page_may_be_known_as_two_editions_leave_it_and_as_no_third(self):
        page = "screens/PaymentEntry.tsx"
        now = S.WALKED_PAGES[page]
        for ids, code in ((("another edition's id", now), 0), ((now, "another edition's id"), 0), (("another edition's id", "a third's"), 3)):
            with unittest.mock.patch.dict(S.WALKED_PAGES, {page: ids}):
                got, said = self.estate.ask()
            self.assertEqual(got, code, said)
            self.assertEqual("  CHANGED SINCE IT WAS WALKED — %s" % page in said, code == 3, said)

    def test_a_road_that_is_gone_is_named(self):
        self.estate.change(O.ROUTES + "/every.ts", "'%s'" % T.HOLDINGS_ROUTE, "'/v1/aer360/what-is-held'")
        self.moved("HOLDINGS_ROUTE: %s is registered nowhere" % T.HOLDINGS_ROUTE)

    def test_the_three_ways_the_estate_writes_a_road_all_stand(self):
        estate = O.Estate(self.estate.root)
        self.estate.write(O.ROUTES + "/three.ts", "app.get('/v1/things/:id/whole', f);\nact({ path: '/v1/things/:id/sign' });\n"
                                                  "for (const [word] of [['gone', g]]) app.post(`/v1/things/:thingId/${word}`, g);\n")
        for road, stands in (("/v1/things/%s/whole", True), ("/v1/things/%s/sign/options", True), ("/v1/things/%s/gone", True), ("/v1/things/%s/came", False), ("/v1/things/%s", False)):
            self.assertIs(O.road_stands(estate, road), stands, road)

    def test_a_refusal_said_in_other_words_is_named(self):
        self.estate.change(O.REFUSALS, "export const REFUSAL_MESSAGES", "export const REFUSAL_MESSAGES /* */")
        sentence = T.refusal_sentence(T.CONNECTION_PROVIDER_NOT_OFFERED)
        with io.open(self.estate.at(O.REFUSALS), "r", encoding="utf-8") as handle:
            text = handle.read()
        row = re.search(r"\n  %s:((?:\s*'(?:[^'\\]|\\.)*'\s*\+?)+)," % T.CONNECTION_PROVIDER_NOT_OFFERED, text).group(0)
        self.estate.write(O.REFUSALS, text.replace(row, "\n  %s: 'Other words.'," % T.CONNECTION_PROVIDER_NOT_OFFERED))
        self.moved("%s: the estate says 'Other words.' where the harness was taught %r" % (T.CONNECTION_PROVIDER_NOT_OFFERED, sentence))

    def test_an_act_the_page_shows_and_the_harness_was_never_taught_is_named_and_the_machinerys_own_is_not(self):
        self.estate.change(O.ACTIONS, "export const ACTION_WORDS", "const A_THING = 'a thing';\nexport const ACTION_WORDS")
        with io.open(self.estate.at(O.ACTIONS), "r", encoding="utf-8") as handle:
            text = handle.read()
        first = re.search(r"^  '[a-z0-9_.]+': ", text, re.M).start()
        self.estate.write(O.ACTIONS, text[:first] + "  'thing.quiet': MACHINERY,\n  'thing.said': act('people', 'step', 'A thing', 'A thing was done.', A_THING),\n" + text[first:])
        said = self.moved("thing.said: a kind the page shows and the harness was never taught")
        self.assertIn("2 joined since, 1 of them shown on the page", said)

    def test_a_passage_that_left_the_manual_is_named(self):
        item = S.MANUAL_WORDS["R2"][0]
        self.estate.change(O.MANUAL + "/11-claude-at-your-side.md", item["quote"], "Another passage.")
        self.moved("R2: ")

    def test_a_page_that_changed_and_kept_every_word_owes_a_walk(self):
        path = O.FOLDERS["web"] + "/screens/PayeeRegistry.tsx"
        with io.open(self.estate.at(path), "a", encoding="utf-8") as handle:
            handle.write("const chosenFromAList = true;\n")
        code, said = self.estate.ask()
        self.assertEqual(code, 3, said)
        self.assertIn("  CHANGED SINCE IT WAS WALKED — screens/PayeeRegistry.tsx", said)
        self.assertTrue(said.endswith("EVERY FACT STANDS, AND A WALK IS OWED: 1 of its pages changed since they were walked.\n"), said)

    def test_where_each_word_stands_is_printed_on_asking(self):
        code, said = self.estate.ask("--where")
        self.assertEqual(code, 0, said)
        self.assertRegex(said, r"CREATE_IT — apps/web/src/screens/Wallets\.tsx:\d+")

    def test_every_word_of_the_table_names_its_file_or_says_the_estate_composes_it(self):
        self.assertEqual([p.name for p in O.pins() if not p.files and not p.composed], ["SOURCE", "WALKED_PAGES", "APPROVERS", "RECOVERY_WORDS", "LIBRARY", "MANUAL_WORDS"],
                         "the harness's own names, one pattern, and the manual, which is held by itself")
        with io.open(os.path.join(ROOT, "aer360_screens.py"), "r", encoding="utf-8") as handle:
            text = handle.read()
        self.assertEqual(re.findall(r"\.(?:tsx|ts|md):\d+", text), [], "a line is out of date at the next merge: files alone are named")

    def test_neither_leg_asks_a_road_the_estate_took_away(self):
        self.assertNotIn(T.ALLOWANCE_ROAD_GONE, O.roads().values())


if __name__ == "__main__":
    unittest.main()
