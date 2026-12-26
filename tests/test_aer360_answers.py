"""
The answer book covers every question id of the live catalog (Spec T7): a test reads the ids from
a fixture copied from questioncatalog.v11.ts and fails on any id without an answer, and every
answer has the shape its kind takes and a choice the catalog offers.

Spec T11 (21 September 2026): the book learns catalog version 14. A second fixture,
tests/fixtures/aer360-served-2026-09-21.json, holds every question page the estate served the
harness on the night of 21 September — the run that stopped at C11A and WO1 — and the seven
questions Spec 92 added, in the catalog's own words; the book must answer every one of them, in
the kind and with an option the page offers, WO1 in the estate's person_or_none shape, WO2 with a
title of the three, WO4 above WO3, and state the version it answers.

Spec T18 (24 September 2026): the book answers C9 with `Arbitrum One`, which AER 360 Spec 106 added to the catalog's offer after
the run of 21 September was recorded. The fixture keeps that night's pages as served and carries Spec 106's offer for C9 and X1
in its `spec106` block; the pages are held to the book with that offer laid over the two questions, and the page of 21 September
is kept as the estate before Spec 106, which S3 stops on.

Spec T27 (8 October 2026): the book learns catalog version 15. A third fixture, tests/fixtures/aer360-version-15-added.json, holds
the two pages AER 360 Spec AER360-115 added to the Policy Interview — C2, the company ceiling, and C3, the daily total — as
questioncatalog.ts defines them at b523cbf; the record of 21 September is not touched. The book answers both in their kind, after C9
and before C10, at US$100.00 and US$1,000.00 — the figures the once-run road of 8 October found every signing entry of the harness
estates already carrying — never beneath the wallet's own figures (C2 at or above O2, C3 at or above O1), and states version 15.
"""
import json
import os
import re
import sys
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aer360_answers as A  # noqa: E402
import aer360_tables as T  # noqa: E402

FIXTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "aer360-questioncatalog.v11.ts")
SERVED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "aer360-served-2026-09-21.json")
VERSION_15 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "aer360-version-15-added.json")
ANSWER_BOOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "aer360_answers.py")
THE_SEVEN = {("policy", "C11A"), ("policy", "C11C"), ("policy", "C19"), ("wallet_account", "WO1"), ("wallet_account", "WO2"),
             ("wallet_account", "WO3"), ("wallet_account", "WO4")}
THE_TWO = {("policy", "C2"), ("policy", "C3")}  # Spec T27: what catalog version 15 added (Spec AER360-115)
THE_ONE = {("policy", "C9B")}  # Spec T32: what catalog version 20 added (Spec AER360-BTC-1 §1)
# Spec T35 (held here by Spec T36): what catalog versions 17, 18 and 21 added, read at 096ae1c9 in reference/estate-at-096ae1c9/ (questioncatalog.ts)
THE_FOUR_OF_17 = {("policy", "DP1"), ("policy", "DP2"), ("policy", "DP3"), ("policy", "A8D")}  # Spec AER360-DEPT-1: the departments and each person's department
THE_ONE_OF_18 = {("policy", "PS1")}  # Spec AER360-PRINCIPAL-1: who would replace each wallet's principal
THE_ONE_OF_21 = {("policy", "C9C")}  # Spec AER360-BTC-2: the Bitcoin fee scale, behind C9B's Yes
VERSIONS_17_TO_24 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "aer360-versions-21-to-24.json")


def served_fixture():
    with open(SERVED, "r", encoding="utf-8") as handle:
        return json.load(handle)


def as_spec_106_serves(interview_type, page, data):
    """The page as an estate at Spec 106 serves it: C9 and X1 offer the four networks (the fixture's `spec106` block); every other page is as recorded."""
    spec106 = data["spec106"]
    if page["questionId"] in spec106["questions"][interview_type]:
        return dict(page, options=list(spec106["options"]))
    return page


def served_and_added():
    """(interview type, page) for every page the run of 21 September served, then the seven version 14 added — the two served among them once — with Spec 106's offer laid over C9 and X1."""
    data = served_fixture()
    out = []
    seen = set()
    for interview_type in ("policy", "wallet_account"):
        for page in data["served"][interview_type] + data["added"][interview_type]:
            if (interview_type, page["questionId"]) in seen:
                continue
            seen.add((interview_type, page["questionId"]))
            out.append((interview_type, as_spec_106_serves(interview_type, page, data)))
    return out


def fixture_questions():
    """(interview type, id, kind, prompt) for every question the frozen v11 catalog shipped."""
    with open(FIXTURE, "r", encoding="utf-8") as handle:
        text = handle.read()
    policy_text = text.split("CATALOG_V11_POLICY", 1)[1].split("CATALOG_V11_ACCOUNT", 1)[0]
    account_text = text.split("CATALOG_V11_ACCOUNT", 1)[1].split("export const CATALOG_V11:", 1)[0]
    pattern = re.compile(r'questionId: "([A-Z0-9]+)",\s*part: "[^"]*",\s*kind: "([a-z_]+)",\s*prompt: "((?:[^"\\]|\\.)*)"')
    out = []
    for interview_type, body in (("policy", policy_text), ("wallet_account", account_text)):
        for match in pattern.finditer(body):
            out.append((interview_type, match.group(1), match.group(2), match.group(3)))
    return out


class TheBookCoversTheCatalog(unittest.TestCase):
    def setUp(self):
        self.questions = fixture_questions()

    def test_the_fixture_is_the_frozen_catalog_version_11_with_both_interviews(self):
        with open(FIXTURE, "r", encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("THE FROZEN CATALOG VERSION 11", text)
        self.assertIn("Generated FROM the v11 catalog. Never edited by hand.", text)
        ids = [q[1] for q in self.questions]
        self.assertEqual(len(ids), 68)
        self.assertEqual(len(set(ids)), 68)
        self.assertIn(("policy", "C16"), [(q[0], q[1]) for q in self.questions], "version 11 still asked C16")
        self.assertIn(("wallet_account", "WA2"), [(q[0], q[1]) for q in self.questions])

    def test_every_id_of_the_fixture_has_an_answer_of_its_kind(self):
        for interview_type, qid, kind, prompt in self.questions:
            book = A.ANSWERS[interview_type]
            self.assertIn(qid, book, "no answer for %s %s (%s): %s" % (interview_type, qid, kind, prompt))
            self.assertEqual(A.kind_of(interview_type, qid), kind, "the book knows %s as another kind" % qid)
            field = A.SHAPE_OF_KIND[kind]
            self.assertIn(field, book[qid], "the answer to %s (%s) carries no %r" % (qid, kind, field))

    def test_the_book_answers_nothing_the_fixture_does_not_ask_save_the_seven_of_version_14_and_the_two_of_version_15(self):
        asked = {(q[0], q[1]) for q in self.questions}
        extra = set()
        for interview_type, book in A.ANSWERS.items():
            for qid in book:
                if (interview_type, qid) not in asked:
                    extra.add((interview_type, qid))
        # Spec T38: and the one of version 25, C20 (Spec AER360-FLOOR-1), read at f4201382
        self.assertEqual({(t, q) for t, qs in A.ADDED_IN_V25.items() for q in qs}, {("policy", "C20")})
        self.assertEqual(extra, THE_SEVEN | THE_TWO | THE_ONE | THE_FOUR_OF_17 | THE_ONE_OF_18 | THE_ONE_OF_21 | {("policy", "C20")},
                         "the book answers nothing version 11 never asked, save the seven Spec 92 added (Spec T11), the two Spec AER360-115 added (Spec T27), "
                         "the one Spec AER360-BTC-1 added (Spec T32), and the four of version 17, the one of version 18 and the one of version 21 (Spec T35)")
        self.assertEqual({(t, q) for t, qs in A.ADDED_IN_V14.items() for q in qs}, THE_SEVEN)
        self.assertEqual({(t, q) for t, qs in A.ADDED_IN_V15.items() for q in qs}, THE_TWO)
        self.assertEqual({(t, q) for t, qs in A.ADDED_IN_V20.items() for q in qs}, THE_ONE)
        self.assertEqual({(t, q) for t, qs in A.ADDED_IN_V17.items() for q in qs}, THE_FOUR_OF_17)
        self.assertEqual({(t, q) for t, qs in A.ADDED_IN_V18.items() for q in qs}, THE_ONE_OF_18)
        self.assertEqual({(t, q) for t, qs in A.ADDED_IN_V21.items() for q in qs}, THE_ONE_OF_21)
        # and the six are the frozen record's, version by version (tests/fixtures/aer360-versions-21-to-24.json, read at 096ae1c9)
        with open(VERSIONS_17_TO_24, "r", encoding="utf-8") as handle:
            frozen = json.load(handle)["catalog"]["addedByVersion"]
        for version, the_added in (("17", THE_FOUR_OF_17), ("18", THE_ONE_OF_18), ("21", THE_ONE_OF_21)):
            self.assertEqual({(t, q) for t, qs in frozen[version].items() for q in qs}, the_added, "version %s" % version)
        for version in ("22", "23", "24"):
            self.assertEqual(frozen[version], {"policy": [], "wallet_account": []}, "version %s added no question" % version)

    def test_every_choice_is_one_the_live_catalog_offers(self):
        for interview_type, book in A.ANSWERS.items():
            for qid, value in book.items():
                q = A.question(interview_type, qid)
                if q.kind == "single_choice":
                    self.assertIn(value["choice"], q.options, "%s's answer is not among its options" % qid)
                if q.kind == "multi_choice":
                    for c in value["choices"]:
                        self.assertIn(c, q.options, "%s's choice %r is not among its options" % (qid, c))

    def test_the_option_strings_are_the_catalogs_own_words(self):
        # spelled with the catalog's typographic apostrophes and dashes, byte for byte
        self.assertEqual(A.question("policy", "D4").options[1], "Stop it cold — halt the agent’s account until a person restores it")
        self.assertEqual(A.question("wallet_account", "W1").options[1], "Treasury — holding and protecting the company’s digital assets")
        self.assertEqual(A.question("wallet_account", "WA2").options[0], "Yes — one person can both submit and release, where the quorum allows it")
        self.assertEqual(A.question("policy", "A9").options[0], "No — this company stands alone")
        self.assertEqual(A.question("policy", "C16").options, ["4 hours", "24 hours", "3 days", "Custom"])

    def test_money_is_a_whole_number_of_cents_never_a_float(self):
        for interview_type, book in A.ANSWERS.items():
            for qid, value in book.items():
                if "cents" in value and value["cents"] is not None:
                    self.assertIsInstance(value["cents"], str, qid)
                    self.assertRegex(value["cents"], r"^\d+$", qid)
                if "percent" in value and value["percent"] is not None:
                    self.assertTrue(0 < value["percent"] <= 100, qid)
        # Spec T14 §1: every money answer scaled by one thousand — the hold US$10.00, the daily US$50.00, the treasury ceiling US$250.00
        self.assertEqual(A.MONEY["per_payment_cents"], "1000")
        self.assertEqual(A.MONEY["per_day_cents"], "5000")
        self.assertEqual(A.MONEY["treasury_ceiling_cents"], "25000")
        self.assertEqual(A.ACCOUNT_ANSWERS["P3"]["cents"], A.MONEY["per_payment_cents"], "the payroll dialect's hold, likewise")
        self.assertEqual(A.ACCOUNT_ANSWERS["X2"]["cents"], A.MONEY["per_day_cents"], "the trading dialect's daily figure, likewise")
        self.assertEqual(A.ACCOUNT_ANSWERS["O2"]["cents"], A.MONEY["per_payment_cents"])
        self.assertEqual(A.ACCOUNT_ANSWERS["O1"]["cents"], A.MONEY["per_day_cents"])
        self.assertEqual(A.ACCOUNT_ANSWERS["T1"]["cents"], A.MONEY["treasury_ceiling_cents"])


class TheBookIsTheSpecsEstate(unittest.TestCase):
    def test_the_estate_its_people_and_their_emails(self):
        self.assertEqual(A.ESTATE["company"], "Harness Holdings Pty Ltd")
        self.assertEqual(A.ESTATE["client_id"], "harness-holdings")
        self.assertEqual(A.ESTATE["country"], "Australia")
        self.assertEqual(A.ESTATE["display_currency"], "AUD")
        names = [A.PEOPLE[k].name for k in A.CENSUS_ORDER]
        self.assertEqual(names, ["Harriet Founder", "Ada Approver", "Ben Signatory", "Cora Clerk"])
        for person in A.PEOPLE.values():
            self.assertRegex(person.email, r"^harness\+[a-z]+@aeredium\.io$")
            self.assertEqual(person.email, "harness+%s@aeredium.io" % person.key)
        self.assertEqual(A.PEOPLE["ada"].role, "author")
        self.assertEqual(A.PEOPLE["ben"].role, "author")
        self.assertEqual(A.PEOPLE["cora"].role, "author")
        self.assertEqual(A.PEOPLE["olive"].role, "viewer")
        for key in A.CENSUS_ORDER:
            self.assertIn(A.PEOPLE[key].census, A.FINANCE_ROLES)

    def test_the_rules_the_spec_decided(self):
        self.assertEqual(A.POLICY_ANSWERS["C10"]["choice"], "1", "one approver for every payment")
        self.assertEqual(A.POLICY_ANSWERS["C11"]["people"], [A.PEOPLE["ada"].email], "C11 names Ada")
        self.assertEqual(A.POLICY_ANSWERS["C12"]["choice"], "2", "two for a change of rules")
        self.assertEqual(A.POLICY_ANSWERS["B4"]["choices"], [], "sight granted to no level beneath")
        self.assertEqual(A.POLICY_ANSWERS["A9"]["choice"], "No — this company stands alone", "no levels beneath")
        self.assertEqual(A.POLICY_ANSWERS["A11"]["choice"], "No", "no agents yet")
        self.assertEqual(A.POLICY_ANSWERS["R1"]["choice"], "No", "recovery: the least the catalog allows")
        # Spec T35 (the estate's Spec AER360-ONE-1a): an estate uses the networks its own charter names, so C9 names the two the harness pays on
        self.assertEqual(A.POLICY_ANSWERS["C9"]["choices"], [T.C9_NETWORK_CHOICE, T.C9_SOLANA_CHOICE])
        self.assertEqual(A.POLICY_ANSWERS["C9"]["choices"], ["Arbitrum One", "Solana"])
        self.assertEqual(A.ACCOUNT_ANSWERS["WN"]["text"], "Operating account")
        self.assertEqual(A.ACCOUNT_ANSWERS["W1"]["choice"], "Operations — day-to-day business payments")
        self.assertEqual(A.ACCOUNT_ANSWERS["O3"]["choice"], "Yes", "pause the first payment to somewhere new (Spec 69)")

    def test_the_quorums_never_exceed_the_rosters_that_must_meet_them(self):
        """crosschecks.ts: a quorum may never exceed the roster; WA2's No beside one approver is refused at the page."""
        self.assertLessEqual(int(A.POLICY_ANSWERS["C10"]["choice"]), len(A.POLICY_ANSWERS["C11"]["people"]))
        self.assertLessEqual(int(A.POLICY_ANSWERS["C12"]["choice"]), len(A.POLICY_ANSWERS["A8"]["entries"]))
        self.assertLessEqual(int(A.ACCOUNT_ANSWERS["WQ"]["choice"]), len(A.ACCOUNT_ANSWERS["WA1"]["entries"]))
        if len(A.ACCOUNT_ANSWERS["WA1"]["entries"]) == 1:
            self.assertEqual(A.ACCOUNT_ANSWERS["WA2"]["choice"], A.WA2_YES)
        self.assertEqual(A.POLICY_ANSWERS["C15"]["choice"], "Yes", "C15 and WA2 are one fact, one field")
        # every roster email is a census email
        census = {e["email"] for e in A.POLICY_ANSWERS["A8"]["entries"]}
        for email in A.POLICY_ANSWERS["C11"]["people"]:
            self.assertIn(email, census)
        for entry in A.ACCOUNT_ANSWERS["WA1"]["entries"]:
            self.assertIn(entry["email"], census)

    def test_the_walk_the_book_expects_of_a_version_15_estate(self):
        """
        Spec T27: a version-15 estate serves the book 25 policy pages — C2 and C3 after C9 and before C10, as the estate serves them — where a
        version-14 estate served 23 (the run of 21 September served 23 policy pages and 17 account pages before WO1 was answered); the wallet
        account's walk is unchanged at 18, WO3 opening behind a named holder.
        """
        # Spec T35: a version-24 estate serves the book five pages more than a version-20 estate did — the departments' chapter (DP1, DP2, DP3) after
        # A5, the principals' chapter (PS1) after it, and each person's department (A8D) after the census — in questioncatalog.ts's own order at
        # 096ae1c9; C9C stands behind C9B's Yes, which the book does not give, and is not served
        # Spec T38: and a version-25 estate one page more than a version-24 estate — C20, the floor for arriving transfers, the last question of Part C
        since_20 = A.ADDED_IN_V17["policy"] + A.ADDED_IN_V18["policy"] + A.ADDED_IN_V21["policy"] + A.ADDED_IN_V25["policy"]
        self.assertEqual([q.id for q in A.expected_walk("policy")],
                         ["A1", "A4", "A5", "DP1", "DP2", "DP3", "PS1", "A8", "A8D", "A9", "A11", "B1", "B2", "B3", "C9S", "C9", "C9B", "C2", "C3", "C10", "C11", "C11A", "C15",
                          "C19", "C18", "C12", "C12A", "C20", "D0", "R0", "R1", "G1"])
        # Spec T32: a version-20 estate serves the book one page more than a version-15 estate — C9B straight after C9 — and an estate before version 20 the same walk less it
        self.assertEqual([q.id for q in A.expected_walk("policy") if q.id not in since_20],
                         ["A1", "A4", "A5", "A8", "A9", "A11", "B1", "B2", "B3", "C9S", "C9", "C9B", "C2", "C3", "C10", "C11", "C11A", "C15", "C19", "C18", "C12", "C12A", "D0", "R0", "R1", "G1"])
        self.assertEqual([q.id for q in A.expected_walk("policy") if q.id not in since_20 + A.ADDED_IN_V20["policy"]],
                         ["A1", "A4", "A5", "A8", "A9", "A11", "B1", "B2", "B3", "C9S", "C9", "C2", "C3", "C10", "C11", "C11A", "C15", "C19", "C18", "C12", "C12A", "D0", "R0", "R1", "G1"])
        # Spec T35 group 5: the wallet account's walk carries PN2 behind PN1's Yes, the one page more of a book that records Cora Clerk's limit
        self.assertEqual([q.id for q in A.expected_walk("wallet_account")],
                         ["W0", "WN", "W1", "O1", "O2", "O3", "O4", "PN0", "PN1", "PN2", "WQ", "WA1", "WA2", "WO1", "WO2", "WO3", "WO4", "WCW", "WG1"])
        self.assertEqual(A.ACCOUNT_ANSWERS["PN1"], {"choice": A.PN1_YES}, "PN2 is served only behind PN1's Yes")
        self.assertNotIn("C16", [q.id for q in A.expected_walk("policy")], "version 12 retired the pair, and version 15 never serves it")
        self.assertNotIn("C11C", [q.id for q in A.expected_walk("policy")], "C11C is asked only behind C11A's third answer, which the book does not choose")
        self.assertNotIn("C9C", [q.id for q in A.expected_walk("policy")], "C9C is asked only behind C9B's Yes, which the book does not give")
        self.assertEqual(len(A.expected_walk("policy")), 32, "23 + 2 + 1 + 4 + 1, and C20 of version 25 (Spec T38)")
        self.assertEqual(len(A.expected_walk("wallet_account")), 19, "18 + PN2")
        # a version-14 estate serves the same walk less what versions 15, 17, 18, 20 and 21 added, and the book answers it as before
        self.assertEqual([q.id for q in A.expected_walk("policy") if q.id not in since_20 + A.ADDED_IN_V15["policy"] + A.ADDED_IN_V20["policy"]],
                         ["A1", "A4", "A5", "A8", "A9", "A11", "B1", "B2", "B3", "C9S", "C9", "C10", "C11", "C11A", "C15", "C19", "C18", "C12", "C12A", "D0", "R0", "R1", "G1"])

    def test_the_whitelist_roster_is_the_a8_census_and_its_quorum_is_c12(self):
        """Spec T9 §4: WHITELIST_ROSTER is the A8 census names and WHITELIST_QUORUM is the C12 answer, so the harness's expectation is the charter's."""
        census_names = [e["name"] for e in A.POLICY_ANSWERS["A8"]["entries"]]
        self.assertEqual(list(A.WHITELIST_ROSTER), census_names)
        self.assertEqual(list(A.WHITELIST_ROSTER), [A.PEOPLE[k].name for k in A.CENSUS_ORDER])
        self.assertEqual(A.WHITELIST_QUORUM, int(A.POLICY_ANSWERS["C12"]["choice"]))
        self.assertEqual(A.WHITELIST_QUORUM, 2)
        # a roster of four at a quorum of two can meet its quorum: the finding of the second live run was the harness's, not the estate's
        self.assertGreaterEqual(len(A.WHITELIST_ROSTER), A.WHITELIST_QUORUM)
        # C12A is No, so C12's one number governs every change family (onboardingcompiler.ts, governanceRecordsFor)
        self.assertEqual(A.POLICY_ANSWERS["C12A"]["choice"], "No")

    def test_the_payments_the_spec_decided_on_the_testnet(self):
        # Spec T14 §1: P1 US$1.25 (within the holder's figure), P2 US$4.99 (two signatures), P3 US$12.00 (three) — the book on the AEREDIUM testnet (Spec T24)
        book = A.PAYMENTS_ON_THE_TESTNET
        self.assertEqual([(p.key, p.amount, p.expect) for p in book],
                         [("P1", "1.25", "proceeds to approval"), ("P2", "4.99", "waits"), ("P3", "12.00", "held")])
        self.assertEqual(book[0].amount_minor, "1250000")
        self.assertEqual(book[1].amount_minor, "4990000")
        self.assertEqual(book[2].amount_minor, "12000000")
        self.assertEqual(T.payments_total([p.amount for p in book]), "18.24", "the three payments together: what the Treasury pays a fresh Holdings on the testnet")
        self.assertLess(int(book[0].amount_minor) // 10000, int(A.MONEY["holder_alone_cents"]), "P1 is within the holder's own figure")
        self.assertLess(int(book[1].amount_minor) // 10000, int(A.MONEY["two_signatures_cents"]), "P2 is within the two-signature figure")
        self.assertGreater(int(book[2].amount_minor) // 10000, int(A.MONEY["two_signatures_cents"]), "P3 is above the two-signature figure, and above the hold")
        self.assertEqual(book[0].payee_key, "NORTHWIND_ETHEREUM")
        self.assertIsNone(book[1].payee_key, "the second payment goes to an address not on the list")
        self.assertEqual(book[2].payee_key, "CONTOSO_ETHEREUM")
        for chain in T.TESTNET_CHAIN_NAMES:
            self.assertIs(A.payments_for(chain), book, chain)

    def test_the_payments_the_owner_decided_on_a_real_chain(self):
        # Spec T24 §3 (the owner: "No more than $1."): HH-0001 US$0.50, HH-0002 US$0.01, HH-0003 US$0.49 — one dollar in all, every one to the owner's wallet
        book = A.PAYMENTS_ON_A_REAL_CHAIN
        self.assertEqual([(p.key, p.amount, p.invoice) for p in book], [("P1", "0.50", "HH-0001"), ("P2", "0.01", "HH-0002"), ("P3", "0.49", "HH-0003")])
        self.assertEqual([p.amount_minor for p in book], ["500000", "10000", "490000"])
        self.assertEqual(T.payments_total([p.amount for p in book]), "1.00")
        self.assertEqual(A.payments_total_minor(book), T.ONE_DOLLAR_MINOR)
        self.assertEqual([p.payee_key for p in book], ["NORTHWIND_ETHEREUM", None, "CONTOSO_ETHEREUM"], "the same payees, the same one-off; only the figures moved")
        self.assertEqual([p.invoice for p in book], [p.invoice for p in A.PAYMENTS_ON_THE_TESTNET])
        # the holds and the tiers are T14's, so by the charter's own arithmetic nothing here is held by the band and nothing asks a second hand
        for p in book:
            self.assertLess(int(p.amount_minor) // 10000, int(A.MONEY["per_payment_cents"]), "%s is under the hold" % p.key)
            self.assertLessEqual(int(p.amount_minor) // 10000, int(A.MONEY["holder_alone_cents"]), "%s is within the holder's own figure" % p.key)
        self.assertEqual([p.expect for p in book], ["proceeds to approval", "wait where the destination is new (Spec 69)", "proceeds to approval"], "the words say what the figures can meet")
        for chain in ("arbitrum", "ethereum", "base"):
            self.assertIs(A.payments_for(chain), book, chain)
        # the book in force follows PAYEE_CHAIN, read at call time
        self.assertEqual(T.PAYEE_CHAIN, "arbitrum")
        self.assertIs(A.payments(), book)
        self.assertEqual(A.PAYMENTS, book)
        with unittest.mock.patch.object(T, "PAYEE_CHAIN", "aeredium-testnet"):
            self.assertIs(A.payments(), A.PAYMENTS_ON_THE_TESTNET)
            self.assertEqual(A.payments_total_minor(), 18240000)
        self.assertIs(A.payments(), book)


class TheBookAnswersCatalogVersion14(unittest.TestCase):
    """Spec T11: the fixture of the pages served on 21 September plus the seven; no id is missing, and the new shapes are the estate's."""

    def setUp(self):
        self.data = served_fixture()
        self.pages = served_and_added()

    def test_the_fixture_is_the_run_of_21_september_that_stopped_at_c11a_and_wo1(self):
        self.assertEqual(self.data["run"]["report"], "aer360-harness-2026-09-21.md")
        self.assertEqual(self.data["run"]["startedAt"], "2026-09-21T20:55:56.193+10:00")
        self.assertEqual(self.data["run"]["stoppedAt"], {"policy": "C11A", "wallet_account": "WO1"})
        self.assertEqual([p["questionId"] for p in self.data["served"]["policy"]],
                         ["A1", "A4", "A5", "A8", "A9", "A11", "B1", "B2", "B3", "C9S", "C9", "C10", "C11", "C11A"])
        self.assertEqual([p["questionId"] for p in self.data["served"]["wallet_account"]],
                         ["W0", "WN", "W1", "O1", "O2", "O3", "O4", "PN0", "PN1", "WQ", "WA1", "WA2", "WO1"])
        self.assertEqual(self.data["catalog"]["version"], 14)
        self.assertEqual(self.data["catalog"]["addedInVersion14"], {"policy": ["C11A", "C11C", "C19"], "wallet_account": ["WO1", "WO2", "WO3", "WO4"]})
        self.assertEqual(len(self.pages), 27 + 5, "27 pages served, and the five of the seven the run never reached")

    def test_the_book_keeps_the_record_of_the_seven_version_14_added(self):
        """Spec T11 stated version 14 and the seven; Spec T27 states 15 (TheBookAnswersCatalogVersion15) and keeps ADDED_IN_V14 as the record of T11."""
        self.assertEqual(A.ADDED_IN_V14, {"policy": ("C11A", "C11C", "C19"), "wallet_account": ("WO1", "WO2", "WO3", "WO4")})
        self.assertEqual(self.data["catalog"]["source"], "aeredium/AERAccounts apps/server/src/services/questioncatalog.ts at cf3be4a (Spec 92), CATALOG_VERSION = 14",
                         "the record of 21 September names the catalog the book read that night")

    def test_every_question_the_estate_served_plus_the_seven_has_an_answer_of_its_kind_no_id_missing(self):
        for interview_type, page in self.pages:
            qid, kind = page["questionId"], page["kind"]
            book = A.ANSWERS[interview_type]
            self.assertIn(qid, book, "no answer for %s %s (%s): %s" % (interview_type, qid, kind, page["prompt"]))
            self.assertEqual(A.kind_of(interview_type, qid), kind, "the book knows %s as another kind" % qid)
            self.assertIn(A.SHAPE_OF_KIND[kind], book[qid], "the answer to %s (%s) carries no %r" % (qid, kind, A.SHAPE_OF_KIND[kind]))
            if page.get("options") and kind != "currency":
                chosen = [book[qid]["choice"]] if "choice" in book[qid] else list(book[qid].get("choices", []))
                for choice in chosen:
                    self.assertIn(choice, page["options"], "%s's answer %r is not among the options the estate serves" % (qid, choice))

    def test_every_served_page_of_the_run_is_answered_from_the_book_c11a_and_wo1_included(self):
        """The two pages the run stopped on are answered now, and answer_for checks each choice against the options the page offered."""
        for interview_type, page in self.pages:
            if page["questionId"] in ("C11C", "C19", "WO2", "WO3", "WO4"):
                continue  # never served that night
            value = A.answer_for(interview_type, page)
            self.assertEqual(value, A.ANSWERS[interview_type][page["questionId"]])
        c11a = next(p for t, p in self.pages if p["questionId"] == "C11A")
        self.assertEqual(A.answer_for("policy", c11a), {"choice": "The people who may change these rules, at the number you set for a change"})
        wo1 = next(p for t, p in self.pages if p["questionId"] == "WO1")
        self.assertEqual(A.answer_for("wallet_account", wo1), A.ACCOUNT_ANSWERS["WO1"])

    def test_the_seven_carry_the_catalogs_own_words(self):
        added = {p["questionId"]: p for pages in self.data["added"].values() for p in pages}
        self.assertEqual(A.question("policy", "C11A").options, added["C11A"]["options"])
        self.assertEqual(A.question("policy", "C19").options, added["C19"]["options"])
        self.assertEqual(A.question("wallet_account", "WO1").options, added["WO1"]["options"])
        self.assertEqual(A.question("wallet_account", "WO1").kind, "person_or_none")
        self.assertEqual(A.question("policy", "C11C").depends_on, {"questionId": "C11A", "oneOf": [A.PAYEE_APPROVAL_CFO]})
        self.assertEqual(A.question("wallet_account", "WO3").depends_on, {"questionId": "WO1", "oneOf": [A.HOLDER_PERSON]})
        for qid in ("WO1", "WO2", "WO4"):
            self.assertEqual(A.question("wallet_account", qid).depends_on, added[qid]["dependsOn"], qid)
        w1 = next(p for t, p in self.pages if p["questionId"] == "W1")
        self.assertEqual(A.question("wallet_account", "W1").options, w1["options"], "W1 gained the customer's account in version 14")
        self.assertEqual(A.PAYEE_APPROVAL_CFO, "The company’s CFO, or the person the CFO has delegated")
        self.assertEqual(A.HOLDER_NO_ONE, "No one: this wallet is held by no person’s device and is visible and operated from AER 360 only")
        self.assertEqual(A.WRITTEN_ONE_DOLLAR, {"cents": "100"})
        self.assertEqual(added["WO3"]["written"], A.WRITTEN_ONE_DOLLAR)
        self.assertEqual(added["WO4"]["written"], A.WRITTEN_ONE_DOLLAR)

    def test_wo1_decodes_to_the_estates_person_or_none_shape(self):
        """services/onboarding.ts, case 'person_or_none': {choice, person: {name, email}} behind the first option."""
        wo1 = A.ACCOUNT_ANSWERS["WO1"]
        page = next(p for t, p in self.pages if p["questionId"] == "WO1")
        self.assertEqual(set(wo1.keys()), {"choice", "person"})
        self.assertEqual(wo1["choice"], page["options"][0], "the first option names one person")
        self.assertEqual(wo1["choice"], A.HOLDER_PERSON)
        self.assertEqual(set(wo1["person"].keys()), {"name", "email"})
        self.assertEqual([f["key"] for f in page["listFields"]], ["name", "email"])
        self.assertEqual(wo1["person"], {"name": "Ben Signatory", "email": A.PEOPLE["ben"].email}, "Ben holds the wallet; he is its Officer")
        self.assertEqual(A.WALLET_HOLDER, "ben")
        self.assertEqual(A.WALLET_HOLDER_TITLE, "Officer")
        self.assertEqual(A.SHAPE_OF_KIND["person_or_none"], "choice")

    def test_wo2_names_one_third_party_with_a_title_of_the_three(self):
        wo2 = A.ACCOUNT_ANSWERS["WO2"]
        page = next(p for t, p in self.pages if p["questionId"] == "WO2")
        self.assertEqual(len(wo2["entries"]), 1)
        entry = wo2["entries"][0]
        self.assertEqual(list(entry.keys()), [f["key"] for f in page["listFields"]], "name, surname, email, title — as the page's fields")
        self.assertEqual(entry, {"name": "Harriet", "surname": "Founder", "email": A.PEOPLE["harriet"].email, "title": "CEO"})
        title_field = next(f for f in page["listFields"] if f["key"] == "title")
        self.assertEqual(title_field["options"], ["CEO", "CFO", "COO"])
        self.assertIn(entry["title"], title_field["options"])
        self.assertIn(entry["title"], A.THIRD_PARTY_TITLES)
        self.assertEqual(A.THIRD_PARTY_TITLES, ("CEO", "CFO", "COO"))

    def test_wo4_is_above_wo3_and_neither_is_the_written_dollar(self):
        wo3, wo4 = A.ACCOUNT_ANSWERS["WO3"], A.ACCOUNT_ANSWERS["WO4"]
        self.assertEqual(wo3, {"cents": "200"}, "US$2.00 — the holder alone (Spec T14: the book pays in cents)")
        self.assertEqual(wo4, {"cents": "1000"}, "US$10.00 — two signatures enough (Spec T14)")
        self.assertGreater(int(wo4["cents"]), int(wo3["cents"]), "the compiler refuses at the read-back where WO4 is not above WO3")
        self.assertNotEqual(wo3, A.WRITTEN_ONE_DOLLAR)
        self.assertNotEqual(wo4, A.WRITTEN_ONE_DOLLAR)
        self.assertEqual(A.MONEY["holder_alone_cents"], wo3["cents"])
        self.assertEqual(A.MONEY["two_signatures_cents"], wo4["cents"])

    def test_the_tiers_name_three_people_between_wa1_and_wo2(self):
        """tiersNeedThreePeople: WA1's approvers and WO2's third party, each counted once by their work email, must be three."""
        emails = {e["email"].lower() for e in A.ACCOUNT_ANSWERS["WA1"]["entries"]} | {e["email"].lower() for e in A.ACCOUNT_ANSWERS["WO2"]["entries"]}
        self.assertGreaterEqual(len(emails), 3, "WA1 (Ada, Ben) and WO2 (Harriet)")
        self.assertEqual([e["name"] for e in A.ACCOUNT_ANSWERS["WA1"]["entries"]], ["Ada Approver", "Ben Signatory"], "WA1 gains Ben beside Ada")
        self.assertEqual(A.ACCOUNT_ANSWERS["WQ"]["choice"], "1", "WQ stays at one")
        for entry in A.ACCOUNT_ANSWERS["WA1"]["entries"]:
            self.assertEqual(list(entry.keys()), ["name", "email"])

    def test_c11a_is_the_change_approvers_and_agrees_with_the_whitelist_roster_and_c11c_is_written_all_the_same(self):
        self.assertEqual(A.POLICY_ANSWERS["C11A"]["choice"], A.PAYEE_APPROVAL_CHANGE_APPROVERS)
        self.assertEqual(A.POLICY_ANSWERS["C11A"]["choice"], "The people who may change these rules, at the number you set for a change")
        # the census at C12's count of two: the roster T10 asserts in S6
        self.assertEqual(list(A.WHITELIST_ROSTER), [e["name"] for e in A.POLICY_ANSWERS["A8"]["entries"]])
        self.assertEqual(A.WHITELIST_QUORUM, int(A.POLICY_ANSWERS["C12"]["choice"]))
        self.assertEqual(A.POLICY_ANSWERS["C11C"], {"entries": []}, "not served behind that answer; written all the same")
        self.assertNotIn("C11C", [q.id for q in A.expected_walk("policy")])

    def test_c9_is_arbitrum_one_which_spec_106_offers_and_the_page_of_21_september_did_not(self):
        """Spec T18 §1: the book answers C9 with Arbitrum One; OTHER_NETWORKS mirrors Spec 106's served list exactly; the page of 21 September offered three."""
        # Spec T35 (the estate's Spec AER360-ONE-1a): C9 names Solana beside Arbitrum One, both of Spec 106's offer; X1, of the trading dialect the book does not walk, stands as it was
        self.assertEqual(A.POLICY_ANSWERS["C9"], {"choices": ["Arbitrum One", "Solana"]})
        self.assertEqual(A.ACCOUNT_ANSWERS["X1"], {"choices": ["Arbitrum One"]}, "X1 reads the same list and the book answers it with the chain the payments are made on")
        self.assertEqual(A.OTHER_NETWORKS, ["Ethereum", "Arbitrum One", "Solana", "Bitcoin"])
        self.assertEqual(A.question("policy", "C9").options, self.data["spec106"]["options"])
        self.assertEqual(A.question("wallet_account", "X1").options, self.data["spec106"]["options"])
        self.assertEqual(self.data["spec106"]["questions"], {"policy": ["C9"], "wallet_account": ["X1"]})
        recorded = next(p for p in self.data["served"]["policy"] if p["questionId"] == "C9")
        self.assertEqual(recorded["options"], ["Ethereum", "Solana", "Bitcoin"], "the record of 21 September is not rewritten")
        self.assertEqual(recorded["options"], self.data["spec106"]["offeredOn21September"])
        with self.assertRaises(A.AnswerDoesNotFit) as caught:
            A.answer_for("policy", recorded)
        self.assertEqual(caught.exception.offered, ["Ethereum", "Solana", "Bitcoin"], "the book refuses to improvise on a page before Spec 106; S3 stops with its own sentence first")
        served_now = next(p for t, p in self.pages if p["questionId"] == "C9")
        self.assertEqual(A.answer_for("policy", served_now), {"choices": ["Arbitrum One", "Solana"]})
        for choice in A.POLICY_ANSWERS["C9"]["choices"]:
            self.assertIn(choice, self.data["spec106"]["options"], "%s is of Spec 106's offer" % choice)

    def test_c19_is_no_only_wallets_held_by_people_or_companies(self):
        page = next(p for t, p in self.pages if p["questionId"] == "C19")
        self.assertEqual(A.POLICY_ANSWERS["C19"], {"choice": "No — only wallets held by people or companies"})
        self.assertEqual(A.POLICY_ANSWERS["C19"]["choice"], A.VENUE_NO)
        self.assertEqual(page["options"], [A.VENUE_YES, A.VENUE_NO])


class TheBookAnswersCatalogVersion15(unittest.TestCase):
    """
    Spec T27: the two pages catalog version 15 added, from tests/fixtures/aer360-version-15-added.json (questioncatalog.ts at b523cbf), are
    answered in their kind and with the figures the harness estates' signing entries already carry; the book states version 15.
    """

    def setUp(self):
        with open(VERSION_15, "r", encoding="utf-8") as handle:
            self.data = json.load(handle)
        self.pages = self.data["added"]["policy"]

    def test_the_fixture_is_the_two_pages_as_the_catalog_defines_them(self):
        self.assertEqual(self.data["catalog"]["version"], 15)
        # Spec T35: the book reads version 24 at 096ae1c9 (A.CATALOG_SOURCE) and keeps what it read at version 15 on record beside it; this fixture is that record's
        self.assertEqual(self.data["catalog"]["source"], A.CATALOG_SOURCE_AT_VERSION_15, "the book keeps the record of the catalog the fixture was copied from")
        self.assertNotEqual(A.CATALOG_SOURCE, A.CATALOG_SOURCE_AT_VERSION_15, "and reads a later one since")
        self.assertEqual(self.data["catalog"]["addedInVersion15"], {"policy": ["C2", "C3"], "wallet_account": []})
        self.assertEqual((self.data["catalog"]["servedAfter"], self.data["catalog"]["servedBefore"]), ("C9", "C10"))
        self.assertEqual(self.data["added"]["wallet_account"], [], "version 15 adds nothing to the wallet account's interview")
        self.assertEqual([p["questionId"] for p in self.pages], ["C2", "C3"])
        for page in self.pages:
            self.assertEqual(list(page.keys()), ["questionId", "part", "kind", "prompt", "note", "required"], page["questionId"])
            self.assertEqual((page["part"], page["kind"], page["required"]), ("Part C — The company’s rules", "money", True), page["questionId"])
        self.assertEqual(self.pages[0]["prompt"], "Is there an amount so large that no one in this company should ever make a payment of it — no approval, no exception?")
        self.assertEqual(self.pages[1]["prompt"], "How much is the maximum total of payments that can be made daily?")
        # CEILING_NOTE: the blank field's discipline, then CHARTER_CEILINGS_REQUIRED and NOTHING_ALONE_IS_APPROVAL_NOT_ZERO (packages/shared/src/explain.ts)
        note = ("A blank field — you enter the amount yourself; no amounts are suggested. Recorded in US dollars, the base; your display currency is shown "
                "beside it as you type. The company ceiling (C2) and the daily total (C3) must each be a figure above zero: the signing platform refuses every "
                "payment on an account whose ceilings are not set. If no payment should leave on one person’s word, say so with the approvers in the questions "
                "that follow, never with a zero here.")
        self.assertEqual([p["note"] for p in self.pages], [note, note])
        # the record of 21 September is not touched: it neither asks nor adds the two
        served = served_fixture()
        self.assertEqual(served["catalog"]["version"], 14)
        self.assertFalse(any(p["questionId"] in ("C2", "C3") for pages in list(served["served"].values()) + list(served["added"].values()) for p in pages))

    def test_the_book_states_version_15(self):
        self.assertEqual(A.CATALOG_VERSION_ANSWERED, 26, "Spec HRW-3: the book answers version 26, read from the estate's code at 9d347790 (25 at f4201382, Spec T38; 24 at 096ae1c9, Spec T35)")
        self.assertEqual(A.CATALOG_VERSION_READ, 26, "Spec T35: the version read from the estate's code and the version answered are one")
        self.assertIn("b523cbf", A.CATALOG_SOURCE_AT_VERSION_15, "the merge commit of AERAccounts PR #137, kept as the record of what Spec T27 read")
        self.assertIn("CATALOG_VERSION = 15", A.CATALOG_SOURCE_AT_VERSION_15)
        self.assertIn(A.CATALOG_COMMIT, A.CATALOG_SOURCE, "the catalog read since Spec T35 names its own commit")
        self.assertIn("CATALOG_VERSION = 26", A.CATALOG_SOURCE)
        self.assertIn("CATALOG_VERSION = 25", A.CATALOG_SOURCE_AT_VERSION_25, "what Spec T38 read keeps its record")
        self.assertIn("CATALOG_VERSION = 24", A.CATALOG_SOURCE_AT_VERSION_24, "what Spec T35 read keeps its record")
        self.assertEqual(A.ADDED_IN_V15, {"policy": ("C2", "C3"), "wallet_account": ()})
        self.assertEqual(A.ADDED_IN_V14, {"policy": ("C11A", "C11C", "C19"), "wallet_account": ("WO1", "WO2", "WO3", "WO4")}, "the record of Spec T11 stands beside it")

    def test_the_two_are_answered_in_their_kind_and_the_book_carries_their_prompts_byte_for_byte(self):
        for page in self.pages:
            qid = page["questionId"]
            q = A.question("policy", qid)
            self.assertEqual((q.kind, q.depends_on, q.options, q.required), ("money", None, None, True), qid)
            self.assertEqual(A.kind_of("policy", qid), page["kind"])
            self.assertEqual(set(A.POLICY_ANSWERS[qid].keys()), {A.SHAPE_OF_KIND["money"]}, "{cents}, as every money answer")
            self.assertEqual(A.answer_for("policy", page), A.POLICY_ANSWERS[qid])
        self.assertEqual(A.answer_for("policy", self.pages[0]), {"cents": "10000"})
        self.assertEqual(A.answer_for("policy", self.pages[1]), {"cents": "100000"})
        with open(ANSWER_BOOK, "r", encoding="utf-8") as handle:
            book = handle.read()
        for page in self.pages:
            self.assertIn('%s "%s"' % (page["questionId"], page["prompt"]), book, "the comment beside the rows carries the catalog's prompt byte for byte")
        self.assertIn("SPEC T27 (8 October 2026): THE BOOK LEARNS CATALOG VERSION 15", A.__doc__)

    def test_the_policy_walk_places_the_two_after_c9_and_before_c10(self):
        ids = [q.id for q in A.expected_walk("policy")]
        self.assertEqual(ids[ids.index("C9S"):ids.index("C10") + 1], ["C9S", "C9", "C9B", "C2", "C3", "C10"], "Spec T32: C9B stands straight after C9, before the two")
        self.assertEqual(len(ids), 32, "Spec T35: the 26 of version 20 and the five that versions 17 and 18 added, none of them between C9 and C10; Spec T38: and C20 of version 25, after them")
        self.assertEqual(len([q for q in A.expected_walk("wallet_account") if q.id != "PN2"]), 18, "version 15 left the wallet account's walk unchanged")
        self.assertEqual(len(A.expected_walk("wallet_account")), 19, "Spec T35: and PN2, behind PN1's Yes, since the book records Cora Clerk's limit")
        catalog_ids = [q.id for q in A.POLICY_CATALOG]
        self.assertEqual(catalog_ids[catalog_ids.index("C9") + 1:catalog_ids.index("C10")], ["C9B", "C9C", "C2", "C3"], "Spec T35: C9C (version 21) stands behind C9B's Yes, before the two")

    def test_the_company_ceilings_are_never_beneath_the_wallets_own_figures(self):
        """Spec T27 §2, the Attacker: the book cannot answer the company's ceilings beneath its own wallet's figures."""
        cents = lambda book, qid: int(book[qid]["cents"])  # noqa: E731
        self.assertGreaterEqual(cents(A.POLICY_ANSWERS, "C2"), cents(A.ACCOUNT_ANSWERS, "O2"), "the company ceiling (C2) at or above the account's hold (O2)")
        self.assertGreaterEqual(cents(A.POLICY_ANSWERS, "C3"), cents(A.ACCOUNT_ANSWERS, "O1"), "the daily total (C3) at or above the account's day (O1)")
        self.assertGreater(cents(A.POLICY_ANSWERS, "C3"), cents(A.ACCOUNT_ANSWERS, "O1"), "a company's daily total is above a wallet's day")
        self.assertGreaterEqual(cents(A.POLICY_ANSWERS, "C2"), int(A.MONEY["holder_alone_cents"]), "and above the holder's own figure (WO3)")
        for payment in A.PAYMENTS_ON_A_REAL_CHAIN:
            self.assertLess(int(payment.amount_minor) // 10000, cents(A.POLICY_ANSWERS, "C2"), "%s is far under C2 (Spec T24's one dollar)" % payment.key)

    def test_the_two_figures_are_the_ones_the_harness_estates_entries_already_carry(self):
        self.assertEqual((A.POLICY_ANSWERS["C2"], A.POLICY_ANSWERS["C3"]), ({"cents": "10000"}, {"cents": "100000"}),
                         "US$100 per payment and US$1,000 per day: on 1 October 2026 the operator set every signing entry of Harness Holdings and Harness "
                         "Treasury to 100 and 1,000 by the platform road, and the once-run road of 8 October reported both estates `already` at those "
                         "figures — the book's charter and the estates' entries agree, so the write of a re-answered interview fills nothing")
        self.assertEqual(A.MONEY["company_ceiling_cents"], "10000")
        self.assertEqual(A.MONEY["daily_total_cents"], "100000")
        self.assertEqual(A.POLICY_ANSWERS["C2"]["cents"], A.MONEY["company_ceiling_cents"])
        self.assertEqual(A.POLICY_ANSWERS["C3"]["cents"], A.MONEY["daily_total_cents"])
        # whole dollars, so the platform's rounding up (dollarsCeilingOf) changes nothing: the read-back says US$100 and US$1,000, no rounding clause
        self.assertEqual(int(A.MONEY["company_ceiling_cents"]) % 100, 0)
        self.assertEqual(int(A.MONEY["daily_total_cents"]) % 100, 0)


class AnswerForAServedPage(unittest.TestCase):
    def test_a_known_question_answers_from_the_book_and_checks_the_options_the_page_offers(self):
        page = {"questionId": "A9", "kind": "single_choice", "prompt": "Will anyone stand at a level beneath you…", "options": A.question("policy", "A9").options}
        self.assertEqual(A.answer_for("policy", page), A.POLICY_ANSWERS["A9"])
        currency = {"questionId": "A5", "kind": "currency", "prompt": "What currency…", "options": ["AUD", "EUR", "USD"]}
        self.assertEqual(A.answer_for("policy", currency), {"text": "AUD"})

    def test_an_unknown_question_stops_with_its_id_prompt_and_kind(self):
        with self.assertRaises(A.UnknownQuestion) as caught:
            A.answer_for("policy", {"questionId": "Z9", "kind": "money", "prompt": "How much may the moon cost?", "options": None})
        self.assertEqual((caught.exception.question_id, caught.exception.kind, caught.exception.prompt), ("Z9", "money", "How much may the moon cost?"))
        self.assertIn("Z9", str(caught.exception))
        self.assertIn("How much may the moon cost?", str(caught.exception))

    def test_a_choice_the_page_does_not_offer_stops_with_the_options_offered(self):
        with self.assertRaises(A.AnswerDoesNotFit) as caught:
            A.answer_for("policy", {"questionId": "A9", "kind": "single_choice", "prompt": "…", "options": ["Yes", "No"]})
        self.assertEqual(caught.exception.offered, ["Yes", "No"])
        with self.assertRaises(A.AnswerDoesNotFit):
            A.answer_for("policy", {"questionId": "A5", "kind": "currency", "prompt": "…", "options": ["USD", "EUR"]})

    def test_a_kind_that_moved_stops_the_run(self):
        with self.assertRaises(A.AnswerDoesNotFit) as caught:
            A.answer_for("policy", {"questionId": "C10", "kind": "money", "prompt": "…", "options": None})
        self.assertIn("the estate serves it as money", caught.exception.cause)


if __name__ == "__main__":
    unittest.main()
