"""
Spec T38 (20 December 2026): the estate harness walks the estate of 20 December 2026, whole — AER 360 version 0.191, catalog version 25, as the
session copied the estate's code and specifications at aeredium/AERAccounts main f4201382 to reference/estate-at-f4201382/.

In parts, as the spec's groups are: the answer book at catalog version 25, held against the frozen record and against the reference files
themselves; the pure judges of each new station; and the walk on the double of the estate of 20 December (EstateDouble(catalog_version=25)),
one test for each outcome each new station can report, the putting back when a station fails part-way among them.
"""
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aer360_answers as A  # noqa: E402
import aer360_harness as H  # noqa: E402
import aer360_passkey as PK  # noqa: E402
import aer360_tables as T  # noqa: E402
from tests.test_aer360_double import EstateDouble, runner_on  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFERENCE = os.path.join(ROOT, "reference", "estate-at-f4201382")
CLOSE = "2026-12-19"


def reference(*parts):
    with io.open(os.path.join(REFERENCE, *parts), "r", encoding="utf-8") as handle:
        return handle.read()


def frozen_record():
    with io.open(os.path.join(ROOT, "tests", "fixtures", "aer360-version-25-added.json"), "r", encoding="utf-8") as handle:
        return json.load(handle)


class TheBookAnswersCatalogVersion25(unittest.TestCase):
    """Group 1: the one question version 25 added, answered in its kind, with the version and the commit it was read at."""

    def test_what_spec_t38_read_keeps_its_record_at_its_own_commit(self):
        # Spec HRW-3: the book answers version 26 since 26 December 2026 (tests/test_the_harness_is_brought_up_to_date.py); what version 25 was stands beside it
        self.assertEqual(A.CATALOG_COMMIT_AT_VERSION_25, "f4201382")
        self.assertIn("f4201382", A.CATALOG_SOURCE_AT_VERSION_25)
        self.assertEqual(A.CATALOG_REFERENCE_AT_VERSION_25, "reference/estate-at-f4201382/")
        self.assertRegex(reference("apps", "server", "src", "services", "questioncatalog.ts"), r"CATALOG_VERSION\s*=\s*25\b")
        # what Spec T35 read stays on record beside it
        self.assertEqual(A.CATALOG_COMMIT_AT_VERSION_24, "096ae1c9")
        self.assertIn("096ae1c9", A.CATALOG_SOURCE_AT_VERSION_24)

    def test_what_version_25_added_changed_and_retired_is_on_record_and_frozen(self):
        self.assertEqual(A.ADDED_IN_V25, {"policy": ("C20",), "wallet_account": ()})
        self.assertEqual([version for version, _ in A.ADDED_BY_VERSION], [14, 15, 17, 18, 20, 21, 25])
        self.assertEqual(A.RETIRED_SINCE_V24, ())
        self.assertEqual(list(A.CHANGED_SINCE_V24), [25])
        frozen = frozen_record()
        self.assertEqual(frozen["catalog"]["version"], 25)
        self.assertEqual(frozen["catalog"]["commit"], A.CATALOG_COMMIT_AT_VERSION_25)
        self.assertEqual(frozen["catalog"]["retiredSinceVersion24"], [])
        self.assertEqual(frozen["catalog"]["addedByVersion"]["25"], {"policy": ["C20"], "wallet_account": []})
        self.assertEqual(frozen["added"]["wallet_account"], [])
        (row,) = frozen["added"]["policy"]
        self.assertEqual(row["questionId"], A.INCOMING_FLOOR_QUESTION_ID)
        self.assertEqual(row["kind"], A.kind_of("policy", "C20"))
        self.assertEqual(row["kind"], "money")
        self.assertIs(row["required"], False)
        self.assertEqual(row["wire"], A.POLICY_ANSWERS["C20"])
        self.assertEqual(frozen["answeredInTheBook"]["policy"]["C20"], A.POLICY_ANSWERS["C20"])
        # the catalogue's own header says what the version is, and the record says the same
        catalogue = reference("apps", "server", "src", "services", "questioncatalog.ts")
        self.assertIn("This version ADDS ONE QUESTION AND CHANGES NOTHING ELSE", catalogue)
        self.assertIn("questionId: INCOMING_FLOOR_QUESTION_ID, part: 'Part C — The company’s rules', kind: 'money'", catalogue)

    def test_the_questions_words_are_the_estates_own_byte_for_byte(self):
        words = reference("packages", "shared", "src", "incomingfloor.ts")
        (row,) = frozen_record()["added"]["policy"]
        self.assertIn("export const INCOMING_FLOOR_QUESTION_ID = '%s';" % A.INCOMING_FLOOR_QUESTION_ID, words)
        for said in (A.INCOMING_FLOOR_PROMPT, A.INCOMING_FLOOR_FIGURE_INSTRUCTION, A.INCOMING_FLOOR_ZERO_REFUSED, A.INCOMING_FLOOR_NONE_READ_BACK):
            self.assertIn("'%s'" % said, words, said)
        self.assertEqual(row["prompt"], A.INCOMING_FLOOR_PROMPT)
        self.assertEqual(row["figureInstruction"], A.INCOMING_FLOOR_FIGURE_INSTRUCTION)
        self.assertEqual(row["zeroRefused"], A.INCOMING_FLOOR_ZERO_REFUSED)
        self.assertEqual(row["readBackLeftEmpty"], A.INCOMING_FLOOR_NONE_READ_BACK)
        for paragraph in row["help"]:
            self.assertIn("'%s'" % paragraph, words, paragraph[:40])
        # the read-back of an amount, composed as incomingFloorReadBack composes it
        self.assertEqual(A.incoming_floor_read_back("US$5"),
                         "US$5. An arriving transfer of a digital asset this estate lists whose worth, when it is recorded, is below this amount "
                         "stands in the Spam list of the Incoming transfers page and is not recorded as a transfer in; one at this amount or above it is recorded as a transfer in. "
                         "Where no worth can be had for a transfer, it is not set aside.")
        for part in ("is below this amount ", "stands in the Spam list of the Incoming transfers page and is not recorded as a transfer in; one at this amount or above it is recorded as a transfer in. ",
                     "Where no worth can be had for a transfer, it is not set aside."):
            self.assertIn(part, words)

    def test_the_floor_is_left_empty_so_that_no_arrival_of_the_harness_is_set_aside(self):
        self.assertEqual(A.POLICY_ANSWERS["C20"], {"cents": None}, "left empty is no floor: every arrival of a listed digital asset is a transfer in, however small")
        self.assertEqual(A.answer_for("policy", {"questionId": "C20", "kind": "money", "prompt": A.INCOMING_FLOOR_PROMPT}), {"cents": None})
        question = A.question("policy", "C20")
        self.assertEqual((question.kind, question.required, question.depends_on, question.options), ("money", False, None, None))
        self.assertIsNone(A.question("wallet_account", "C20"), "nothing was added to the Account Creation Interview")
        with self.assertRaises(A.AnswerDoesNotFit):
            A.answer_for("policy", {"questionId": "C20", "kind": "single_choice", "prompt": "…"})

    def test_the_walk_serves_it_last_in_part_c(self):
        walk = [q.id for q in A.expected_walk("policy")]
        ids = [q.id for q in A.POLICY_CATALOG]
        self.assertEqual(ids[ids.index("C20") - 1], "C12D")
        self.assertEqual(ids[ids.index("C20") + 1], "D0")
        self.assertLess(walk.index("C12A"), walk.index("C20"))
        self.assertLess(walk.index("C20"), walk.index("D0"))

    def test_the_read_back_and_the_charter_are_held_to_what_the_estate_says_of_it(self):
        self.assertEqual(H.spoken_for("money", "C20", {"cents": None}), A.INCOMING_FLOOR_NONE_READ_BACK)
        self.assertEqual(H.spoken_for("money", "C20", {"cents": "500"}), A.incoming_floor_read_back("US$5"))
        self.assertEqual(H.spoken_for("money", "O1", {"cents": None}), "Left empty — no limit; the loosest possible answer.", "every other money field is read back as before")
        answers = dict(A.POLICY_ANSWERS)
        base = {"name": A.ESTATE["company"]}

        def probes(charter):
            return [f["probe"] for f in H.audit_charter("policy", dict(base, **charter), answers) if "C20" in f["probe"]]

        self.assertEqual(probes({"incomingFloor": {"usdCents": None}}), [])
        self.assertEqual(probes({"incomingFloor": {"usdCents": "500"}}), ["charter (policy): the floor for arriving transfers (C20), in US cents; null is no floor"])
        self.assertEqual(probes({}), ["charter (policy): the floor for arriving transfers (C20), in US cents; null is no floor"])
        never_asked = {qid: value for qid, value in answers.items() if qid != "C20"}
        self.assertFalse([f for f in H.audit_charter("policy", dict(base), never_asked) if "C20" in f["probe"]], "never asked, the charter is held to nothing of it")

    def test_a_question_the_book_does_not_know_still_stops_the_answer(self):
        with self.assertRaises(A.UnknownQuestion) as caught:
            A.answer_for("policy", {"questionId": "C21", "kind": "money", "prompt": "A question of a later version"})
        self.assertEqual(str(caught.exception), "the answer book has no answer for policy question C21 (money): A question of a later version")


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheDoubleAsksVersion25(unittest.TestCase):
    """Group 1 on the double: an interview begun under version 25 is asked C20, an earlier one is not, and a zero is refused at the page."""

    def test_the_double_serves_c20_from_version_25_and_not_before(self):
        self.assertIn("C20", [q.id for q in EstateDouble(catalog_version=25).catalog("policy")])
        self.assertNotIn("C20", [q.id for q in EstateDouble(catalog_version=24).catalog("policy")])
        self.assertEqual([q.id for q in EstateDouble(catalog_version=25).catalog("policy")], [q.id for q in A.POLICY_CATALOG])

    def test_s3_walks_version_25_answers_c20_and_the_auditor_reads_it_back(self):
        double = EstateDouble(catalog_version=25, close=CLOSE, holdings_usdc_cents=5000, holdings_gas_cents=1000)
        runner = runner_on(double, tempfile.mkdtemp(), invite=double.mint_founder_link())
        for station in ("S1", "S2", "S3"):
            outcome = runner.run_station(station, dict(H.STATIONS)[station])
            runner.outcomes.append(outcome)
            self.assertEqual(outcome.outcome, H.PASS, "%s: %s" % (station, outcome.line))
        given = {qid: value for qid, value, _, _ in runner.facts["answers"]["policy"]}
        self.assertEqual(given["C20"], {"cents": None})
        self.assertEqual(len(given), len(A.expected_walk("policy")), "every question the Policy Interview serves at version 25 was answered")
        lines = {line["questionId"]: line for line in runner.facts["readback"]["policy"]["lines"]}
        self.assertEqual(lines["C20"]["spoken"], A.INCOMING_FLOOR_NONE_READ_BACK)
        self.assertEqual(runner.facts["charter"]["policy"]["incomingFloor"], {"usdCents": None})
        self.assertEqual(H.audit_charter("policy", runner.facts["charter"]["policy"], given), [])

    def test_a_floor_of_zero_is_refused_at_the_page_in_the_estates_sentence(self):
        double = EstateDouble(catalog_version=25)
        with self.assertRaises(Exception) as caught:
            double.validate_value(A.question("policy", "C20"), {"cents": "0"})
        self.assertEqual(getattr(caught.exception, "code", None), "ANSWER_INVALID")
        self.assertEqual(caught.exception.body()["error"]["message"], A.INCOMING_FLOOR_ZERO_REFUSED)
        double.validate_value(A.question("policy", "C20"), {"cents": None})
        double.validate_value(A.question("policy", "C20"), {"cents": "1"})


TITLES = dict(H.STATIONS)
DECEMBER = T.DECEMBER_STATION_IDS


def estate(december_dials=None, **dials):
    """The double of the estate of 20 December, and a runner walked as far as the payees: the founder enrolled, the charter written, the people in, the funding wallet born, the book's payees approved."""
    double = EstateDouble(catalog_version=25, close=CLOSE, holdings_usdc_cents=5000, holdings_gas_cents=1000, december_dials=december_dials, **dials)
    runner = runner_on(double, tempfile.mkdtemp(), invite=double.mint_founder_link())
    for station in ("S1", "S2", "S3", "S4", "S5", "S6"):
        outcome = runner.run_station(station, TITLES[station])
        runner.outcomes.append(outcome)
        assert outcome.outcome == H.PASS, "%s: %s" % (station, outcome.line)
    return double, runner


def walk(runner, station):
    outcome = runner.run_station(station, TITLES[station])
    runner.outcomes.append(outcome)
    return outcome


def nothing_stands(double):
    """What the stations may leave on the estate: nothing of the groups, the inventory, the external wallets or a wallet's name, labels and archive."""
    december = double.december
    marks = [m for m in december.wallet_marks.values() if m["labels"] or m["archived"]]
    names = [w["name"] for w in double.pressed_wallets.values() if w["name"].startswith(T.SPARE_WALLET_NEW_NAME)]
    waiting = [c["what"] for c in december.changes.values() if c["state"] == "waiting"]
    return (december.address_groups, december.wallet_groups, december.inventory_wallets, december.providers, december.external, marks, names, waiting) == ({}, {}, {}, {}, {}, [], [], [])


class TheWordsAndTheKeyOfTheRun(unittest.TestCase):
    """Pure: the names the harness gives, the sentences it holds the estate to, and the key it makes for a run."""

    def test_every_name_the_harness_gives_is_plain_and_carries_the_runs_mark(self):
        self.assertEqual(T.plain_mark("20261220-153045-ab12"), "20261220 153045 ab12")
        for stem in (T.ADDRESS_GROUP_NAME, T.WALLET_GROUP_NAME, T.SPARE_WALLET_NEW_NAME, T.SPARE_WALLET_LABEL, T.EXTERNAL_WALLET_NAME, T.SECOND_PASSKEY_NAME, T.ESTATE_CONNECTION_NAME, T.PROVIDER_NOT_OFFERED):
            name = T.plain_name(stem, "20261220-153045-ab12")
            self.assertRegex(name, r"^[A-Za-z0-9 ]+$")
            self.assertTrue(name.endswith("20261220 153045 ab12") and name.startswith(stem))
            self.assertLessEqual(len(name), 60)
        self.assertNotEqual(T.plain_name(T.WALLET_GROUP_NAME, "20261220-153045-ab12"), T.plain_name(T.WALLET_GROUP_NAME, "20261220-153046-cd34"), "two runs never collide")
        for payee in (T.REMOVAL_PROBE_PAYEE, T.BOOK_PROBE_PAYEE):
            self.assertRegex(payee["name"], r"^[A-Za-z0-9 ]+$")

    def test_a_default_sentence_is_read_from_the_record_of_the_estates_refusals(self):
        self.assertEqual(T.refusal_sentence("CONNECTION_PROVIDER_NOT_OFFERED"), "That is not one of the places this kind of connection can be made to.")
        self.assertEqual(T.refusal_sentence("EXTERNAL_WALLET_PROOF_OTHER_ADDRESS"),
                         "This is not this wallet’s address’s signature of the message asked. If this wallet’s own key did sign, then what it signed was not the message asked, to the letter. Nothing of the wallet was changed.")
        self.assertEqual(T.refusal_sentence("ADDRESS_NOT_WHITELISTED"), "This address is not on your approved payee list. Add it to the list, or mark this payment as a one-off.")
        self.assertEqual(T.refusal_sentence("CHANGE_SIGNER_NOT_ON_ROSTER"),
                         "Changing these rules is signed by the people your charter names for it, and that list is not the same list as the one that releases a payment. Your signature was not recorded.")
        self.assertIsNone(T.refusal_sentence("NO_SUCH_CODE_OF_THE_ESTATES"))
        self.assertIsNone(T.refusal_sentence("ADDRESS_NOT_WHITELISTED", root=tempfile.mkdtemp()), "a record that cannot be read is said, never guessed")
        refusals = reference("packages", "shared", "src", "refusals.ts")
        for piece in ("'Your charter says this estate pays only the addresses on its approved list, so this ' +", "'payment cannot be made and marking it a one-off will not help. Put this address on the ' +",
                      "'list and have it approved, then pay it.',"):
            self.assertIn(piece, refusals)
            self.assertIn(piece.strip("'+, ").rstrip("'"), T.OFF_CHARTER_LIST_SENTENCE)

    def test_the_composed_sentences_are_the_reference_files_word_for_word(self):
        groups = reference("packages", "shared", "src", "groups.ts")
        tail = T.wallet_group_refusal_tail("Harness wallets 1", ["Harness addresses 1"], "0xabc", "arbitrum")
        for part in (" A wallet in a group pays only what its group holds, whatever your charter allows elsewhere. ", "So this payment is refused, and a run that carries it is not created.",
                     "This rule is your own estate’s, held by AER 360; the access platform does not hold it.", "To change that, on the Groups page, in the number of people your charter set: "):
            self.assertIn(part, tail)
            self.assertIn(part.strip(), groups)
        self.assertTrue(T.wallet_group_refusal_said("wallet 3" + tail, "Harness wallets 1", ["Harness addresses 1"], "0xABC", "arbitrum"))
        self.assertFalse(T.wallet_group_refusal_said(tail, "Harness wallets 1", ["Harness addresses 1"], "0xabc", "arbitrum"), "the wallet's own name stands first")
        self.assertFalse(T.wallet_group_refusal_said("wallet 3" + tail, "Another group", ["Harness addresses 1"], "0xabc", "arbitrum"))
        acts = reference("packages", "shared", "src", "estateacts.ts")
        self.assertIn("so no payment run can leave it, and this one was not reviewed further", acts)
        self.assertIn("AER 360 itself holds this rule. ", acts)
        self.assertIn(T.PASSKEY_REMOVED_TAIL[len(", so it signs nothing here: no sign-in, no approval and no signature. Nothing was signed. "):], acts)
        archived = "Wallet 3, “Wallet 3”, is archived since 20 December 2026 at 03:04 UTC" + T.WALLET_ARCHIVED_AT_REVIEW + "change the money rules."
        self.assertTrue(T.wallet_archived_said(archived, "3", "Wallet 3"))
        self.assertFalse(T.wallet_archived_said(archived, "4", "Wallet 3"))
        removed = "This passkey (“Olive”) was removed from this estate on 20 December 2026 at 03:04 UTC" + T.PASSKEY_REMOVED_TAIL
        self.assertTrue(T.passkey_removed_said(removed, "Olive"))
        self.assertFalse(T.passkey_removed_said(removed, "Ada"))
        inventory = reference("packages", "shared", "src", "inventory.ts")
        for which, sentence in T.INVENTORY_SENTENCES.items():
            self.assertIn("%d: '%s'," % (which, sentence), inventory)
            said = "AER 360 refused this payment by the inventory’s rule %d: %s This payment pays X. %s To pay it, do Y." % (which, sentence, T.INVENTORY_REFUSED_AT_REVIEW)
            self.assertEqual(T.inventory_rule_of(said), which)
        self.assertIsNone(T.inventory_rule_of("The access platform refused this payment."))
        incoming = reference("packages", "shared", "src", "incomingtransfers.ts")
        for said in (T.marked_sentence("spam"), T.marked_sentence("not_spam"), T.TOKEN_NOT_LISTED, T.TOKEN_NO_LONGER_LISTED, T.RAW_FIGURE_SAID):
            self.assertIn("'%s'" % said, incoming)
        self.assertIn("'%s'" % T.NO_FLOOR_SET_SAID, reference("packages", "shared", "src", "incomingfloor.ts"))
        self.assertEqual(T.spam_count_said(1234, False), "1,234")
        self.assertEqual(T.spam_count_said(1000, True), "more than 1,000")
        wire = reference("packages", "shared", "src", "wire.ts")
        for said in (T.EXTERNAL_WALLET_CONTROL_NOT_PROVEN, T.HOLDINGS_EXTERNAL_WALLETS):
            self.assertIn("'%s'" % said, wire)
        self.assertIn(T.EXTERNAL_WALLET_PROVEN_TAIL.strip(), wire)

    def test_a_key_of_the_run_signs_a_message_as_a_wallet_does_and_is_never_shown(self):
        key, other = T.RunKey(), T.RunKey()
        self.assertRegex(key.address, r"^0x[0-9a-fA-F]{40}$")
        self.assertNotEqual(key.address, other.address)
        message = "AER 360 asks the holder of this wallet to sign this message: 4f2a"
        signature = key.sign_message(message)
        self.assertRegex(signature, r"^0x[0-9a-f]{130}$")
        self.assertEqual(T.signer_of_message(message, signature), key.address)
        self.assertNotEqual(T.signer_of_message(message, other.sign_message(message)), key.address)
        self.assertNotEqual(T.signer_of_message(message + " ", signature), key.address, "another message, to the letter, is another signer")
        self.assertIsNone(T.signer_of_message(message, "0x1234"))
        self.assertNotIn(str(key._secret), repr(key))
        self.assertNotIn("%x" % key._secret, repr(key))
        # the curve itself, held to a point everybody can check: twice the generator
        self.assertEqual(T._secp_mul(2, T._SECP_G)[0], 0xC6047F9441ED7D6D3045406E95C07CD85C778E4B8CEF3CA7ABAC09B95C709EE5)

    def test_the_dry_run_prints_every_call_of_the_new_walk_and_withdraws_nothing(self):
        lines = H.dry_lines()
        for station in DECEMBER:
            self.assertTrue(any(line.startswith("%s — " % station) for line in lines), station)
        calls = [call for _, call, _ in H.DECEMBER_DRY_CALLS]
        self.assertFalse([call for call in calls if "withdraw" in call], "law 4: no station withdraws a change")
        for invoice in (T.REMOVAL_PROBE_INVOICE, T.GROUP_PROBE_INVOICE, T.ARCHIVE_PROBE_INVOICE, T.PROVIDER_PROBE_INVOICE, T.INVENTORY_PROBE_INVOICE):
            self.assertEqual(len([call for call in calls if invoice in call and call.startswith("POST /v1/sets/review ")]), 1, invoice)
        self.assertFalse([call for call in calls if call.startswith("POST /v1/sets ") or "/execute" in call or "/submit" in call], "no station creates, submits or executes a run")
        for route in (T.INCOMING_TRANSFERS_ROUTE, T.GROUPS_ROUTE, T.GROUP_CHANGES_ROUTE, T.WALLET_ACTS_ROUTE, T.PEOPLE_PASSKEYS_ROUTE, T.INVENTORY_ROUTE, T.INVENTORY_BOOKS_ROUTE, T.INVENTORY_CHANGES_ROUTE,
                      T.EXTERNAL_WALLETS_ROUTE, T.CONNECTIONS_ROUTE, T.ESTATE_CONNECTIONS_ROUTE, T.ESTATE_CONNECTION_ENTER_ROUTE):
            self.assertTrue(any(route in call for call in calls), route)
        self.assertTrue(all('"amountMinor": "%d"' % H.Runner.one_cent_minor() in call for call in calls if "/v1/sets/review" in call), "each review offers one cent")

    def test_the_incoming_transfers_are_held_to_the_specification(self):
        listed = {"id": "t1", "list": "arrived", "minedAt": "2026-12-20T01:00:00.000Z", "network": "arbitrum", "token": {"listed": True, "name": "USDC", "contract": "0xc"},
                  "amount": {"raw": False, "minor": "10000", "decimals": 6, "asset": "USDC"}, "mark": None, "floor": None, "says": ["It is recorded as a transfer in."]}
        view = {"list": "arrived", "rows": [listed], "nextCursor": None, "spam": {"count": 0, "more": False, "ceiling": 1000, "said": "0"}, "floor": {"known": True, "set": False, "sentence": T.NO_FLOOR_SET_SAID}}
        problems, words, rows = H.audit_incoming(view, "arrived", {"cents": None})
        self.assertEqual((problems, len(rows)), ([], 1))
        self.assertIn("the Arrived list", words)

        def probes(**changes):
            row = dict(listed, **{k: v for k, v in changes.items() if k not in ("spam", "floor_view")})
            changed = dict(view, rows=[row], **({"spam": changes["spam"]} if "spam" in changes else {}), **({"floor": changes["floor_view"]} if "floor_view" in changes else {}))
            return [p["probe"] for p in H.audit_incoming(changed, "arrived", {"cents": None})[0]]

        self.assertEqual(probes(network=""), ["incoming transfers (Arrived): a row that names no network (t1)"])
        self.assertEqual(probes(token={"listed": False, "name": "FreeMoney", "contract": "0xd"}, amount={"raw": True, "figure": "5", "said": T.RAW_FIGURE_SAID}, mark={"mark": "not_spam", "by": "Cora Clerk", "at": "2026-12-20T02:00:00.000Z"}),
                         ["incoming transfers (Arrived): a token the estate does not list, said by another word than the estate's (t1)"])
        self.assertEqual(probes(token={"listed": False, "name": T.TOKEN_NOT_LISTED, "contract": "0xd"}, amount={"raw": True, "figure": "5", "said": T.RAW_FIGURE_SAID}),
                         ["incoming transfers (Arrived): a row in Arrived that the rule puts in Spam (t1)"])
        self.assertEqual(probes(says=[]), ["incoming transfers (Arrived): a row that does not say where it stands and why (t1)"])
        self.assertEqual(probes(spam={"count": 3, "more": False, "ceiling": 1000, "said": "three"}), ["incoming transfers (Arrived): the count of the Spam list"])
        self.assertEqual(probes(floor_view={"known": True, "set": True, "usdCents": "500", "since": None, "sentence": "This estate’s floor is US$5."}), ["incoming transfers (Arrived): the estate holds a floor the book never set"])
        in_spam = dict(view, list="spam", rows=[dict(listed, list="spam")], spam={"count": 1, "more": False, "ceiling": 1000, "said": "1"})
        self.assertEqual([p["probe"] for p in H.audit_incoming(in_spam, "spam", {"cents": None})[0]],
                         ["incoming transfers (Spam): a transfer of a listed token in Spam with neither a person's mark nor the floor's call (t1)"])


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheWalkOnTheEstateOf20December(unittest.TestCase):
    """The whole walk on the double of the estate of 20 December: every new station passes or is skipped by name, and nothing is left on the estate."""

    @classmethod
    def setUpClass(cls):
        cls.double = EstateDouble(catalog_version=25, close=CLOSE, holdings_usdc_cents=5000, holdings_gas_cents=1000)
        cls.said = []
        cls.runner = runner_on(cls.double, tempfile.mkdtemp(), invite=cls.double.mint_founder_link(), said=cls.said)
        cls.outcomes = {o.station: o for o in cls.runner.run()}
        cls.calls_of_the_first_run = len(cls.runner.calls)

    def passed(self, station):
        outcome = self.outcomes[station]
        self.assertEqual(outcome.outcome, H.PASS, "%s: %s" % (station, outcome.line))
        return outcome.line

    def test_no_station_of_the_whole_walk_fails(self):
        # the one stop of this walk is the owner's own: the book names no SOL amount (aer360_answers.SOLANA_PAYMENT_SOL), as on every walk since Spec T29
        self.assertEqual(sorted(s for s, o in self.outcomes.items() if o.outcome in H.FAILURES), ["S7s-1"], {s: o.line for s, o in self.outcomes.items() if o.outcome in H.FAILURES})
        self.assertEqual(self.outcomes["S7s-1"].outcome, H.FAILED_PREREQUISITE)
        self.assertEqual(sorted(s for s in DECEMBER if self.outcomes[s].outcome == H.SKIPPED), ["S7c-2", "S7w-3"])

    def test_s7i_the_two_lists_are_read_and_one_item_is_marked_and_taken_back(self):
        line = self.passed("S7i-1")
        self.assertIn("the Arrived list (/v1/incoming-transfers?list=arrived): 1 row(s)", line)
        self.assertIn("the Spam list (/v1/incoming-transfers?list=spam): 1 row(s)", line)
        self.assertIn(T.NO_FLOOR_SET_SAID, line)
        line = self.passed("S7i-2")
        self.assertIn("marked spam: \"%s\"" % T.marked_sentence("spam"), line)
        self.assertIn("marked not_spam: \"%s\"" % T.marked_sentence("not_spam"), line)
        self.assertIn("incoming_transfer.marked_spam (“Incoming transfer marked spam”), incoming_transfer.marked_not_spam (“Incoming transfer marked not spam”)", line)
        self.assertEqual([self.double.december.list_of(row) for row in self.double.december.transfers], ["arrived", "spam"], "the item stands where it stood")

    def test_s7r_an_address_is_removed_by_the_count_and_its_review_is_held_to_the_estates_own_specification(self):
        line = self.passed("S7r-1")
        self.assertIn("agreed by Ada Approver and Ben Signatory, under the count of 2", line)
        self.assertIn("the register reads it removed", line)
        self.assertIn(T.REMOVED_IS_ITS_END_WORDS, line)
        row = next(a for a in self.double.addresses.values() if a["address"].lower() == H.Runner.probe_address(T.REMOVAL_PROBE_PAYEE).lower())
        self.assertEqual(row["whitelistStatus"], "removed")
        self.assertNotEqual(row["address"].lower(), self.runner.payee_address(T.PAYEES[0]["key"]).lower(), "never the owner's address")
        line = self.passed("S7r-2")
        self.assertIn("not refused: the review answered HTTP 200", line)
        self.assertIn("the run would WAIT for an approval", line)
        self.assertIn("the control, the same payment to %s's approved address" % T.BOOK_PROBE_PAYEE["name"], line)
        self.assertIn("the destination gate judged the removed address otherwise than the approved one", line)
        self.assertIn("the brief of Spec T38 expected a refusal", line)
        self.assertTrue(any("was not refused: it was made to wait" in note for note in self.runner.notes["S7r-2"]), "said loudly")

    def test_s7g_the_groups_are_made_bound_refused_at_review_and_put_back(self):
        line = self.passed("S7g")
        self.assertIn("refused", line)
        self.assertIn(T.WALLET_GROUP_DOES_NOT_HOLD_ADDRESS, line)
        self.assertIn("the Groups read, held to the specification", line)
        self.assertIn("put back: the binding of", line)
        for ended in ("the group of wallets “%s" % T.WALLET_GROUP_NAME, "the group of addresses “%s" % T.ADDRESS_GROUP_NAME):
            self.assertIn(ended, line.split("put back: ", 1)[1])

    def test_s7w_a_wallet_is_renamed_labelled_archived_and_put_back(self):
        line = self.passed("S7w-1")
        self.assertIn("renamed “%s " % T.SPARE_WALLET_NEW_NAME, line)
        self.assertIn("given its earlier name “Wallet ", line)
        self.assertIn("the wallet shows “Wallet ", line)
        line = self.passed("S7w-2")
        self.assertIn(T.WALLET_ARCHIVED, line)
        self.assertIn("brought back from the archive", line)
        self.assertIn("the wallet pays as before", line)

    def test_s7v_the_inventory_is_named_marked_refused_at_review_and_put_back(self):
        line = self.passed("S7v")
        self.assertIn("(the inventory's rule 2)", line)
        self.assertIn("AER 360 refused this payment by the inventory’s rule 1", line)
        self.assertIn("no sweep rule was written, nothing was swept and nothing was paid", line)

    def test_s7x_an_external_wallet_is_proven_by_its_own_key_and_refused_by_another(self):
        line = self.passed("S7x-1")
        self.assertIn("Control of it was proven on ", line)
        self.assertIn("the wallet removed by the estate's own road", line)
        self.assertIn("no line of it yet", line)
        line = self.passed("S7x-2")
        self.assertIn(T.EXTERNAL_WALLET_PROOF_OTHER_ADDRESS, line)
        self.assertIn("the wallet stayed unproven", line)

    def test_s7c_a_provider_not_offered_is_refused_and_the_estates_are_skipped_by_name(self):
        line = self.passed("S7c-1")
        self.assertIn("CONNECTION_PROVIDER_NOT_OFFERED: That is not one of the places this kind of connection can be made to.", line)
        self.assertEqual(self.double.december.connections, {})
        skipped = self.outcomes["S7c-2"]
        self.assertEqual(skipped.outcome, H.SKIPPED)
        self.assertIn("skipped by name: a connection takes the agreement of 2 people at each company", skipped.line)
        self.assertIn("passkeys for 1 person(s) of Harness Treasury (Harriet Founder)", skipped.line)
        self.assertEqual(self.double.december.sides, {}, "nothing was asked")

    def test_nothing_is_left_nothing_is_withdrawn_nothing_is_created_and_one_wallet_is_borne(self):
        self.assertTrue(nothing_stands(self.double))
        self.assertEqual(self.double.december.withdrawals, [], "law 4: no station withdraws a change")
        self.assertEqual(self.runner.facts["december"]["left"], [])
        self.assertEqual(len([w for w in self.double.pressed_wallets.values() if w["chain"] != T.SOLANA_CHAIN]), 1, "the one spare wallet, and no other")
        invoices = (T.REMOVAL_PROBE_INVOICE, T.GROUP_PROBE_INVOICE, T.ARCHIVE_PROBE_INVOICE, T.PROVIDER_PROBE_INVOICE, T.INVENTORY_PROBE_INVOICE)
        self.assertFalse(any(invoice in json.dumps(s, default=str) for s in self.double.sets.values() for invoice in invoices), "a review creates nothing")
        posts = [c.route for c in self.runner.calls if c.station in DECEMBER and c.route.startswith("POST")]
        self.assertEqual([r for r in posts if r == "POST /v1/sets" or r.endswith(("/execute", "/submit")) or "/approvals/" in r], [],
                         "no station of the estate of 20 December creates, submits, approves or executes a run")
        self.assertFalse([c.route for c in self.runner.calls if "/withdraw" in c.route])
        summary = "\n".join(self.runner.december_summary_lines())
        self.assertIn("The estate of 20 December (Spec T38): stations skipped by name, counted as skipped and never as passed: 2 (S7w-3, S7c-2).", summary)
        self.assertIn("every change a station made was put back by its opposite act", summary)
        self.assertIn("every change a station made was put back by its opposite act", self.runner.report())

    def test_z_a_later_run_uses_what_stands_and_olives_second_passkey_is_removed(self):
        # the second run of the same estate, on the same store: Olive Overseer was enrolled at S11 of the first, so her first passkey stands
        payees_before, wallets_before = len(self.double.payees), len(self.double.pressed_wallets)
        outcome = self.runner.station_s7w_3()
        self.assertEqual(outcome.outcome, H.PASS, outcome.line)
        self.assertIn("a sign-in with the removed passkey: refused PASSKEY_REMOVED", outcome.line)
        self.assertIn("her first passkey still signs in", outcome.line)
        self.assertIn("what still stands on the estate, by its own specification", outcome.line)
        self.assertEqual(len(self.runner.stored_key_paths(self.runner.people["olive"])), 1, "the second passkey was never written beside the first")
        self.assertEqual(len([r for r in self.double.passkeys.values() if r.get("removedAt")]), 1)
        self.assertEqual([left["station"] for left in self.runner.facts["december"]["left"]], ["S7w-3"])
        lines = {}
        for station in ("S7r-1", "S7r-2", "S7g", "S7w-1", "S7v"):
            again = getattr(self.runner, "station_%s" % station.lower().replace("-", "_"))()
            self.assertEqual(again.outcome, H.PASS, "%s: %s" % (station, again.line))
            lines[station] = again.line
        self.assertIn("stood removed, sent for approval again", lines["S7r-1"], "the address an earlier run removed is used: proposed again, approved by the count, and removed again")
        self.assertIn("the spare wallet an earlier run bore, found in the register by the id written down", lines["S7g"])
        self.assertIn("%s stands approved" % T.BOOK_PROBE_PAYEE["name"], lines["S7v"])
        self.assertEqual((len(self.double.payees), len(self.double.pressed_wallets)), (payees_before, wallets_before), "no run bears a payee or a wallet it does not need")
        self.assertTrue(nothing_stands(self.double))
        self.assertEqual(self.double.december.withdrawals, [])


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheOtherOutcomesOfTheStationsOf20December(unittest.TestCase):
    """One estate for each outcome a new station can report beside a pass: skipped by name, a finding, and what still stands when a thing cannot be put back."""

    def test_an_estate_before_the_wave_skips_every_one_by_name_and_never_passes_one(self):
        double = EstateDouble(catalog_version=24, close=CLOSE, holdings_usdc_cents=5000, holdings_gas_cents=1000)
        runner = runner_on(double, tempfile.mkdtemp(), invite=double.mint_founder_link())
        for station in ("S1", "S2", "S3", "S4", "S5", "S6"):
            walk(runner, station)
        for station in DECEMBER:
            outcome = walk(runner, station)
            self.assertEqual(outcome.outcome, H.SKIPPED, "%s: %s" % (station, outcome.line))
            self.assertIn("skipped by name", outcome.line)
        self.assertIn("the estate answers no such road (GET /v1/groups", runner.outcomes[-9].line)

    def test_an_empty_list_skips_the_mark_by_name(self):
        double, runner = estate(december_dials={"incoming": "none"})
        self.assertEqual(walk(runner, "S7i-1").outcome, H.PASS)
        outcome = walk(runner, "S7i-2")
        self.assertEqual(outcome.outcome, H.SKIPPED, outcome.line)
        self.assertEqual(outcome.line, T.NO_INCOMING_TRANSFER_SENTENCE % "the Arrived list holds no item on its first page")

    def test_a_mark_the_actions_page_does_not_show_is_a_finding_and_the_item_is_still_taken_back(self):
        double, runner = estate(december_dials={"mark_not_on_actions": True})
        walk(runner, "S7i-1")
        outcome = walk(runner, "S7i-2")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertTrue(any("is not read back on the Actions page" in f.probe for f in runner.findings))
        self.assertEqual([double.december.list_of(row) for row in double.december.transfers], ["arrived", "spam"])

    def test_a_count_the_harnesss_people_cannot_meet_skips_the_station_by_name_and_asks_nothing(self):
        double, runner = estate()
        double.change_threshold = double.whitelist_threshold = 4
        for station in ("S7r-1", "S7g", "S7w-1", "S7w-2", "S7v"):
            outcome = walk(runner, station)
            self.assertEqual(outcome.outcome, H.SKIPPED, "%s: %s" % (station, outcome.line))
            self.assertIn("takes the agreement of 4 people by the estate's own word, and the harness holds sessions for 3 person(s) beside the one who asks", outcome.line)
        self.assertEqual(double.december.changes, {}, "nothing was asked")

    def test_a_removal_the_register_does_not_record_and_a_removed_address_passed_as_approved_are_findings(self):
        double, runner = estate(december_dials={"removal_not_recorded": True})
        outcome = walk(runner, "S7r-1")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertTrue(any(f.probe == "the register does not read the removed address as removed" for f in runner.findings))
        self.assertEqual(walk(runner, "S7r-2").outcome, H.SKIPPED, "no address stands removed")
        double, runner = estate(december_dials={"removed_address_passes": True})
        self.assertEqual(walk(runner, "S7r-1").outcome, H.PASS)
        outcome = walk(runner, "S7r-2")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertTrue(any(f.probe == "a removed address was not judged as an address off the approved list" for f in runner.findings))
        self.assertIn("the two destination gates differ, but the review of the removed address asks no approval", outcome.line)

    def test_a_removed_address_counted_as_approved_is_a_finding_though_the_review_states_an_approval_count(self):
        """The security reading of pull request 38, finding 2: an approval count alone cannot tell a removed address from an approved one; the destination gate is judged, against a control."""
        double, runner = estate(december_dials={"removed_address_counted_approved": True})
        self.assertEqual(walk(runner, "S7r-1").outcome, H.PASS)
        outcome = walk(runner, "S7r-2")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertTrue(any(f.probe == "a removed address was not judged as an address off the approved list" for f in runner.findings), [f.probe for f in runner.findings])
        removed, control = [json.loads(c.text) for c in runner.calls if c.station == "S7r-2" and c.route == "POST /v1/sets/review"]
        self.assertEqual((removed["approval"]["approvalsRequired"], control["approval"]["approvalsRequired"]), (1, 1), "the estate states a count for the removed address as for any run")
        self.assertEqual(H.gate_of(removed, T.DESTINATION_GATE), H.gate_of(control, T.DESTINATION_GATE), "and its destination gate says of it what it says of an approved address")
        self.assertIn("the destination gate says of the removed address exactly what it says of an approved one", outcome.line)
        self.assertNotIn("the run would WAIT for an approval", outcome.line)
        self.assertFalse(runner.notes.get("S7r-2"), "no note says the run was made to wait")
        self.assertFalse(any(invoice in json.dumps(s, default=str) for s in double.sets.values() for invoice in (T.REMOVAL_PROBE_INVOICE, T.REMOVAL_CONTROL_INVOICE)), "neither review creates anything")

    def test_the_removed_address_is_told_from_an_approved_one_by_the_destination_gate_of_a_control(self):
        double, runner = estate()
        self.assertEqual(walk(runner, "S7r-1").outcome, H.PASS)
        outcome = walk(runner, "S7r-2")
        self.assertEqual(outcome.outcome, H.PASS, outcome.line)
        removed, control = [(c.sent, json.loads(c.text)) for c in runner.calls if c.station == "S7r-2" and c.route == "POST /v1/sets/review"]
        probe = next(a for a in double.addresses.values() if a["address"].lower() == H.Runner.probe_address(T.BOOK_PROBE_PAYEE).lower())
        self.assertEqual(probe["whitelistStatus"], "whitelisted", "the control is an address that stands approved: the harness's own, derived, never paid")
        self.assertEqual(control[0]["pays"], [dict(removed[0]["pays"][0], payeeAddressId=probe["id"], invoiceRef=T.REMOVAL_CONTROL_INVOICE)], "the same payment of one cent, to the approved address")
        self.assertNotEqual(H.gate_of(removed[1], T.DESTINATION_GATE)["evidence"], H.gate_of(control[1], T.DESTINATION_GATE)["evidence"])
        self.assertIn("the control, the same payment to %s's approved address %s" % (T.BOOK_PROBE_PAYEE["name"], H.Runner.probe_address(T.BOOK_PROBE_PAYEE)), outcome.line)
        self.assertIn("the destination gate judged the removed address otherwise than the approved one, and the run would WAIT for an approval", outcome.line)
        self.assertIn("nothing created and nothing paid; of the control: nothing created and nothing paid", outcome.line)
        self.assertFalse(any(T.REMOVAL_CONTROL_INVOICE in json.dumps(s, default=str) for s in double.sets.values()))
        # two gates are compared with each payment's own address and payee's name taken out, so that naming the destination is no difference
        said = lambda evidence, record: H.Runner.destination_gate_said(H.Answer("POST", "/v1/sets/review", 200, {}, json.dumps({"gates": [{"gate": T.DESTINATION_GATE, "passed": True, "refusals": [], "evidence": evidence}]}), 0), record)  # noqa: E731
        self.assertEqual(said("1 on the approved list (Harness removal probe at 0xAbC), 0 one-off", {"name": "Harness removal probe", "address": "0xabc"}),
                         said("1 on the approved list (Harness book probe at 0xDEF), 0 one-off", {"name": "Harness book probe", "address": "0xdef"}))
        self.assertIsNone(H.Runner.destination_gate_said(H.Answer("POST", "/v1/sets/review", 200, {}, json.dumps({"gates": []}), 0), {}))

    def test_a_removed_address_that_was_not_refused_is_not_judged_without_a_control_and_is_skipped_by_name(self):
        double, runner = estate()
        self.assertEqual(walk(runner, "S7r-1").outcome, H.PASS)
        runner.approved_probe_payee = lambda station, founder, spec: (None, "no payee of the harness's own could be approved in this test")
        outcome = walk(runner, "S7r-2")
        self.assertEqual(outcome.outcome, H.SKIPPED, outcome.line)
        self.assertTrue(outcome.line.startswith(T.NO_CONTROL_SENTENCE % "no payee of the harness's own could be approved in this test"), outcome.line)
        self.assertEqual(len([c for c in runner.calls if c.station == "S7r-2" and c.route == "POST /v1/sets/review"]), 1, "the control was not offered")
        self.assertFalse([f for f in runner.findings if f.station == "S7r-2"])

    def test_a_group_that_refuses_nothing_is_a_finding_and_the_groups_are_put_back(self):
        double, runner = estate(december_dials={"group_refusal_missing": True})
        outcome = walk(runner, "S7g")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertTrue(any(T.WALLET_GROUP_DOES_NOT_HOLD_ADDRESS in f.probe for f in runner.findings))
        self.assertTrue(nothing_stands(double))

    def test_a_station_that_fails_part_way_still_puts_back_what_it_made(self):
        double, runner = estate()
        asked = double.december.ask_group_change

        def refuses_the_binding(headers, body):
            if (body or {}).get("kind") == "binding.make":
                raise double.december.Refusal("GROUP_CHANGE_NOT_POSSIBLE", "This change cannot be made as the estate’s groups stand. Nothing was changed.")
            return asked(headers, body)

        double.december.ask_group_change = refuses_the_binding
        outcome = walk(runner, "S7g")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertIn("was not carried out, so the review was not offered", outcome.line)
        self.assertIn("put back: ", outcome.line)
        self.assertTrue(nothing_stands(double), "the two groups, the address and the wallet put in them were put back")
        self.assertEqual(double.december.withdrawals, [])

    def test_a_group_that_cannot_be_ended_is_said_as_what_still_stands(self):
        double, runner = estate(december_dials={"group_end_refused": True})
        outcome = walk(runner, "S7g")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        left = runner.facts["december"]["left"]
        self.assertEqual(len(left), 2, left)
        self.assertTrue(all("ended was NOT carried out" in item["what"] for item in left))
        self.assertEqual([g["members"] for g in list(double.december.wallet_groups.values()) + list(double.december.address_groups.values())], [[], []], "emptied, and standing")
        self.assertIn("WHAT STILL STANDS ON THE ESTATE (Spec T38, law 2)", "\n".join(runner.december_summary_lines()))

    def test_an_archive_that_refuses_nothing_is_a_finding_and_one_that_cannot_be_undone_is_what_still_stands(self):
        double, runner = estate(december_dials={"archive_not_enforced": True})
        outcome = walk(runner, "S7w-2")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertTrue(any(T.WALLET_ARCHIVED in f.probe for f in runner.findings))
        self.assertTrue(nothing_stands(double))
        double, runner = estate(december_dials={"return_refused": True})
        outcome = walk(runner, "S7w-2")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertTrue(any("brought back from the archive was NOT carried out" in item["what"] for item in runner.facts["december"]["left"]))

    def test_an_inventory_that_refuses_nothing_is_a_finding_and_the_name_and_the_mark_are_put_back(self):
        double, runner = estate(december_dials={"inventory_not_enforced": True})
        outcome = walk(runner, "S7v")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertEqual(len([f for f in runner.findings if T.INVENTORY_RULE_REFUSED in f.probe]), 2)
        self.assertTrue(nothing_stands(double))

    def test_a_proof_by_another_key_that_is_accepted_is_a_finding_and_a_closed_register_skips_by_name(self):
        double, runner = estate(december_dials={"other_key_proves": True})
        walk(runner, "S7x-1")
        outcome = walk(runner, "S7x-2")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertEqual(double.december.external, {}, "the wallet was removed all the same")
        double, runner = estate(december_dials={"external_closed": True})
        outcome = walk(runner, "S7x-1")
        self.assertEqual(outcome.outcome, H.SKIPPED, outcome.line)
        self.assertIn("no external wallet can be added: The register of external wallets is closed on this deployment.", outcome.line)
        self.assertEqual(walk(runner, "S7x-2").outcome, H.SKIPPED)

    def test_a_provider_not_offered_that_is_saved_is_a_finding_that_names_what_stands(self):
        double, runner = estate(december_dials={"provider_not_refused": True})
        outcome = walk(runner, "S7c-1")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertTrue(any("stands after a probe that should have been refused" in item["what"] for item in runner.facts["december"]["left"]))

    def test_a_removed_passkey_that_still_signs_in_is_a_finding(self):
        double, runner = estate(december_dials={"removed_passkey_signs": True})
        runner.bring_in("S11", runner.people["olive"], "viewer")
        outcome = walk(runner, "S7w-3")
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertTrue(any(f.probe == "a sign-in with the removed passkey was not refused as the specification says" for f in runner.findings))

    def test_the_second_passkey_is_walked_once_for_an_estate_and_no_later_run_leaves_another_credential(self):
        """The security reading of pull request 38, finding 4: each run of S7w-3 left one more credential at the access platform, which no road removes."""
        double, runner = estate()
        runner.bring_in("S11", runner.people["olive"], "viewer")
        first = walk(runner, "S7w-3")
        self.assertEqual(first.outcome, H.PASS, first.line)
        self.assertIn("the one credential this station leaves on an estate", first.line)
        credentials, invites = sorted(double.credentials), len(double.invites)
        # a later run of the same estate, with a mark of its own
        runner.run_stamp = "20261221-090000-ab12"
        again = walk(runner, "S7w-3")
        self.assertEqual(again.outcome, H.SKIPPED, again.line)
        self.assertEqual((sorted(double.credentials), len(double.invites)), (credentials, invites), "no further invitation was minted, and no further credential stands at the access platform")
        self.assertEqual(len([c for c in runner.calls if c.station == "S7w-3" and c.route == "POST /v1/invites"]), 1, "minted once, by the first run that walked the station")
        self.assertTrue(again.line.startswith("skipped by name: an earlier run of this estate left a credential at the access platform under the harness's own name for a second passkey"), again.line)
        self.assertIn("the invitation “%s " % T.SECOND_PASSKEY_NAME, again.line)
        self.assertIn("(redeemed)", again.line)
        self.assertIn("no further invitation was minted and no second passkey was enrolled", again.line)
        self.assertEqual(len([r for r in double.passkeys.values() if r.get("removedAt")]), 1, "the one second passkey, removed by the first run")
        self.assertEqual([left["station"] for left in runner.facts["december"]["left"]], ["S7w-3"], "said once, by the run that left it")
        self.assertIn("stations skipped by name, counted as skipped and never as passed: 1 (S7w-3)", "\n".join(runner.december_summary_lines()))
        # a register that cannot be read is no proof that none stands: nothing is minted then either
        double, runner = estate()
        runner.bring_in("S11", runner.people["olive"], "viewer")
        request = runner.request
        runner.request = lambda person, method, path, *rest, **more: (H.Answer(method, path, 503, {}, "", 0) if (method, path) == ("GET", "/v1/invites") else request(person, method, path, *rest, **more))
        unread = walk(runner, "S7w-3")
        self.assertEqual(unread.outcome, H.SKIPPED, unread.line)
        self.assertIn("the invitation register could not be read (HTTP 503)", unread.line)
        self.assertFalse([c for c in runner.calls if c.station == "S7w-3" and c.route == "POST /v1/invites"])

    def test_a_connection_between_two_estates_is_walked_where_the_second_company_has_its_people(self):
        double, runner = estate()
        runner.bring_in_the_treasury("S7")
        t = runner.for_treasury()
        minted = t.request(t.people["harriet"], "POST", "/v1/invites", {"displayName": A.PEOPLE["ada"].name, "email": A.PEOPLE["ada"].email, "role": "author"}, "S7")
        self.assertTrue(minted.ok, minted.text)
        self.assertTrue(t.enrol_by_invite(t.people["ada"], minted.json["url"], "S7").ok)
        outcome = walk(runner, "S7c-2")
        self.assertEqual(outcome.outcome, H.PASS, outcome.line)
        # (Spec HRW-13) the Treasury is born with one person who may change its rules, so one of its people agrees for it, and Harness Holdings' two for theirs
        self.assertIn("Harness Treasury agreed by Ada Approver (", outcome.line)
        self.assertIn("Harness Holdings Pty Ltd agreed by Ada Approver and Ben Signatory (", outcome.line)
        self.assertIn("read back at Harness Holdings Pty Ltd: connected, the other estate Harness Treasury", outcome.line)
        self.assertIn("ended by Harness Holdings Pty Ltd, and read back as ended on both", outcome.line)
        sides = list(double.december.sides.values()) + list(double.treasury.december.sides.values())
        self.assertEqual([s["state"] for s in sides], ["ended", "ended"])
        self.assertEqual(double.december.withdrawals + double.treasury.december.withdrawals, [], "a word is never withdrawn")
        # law 11: the word between the two estates is a secret — it is in no call the harness recorded and nowhere in the report
        word = next(c["body"]["word"] for c in double.treasury.calls if c["path"] == T.ESTATE_CONNECTION_ENTER_ROUTE)
        self.assertGreater(len(word), 12)
        self.assertNotIn(word, runner.report())
        self.assertNotIn(word, json.dumps([[c.sent, c.text] for c in runner.calls], default=str))
        self.assertNotIn(word, json.dumps(runner.evidence, default=str))


class TheDoubleHoldsAPasskeysMarkAsEachRoadOfTheReferenceDoes(unittest.TestCase):
    """
    The security reading of pull request 38, finding 5: the double refused a challenge older than a passkey's last use on every agreeing road,
    where the reference files hold the mark forward on two of them and write it unheld on three. The double is each road as its file is.
    """

    HELD = "if (issuedAt <= stored.lastAuthAtMs) throw used();"
    UNHELD = "lastAuthAtMs: BigInt(body.issuedAtMs)"

    def test_the_reference_files_say_which_roads_hold_the_mark_forward_and_the_double_names_them_so(self):
        from tests import estate_of_20_december_double as DEC
        roads = {"estate.act": "estateacts.ts", "inventory.change": "inventory.ts", "groups.change": "groups.ts", "payees.address_removal": "payees.ts", "connections.add": "connections.ts"}
        self.assertEqual(sorted(DEC.DecemberEstate.MARK_HELD_FORWARD + DEC.DecemberEstate.MARK_WRITTEN_WHATEVER_STANDS), sorted(roads), "every agreeing road is one or the other")
        for purpose in DEC.DecemberEstate.MARK_HELD_FORWARD:
            text = reference("apps", "server", "src", "routes", roads[purpose])
            self.assertIn(self.HELD, text, roads[purpose])
            self.assertIn("lt(webauthnCredentials.lastAuthAtMs, issuedAt)", text, roads[purpose])
            self.assertNotIn(self.UNHELD, text, roads[purpose])
        for purpose in DEC.DecemberEstate.MARK_WRITTEN_WHATEVER_STANDS:
            text = reference("apps", "server", "src", "routes", roads[purpose])
            self.assertIn(self.UNHELD, text, roads[purpose])
            self.assertNotIn("stored.lastAuthAtMs", text, "%s reads the mark nowhere before it writes it" % roads[purpose])
        self.assertIn("await verifyConnectionSignature(ctx, press, request.body);", reference("apps", "server", "src", "routes", "estateconnections.ts"), "a connection between estates is signed by the connections' own verifier")
        self.assertIn("moved the mark BACKWARDS", reference("apps", "server", "src", "routes", "inventory.ts"), "the estate's own account of the shape, at its repair")

    @unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
    def test_an_older_challenge_that_is_still_fresh_is_taken_on_the_groups_road_and_refused_on_the_inventorys(self):
        double, runner = estate()
        founder, ada = runner.people["harriet"], runner.people["ada"]
        mark = lambda: next(row for row in double.passkeys.values() if row["credentialId"] == ada.credential_id)["lastAuthAtMs"]  # noqa: E731

        def the_older_after_the_newer(asks, options_route, agree_route):
            """Two changes wait; Ada is given a challenge for each, answers the NEWER first and then the older, which is still fresh. (No station does this: law 5.)"""
            first, second = [runner.request(founder, "POST", path, body, "test").json["change"]["id"] for path, body in asks]
            older = runner.request(ada, "POST", options_route % first, {}, "test").json
            newer = runner.request(ada, "POST", options_route % second, {}, "test").json
            self.assertLess(older["issuedAtMs"], newer["issuedAtMs"])
            answers = []
            for change_id, opened in ((second, newer), (first, older)):
                body = {"issuedAtMs": opened["issuedAtMs"], "response": runner.assertion_for(ada, str(opened["options"]["challenge"]), "test")}
                answers.append(runner.request(ada, "POST", agree_route % change_id, body, "test", retry=False))
            self.assertTrue(answers[0].ok, answers[0].text)
            return older["issuedAtMs"], newer["issuedAtMs"], answers[1]

        # routes/groups.ts writes the mark whatever stands: the older challenge is taken, and the mark moves BACKWARDS
        older, newer, answer = the_older_after_the_newer(
            [(T.GROUP_CHANGES_ROUTE, {"kind": "address_group.make", "name": name}) for name in ("Mark one", "Mark two")], T.GROUP_CHANGE_AGREE_OPTIONS_ROUTE, T.GROUP_CHANGE_AGREE_ROUTE)
        self.assertTrue(answer.ok, "the reference's groups road takes an older challenge that is still fresh: %s" % answer.text)
        self.assertEqual(mark(), older, "and writes its moment as the passkey's last use, behind the newer one already used (%d)" % newer)
        # routes/inventory.ts holds the mark forward: the older challenge is refused as used, and the mark stands
        payees = [p["id"] for p in double.payees.values()][:2]
        older, newer, answer = the_older_after_the_newer(
            [(T.INVENTORY_CHANGES_ROUTE, {"kind": "provider_mark_put", "payeeId": payee}) for payee in payees], T.INVENTORY_CHANGE_AGREE_OPTIONS_ROUTE, T.INVENTORY_CHANGE_AGREE_ROUTE)
        self.assertEqual((answer.ok, (answer.refusal or {}).get("code"), ((answer.refusal or {}).get("detail") or {}).get("cause")), (False, "STEP_UP_STALE", "challenge already used"), answer.text)
        self.assertEqual(mark(), newer, "the mark moves forward only")


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheTailsAgreeOnlyToWhatTheHarnessAsked(unittest.TestCase):
    """
    The security reading of pull request 38, finding 1: a putting-back tail agrees to a waiting change only where the harness itself asked it,
    known by the id the estate gave it. One person with one author's session cannot meet the charter's count of two alone; a change they ask
    on the harness's own wallet, groups, payee or passkey is named under WHAT STILL STANDS ON THE ESTATE and left alone, and the harness's
    people's passkeys are never its missing agreements.
    """

    def asked_by_somebody_else(self, double, runner, path, body):
        """Cora Clerk, with her one session, asks a change the harness did not ask: it waits on the charter's count of two."""
        answer = runner.request(runner.people["cora"], "POST", path, body, "test")
        self.assertTrue(answer.ok, answer.text)
        change = double.december.changes[answer.json["change"]["id"]]
        self.assertEqual((change["state"], change["approvalsRequired"], change["agreed"]), ("waiting", 2, []))
        return change["id"]

    def held_left_alone(self, double, runner, change_id, station, outcome):
        change = double.december.changes[change_id]
        self.assertEqual((change["state"], change["agreed"]), ("waiting", []), "nobody of the harness agreed to a change the harness did not ask: %s" % outcome.line)
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        named = [item for item in runner.facts["december"]["left"] if change_id in item["what"]]
        self.assertEqual([item["station"] for item in named], [station], "named once for its station, though the tail runs at the station's head and at its end")
        self.assertIn(T.NOT_THE_HARNESSS_CHANGE_WORDS, named[0]["what"])
        self.assertTrue(any(change_id in f.probe and f.probe.startswith("what still stands on the estate: ") for f in runner.findings))
        summary = "\n".join(runner.december_summary_lines())
        self.assertIn("WHAT STILL STANDS ON THE ESTATE (Spec T38, law 2)", summary)
        self.assertIn(change_id, summary)
        self.assertEqual(double.december.withdrawals, [], "and nobody withdrew it")

    def test_a_change_of_the_spare_wallet_somebody_else_asked_is_named_and_never_agreed_to(self):
        double, runner = estate()
        self.assertEqual(walk(runner, "S7w-1").outcome, H.PASS)  # the spare wallet is borne, and nothing stands on it
        spare = runner.facts["december"]["spare"]
        change_id = self.asked_by_somebody_else(double, runner, T.WALLET_ARCHIVE_ROUTE % spare["walletId"], {})
        outcome = walk(runner, "S7w-1")
        self.held_left_alone(double, runner, change_id, "S7w-1", outcome)
        self.assertIsNone(double.december.wallet_marks[spare["walletId"]]["archived"])
        self.assertIn("renamed “%s " % T.SPARE_WALLET_NEW_NAME, outcome.line, "the station's own changes were asked, agreed and put back as before")
        self.assertIn("the wallet shows “Wallet ", outcome.line)

    def test_a_change_of_the_groups_whose_words_carry_the_harnesss_name_is_named_and_never_agreed_to(self):
        double, runner = estate()
        name = "%s of somebody else" % T.ADDRESS_GROUP_NAME
        change_id = self.asked_by_somebody_else(double, runner, T.GROUP_CHANGES_ROUTE, {"kind": "address_group.make", "name": name})
        outcome = walk(runner, "S7g")
        self.held_left_alone(double, runner, change_id, "S7g", outcome)
        self.assertIn("put back: the binding of", outcome.line, "the station's own groups were made, bound and put back as before")
        self.assertEqual((double.december.address_groups, double.december.wallet_groups), ({}, {}), "and the group somebody else asked for was never made")

    def test_a_change_of_the_inventory_whose_words_name_the_harnesss_payee_is_named_and_never_agreed_to(self):
        double, runner = estate()
        self.assertEqual(walk(runner, "S7v").outcome, H.PASS)  # the probe payee is made and the spare wallet borne, and nothing stands
        payee = next(p for p in double.payees.values() if p["displayName"] == T.BOOK_PROBE_PAYEE["name"])
        change_id = self.asked_by_somebody_else(double, runner, T.INVENTORY_CHANGES_ROUTE, {"kind": "provider_mark_put", "payeeId": payee["id"]})
        outcome = walk(runner, "S7v")
        self.held_left_alone(double, runner, change_id, "S7v", outcome)
        self.assertEqual((double.december.inventory_wallets, double.december.providers), ({}, {}), "the station's own name and mark were put back, and the mark somebody else asked for was never put")
        # by the whole name and never by a part of one: a sentence about another wallet whose name only begins alike names nothing of the harness's
        spare = runner.facts["december"]["spare"]
        before = len(runner.facts["december"]["left"])
        other = {"id": "another", "kind": "sweep_rule_written", "state": "waiting", "askedBy": "Cora Clerk", "what": "a sweep rule from the wallet “%s0” into the wallet “Wallet 99”" % spare["name"]}
        read = runner.read_inventory
        runner.read_inventory = lambda station, founder, why: (lambda answer, view: (answer, dict(view, waiting=list(view.get("waiting") or []) + [other])))(*read(station, founder, why))
        runner.put_the_inventory_back("S7v", runner.people["harriet"], spare, {"name": T.BOOK_PROBE_PAYEE["name"], "payee_id": payee["id"]})
        self.assertEqual(len(runner.facts["december"]["left"]), before, "“%s0” is not “%s”" % (spare["name"], spare["name"]))

    def test_a_removal_of_a_passkey_somebody_else_asked_is_named_and_never_agreed_to(self):
        double, runner = estate()
        founder, olive = runner.people["harriet"], runner.people["olive"]
        runner.bring_in("S11", olive, "viewer")
        # a second passkey under the harness's own name that an earlier run enrolled and left standing
        display = runner.name_for(T.SECOND_PASSKEY_NAME)
        minted = runner.request(founder, "POST", "/v1/invites", {"displayName": display, "email": olive.email, "role": "viewer"}, "test")
        second = H.Person(olive.spec)
        second.in_memory_only = True
        self.assertTrue(runner.enrol_by_invite(second, minted.json["url"], "test").ok)
        _, rows, _ = runner.read_people_passkeys("test", founder, "the passkey just enrolled")
        row = next(r for r in rows if r["label"] == display)
        change_id = self.asked_by_somebody_else(double, runner, T.PEOPLE_PASSKEY_REMOVE_ROUTE % row["id"], {})
        outcome = walk(runner, "S7w-3")
        self.held_left_alone(double, runner, change_id, "S7w-3", outcome)
        self.assertIn("has a removal waiting that the harness did not ask: left alone", outcome.line)
        self.assertEqual(len([c for c in double.december.changes.values() if c["subject"] == ("passkey", row["id"])]), 1, "and no second removal of it was asked beside the one that waits")

    def test_a_change_the_harness_asked_and_could_not_see_to_its_end_is_known_to_the_next_run_by_its_id(self):
        double, runner = estate()
        self.assertEqual(walk(runner, "S7w-1").outcome, H.PASS)
        spare, founder = runner.facts["december"]["spare"], runner.people["harriet"]
        written = os.path.join(runner.estate_dir, T.ASKED_CHANGES_FILE)
        with io.open(written, "r", encoding="utf-8") as handle:
            self.assertEqual(json.load(handle)["changes"], {}, "a change that was carried out is taken off again")
        # a run that asks the archiving and ends before anybody is asked to agree
        runner.agree_to_the_count = lambda station, what, *rest, **more: {"what": what, "agreed": [], "refused": [], "waits": True, "done": False, "last": None, "said": []}
        asked = runner.act_change("S7w-2", founder, "the spare wallet archived", T.WALLET_ARCHIVE_ROUTE % spare["walletId"], {})
        del runner.agree_to_the_count
        self.assertTrue(asked["waits"] and asked["id"])
        with io.open(written, "r", encoding="utf-8") as handle:
            on_file = json.load(handle)
        self.assertEqual({change_id: entry["family"] for change_id, entry in on_file["changes"].items()}, {asked["id"]: T.ASKED_WALLET_ACTS}, "written down the moment it was asked, before anybody agreed")
        self.assertIn("no key is in this file", on_file["what"])
        self.assertEqual(os.stat(written).st_mode & 0o077, 0, "beside the passkeys, for the owner alone")
        # the next run holds nothing in memory: it knows the change by the id written down, agrees to it to its end, and undoes it by its opposite
        runner.facts["december"]["asked"] = None
        outcome = walk(runner, "S7w-2")
        self.assertEqual(outcome.outcome, H.PASS, outcome.line)
        self.assertIn("a change of the spare wallet the harness asked that still waited", outcome.line)
        self.assertEqual(double.december.changes[asked["id"]]["state"], "carried_out")
        self.assertEqual(len(double.december.changes[asked["id"]]["agreed"]), 2)
        self.assertTrue(nothing_stands(double))
        self.assertEqual(runner.facts["december"]["left"], [])
        with io.open(written, "r", encoding="utf-8") as handle:
            self.assertEqual(json.load(handle)["changes"], {})


if __name__ == "__main__":
    unittest.main()
