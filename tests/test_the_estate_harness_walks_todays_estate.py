"""
Spec T35 (13 December 2026): the estate harness walks today's estate, whole — AER 360 version 0.170, catalog version 24, as the session copied
the estate's code and specifications at aeredium/AERAccounts main 096ae1c9 to reference/estate-at-096ae1c9/.

WRITTEN WITHOUT BEING RUN. The doorway refused every Python command of this build (rule 189), so these tests were read back by eye and never
executed by the builder; the pull request says so at its head. They are in three parts: the book and the pure judges, which need no estate; the
reader of the estate's table of actions, held against the dated record and against the double's own second reading of it; and the walk on the
double of today's estate (EstateDouble(catalog_version=24)), one test for each outcome each changed or new station can report.
"""
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aer360_actions as ACT  # noqa: E402
import aer360_answers as A  # noqa: E402
import aer360_harness as H  # noqa: E402
import aer360_passkey as PK  # noqa: E402
import aer360_tables as T  # noqa: E402
from tests.test_aer360_double import EstateDouble, runner_on  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFERENCE = os.path.join(ROOT, "reference", "estate-at-096ae1c9")
CLOSE = "2026-12-12"
TODAY_STATIONS = ("S7p-1", "S7p-2", "S7h", "S7t-1", "S7t-2")


def reference(*parts):
    with io.open(os.path.join(REFERENCE, *parts), "r", encoding="utf-8") as handle:
        return handle.read()


class TheBookAnswersCatalogVersion24(unittest.TestCase):
    """Group 1: every question of version 24, each in its kind, with the version and the commit it was read at."""

    def test_the_version_answered_is_the_version_read_at_the_commit(self):
        # Spec T38: the book has since read version 25 at f4201382; what this spec read, version 24 at 096ae1c9, keeps its record beside it
        self.assertEqual((A.CATALOG_VERSION_ANSWERED, A.CATALOG_VERSION_READ, A.CATALOG_COMMIT), (26, 26, "9d347790"))
        self.assertEqual(A.CATALOG_COMMIT_AT_VERSION_24, "096ae1c9")
        self.assertIn("096ae1c9", A.CATALOG_SOURCE_AT_VERSION_24)
        self.assertRegex(reference("apps", "server", "src", "services", "questioncatalog.ts"), r"CATALOG_VERSION\s*=\s*24\b")

    def test_what_each_version_added_is_on_record_and_frozen(self):
        self.assertEqual(A.ADDED_IN_V17["policy"], ("DP1", "DP2", "DP3", "A8D"))
        self.assertEqual(A.ADDED_IN_V18["policy"], ("PS1",))
        self.assertEqual(A.ADDED_IN_V21["policy"], ("C9C",))
        self.assertEqual([version for version, _ in A.ADDED_BY_VERSION], [14, 15, 17, 18, 20, 21, 25])  # Spec T38: and version 25
        self.assertEqual(A.RETIRED_SINCE_V20, ())
        with io.open(os.path.join(ROOT, "tests", "fixtures", "aer360-versions-21-to-24.json"), "r", encoding="utf-8") as handle:
            frozen = json.load(handle)
        self.assertEqual(frozen["catalog"]["version"], 24)
        self.assertEqual(frozen["catalog"]["commit"], A.CATALOG_COMMIT_AT_VERSION_24)
        self.assertEqual(frozen["catalog"]["retiredSinceVersion20"], [])
        added = {row["questionId"]: row for row in frozen["added"]["policy"]}
        self.assertEqual(sorted(added), sorted(A.ADDED_IN_V17["policy"] + A.ADDED_IN_V18["policy"] + A.ADDED_IN_V21["policy"]))
        for qid, row in added.items():
            self.assertEqual(row["kind"], A.kind_of("policy", qid), qid)
        words = reference("apps", "server", "src", "services", "questioncatalog.words.ts")
        for qid in ("DP1", "DP2", "DP3", "A8D"):
            self.assertIn(added[qid]["prompt"], words, "%s's sentence is the catalogue's own, byte for byte" % qid)

    def test_the_walk_carries_the_departments_the_principals_and_each_persons_department(self):
        walk = [q.id for q in A.expected_walk("policy")]
        for earlier, later in (("A5", "DP1"), ("DP1", "DP2"), ("DP2", "DP3"), ("DP3", "PS1"), ("PS1", "A8"), ("A8", "A8D"), ("C9", "C9B")):
            self.assertLess(walk.index(earlier), walk.index(later), "%s before %s" % (earlier, later))
        self.assertNotIn("C9C", walk, "served only behind C9B's Yes, which the book does not give")
        self.assertEqual(A.POLICY_ANSWERS["DP1"], {"count": 1})
        self.assertEqual(A.POLICY_ANSWERS["DP2"], {"entries": [{"name": "Operations"}]})
        self.assertEqual(A.POLICY_ANSWERS["DP3"], {"choices": ["Operations"]})
        self.assertEqual([e["department"] for e in A.POLICY_ANSWERS["A8D"]["entries"]], ["Operations"] * 4)
        self.assertEqual([e["email"] for e in A.POLICY_ANSWERS["A8D"]["entries"]], [A.PEOPLE[k].email for k in A.CENSUS_ORDER])
        self.assertEqual(A.POLICY_ANSWERS["C9"], {"choices": ["Arbitrum One", "Solana"]})
        self.assertEqual(A.POLICY_ANSWERS["C9B"], {"choice": "No"}, "the foreman's decision of 13 December 2026, which the owner may overrule")
        self.assertEqual(A.POLICY_ANSWERS["C9C"], {"scale": None})
        self.assertEqual(H.expected_recorded_networks(), ["aeredium", "arbitrum", "solana"])

    def test_a_question_the_book_does_not_know_still_stops_the_answer(self):
        with self.assertRaises(A.UnknownQuestion):
            A.answer_for("policy", {"questionId": "ZZ9", "kind": "text", "prompt": "A question of a later version"})

    def test_the_principals_chapter_is_composed_from_the_rows_the_page_serves(self):
        ben = A.PEOPLE[A.WALLET_PRINCIPAL]
        self.assertEqual(ben.name, "Ben Signatory")
        served = {"questionId": "PS1", "kind": "list", "prompt": "…", "priorValue": {"entries": [
            {"wallet": "1 Funding wallet", "principal": "someone@already.recorded", "successor": "not yet decided"},
            {"wallet": "2 Wallet 2", "principal": "", "successor": ""},
            {"wallet": "3 Wallet 3"}]}}
        answer = A.answer_for("policy", served)
        self.assertEqual(answer["entries"][0], {"wallet": "1 Funding wallet", "principal": "someone@already.recorded", "successor": "not yet decided"}, "a recorded row is sent as served")
        self.assertEqual(answer["entries"][1], {"wallet": "2 Wallet 2", "principal": ben.email, "successor": ""})
        self.assertEqual(answer["entries"][2], {"wallet": "3 Wallet 3", "principal": ben.email, "successor": ""})
        self.assertEqual(A.answer_for("policy", {"questionId": "PS1", "kind": "list", "prompt": "…"}), {"entries": []}, "an estate with no wallet yet")
        offered = dict(served, listFields=[{"key": "wallet"}, {"key": "principal", "options": ["Ben Signatory", "Ada Approver"]}, {"key": "successor"}])
        self.assertEqual(A.answer_for("policy", offered)["entries"][1]["principal"], "Ben Signatory", "the option the page offers for him")
        nobody = dict(served, listFields=[{"key": "principal", "options": ["Ada Approver"]}])
        with self.assertRaises(A.AnswerDoesNotFit):
            A.answer_for("policy", nobody)

    def test_the_principals_option_is_matched_whole(self):
        """
        Spec T37 (13 December 2026; the security reading of pull request 36): an option names Ben only where it names him whole — it equals his
        work email or his name, or it holds his work email as a whole token. An option for another person whose address merely contains his email
        as a part is not his, and where it is the only option the answer does not fit. WRITTEN WITHOUT BEING RUN, as this file's head says.
        """
        ben = A.PEOPLE[A.WALLET_PRINCIPAL]
        served = {"questionId": "PS1", "kind": "list", "prompt": "…", "priorValue": {"entries": [{"wallet": "2 Wallet 2", "principal": "", "successor": ""}]}}

        def sent(options):
            offered = dict(served, listFields=[{"key": "wallet"}, {"key": "principal", "options": list(options)}, {"key": "successor"}])
            return A.answer_for("policy", offered)["entries"][0]["principal"]

        # an option that is his email is taken, as offered and without case
        self.assertEqual(sent(["Ada Approver", ben.email]), ben.email)
        self.assertEqual(sent([ben.email.upper()]), ben.email.upper())
        # an option of his name with his email in angle brackets is taken
        bracketed = "%s <%s>" % (ben.name, ben.email)
        self.assertEqual(sent(["Ada Approver", bracketed]), bracketed)
        self.assertEqual(sent(["<%s>" % ben.email]), "<%s>" % ben.email)
        # and so is one that holds it between white space, or between white space and the option's end
        self.assertEqual(sent(["%s %s" % (ben.name, ben.email)]), "%s %s" % (ben.name, ben.email))
        self.assertEqual(sent(["%s\t%s , Level 1" % (ben.name, ben.email)]), "%s\t%s , Level 1" % (ben.name, ben.email))
        # an option equal to his name is taken as today, without case
        self.assertEqual(sent(["Ada Approver", ben.name]), ben.name)
        self.assertEqual(sent([" %s " % ben.name.upper()]), " %s " % ben.name.upper())
        # another person's address that contains his email as a part — before it, after it, and both — is not his
        before, after, both = "not-" + ben.email, ben.email + ".example", "not-" + ben.email + ".example"
        for theirs in (before, after, both):
            for option in (theirs, "Another Person <%s>" % theirs, "Another Person %s" % theirs):
                self.assertIsNone(A._option_naming([option], ben), option)
                with self.assertRaises(A.AnswerDoesNotFit, msg=option):
                    sent([option])
                self.assertEqual(sent([option, ben.email]), ben.email, "his own option is taken though the other person's stands first")
                self.assertEqual(sent([option, bracketed]), bracketed)
                self.assertEqual(sent([option, ben.name]), ben.name)
        # the bounds, one at a time: the option's start, its end, white space and an angle bracket, and nothing else
        self.assertTrue(A._holds_whole(ben.email, ben.email))
        self.assertTrue(A._holds_whole("<%s>" % ben.email, ben.email))
        self.assertTrue(A._holds_whole("the principal is %s today" % ben.email.upper(), ben.email))
        for edge in ("-", ".", "+", "_", "a", "1", "@", "(", ",", ";", ":", "'", '"', "/"):
            self.assertFalse(A._holds_whole(edge + ben.email, ben.email), "%r before it" % edge)
            self.assertFalse(A._holds_whole(ben.email + edge, ben.email), "%r after it" % edge)
            self.assertFalse(A._holds_whole("<%s%s>" % (edge, ben.email), ben.email), "%r before it, inside brackets" % edge)
        # a part met first does not hide the whole token that follows it in the same option
        self.assertTrue(A._holds_whole("%s <%s>" % (before, ben.email), ben.email))
        self.assertFalse(A._holds_whole("Ada Approver", ben.email))
        self.assertFalse(A._holds_whole(ben.email, ""), "an empty address names nobody")

    def test_coras_limit_is_recorded_only_by_a_book_whose_payments_stay_within_it(self):
        self.assertEqual(A.ACCOUNT_ANSWERS["PN1"], {"choice": "Yes"})
        self.assertEqual(A.ACCOUNT_ANSWERS["PN2"], {"entries": [{"email": A.PEOPLE["cora"].email, "area": "Entering day-to-day payments", "perPayment": "1", "dailyTotal": ""}]})
        self.assertTrue(A.person_limit_in_force(A.PAYMENTS_ON_A_REAL_CHAIN))
        self.assertFalse(A.person_limit_in_force(A.PAYMENTS_ON_THE_TESTNET))
        with unittest.mock.patch.object(A, "payments", lambda: list(A.PAYMENTS_ON_THE_TESTNET)):
            self.assertEqual(A.answer_in_force("wallet_account", "PN1"), {"choice": "No"})
        self.assertIsNone(A.answer_in_force("wallet_account", "ZZ9"))
        cent = 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2)
        self.assertTrue(all(int(p.amount_minor) <= A.PERSON_LIMIT["per_payment_cents"] * cent for p in A.PAYMENTS_ON_A_REAL_CHAIN), "the harness's own three payments stay within it")
        self.assertLessEqual(A.payments_total_minor(A.PAYMENTS_ON_A_REAL_CHAIN), T.ONE_DOLLAR_MINOR, "the harness's own bound stands untouched")

    def test_the_journey_has_the_stages_the_estate_numbers_today(self):
        self.assertEqual(H.JOURNEY_STAGE_IDS, ["policy_interview", "first_wallet_account", "working_the_sandbox", "identity_verification", "live"])
        self.assertEqual(H.JOURNEY_STAGE_COUNT, 5)
        journey = reference("packages", "shared", "src", "journey.ts")
        places = [journey.index("'%s'" % stage) for stage in H.JOURNEY_STAGE_IDS]
        self.assertEqual(places, sorted(places), "in journey.ts's own order")
        for gone in ("'acceptance_rehearsal'", "'transit_ceremony'"):
            self.assertNotIn(gone, journey, "%s is no stage of today's road" % gone)

    def test_the_new_stations_stand_after_the_bitcoin_doors_and_before_s8(self):
        ids = [station for station, _ in H.STATIONS]
        at = ids.index("S7b-4")
        self.assertEqual(tuple(ids[at + 1:at + 6]), TODAY_STATIONS)
        # Spec T38: the thirteen stations of the estate of 20 December stand directly after the five, and S8 directly after them
        self.assertEqual(tuple(ids[at + 6:at + 6 + len(T.DECEMBER_STATION_IDS)]), tuple(T.DECEMBER_STATION_IDS))
        self.assertEqual(ids[at + 6 + len(T.DECEMBER_STATION_IDS)], "S8")
        self.assertEqual(dict(H.STATIONS)["S7h"], "Holdings by network")


class TheTwoStatesAndTheLimitForOneTransaction(unittest.TestCase):
    """Groups 3 and 4: the two names, the estate's own limit, and the line the run of 13 December found."""

    def test_the_two_states_have_one_name_each_and_the_stored_value_is_named_as_stored(self):
        self.assertEqual((A.mode_said("sandbox"), A.mode_said("live"), A.mode_said(None)), ("limited mode", "production mode", "limited mode"))
        self.assertEqual(A.realm_words("sandbox"), "limited mode (the stored value of the realm is sandbox)")
        realm = reference("packages", "shared", "src", "realm.ts")
        for words in ("limited mode", "production mode", A.SANDBOX_REAL_MONEY.split(" AEREDIUM moves")[0][:60], "Recorded for production mode. Until then, one transaction may not exceed "):
            self.assertIn(words, realm, words)

    def test_the_sentences_name_the_estates_own_limit_and_it_is_read_back_out(self):
        for cents in (200, 250, 10000):
            self.assertEqual(A.limit_named_in(A.sandbox_read_back_sentence(cents)), cents)
            self.assertEqual(A.limit_named_in(A.figure_recorded_sentence(cents)), cents)
        self.assertIsNone(A.limit_named_in(A.sandbox_read_back_sentence(None)), "where no figure was handed in, the sentence names none")
        self.assertEqual(A.per_transaction_limit_sentence(200), "One transaction of your estate may not exceed US$2 while your estate is in limited mode. Make the payment US$2 or less.")
        self.assertEqual(A.figure_recorded_sentence(200), "Recorded for production mode. Until then, one transaction may not exceed your estate’s limit of US$2.")
        refusals = reference("packages", "shared", "src", "refusals.ts")
        for words in (A.WALLET_PRINCIPAL_REQUIRED_SENTENCE, A.PERSON_LIMIT_SIGN_IN_UNNAMED_SENTENCE.split(" Each person")[0], "SANDBOX_PAYMENT_CEILING", "PERSON_LIMIT_EXCEEDED",
                      "PERSON_LIMIT_SIGN_IN_UNNAMED", "WALLET_PRINCIPAL_REQUIRED"):
            self.assertIn(words, refusals, words)
        said = A.person_per_payment_limit_sentence("harness+cora@aeredium.io", 100, 101)
        self.assertTrue(A.person_per_payment_limit_said(said, "harness+cora@aeredium.io", 100))
        self.assertFalse(A.person_per_payment_limit_said(said, "harness+ada@aeredium.io", 100))
        self.assertFalse(A.person_per_payment_limit_said(said, "harness+cora@aeredium.io", 200))

    def test_the_finding_of_13_december_the_figures_line_stands_between_o1_and_the_derived_one(self):
        o1 = A.ACCOUNT_ANSWERS["O1"]
        beside = lambda limit: [line["questionId"] for line in A.lines_beside("wallet_account", "O1", o1, None, True, False, False, limit)]  # noqa: E731
        self.assertEqual(beside(200), [A.SANDBOX_FIGURE_READBACK_QUESTION_ID, A.DERIVED_VOLUMES_READBACK_QUESTION_ID],
                         "O1 is US$50 a day, above the estate's two dollars: the figure's line, then the derived week and month (Spec AER360-ONE-1b, items 1 and 5)")
        self.assertEqual(beside(A.ALLOWANCE_UNTIL_SPEC_ONE_1B_USD_CENTS), [A.DERIVED_VOLUMES_READBACK_QUESTION_ID], "not above the old US$100: what the book expected until this spec")
        self.assertEqual(beside(None), [A.DERIVED_VOLUMES_READBACK_QUESTION_ID], "nothing is said of a figure nobody read")
        self.assertEqual(A.lines_beside("wallet_account", "O1", o1, None, True, False, False, 200)[0]["prompt"], "What this figure does while your estate is in limited mode")
        onboarding = reference("apps", "server", "src", "services", "onboarding.ts")
        self.assertIn("What this figure does while your estate is in limited mode", onboarding)
        self.assertLess(onboarding.index("What this figure does while your estate is in limited mode"), onboarding.index("The weekly and monthly figures, derived from this one"),
                        "the estate composes the figure's line before the derived one: the order the run of 13 December found, and the estate's own")

    def test_the_read_backs_first_line_is_held_to_the_estates_words(self):
        good = [{"questionId": "REALM", "prompt": "Where this estate opens", "spoken": A.sandbox_read_back_sentence(200, "S"), "synthetic": True}]
        self.assertEqual(H.audit_realm_line(good, "sandbox", 200), ([], 200))
        self.assertEqual(H.audit_realm_line(good, "sandbox", None), ([], 200), "the figure is the estate's: the line's own stands in where the workspace stated none")
        other, named = H.audit_realm_line(good, "sandbox", 500)
        self.assertEqual((len(other), named), (1, 200), "a line naming another figure than the workspace states is a finding")
        old = [{"questionId": "REALM", "prompt": "Where this estate opens", "spoken": "This estate opens in the Sandbox.", "synthetic": True}]
        self.assertEqual(len(H.audit_realm_line(old, "sandbox", 200)[0]), 1)
        self.assertEqual(len(H.audit_realm_line([], "sandbox", 200)[0]), 1, "an estate in limited mode says the line")
        self.assertEqual(len(H.audit_realm_line(good, "live", None)[0]), 1, "an estate in production mode says none")
        self.assertEqual(H.audit_realm_line([], "live", None), ([], None))

    def test_s7s_expectation_stands_on_the_limit_for_one_transaction(self):
        refused = H.expectation_of_the_charter(201, 0, 1000, 5000, False, None, H.HOLDS_NEW_DESTINATIONS, 200)
        self.assertIsNone(refused["waits"])
        self.assertIn("the estate's limit for one transaction", refused["word"])
        self.assertEqual(H.expectation_of_the_charter(50, 0, 1000, 5000, False, None, H.HOLDS_NEW_DESTINATIONS, 200)["waits"], False)

    def test_no_allowance_is_named_by_any_dry_line_of_the_estate_harness(self):
        lines = H.dry_lines()
        self.assertFalse(any(T.ALLOWANCE_ROAD_GONE in line for line in lines), "the road that answered the allowance in all is no longer asked")
        self.assertTrue(any(line.startswith("S7s-1 — [read] the estate's own limit for one transaction") for line in lines))


class TheRegisterAndTheClose(unittest.TestCase):
    """Group 2: S5 says the register from the register and the holdings at the close from the close."""

    REGISTER = {"walletCount": 2, "wallets": [{"walletId": "w1", "walletNumber": "1", "name": "Funding wallet", "funding": True},
                                              {"walletId": "w2", "walletNumber": "2", "name": "Wallet 2", "funding": False}]}

    def test_no_close_yet_is_said_of_the_close_and_the_register_is_still_the_registers(self):
        register, close, finding = H.Runner.register_and_close_words({"register": self.REGISTER, "answer": None, "absence": "No daily close has completed yet."})
        self.assertEqual(register, "the Wallets register lists 2 wallet(s): 1 Funding wallet (the funding wallet), 2 Wallet 2")
        self.assertEqual(close, "the holdings at the close: no close to read — No daily close has completed yet.")
        self.assertIsNone(finding)

    def test_a_close_that_holds_a_registered_wallet_is_no_finding(self):
        view = {"register": self.REGISTER, "answer": {"closeDate": CLOSE, "matches": [{"walletId": "w1", "walletNumber": "1", "walletName": "Funding wallet"}]}}
        register, close, finding = H.Runner.register_and_close_words(view)
        self.assertEqual(close, "the holdings at the close of %s: 1 wallet(s) — 1 Funding wallet" % CLOSE)
        self.assertIsNone(finding)

    def test_a_register_of_wallets_none_of_which_the_close_holds_is_the_finding_with_the_count_and_the_date(self):
        view = {"register": self.REGISTER, "answer": {"closeDate": CLOSE, "matches": []}}
        register, close, finding = H.Runner.register_and_close_words(view)
        self.assertEqual(close, "the holdings at the close of %s: the close's answer holds no wallet" % CLOSE)
        self.assertEqual(finding, (2, CLOSE))

    def test_a_register_of_no_wallet_is_said_so_and_is_no_finding(self):
        register, close, finding = H.Runner.register_and_close_words({"register": {"walletCount": 0, "wallets": []}, "answer": {"closeDate": CLOSE, "matches": []}})
        self.assertEqual(register, "the Wallets register lists no wallet (walletCount 0)")
        self.assertIsNone(finding)
        self.assertEqual(H.Runner.register_and_close_words(None)[2], None)

    def test_a_wallets_principal_is_said_from_the_registers_row(self):
        said = H.Runner.wallet_principal_words({"principal": {"email": "harness+ben@aeredium.io", "name": "Ben Signatory", "successorEmail": None, "successorName": None}})
        self.assertEqual(said, "the register records its principal as Ben Signatory (harness+ben@aeredium.io), successor not yet decided")
        self.assertIn("states no principal", H.Runner.wallet_principal_words({"walletId": "w1"}))
        self.assertIn("records no principal", H.Runner.wallet_principal_words({"principal": {"email": None, "name": None}}))


class TheHoldingsReadIsHeldToItsSpecification(unittest.TestCase):
    """Group 5, S7h: audit_holdings, pure."""

    ROWS = [{"walletId": "w1"}, {"walletId": "w2"}]

    def view(self, **changes):
        line = {"network": "arbitrum", "networkName": "Arbitrum One", "asset": "USDC", "totalMinor": "1500000", "worthBaseMinor": "150", "unpricedReason": None, "unreadWalletCount": 0,
                "wallets": [{"walletId": "w1", "walletNumber": "1", "name": "Funding wallet", "amountMinor": "1000000", "worthBaseMinor": "100"},
                            {"walletId": "w2", "walletNumber": "2", "name": "Wallet 2", "amountMinor": "500000", "worthBaseMinor": "50"}]}
        line.update(changes)
        return {"baseCurrency": "USD", "baseDecimals": 2, "realm": "sandbox", "closeDate": CLOSE, "asOf": CLOSE + "T00:00:00.000Z", "absence": None, "unreadNotPlaced": False,
                "groups": [{"key": T.HOLDINGS_ESTATE_GROUP, "heading": T.HOLDINGS_OF_THIS_ESTATE, "lines": [line]}]}

    def probes(self, view, rows=None, realm="sandbox"):
        return [p["probe"] for p in H.audit_holdings(view, self.ROWS if rows is None else rows, realm)[0]]

    def test_a_read_that_keeps_the_specification_has_no_finding_and_states_its_close(self):
        problems, said = H.audit_holdings(self.view(), self.ROWS, "sandbox")
        self.assertEqual(problems, [])
        self.assertIn("the Holdings read states the close of %s" % CLOSE, said[0])
        self.assertIn("USDC on Arbitrum One: total 1500000 in 2 wallet(s)", said[0])

    def test_no_completed_close_is_the_one_sentence_and_no_line(self):
        none = {"realm": "sandbox", "closeDate": None, "asOf": None, "absence": T.HOLDINGS_NO_CLOSE_SENTENCE, "groups": []}
        problems, said = H.audit_holdings(none, self.ROWS, "sandbox")
        self.assertEqual(problems, [])
        self.assertIn("states no completed close", said[0])
        self.assertEqual(len(self.probes(dict(none, absence="Nothing yet."))), 1)

    def test_each_fault_the_specification_forbids_is_a_finding(self):
        self.assertEqual(self.probes(self.view(totalMinor="1500001")), ["holdings: a total that is not the sum of its wallets: USDC on Arbitrum One"])
        self.assertEqual(self.probes(self.view(worthBaseMinor="151")), ["holdings: a worth that is not the sum of its wallets' worth: USDC on Arbitrum One"])
        self.assertEqual(self.probes(self.view(worthBaseMinor=None)), ["holdings: a total with no worth and no reason: USDC on Arbitrum One"])
        self.assertEqual(self.probes(self.view(), rows=[{"walletId": "w1"}]), ["holdings: a wallet under a line that the register does not list: USDC on Arbitrum One"])
        self.assertEqual(self.probes(self.view(), realm="live"), ["holdings: the realm the figures belong to"])
        wrong_heading = self.view()
        wrong_heading["groups"][0]["heading"] = "Wallets"
        self.assertEqual(self.probes(wrong_heading), ["holdings: the estate's own heading"])
        unread = self.view(totalMinor="1500000", unreadWalletCount=1)
        unread["groups"][0]["lines"][0]["wallets"][1]["amountMinor"] = None
        self.assertIn("holdings: a total beside a balance that was not read: USDC on Arbitrum One", self.probes(unread))


class TheActionsPageIsHeldToTheEstatesOwnTable(unittest.TestCase):
    """Group 5, S7t-1: the table read from the dated record, and audit_actions, pure."""

    def setUp(self):
        self.table, self.said = ACT.load()
        self.began = H.instant_of("2026-12-13T00:00:00.000Z")

    def test_the_table_is_read_whole_from_the_record(self):
        self.assertIsNotNone(self.table, self.said)
        self.assertEqual(len(self.table), ACT.KINDS_AT_THE_COMMIT)
        # Spec HRW-12: the table is read as the four repairs of 1 January 2027 leave it, where it holds 265 kinds, 67 of them the machinery's own (Spec HRW-6 read 260
        # and 63 at 498edcb4, and Spec T38 255 and 60 at f4201382, which still read so, as the record of 096ae1c9 still reads 201 and 59)
        self.assertEqual(len(self.table), 265)
        self.assertEqual((ACT.MACHINERY_AT_THE_COMMIT, sum(1 for words in self.table.values() if words is None)), (67, 67))
        self.assertEqual(self.said, "265 kinds, 67 of them the machinery's own")
        with open(ACT.actions_path(), "rb") as handle:
            raw = handle.read()
        self.assertEqual(hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest(), ACT.ACTIONS_BLOB)
        christmas, christmas_said = ACT.load(reference=ACT.ACTIONS_FILE_AT_498EDCB4)
        self.assertEqual((len(christmas), christmas_said), (ACT.KINDS_AT_498EDCB4, "260 kinds, 63 of them the machinery's own"))
        self.assertEqual({kind: words for kind, words in self.table.items() if kind in christmas}, christmas, "no kind of 498edcb4 was retired or reworded")
        self.assertEqual(sorted(kind for kind in self.table if kind not in christmas), [
            "close.support_told", "mail.run_sent_back", "set.returned", "solana.road_cleared", "workspace.credential_renewed"])
        self.assertEqual(self.table["set.returned"], (
            "payments", "step", "Run sent back", "A payment run was sent back to the person who entered it, to be changed.", self.table["set.settled"][4], "run"))
        december, december_said = ACT.load(reference=ACT.ACTIONS_FILE_AT_F4201382)
        self.assertEqual((len(december), december_said), (ACT.KINDS_AT_F4201382, "255 kinds, 60 of them the machinery's own"))
        self.assertEqual({kind: words for kind, words in self.table.items() if kind in december}, december, "no kind of f4201382 was retired or reworded")
        self.assertEqual(sorted(kind for kind in christmas if kind not in december), [
            "agents.role_refused", "estate_connection.waits_again", "passkey.enrolled_by_account_key_after_birth", "tron.road_cleared", "tron.road_stopped"])
        earlier, earlier_said = ACT.load(reference=ACT.ACTIONS_FILE_AT_096AE1C9)
        self.assertEqual((len(earlier), earlier_said), (ACT.KINDS_AT_096AE1C9, "201 kinds, 59 of them the machinery's own"))
        self.assertEqual(earlier["set.settled"][:4], ("payments", "ended", "Run settled", "A payment run settled."))
        self.assertTrue(all(kind in self.table for kind in earlier), "no kind of 096ae1c9 was retired")
        self.assertEqual(self.table["wallet.born"], ("wallets", "ended", "Wallet created", "A wallet was created.", self.table["wallet.registered"][4], "none"))
        self.assertEqual(self.table["set.settled"][:4], ("payments", "ended", "Run ended", "A payment run ended."))
        self.assertEqual(self.table["set.settled"][5], "run")
        self.assertEqual(self.table["roster.seat_rebound"][4:], ("the approvers", "none"))
        self.assertIsNone(self.table["export.generated"])
        self.assertIsNone(self.table["instruction.confirmed"])
        self.assertTrue(all(words is None or (words[0] in ACT.ACTION_GROUPS and words[1] in ACT.ACTION_PARTS) for words in self.table.values()))

    def test_a_row_written_over_several_lines_is_read_and_a_row_that_cannot_be_read_is_said(self):
        """Spec HRW-6: a row of the estate's table stood over several lines from 21 December 2026, and the reading passed it by without a word."""
        self.assertEqual(self.table["agents.role_refused"][:3], ("agents", "refused", "Agent’s role refused"))
        self.assertEqual(self.table["estate_connection.waits_again"][:3], ("wallets", "step", "Connection waits for this estate’s approval again"))
        self.assertTrue(self.table["estate_connection.waits_again"][3].endswith("The connection was not made."))
        self.assertEqual(self.table["estate_connection.waits_again"][5], "none")
        with io.open(ACT.actions_path(), "r", encoding="utf-8") as handle:
            text = handle.read()
        self.assertEqual(ACT.read_table(text)[0], self.table)
        for row in ("  'wallet.born': act(", "  'tron.road_stopped': MACHINERY,"):
            self.assertEqual(text.count(row), 1, row)
            kind = row.split("'")[1]
            table, said = ACT.read_table(text.replace(row, row.replace("act(", "told(").replace("MACHINERY", "WORKING")))
            self.assertIsNone(table)
            self.assertIn("1 row(s) this reading cannot read: %s" % kind, said)

    def test_the_doubles_own_reading_of_the_table_agrees_with_the_readers(self):
        for kind, words in EstateDouble.ACTION_WORDS_SHOWN.items():
            self.assertEqual(self.table[kind][:4], words, kind)

    def test_a_record_that_cannot_be_read_is_said_and_never_guessed(self):
        table, said = ACT.load(root=tempfile.mkdtemp())
        self.assertIsNone(table)
        self.assertIn("could not be read", said)
        self.assertEqual(ACT.read_table("nothing of a table")[0], None)

    def act(self, audit_id, kind):
        group, part, label, sentence = self.table[kind][:4]
        return {"id": audit_id, "group": group, "part": part, "label": label, "sentence": sentence}

    def trail(self, *rows):
        return [{"audit_id": audit_id, "action": kind, "at": at} for audit_id, kind, at in rows]

    def test_an_act_told_by_the_trail_and_said_in_its_kinds_words_is_held_and_no_finding(self):
        trail = self.trail(("a1", "wallet.born", "2026-12-13T01:00:00.000Z"), ("a2", "export.generated", "2026-12-13T01:00:01.000Z"), ("a0", "set.settled", "2026-12-01T00:00:00.000Z"))
        view = {"requests": [{"id": "r1", "acts": [self.act("a1", "wallet.born")]}, {"id": "r0", "acts": [self.act("a0", "set.settled")]}]}
        problems, counts = H.audit_actions(view, trail, self.table, self.began)
        self.assertEqual(problems, [])
        self.assertEqual((counts["requests"], counts["acts"], counts["held"], counts["shown_of_run"], counts["found_of_run"], counts["beyond"], counts["machinery_of_run"]), (2, 2, 2, 1, 1, 0, 1))
        self.assertEqual(counts["kinds_found"], ["wallet.born"])

    def test_a_kind_with_no_words_is_a_finding(self):
        trail = self.trail(("a1", "wallet.painted_blue", "2026-12-13T01:00:00.000Z"))
        problems, counts = H.audit_actions({"requests": []}, trail, self.table, self.began)
        self.assertEqual([p["probe"] for p in problems], ["actions: a kind with no words (wallet.painted_blue)"])
        self.assertEqual(counts["unknown"], ["wallet.painted_blue"])

    def test_words_that_moved_and_a_machinery_kind_shown_are_findings(self):
        trail = self.trail(("a1", "wallet.born", "2026-12-13T01:00:00.000Z"), ("a2", "export.generated", "2026-12-13T01:00:01.000Z"))
        moved = dict(self.act("a1", "wallet.born"), label="Wallet made")
        problems, _ = H.audit_actions({"requests": [{"id": "r1", "acts": [moved]}]}, trail, self.table, self.began)
        self.assertEqual([p["probe"] for p in problems], ["actions: the label of the kind wallet.born"])
        shown = {"id": "a2", "group": "payments", "part": "step", "label": "Export generated", "sentence": "A register was exported."}
        problems, _ = H.audit_actions({"requests": [{"id": "r1", "acts": [self.act("a1", "wallet.born"), shown]}]}, trail, self.table, self.began)
        self.assertEqual([p["probe"] for p in problems], ["actions: an act of the machinery's own shown on the page (export.generated)"])

    def test_acts_of_this_run_beyond_the_first_page_are_counted_and_none_on_it_is_a_finding(self):
        trail = self.trail(("a1", "wallet.born", "2026-12-13T01:00:00.000Z"), ("a3", "set.settled", "2026-12-13T02:00:00.000Z"), ("a0", "set.settled", "2026-12-01T00:00:00.000Z"))
        problems, counts = H.audit_actions({"requests": [{"id": "r1", "acts": [self.act("a3", "set.settled")]}]}, trail, self.table, self.began)
        self.assertEqual((problems, counts["beyond"]), ([], 1))
        problems, _ = H.audit_actions({"requests": [{"id": "r0", "acts": [self.act("a0", "set.settled")]}]}, trail, self.table, self.began)
        self.assertEqual([p["probe"] for p in problems], ["actions: none of this run's acts on the first page"])


class TheDryRunPrintsTheNewWalk(unittest.TestCase):
    """Group 6: every call of the new walk, printed without connecting."""

    def setUp(self):
        self.lines = H.dry_lines()

    def test_every_new_station_prints_its_calls(self):
        for station in TODAY_STATIONS:
            self.assertTrue(any(line.startswith("%s — " % station) for line in self.lines), station)
        self.assertTrue(any(line.startswith("S7h — GET %s" % T.HOLDINGS_ROUTE) for line in self.lines))
        self.assertTrue(any(line.startswith("S7t-1 — GET %s" % T.ACTIONS_ROUTE) for line in self.lines))
        self.assertTrue(any(line.startswith("S7t-2 — GET %s" % T.COMPLETED_ROUTE) for line in self.lines))

    def test_every_press_for_a_wallet_names_its_principal_and_no_successor(self):
        presses = [line.split(" → ", 1)[0] for line in self.lines if line.startswith(("S5 — POST /v1/workspace/funding-wallet", "S5s — POST /v1/workspace/wallets"))]
        self.assertEqual(len(presses), 6, "the funding wallet's two steps and the two Solana wallets' two steps each")
        for line in presses:
            self.assertIn('"principalEmail": "%s"' % A.PEOPLE["ben"].email, line)
            self.assertNotIn(A.SUCCESSOR_EMAIL_FIELD, line)

    def test_the_attacker_gains_two_probes_that_cost_nothing(self):
        s11 = [line for line in self.lines if line.startswith("S11 — ")]
        press = [line for line in s11 if "step one alone" in line]
        self.assertEqual(len(press), 1)
        self.assertIn("WALLET_PRINCIPAL_REQUIRED", press[0])
        self.assertIn(A.WALLET_PRINCIPAL_REQUIRED_SENTENCE, press[0])
        self.assertNotIn("principalEmail", press[0].split(" → ", 1)[0])
        review = [line for line in s11 if A.ESTATE_LIMIT_PROBE_INVOICE in line and "/v1/sets/review" in line]
        self.assertEqual(len(review), 1)
        self.assertIn("SANDBOX_PAYMENT_CEILING", review[0])
        self.assertIn("nothing is created and nothing is paid", review[0])

    def test_s3b_says_what_the_book_answers_of_bitcoin(self):
        # until Spec HRW-3 the Bitcoin stations waited here, skipped by name, for a spec of their own
        s3b = [line for line in self.lines if line.startswith("S3b — ")]
        self.assertEqual(len(s3b), 1)
        self.assertIn("the book answers No", s3b[0])


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheWalkOnTodaysEstate(unittest.TestCase):
    """The whole walk on the double of today's estate: catalog version 24, a completed close, two dollars for one transaction."""

    @classmethod
    def walk(cls, **dials):
        double = EstateDouble(catalog_version=24, close=CLOSE, holdings_usdc_cents=5000, holdings_gas_cents=1000, **dials)
        tmp = tempfile.mkdtemp()
        said = []
        runner = runner_on(double, tmp, invite=double.mint_founder_link(), said=said)
        outcomes = {o.station: o for o in runner.run()}
        return double, runner, outcomes

    @classmethod
    def setUpClass(cls):
        cls.double, cls.runner, cls.outcomes = cls.walk()

    def passed(self, station):
        outcome = self.outcomes[station]
        self.assertEqual(outcome.outcome, H.PASS, "%s: %s" % (station, outcome.line))
        return outcome.line

    def test_the_stations_that_failed_on_13_december_pass_on_todays_estate(self):
        self.assertIn("stage 1 of 5, policy_interview", self.passed("S2"))
        s3 = self.passed("S3")
        self.assertIn("networks recorded ['aeredium', 'arbitrum', 'solana']", s3)
        for station in ("S5s", "S6s", "S10"):
            self.passed(station)
        asked = [value for qid, value, _, _ in self.runner.facts["answers"]["policy"]]
        self.assertEqual(len(asked), len([q for q in A.expected_walk("policy") if q.id not in A.ADDED_IN_V25["policy"]]), "every question the Policy Interview serves at version 24 was answered (C20 is version 25's)")

    def test_s1_says_the_state_by_its_name_and_the_estates_limit(self):
        line = self.passed("S1")
        self.assertIn("in limited mode (the stored value of the realm is sandbox)", line)
        self.assertIn("the estate's limit for one transaction is US$2", line)

    def test_s5_names_the_principal_reports_register_and_close_and_writes_coras_limit(self):
        line = self.passed("S5")
        self.assertIn("principal Ben Signatory (harness+ben@aeredium.io) named at the press, no successor named", line)
        self.assertIn("the Wallets register lists", line)
        self.assertIn("the holdings at the close", line)
        self.assertIn("a limit for harness+cora@aeredium.io recorded on Operating account: at most US$1 in one payment, no figure for a day", line)
        self.assertEqual(self.double.wallet_principals["wallet-funding"]["email"], A.PEOPLE["ben"].email)
        self.assertTrue(self.runner.facts["person_limit"]["written"])

    def test_s5s_bears_two_wallets_each_with_its_principal_and_a_second_run_bears_none(self):
        line = self.passed("S5s")
        self.assertIn("the register lists 0 Solana wallet(s) of the harness's own, and the harness needs 2", line)
        self.assertEqual(line.count("born by this run's press"), 2)
        solana = [w for w in self.double.pressed_wallets.values() if w["chain"] == T.SOLANA_CHAIN]
        self.assertEqual(len(solana), 2)
        self.assertTrue(all(self.double.wallet_principals[w["walletId"]]["email"] == A.PEOPLE["ben"].email for w in solana))
        again = runner_on(self.double, tempfile.mkdtemp(), start_at="S5s")
        again.people, again.facts = self.runner.people, self.runner.facts  # the same sign-ins and the same pre-flight; a store of its own, which names no wallet
        outcome = again.station_s5s()
        self.assertEqual(outcome.outcome, H.PASS, outcome.line)
        self.assertIn("the two lowest-numbered are used and none is pressed for", outcome.line)
        self.assertEqual(len([w for w in self.double.pressed_wallets.values() if w["chain"] == T.SOLANA_CHAIN]), 2, "no run bears a wallet it does not need")

    def test_the_bitcoin_stations_walk_a_company_that_holds_none(self):
        for station in ("S3b", "S5b-1", "S5b-2", "S6b", "S7b-1", "S7b-2", "S7b-3"):
            self.passed(station)
        self.assertEqual(self.outcomes["S7b-4"].outcome, H.SKIPPED, "the deposit door, never walked and never passed")

    def test_s7p_1_a_payment_cora_enters_above_her_limit_is_refused_in_the_estates_sentence(self):
        line = self.passed("S7p-1")
        self.assertIn("PERSON_LIMIT_EXCEEDED", line)
        self.assertIn("nothing created and nothing paid", line)
        self.assertFalse(any(A.PERSON_LIMIT_PROBE_INVOICE in json.dumps(s, default=str) for s in self.double.sets.values()))

    def test_s7p_2_a_payment_under_the_founders_first_key_is_refused_as_unnamed(self):
        line = self.passed("S7p-2")
        self.assertIn("Harriet Founder signs in under the credential", line)
        self.assertIn("PERSON_LIMIT_SIGN_IN_UNNAMED", line)

    def test_s7h_s7t_1_and_s7t_2_read_what_the_estate_has_gained(self):
        self.assertIn("the Holdings read states the close of %s" % CLOSE, self.passed("S7h"))
        self.assertIn("no kind without words", self.passed("S7t-1"))
        self.assertIn("read back as completed", self.passed("S7t-2"))
        self.assertEqual(self.runner.facts["completed"]["found"], self.runner.facts["completed"]["wanted"])

    def test_s11s_two_new_probes_are_refused_as_expected_and_nothing_is_born_or_created(self):
        line = self.passed("S11")
        # Spec T36: on today's estate every probe S11 makes is refused — the wrong checksum among them, which the estate has refused by name since its spec 88
        # (refusals.ts ADDRESS_CHECKSUM_MISMATCH; the run of 13 December on production heard it) — so the station passes, as it did on production that day;
        # the one probe not made is the hold probe, which the one-dollar book cannot make (Spec T24)
        self.assertEqual(line, "the attacker: 19 probe(s), 1 not made, 0 finding(s)")
        self.assertEqual([f.probe for f in self.runner.findings if f.station == "S11"], [])
        checksum = [s for s in self.runner.evidence["S11"] if str(s.get("probe", "")) == "a payee address with a wrong checksum"]
        self.assertEqual([s["status"] for s in checksum], [422])
        self.assertIn("ADDRESS_CHECKSUM_MISMATCH", checksum[0]["came_back"])
        self.assertIn("This address does not match its own checksum, so it is a mistyped or altered address. Nothing was saved.", checksum[0]["came_back"])
        for probe in ("a press for a wallet that names no principal", "the review of one payment above the estate's limit for one transaction"):
            self.assertFalse(any(n.startswith("probe not made (%s" % probe) for n in self.runner.notes.get("S11", [])), "made on today's estate: %s" % probe)
        self.assertEqual(len([w for w in self.double.pressed_wallets.values() if w["chain"] == T.SOLANA_CHAIN]), 2, "the press with no principal bore no wallet")
        self.assertFalse(any(A.ESTATE_LIMIT_PROBE_INVOICE in json.dumps(s, default=str) for s in self.double.sets.values()))
        self.assertFalse(any(T.ALLOWANCE_ROAD_GONE in call.route for call in self.runner.calls), "no allowance road is asked")

    def test_no_run_pays_more_than_one_dollar_and_none_of_the_new_stations_pays(self):
        self.assertFalse([c.route for c in self.runner.calls if c.station in TODAY_STATIONS and c.route.startswith("POST") and not c.route.endswith("/v1/sets/review")],
                         "the new stations read, or offer a review: none creates, submits, approves or executes")


@unittest.skipUnless(PK.openssl_available(), "the Mac's /usr/bin/openssl is not on this machine")
class TheOtherOutcomesOfTheNewStations(unittest.TestCase):
    """One estate for each outcome the new and changed stations can report beside a pass."""

    def outcomes_of(self, **dials):
        return TheWalkOnTodaysEstate.walk(**dials)[2]

    def test_an_estate_before_these_specifications_skips_the_five_by_name_and_never_passes_them(self):
        double = EstateDouble(holdings_usdc_cents=5000, holdings_gas_cents=1000)
        runner = runner_on(double, tempfile.mkdtemp(), invite=double.mint_founder_link())
        outcomes = {o.station: o for o in runner.run()}
        for station in TODAY_STATIONS:
            self.assertEqual(outcomes[station].outcome, H.SKIPPED, "%s: %s" % (station, outcomes[station].line))
            self.assertIn("skipped by name", outcomes[station].line)
        self.assertIn("the workspace states no %s" % A.ESTATE_LIMIT_FIELD, outcomes["S7p-1"].line)
        self.assertIn("the estate answers no such road", outcomes["S7h"].line)

    def test_a_person_limit_the_estate_does_not_enforce_is_a_finding_at_both_stations(self):
        outcomes = self.outcomes_of(person_limits_enforced=False)
        for station in ("S7p-1", "S7p-2"):
            self.assertEqual(outcomes[station].outcome, H.FAIL, "%s: %s" % (station, outcomes[station].line))
            self.assertIn("a finding", outcomes[station].line)

    def test_a_holdings_total_that_is_not_the_sum_of_its_wallets_fails_s7h(self):
        outcome = self.outcomes_of(holdings_total_off_by=1)["S7h"]
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)

    def test_words_moved_for_one_kind_fail_s7t_1(self):
        outcome = self.outcomes_of(actions_label_moved="wallet.born")["S7t-1"]
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)

    def test_a_machinery_kind_shown_on_the_page_fails_s7t_1(self):
        outcome = self.outcomes_of(actions_shows_machinery=True)["S7t-1"]
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)

    def test_a_signed_request_missing_from_the_completed_list_fails_s7t_2(self):
        outcome = self.outcomes_of(completed_omits=("payee_address",))["S7t-2"]
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)
        self.assertIn("NOT read back as completed", outcome.line)

    def test_a_limit_the_estate_does_not_enforce_is_s11s_finding(self):
        outcome = self.outcomes_of(estate_limit_enforced=False)["S11"]
        self.assertEqual(outcome.outcome, H.FAIL, outcome.line)

    def test_a_close_that_holds_none_of_the_registers_wallets_fails_s5_with_the_count_and_the_date(self):
        # the funding wallet already stands, so the register lists it when S5 reads the register and the close beside each other
        double, runner, outcomes = TheWalkOnTodaysEstate.walk(close_holds=[], funding_wallet="born")
        self.assertEqual(outcomes["S5"].outcome, H.FAIL, outcomes["S5"].line)
        found = [f for f in runner.findings if f.station == "S5" and "the close holds none of them" in f.probe]
        self.assertEqual(len(found), 1)
        self.assertIn("the close of %s" % CLOSE, found[0].said)


if __name__ == "__main__":
    unittest.main()
