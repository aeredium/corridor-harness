"""
THE ESTATE HARNESS AND BITCOIN (Spec T32, 14 November 2026; written again by Spec HRW-3, 26 December 2026).

Spec T32 taught the harness an estate that held bitcoin and refused it at every payment door, from the specification its brief carried. The estate's Spec
AER360-BTC-2 reversed that three days later, and the eight stations were left skipped by name from 13 December. Spec HRW-3 taught them the estate that stands,
from its own code and over a stand of it; the tests of the older teaching went with it, since no such estate stands any more. This file holds:

  - every word of the tables and of the answer book about bitcoin to the words AER 360's own code says (tests/fixtures/aer360-bitcoin-2026-12-26.json, made by
    running that code), so none can drift by a hand;
  - the address's form and the readers;
  - the charter's judgment for both answers;
  - each station, for a company that holds none and for one that holds bitcoin: what passes, and each departure that is a finding, a silence, a stop or a skip;
  - the whole leg over both companies, and over version 0.203's own fault, which the stations found: a company that holds bitcoin could not send it once it had
    written a Wallet Account;
  - the switch, the plan, the README and the change log.

No test here reaches a network, and the addresses are strings of an address's form with no key behind them.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aer360_answers as A  # noqa: E402
import aer360_harness as H  # noqa: E402
import aer360_passkey as PK  # noqa: E402
import aer360_tables as T  # noqa: E402
from corridor_harness import matches_sentence  # noqa: E402
from tests import bitcoin_double as B  # noqa: E402
from tests.test_aer360_double import EstateDouble, runner_on  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIONS = ("S3b", "S5b-1", "S5b-2", "S6b", "S7b-1", "S7b-2", "S7b-3", "S7b-4")
TITLES = dict(H.STATIONS)
SAID = B.SAID
FIGURE = 470  # the owner's figure in these tests, in satoshi: thirty cents at the double's price, its fee of 141 inside the scale


def read(name):
    with io.open(os.path.join(ROOT, name), encoding="utf-8") as handle:
        return handle.read()


@contextlib.contextmanager
def the_owners_figure(satoshis=FIGURE, book_minor=520000):
    """The owner's figure written in the book, and the payments on Arbitrum One lowered so that the run's one dollar has room for it."""
    payments = [A.PAYMENTS_ON_A_REAL_CHAIN[0], A.PAYMENTS_ON_A_REAL_CHAIN[1], A.PAYMENTS_ON_A_REAL_CHAIN[2]._replace(amount="0.01")]
    with unittest.mock.patch.object(A, "BITCOIN_PAYMENT_SATOSHIS", satoshis), unittest.mock.patch.object(A, "PAYMENTS_ON_A_REAL_CHAIN", payments):
        yield


def company(owner=True, **dials):
    """A runner on an estate whose founder is enrolled and nothing else walked; `dials` are the Bitcoin part's. `owner` files the owner's Bitcoin address in payee.env."""
    double = EstateDouble(funding_wallet="born", catalog_version=A.CATALOG_VERSION_ANSWERED, bitcoin_dials=dials)
    link = double.mint_founder_link()
    runner = runner_on(double, tempfile.mkdtemp(), invite=link)
    if owner:
        with io.open(runner.payee_env_path, "a", encoding="utf-8") as handle:
            handle.write("%s=%s\n" % (T.OWNER_BITCOIN_FIELD, B.OWNERS_ADDRESS))
    runner.enrol_by_invite(runner.people[A.FOUNDER], link, "test")
    return double, runner


def walk(runner, *stations):
    """The stations named, run as a run runs them (a stop caught as an outcome) and recorded; the outcomes by station."""
    out = {}
    for station in stations:
        outcome = runner.run_station(station, TITLES[station])
        runner.outcomes.append(outcome)
        out[station] = outcome
    return out


def probes(runner, station):
    return [f.probe for f in runner.findings if f.station == station]


def calls(runner, station):
    return [c.route for c in runner.calls if c.station == station]


def whole_leg(double, holds=False, owner=True):
    runner = runner_on(double, tempfile.mkdtemp(), invite=double.mint_founder_link())
    if owner:
        with io.open(runner.payee_env_path, "a", encoding="utf-8") as handle:
            handle.write("%s=%s\n" % (T.OWNER_BITCOIN_FIELD, B.OWNERS_ADDRESS))
    runner.answer_overrides.setdefault("policy", {}).update(A.bitcoin_answers(holds))
    outcomes = {o.station: o for o in runner.run()}
    with io.open(runner.write_report(), encoding="utf-8") as handle:
        return runner, outcomes, handle.read()


class EveryWordIsTheEstatesOwn(unittest.TestCase):
    """The tables and the book held to what AER 360's own code says, letter for letter."""

    def test_the_question_the_read_back_and_the_fee_scale(self):
        self.assertEqual((A.HOLD_BITCOIN_PROMPT, list(A.HOLD_BITCOIN_OPTIONS), A.HOLD_BITCOIN_NOTE), (SAID["question"]["prompt"], SAID["question"]["options"], SAID["question"]["help"]))
        self.assertEqual((A.HOLD_BITCOIN_READBACK_PROMPT, A.HOLD_BITCOIN_READBACK_SENTENCE), (SAID["readback"]["prompt"], SAID["readback"]["spoken"]))
        self.assertEqual((A.BITCOIN_FEE_SCALE_COMPILED, A.BITCOIN_FEE_SCALE_SPOKEN), (SAID["feeScale"]["recommended"], SAID["feeScale"]["spoken"]), "the scale the page itself puts forward")

    def test_what_the_estate_says_of_the_holding(self):
        self.assertEqual((T.BITCOIN_PURPOSE_SENTENCE, T.BITCOIN_MOVING_SENTENCE, T.BITCOIN_NOT_HELD_READING_SENTENCE, T.BITCOIN_TIPS_APART_SENTENCE, T.BITCOIN_SOLANA_KEY_SENTENCE),
                         (SAID["purpose"], SAID["moving"], SAID["notHeldReading"], SAID["tipsApart"], SAID["absence"]["other_curve"]))
        self.assertTrue(SAID["movingRoadsClosed"].startswith(T.BITCOIN_NOT_YET_PAID_OUT_LEAD))
        self.assertTrue(matches_sentence(T.BITCOIN_AS_OF_SENTENCE, SAID["asOf"]))
        self.assertTrue(matches_sentence(T.BITCOIN_SOURCES_LATCHED_SENTENCE, B.LATCHED))
        self.assertFalse(matches_sentence(T.BITCOIN_SOURCES_LATCHED_SENTENCE, B.MET))

    def test_each_refusal_its_code_its_words_and_its_status(self):
        said = SAID["refusals"]
        for door, lead in (("payee", ""), ("review", "Payment 1: "), ("creation", "Payment 1: ")):
            self.assertEqual("%s%s %s" % (lead, T.BITCOIN_NOT_HELD_JUDGMENT, T.BITCOIN_DOOR_SAYS[door]), said[T.BITCOIN_NOT_HELD][door]["message"], door)
        self.assertEqual("%s %s" % (T.BITCOIN_TEST_NETWORK_JUDGMENT, T.BITCOIN_DOOR_SAYS["payee"]), said[T.BITCOIN_TEST_NETWORK_NOT_OFFERED]["payee"]["message"])
        self.assertEqual("Row 1: %s %s" % (T.BITCOIN_HELD_NOT_PAID_JUDGMENT, T.BITCOIN_DOOR_SAYS["import"]), said[T.BITCOIN_HELD_NOT_PAID]["import"]["message"])
        built = said[T.BITCOIN_PAYMENT_NOT_BUILT]
        self.assertIn(T.BITCOIN_NO_ONE_OFF_WORDS, built[T.BITCOIN_NO_ONE_OFF_REASON]["message"])
        self.assertIn(T.BITCOIN_NO_PAYEE_WORDS, built[T.BITCOIN_NO_PAYEE_REASON]["message"])
        self.assertTrue(matches_sentence(T.BITCOIN_COIN_INSUFFICIENT_SENTENCE, built[T.BITCOIN_COIN_INSUFFICIENT_REASON]["message"]))
        for reason in built:
            self.assertEqual(built[reason]["detail"]["reason"], reason)
        self.assertEqual(T.BITCOIN_REFUSAL_STATUSES, {"BITCOIN_NOT_HELD": 422, "BITCOIN_TEST_NETWORK_NOT_OFFERED": 422, "BITCOIN_HELD_NOT_PAID": 422, "BITCOIN_PAYMENT_NOT_BUILT": 422,
                                                      "BITCOIN_FEE_RATE_UNSETTLED": 503, "BITCOIN_ROAD_CLOSED": 503, "BITCOIN_SOURCES_DISAGREE": 503, "BITCOIN_READS_LIMITED": 429})

    def test_the_fee_is_read_out_of_the_estates_own_sentence(self):
        payload = {"gates": [{"evidence": "nothing to price"}, {"evidence": "arbitrum: …; bitcoin: " + SAID["feeOf470"]}]}
        self.assertEqual(H.Runner.bitcoin_fee_words(payload), SAID["feeOf470"])
        self.assertIsNone(H.Runner.bitcoin_fee_words({"gates": [{"evidence": "nothing to price"}]}))
        self.assertIn(T.BITCOIN_FEE_ABOVE_SCALE_WORDS, SAID["feeOf400AboveTheScale"])
        self.assertNotIn(T.BITCOIN_FEE_ABOVE_SCALE_WORDS, SAID["feeOf470"])


class TheAddress(unittest.TestCase):
    def test_the_form_and_each_fault_of_it_in_words(self):
        self.assertIsNone(T.bitcoin_address_fault(T.BITCOIN_SPEC_EXAMPLE_ADDRESS, T.BITCOIN_CHAIN))
        self.assertIsNone(T.bitcoin_address_fault(B.OWNERS_ADDRESS, T.BITCOIN_CHAIN))
        for address, words in (("", "no address at all"), (T.BITCOIN_TESTNET_EXAMPLE_ADDRESS, "it begins tb1q, the form of bitcoin-testnet"), (T.BITCOIN_SPEC_EXAMPLE_ADDRESS.upper(), "lower case"),
                               (T.BITCOIN_SPEC_EXAMPLE_ADDRESS[:-1], "41 characters long"), ("bc1q" + "b" * 38, "bech32's alphabet does not hold"), ("0x" + "a" * 40, "does not begin bc1q"),
                               (T.BITCOIN_SPEC_EXAMPLE_ADDRESS[:-1] + "5", "a character of it is mistyped")):
            self.assertIn(words, T.bitcoin_address_fault(address, T.BITCOIN_CHAIN), address)

    def test_one_letter_mistyped_anywhere_is_heard_and_two_changed_places_are_too(self):
        true = B.OWNERS_ADDRESS
        self.assertIsNone(T.bitcoin_address_fault(T.BITCOIN_TESTNET_EXAMPLE_ADDRESS, T.BITCOIN_TESTNET_CHAIN))  # BIP-173's own two examples hold
        for at in range(4, len(true)):
            wrong = T.BECH32_ALPHABET[(T.BECH32_ALPHABET.index(true[at]) + 7) % 32]
            self.assertIn("mistyped", T.bitcoin_address_fault(true[:at] + wrong + true[at + 1:], T.BITCOIN_CHAIN), at)
            if at + 1 < len(true) and true[at] != true[at + 1]:
                self.assertIn("mistyped", T.bitcoin_address_fault(true[:at] + true[at + 1] + true[at] + true[at + 2:], T.BITCOIN_CHAIN), at)

    def test_the_owners_address_is_his_own_and_never_a_published_example(self):
        for text, words in ((None, "names no OWNER_BITCOIN_ADDRESS"), ("not-an-address", "is no address the harness pays"), (T.BITCOIN_SPEC_EXAMPLE_ADDRESS, "nobody's wallet"),
                            (B.OWNERS_ADDRESS[:-1] + ("q" if B.OWNERS_ADDRESS[-1] != "q" else "p"), "a character of it is mistyped")):
            _, runner = company(owner=False)
            if text is not None:
                with io.open(runner.payee_env_path, "a", encoding="utf-8") as handle:
                    handle.write("OWNER_BITCOIN_ADDRESS=%s\n" % text)
            address, said = runner.read_owner_bitcoin_address()
            self.assertIsNone(address)
            self.assertIn(words, said)
        _, runner = company()
        self.assertEqual(runner.read_owner_bitcoin_address()[0], B.OWNERS_ADDRESS)

    def test_an_address_is_found_wherever_an_answer_carries_it_and_satoshis_are_said_in_btc(self):
        self.assertEqual(T.bitcoin_addresses_in({"a": [{"b": B.OWNERS_ADDRESS}, "bc1", 4]}), [B.OWNERS_ADDRESS])
        self.assertEqual([T.btc_words(n) for n in (0, 1, 470, 150000000)], ["0 BTC", "0.00000001 BTC", "0.0000047 BTC", "1.5 BTC"])


class TheCharter(unittest.TestCase):
    """S3b and the auditor: what the charter says of bitcoin, held to what this company answered."""

    def lines(self, answer):
        out = [{"questionId": "C9B", "prompt": SAID["question"]["prompt"], "spoken": answer}]
        if answer == "Yes":
            out += [{"questionId": "C9B_HELD", "prompt": SAID["readback"]["prompt"], "spoken": SAID["readback"]["spoken"], "synthetic": True},
                    {"questionId": "C9C", "prompt": SAID["feeScale"]["prompt"], "spoken": SAID["feeScale"]["spoken"]}]
        return out

    HOLDS = {"heldNetworks": ["bitcoin"], "recordedHeldNetworks": ["bitcoin"], "bitcoinPayment": {"chain": "bitcoin", "feeScale": SAID["feeScale"]["recommended"]}, "allowedChains": ["arbitrum"]}
    PAGE = {"prompt": SAID["question"]["prompt"], "options": ["Yes", "No"], "note": None, "help": SAID["question"]["help"]}

    def test_both_answers_raise_nothing_where_the_charter_is_what_was_answered(self):
        for answer, charter, named in (("Yes", self.HOLDS, True), ("No", {"allowedChains": ["arbitrum"]}, False)):
            found, said, got = H.audit_bitcoin_charter(self.lines(answer), charter, answer, self.PAGE)
            self.assertEqual((found, got), ([], named), said)
        found, _, named = H.audit_bitcoin_charter(self.lines("No"), None, "No", None)
        self.assertEqual((found, named), ([], None), "a run that holds no compiled charter compares none")

    def test_each_departure_is_a_finding(self):
        yes, no = self.lines("Yes"), self.lines("No")
        for lines, charter, answer, page, words in (
                (yes, self.HOLDS, "Yes", dict(self.PAGE, prompt="Will you?"), "the question's words"),
                (yes, self.HOLDS, "Yes", dict(self.PAGE, options=["Yes"]), "the question's options"),
                (yes, self.HOLDS, "Yes", dict(self.PAGE, help="Bitcoin is not a method of payment here."), "the words beside the question"),
                (no, self.HOLDS, "Yes", None, "the answer read back"),
                (yes[:1] + yes[2:], self.HOLDS, "Yes", None, "what the read-back says beside a Yes"),
                (yes[:2], self.HOLDS, "Yes", None, "the fee scale read back"),
                (yes, dict(self.HOLDS, heldNetworks=["bitcoin-testnet"]), "Yes", None, "heldNetworks and recordedHeldNetworks"),
                (yes, dict(self.HOLDS, bitcoinPayment={"chain": "bitcoin", "feeScale": None}), "Yes", None, "bitcoinPayment"),
                (yes, dict(self.HOLDS, allowedChains=["arbitrum", "bitcoin"]), "Yes", None, "a Bitcoin row among allowedChains"),
                (no + yes[1:2], {}, "No", None, "what stands beside a No"),
                (no, self.HOLDS, "No", None, "a holding in the compiled charter of a company that answered No"),
                ([], {}, "No", None, "the read-back's line for C9B")):
            found, _, _ = H.audit_bitcoin_charter(lines, charter, answer, page)
            self.assertTrue(any(words in f["probe"] for f in found), "%s: %s" % (words, found))

    def test_a_charter_that_stood_before_the_run_is_held_to_its_own_answer_and_not_to_the_books(self):
        _, runner = company()
        runner.facts["readback"]["policy"] = {"lines": self.lines("Yes")}
        runner.facts["charter"]["policy"] = self.HOLDS
        o = walk(runner, "S3b")["S3b"]
        self.assertEqual((o.outcome, runner.findings), (H.PASS, []), o.line)
        self.assertIn("a charter that stands is changed by a charter change, which is the owner's to ask", o.line)
        found = [f for f in H.audit_charter("policy", dict(self.HOLDS), {"C9B": {"choice": "Yes"}}) if "C9B" in f["probe"]]
        self.assertEqual(found, [])
        self.assertEqual(len([f for f in H.audit_charter("policy", dict(self.HOLDS), {"C9B": {"choice": "No"}}) if "C9B" in f["probe"]]), 1)

    def test_an_answer_on_record_is_given_again_and_never_changed_by_a_run(self):
        for qid, prior in (("C9B", {"choice": "Yes"}), ("C9C", {"scale": [{"belowUsd": "", "percent": "2"}]})):
            self.assertEqual(H.Runner.what_the_company_holds("policy", {"questionId": qid, "priorValue": prior}, A.POLICY_ANSWERS[qid]), prior)
            self.assertEqual(H.Runner.what_the_company_holds("policy", {"questionId": qid, "priorValue": None}, A.POLICY_ANSWERS[qid]), A.POLICY_ANSWERS[qid])
        self.assertEqual(H.Runner.what_the_company_holds("policy", {"questionId": "C10", "priorValue": {"choice": "3"}}, {"choice": "1"}), {"choice": "1"}, "of no other question")

    def test_the_station_says_what_it_could_not_read(self):
        _, runner = company()
        self.assertEqual(walk(runner, "S3b")["S3b"].line, T.BITCOIN_CHARTER_NOT_READ_SENTENCE)
        runner.facts["readback"]["policy"] = {"lines": [{"questionId": "A1", "spoken": "Harness Holdings"}]}
        self.assertIn("did not ask C9B", walk(runner, "S3b")["S3b"].line)


class ACompanyThatHoldsNone(unittest.TestCase):
    """The book's own answer: the reading says so, and every door refuses a Bitcoin row in the estate's own sentence; nothing is written and nothing moves."""

    def test_the_eight_stations_say_so_and_nothing_is_written(self):
        double, runner = company()
        got = walk(runner, *STATIONS[1:])
        self.assertEqual({s: o.outcome for s, o in got.items()}, dict({s: H.PASS for s in STATIONS[1:-1]}, **{"S7b-4": H.SKIPPED}), [o.line for o in got.values()])
        self.assertEqual((runner.findings, double.payees, double.sets, double.bitcoin.sent, double.bitcoin.reads), ([], {}, {}, [], []))
        self.assertIn(T.BITCOIN_NOT_HELD_READING_SENTENCE, got["S5b-2"].line)
        for station, door in (("S6b", "payee"), ("S7b-1", "review"), ("S7b-3", "creation")):
            self.assertIn(SAID["refusals"]["BITCOIN_NOT_HELD"][door]["message"], got[station].line)
        self.assertIn(SAID["refusals"]["BITCOIN_TEST_NETWORK_NOT_OFFERED"]["payee"]["message"], got["S6b"].line)
        self.assertIn(SAID["refusals"]["BITCOIN_HELD_NOT_PAID"]["import"]["message"], got["S7b-2"].line)
        self.assertEqual(got["S7b-4"].line, T.BITCOIN_DEPOSIT_NOT_WALKED_SENTENCE)
        self.assertNotIn("POST /v1/deposits", [c.route for c in runner.calls])
        self.assertEqual(len(runner.bitcoin_summary_lines()), 1)
        self.assertIn("this company's charter says that it holds none", runner.bitcoin_summary_lines()[0])

    def test_each_departure_is_a_finding(self):
        for station, dials in (("S5b-1", {"fault": "none held and an address shown"}), ("S5b-1", {"fault": "the list says neither"}), ("S5b-2", {"fault": "other words of holding none"}),
                               ("S6b", {"fault": "Bitcoin offered to a company that holds none"}), ("S6b", {"fault": "the door says other words"}), ("S6b", {"fault": "every door takes bitcoin"}),
                               ("S7b-1", {"fault": "the door says other words"}), ("S7b-2", {"fault": "the import takes the row"}), ("S7b-3", {"fault": "the door says other words"}),
                               ("S6b", {"fault": "the door names another code"}), ("S7b-1", {"fault": "the door names another code"}), ("S7b-3", {"fault": "the door names another code"})):
            _, runner = company(**dials)
            o = walk(runner, station)[station]
            self.assertEqual(o.outcome, H.FAIL, "%s %s: %s" % (station, dials, o.line))
            self.assertTrue(probes(runner, station), (station, dials))

    def test_a_refusal_that_wrote_all_the_same_is_found_in_the_registers(self):
        for station, probe in (("S6b", "a payee stands on a Bitcoin row that was refused"), ("S7b-1", "a run stands with a reviewed Bitcoin row"), ("S7b-3", "a run stands with a Bitcoin row that was refused")):
            _, runner = company(fault="refused, and written all the same")
            o = walk(runner, station)[station]
            self.assertEqual((o.outcome, probes(runner, station)), (H.FAIL, [probe]), o.line)

    def test_a_door_that_takes_the_row_is_a_finding_whatever_it_answers(self):
        _, runner = company()
        for status, body in ((201, {"set": {"id": "set-1"}}), (200, {"acceptable": True, "gates": []})):
            before = len(runner.findings)
            taken = H.Answer("POST", "/v1/sets", status, {}, json.dumps(body), 1)
            right, said = runner.judge_bitcoin_door("S7b-3", "a door", {}, taken, runner.founder(), T.BITCOIN_NOT_HELD, "words")
            self.assertEqual((right, len(runner.findings) - before), (False, 1), said)
            self.assertIn("and nothing was refused", said)

    def test_a_charter_that_says_yes_and_an_estate_that_says_it_holds_none_is_a_finding(self):
        _, runner = company()
        runner.facts["bitcoin"]["charter_named"] = True
        self.assertEqual(walk(runner, "S5b-1")["S5b-1"].outcome, H.FAIL)
        self.assertEqual(probes(runner, "S5b-1"), ["the charter names bitcoin and the estate answers that it holds none"])

    def test_an_answer_that_cannot_be_walked_on_skips_the_stations_after_it_by_name(self):
        _, runner = company(fault="the list says neither")
        got = walk(runner, *STATIONS[1:])
        self.assertEqual([got[s].outcome for s in STATIONS[2:]], [H.SKIPPED] * 6)
        self.assertTrue(all(got[s].line.startswith("skipped by name: at S5b-1 the estate did not answer whether it holds bitcoin") for s in STATIONS[2:]))

    def test_a_run_resumed_past_the_reading_reads_the_estates_standing_first(self):
        _, runner = company()
        self.assertEqual(walk(runner, "S7b-3")["S7b-3"].outcome, H.PASS)
        self.assertEqual(calls(runner, "S7b-3"), ["GET /v1/aer360/bitcoin", "POST /v1/sets", "GET /v1/sets"])


class ACompanyThatHoldsBitcoin(unittest.TestCase):
    """Its addresses, its reading, the owner's own address made a payee, and one payment of his figure, sent once and read until it is paid."""

    def test_the_address_and_the_reading(self):
        double, runner = company(held=True, sats=20000)
        got = walk(runner, "S5b-1", "S5b-2")
        address = double.bitcoin.wallets()[0]["address"]
        self.assertEqual([o.outcome for o in got.values()], [H.PASS, H.PASS], [o.line for o in got.values()])
        self.assertIn("wallet 1 shows %s" % address, got["S5b-1"].line)
        self.assertIn("As of block 975,000 of Bitcoin, the newest block both sources hold.: 0.00020000 BTC held, historyWhole true", got["S5b-2"].line)
        self.assertIn("wallet 1 — %s" % address, runner.bitcoin_summary_lines()[0])

    def test_a_charter_that_says_no_and_an_estate_that_holds_some_is_a_finding(self):
        _, runner = company(held=True)
        runner.facts["bitcoin"]["charter_named"] = False
        self.assertEqual(walk(runner, "S5b-1")["S5b-1"].outcome, H.FAIL)
        self.assertEqual(probes(runner, "S5b-1"), ["the charter names no bitcoin and the estate answers that it holds some"])

    def test_each_departure_of_the_two_reads_is_a_finding(self):
        for station, fault in (("S5b-1", "the row is closed"), ("S5b-1", "other words of its purpose"), ("S5b-1", "other words of its sending"), ("S5b-1", "an address of the test network"),
                               ("S5b-2", "a reading of another address"), ("S5b-2", "one source"), ("S5b-2", "one column alone")):
            _, runner = company(held=True, fault=fault)
            got = walk(runner, "S5b-1", "S5b-2")
            self.assertEqual(got[station].outcome, H.FAIL, "%s: %s" % (fault, got[station].line))
            self.assertTrue(probes(runner, station), fault)

    def test_the_roads_three_refusals_are_told_apart_and_a_silence_is_never_a_pass(self):
        for dials, words in (({"road": "closed"}, "the Bitcoin road is closed on this deployment"), ({"road": "stopped"}, "the latched form"), ({"road": "met"}, "the met form")):
            _, runner = company(held=True, **dials)
            got = walk(runner, "S5b-1", "S5b-2")
            self.assertEqual(got["S5b-2"].outcome, H.PASS, got["S5b-2"].line)
            self.assertIn(words, got["S5b-2"].line)
        _, runner = company(held=True, limited=True)
        got = walk(runner, "S5b-1", "S5b-2")
        self.assertEqual([o.outcome for o in got.values()], [H.PASS, H.SKIPPED], [o.line for o in got.values()])
        self.assertIn("the readings of this caller are limited", got["S5b-1"].line)
        _, runner = company(held=True, road="stopped", fault="the stop names a wallet")
        self.assertEqual(walk(runner, "S5b-1", "S5b-2")["S5b-2"].outcome, H.FAIL)
        for fault, outcome in (("a silence", H.FAILED_PREREQUISITE), ("tips apart", H.FAILED_PREREQUISITE), ("tips apart in other words", H.FAIL)):
            _, runner = company(held=True, fault=fault)
            o = walk(runner, "S5b-1", "S5b-2")["S5b-2"]
            self.assertEqual(o.outcome, outcome, o.line)
        self.assertEqual(H.BITCOIN_SOURCES_SILENT, "a Bitcoin source was silent")

    def test_the_payee_is_the_owners_own_address_and_no_other(self):
        double, runner = company(held=True)
        o = walk(runner, "S6b")["S6b"]
        self.assertIn(o.outcome, (H.PASS, H.FAIL))
        made = [a for a in double.addresses.values() if a["chain"] == "bitcoin"]
        self.assertEqual([a["address"] for a in made], [B.OWNERS_ADDRESS])
        self.assertEqual([p["defaultAsset"] for p in double.payees.values()], ["BTC"])
        double, runner = company(owner=False, held=True)
        o = walk(runner, "S6b")["S6b"]
        self.assertEqual(o.outcome, H.FAILED_PREREQUISITE, o.line)
        self.assertIn(T.BITCOIN_NO_OWNER_ADDRESS_SENTENCE, o.line)
        self.assertEqual(double.payees, {}, "without his address no payee is made, and the harness invents none")


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheWholeLeg(unittest.TestCase):
    """The leg walked whole, as a first run walks it."""

    def estate(self, **kw):
        kw.setdefault("bitcoin_dials", {}).setdefault("sats", 20000)
        return EstateDouble(catalog_version=A.CATALOG_VERSION_ANSWERED, today=True, **kw)

    def bitcoin_of(self, outcomes):
        return {s: outcomes[s].outcome for s in STATIONS}

    def test_the_books_own_company_holds_none(self):
        double = self.estate()
        runner, outcomes, report = whole_leg(double)
        self.assertEqual(self.bitcoin_of(outcomes), dict({s: H.PASS for s in STATIONS[:-1]}, **{"S7b-4": H.SKIPPED}), [outcomes[s].line for s in STATIONS])
        self.assertEqual([f.probe for f in runner.findings if "itcoin" in f.probe or "C9B" in f.probe], [])
        self.assertNotIn("heldNetworks", runner.facts["charter"]["policy"])
        self.assertEqual(double.bitcoin.sent, [])
        self.assertIn("this company's charter says that it holds none", report)

    def test_a_company_that_holds_bitcoin_pays_the_owner_his_own_figure_once_and_reads_it_paid(self):
        double = self.estate()
        with the_owners_figure():
            runner, outcomes, report = whole_leg(double, holds=True)
        self.assertEqual(self.bitcoin_of(outcomes), dict({s: H.PASS for s in STATIONS[:-1]}, **{"S7b-4": H.SKIPPED}), [outcomes[s].line for s in STATIONS])
        self.assertEqual([f.probe for f in runner.findings if "itcoin" in f.probe or "C9B" in f.probe], [])
        self.assertEqual([(s["sats"], s["to"]) for s in double.bitcoin.sent], [(FIGURE, B.OWNERS_ADDRESS)], "sent once, to the owner")
        self.assertIn("paid: transaction %s" % double.bitcoin.sent[0]["txid"], outcomes["S7b-3"].line)
        self.assertIn("its network fee is 141 satoshi, US$0.10", outcomes["S7b-3"].line)
        self.assertIn("there is no one-off payment in bitcoin", outcomes["S7b-1"].line)
        self.assertIn(SAID["feeOf470"], outcomes["S7b-1"].line)
        self.assertIn("Bitcoin, the payment of the owner's figure", report)

    def test_without_his_figure_nothing_is_created_and_the_station_says_so(self):
        double = self.estate()
        _, outcomes, _ = whole_leg(double, holds=True)
        self.assertEqual((outcomes["S7b-3"].outcome, outcomes["S7b-3"].line), (H.SKIPPED, T.BITCOIN_AMOUNT_NOT_WRITTEN_SENTENCE))
        self.assertEqual(outcomes["S7b-1"].outcome, H.PASS, outcomes["S7b-1"].line)
        self.assertEqual(([s for s in double.sets.values() if s["instructions"][0]["chain"] == "bitcoin"], double.bitcoin.sent), ([], []))

    def test_a_payment_that_is_sent_and_not_yet_paid_is_said_as_sent(self):
        double = self.estate(bitcoin_dials={"sats": 20000, "blocks_a_press": 0})
        with the_owners_figure():
            _, outcomes, _ = whole_leg(double, holds=True)
        o = outcomes["S7b-3"]
        self.assertEqual(o.outcome, H.PASS, o.line)
        self.assertIn("sent, and not yet called paid: the estate says \"The Bitcoin transaction %s is sent and is not yet in a block." % double.bitcoin.sent[0]["txid"], o.line)

    def test_what_stops_a_payment_before_anything_is_created(self):
        for dials, figure, words in (({"sats": 0}, FIGURE, "holds too little bitcoin"), ({"fee_above_scale": True}, FIGURE, "above what the company's own scale admits"), ({"gate_closed": True}, FIGURE, "has closed the Bitcoin road for everybody"),
                                     ({}, 200, "below 294, the smallest the Bitcoin network carries"), ({}, 2000, "above the one dollar a run may move")):
            double = self.estate(bitcoin_dials=dict({"sats": 20000}, **dials))
            with the_owners_figure(figure):
                _, outcomes, _ = whole_leg(double, holds=True)
            o = outcomes["S7b-3"]
            self.assertIn(o.outcome, (H.FAILED_PREREQUISITE, H.SKIPPED), o.line)
            self.assertIn(words, o.line)
            self.assertEqual(double.bitcoin.sent, [], words)

    def test_a_figure_above_the_estates_own_limit_for_one_transaction_is_not_paid(self):
        double = self.estate(per_transaction_limit_usd_cents=25)
        with the_owners_figure():
            _, outcomes, _ = whole_leg(double, holds=True)
        self.assertEqual(outcomes["S7b-3"].outcome, H.FAILED_PREREQUISITE, outcomes["S7b-3"].line)
        self.assertIn(T.ABOVE_THE_ESTATE_LIMIT_SENTENCE % ("US$0.30", "US$0.25"), outcomes["S7b-3"].line)
        self.assertEqual(double.bitcoin.sent, [])

    def test_a_review_that_says_no_fee_is_a_finding_and_its_payment_is_never_made(self):
        double = self.estate(bitcoin_dials={"sats": 20000, "fault": "the review says no fee"})
        with the_owners_figure():
            _, outcomes, _ = whole_leg(double, holds=True)
        self.assertEqual((outcomes["S7b-1"].outcome, outcomes["S7b-3"].outcome), (H.FAIL, H.FAILED_PREREQUISITE), outcomes["S7b-3"].line)
        self.assertIn("at no figure the harness can read", outcomes["S7b-3"].line)
        self.assertEqual(double.bitcoin.sent, [])

    def test_with_no_address_of_the_owners_there_is_no_payee_and_nobody_to_pay(self):
        double = self.estate()
        with the_owners_figure():
            _, outcomes, _ = whole_leg(double, holds=True, owner=False)
        self.assertEqual((outcomes["S6b"].outcome, outcomes["S7b-3"].outcome), (H.FAILED_PREREQUISITE, H.FAILED_PREREQUISITE), outcomes["S7b-3"].line)
        self.assertIn("names no OWNER_BITCOIN_ADDRESS", outcomes["S6b"].line)
        self.assertIn("there is nobody to pay; nothing was sent", outcomes["S7b-3"].line)
        self.assertEqual(outcomes["S7b-1"].outcome, H.PASS, outcomes["S7b-1"].line)
        self.assertIn("no Bitcoin payee stands on the whitelist, so no payment to one was reviewed", outcomes["S7b-1"].line)
        self.assertEqual(([p for p in double.payees.values() if "itcoin" in p["displayName"]], double.bitcoin.sent), ([], []))

    def test_each_departure_of_the_payment_is_a_failure(self):
        for fault, words in (("no broadcast on the trail", "no instruction.broadcasting row that names the transaction"), ("called paid too soon", "no block on the trail at 6 blocks deep or more"),
                             ("signed on another road", "no instruction.signing row with road bitcoin on the trail"), ("the run does not say where it stands", "the payment is broadcasting (Sent.)"),
                             ("sent again as another transaction", "sent as")):
            double = self.estate(bitcoin_dials={"sats": 20000, "fault": fault})
            with the_owners_figure():
                runner, outcomes, _ = whole_leg(double, holds=True)
            self.assertEqual(outcomes["S7b-3"].outcome, H.FAIL, "%s: %s" % (fault, outcomes["S7b-3"].line))
            if words != "sent as":
                self.assertIn(words, outcomes["S7b-3"].line)
            else:
                self.assertIn("a Bitcoin payment read again carries another transaction", probes(runner, "S7b-3"))

    def test_version_0_203_told_a_company_that_holds_bitcoin_that_it_holds_none(self):
        # services/setgates.ts:850 read the newest written charter of either interview; after the first Wallet Account that is the account's, which names no bitcoin
        double = self.estate(bitcoin_dials={"sats": 20000, "review_reads_the_account": True})
        with the_owners_figure():
            runner, outcomes, _ = whole_leg(double, holds=True)
        self.assertEqual([outcomes[s].outcome for s in ("S3b", "S5b-1", "S5b-2", "S6b", "S7b-2")], [H.PASS] * 5)
        self.assertEqual((outcomes["S7b-1"].outcome, outcomes["S7b-3"].outcome), (H.FAIL, H.FAIL))
        self.assertIn("does not say that the company holds bitcoin", outcomes["S7b-1"].line)
        self.assertEqual(double.bitcoin.sent, [])

    def test_a_second_run_of_a_company_that_holds_bitcoin_is_walked_as_its_charter_says(self):
        double = self.estate(carries_answers=True)
        with the_owners_figure():
            first, _, _ = whole_leg(double, holds=True)
            again = H.Runner(double.base, os.path.dirname(first.estate_dir), None, False, None, tempfile.mkdtemp(), transport=double, say=lambda s: None, sleep=lambda s: None)
            outcomes = {o.station: o for o in again.run()}
        self.assertEqual(self.bitcoin_of(outcomes), dict({s: H.PASS for s in STATIONS[:-1]}, **{"S7b-4": H.SKIPPED}), [outcomes[s].line for s in STATIONS])
        self.assertEqual([f.probe for f in again.findings if "itcoin" in f.probe or "C9B" in f.probe], [], "the book answers No, and what the company holds is its charter's to say")
        self.assertIn("a charter that stands is changed by a charter change", outcomes["S3b"].line)
        self.assertEqual(len(double.bitcoin.sent), 2, "each run pays once")


class TheSwitchThePlanAndTheWords(unittest.TestCase):
    def test_the_switch_answers_yes_with_the_scale_the_page_puts_forward_and_the_book_says_no(self):
        self.assertEqual(A.POLICY_ANSWERS["C9B"], {"choice": "No"})
        self.assertIsNone(A.BITCOIN_PAYMENT_SATOSHIS, "the owner has written no figure")
        self.assertEqual(A.bitcoin_answers(False), {})
        self.assertEqual(A.bitcoin_answers(True)["C9B"], {"choice": "Yes"})
        self.assertEqual(B.BitcoinToday.speak_the_scale(A.bitcoin_answers(True)["C9C"]), SAID["feeScale"]["spoken"])
        made = {}
        with unittest.mock.patch.object(H.Runner, "run", lambda self: made.update(self.answer_overrides["policy"]) or []), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            for argv in (["--holds-bitcoin"], []):
                made.clear()
                with contextlib.suppress(SystemExit):
                    H.main(argv + ["--store", tempfile.mkdtemp(), "--out", tempfile.mkdtemp(), "--base", "https://estate.test"])
                self.assertEqual(made, A.bitcoin_answers(bool(argv)))

    def test_the_plan_prints_each_station_in_its_place_and_no_address_of_anyones(self):
        lines = H.dry_lines()
        for station in STATIONS:
            self.assertTrue([l for l in lines if l.startswith("%s — " % station)], station)
        text = "\n".join(lines)
        for words in (T.BITCOIN_NOT_HELD_JUDGMENT, T.BITCOIN_TEST_NETWORK_JUDGMENT, T.BITCOIN_HELD_NOT_PAID_JUDGMENT, T.BITCOIN_NOT_HELD_READING_SENTENCE, "none is written", T.BITCOIN_DEPOSIT_NOT_WALKED_SENTENCE):
            self.assertIn(words, text)
        self.assertEqual(sorted(set(T.bitcoin_addresses_in(text.replace('"', " ").split()))), sorted([T.BITCOIN_SPEC_EXAMPLE_ADDRESS, T.BITCOIN_TESTNET_EXAMPLE_ADDRESS]), "BIP-173's two published examples and no other")

    def test_the_readme_names_every_station_and_says_what_it_walks_today(self):
        section = read("README.md").split("## The estate harness", 1)[1].split("## Harness Real World", 1)[0]
        stations = section.split("**The stations.**", 1)[1].split("\n", 1)[0]
        for station in STATIONS:
            self.assertIn("%s %s" % (station, TITLES[station]), stations, station)
        for words in ("--holds-bitcoin", "OWNER_BITCOIN_ADDRESS", "BITCOIN_PAYMENT_SATOSHIS", "BITCOIN_NOT_HELD"):
            self.assertIn(words, section, words)

    def test_the_changelog_keeps_spec_t32s_entry_and_says_what_changed(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T32 — The estate harness learns that an estate holds bitcoin (14 November 2026)", text)
        entry = text.split("## Spec HRW-3", 1)[1].split("\n## ", 1)[0]
        for words in ("--holds-bitcoin", "BITCOIN_NOT_HELD", "Wallet Account", "tests/fixtures/aer360-bitcoin-2026-12-26.json"):
            self.assertIn(words, entry, words)


if __name__ == "__main__":
    unittest.main()
