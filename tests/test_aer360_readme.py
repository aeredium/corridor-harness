"""The README section and the CHANGELOG say the things a founder running the estate harness has to be told (Spec T7)."""
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aer360_harness as H  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Spec T38 (20 December 2026): the thirteen stations of the estate of 20 December 2026, by the names the README and the CHANGELOG give them
T38_STATIONS = ("S7i-1", "S7i-2", "S7r-1", "S7r-2", "S7g", "S7w-1", "S7w-2", "S7w-3", "S7v", "S7x-1", "S7x-2", "S7c-1", "S7c-2")


def read(name):
    with open(os.path.join(ROOT, name), "r", encoding="utf-8") as handle:
        return handle.read()


class EstateHarnessReadmeTest(unittest.TestCase):
    def setUp(self):
        self.text = read("README.md")
        self.section = self.text.split("## The estate harness", 1)[1]

    def test_the_readme_has_the_estate_harness_section_after_the_corridors(self):
        self.assertIn("## The estate harness", self.text)
        self.assertLess(self.text.index("## The tests of the harness itself"), self.text.index("## The estate harness"))

    def test_it_states_the_two_laws_and_what_it_needs(self):
        self.assertIn("The harness is the founder, not a judge.", self.section)
        self.assertIn("A failure is evidence, not a verdict.", self.section)
        self.assertIn("/usr/bin/openssl", self.section)
        self.assertIn("http.cookiejar", self.section)
        self.assertIn("`none`", self.section)

    def test_it_names_the_estate_the_people_and_the_money(self):
        for words in ("Harness Holdings Pty Ltd", "Harriet Founder", "Ada Approver", "Ben Signatory", "Cora Clerk", "Operating account",
                      "10,000", "50,000", "250,000", "Northwind Supplies", "Contoso Legal", "1,250", "4,999.99", "12,000",
                      # Spec T14: the book pays in cents, and the paragraph says so beside the figures it had
                      "in cents since Spec T14", "US$10.00", "US$50.00", "US$250.00", "US$2.00 and US$10.00", "US$1.25", "US$4.99", "US$12.00",
                      "scaled every money answer by a thousand", "Harness Treasury, a second workspace, pays Holdings the shortfall first"):
            self.assertIn(words, self.section, words)
        self.assertIn("harness+<first>@aeredium.io", self.section)
        self.assertIn("`--treasury-invite <link>`", self.section)

    def test_it_names_the_twelve_stations_and_the_three_hats(self):
        for station, title in H.STATIONS:
            self.assertIn(station, self.section)
        for hat in ("auditor", "attacker", "optimizer"):
            self.assertIn(hat, self.section)

    def test_it_says_where_the_keys_live_and_that_the_link_is_a_secret(self):
        self.assertIn("~/.aer360-harness/<estate>/<person>.json", self.section)
        self.assertIn("0600", self.section)
        self.assertIn("never pasted into a chat", self.section)

    def test_it_lists_the_options_and_the_commands_are_this_repositorys(self):
        for option in ("--base", "--invite", "--from S5", "--dry", "--out", "--fresh"):
            self.assertIn(option, self.section, option)
        self.assertIn("python3 aer360_harness.py --dry", self.section)
        self.assertIn("python3 -m unittest discover tests", self.section)

    def test_it_names_the_report_and_says_it_names_no_real_person(self):
        self.assertIn("aer360-harness-<date>.md", self.section)
        self.assertIn("names no real person and no real company", self.section)

    def test_it_records_what_the_code_and_the_spec_disagree_on(self):
        self.assertIn("version 12", self.section)
        self.assertIn("C16", self.section)
        self.assertIn("standsWritten", self.section)
        self.assertIn("one role-bearing credential", self.section)
        self.assertIn("funding account", self.section)

    def test_it_does_not_disturb_the_corridors_guarded_sentences(self):
        self.assertEqual(len([l for l in self.section.splitlines() if "have passed in the same run" in l]), 0)
        for prefix in ("Runs by itself: ", "Left to a person, ", "Pauses for the owner's passkey"):
            self.assertFalse(any(l.startswith(prefix) for l in self.section.splitlines()), prefix)


    def test_it_says_what_the_law_says_and_what_the_harness_expects_since_spec_t8(self):
        self.assertIn("Spec T8, 20 September 2026", self.section)
        self.assertIn("Unless it is stipulated explicitly in the questionnaire, it must be accepted", self.section)
        self.assertIn("accepted, as the law says (Bear, 20 September 2026: unless the questionnaire stipulates otherwise, an address is accepted)", self.section)
        self.assertIn("a finding only if refused", self.section)
        self.assertIn("compared by content", self.section)
        self.assertIn("`name — role — email`", self.section)
        self.assertIn("`jsonb`", self.section)
        self.assertIn("not compared: no rendering for kind <k>", self.section)
        self.assertIn("the invitation road sends the email before it answers, which is where its four seconds go", self.section)
        self.assertIn("reported and not judged", self.section)
        self.assertIn("*last run* column", self.section)
        self.assertIn("closed, still open or new", self.section)
        self.assertIn("The Python confirms what was fixed.", self.section)
        self.assertIn("`tests/fixtures/aer360-dry-calls.txt`", self.section)
        self.assertNotIn("the read-back word for word against the answers given", self.section, "the comparison is by content now")

    def test_it_says_a_payee_is_whitelisted_at_its_quorum_since_spec_t9(self):
        self.assertIn("Spec T9, 20 September 2026", self.section)
        self.assertIn("S6 presses until the quorum is met", self.section)
        self.assertIn("governanceSignersFor", self.section)
        self.assertIn("may_still_approve", self.section)
        self.assertIn("1 of 2 approvals recorded for this address. One more is needed, from", self.section)
        self.assertIn("a quorum that exceeds its roster", self.section)
        self.assertIn("read from the row whose `id` is this run's `payee_id`, never by address", self.section)
        self.assertIn("WHITELIST_ROSTER", self.section)
        self.assertIn("WHITELIST_QUORUM", self.section)

    def test_it_says_every_person_is_brought_in_on_their_own_credential_since_spec_t10(self):
        self.assertIn("Spec T10, 20 September 2026", self.section)
        self.assertIn("compares the session's `credentialId` with the founder's", self.section)
        self.assertIn("brings them in again", self.section)
        self.assertIn("`~/.aer360-harness/<estate>/<person>-2-<date>.json`", self.section)
        self.assertIn("never over it", self.section)
        self.assertIn("a credential of <name>'s own, not the founder's", self.section)
        self.assertIn("already on their own credential", self.section)
        self.assertIn("`enrolled_not_seated` or names a credential other than her session's", self.section)
        self.assertIn("a grant the estate refuses is a finding in the estate's words", self.section)
        self.assertIn("`sharesCredentialWith`", self.section)
        self.assertIn("shares a credential with …; invite them again to give them their own", self.section)
        self.assertIn("the frozen fixture is 134 lines", self.section)
        self.assertIn("S6 is Spec T9's, unchanged", self.section)
        self.assertIn("requires the `approver` standing", self.section)
        self.assertIn("`SIGNATURE_NOT_COUNTED`", self.section)
        self.assertIn("`validateMultisigSigner`", self.section)
        self.assertIn("`before_spec_91=True`", self.section)
        self.assertIn("until Spec 91; see Spec T10 below", self.section)


    def test_it_says_the_book_learned_catalog_version_14_and_what_the_auditor_reads_back_since_spec_t11(self):
        self.assertIn("Spec T11, 21 September 2026", self.section)
        self.assertIn("aer360-harness-2026-09-21.md", self.section)
        self.assertIn("commit cf3be4a, `CATALOG_VERSION 14`", self.section)
        for words in ("*The people who may change these rules, at the number you set for a change*", "*No — only wallets held by people or companies*",
                      "*One person, named here*", "`{choice, person: {name, email}}`", "Harriet Founder, CEO", "2,000.00 (the holder alone)", "10,000.00 (two signatures enough)",
                      "WA1 gains Ben beside Ada", "WQ stays at one", "`CATALOG_VERSION_ANSWERED = 14` (15 since Spec T27, below)", "the estate states no catalog version on the roads a browser walks",
                      "`tests/fixtures/aer360-served-2026-09-21.json`", "`payeeApproval` is the change-approvers answer", "`payeeVenueContracts` is `refused`",
                      "`{held: by_person, name: Ben Signatory, email, title: Officer}`", "`signingTiers.holderAloneUpToCents` is `200000`", "`twoSignaturesUpToCents` `1000000`",
                      "never as the written *US$1 and 00 cents.*", "*You answered No: such an address will be refused when entered.*",
                      "no `payeeApproval`, no `holder`", "`PAYEE_IS_VENUE_CONTRACT`, 422",
                      "*This address is the contract of Uniswap v3 on ethereum. Your charter says a payee must be a wallet held by a person or a company (question C19). Nothing was saved.*",
                      "keeps the expectation of 20 September", "*within the holder's own figure (US$2,000.00), one signature — the holder's*",
                      "*two signatures (above US$2,000.00, up to US$10,000.00)*", "*three signatures (above US$10,000.00)*", "invents no source account",
                      "the frozen fixture is 141 lines", "`refuses_venue_contract=None` follows the charter", "`catalog_version=12` leaves the seven out"):
            self.assertIn(words, self.section, words)
        # Spec T27: the living sentence tells the truth of today — version 15 — and keeps where version 14 came from
        self.assertIn("the catalog is version 15 since AER 360 Spec AER360-115, see Spec T27 below; it was version 14 from AER 360 Spec 92, see Spec T11", self.section)
        self.assertNotIn("the catalog is version 14 since AER 360 Spec 92", self.section)
        self.assertIn("since Spec T11 the probe reads the charter's answer to C19 at run time", self.section)
        self.assertIn("a finding only if refused", self.section, "Spec T8's sentence stands, for an estate whose C19 is Yes")

    def test_it_says_the_harness_follows_a_walk_back_since_spec_t12(self):
        self.assertIn("Spec T12, 21 September 2026", self.section)
        self.assertIn("aer360-harness-2026-09-21-223148.md", self.section)
        self.assertIn("AER 360 Spec 95", self.section)
        for words in ("A walk-back is followed, once per question", "`CHARTER_INCOMPLETE` with `walkBackTo`",
                      "walked back to WA1: <the estate's sentence>; answered from the book and returned to the read-back",
                      "walked back to twice is a failure with both sentences", "applies to S3 and S5 alike",
                      "take their expectation from the answer book for every question the read-back carries",
                      "how many lines came from this run's answers and how many from the book",
                      "the whitelist door admits any active roster signer", "the roster is the census of four at two",
                      "in order with the founder last", "pressing on past a `SIGNATURE_NOT_COUNTED` refusal",
                      "Ada refused, Ben and Cora counted, two of four", "bound to her retired credential",
                      "the census signs it at Spec 99", "a note, not a finding, because the estate is telling the truth",
                      "S7 is unchanged and still waits on Spec 98's funding wallet"):
            self.assertIn(words, self.section, words)


    def test_it_says_the_harness_births_and_funds_the_wallet_since_spec_t13(self):
        self.assertIn("Spec T13, 22 September 2026", self.section)
        self.assertIn("aer360-harness-2026-09-21-234438.md", self.section)
        self.assertIn("AER 360 Spec 98", self.section)
        for words in ("S5 ends by giving the estate its funding wallet", "`POST /v1/workspace/funding-wallet`", "`funding-wallet:<workspace id>:<issuedAtMs>`",
                      "`workspace.funding_wallet`", "funding wallet: <address> on <home stack>, key <id>", "`WALLET_BIRTH_REFUSED` carries the gateway's sentence",
                      "`GATEWAY_UNAVAILABLE` is a fault", "`FUNDING_WALLET_ALREADY_BORN` is never met", "S5 funds the wallet from the faucet, once, as the founder would",
                      "`https://testnet.rpc.aeredium.io`", "`https://aeredium.io/faucet-api/request`", '`{"address": "<address>"}`',
                      "four payments per wallet and eight per IP in a day, and 200 SEAR across everyone", "never asks twice in one run and never invents a balance",
                      "never judged as the estate's", "S6 judges the register, not the press",
                      "the platform counted 2 of 2 and the register reads proposed; the estate's mirror disagrees with the platform",
                      "S7 says what the payments would need", "US$18,249.99 of USDC", "never mints or moves the asset", "The report names the wallet",
                      "`transactable True`", "no address of the faucet's or the treasury's", "143 → 150"):
            self.assertIn(words, self.section, words)


    def test_it_says_the_approvers_sign_adas_seat_home_and_s6_counts_ada_since_spec_t15(self):
        self.assertIn("Spec T15, 22 September 2026", self.section)
        self.assertIn("aer360-harness-2026-09-22-135010.md", self.section)
        self.assertIn("AER 360 Spec 99 (aeredium/AERAccounts, commit 33e039c)", self.section)
        for words in ("S4 signs the pending roster changes", "`GET /v1/roster/changes`", "`roster-change:<workspace id>:<pendingTxId>:<issuedAtMs>`", "`roster.change`",
                      "`POST /v1/roster/changes/{pendingTxId}/sign`", "reading `signaturesCollected` after each, until the estate reports it applied",
                      "asserts the change applied with its seat naming the owner's current credential in the estate's short form",
                      "Ben Signatory counted (1 of 2); Cora Clerk counted (2 of 2); applied: the seat now names",
                      "judged for Rule 13 the way S10 judges every refusal and reported in the estate's words", "`CHANGE_SIGNER_NOT_ON_ROSTER`", "`APPROVER_ALREADY_SIGNED`",
                      "`SIGNATURE_NOT_COUNTED` (the platform's *not authorized*)", "`PLATFORM_REFUSED`", "*conflict: pending transaction expired*",
                      "the move is proposed afresh once; a second expiry fails S4 naming the ceremony", "S4 does nothing new and says so in one line",
                      "S6 expects Ada to count", "Ada's press counted (1 of 2) and Ben's (2 of 2), stops at the count so Cora is not asked", "*entry is already active*",
                      "a `SIGNATURE_NOT_COUNTED` for a person whose seat S4 just moved is a finding, not a note", "S10 reads the trail", "`GET /v1/export/audit`",
                      "`roster.seat_rebound`", "SPEC.md spells it `roster.seat.rebound`", "naming the ceremony and every signer", "drops Spec T12's note",
                      "Two disagreements carried to Bear, not silently resolved", "not at a sign-in", "never from login/verify",
                      "Granting <who>'s seat again in this room, or <who> redeeming a fresh invitation, proposes the move afresh", "`POST /v1/approver-seats/grant`",
                      "a roster change this estate did not propose", "does not guess whose seat it moves", "the platform's ceremony is content-bound",
                      "`sign_the_roster_changes`", "150 → 156", "`change_roster`", "`before_spec_99`", "`ceremony_lapses`", "`lapse_after_first_signature`", "`account_email`"):
            self.assertIn(words, self.section, words)
        self.assertLess(self.section.index("Spec T13, 22 September 2026"), self.section.index("Spec T15, 22 September 2026"))

    def test_it_says_the_harness_grants_a_stale_seat_again_since_spec_t17(self):
        self.assertIn("Spec T17, 23 September 2026", self.section)
        self.assertIn("aer360-harness-2026-09-22-214017.md", self.section)
        self.assertIn("it does not recognise your key as one of this wallet's signatories", self.section)
        for words in ("the seat view has no onRoster; skipping", "`GET /v1/approver-seats`", "`GET /v1/roster/changes`",
                      "`harness+<name>@aeredium.io`, never by display name", "a change already awaits; not granted",
                      "`propose_the_move_afresh`", "`REPROPOSALS_AT_MOST`", "*moved at once*", "two passkeys enrolled; not granted",
                      "not of the harness; not granted", "unverified: <rosterSaid>", "A `true` seat prints nothing",
                      "change <id> moves <who>'s seat to a credential the harness does not hold; not signed",
                      "never the stale seat's owner, and — where they have a seat row in the seats view — reading `onRoster: true`", "is able on the list's word alone",
                      "<n> required, <m> able", "grants no further seat", "up to three times over a bounded wait",
                      "*<k> of <n> signatures*", "for a person whose seat read `null` the finding cites the unverified seat",
                      "One note per seat granted", "*Spec 95 opened a governed ceremony to move it* is deleted", "it was never a fact",
                      "`onRoster`, `rosterSaid`", "156 → 159", "`seat_on_roster`", "`seats_override`",
                      "rerun once 105 is live", "count Ada 1 of 2", "Each of the spec's tests was red on main"):
            self.assertIn(words, self.section, words)
        self.assertLess(self.section.index("Spec T15, 22 September 2026"), self.section.index("Spec T17, 23 September 2026"))

    def test_it_says_the_harness_pays_in_cents_and_funds_holdings_from_the_treasury_since_spec_t14(self):
        self.assertIn("Spec T14, 22 September 2026, amended 22:35; built 24 September 2026", self.section)
        for words in ("US$18,249.99", "we are only using threshold signatures. There is no key anywhere to be found", "AER 360 Spec 104", "commit 8812c64", "platform Spec 154",
                      "*The book pays in cents.*", "US$2.00 (WO3) and US$10.00 (WO4)", "P1 US$1.25 (within the holder's figure), P2 US$4.99 (two signatures), P3 US$12.00 (three)",
                      "*The float is a workspace, not a file.*", "`~/.aer360-harness/harness-treasury/`", "`harness+treasury@aeredium.io`", "`--treasury-invite <link>`",
                      "`addressesOfCaller`", "`completeSeatOnCharterWrite`", "a funding wallet that did not stand before this run — the birth run",
                      "fund Harness Treasury: <address> on ethereum, then rerun", "US$50.00 covers two runs", "a Treasury born and already funded pays without a rerun",
                      "`GET /v1/workspace/funding-account/balances`", "one payment of one set, a declared one-off, approved with the Treasury founder's passkey", "`POST /v1/sets/{id}/execute`",
                      "Harness Treasury holds US$<x>; the run needs US$<y>; fund <address> on <chain>", "brings the Treasury in only where Holdings is short",
                      "an estate with no funding wallet has no address to fund", "*Harriet Founder (Harness Treasury)*", "refused at creation — <the estate's sentence>",
                      "*Gas is credited only on the review's GAS_SHORTFALL, and the refusal is proved first.*", "`GET /v1/gas/account`", "Gas account: US$…",
                      "Your gas account holds US$… This set needs at most US$… of gas. Nothing was sent. Buy gas below.", "That is S7a",
                      "`POST /v1/admin/accounts/{id}/gas-account/credits`", "sandbox run <run id>", "`aer360-harness-<run>-<workspace>-gas-<n>`", "`~/.aer360-harness/admin.env`",
                      "`AAP_ADMIN_BASE_URL` and `AAP_ADMIN_KEY`", "never in the repository, never printed",
                      "no gas credit road: the sandbox credits gas through the platform's admin road; file the credential in ~/.aer360-harness/admin.env",
                      "The card road is not walked by the harness", "*S7 is judged on money that moved.*", "Ben Signatory, Cora Clerk, then Ada Approver and Harriet Founder",
                      "`instruction.confirmed`", "`GET /v1/export/audit`", "`eth_call balanceOf`", "read at run time and never copied", "a missing RPC should make anybody worry",
                      "*The auditor counts the money.*", "reconcile to the cent", "*Two disagreements carried to Bear, not silently resolved.*", "This action needs an approver",
                      "*The minor-unit law reads a JSON integer.*", "`PlatformDouble`", "`UsdcChainDouble`", "159 → 193", "No ship: pull the run folder and rerun",
                      "the corridor's first real payment judged by the tiers and paid for from a gas account", "Each of the spec's tests was red on main"):
            self.assertIn(words, self.section, words)
        self.assertLess(self.section.index("Spec T17, 23 September 2026"), self.section.index("Spec T14, 22 September 2026"))


    def test_it_says_the_book_pays_on_arbitrum_since_spec_t18(self):
        self.assertIn("Spec T18, 24 September 2026, amended 16:55", self.section)
        for words in ("Let's move to Arbitrum.", "AER 360 Spec 106", "commit 2665c94", "`chainIdForName`: `arbitrum`, display name Arbitrum One, chain 42161",
                      "*The chain is one word in one place.*", "`PAYEE_CHAIN = \"arbitrum\"`", "`C9_NETWORK_CHOICE = \"Arbitrum One\"`",
                      "*fund Harness Treasury: <address> on arbitrum, then rerun*", "the suffix records where a label was minted, not where the payee pays", "so no address moved",
                      "`Ethereum, Arbitrum One, Solana, Bitcoin`", "proves the five move together",
                      "*The precondition is checked before anything is amended.*", "*Spec 106 is not live: C9 offers <list>; nothing amended*", "unconfirmed and uncompiled",
                      "*S3 judges the recorded networks, and prints the allowed ones.*", "`['aeredium', 'arbitrum']`",
                      "*the charter records the networks ['aeredium', 'ethereum'], not ['aeredium', 'arbitrum']: ethereum is recorded and not expected; arbitrum is expected and not recorded*",
                      "printed and not judged", "*S6 creates the payees on arbitrum and names what earlier runs left.*", "*created on arbitrum*",
                      "*the register also holds Northwind Supplies on ethereum: left alone, never paid*", "*S6 and S7 resolve a payee by (name, chain).*",
                      "*paid to the register's Northwind Supplies on arbitrum, whitelisted*",
                      "*no payee Northwind Supplies on arbitrum: the register holds Northwind Supplies on ethereum only, which is never paid; nothing was sent*",
                      "*The venue probe moves with them.*", "`UNISWAP_V3_ARBITRUM`", "`https://developers.uniswap.org/docs/protocols/v3/deployments/v3-arbitrum-deployments`",
                      "`0x68b3465833fb72A70ecDF485E0e4C7bD8665Fc45`", "the same address as on Ethereum", "read at run time, never written in a table of the harness's",
                      "*This address is the contract of Uniswap v3 on arbitrum. Your charter says a payee must be a wallet held by a person or a company (question C19). Nothing was saved.*",
                      "the checksum probe is unchanged", "193 → 194 lines", "`before_spec_106` and `recorded_chains`", "`hold_payee`",
                      "the tiers, the holds, the three payments and their outcomes stand as T14 left them", "USDC put on Ethereum under T14 stays there and does not count",
                      "Each of the spec's tests was red on main"):
            self.assertIn(words, self.section, words)
        self.assertLess(self.section.index("Spec T14, 22 September 2026"), self.section.index("Spec T18, 24 September 2026"))
        self.assertLess(self.section.index("Spec T18, 24 September 2026"), self.section.index("**Running it.**"))
        # the living paragraph names the chain the payees are created on
        self.assertIn("created on `arbitrum` since Spec T18", self.section)
        self.assertIn("The payments, in USDC on Arbitrum One from Cora:", self.section)


    def test_it_says_the_harness_signs_a_ceremony_as_two_people_since_spec_t19(self):
        self.assertIn("Spec T19, 25 September 2026", self.section)
        for words in ("AER 360 Spec 109", "commit e2dcc6e", "`whitelist_modify` on the NEW account", "202 `awaiting_approvals`", "`GET /v1/onboarding/ceremonies`",
                      "`POST /v1/onboarding/interviews/{id}/ceremonies/{pendingTxId}/sign`", "`onboarding.ceremony`", "`onboarding-ceremony:<workspace id>:<interview id>:<pendingTxId>:<issuedAtMs>`",
                      "*S14 — the write waits and two people sign.*", "A thirteenth station, walked after the three hats", "`Harness Holdings — approvals`", "resumed at that read and never started twice",
                      "WQ = 2 and WA1 naming Ada Approver and Ben Signatory", "`approvals_account_overrides`", "no charter and no receipt", "A 200 (the write finished at once) fails S14",
                      "the plan's capacity refuses a second account (Spec 97)", "*0 of 2*", "`callerMaySign` true, `callerName` their own", "`finish_awaiting`", "*1 of 2*", "`callerHasSigned`",
                      "`APPROVER_ALREADY_SIGNED`", "a second signature counted would be a finding", "whose signature finishes the write", "judged for Rule 13 as S10 judges them",
                      "`onboarding.interview_written`", "`pressedBy`", "`onboarding.ceremony_signed`", "`onboarding.write_awaiting_approvals`", "`onboarding.interview_write_failed`",
                      "the write answered `alreadyHeld` and birthed no second one", "*What a browser cannot see, said plainly:*", "no route lists an account's whitelist, and the page carries no receipt",
                      "*The harness never strands its estate.*", "*FAILED — prerequisite: <name> stands awaiting approvals and could not be finished*",
                      "*the write is waiting for approvals; S5 expects a write that finishes*", "HTTP 202 with the wait's body for S14, which alone accepts it", "**A rerun opens another account**",
                      "a stop that names none — a confirm or a compile answered a refusal code, a road refused — stays fail", "from the Outcome cell alone",
                      "each answer is judged against what the press expected", "the second press refused as `APPROVER_ALREADY_SIGNED` and nothing else",
                      "as the newest written charter", "a run resumed past S5 (`--from S6` or later)", "*A prerequisite is a failure with its own name.*", "**FAILED — prerequisite**", "red in the closing table",
                      "*S7 — FAILED — prerequisite — payments: Harness Treasury not born — no passkey is stored for its founder …*", "*Harness Treasury not funded*",
                      "S7's note beside the stop is gone", "a scenario that did not start has proven nothing", "`account_name_of_list`", "194 → 231 lines",
                      "`before_spec_109`", "`list_ceremony_lapses`", "`second_account_refused`", "`tests/fixtures/aer360-write-waits-for-approvals.json`",
                      "every run after it opens another account", "Each of the spec's tests was red on main"):
            self.assertIn(words, self.section, words)
        self.assertLess(self.section.index("Spec T18, 24 September 2026"), self.section.index("Spec T19, 25 September 2026"))
        self.assertLess(self.section.index("Spec T19, 25 September 2026"), self.section.index("**Running it.**"))
        self.assertIn("after the three hats, S14 The write that waits (Spec T19", self.section)
        self.assertIn("print every call of the thirteen stations", self.section)
        self.assertIn("a closing table of the thirteen stations (S1 to S12, then S14 since Spec T19)", self.section)


    def test_it_says_the_estate_pays_the_owners_wallet_since_spec_t24(self):
        self.assertIn("Spec T24, 3 October 2026", self.section)
        for words in ("*\"No more than $1.\"*", "*\"The money should always be paid to my MetaMask address. Always.\"*",
                      "*nothing here is a real counterparty's; every address is derived by the harness from a fixed seed — keccak-256 of the seed and a label, the last twenty bytes*",
                      "the run of 28 September paid US$18.24 to addresses nobody can spend from", "HH-0001 US$12.50 to Northwind, HH-0002 US$4.99 to an unlisted destination, HH-0003 US$0.75 to Contoso; Holdings fell from US$50.00 to US$31.76",
                      "the book at main split the same US$18.24 as 1.25, 4.99 and 12.00", "the register of 28 September is the truth of the split",
                      "*The owner's wallet is the payee on a real chain.*", "`~/.aer360-harness/payee.env`", "`OWNER_PAYEE_ADDRESS`, EIP-55 checksummed", "`OWNER_PAYEE_CHAIN`, which must equal `PAYEE_CHAIN`",
                      "`set_owner_payee.sh`", "never in the repository, in a test or in a fixture", "`OWNER_WALLET_FOR_TESTS`", "*both at <address>, the owner's wallet*",
                      "a checksum that does not spell itself", "`owner_payee_of`", "**FAILED — prerequisite**, *the owner's payee address not filed*",
                      "*the owner's payee address is not filed at ~/.aer360-harness/payee.env (OWNER_PAYEE_ADDRESS); on arbitrum the harness pays only the owner's own wallet; nothing was sent*",
                      "never a derived address on a real chain, by any path", "On the testnet the derived table is used as today",
                      "*The book's amounts on a real chain: 50, 1 and 49 cents.*", "HH-0001 US$0.50, HH-0002 US$0.01, HH-0003 US$0.49 — US$1.00 in all", "`PAYMENTS_ON_A_REAL_CHAIN`", "`PAYMENTS_ON_THE_TESTNET`",
                      "`payments()`, which reads `PAYEE_CHAIN` at call time", "`ONE_DOLLAR_MINOR`", "T24 left the gas credit of S7 as T14 made it", "no payment of the one-dollar book is held by the US$10.00 band (O2)",
                      "*wait where the destination is new (Spec 69)*", "*the one-dollar book (Spec T24): 0.50 USDC to the owner's wallet, under the US$10.00 hold (O2), so the band asks no second hand*", "`road_words`",
                      "is made only where P3 is above the hold", "never a finding that lies",
                      "*The one-off's proof is stated honestly.*", "`setgates.ts`, `isDestinationNew`", "HH-0001 pays the owner's wallet moments before HH-0002", "`one_off_words`",
                      "*the one-off destination is the owner's wallet, already paid by this estate, so Spec 69's hold is not provable this run*", "a pass with the words, not a failure",
                      "*the one-off destination is the owner's wallet, which this estate has never paid, so Spec 69's hold is provable this run*", "the owner's to rule on, said here rather than resolved silently",
                      "*S7 names where every cent went.*", "*P1 (0.50 USDC to <address>, the owner's wallet, expected to proceeds to approval): …*",
                      "*the payee on arbitrum: <address>, the owner's wallet (read from ~/.aer360-harness/payee.env; Spec T24)*",
                      "*Harness Holdings' USDC fell by US$1.00 and its gas account by US$0.93, US$1.93 in all — exactly the payments that landed (US$1.00) plus their gas (US$0.93)*",
                      "`<OWNER_PAYEE_ADDRESS from ~/.aer360-harness/payee.env>`", "the printer never reads the file", "231 → 234 lines",
                      "*The guards.*", "no payment may go to a derived address and the book's total may not exceed 1000000 minor units", "`tests/test_the_estate_pays_the_owners_wallet.py`",
                      "`file_the_owner_payee`", "`payee_env=False`", "`the_testnet_book`", "Not touched, as the fence requires: `aerconnect_harness.py`, `corridor_consent.py`, the corridor's `tables.py`, the passkeys, the stores",
                      "`--from S7 --out ~/Downloads/harness-runs`", "Each of the spec's tests was red on main"):
            self.assertIn(words, self.section, words)
        self.assertLess(self.section.index("Spec T22, 27 September 2026"), self.section.index("Spec T24, 3 October 2026"))
        self.assertLess(self.section.index("Spec T24, 3 October 2026"), self.section.index("**Running it.**"))

    def test_it_says_gas_is_credited_only_when_the_review_says_the_account_is_short_since_spec_t26(self):
        self.assertIn("Spec T26, 4 October 2026", self.section)
        for words in ("**Gas is credited only when the review says the account is short; never on a standing order (Spec T26, 4 October 2026).**",
                      "`aer360-harness-2026-10-04-135413.md`", "US$99.71", "US$119.95", "US$0.33", "S7 failed on a credit nobody needed",
                      "*\"That is stupid. Why is that happening? It's certainly not my rule. So, undo that now.\"*", "read *may* as *does, every run*",
                      "about twelve runs of ten dollars each, against runs that use cents", "*The law.*", "A gas credit is a cure for a refusal, not a standing order",
                      "only when the estate's review has refused `GAS_SHORTFALL` for that workspace in this run", "ten dollars, or the next ten above twice the ceiling where the ceiling is larger",
                      "credits nothing, needs no admin road, and S7 is judged on the money that moved", "*The standing credits go.*", "the Treasury's pre-credit before its own payment",
                      "`credit_gas` remains and is called from exactly two places", "`more_gas_for_holdings`", "once per refusal, sized by that refusal's `ceilingUsdCents`",
                      "A second `GAS_SHORTFALL` after a credit fails S7 naming both figures", "`GAS_CREDIT_HOLLOW_SENTENCE`", "so the platform did not credit what it said it did",
                      "*S7a is unchanged in what it proves, and honest about when it cannot.*",
                      "*S7a not provable this run: Harness Holdings' gas account holds US$X, and this set needs at most US$Y; the gate admitted the set, which is right*",
                      "`S7A_NOT_PROVABLE_PROBE`", "`S7A_NOT_PROVABLE_SENTENCE`", "`ceiling_in_evidence`", "never a fail, never a cause for a credit", "*S7 finding: …*",
                      "*Findings in this run: N (S7 1, …)*", "*admin.env is read lazily.*", "`credit_gas` is handed the reader and calls it then", "names the refusal that needed it",
                      "`GAS_CURE_NEEDED_CLAUSE`", "**FAILED — prerequisite**", "On a run that needed none, the file is not read and nothing is said of it", "*The gas accounts are stated.*",
                      "*Harness Treasury's gas account US$119.95 → US$119.64 (credited US$0.00; gas debit US$0.31 on its payment)*", "credits made in this run less debits equals the movement, to the cent",
                      "`aer360-harness-<run>-<workspace>-gas-<n>`, n counting only credits actually made", "234 → 233 lines", "`holdings_gas_cents`", "`treasury_gas_cents`",
                      "`PlatformDouble(credit_is_hollow=True)`", "never opens admin.env", "`read_admin_env` patched to raise", "exactly one credit sized by the ceiling",
                      "S7 fails with T14's sentence after the refusal", "the T25 guard (every fail reads fault) passes", "Untouched: the Pathfinder harness",
                      "sandbox gas, spent by future runs at cents each, and nothing moves them", "the next live S7 makes no admin call"):
            self.assertIn(words, self.section, words)
        self.assertLess(self.section.index("Spec T24, 3 October 2026"), self.section.index("Spec T26, 4 October 2026"))
        self.assertLess(self.section.index("Spec T26, 4 October 2026"), self.section.index("**Running it.**"))
        # the T14 paragraph no longer says the harness credits gas each run, and the T24 paragraph says what T26 did to the credit it left alone
        self.assertNotIn("Then the harness credits each workspace's gas account", self.section)
        self.assertNotIn("US$10.00 each (U3's *ten at a time*)", self.section)
        self.assertNotIn("credits the gas account as the sandbox may", self.section)
        self.assertIn("only where a payment's review refuses `GAS_SHORTFALL` for it (Spec T26; T14's text credited each workspace on every run)", self.section)
        self.assertIn("Spec T26 settled: there are no standing credits to order", self.section)
        # the living paragraph names both books, and the running-it paragraph the file
        self.assertIn("is the book on the AEREDIUM testnet; on a real chain, and `arbitrum` is one, the book is one dollar since Spec T24: US$0.50, US$0.01 and US$0.49, every cent to the owner's own wallet read from `~/.aer360-harness/payee.env`, never a derived address", self.section)
        self.assertIn("the payee of every payment is the owner's own wallet, read from `payee.env` beside the passkeys (Spec T24", self.section)


    def test_it_says_the_book_learned_catalog_version_15_since_spec_t27(self):
        title = "**The answer book learns catalog version 15: the company ceiling (C2) and the daily total (C3) (Spec T27, 8 October 2026).**"
        self.assertIn(title, self.section)
        self.assertLess(self.section.index("Spec T26, 4 October 2026"), self.section.index("Spec T27, 8 October 2026"))
        self.assertLess(self.section.index("Spec T27, 8 October 2026"), self.section.index("**Running it.**"))
        paragraph = self.section.split(title, 1)[1].split("**Running it.**", 1)[0]
        for words in ("*\"This needs to be done now. You want the estate to know the answer to those questions.\"*", "PR #137", "b523cbf", "`CATALOG_VERSION 15`",
                      "*Is there an amount so large that no one in this company should ever make a payment of it — no approval, no exception?*",
                      "*How much is the maximum total of payments that can be made daily?*", "after C9 and before C10", "refused at the page when blank or zero",
                      "`max_amount_per_tx_usd`", "`max_amount_per_day_usd`", "*the answer book has no answer for policy question C2*",
                      "*The figures are a fact, not a preference.*", "US$100.00 (`{\"cents\": \"10000\"}`)", "US$1,000.00 (`{\"cents\": \"100000\"}`)",
                      "the once-run road of 8 October reported both estates `already` at those figures", "reads back *kept*", "reads back *written*",
                      "C2 stands above O2's US$10.00 hold and C3 above O1's US$50.00 day", "every payment is at most US$0.50, far under C2",
                      "`CATALOG_VERSION_ANSWERED = 15`", "`ADDED_IN_V15`", "the policy walk is 25 pages (23 + 2)", "*S3 names both versions where they differ.*",
                      "*this Policy Interview asks neither C2 nor C3, which catalog version 15 added, so it stands at catalog version 14 and the book answered it as before*",
                      "*S10 reads the two lines back.*", "`C2_WRITTEN`, *What the company ceiling becomes*", "`C3_WRITTEN`, *What the daily total becomes*",
                      "`ceilingReadBackSentence`", "S2's journey (stage 1 done)", "a run resumed at S3 admits either form",
                      "a figure other than US$100 and US$1,000", "`amountsUsdCents.denyCeiling` and `dailyTotal`", "233 → 235 lines",
                      "`tests/fixtures/aer360-version-15-added.json`", "`CHARTER_CEILINGS_REQUIRED`", "`CEILING_ZERO_REFUSED`", "`catalog_version=14`",
                      "the estate harness takes no such option"):
            self.assertIn(words, paragraph, words)


    def test_it_says_the_founder_confirms_a_repeat_since_spec_t28(self):
        title = "**The founder confirms a repeat: S7 acknowledges the estate's duplicate screen as a founder would, and only then (Spec T28, 8 October 2026).**"
        self.assertIn(title, self.section)
        self.assertLess(self.section.index("Spec T27, 8 October 2026"), self.section.index("Spec T28, 8 October 2026"))
        self.assertLess(self.section.index("Spec T28, 8 October 2026"), self.section.index("**Running it.**"))
        paragraph = self.section.split(title, 1)[1].split("**Running it.**", 1)[0]
        for words in ("*DUPLICATE_UNACKNOWLEDGED: This looks like a payment that has already been made recently. Confirm it is intentional to continue.*",
                      "`apps/server/src/services/setgates.ts`, `duplicateScreen`", "`coalesce(invoiceRef, '')`", "`DUPLICATE_WINDOW_DAYS` (7, `config.ts`)",
                      "the previous run was 4 October, four days earlier", "*§6 calls this an acknowledged warning, not a block*", "*the accountant said yes to it*",
                      "`apps/web/src/screens/PaymentEntry.tsx`", "*I have checked the possible repeat above and want to continue*",
                      "*\"What do you think if we fix the harness to answer yes when the question is asked, and let's see whether that fixes the problem, because that would be the easiest fix of them all?\"*",
                      "*The bound.*", "the Treasury's, S7a's set of three, and each of P1, P2 and P3", "`acknowledgeable` list beside it", "`repeat_within_bound`",
                      "the harness never acknowledges what it cannot bound", "*Within the bound, the founder's press.*", "before any gas is credited",
                      "*acknowledged by the author*", "the creation's own screen is judged the same way before the run is submitted",
                      "leaves the run a draft, never submitted", "the creation carries no yes",
                      "*the estate's duplicate screen named Northwind Supplies 0.50 USDC under HH-0001 as paid on <previouslySentAt> (run <id>); this run's founder confirmed it, as a founder would (Spec T28)*",
                      "`remember_runs`", "*not named*", "writes no note", "a payment not made has no note", "*Outside the bound, a finding.*",
                      "*P1: a duplicate within this run, never acknowledged (Spec T28)*", "*P1: a duplicate the harness cannot bound, never acknowledged (Spec T28)*",
                      "the row reviewed repeats no payment this run created", "(`.limit(1)`, in no order)", "both kept by NTP",
                      "keeps in S7's line what the screen named and that the founder confirmed it", "*What the second review costs.*", "five minutes on",
                      "S7a's second review is the spec's (§3.1) and feeds no creation; it is kept, and said here", "the Treasury's printed before its credential and its cure",
                      "a run's `createdAt` keeps its milliseconds", "on both workspaces alike",
                      "the references stay HH-0001 to HH-0003, as a client's repeat payments do", "A run resumed at S7 is a run of its own",
                      "*No question mark for a number.*", "*the estate asked ? signature(s)*", "*no run was created*",
                      "*only where the review's duplicate screen names a payment of an earlier run (previouslySentAt before this run began); a duplicate within this run is a finding, never acknowledged*",
                      "*<true only where the second review above was made, else false>*", "235 → 240 lines", "*The double learned the screen.*",
                      "*no matching payment in the last 7 days*", "`age_runs(days)`", "`confirm_repeats`", "its code is unchanged",
                      "a Pathfinder run resumed at S4 to S10 funds the same agent again under the same reference (`PF-<run id>`)", "its resume test now says so",
                      "the owner's to rule",
                      "each naming the run of 4 October", "S10 reconciles the money to the cent", "The spec's tests (a), (b), (d) and (e) were red on main",
                      "pass on both, as they must"):
            self.assertIn(words, paragraph, words)


    def test_it_says_the_two_legs_walk_the_solana_road_since_spec_t29(self):
        title = ("**The two legs walk the Solana road: a Solana wallet, a base58 payee, one SOL payment under a dollar to the owner's own Solana address, the curve belt "
                 "and the holdings, and a closed road recorded by name (Spec T29 and HRW-2, 24 October 2026, amended 30 October 2026).**")
        self.assertIn(title, self.section)
        self.assertLess(self.section.index("Spec T28, 8 October 2026"), self.section.index(title))
        self.assertLess(self.section.index(title), self.section.index("**Running it.**"))
        paragraph = self.section.split(title, 1)[1].split("**Running it.**", 1)[0]
        for words in ("AER 360 Spec AER360-SOL-114", "PR #143", "d369926", "*S5s Solana wallet*", "*S6s Solana payee*", "*S7s-1 SOL payment*", "*S7s-2 the curve belt*", "*S7s-3 Solana holdings*",
                      "`POST /v1/workspace/wallets/options`", "`chain: \"solana\"`", "`packages/solana/src/address.ts`", "`~/.aer360-harness/<estate>/solana-wallets.json`",
                      "`solanaUsdcAccount`", "*has not received USDC yet*", "`GET /v1/workspace/sandbox-allowance`", "`aer360_answers.SOLANA_PAYMENT_SOL`", "`--funds-wait`",
                      "0.01 SOL reserve", "*waiting for the owner's SOL*", "`WALLET_CURVE_MISMATCH`", "`SOLANA_ROAD_CLOSED`", "*truth told, zero moved*",
                      "*policy evaluation on party 0 rejected the request: denied*", "`group-100`", "`GET /v1/aer360/plan`", "*Where the spec and the code part company*",
                      "the owner lowers the three where he writes the SOL figure", "240 → 281 lines", "`tests/fixtures/aer360-dry-calls.txt` regenerated",
                      "`tests/test_the_harness_walks_the_solana_road.py`", "`packages/solana/src/address.test.ts`", "`solana_road`", "`solana_fault`", "`assigned_groups`",
                      "python3 aer360_harness.py --out ~/Downloads/harness-runs"):
            self.assertIn(words, paragraph, words)

    def test_it_lists_funds_wait_among_the_options(self):
        self.assertIn("`--funds-wait SECONDS`", self.section)
        self.assertIn("`--from S5s`", self.section)


class ChangelogTest(unittest.TestCase):
    T31_TITLE = "## Spec T31 — The estate harness learns AER360-118 and CAT-16, and never strands its estate (1 November 2026)"

    T32_TITLE = "## Spec T32 — The estate harness learns that an estate holds bitcoin (14 November 2026)"

    T33_TITLE = "## Spec T33 — The Pathfinder's owner lists the contract its agent's key delegates to (27 November 2026)"

    T34_TITLE = "## Spec T34 — The Pathfinder reads a trade made of two operations (28 November 2026)"

    T35_TITLE = "## Spec T35 — The estate harness walks today's estate, whole (13 December 2026)"

    T37_TITLE = "## Spec T37 — The reference copy names no real person and no client, and the principal's option is matched whole (13 December 2026)"

    HRW8_TITLE = "## Spec HRW-8 — The browser leg opens a form where it stands folded, and goes on in no session that nobody vouched for (30 December 2026)"
    HRW7_TITLE = "## Spec HRW-7 — The browser leg reads a payment as paid, and holds a page before it presses (28 December 2026)"
    HRW6_TITLE = "## Spec HRW-6 — The browser leg knows a passkey by its company's name (27 December 2026)"
    HRW5_TITLE = "## Spec HRW-5 — Both legs know AER 360 in its new look, with seven corrections (27 December 2026)"
    HRW3_TITLE = "## Spec HRW-3 — Both legs of the estate harness are brought up to date, and one command says when they are not (26 December 2026)"
    T38_TITLE = "## Spec T38 — The estate harness walks the estate of 20 December 2026, whole (20 December 2026)"

    def test_the_changelog_and_the_readme_record_spec_t38(self):
        """Spec T38 (20 December 2026): the entry names every file changed, every new station and what was not verified; the README says it with the spec's number and date."""
        text = read("CHANGELOG.md")
        entry = text.split(self.T38_TITLE, 1)[1].split(self.T37_TITLE, 1)[0]
        for words in ("`aer360_answers.py`", "`aer360_tables.py`", "`aer360_actions.py`", "`aer360_harness.py`", "`tests/estate_of_20_december_double.py`",
                      "`tests/test_aer360_estate_of_20_december.py`", "`tests/fixtures/aer360-version-25-added.json`", "`tests/fixtures/aer360-dry-calls.txt`",
                      "`reference/estate-at-f4201382/`", "f4201382", "version 25", "C20", "Not touched", "No secret"):
            self.assertIn(words, entry, words)
        for station in T38_STATIONS:
            self.assertIn("**%s**" % station, entry, station)
        section = read("README.md").split("## The estate harness", 1)[1]
        title = "**The estate harness walks the estate of 20 December 2026, whole (Spec T38, 20 December 2026).**"
        self.assertIn(title, section)
        self.assertLess(section.index("(Spec T37, 13 December 2026).**"), section.index(title), "after Spec T37's paragraph")
        self.assertLess(section.index(title), section.index("**Running it.**"))
        paragraph = section.split(title, 1)[1].split("**Running it.**", 1)[0]
        for station in T38_STATIONS:
            self.assertIn("**%s**" % station, paragraph, station)
        for words in ("*What each station leaves on the estate.*", "never pays and never moves money", "skipped by name", "never withdraws", "the run's own mark"):
            self.assertIn(words, paragraph, words)

    def test_the_changelog_records_spec_t31_first_and_names_every_change(self):
        text = read("CHANGELOG.md")
        # Spec T37's entry (the repair of the estate harness's reference copy and of the principal's match, 13 December 2026) is the newest; Spec T35's
        # (the estate harness's, 13 December 2026) stands directly after it; Spec T34's (Pathfinder's, 28 November 2026) stands directly after that, and
        # Spec T33's (Pathfinder's, 27 November 2026) directly after that; Spec T32's, the estate harness's of 14 November 2026, stands directly after that,
        # and Spec T31's directly after that
        # Spec T38's entry (the estate harness walks the estate of 20 December 2026, whole) is the newest from 20 to 26 December 2026, and Spec T37's stands
        # directly after it; Spec HRW-3's (both legs brought up to date) is the newest from 26 December 2026, and Spec T38's stands directly after it;
        # Spec HRW-5's (both legs know the new look and its seven corrections) came on 27 December 2026, and Spec HRW-3's stands directly after it; Spec
        # HRW-6's (a passkey by its company's name) came the same day, and Spec HRW-5's stands directly after it; Spec HRW-7's (a payment is said to be
        # paid) came on 28 December 2026, and Spec HRW-6's stands directly after it; Spec HRW-8's (a form is opened where it stands folded) is the newest
        # since 30 December 2026, and Spec HRW-7's stands directly after it
        self.assertEqual(text.index("## "), text.index(self.HRW8_TITLE), "the newest entry first")
        self.assertNotIn("\n## ", text.split(self.HRW8_TITLE, 1)[1].split(self.HRW7_TITLE, 1)[0], "no entry stands between Spec HRW-8's and Spec HRW-7's")
        self.assertNotIn("\n## ", text.split(self.HRW7_TITLE, 1)[1].split(self.HRW6_TITLE, 1)[0], "no entry stands between Spec HRW-7's and Spec HRW-6's")
        self.assertNotIn("\n## ", text.split(self.HRW6_TITLE, 1)[1].split(self.HRW5_TITLE, 1)[0], "no entry stands between Spec HRW-6's and Spec HRW-5's")
        self.assertNotIn("\n## ", text.split(self.HRW5_TITLE, 1)[1].split(self.HRW3_TITLE, 1)[0], "no entry stands between Spec HRW-5's and Spec HRW-3's")
        self.assertNotIn("\n## ", text.split(self.HRW3_TITLE, 1)[1].split(self.T38_TITLE, 1)[0], "no entry stands between Spec HRW-3's and Spec T38's")
        self.assertLess(text.index(self.T38_TITLE), text.index(self.T37_TITLE))
        self.assertNotIn("\n## ", text.split(self.T38_TITLE, 1)[1].split(self.T37_TITLE, 1)[0], "no entry stands between Spec T38's and Spec T37's")
        self.assertLess(text.index(self.T37_TITLE), text.index(self.T35_TITLE))
        self.assertNotIn("\n## ", text.split(self.T37_TITLE, 1)[1].split(self.T35_TITLE, 1)[0], "no entry stands between Spec T37's and Spec T35's")
        self.assertLess(text.index(self.T35_TITLE), text.index(self.T34_TITLE))
        self.assertNotIn("\n## ", text.split(self.T35_TITLE, 1)[1].split(self.T34_TITLE, 1)[0], "no entry stands between Spec T35's and Spec T34's")
        self.assertLess(text.index(self.T34_TITLE), text.index(self.T33_TITLE))
        self.assertNotIn("\n## ", text.split(self.T34_TITLE, 1)[1].split(self.T33_TITLE, 1)[0], "no entry stands between Spec T34's and Spec T33's")
        self.assertLess(text.index(self.T33_TITLE), text.index(self.T32_TITLE))
        self.assertNotIn("\n## ", text.split(self.T33_TITLE, 1)[1].split(self.T32_TITLE, 1)[0], "no entry stands between Spec T33's and Spec T32's")
        self.assertLess(text.index(self.T32_TITLE), text.index(self.T31_TITLE))
        self.assertNotIn("\n## ", text.split(self.T32_TITLE, 1)[1].split(self.T31_TITLE, 1)[0], "no entry stands between Spec T32's and Spec T31's")
        entry = text.split(self.T31_TITLE, 1)[1].split("## Spec T29 and HRW-2", 1)[0]
        for words in ("`aer360_answers.py`", "`aer360_harness.py`", "`tests/test_aer360_double.py`", "`tests/test_the_estate_harness_learns_118_and_cat_16.py`",
                      "`tests/fixtures/aer360-readback-2026-11-01.json`", "`lines_beside`", "`charter_change_that_waits`", "`finish_charter_change`",
                      "`finish_the_changes_that_wait`", "`audit_lines_beside`", "`expectation_of_the_charter`", "`press_once_more_on_the_counter`",
                      "`SPEC_118_COUNTS_THE_CONFIRMER`", "281 → 285", "a80ac13", "Not touched", "No secret"):
            self.assertIn(words, entry, words)
        section = read("README.md")
        self.assertIn("**The estate harness learns AER360-118 and CAT-16, and never strands its estate (Spec T31, 1 November 2026).**", section)
        self.assertLess(section.index("(Spec T31, 1 November 2026).**"), section.index("**Running it.**"))

    def test_the_changelog_and_the_readme_record_spec_t37(self):
        """Spec T37 (13 December 2026): the entry names each file of the reference copy that differs and its count, and the README says it with the spec's number and date."""
        text = read("CHANGELOG.md")
        entry = text.split(self.T37_TITLE, 1)[1].split(self.T35_TITLE, 1)[0]
        for words in ("`reference/estate-at-096ae1c9/`", "`reference/estate-at-096ae1c9/manifest.txt`", "`packages/shared/src/refusals.ts` 43", "`apps/server/src/services/onboarding.ts` 8",
                      "`packages/shared/src/wire.ts` 5", "`apps/server/src/services/questioncatalog.ts` 4", "`packages/shared/src/journey.ts` 2", "`apps/server/src/routes/aer360.ts` 1",
                      "70 replacements in all", "`_option_naming`", "`_holds_whole`", "`AnswerDoesNotFit`", "`test_the_principals_option_is_matched_whole`",
                      "**Not verified by a run of the suite.**", "Not touched", "No secret"):
            self.assertIn(words, entry, words)
        section = read("README.md")
        title = "**The reference copy names no real person and no client, and the principal's option is matched whole (Spec T37, 13 December 2026).**"
        self.assertIn(title, section)
        self.assertLess(section.index("(Spec T35, 13 December 2026).**"), section.index(title), "after Spec T35's paragraph")
        self.assertLess(section.index(title), section.index("**Running it.**"))

    def test_the_changelog_records_spec_t29_and_hrw_2_and_names_every_change(self):
        text = read("CHANGELOG.md")
        title = "## Spec T29 and HRW-2 — The two legs of the estate harness learn the Solana road (24 October 2026, amended 30 October 2026)"
        self.assertIn(title, text)
        self.assertLess(text.index(self.T31_TITLE), text.index(title), "Spec T31's entry stands before it, the newest first")
        hrw1 = "## Spec HRW-1 — Harness Real World"
        self.assertLess(text.index(title), text.index(hrw1))
        entry = text.split(title, 1)[1].split(hrw1, 1)[0]
        # §6, the CHANGELOG line, word for word
        self.assertIn("Spec T29 and HRW-2: the two legs walk the Solana road, a Solana wallet, a base58 payee, one SOL payment under a dollar to the owner's own Solana address, "
                      "the curve belt and the holdings, and record a closed road by name.", entry)
        for words in ("`aer360_tables.py`", "`aer360_answers.py`", "`aer360_harness.py`", "`aer360_screens.py`", "`aer360_real_world.py`", "`tests/test_aer360_double.py`",
                      "`tests/real_world_double.py`", "`tests/real_world_screens.py`", "`tests/test_the_harness_walks_the_solana_road.py`", "`tests/test_harness_real_world.py`",
                      "`tests/test_aer360_dry_run.py`", "`tests/test_aer360_hats.py`", "`tests/test_aer360_readme.py`", "`tests/fixtures/aer360-dry-calls.txt` regenerated",
                      "`FEE_RESERVE_LAMPORTS`", "`judge_solana_address`", "`SOLANA_PAYMENT_SOL = None`", "`preflight`", "`read_allowed_chains`", "`wait_for_sol`", "`judge_solana_landing`",
                      "`file_a_cluster_refusal`", "`--funds-wait`", "240 → 281", "`SolanaChainDouble`", "`solana_road`", "`drive_solana_payment`", "`collect_approvals`",
                      "`hold_the_solana_row_to_the_bound`", "`read_holdings_on_the_page`", "**Auditor**", "**Attacker**", "**Optimiser**", "**Implementer**", "**Customer Support**",
                      "**Where the spec and the code part company**", "Not touched", "No secret.", "the owner's ruling of 29 October", "d369926", "PR #143"):
            self.assertIn(words, entry, words)

    def test_the_changelog_records_spec_t28_and_names_every_change(self):
        text = read("CHANGELOG.md")
        title = "## Spec T28 — The founder confirms a repeat: S7 acknowledges the estate's duplicate screen as a founder would, and only then (8 October 2026)"
        self.assertIn(title, text)
        self.assertLess(text.index("## Spec HRW-1 — Harness Real World"), text.index(title), "Spec HRW-1's entry above it, the newest")
        t27 = "## Spec T27 — The answer book learns catalog version 15"
        self.assertLess(text.index(title), text.index(t27))
        entry = text.split(title, 1)[1].split(t27, 1)[0]
        # §6, the CHANGELOG line, word for word
        self.assertIn("Spec T28 (8 October 2026): the founder confirms a repeat — S7 acknowledges the estate's duplicate screen (DUPLICATE_UNACKNOWLEDGED, acknowledgeable since §6) "
                      "only where the warning names a payment of an earlier run, reviews again, creates with the acknowledgement and says so in the report; a duplicate within the run "
                      "is a finding. Before: the one-dollar book repeats the same three invoices to the owner's wallet every run, and the first run within seven days of the last "
                      "(8 October) created no payment.", entry)
        for words in ("What do you think if we fix the harness to answer yes when the question is asked, and let's see whether that fixes the problem, because that would be the easiest fix of them all?",
                      "only to a warning that names a payment of an EARLIER run", "*DUPLICATE_UNACKNOWLEDGED: This looks like a payment that has already been made recently. Confirm it is intentional to continue.*",
                      "*the estate asked ? signature(s)*", "`setgates.ts`, `duplicateScreen`", "`DUPLICATE_WINDOW_DAYS` (7, `config.ts`)", "`PaymentEntry.tsx`", "b523cbf",
                      "`DUPLICATE_GATE`", "`DUPLICATE_UNACKNOWLEDGED_SENTENCE`", "`DUPLICATE_ACKNOWLEDGED_EVIDENCE`", "`REPEAT_BOUND_WORDS`", "`REPEAT_CONFIRMED_NOTE`",
                      "`REPEAT_WITHIN_RUN_PROBE`", "`NO_RUN_CREATED`", "`instant_of`", "`repeat_within_bound`", "`duplicate_gate_words`", "`answer_the_duplicate_screen`",
                      "`pay(confirm_repeats=…)`", "`treasury_pays_the_shortfall(confirm_repeats=…)`", "`prove_the_gas_refusal`", "`repeat_failure`", "`remember_runs`", "`run_of`",
                      "*the estate's duplicate screen named Northwind Supplies 0.50 USDC under HH-0001 as paid on <previouslySentAt> (run <id>); this run's founder confirmed it, as a founder would (Spec T28)*",
                      "*no run was created*", "`tests/fixtures/aer360-dry-calls.txt` regenerated", "235 → 240 lines", '"<true only where the second review above was made, else false>"',
                      "`tests/test_aer360_double.py`", "`age_runs(days)`", "`tests/test_the_founder_confirms_a_repeat.py`", "`tests/test_aer360_readme.py`",
                      "AAOI, before the code", "**Auditor**", "**Attacker**", "**Optimiser**", "**Implementer**", "five minutes", "a run resumed at S7 is a run of its own",
                      "**Where the spec and the code part company**", "*not named: instruction <id> is in no runs register this run read*",
                      "Not touched, as the fence requires", "`aerconnect_harness.py`", "No secret.",
                      "`REPEAT_UNBOUNDED_PROBE`", "`review_the_run`", "`note_the_repeats_confirmed`", "`repeats_said`", "`_run_stamp`", "**The review of the code**",
                      "a Pathfinder run resumed at S4 to S10 funds the same agent again under the same reference (`PF-<run id>`)", "32 of the new file's 35"):
            self.assertIn(words, entry, words)

    def test_the_changelog_records_spec_t27_and_names_every_change(self):
        text = read("CHANGELOG.md")
        title = "## Spec T27 — The answer book learns catalog version 15: the company ceiling (C2) and the daily total (C3) (8 October 2026)"
        self.assertIn(title, text)
        t26 = "## Spec T26 — Gas is credited only when the review says the account is short"
        self.assertLess(text.index(title), text.index(t26))
        entry = text.split(title, 1)[1].split(t26, 1)[0]
        # §6, the CHANGELOG line, word for word
        self.assertIn("Spec T27 (8 October 2026): the answer book learns catalog version 15 — the company ceiling (C2) US$100.00 and the daily total (C3) US$1,000.00, "
                      "the figures the harness estates' signing entries already carry — after AERAccounts Spec AER360-115 asked the two questions again and taught the "
                      "write to put them on every signing entry the estate draws up. Before: the book answered version 14, and its next S3 would have stopped at C2.", entry)
        for words in ("This needs to be done now. You want the estate to know the answer to those questions.", "PR #137", "b523cbf",
                      "`aer360_answers.py`", "`CATALOG_SOURCE`", "`CATALOG_VERSION_READ = 15`", "`CATALOG_VERSION_ANSWERED = 15`", "`ADDED_IN_V14`",
                      '`ADDED_IN_V15 = {"policy": ("C2", "C3"), "wallet_account": ()}`', '`Question("C2", "money", None, None, True)`', '`Question("C3", "money", None, None, True)`',
                      "`company_ceiling_cents` `\"10000\"`", "`daily_total_cents` `\"100000\"`", "*SPEC T27 (8 October 2026): THE BOOK LEARNS CATALOG VERSION 15*",
                      "`aer360_harness.py`, S3", "`version_15_words`", "`facts[\"interview_began\"]`", "`aer360_harness.py`, S10", "`audit_ceiling_lines`",
                      "`ceiling_read_back_sentence`", "`STANDING_CEILING_KEPT`", "`Runner.earlier_policy_stood_written`", "`audit_charter` gains one expectation",
                      "`amountsUsdCents.denyCeiling` `10000` and `dailyTotal` `100000`", "`tests/fixtures/aer360-dry-calls.txt` regenerated", "233 → 235 lines",
                      "`tests/fixtures/aer360-version-15-added.json`", "`tests/fixtures/aer360-served-2026-09-21.json`", "`tests/test_aer360_double.py`",
                      "`CHARTER_CEILINGS_REQUIRED`", "`CEILING_ZERO_REFUSED`", "`CHARTER_CEILINGS_REFUSED_AT_COMPILE`", "`isCeilingQuestion`", "`assertCeilingAnswered`",
                      "`tests/test_aer360_answers.py`", "`tests/test_aer360_dry_run.py`", "`tests/test_the_book_learns_version_15.py`", "`tests/test_aer360_readme.py`",
                      "save the seven of version 14 and the two of version 15", "C2 ≥ O2 and C3 ≥ O1",
                      "AAOI, before the code", "**Auditor**", "**Attacker**", "**Optimiser**", "**Implementer**", "`earlierPolicyStandsWritten`", "`startInterview`",
                      "**Where the spec and the code part company**", "`--i-mean-it`", "Not touched, as the fence requires", "No secret."):
            self.assertIn(words, entry, words)

    def test_the_changelog_records_spec_t26_first_and_names_every_change(self):
        text = read("CHANGELOG.md")
        title = "## Spec T26 — Gas is credited only when the review says the account is short; never on a standing order (4 October 2026)"
        self.assertIn(title, text)
        t25b = "## Spec T25b — The pinned catalogue is the fifteen"
        self.assertLess(text.index(title), text.index(t25b))
        entry = text.split(title, 1)[1].split(t25b, 1)[0]
        for words in ("That is stupid. Why is that happening? It's certainly not my rule. So, undo that now.", "`aer360-harness-2026-10-04-135413.md`", "US$99.71", "US$119.95", "US$0.33",
                      "`127.0.0.1:9620`", "read \"may\" as \"does, every run\"", "a gas credit is a cure for a refusal, not a standing order",
                      "`aer360_harness.py`", "step 5", "the Treasury's pre-credit", "`credit_gas`", "`more_gas_for_holdings`", "`treasury_pays_the_shortfall`", "`pay`", "`read_admin_env`",
                      "`Runner.admin_env`", "`ceiling_in_evidence`", "`CEILING_IN_EVIDENCE`", "`prove_the_gas_refusal`", "`finding(…, fails=False)`", "`audit_the_money_moved`", "Findings in this run",
                      "`aer360_tables.py`", "`S7A_NOT_PROVABLE_PROBE`", "`S7A_NOT_PROVABLE_SENTENCE`", "`GAS_CURE_NEEDED_CLAUSE`", "`GAS_CREDIT_HOLLOW_SENTENCE`",
                      "`tests/test_aer360_double.py`", "`EstateDouble(holdings_gas_cents=…, treasury_gas_cents=…)`", "`PlatformDouble(credit_is_hollow=True)`",
                      "`tests/test_aer360_treasury.py`", "`GasIsCreditedOnlyWhenShort`", "`HoldingsIsShortAndTheTreasuryIsNot`", "`ThePlatformDidNotCreditWhatItSaid`",
                      "`tests/fixtures/aer360-dry-calls.txt` regenerated", "234 → 233 lines", "`tests/test_a_fail_means_a_fault.py`",
                      "AAOI, before the code", "**Auditor**", "**Attacker**", "**Optimiser**", "**Implementer**", "`services/execution.ts`", "`gasAccountPreflight`", "c35ece8",
                      "Not touched, as the fence requires", "the Pathfinder harness", "`corridor_consent.py`", "nothing moves them"):
            self.assertIn(words, entry, words)

    def test_the_changelog_records_spec_t24_first_and_names_every_change(self):
        text = read("CHANGELOG.md")
        title = "## Spec T24 — On a real chain the estate harness pays the owner's own wallet, and the book's payments total no more than one dollar (3 October 2026)"
        self.assertIn(title, text)
        t23 = "## Spec T23 — Pathfinder funds its own agent"
        self.assertLess(text.index(title), text.index(t23))
        entry = text.split(title, 1)[1].split(t23, 1)[0]
        for words in ("No more than $1.", "The money should always be paid to my MetaMask address. Always.", "`aer360-harness-2026-10-03.md`", "`-223016.md`",
                      "Nothing here is a real counterparty's. Every address is DERIVED by the harness from a fixed seed — keccak-256 of the seed and a label, the last twenty bytes",
                      "HH-0001 US$12.50 to Northwind, HH-0002 US$4.99 to an unlisted destination, HH-0003 US$0.75 to Contoso; Holdings fell from US$50.00 to US$31.76", "1.25, 4.99 and 12.00",
                      "`PAYEE_ENV_FILE`", "`OWNER_PAYEE_ADDRESS_KEY`", "`OWNER_PAYEE_CHAIN_KEY`", "`OWNER_WALLET_WORDS`", "`DERIVED_WORDS`", "`OWNER_PAYEE_PLACEHOLDER`", "`ONE_DOLLAR_MINOR`",
                      "`NO_OWNER_PAYEE_SENTENCE`", "`ONE_OFF_ALREADY_PAID_SENTENCE`", "`ONE_OFF_NEW_SENTENCE`", "`is_testnet`", "`pays_a_real_chain`", "`payee_words`", "`owner_payee_of(text, chain)`",
                      "copy the address from the wallet again", "`PAYMENTS_ON_THE_TESTNET`", "`PAYMENTS_ON_A_REAL_CHAIN`", "HH-0001 `\"0.50\"`, HH-0002 `\"0.01\"`, HH-0003 `\"0.49\"`",
                      "`payments_for(chain)`", "`payments()`", "`payments_total_minor`", "`OWNER_PAYEE_NOT_FILED`", "`Runner(payee_env=…)`", "`payee_env_path`",
                      "`read_owner_payee`", "`require_owner_payee`", "`payee_address(key, station)`", "`one_off_address`", "`one_off_words`", "`isDestinationNew`", "`road_words(key)`", "`TIER_ROAD_WORDS`",
                      "*Harness Holdings' USDC fell by <x> and its gas account by <y>, <x+y> in all — exactly the payments that landed (<x>) plus their gas (<y>)*",
                      "the one line outside S6, S7 and S10 touched", "`funding_summary_lines`", "231 → 234 lines", "`TheLawOfTheRealChain`", "1000000 minor units",
                      "`tests/test_the_estate_pays_the_owners_wallet.py`", "`refuses_payee_addresses=(OWNER,)`", "`OWNER_WALLET_FOR_TESTS`", "`file_the_owner_payee`", "`runner_on(payee_env=…)`", "`the_testnet_book`",
                      "`tests/fixtures/aer360-dry-calls.txt` regenerated", "**Where the spec and the code part company**", "the owner's to rule on", "a finding that lies",
                      "Not touched, as the fence requires: `aerconnect_harness.py`, `corridor_consent.py`, the corridor's `tables.py`, the passkeys, the stores"):
            self.assertIn(words, entry, words)

    def test_the_changelog_records_spec_t19_first_and_names_every_change(self):
        text = read("CHANGELOG.md")
        title = "## Spec T19 — The harness reaches the wait with a quorum of two, signs as two people, and a scenario that stops at its first line says so in red (25 September 2026)"
        self.assertIn(title, text)
        t18 = "## Spec T18 — The book pays on Arbitrum"
        self.assertLess(text.index(title), text.index(t18))
        entry = text.split(title, 1)[1].split(t18, 1)[0]
        for words in ("commit e2dcc6e", "pull request #126", "`INTERVIEW_AWAITING_APPROVALS`", "`ONBOARDING_CEREMONIES_ROUTE`", "`INTERVIEW_CEREMONY_PURPOSE`", "`INTERVIEW_CEREMONY_BINDING`",
                      "`account_name_of_list`", "`APPROVALS_ACCOUNT_NAME`", "`APPROVALS_QUORUM`", "`APPROVALS_APPROVERS`", "`approvals_account_overrides`", "`approvals_account_answers`",
                      "`station_s14`", "`walk_the_approvals_account`", "`set_aside_the_account_facts`", "`audit_the_wait`", "`audit_the_reader`", "`audit_the_finish`", "`rows_of`",
                      "`read_ceremonies`", "`finish_the_writes_that_wait`", "`press_finish_the_write`", "`finish_awaiting`", "`sign_interview_ceremony_as`", "`write_that_waits`", "`ceremony_words`",
                      "`confirm_and_compile(accept_wait=True)`", "`FAILED_PREREQUISITE`", "`exit_code_of`", "`outcome_cell`", "`StationStop.prerequisite`", "`Runner.in_colour`",
                      "`TREASURY_NOT_BORN`", "`NO_ADMIN_CREDENTIAL`", "194 → 231 lines", "`write_interview`", "`open_account`", "`create_whitelist`", "`born_list_ceremony`",
                      "`list_interview_ceremonies`", "`interview_ceremony_view`", "`admit_ceremony_press`", "`sign_interview_ceremony`", "`interview_ceremony_sentence`", "`already_signed_refusal`",
                      "`before_spec_109`", "`list_ceremony_lapses`", "`second_account_refused`", "`tests/test_aer360_awaiting.py`", "`tests/fixtures/aer360-write-waits-for-approvals.json`",
                      "37 lines added, none removed", "Not touched, as the fence requires", "Two things said plainly",
                      "`outcome_of_cell`", "stays `fail`, the estate failing", "`wait_problem`", "rot13, absent from every tracked file", "`FOUNDER_NOT_ENROLLED`", "`SPEC_106_NOT_LIVE_PREREQUISITE`"):
            self.assertIn(words, entry, words)

    def test_the_changelog_records_spec_t18_first_and_names_every_change(self):
        text = read("CHANGELOG.md")
        title = "## Spec T18 — The book pays on Arbitrum: C9 answers Arbitrum One, the payees and the venue probe live there, and S7 follows the paymaster (24 September 2026)"
        self.assertIn(title, text)
        self.assertLess(text.index(title), text.index("## Spec P1d"))
        t18 = text.split(title, 1)[1].split("## Spec P1d", 1)[0]
        for words in ("Let's move to Arbitrum.", "amended 16:55", "commit 2665c94", "`chainIdForName`", "`chainAllowlist`", "`OTHER_NETWORKS`",
                      "`PAYEE_CHAIN = \"arbitrum\"`", "`C9_NETWORK_CHOICE = \"Arbitrum One\"`", "`REGISTRY_IDS_BY_NAME`", "`chain_id_for_name`", "so no address moved",
                      "`UNISWAP_V3_ARBITRUM`", "`UNISWAP_V3_ARBITRUM_SOURCE`", "`venue_address_for_probe`",
                      "`require_the_network_offered`", "`SPEC_106_NOT_LIVE`", "Spec 106 is not live: C9 offers <list>; nothing amended",
                      "`expected_recorded_networks`", "`recorded_networks_difference`", "`same_name_elsewhere`", "`elsewhere_words`",
                      "`resolve_payee`", "`read_the_register_for_s7`", "`resolution_words`", "`audit_charter`", "`audit_payees`", "`CORRIDOR_VENUE_IDS`",
                      "193 → 194 lines", "`chain_allowlist`", "`before_spec_106`", "`recorded_chains`", "`hold_payee`", "`spec106` block",
                      "`tests/test_aer360_arbitrum.py`", "`single_source_evidence`", "Not touched, as the fence requires"):
            self.assertIn(words, t18, words)


    def test_the_changelog_records_spec_t14_before_t17_and_names_every_change(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T14 — The harness pays in cents, funds Harness Holdings from a treasury workspace whose key lives only in the enclave, credits the gas account as the sandbox may, proves the gas refusal, and S7 passes with money that moved (24 September 2026)", text)
        self.assertLess(text.index("## Spec T14"), text.index("## Spec T17"))
        t14 = text.split("## Spec T14", 1)[1].split("## Spec T17", 1)[0]
        for words in ("amended on 22 September 2026 at 22:35", "commit 8812c64", "commit e7dc195", "commit 451b998", "US$18,249.99", "`aer360_answers.py`", "`per_payment_cents` `\"1000\"`",
                      "`holder_alone_cents` `\"200\"`", "`two_signatures_cents` `\"1000\"`", "P1 `\"1.25\"`", "P2 `\"4.99\"`", "P3 `\"12.00\"`",
                      "`aer360_tables.py`", "`TREASURY`", "`ADMIN_ENV_FILE`", "`ADMIN_CREDIT_ROUTE`", "`ADMIN_CREDIT_REASON`", "`GAS_CREDIT_USD_CENTS`", "`format_usd_cents`",
                      "`gas_set_shortfall_sentence`", "`usdc_dollars`", "`parse_env_file`", "`public_rpc_url`", "`balance_of_call_data`",
                      "`for_treasury`", "`bring_in_the_treasury`", "`treasury_overrides`", "`override_answer`", "`--treasury-invite`", "`born_this_run`", "`treasury_passkey_stored`", "`who_suffix`",
                      "fund Harness Treasury: <address> on ethereum, then rerun", "Harness Treasury holds US$<x>; the run needs US$<y>; fund <address> on <chain>",
                      "`read_usdc_balance`", "`read_gas_account`", "`read_token_balance`", "`treasury_pays_the_shortfall`", "`pay`", "`sign_the_run`", "`read_until_terminal`", "`read_trail`", "`judge_landing`",
                      "`prove_the_gas_refusal`", "`gas_shortfall_of`", "S7a not proved", "S7a failed", "`read_admin_env`", "`credit_gas`", "`credit_words`", "`gas_credit_for`",
                      "`aer360-harness-<run>-<workspace>-gas-<n>`", "no gas credit road: the sandbox credits gas through the platform's admin road; file the credential in ~/.aer360-harness/admin.env",
                      "`walk_s7`", "S7a is *not made*", "`WORKSPACE_NOT_PROVISIONED`", "refused at creation — <the estate's sentence>", "`TIER_ROAD_WORDS`", "`SIGNERS_IN_ORDER`",
                      "`audit_the_money_moved`", "money moved: <pair> does not reconcile to the cent", "`audit_money`", "`payments_need_line` is retired", "159 → 193 lines",
                      "TWO DISAGREEMENTS CARRIED TO BEAR, NOT SILENTLY RESOLVED", "This action needs an approver", "`PlatformDouble`", "`UsdcChainDouble`", "`gas_account_preflight`",
                      "`execute_set`", "`drive_payment`", "`funding_account_balances`", "`complete_seat_on_charter_write`", "`PAYMENT_UNPRICED` (502)", "`treasury_funding_wallet=\"born\"`",
                      "`tests/test_aer360_treasury.py`", "the birth run stops with the fund sentence and the rerun pays", "the passkey files' law of T10", "the estate, the platform, the gateway"):
            self.assertIn(words, t14, words)

    def test_the_changelog_records_spec_t17_before_t15_and_names_every_change(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T17 — S4 grants a stale seat again before signing, one seat at a time, and S6 counts Ada (23 September 2026)", text)
        self.assertLess(text.index("## Spec T17"), text.index("## Spec T15"))
        t17 = text.split("## Spec T17", 1)[1].split("## Spec T15", 1)[0]
        for words in ("aer360-harness-2026-09-22-214017.md", "AER 360 Spec 105", "fix/a-seat-tells-the-platforms-truth",
                      "it does not recognise your key as one of this wallet's signatories", "`sign_the_roster_changes`",
                      "`_sign_pass_t15`", "`_sign_pass_t17`", "`_sign_change_t17`", "`_confirm_seat_onroster`", "`_record_seat_moved`",
                      "the seat view has no onRoster; skipping", "`GET /v1/roster/changes`", "`GET /v1/approver-seats`",
                      "`harness+<name>@aeredium.io`, never by display name", "a change already awaits; not granted",
                      "`propose_the_move_afresh`", "`REPROPOSALS_AT_MOST`", "*moved at once*", "two passkeys enrolled; not granted",
                      "not of the harness; not granted", "unverified: <rosterSaid>",
                      "change <id> moves <who>'s seat to a credential the harness does not hold; not signed",
                      "where they have a seat row — reading `onRoster: true`", "is able on the list's word alone", "*<n> required, <m> able*",
                      "grants no further seat", "`SEAT_REREAD_ATTEMPTS`", "*<k> of <n> signatures*",
                      "for a person whose seat read `null` the finding cites the unverified seat", "`seat_binding_notes`",
                      "*Spec 95 opened a governed ceremony to move it* is deleted", "it was never a fact",
                      "`SEAT_ON_ROSTER`", "`SEAT_ROSTER_SAID`", "`onRoster`", "`rosterSaid`", "156 → 159 lines",
                      "`seat_on_roster`", "`seats_override`", "`rebindRosterSeats`", "`moving`",
                      "`tests/test_aer360_roster.py`", "2 required, 1 able", "moved at once", "the passkey files, the estate and the platform"):
            self.assertIn(words, t17, words)

    def test_the_changelog_records_spec_t15_before_t13_and_names_every_change(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T15 — The harness has the approvers sign a change of who the approvers are, and S6 counts Ada (22 September 2026)", text)
        self.assertLess(text.index("## Spec T15"), text.index("## Spec T13"))
        t15 = text.split("## Spec T15", 1)[1].split("## Spec T13", 1)[0]
        for words in ("aer360-harness-2026-09-22-135010.md", "AER 360 Spec 99", "commit 33e039c", "`sign_the_roster_changes`", "`read_roster_changes`", "`sign_as_the_list_names`",
                      "`sign_roster_change_as`", "`assert_the_seat_moved`", "`refusal_judged`", "`propose_the_move_afresh`", "`REPROPOSALS_AT_MOST`", "`route_not_found`",
                      "`GET /v1/roster/changes`", "`POST /v1/roster/changes/{pendingTxId}/sign/options`", "`POST /v1/roster/changes/{pendingTxId}/sign`",
                      "`roster-change:<workspace id>:<pendingTxId>:<issuedAtMs>`", "`roster.change`", "`request(..., retry=False)`", "`credentialIdShortForm`",
                      "`facts[\"seats_moved\"]`", "`refusal_without_why`", "a second expiry fails S4 naming the ceremony",
                      "none awaits a signature: the register lists no roster change, so S4 did nothing new (Spec T15 §4)", "`approve_to_quorum`", "`seat_moved_for`",
                      "`audit_the_trail_for_moved_seats`", "`seat_binding_notes`", "`GET /v1/export/audit?limit=5000`", "`roster.seat_rebound`", "`roster.seat.rebound`",
                      "`signerNames`", "A DISAGREEMENT CARRIED TO BEAR, NOT SILENTLY RESOLVED", "not at a sign-in", "`rebindRosterSeats`", "never from login/verify",
                      "Granting <who>'s seat again in this room, or <who> redeeming a fresh invitation, proposes the move afresh.", "`POST /v1/approver-seats/grant`",
                      "a roster change this estate did not propose", "`roster.change_proposed`", "content-bound", "drop the `seat is None` road", "150 → 156 lines",
                      "`ROSTER_CHANGES_ROUTE`", "`ROSTER_CHANGE_SIGN_ROUTE`", "`ROSTER_CHANGE_SIGN_OPTIONS_ROUTE`", "`ROSTER_CHANGE_PURPOSE`", "`ROSTER_CHANGE_BINDING`",
                      "`ROSTER_SEAT_REBOUND`", "`AUDIT_EXPORT_ROUTE`", "`credential_short_form`", "`CHANGE_SIGNER_NOT_ON_ROSTER` (403)", "`ROSTER_CHANGE_UNKNOWN` (404)",
                      "`APPROVER_ALREADY_SIGNED` (409)", "`PLATFORM_REFUSED` (502)", "`rebind_roster_seats`", "`replace_multisig_signers`", "`seat_change_roster`",
                      "`born_ceremony`", "`ceremony_is_live`", "`list_roster_changes`", "`roster_change_view`", "`sign_roster_change`", "`apply_roster_change`",
                      "`roster_change_sentence`", "`roster_change_signed_sentence`", "`platform_refused_sentence`", "`audit_export`", "`approvalPlatformRefusal`",
                      "`change_roster=(\"ben\", \"cora\")`", "`before_spec_99`", "`ceremony_lapses`", "`lapse_after_first_signature`", "`account_email`",
                      "`tests/test_aer360_roster.py`", "`aer360_answers.py`, the passkey files, the estate"):
            self.assertIn(words, t15, words)

    def test_the_changelog_records_spec_t13_before_t12_and_names_every_change(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T13 — The harness presses for the funding wallet, funds it from the faucet as the founder would, and reads the payee register back after the count (22 September 2026)", text)
        self.assertLess(text.index("## Spec T13"), text.index("## Spec T12"))
        t13 = text.split("## Spec T13", 1)[1].split("## Spec T12", 1)[0]
        for words in ("aer360-harness-2026-09-21-234438.md", "AER 360 Spec 98", "`give_the_estate_its_funding_wallet`", "`funding_wallet_words`", "`read_native_balance`",
                      "`fund_the_wallet_from_the_faucet`", "`faucet_words`", "`request_outside`", "`request(..., retry=False)`", "`FUNDING_WALLET_PURPOSE`",
                      "`funding-wallet:<workspace id>:<issuedAtMs>`", "`WALLET_BIRTH_REFUSED`", "`GATEWAY_UNAVAILABLE`", "`FUNDING_WALLET_ALREADY_BORN` is never met",
                      "`Call.outside`", "`audit_money`", "`audit_refusals`", "`mirror_sentence`", "`MIRROR_DISAGREES`",
                      "the platform counted 2 of 2 and the register reads proposed; the estate's mirror disagrees with the platform", "`payments_need`", "`payments_need_line`",
                      "US$18,249.99 of USDC", "`funding_summary_lines`", "143 → 150 lines", "`TESTNET_RPC_URL`", "`FAUCET_REQUEST_URL`", "`GAS_FLOOR_SEAR`", "`coin_amount`",
                      "`FaucetDouble`", "`TestnetRpcDouble`", '`funding_wallet="press"|"born"|"refused"|"unavailable"`', "`mirror_lags`", "`register_corrects`", "`asset_short`",
                      "`tests/test_aer360_funding.py`", "`aer360_answers.py`, the passkey files, the estate, the faucet"):
            self.assertIn(words, t13, words)

    def test_the_changelog_records_spec_t12_before_t11_and_names_every_change(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T12 — The harness follows a walk-back as a browser would, and S6 presses the roster people whose presses count (21 September 2026)", text)
        self.assertLess(text.index("## Spec T12"), text.index("## Spec T11"))
        t12 = text.split("## Spec T12", 1)[1].split("## Spec T11", 1)[0]
        for words in ("aer360-harness-2026-09-21-223148.md", "AER 360 Spec 95", '`walkBackTo {questionId: "WA1"}`',
                      "`audit_readback`", "`audit_charter`", "`readback_provenance_note`", "`walk_back_of`", "`follow_walk_back`",
                      "`drive_to_read_back`", "walked back to WA1: <the estate's sentence>; answered from the book and returned to the read-back",
                      "The same question walked back to twice is a failure carrying both sentences", "`approve_to_quorum`", "`whitelist_pressers`",
                      "the founder last", "`SIGNATURE_NOT_COUNTED`", "names who counted and who did not", '`next_presser` and the pre-89 "one further press"',
                      "Ada refused, Ben and Cora counted, two of four", "`seat_binding_notes`", "the seat still bound to a retired passkey until Spec 99 lands",
                      "141 → 143 lines", "the whitelist door learns AER 360 Spec 95 — `address_action`'s approve and reject admit any authenticated author",
                      "`WalkBackDouble`", "`TheHarnessFollowsAWalkBack`", "twenty-eight lines of which the run answered ten",
                      "S7's P1 clears at submission now that Northwind is whitelisted",
                      "`aer360_answers.py` (T11's book stands)",
                      "`corridor_harness.py`, `series.py`, `tables.py`, `aer360_passkey.py`, `aer360_tables.py` and the corridor's tests"):
            self.assertIn(words, t12, words)

    def test_the_changelog_records_spec_t11_before_t10_and_names_every_change(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T11 — The answer book learns catalog version 14, and the auditor reads the new law back (21 September 2026)", text)
        self.assertLess(text.index("## Spec T11"), text.index("## Spec T10"))
        t11 = text.split("## Spec T11", 1)[1].split("## Spec T10", 1)[0]
        for words in ("aer360-harness-2026-09-21.md", "commit cf3be4a", "`CATALOG_VERSION 14`", "`person_or_none`",
                      '`C11A` `{"choice": "The people who may change these rules, at the number you set for a change"}`',
                      '`C11C` `{"entries": []}`', '`C19` `{"choice": "No — only wallets held by people or companies"}`',
                      '`WO1` `{"choice": "One person, named here", "person": {"name": "Ben Signatory", "email": <Ben\'s>}}`',
                      '`WO2` `{"entries": [{"name": "Harriet", "surname": "Founder", "email": <Harriet\'s>, "title": "CEO"}]}`',
                      '`WO3` `{"cents": "200000"}`', '`WO4` `{"cents": "1000000"}`', "`holder_alone_cents`", "`two_signatures_cents`", "`WA1` gains Ben beside Ada",
                      "`CATALOG_VERSION_ANSWERED = 14`", "`ADDED_IN_V14`", "every one known to the book", "with the version pair in the sentence",
                      "who approves a new payee (C11A: the answer, its roster and its quorum)", "may a payee be a venue's contract (C19)", "who holds this wallet (WO1)",
                      "the holder's own figure (WO3)", "the two-signature figure (WO4)", "the signers (WA1, and WO2's third party once)", "`C19_DOOR`",
                      "`PAYEE_IS_VENUE_CONTRACT`, 422", "`payee_is_venue_contract_sentence`", "it saved a venue's contract", "the expectation of 20 September stands",
                      "`under_the_tiers`", "within the holder's own figure (US$2,000.00)", "does not invent a source account", "134 → 141 lines",
                      "`tests/fixtures/aer360-served-2026-09-21.json`", "`TIER_TWO_NOT_ABOVE_ONE`", "`tiers_need_three_people`", "`read_wallet_people`",
                      "`VENUE_CONTRACTS`", "`refuses_venue_contract=None`", "`catalog_version=12` leaves the seven out",
                      "corridor_harness.py, series.py, tables.py, aer360_passkey.py, aer360_tables.py and the corridor's tests are not touched"):
            self.assertIn(words, t11, words)


    def test_the_changelog_records_spec_t7_and_its_files(self):
        text = read("CHANGELOG.md")
        self.assertIn("Spec T7", text)
        for name in ("aer360_harness.py", "aer360_answers.py", "aer360_tables.py", "aer360_passkey.py", "tests/fixtures/aer360-questioncatalog.v11.ts"):
            self.assertIn(name, text, name)
        self.assertIn("corridor_harness.py, series.py, tables.py and the corridor's tests are not touched", text)

    def test_the_changelog_records_spec_t10_before_t9_and_names_every_change(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T10 — Every person is brought in on their own credential, and the harness proves the quorum (20 September 2026)", text)
        self.assertLess(text.index("## Spec T10"), text.index("## Spec T9"))
        t10 = text.split("## Spec T10", 1)[1].split("## Spec T9", 1)[0]
        for words in ("aer360-harness-2026-09-20-135419.md", "commit 9964205, PR #112", "compares the session's `credentialId` with the founder's",
                      "`<person>-2-<date>.json`", "`next_key_path`", "a credential of <name>'s own, not the founder's", "already on their own credential",
                      "`POST /v1/approver-seats/grant`", "`Person.key_file`", "`stored_key_paths`", "`retired_passkeys`", "`audit_people`",
                      "`sharesCredentialWith`", "`shares_credential_sentence`", "121 → 134 lines", "`APPROVER_SEAT_CREDENTIAL_SHARED`", "`APPROVER_SEAT_AMBIGUOUS`",
                      "`person.credential_replaced`", "`governanceAlreadyStood`", "`validateMultisigSigner`", "`before_spec_91`", "`seat_completes_on_redemption=False`",
                      "`second_authorship_entry`", "`platform_names_approver`", "A DISAGREEMENT CARRIED TO BEAR, NOT SILENTLY RESOLVED", "`routes/payees.ts:221`",
                      "This action needs an approver", "not authorized", "`SIGNATURE_NOT_COUNTED`",
                      "S6's press loop, the founder's enrolment, the answers to every interview and every figure",
                      "corridor_harness.py, series.py, tables.py, aer360_tables.py and the corridor's tests are not touched"):
            self.assertIn(words, t10, words)

    def test_the_changelog_records_spec_t9_before_t8_and_names_every_change(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T9 — A payee is whitelisted when its quorum is met, and the harness presses for the quorum (20 September 2026)", text)
        self.assertLess(text.index("## Spec T9"), text.index("## Spec T8"))
        t9 = text.split("## Spec T9", 1)[1].split("## Spec T8", 1)[0]
        for words in ("presses until the quorum is met", "governanceSignersFor", "WHITELIST_ROSTER", "WHITELIST_QUORUM",
                      "may_still_approve", "a quorum that exceeds its roster", "this run's `payee_id`",
                      "aer360-dry-calls.txt", "119 → 121 lines", "SIGNATURE_NOT_COUNTED",
                      "a second press by the same person is refused", "answers as the estate does after Spec 89",
                      "corridor_harness.py, series.py, tables.py, aer360_passkey.py, aer360_tables.py and the corridor's tests are not touched"):
            self.assertIn(words, t9, words)

    def test_the_changelog_records_spec_t8_before_t7_and_names_every_change(self):
        text = read("CHANGELOG.md")
        self.assertIn("## Spec T8 — The harness expects what the law says (20 September 2026)", text)
        self.assertLess(text.index("## Spec T8"), text.index("## Spec T7"))
        t8 = text.split("## Spec T8", 1)[1].split("## Spec T7", 1)[0]
        for words in ("the venue probe expects acceptance", "compared by content", "as_the_estate_stores", "`jsonb`", "name — role — email",
                      "the invitation road sends the email before it answers", "*last run* column", "closed, still open or new",
                      "tests/fixtures/aer360-dry-calls.txt", "currency_spoken_as_code", "refuses_venue_contract", "ADDRESS_PROPOSAL_REFUSED",
                      "corridor_harness.py, series.py, tables.py, aer360_passkey.py, aer360_tables.py and the corridor's tests are not touched"):
            self.assertIn(words, t8, words)


class GitignoreTest(unittest.TestCase):
    def test_the_report_is_never_committed_by_accident(self):
        lines = [l.strip() for l in read(".gitignore").splitlines() if l.strip()]
        self.assertIn("aer360-harness-*.md", lines)
        try:
            ignored = subprocess.run(["git", "-C", ROOT, "check-ignore", "-q", "aer360-harness-2026-09-20.md"], capture_output=True).returncode == 0
        except OSError:
            self.skipTest("git is not on this machine")
        self.assertTrue(ignored)


if __name__ == "__main__":
    unittest.main()
