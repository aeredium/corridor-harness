#!/usr/bin/env python3
"""
THE ESTATE HARNESS: a Python script that walks AER 360 end to end as a founder (Spec T7).

Bear, 19 September 2026: "A Python script that will test AER 360 end to end: building the
policy, creating wallets, creating names for the signatures, creating a whitelist. You decide
the parameters, the money. I want to find out if there are still any bugs, because now we have
very serious people asking to be onboarded, and we need to know where we stand."

Two laws, carried from Spec T1:

  THE HARNESS IS THE FOUNDER, NOT A JUDGE. It speaks to AER 360 exactly as a founder's browser
  does: the same HTTPS routes under /v1, the same passkey, the same interview answered one
  question at a time, the same read-back and confirmation. It holds no admin key, no platform
  key and no rule of its own.

  A FAILURE IS EVIDENCE, NOT A VERDICT. When a station does not come out as expected, the report
  carries what was sent, what came back word for word, which route answered, and where the truth
  can be read. The harness never paraphrases an answer and never guesses at a cause.

Read from the AER 360 code (aeredium/AERAccounts, main after PR #106, commit e651616) rather than
from memory:
  apps/server/src/routes/auth.ts           invite/options, invite/verify, login/options, login/verify, session
  apps/server/src/routes/guards.ts         the session cookie, the x-csrf-token header on mutating routes, the roles
  apps/server/src/routes/onboarding.ts     interviews, answers, readback, confirm/options, confirm, compile, charter
  apps/server/src/routes/invites.ts        POST /v1/invites (viewer, author; principal refused by name), the register
  apps/server/src/routes/approverseats.ts  the seats, grant, take
  apps/server/src/routes/payees.ts         payees, addresses, promote, approve
  apps/server/src/routes/sets.ts           review, sets, submit; routes/approvals.ts: challenge, approve
  apps/server/src/routes/journey.ts        GET /v1/journey; routes/workspace.ts: workspace, readiness
  apps/server/src/services/webauthn.ts     attestation none, user verification required
  apps/server/src/services/session.ts      the cookie aer_accounts_session, assertCsrf
  apps/server/src/services/stepup.ts       the digest-bound challenge, a 120-second freshness window
  apps/server/src/http.ts                  the error body {error: {code, message, detail…}} and the status per code
  packages/shared/src/refusals.ts, money.ts, payeeaddress.ts, journey.ts

Spec T8 (20 September 2026, from the first live run and Bear's rulings of that morning) taught the
harness to expect what the law says. The venue-contract probe expects acceptance: "Unless it is
stipulated explicitly in the questionnaire, it must be accepted" — the questionnaire decides policy,
and a contract is an address. The read-back is compared by content, rendered in the estate's own
spoken forms (services/onboarding.ts, readback(), the `spoken` switch, read at main after PR #108,
commit dff4c9a, where that file is e651616's byte for byte): a list entry's values in the order the
estate stores them, which is jsonb's (db/onboardingschema.ts, `value: jsonb('value')`) — for the
census, name — role — email. A slow call is a fact to report, never a finding. And when a previous
report stands in the working folder, the closing table says what closed since it, what is still
open and what is new.

Spec T10 (20 September 2026, after AER 360 Spec 91, PR #112, deployed to the estate, and the fourth live run,
aer360-harness-2026-09-20-135419.md, where Ben's press after Ada's was counted as Ada's because the two shared
one credential): every person is brought in on their own credential. Spec 91 made an `author` invitation mint
a credential of the person's own; a passkey enrolled before it keeps speaking for the shared credential until
that credential is revoked at the platform, and a seat bound to the shared credential stays bound until it is
re-granted. So after each person signs in with their stored passkey, S4 compares the session's credentialId
with the founder's; where they are equal S4 says so and brings the person in again — the founder mints a new
author invitation for the same name and email, the person redeems it with a NEW software passkey stored beside
the old one (<person>-2-<date>.json, never overwriting it), and their session is the new one. Ada's seat is
granted again where it is enrolled_not_seated or names a credential other than her session's. S10 asserts that
the sessions carry distinct credential ids, none the founder's, and reads the People register's Spec 91 marker
("shares a credential with …") for each person. S6 is Spec T9's, unchanged, and reports what the estate answers.

Spec T11 (21 September 2026, from the run of the same night, aer360-harness-2026-09-21.md, and the estate's catalog at
AER 360 Spec 92, commit cf3be4a, CATALOG_VERSION 14): the answer book learns catalog version 14 and the auditor reads the
new law back. The run stopped at S3 and S5 on the seven questions Spec 92 added (C11A, C11C, C19, WO1, WO2, WO3, WO4); the
book answers them (aer360_answers.py) and states the version it answers, which S3 reports beside what the estate served — the
estate states no catalog version on the roads a browser walks, so an unknown question is reported with the book's version and
the inference that the estate's is later. S10 reads the new law back against the compiled charter: `payeeApproval` (C11A: the
change approvers, the census of four at a quorum of two), `payeeVenueContracts` refused (C19 No), `holder` (WO1: Ben Signatory,
by_person, Officer), `signingTiers.holderAloneUpToCents` 200000 and `twoSignaturesUpToCents` 1000000, and the third party WO2
names as a signer beside WA1's people; against the read-back, the two figures as the book wrote them and never as the written
US$1.00, and C19's door line. S11's venue probe follows the charter: where the compiled policy charter says `refused`, the probe
expects the payee door's own refusal — PAYEE_IS_VENUE_CONTRACT, 422, in the sentence `payeeIsVenueContractSentence` composes —
and reports an acceptance as the finding; an estate whose C19 is Yes, or was never asked, keeps the expectation of 20 September.
S7 keeps its three amounts and says in its expectation column what the tiers would do with each (P1 within the holder's own
figure, P2 two signatures, P3 three); it still cannot run until the workspace has a funding account, and says so.

Spec T13 (22 September 2026, from the run of 23:44 the night before, aer360-harness-2026-09-21-234438.md, against the estate at
AER 360 Spec 98, and from the faucet's mechanism as Bear recorded it the same night): the harness presses for the funding wallet,
funds it from the faucet as the founder would, and reads the payee register back after the count. S5 ends by reading GET
/v1/workspace; where `fundingWalletAbsence` stands it presses for the wallet as Harriet — the options road first, whose challenge the
estate derives from `funding-wallet:<workspace id>:<issuedAtMs>` under the purpose `workspace.funding_wallet` (routes/workspace.ts,
FUNDING_WALLET_PURPOSE; services/stepup.ts, deriveChallenge), then POST /v1/workspace/funding-wallet with issuedAtMs and the passkey's
assertion — reads the workspace again and reports "funding wallet: <address> on <home stack>, key <id>". A refusal is reported in the
estate's words (WALLET_BIRTH_REFUSED carries the gateway's sentence; GATEWAY_UNAVAILABLE is a fault) and S5 fails naming it; a wallet
already born is reported and never pressed for again. Where the wallet's native balance on the AEREDIUM testnet reads below 0.1 SEAR —
eth_getBalance through the chain's public RPC named in the faucet record (aer360_tables.py), because the estate offers a browser no live
balance of its funding wallet — the harness POSTs the address to the faucet once, exactly as the faucet page does, and reports the answer
verbatim; it never asks twice in one run and never invents a balance. S6 judges the register, not the press: GET /v1/payees decides, and
a register that reads `proposed` after the platform counted 2 of 2 fails S6 with the mirror sentence, the truth until AER 360 Spec 100.
S7, with a wallet present, names each refusal verbatim and adds one line saying what the three payments need together — US$18,249.99
of USDC — so Bear can fund the wallet by hand; the harness never mints or moves the asset. S8 reads `transactable True` once the wallet
exists, and the report's summary carries the wallet's address.

Spec T15 (22 September 2026, from the run of 13:50 the same day, aer360-harness-2026-09-22-135010.md, against the estate before AER 360
Spec 99 (and before Spec 100: the register still read proposed), and from Spec 99 as it was built, aeredium/AERAccounts commit 33e039c): the harness has the approvers sign a change of who the
approvers are, and S6 counts Ada. Since T12 the harness presses the roster until the count is met and walks a refusal back once; Ada's
seat on Harness Holdings' whitelist roster is bound to a passkey the harness retired, Spec 95 proposed the move when she redeemed a fresh
invitation, the charter asks two approvers to agree to a change of the approvers (C12), so the platform holds the move as a pending
ceremony and nobody signed it. With Spec 99 the door exists — GET /v1/roster/changes, POST /v1/roster/changes/{pendingTxId}/sign under a
step-up of purpose `roster.change` — and S4 walks through it as the census would: after every person has signed in on their own
credential it reads the roster changes as the founder and, for each change the estate lists as awaiting, signs in turn as each person the
list names as able to sign, with their stored passkey, reading signaturesCollected after each, until the estate reports it applied; then
it re-reads the roster changes and asserts the seat now names the owner's current credential. Each signature is judged: a counted one
reports the numbers; a refusal is judged for Rule 13 the way S10 judges every refusal and reported in the estate's words, never retried.
A change the estate lists as expired is reported and the move is proposed afresh, once; a second expiry fails S4 naming the ceremony.
S6 expects Ada's press counted (1 of 2) and Ben's (2 of 2), stops at the count so Cora is not asked, and a SIGNATURE_NOT_COUNTED for a
person whose seat S4 just moved is a finding, not a note. S10 asserts `roster.seat_rebound` in the audit trail (the accountant's export,
GET /v1/export/audit) for each seat S4 moved, naming every signer, and drops T12's note where there is nothing left to note. A fresh
estate, whose register lists no change, leaves S4 unchanged but for one line.

TWO DISAGREEMENTS CARRIED TO BEAR, NOT SILENTLY RESOLVED. (1) SPEC.md §1 says that for a change listed expired "the harness signs the
seat's owner in once more so Spec 95 proposes it afresh". The estate proposes a move at a re-invitation's redemption, at a seat grant
and at the self-seat, and not at a sign-in: `rebindRosterSeats` is called from routes/auth.ts (invite/verify) and from the two seat roads
in services/approverseats.ts, never from login/verify, and enrolment.ts says in its own words that a sentence telling the person to
"sign in again" would send them to a door that proposes nothing; the estate's own expired sentence names the two roads that do —
"Granting <who>'s seat again in this room, or <who> redeeming a fresh invitation, proposes the move afresh." So the harness takes the
lighter of the two, the founder granting the seat again (POST /v1/approver-seats/grant, which Spec 95 answers by presenting the move),
and says so in the step. (2) The ceremony the live estate holds for Ada's seat was opened on 21 September at Spec 95, before Spec 99
wrote the seat's row (`roster.change_proposed` is written where the awaiting outcome is composed), so the list will show it as "a roster
change this estate did not propose", which the estate offers no press for and the harness does not guess whose seat it moves. It takes
the same road once: the founder grants again each seat the charter names for a person of the harness, so Spec 95 proposes any such move
afresh and records it — the platform's ceremony is content-bound, so a live ceremony is reached again, now recorded, and a lapsed one is
born afresh — then re-reads the list and signs. If Bear would rather the harness only report such a change, the one branch to remove is
named in `sign_the_roster_changes`.

Spec T14 (22 September 2026, amended 22:35 — replacing a text that kept a float wallet's key in a file, which the corridor's law forbids:
Bear, "we are only using threshold signatures. There is no key anywhere to be found" — built 24 September 2026, after AER 360 Spec 104 and
platform Spec 154 went live): the harness pays in cents. Every money answer and expectation of Harness Holdings is scaled by one thousand
(aer360_answers.py: the tiers US$2.00 and US$10.00, the hold US$10.00, the daily US$50.00, the payments US$1.25, US$4.99 and US$12.00),
because the sandbox estate pays on real chains with real USDC. The float is a WORKSPACE, not a file: Harness Treasury, born once by the
harness exactly as Harness Holdings is (its founder's passkey under ~/.aer360-harness/harness-treasury/, its funding wallet a key allocated
on the platform and held in the enclave), whose address Bear funds with USDC once; before the three payments, where Holdings' USDC is below
their sum, the Treasury pays the shortfall to Holdings' address as one payment of one set, approved with the Treasury founder's passkey,
through the estate's own road, and the harness waits for the run to land. Gas is a balance in dollars on the platform's ledger (U3): S7
reads both workspaces' gas accounts from the estate, proves the review's refusal for want of gas in U3's sentence with the figures it read
(S7a), and credits a workspace's gas account through the platform's ADMIN credit road — with the credential Bear files in
~/.aer360-harness/admin.env, never in the repository, never printed — only on the review's GAS_SHORTFALL for that workspace (Spec T26,
below; T14's text had it credit each account on every run). S7 is judged on money that moved — the run's status, the userOpHash, the
handleOps transaction hash and the payee's USDC balance before and after, the gas debited beside — and S10 counts the money to the cent.
The card road is not walked by the harness. The signatures the estate asks against those the tiers would are a disagreement carried to
Bear in S7's own comment; the order of the gas credits was a second, settled by Spec T26.

Spec T18 (24 September 2026, from Bear's ruling "Let's move to Arbitrum."; amended 16:55: no address changes, the chain is one word in one
place): the book pays on Arbitrum. The run of 16:00 refused S7 on `ethereum` because no chain names a paymaster; P1c deploys the corridor's
on Arbitrum One, and AER 360 Spec 106 (aeredium/AERAccounts, commit 2665c94) made C9 offer `Arbitrum One` and the compiler write a chosen
network by the registry's id, `arbitrum`. So aer360_tables.py answers C9 with `Arbitrum One` and names PAYEE_CHAIN `arbitrum`, and every
chain word the harness sends or expects reads that one name at run time: S3 first reads the served C9 options and, where `Arbitrum One` is
absent, stops with "Spec 106 is not live: C9 offers <list>; nothing amended" — the draft stands unconfirmed and the standing charter is
untouched — and, once compiled, judges the recorded networks against exactly ['aeredium', PAYEE_CHAIN], naming the difference (`allowed`
is printed, not judged: a sandbox charter's allowedChains is the test set); S6 creates the payees on PAYEE_CHAIN and names, in its line, a
same-named payee an earlier run left on another chain, which is left alone; S6 and S7 resolve a payee by (name, chain) before any payment
and never pay a record whose chain differs; S7's funding note and T14's Treasury sentence name the chain; the register and asset reads
(T3, T13) read on it; and S11's venue probe sends the corridor's UNISWAP_V3_ARBITRUM row (Uniswap v3 SwapRouter02 on chain 42161, checked
once against Uniswap's published deployments) and expects PAYEE_IS_VENUE_CONTRACT for a payee registered on PAYEE_CHAIN. The pinned keys
keep the names they were first minted under, so no address moved; the tiers, the holds, the three payments and their outcomes stand.

Spec T19 (25 September 2026): the harness reaches the wait with a quorum of two, signs as two people, and a scenario that stops at
its first line says so in red. AER 360 Spec 109 (aeredium/AERAccounts, commit e2dcc6e) made a write whose approved-destinations list
the platform holds for the client's own approvers a WAIT rather than a failure: the compile answers 202 `awaiting_approvals`, one read
(GET /v1/onboarding/ceremonies) says who has not signed, and each approver signs where they stand under their own passkey; the
signature that meets the count finishes the write as the presser. S14 finds-or-starts a second wallet-account interview named
`Harness Holdings — approvals` (an awaiting one of that name is resumed at the ceremonies read, never started twice), answered as
the book answers the first except WQ = 2 and WA1 naming Ada and Ben, asserts the 202 and the read (0 of 2, both in maySign), then
`finish_awaiting`: Ada signs (1 of 2, callerHasSigned; her second press meets APPROVER_ALREADY_SIGNED), Ben signs and the write
finishes — the trail's interview_written pressed by Ben, two ceremony_signed, one write_awaiting_approvals, and no second funding
wallet. Every refusal is judged for Rule 13 as S10 judges them. The harness never strands its estate: before S5 the runner finishes
any wallet-account interview the estate hands back awaiting (a lapsed ceremony has the founder press Finish the write first), or
S5 reports "FAILED — prerequisite: <name> stands awaiting approvals and could not be finished"; `confirm_and_compile` accepts the
202 for S14 alone and stops S5 with "the write is waiting for approvals; S5 expects a write that finishes". A rerun opens another
account. And a StationStop that names a missing prerequisite — a station that could not start, or could not run to its judgment,
for want of something it names — is now its own outcome kind, FAILED — prerequisite, beside PASS and FAIL: red in the closing table
and on a terminal, counted as failure for the exit code, the line naming the scenario and what was missing (S7 with no Treasury:
"Harness Treasury not born"); a stop on the estate's refusal stays fail, the estate failing. A scenario that did not start has
proven nothing.

Spec T24 (3 October 2026, from the owner's two rulings of that night: "No more than $1." and "The money should always be paid to
my MetaMask address. Always."): on a real chain the estate harness pays the owner's own wallet, and the book's payments total no
more than one dollar. The finding, not re-diagnosed: every payee address aer360_tables.py derives from its seed has no key behind
it — harmless on the AEREDIUM testnet, lost money since Spec T18 moved PAYEE_CHAIN to `arbitrum`; the run of 28 September paid
US$18.24 to addresses nobody can spend from. So where PAYEE_CHAIN is not one of TESTNET_CHAIN_NAMES: S6 and S7 read
~/.aer360-harness/payee.env (OWNER_PAYEE_ADDRESS, EIP-55 checksummed; OWNER_PAYEE_CHAIN equal to PAYEE_CHAIN) once per run, never
from the repository, and that address is Northwind Supplies', Contoso Legal's and the one-off destination's — the payees created,
promoted and whitelisted at it through S6's ceremony, every payment resolved to it by (name, chain); the file missing or malformed
stops S6 before any payee is made and S7 before any payment with the spec's sentence, and no derived address is ever paid on a
real chain. The book's amounts on a real chain are 50, 1 and 49 cents (aer360_answers.payments; T14's stand on the testnet), the
Treasury's shortfall is computed from them, and the gas credit is unchanged. Each S7 payment line names the payee's address and
the words "the owner's wallet"; S10's money note says by how much Holdings' USDC and gas account fell, the payments that landed
plus their gas. Spec 69's hold on the one-off is stated honestly: the estate counts a destination old once any instruction not
rejected has paid it (setgates.ts, isDestinationNew), and HH-0001 pays the owner's wallet moments before HH-0002, so S7 reads the
runs register before the one-off and says "the one-off destination is the owner's wallet, already paid by this estate, so Spec
69's hold is not provable this run" — a pass with the words, not a failure — or that the wallet is new and the hold provable. The
holds and the tiers stand as T14 left them, so by the charter's own arithmetic no payment of the one-dollar book is held by the
band; S11's hold probe is made only where P3 is above the hold, and says so otherwise. On the testnet the derived table and T14's
figures stand.

Spec T26 (4 October 2026, from the owner's ruling on the estate run of 13:40 that day — the harness read Harness Holdings' gas account
at US$99.71 and the Treasury's at US$119.95, found the set of three needed at most US$0.33 of gas, and went to credit ten more dollars
to each through the platform's admin road, which could not be reached from the Mac, so S7 failed on a credit nobody needed: "That is
stupid. Why is that happening? It's certainly not my rule. So, undo that now."): gas is credited only when the review says the account
is short, never on a standing order. T14 said the sandbox credits gas "as the sandbox may", and the build read "may" as "does, every
run"; the two balances are the measure of the error. A gas credit is a cure for a refusal: the harness credits a workspace's gas account
only when the estate's review has refused GAS_SHORTFALL for that workspace in this run, once per refusal, sized by that refusal's
ceilingUsdCents as T14 sizes it (ten dollars, or the next ten above twice the ceiling), and the review is asked again; a second
GAS_SHORTFALL after a credit fails S7 naming both figures, the platform not having credited what it said it did. `credit_gas` is called
from exactly two places — `more_gas_for_holdings` on a payment's review and the Treasury's own cure on its payment — and the standing
credits of S7's old step 5 and the Treasury's pre-credit are gone. admin.env is read only when a credit is about to be made (`credit_gas`
is handed the reader): its absence, or an admin road that cannot be reached, fails S7 only on a run that needed a credit, and the
sentence names the refusal that needed it; a run whose gas accounts cover its sets credits nothing, needs no admin road, reads no
credential and says nothing of it. S7a proves what T14 says it proves where Holdings' gas account is below the ceiling; where the account
covers the ceiling S7a's line reads "S7a not provable this run: Harness Holdings' gas account holds US$X, and this set needs at most US$Y;
the gate admitted the set, which is right" — a finding under S7 and in the report's Findings, never a fail, never a cause for a credit.
S7's line carries both gas balances before and after; S10's money note reconciles each workspace's gas account — the credits made in this
run less its gas debits equals the movement, to the cent. The two balances the sandbox accounts hold are left where they are: sandbox
gas, spent by future runs at cents each.

Spec T27 (8 October 2026, from the owner's ruling of that day — "This needs to be done now. You want the estate to know the answer to
those questions." — after AER 360 Spec AER360-115, aeredium/AERAccounts PR #137, merge commit b523cbf, raised the Policy Interview to
catalog version 15): the answer book learns catalog version 15. C2, the company ceiling, and C3, the daily total, are asked again after
C9 and before C10, both money and both required, and the book answers them US$100.00 and US$1,000.00 — the figures every signing entry of
Harness Holdings and Harness Treasury already carries — so S3 walks 25 pages where it walked 23 and states version 15. The estate states
no catalog version, so S3 reads it off the interview's questions: where the Policy Interview asks neither C2 nor C3 — an interview begun
under version 14 — the sentence names both versions and the book answers it as before (version_15_words). S10 reads the two lines version
15 adds to the read-back (audit_ceiling_lines): C2_WRITTEN ("What the company ceiling becomes") directly after C2's line and C3_WRITTEN
("What the daily total becomes") after C3's, in the sentence of services/charterceilings.ts ceilingReadBackSentence — "written" on a fresh
estate, and with STANDING_CEILING_KEPT after it where an earlier Policy Interview of the estate stands written. Which of the two is read
off what this run saw before S3 began, with no call of its own: S2's journey (stage 1 done) and the state the interview was begun in
(earlier_policy_stood_written); a run that did not read the journey admits either form and says which the estate spoke. A line missing,
standing elsewhere or saying anything else — a figure other than US$100 and US$1,000 among it — is a finding in the estate's words; and
the compiled charter's amountsUsdCents.denyCeiling and dailyTotal are compared with C2 and C3 (10000 and 100000). Nothing else in the
harness moves: no station, no call, no payment.

Spec T28 (8 October 2026, on the owner's ruling of that day — "What do you think if we fix the harness to answer yes when the question
is asked, and let's see whether that fixes the problem, because that would be the easiest fix of them all?" — agreed with one bound, so
the yes is never blind): the founder confirms a repeat. The first run after Spec T27 met the estate's fifth creation gate, the duplicate
screen (setgates.ts duplicateScreen): the one-dollar book pays the same three invoices to the owner's wallet on every run, the screen
matches a payment to the same address, chain and asset, for the same amount, under the same reference, made within seven days
(config.ts DUPLICATE_WINDOW_DAYS), and the run of 4 October lay four days back — so every creation was refused DUPLICATE_UNACKNOWLEDGED,
"This looks like a payment that has already been made recently. Confirm it is intentional to continue.", and nothing moved. The refusal
is acknowledgeable, and the screen a founder uses carries the press (PaymentEntry.tsx). So after every review S7 makes — the Treasury's,
S7a's set of three, and each of P1, P2 and P3 — the duplicate screen is read beside the review's acknowledgeable list, and each warning
is judged (answer_the_duplicate_screen, repeat_within_bound): within the bound only where its previouslySentAt is before this run began,
its previousInstructionId is not an instruction this run created, and the row reviewed repeats no payment this run created (the screen
names one match a row, so an earlier run's twin can stand in for this run's own). All within, the review is made again with
duplicatesAcknowledged true — before any gas is credited — its gate must pass with evidence ending "acknowledged by the author", and the
run is created with the acknowledgement (S7a creates nothing); the creation's own screen is judged the same way before the run is
submitted, a run it cannot bound left a draft; and one note per warning, written when the payment's creation carries the yes, says which
earlier run the estate remembered (read off the runs registers S7 already reads) and that this run's founder confirmed it. A warning of
this run, or one the harness cannot bound, is a finding in the estate's words with its detail: nothing acknowledged, nothing created, and
S7 fails naming it; a refused second review, or one whose gate does not pass, creates nothing. S7's line says "no run was created" where
none was, never "the estate asked ? signature(s)". Pathfinder's S11, which shares the payment road, leaves the confirmation off: its code
is unchanged, and a Pathfinder run resumed at S4 to S10, which funds its agent again under the same reference, meets the screen there as
the live estate has always made it.

Spec T31 (1 November 2026, from the three estate runs of 31 October and 1 November on production): the estate harness learns AER 360 Spec
AER360-118 and Spec AER360-CAT-16, and never strands its estate. (1) S3's compile of an amendment answered 202 in Spec AER360-118's shape — the
charter change that waits for its quorum, `{state: awaiting_change_approvals, interviewId, change}` — which the harness read as a malformed Spec 109
body; `charter_change_that_waits` reads it, and `finish_charter_change` finishes it by the estate's road as the people it names (GET
/v1/charter-changes as the founder; for each approver other than the confirmer, in SIGNERS_IN_ORDER's order, POST …/approve/options and …/approve
under their own passkey, once; the change read again after each press and the count judged as T19 judges a ceremony's). The count is a reading,
not a verdict: S3's line and S10's note say approvalsRequired, how many approvals wrote the change and whether the confirmer is counted among them,
beside what the spec intends (SPEC_118_COUNTS_THE_CONFIRMER: services/charterchanges.ts counts the confirmer's own agreement for one where the approval
law says so, C15); only a change written on fewer approvals than that is S10's finding against the estate. (2) T19 §2 extended: before S3 begins an
interview, a change an earlier run left pending is finished first by the same code, or S3 stops "FAILED — prerequisite: a charter change stands
pending and could not be finished", naming it; the withdraw road is never taken. (3) The read-back book (aer360_answers.py, `lines_beside`) learns
Spec AER360-CAT-16: in the sandbox each ceiling's line reads "Recorded as your production figure: …", and C3 is followed first by the sandbox figure's
line and the derived week and month, so C3_WRITTEN stands three lines after C3; S10 compares against the book as amended, as strictly as before.
(4) S7's expectations are derived from the charter the harness answered in S5 and the sandbox allowance (`expectation_of_the_charter`) and appended at
the end of each payment's part of the line beside what the estate answered — the parenthetical keeps the book's word, on the owner's ruling of 1
November 2026, because a test file the session's policy refuses pins it — and S7a "not provable this run" is a note, no longer a finding. (5) A press
the estate refuses STEP_UP_INVALID because "Response counter value N was lower than expected M" has the person's passkey counter set to M (never
lowered), saved at once, noted, and is made once more, once (`press_once_more_on_the_counter`); S10 carries the note as a reading.

Spec T32 (14 November 2026, on the owner's words of that day, after the estate's Bitcoin work was merged: "Instead of guessing, why don't you go and
check the repository for the harness, and if it does not know Bitcoin, then add that in the code? And let's merge it and run it."): the estate harness
learns that an estate holds bitcoin. The estate's Spec AER360-BTC-1, with its two security readings, is the contract, read from the specification as
the brief carries it whole and never from the estate's code, which stands outside the harness's working folder (aer360_tables.py, BITCOIN_SPEC). An
estate may hold bitcoin as a store of value; the charter names it; the estate shows the holding's address; the holding is read, never moved, through
two sources that must agree; and bitcoin is not a way to pay. The book answers the catalog's new question, C9B, Yes (aer360_answers.py, catalog
version 20), and eight stations walk it as Spec T29's five walk Solana, numbered with a b beside S3, S5, S6 and S7 so nothing moves: S3b The charter
names bitcoin (the read-back and the compiled charter S3 read, held to the question's own words and to heldNetworks); S5b-1 Bitcoin address (GET
/v1/aer360/bitcoin: the address the estate shows, held to the form of the network the deployment serves — tb1q in the sandbox, bc1q live — or the
estate's one sentence where the main network's row is closed, printed for a person, never invented, no faucet asked); S5b-2 Bitcoin reading (GET
/v1/aer360/bitcoin/wallets/:walletId, as the founder's "Read this wallet's bitcoin": a reading, or the closed road, the stopped road and the limit each
in its own code, or a silence, told apart as the specification tells them, a silence never a pass); S6b, S7b-1 and S7b-3, a payee, a set's review
and a run each offered one satoshi on the estate's Bitcoin row and each refused BITCOIN_HELD_NOT_PAID in the estate's sentence, matched with the
harness's sentence matcher (corridor_harness.matches_sentence), nothing written and nothing moved; and S7b-2 and S7b-4, the imported file and the
deposit, which say by name that their door's shape is not in the specification and are skipped. Where the estate answers that it does not hold
bitcoin, or that the Bitcoin road is closed on this deployment, the Bitcoin stations after that answer stop with one sentence that says which and
are skipped — counted as skipped in the closing table and the summary, never as passed. S10 reads the new law back: the C9B line through the book,
and heldNetworks in the compiled charter (audit_charter). Every sentence and every code matched is the specification's; what the specification
names without its words is printed from the estate's answer and held only to what the specification does say, and each such reading is said in the
station's line. Nothing of a station that existed changes.

Spec T35 (13 December 2026, on the owner's words of that day, after the estate harness was run on production that morning: "Let's fix the harness
completely."): the estate harness walks today's estate, whole. The run of 13 December ended with 9 stations passed, 6 failed and 8 skipped; the
payments passed, and what failed was the harness standing behind the estate, which had shipped catalog versions 17 to 24 and version 0.170 since
the harness last learned it. For this spec the session copied the estate's own code and specifications at aeredium/AERAccounts main 096ae1c9 to
reference/estate-at-096ae1c9/, byte for byte, and everything new here was read there and never from memory; a fact in none of those files is
taken from the estate's answer at the run, printed, and not matched. In six groups. (1) The answer book answers catalog version 24 (aer360_answers.py:
the departments' chapter, each person's department, the principals' chapter composed from the rows the page serves, the two networks the harness
pays on, C9B answered No by the foreman's decision and the Bitcoin stations left skipped by name until a spec re-teaches them to the estate's Spec
AER360-BTC-2, and Cora Clerk's limit of one dollar a payment), and the journey has the five stages journey.ts numbers. (2) Every press for a wallet
names its principal, Ben Signatory, and no successor; S5s uses the register's two lowest-numbered Solana wallets and presses only for what it lacks;
S5 says the register from the register and the holdings at the close from the close, and a register of wallets none of which the close holds is a
finding; S11 presses step one of a wallet's birth with no principal and expects WALLET_PRINCIPAL_REQUIRED. (3) The state is said by its two names,
limited mode and production mode, with the stored value of the realm named as the stored value; no allowance in all is read or expected, and S7,
S7s-1 and the read-back are held to the estate's own limit for ONE transaction, read from what the workspace states; S11 reviews one payment a cent
above it and expects the estate's sentence. The harness's own bound stands untouched: no run pays more than one dollar in all, every cent of it to
the owner's own wallet. (4) The auditor's finding of 13 December is explained, and it was the book's and not the estate's (audit_lines_beside says
how). (5) Five stations walk what the estate has gained, each reading or refused and none paying: S7p-1 and S7p-2, a named person's limits
enforced; S7h, Holdings by network; S7t-1, the Actions page, held to the estate's own table of words (aer360_actions.py reads it from the dated
record); S7t-2, the inbox's Completed list. (6) The double, the suite, the dry run and the words follow.

Runs on the Mac's own Python 3.9.6 with the standard library only: urllib.request, http.cookiejar,
json, hashlib, secrets, base64, struct, subprocess. The one binary it calls is /usr/bin/openssl,
through aer360_passkey.py. Nothing to install; nothing is shipped to any box.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import http.client
import http.cookiejar
import json
import os
import re
import secrets
import shutil
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aer360_actions as ACT  # noqa: E402  (the estate's table of the words of every kind of act, read from the dated record of it: Spec T35, S7t-1)
import aer360_answers as A  # noqa: E402
import aer360_estate_road as R  # noqa: E402  (the payee road S6 walks, shared with Pathfinder's S11 since Spec T23)
import aer360_passkey as PK  # noqa: E402
import aer360_tables as T  # noqa: E402
from corridor_harness import matches_sentence  # noqa: E402  (the harness's sentence matcher, Spec T1 §7: the Bitcoin stations match the estate's sentences with it, Spec T32)

# ---------------------------------------------------------------------------
# Constants read from the AER 360 code.
# ---------------------------------------------------------------------------
DEFAULT_BASE = "https://accounts.aeredium.io"
DEMO_BASE = "https://demo.accounts.aeredium.io"
SESSION_COOKIE = "aer_accounts_session"  # services/session.ts SESSION_COOKIE
CSRF_HEADER = "x-csrf-token"  # routes/guards.ts requireMutatingSession
STEPUP_MAX_AGE_SECONDS = 120  # services/stepup.ts STEPUP_MAX_AGE_MS
JOURNEY_STAGE_IDS = [  # packages/shared/src/journey.ts JOURNEY_STAGES, in order, read at aeredium/AERAccounts 096ae1c9 (reference/estate-at-096ae1c9/; Spec T35)
    # Five since the estate's Spec AER360-ONE-1b (18 November 2026): "No stage waits on an acceptance rehearsal or on a ceremony by an officer". The
    # two stages the harness knew between these, acceptance_rehearsal and transit_ceremony, are gone from the road; the third keeps its stored id,
    # `working_the_sandbox`, and is named "Work within your estate's limit". The count is the table's own length, never a literal beside it.
    "policy_interview", "first_wallet_account", "working_the_sandbox", "identity_verification", "live",
]
JOURNEY_STAGE_COUNT = len(JOURNEY_STAGE_IDS)
STORE_DIR = os.path.expanduser("~/.aer360-harness")
USER_AGENT = "aer360-harness/1.0 (python-stdlib)"
SLOW_CALL_SECONDS = 2.0  # S12: every call over two seconds is listed
RETRY_AFTER_5XX_SECONDS = 2.0  # S12: a 5xx is retried once after two seconds, both answers kept
HTTP_TIMEOUT_SECONDS = 60.0
# Bear's ruling of 20 September 2026 on S11's venue probe (Spec T8). The questionnaire decides policy and a
# contract is an address; the day the questionnaire gains a stipulation against venue contracts, the
# probe's expectation flips to a refusal. Until then a refusal is the finding, with this ruling quoted.
VENUE_RULING = "Bear, 20 September 2026: unless the questionnaire stipulates otherwise, an address is accepted"
# Spec T11 (21 September 2026): the questionnaire gained the stipulation the same day (AER 360 Spec 92, catalog version 14, C19), and
# Harness Holdings answers it No. The probe reads the compiled policy charter's `payeeVenueContracts` at run time: `refused` expects the
# payee door's own refusal — PAYEE_IS_VENUE_CONTRACT, 422 (packages/shared/src/refusals.ts; http.ts), in the sentence
# `payeeIsVenueContractSentence` composes, naming the venue as it publishes itself and the chain sent (services/payees.ts,
# assertPayeeIsNotVenueContract) — and reports an acceptance as the finding; `accepted`, or a charter that was never asked (null,
# which every reader takes as the founder's default), keeps the expectation of 20 September.
PAYEE_IS_VENUE_CONTRACT = "PAYEE_IS_VENUE_CONTRACT"
PAYEE_IS_VENUE_CONTRACT_STATUS = 422
VENUE_CONTRACT_QUESTION_ID = "C19"  # services/payees.ts VENUE_CONTRACT_QUESTION_ID
# The estate's own names for the venues its closed table knows (packages/shared/src/venues.ts, VENUE_NAMES), and which of them the
# corridor's pinned probe address is. The sentence the door says names the venue by its published name, never its id.
ESTATE_VENUE_NAMES = {"uniswap_v3": "Uniswap v3", "pancakeswap_v3": "PancakeSwap v3"}
CORRIDOR_VENUE_IDS = {"UNISWAP_V3_ETHEREUM": "uniswap_v3", T.UNISWAP_V3_ARBITRUM: "uniswap_v3"}  # Spec T18: the probe sends the Arbitrum row
# Spec T18 §4: the precondition, checked at C9 before anything is amended. The book answers C9 with T.C9_NETWORK_CHOICE, which AER 360 Spec 106
# added to the catalog's OTHER_NETWORKS; an estate before Spec 106 — or a box whose seeded catalog rows still carry the three-network offer
# (106's ship note) — serves C9 without it, and S3 stops with this sentence: the draft stands at C9, unconfirmed and uncompiled.
NETWORKS_QUESTION_ID = "C9"
SPEC_106_NOT_LIVE = "Spec 106 is not live: C9 offers %s; nothing amended"
# What the estate tells a browser about its catalog version: nothing. routes/onboarding.ts answers an interview's id and state, and
# the page carries none; the interview row's catalogVersion never leaves the server. So S3 reports the book's version beside this.
ESTATE_STATES_NO_CATALOG_VERSION = ("the estate states no catalog version on the roads a browser walks (routes/onboarding.ts answers an "
                                    "interview's id and state, and the page carries none)")
# The two figures WO3 and WO4 arrive written with, as the read-back speaks them (services/onboarding.ts, spokenAnswer, money).
WRITTEN_DOLLAR_SPOKEN = "US$1 and 00 cents."
# C19 answered No: the read-back's own line about the payee door (services/onboarding.ts, VENUE_DOOR_READBACK_QUESTION_ID).
VENUE_DOOR_READBACK_QUESTION_ID = "C19_DOOR"
VENUE_DOOR_READBACK_SENTENCE = "You answered No: such an address will be refused when entered."
# Spec T27 — the company's two ceilings (AER 360 Spec AER360-115, catalog version 15, aeredium/AERAccounts b523cbf). A Policy Interview that asks
# C2 and C3 reads back, directly after each, a line of its own saying what the figure becomes (services/onboarding.ts, readback:
# CEILING_PER_PAYMENT_READBACK_QUESTION_ID and CEILING_PER_DAY_READBACK_QUESTION_ID, synthetic), in the sentence of services/charterceilings.ts,
# ceilingReadBackSentence: the per-payment and daily limits of the estate's own signing entries, in whole US dollars rounded up (aapclient.ts,
# dollarsCeilingOf), grouped as en-US groups them — and, where an earlier Policy Interview of the estate stands written (earlierPolicyStandsWritten),
# that a limit already standing is kept. Spec T31: the sentences live in the read-back book (aer360_answers.py, `lines_beside`), which learned Spec
# AER360-CAT-16 — in the sandbox each ceiling is "Recorded as your production figure", and C3 is followed first by the sandbox figure's line and the
# derived week and month — and Spec AER360-118's two standing sentences; the names below are the book's, kept for the readers that use them here.
CEILING_QUESTION_IDS = A.CEILING_QUESTION_IDS
CEILING_READBACK_LINES = A.CEILING_READBACK_LINES
CEILING_WRITTEN_SENTENCES = A.CEILING_WRITTEN_SENTENCES
CEILING_ROUNDED_UP = A.CEILING_ROUNDED_UP
STANDING_CEILING_KEPT = A.STANDING_CEILING_KEPT
STANDING_CEILING_CHANGED_BY_QUORUM = A.STANDING_CEILING_CHANGED_BY_QUORUM
CEILING_PARTNER_UNANSWERED = A.CEILING_PARTNER_UNANSWERED
# Spec T31 §1.1 — A CHARTER CHANGE WAITS FOR ITS QUORUM (AER 360 Spec AER360-118, aeredium/AERAccounts 83d9d42, PR #140; read at main a80ac13:
# routes/charterchanges.ts, services/charterchanges.ts, packages/shared/src/wire.ts CharterChangeWaitView and CharterChangeView). An amendment of the
# charter whose standing charter asks for more agreement than the confirmer's (C12, with A8's roster, and C15 for whether the confirmer counts) is not
# written at its compile: the compile answers 202 {state: awaiting_change_approvals, interviewId, change}, the change is held in the Approver inbox, and
# the approval that meets the count writes it in the same request (state `written`). The roads are the inbox's, each approval under the approver's own
# passkey (passkeysign.ts, purpose `charter.change`, the digest `charter-change:<workspace id>:<change id>:<issuedAtMs>`).
INTERVIEW_AWAITING_CHANGE_APPROVALS = "awaiting_change_approvals"  # wire.ts INTERVIEW_AWAITING_CHANGE_APPROVALS
CHARTER_CHANGES_ROUTE = "/v1/charter-changes"                       # GET: every change of the estate that waits or stands approved, as the caller reads it
CHARTER_CHANGE_APPROVE_OPTIONS_ROUTE = "/v1/charter-changes/%s/approve/options"
CHARTER_CHANGE_APPROVE_ROUTE = "/v1/charter-changes/%s/approve"
CHARTER_CHANGE_PURPOSE = "charter.change"                           # routes/charterchanges.ts: the step-up's purpose
CHARTER_CHANGE_BINDING = "charter-change:%s:%s:%s"                  # the digest one approval is bound to: workspace, change, issuedAtMs
CHARTER_CHANGE_NOT_LISTED = "CHARTER_CHANGE_NOT_LISTED"             # 404-class: the change is not this workspace's, or not pending (approved, written, withdrawn)
CHARTER_CHANGE_WAITING = "CHARTER_CHANGE_WAITING"                   # one change in flight: a second amendment is refused while one stands pending
CHARTER_CHANGE_PREREQUISITE = "a charter change stands pending and could not be finished"  # Spec T31 §1.2: S3's stop where an earlier run's change cannot be finished
# What Spec AER360-118 intends of the count (services/charterchanges.ts, the header "WHO MAY APPROVE, AND WHO IS ASKED", and changeFactsOf /
# approveCharterChange: needed = approvalsRequired − (confirmerCounts ? 1 : 0) − recorded), said in the report beside what the estate did.
SPEC_118_COUNTS_THE_CONFIRMER = (
    "Spec AER360-118 counts the confirmer's own agreement — the confirm itself, under passkey — for one of the eyes exactly where the approval law "
    "says it does (services/charterchanges.ts: confirmerCountsForOne, C15, else the charter's arithmetic); it is never a recorded approval and never "
    "counted twice, so a change is written when approvalsRequired less one for the confirmer (where the confirmer counts) approvals are recorded")
# Spec T31 §1.5 — the passkey counter the estate expects. @simplewebauthn/server refuses an assertion whose counter is not above the stored one in
# these words, which the estate carries as STEP_UP_INVALID's cause: the harness adopts the estate's figure (never lowering its own) and presses once more.
COUNTER_LOWER_THAN_EXPECTED = re.compile(r"Response counter value (\d+) was lower than expected (\d+)")
STEP_UP_INVALID = "STEP_UP_INVALID"
# Where an invitation's seconds go (Spec T8): routes/invites.ts mints the invitation, awaits the email's
# dispatch (attemptDispatch), stamps the row, and only then answers 201. A fact to report, not a finding.
INVITATION_SENDS_FIRST = "the invitation road sends the email before it answers, which is where its four seconds go"
# Spec T10: the People register's Spec 91 marker, as the People screen speaks it (packages/shared/src/enrolment.ts,
# sharesCredentialSentence: "shares a credential with <names>; invite them again to give them their own").
SHARES_CREDENTIAL_MARKER = "shares a credential with"
# The report's name in the working folder: aer360-harness-<date>.md, and -<HHMMSS> for a later one the same day.
REPORT_NAME = re.compile(r"^aer360-harness-(\d{4}-\d{2}-\d{2})(?:-(\d{6}))?\.md$")
# Spec T13 (22 September 2026): the funding wallet, as AER 360 Spec 98 built it (aeredium/AERAccounts, commit 56582b8;
# routes/workspace.ts, services/fundingwallet.ts, services/stepup.ts), and the faucet (aer360_tables.py, from the cabinet's faucet
# record). The press is a step-up like the interviews' confirm: the options road answers a challenge the estate derives —
# HMAC(secret, setDigest|credentialId|purpose) with setDigest `funding-wallet:<workspace id>:<issuedAtMs>` — and the press carries
# issuedAtMs and the passkey's assertion over it. The harness reads the workspace before it presses, so a wallet already born is
# reported and FUNDING_WALLET_ALREADY_BORN is never met.
# Spec T21 §5 (26 September 2026): the file S5 writes the funding wallet down in for the corridor harness, under the
# estate's own folder of the store — ~/.aer360-harness/harness-holdings/funding-wallet.json — {address, chain, keyId, readAt}.
FUNDING_WALLET_FILE = "funding-wallet.json"
FUNDING_WALLET_OPTIONS_ROUTE = "/v1/workspace/funding-wallet/options"
FUNDING_WALLET_ROUTE = "/v1/workspace/funding-wallet"
FUNDING_WALLET_PURPOSE = "workspace.funding_wallet"  # routes/workspace.ts FUNDING_WALLET_PURPOSE
FUNDING_WALLET_BINDING = "funding-wallet:%s:%s"  # the setDigest half of the binding: the workspace id, then issuedAtMs
NO_FUNDING_WALLET_REASON = "no funding wallet"  # services/fundingwallet.ts NO_FUNDING_WALLET_REASON: the readiness answer's reason
WALLET_BIRTH_REFUSED = "WALLET_BIRTH_REFUSED"  # 502: the gateway answered, and the answer was no — its words travel in detail.gatewaySaid
GATEWAY_UNAVAILABLE = "GATEWAY_UNAVAILABLE"  # 503: not configured, not reached, or reached and not now — a fault, not a judgment
FUNDING_WALLET_ALREADY_BORN = "FUNDING_WALLET_ALREADY_BORN"  # 409: never met by this harness, which reads before it presses
# S6's mirror sentence (Spec T13 §3): the platform counted the quorum and the estate's register still reads proposed — the truth
# until AER 360 Spec 100 fixes the mirror; S6 passes after it, when the register reads whitelisted on the next GET /v1/payees.
MIRROR_DISAGREES = "the platform counted %s of %s and the register reads %s; the estate's mirror disagrees with the platform"
# Spec T15 (22 September 2026): the roster ceremony's door, as AER 360 Spec 99 built it (aeredium/AERAccounts, commit 33e039c). The roads and
# the step-up purpose are pinned in aer360_tables.py; these are the codes the signing pass meets and judges (packages/shared/src/refusals.ts;
# apps/server/src/http.ts for each status). Every sentence travels in the estate's words; none is composed here.
CHANGE_SIGNER_NOT_ON_ROSTER = "CHANGE_SIGNER_NOT_ON_ROSTER"  # 403: the roster's no, naming who may sign, judged before the platform is asked
ROSTER_CHANGE_UNKNOWN = "ROSTER_CHANGE_UNKNOWN"  # 404: the id names nothing signable here — the platform lists none, or this estate did not propose it
APPROVER_ALREADY_SIGNED = "APPROVER_ALREADY_SIGNED"  # 409: the platform's record carries this signer already; refused from the record, never asked twice
SIGNATURE_NOT_COUNTED = "SIGNATURE_NOT_COUNTED"  # 403: the platform did not count the signer; its words travel in detail.platformSaid
PLATFORM_REFUSED = "PLATFORM_REFUSED"  # 502: the platform's own no — a ceremony expired, approved or consumed — in its words (Spec 97)
REPROPOSALS_AT_MOST = 1  # Spec T15 §1: a move whose change is listed expired is proposed afresh once; a second expiry fails S4 naming the ceremony
PROPOSED_AFRESH = "proposed afresh"  # the pass's word for a change it could not sign as listed, whose move the founder's grant proposed again
SEAT_REREAD_ATTEMPTS = 3  # Spec T17 §2: after the count is met S4 re-reads the seat up to three times over a bounded wait, and says "moved" only on a true read
SEAT_REREAD_WAIT_SECONDS = 1.0  # the bounded wait between those re-reads (no-op under the test clock)
# Spec T14 (22 September 2026, amended 22:35; built 24 September 2026): the harness pays in cents, funds Harness Holdings from Harness Treasury —
# a second sandbox workspace whose key lives only in the enclave — credits a gas account through the platform's admin road only on the review's
# GAS_SHORTFALL (Spec T26, 4 October 2026: a credit is a cure for a refusal, never a standing order), proves the gas refusal (S7a) and judges S7
# on money that moved. The rows, roads, codes and sentences are pinned in aer360_tables.py, read from AER 360 Spec 104 and platform Spec 154;
# these are the harness's own bounds and the spec's order of signers.
LANDING_READS = 30  # after POST /v1/sets/{id}/execute answers, GET /v1/sets/{id} is read up to this many times while an instruction is not terminal
LANDING_WAIT_SECONDS = 3.0  # the bounded wait between those reads (no-op under the test clock)
TRAIL_PAGES_AT_MOST = 40  # GET /v1/export/audit is followed by its nextCursor up to this many pages of AUDIT_EXPORT_LIMIT rows
SIGNERS_IN_ORDER = ("ben", "cora", "ada", "harriet")  # SPEC.md §4's order for a run that waits: the holder, the clerk, then the approver and the third party
# Spec T19 §3: what S7 names as missing when it stops at its first line — the summary line reads "S7 — FAILED — prerequisite — payments: <this> — <the sentence>"
TREASURY_NOT_BORN = "Harness Treasury not born"            # no passkey stored for its founder and no --treasury-invite: the first run births it
TREASURY_NOT_FUNDED = "Harness Treasury not funded"        # the birth run: born this run, its address printed, and Bear funds it once before the rerun
TREASURY_SHORT = "Harness Treasury short of the run"       # it stood before and holds less than the shortfall
TREASURY_NOT_SIGNED_IN = "Harness Treasury not signed in"  # its founder's session could not be opened
TREASURY_NO_WALLET = "Harness Treasury has no funding wallet"
NO_ADMIN_CREDENTIAL = "no admin credential filed"          # ~/.aer360-harness/admin.env is absent on a run whose review refused GAS_SHORTFALL, so the cure could not be made (Spec T26: read only then)
OWNER_PAYEE_NOT_FILED = "the owner's payee address not filed"  # Spec T24: ~/.aer360-harness/payee.env absent or malformed on a real chain — S6 makes no payee, S7 pays nothing
FOUNDER_NOT_ENROLLED = "the founder not enrolled here"     # S1: no passkey stored for the founder and no --invite <link>; the first run needs the link
NO_FOUNDER_SESSION = "no founder session"                  # every station after S1 that needs the founder signed in
# Spec T29 (the Solana road, 24 October 2026, amended 30 October): the prerequisites its stations name, and the bounds of the wait for the owner's SOL
WRONG_SIGNING_GROUP = "the workspace is not on group-100"  # S1's pre-flight: the plan's signing group is not the production group, so the run stops at S1 (§0a.4)
SOLANA_NOT_ALLOWED = "the account's allowed chains lack solana"  # S5s: no entry in force on the platform names solana; the Solana stations stop by name (§0a.4)
SOLANA_STATIONS_SKIPPED = "the Solana stations skipped"    # S6s, S7s-1, S7s-3: S5s pressed for no wallet and said why — the estate's refusal, or the pre-flight's
NO_SOLANA_WALLET = "no Solana wallet of the harness's"     # S6s, S7s-1, S7s-3: no wallet of S5s's stands in the register, and the store names none
NO_SOLANA_PAYEE = "no Solana payee of the harness's"       # S7s-1, S7s-2: no payee of S6s's stands on solana in the register
SOLANA_AMOUNT_NOT_WRITTEN = "the book names no SOL amount"  # S7s-1: the owner's figure is not written in the book (§0a.3)
WAITING_FOR_SOL = "waiting for the owner's SOL"            # S7s-1: the wallet's lamports fell short of the payment and its reserve within --funds-wait (§0a.3)
NO_ROOM_UNDER_THE_DOLLAR = "no room under the one-dollar total"  # S7s-1: the book's payments and this one, at the estate's valuation, would exceed one dollar (Spec T24)
ALLOWANCE_SHORT = "the sandbox allowance is short"         # no station of this leg says it since Spec T35; kept because Harness Real World's R7s-1 (aer360_real_world.py), which that spec does not touch, still names it
ABOVE_THE_ESTATE_LIMIT = "the payment is above the estate's limit for one transaction"  # S7s-1 (Spec T35): the estate values the payment above the limit its own row carries; the allowance in all, which Spec T29 §0a.6 read here, is gone (Spec AER360-PLAIN-2, item 2)
# Spec T35 (13 December 2026): what the stations added for today's estate name where their prerequisite did not arise
NO_SESSION_FOR_THE_PERSON = "no session for the person the limit names"         # S7p-1: Cora Clerk is not signed in, so nothing can be entered as her
NO_ACTIONS_TABLE = "the estate's table of actions could not be read"             # S7t-1: reference/estate-at-096ae1c9/packages/shared/src/actions.ts is not in this checkout
NO_TRAIL_TO_READ = "the trail could not be read"                                 # S7t-1: GET /v1/export/audit answered no rows the page's acts can be told by
FUNDS_WAIT_SECONDS = 180.0                                 # --funds-wait's default: how long S7s-1 waits for the owner's SOL to reach the wallet (Pathfinder's bound, Spec T23)
FUNDS_POLL_SECONDS = 15.0                                  # between two reads of the wallet's lamports through the estate's holdings road while it waits (no-op under the test clock)
# Spec T32 (Bitcoin held as a store of value, 14 November 2026): what S5b-2 names where a source did not answer. A silence is reported as a silence
# and never as a pass: the station could not run to its judgment for want of an answering source, which is FAILED — prerequisite, naming it.
BITCOIN_SOURCES_SILENT = "a Bitcoin source was silent"     # S5b-2: the estate answered a silence for a wallet it was asked to read (Spec AER360-BTC-1 §4: silence is not a refusal)
SPEC_106_NOT_LIVE_PREREQUISITE = "AER 360 Spec 106 not live"  # S3's precondition (Spec T18 §4), checked before anything is amended
SPEC_109_NOT_LIVE_PREREQUISITE = "AER 360 Spec 109 not live"  # S14's first line: the estate has no door onto the writes that wait
# Spec T28 (8 October 2026, on the owner's ruling of that day, agreed with one bound so the yes is never blind): the estate's fifth creation gate,
# the duplicate screen, as AERAccounts main has it (b523cbf). services/setgates.ts duplicateScreen refuses DUPLICATE_UNACKNOWLEDGED, acknowledgeable,
# for a payment to the same address, on the same chain, in the same asset, for the same amount, under the same invoice reference
# (coalesce(invoiceRef, '')), in any run of the workspace not rejected and created within DUPLICATE_WINDOW_DAYS (config.ts: 7); its detail names
# payee, address, amountMinor, invoiceRef, previousInstructionId and previouslySentAt — the earlier RUN's createdAt. Acknowledged
# (ReviewInput.duplicatesAcknowledged) the gate passes, the warning stays on the run, and the evidence reads "<n> possible duplicate(s), acknowledged
# by the author"; unacknowledged, a creation is refused with it (services/payoutsets.ts createSet throws the first blocking refusal; http.ts: 422).
# The screen a founder uses carries the press (apps/web/src/screens/PaymentEntry.tsx: the box, Check again, then Submit this run, each sending
# duplicatesAcknowledged). The harness says yes only to a warning naming a payment of an EARLIER run; any other is a finding.
DUPLICATE_GATE = "duplicate_screen"                    # setgates.ts: the fifth gate's name in the review payload
DUPLICATE_UNACKNOWLEDGED = "DUPLICATE_UNACKNOWLEDGED"  # refusals.ts: acknowledgeable at the review; the creation's refusal, 422, where it was not acknowledged
DUPLICATE_UNACKNOWLEDGED_SENTENCE = "This looks like a payment that has already been made recently. Confirm it is intentional to continue."  # refusals.ts REFUSAL_MESSAGES
DUPLICATE_ACKNOWLEDGED_EVIDENCE = "acknowledged by the author"  # how the gate's evidence ends once the author said yes (setgates.ts)
REPEAT_BOUND_WORDS = ("only where the review's duplicate screen names a payment of an earlier run (previouslySentAt before this run began); "
                      "a duplicate within this run is a finding, never acknowledged")  # SPEC.md §3.3: what each second review's dry line says
REPEAT_CONFIRMED_NOTE = "the estate's duplicate screen named %s %s under %s as paid on %s (run %s); this run's founder confirmed it, as a founder would (Spec T28)"
REPEAT_WITHIN_RUN_PROBE = "%s: a duplicate within this run, never acknowledged (Spec T28)"  # the finding's name; %s is the payment's key, or S7a
REPEAT_UNBOUNDED_PROBE = "%s: a duplicate the harness cannot bound, never acknowledged (Spec T28)"  # where the warning states its facts unreadably
NO_RUN_CREATED = "no run was created"  # SPEC.md §3.2: S7's line where the estate created no run, never "the estate asked ? signature(s)"
ISO_INSTANT = re.compile(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:?\d{2})$")
S_RECOVERY = re.compile(r"recover", re.IGNORECASE)  # Spec T29 §3.1: the one word nothing a Solana wallet's routes answer may carry (the owner's ruling of 23 October 2026)

STATIONS: List[Tuple[str, str]] = [
    # Spec T32: the Bitcoin stations join the leg as Spec T29's joined it, with the letter b — S3b beside S3, S5b-1 and S5b-2 beside S5 (after the
    # Solana wallet), S6b beside S6, S7b-1 to S7b-4 beside S7 — so that no existing station is renumbered and --from keeps its meaning
    ("S1", "Enrol"), ("S2", "Journey"), ("S3", "Policy Interview"), ("S3b", "The charter names bitcoin"), ("S4", "People"),
    # Spec T29: the Solana road's stations join the leg beside S5, S6 and S7, numbered S5s, S6s, S7s-1, S7s-2 and S7s-3 so that no existing
    # station moves and --from keeps its meaning
    ("S5", "Wallet account"), ("S5s", "Solana wallet"), ("S5b-1", "Bitcoin address"), ("S5b-2", "Bitcoin reading"),
    ("S6", "Payees"), ("S6s", "Solana payee"), ("S6b", "A payee in bitcoin"),
    ("S7", "Payments"), ("S7s-1", "SOL payment"), ("S7s-2", "The curve belt"), ("S7s-3", "Solana holdings"),
    ("S7b-1", "A payment set in bitcoin"), ("S7b-2", "An imported file in bitcoin"), ("S7b-3", "A payment run in bitcoin"), ("S7b-4", "A deposit in bitcoin"),
    # Spec T35: what the estate has gained since the harness last learned it, walked at no cost beside S7 as Spec T29's and Spec T32's stand
    # beside it, each with its own letter so that no existing station is renumbered and --from keeps its meaning — p for a named person's
    # limits (Spec AER360-PLAIN-2, item 6), h for Holdings by network (Spec AER360-HOLD-1), t for the trail's two pages (Spec AER360-TRAIL-1).
    # Each reads or is refused; none pays and none moves anything.
    ("S7p-1", "A person's limit"), ("S7p-2", "A sign-in no invitation names"), ("S7h", "Holdings by network"),
    ("S7t-1", "The Actions page"), ("S7t-2", "The Completed list"),
    ("S8", "Journey and readiness"),
    ("S9", "The tour"), ("S10", "The auditor"), ("S11", "The attacker"), ("S12", "The optimizer"),
    # Spec T19: the write that waits for approvals, walked after the three hats — a second wallet account at a quorum of two, signed by two people
    ("S14", "The write that waits"),
]
STATION_IDS = [s for s, _ in STATIONS]

PASS = "pass"
FAIL = "fail"
# Spec T19 §3: a station that stopped at a missing prerequisite — what it needed was not there, and the stop names it — is neither a
# pass nor the estate's failure; it is a failure with its own name, counted as failure for the exit code, red in the closing table
# and on a terminal. A stop on the estate's refusal (a confirm or a compile answered a refusal code) stays `fail`: the estate failing.
FAILED_PREREQUISITE = "FAILED — prerequisite"
SKIPPED = "skipped"
NOT_RUN = "not run"
OUT_OF_SCOPE = "out of scope"
RED = "\033[31m"  # the terminal's red, for the one outcome kind said in red (Spec T19 §3); never written to the report's text
RESET = "\033[0m"
FAILURES = (FAIL, FAILED_PREREQUISITE)  # the outcome kinds that make the exit code 1

# The sentences a refusal must never be (Rule 13: a refusal is never told as an outage, and a
# bare status code or a generic sentence names nothing). Compared case-insensitively.
GENERIC_REFUSAL_PHRASES = (
    "something went wrong", "try again later", "could not be reached", "internal server error",
    "unauthorized", "forbidden", "bad request", "an error occurred", "unknown error",
)
# The fields whose values are passkey material or secrets, redacted to their last four characters.
REDACTED_FIELDS = {
    "pem", "clientDataJSON", "attestationObject", "authenticatorData", "signature", "userHandle",
    "csrfToken", "token", "sealedToken", "accountKey", "cookie", "set-cookie", "Cookie", "Set-Cookie",
}


class HarnessError(Exception):
    """A fault of the harness or its surroundings, never a judgment about the estate."""


class Unreachable(HarnessError):
    """The network did not answer: connect error, timeout. A fault, not a refusal."""


class StationStop(Exception):
    """
    A station stops here, with its own sentence; the run continues where the next does not depend on it. Since Spec T19 §3 a stop that
    NAMES a missing prerequisite is the outcome kind FAILED — prerequisite: the station could not run to its judgment, so it proved nothing
    about the estate — which is not the estate's failure and not a pass (S7 with no Treasury: "Harness Treasury not born"; the sentence says
    the rest, and the line carries both). A stop that names none — a confirm or a compile answered a refusal code, a road refused — stays
    `fail`: the estate failing, in its own words. `because` (Spec T26 §3.3) is the refusal that needed the gas credit this stop ended — the
    estate's S7 line says it before the sentence; a caller that formats the stop itself (Pathfinder's S11) keeps its own words.
    """

    def __init__(self, sentence: str, prerequisite: Optional[str] = None, because: Optional[str] = None):
        super().__init__(sentence)
        self.sentence = sentence
        self.prerequisite = prerequisite
        self.because = because

    def __str__(self) -> str:
        return ("%s — %s" % (self.prerequisite, self.sentence)) if self.prerequisite else self.sentence


# ---------------------------------------------------------------------------
# Redaction: secrets and passkey material to their last four characters.
# ---------------------------------------------------------------------------
def last4(value: Any) -> str:
    text = str(value)
    if len(text) <= 4:
        return "…" + text
    return "…" + text[-4:]


class Secrets:
    """Every secret the run has seen, so no evidence line can carry one whole."""

    def __init__(self) -> None:
        self.values: List[str] = []

    def add(self, value: Optional[str]) -> None:
        if isinstance(value, str) and len(value) >= 8 and value not in self.values:
            self.values.append(value)

    def redact_text(self, text: str) -> str:
        out = text
        for value in sorted(self.values, key=len, reverse=True):
            if value in out:
                out = out.replace(value, last4(value))
        return out

    def redact(self, value: Any, key: Optional[str] = None) -> Any:
        if isinstance(value, dict):
            return {k: self.redact(v, k) for k, v in value.items()}
        if isinstance(value, list):
            return [self.redact(v, key) for v in value]
        if isinstance(value, str):
            if key in REDACTED_FIELDS:
                return last4(value)
            if key == "url" and "#" in value:
                head, _, token = value.partition("#")
                return "%s#%s" % (head, last4(token))
            return self.redact_text(value)
        return value


def token_of_link(link: str) -> str:
    """The invitation's token is the fragment of the link: <origin>/invite#<token> (routes/invites.ts, invite.ts)."""
    fragment = urllib.parse.urlparse(link.strip()).fragment
    if not fragment:
        raise HarnessError("the invitation link carries no #<token> fragment; the token rides in the fragment of the link")
    return fragment


def names_in_words(names: Sequence[Any]) -> str:
    """`namesInWords` (packages/shared/src/enrolment.ts): "Harriet Founder, Ben Signatory and Cora Clerk"."""
    spoken = [str(n) for n in names]
    if len(spoken) <= 1:
        return spoken[0] if spoken else ""
    return "%s and %s" % (", ".join(spoken[:-1]), spoken[-1])


def shares_credential_sentence(shared_with: Sequence[Any]) -> str:
    """The People screen's one marker sentence (Spec 91, item 4), word for word as `sharesCredentialSentence` composes it."""
    return "%s %s; invite them again to give them their own" % (SHARES_CREDENTIAL_MARKER, names_in_words(shared_with))


def now_ms() -> int:
    return int(time.time() * 1000)


def now_iso() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="milliseconds")


def payee_is_venue_contract_sentence(venue_name: str, chain: str, question_id: str = VENUE_CONTRACT_QUESTION_ID) -> str:
    """`payeeIsVenueContractSentence` (packages/shared/src/refusals.ts, Spec 92), word for word."""
    return ("This address is the contract of %s on %s. Your charter says a payee must be a wallet held by a person or a company "
            "(question %s). Nothing was saved." % (venue_name, chain, question_id))


def venue_law_of(charter: Optional[Dict[str, Any]]) -> str:
    """
    What the compiled policy charter says the payee door does with a venue's contract: 'refused' where `payeeVenueContracts` is
    refused (C19 No), else 'accepted' — a charter that was never asked compiles null, which every reader takes as the founder's
    default (onboardingcompiler.ts, venueContractsOf; Bear, 20 September 2026).
    """
    return "refused" if isinstance(charter, dict) and charter.get("payeeVenueContracts") == "refused" else "accepted"


def expected_recorded_networks() -> List[str]:
    """
    Spec T18 §2: the networks the compiled policy charter must record — Aeredium, the law (13v), then the networks the book names at C9 —
    exactly these, in the compiler's order. Spec T35: the book names the two the harness pays on, so they are PAYEE_CHAIN and solana, each by
    the registry's id of the display name chosen (aer360_tables.chain_id_for_name).
    """
    # The payments' chain stays one word in one place (Spec T18's single-source rule): it is T.PAYEE_CHAIN, which the book's first choice names, and
    # the other networks the book names follow by the registry's id of each
    others = [T.chain_id_for_name(name) for name in (A.POLICY_ANSWERS.get(NETWORKS_QUESTION_ID) or {}).get("choices") or [] if name != T.C9_NETWORK_CHOICE]
    return ["aeredium", T.PAYEE_CHAIN] + [chain for chain in others if chain != T.PAYEE_CHAIN]


def recorded_networks_difference(recorded: Any) -> Optional[str]:
    """
    S3's judgement of the recorded networks (Spec T18 §2): None where the charter records exactly Aeredium and the networks the book names;
    else one sentence naming the difference — what is recorded and not expected, and what is expected and not recorded. `allowed` is printed,
    never judged here: since the estate's Spec AER360-ONE-1a the compiled set of an estate in limited mode is the deployment's own test set and
    the networks the charter records, and the deployment's set is not the harness's to know (S10 holds that every recorded network is allowed).
    """
    expected = expected_recorded_networks()
    if not isinstance(recorded, list):
        return "the charter records no networks (recordedChains %s), not %s" % (json.dumps(recorded, ensure_ascii=False), expected)
    got = [str(c) for c in recorded]
    if sorted(got) == sorted(expected):
        return None
    extra = [c for c in got if c not in expected]
    missing = [c for c in expected if c not in got]
    parts: List[str] = []
    if extra:
        parts.append("%s %s recorded and not expected" % (", ".join(extra), "is" if len(extra) == 1 else "are"))
    if missing:
        parts.append("%s %s expected and not recorded" % (", ".join(missing), "is" if len(missing) == 1 else "are"))
    return "the charter records the networks %s, not %s: %s" % (got, expected, "; ".join(parts))


def version_15_words(asked: Sequence[str]) -> str:
    """
    Spec T27 §4: what a Policy Interview's questions — those this run answered and those its read-back carries — say of its catalog version,
    which the estate does not state (ESTATE_STATES_NO_CATALOG_VERSION). Nothing where it asks both of the two version 15 added (A.ADDED_IN_V15):
    the book's version and the interview's agree, and S3's sentence stands as Spec T11 wrote it. Otherwise a clause naming the version its
    questions show beside the book's — 14 where it asks a question version 14 added (A.ADDED_IN_V14), else a version before 14 — because an
    interview begun under an earlier catalog is never asked C2 and C3 (questioncatalog.ts, seedCatalog never rewrites a version's rows) and the
    book answers it as before.
    """
    added = list(A.ADDED_IN_V15["policy"])
    present = [q for q in added if q in asked]
    if len(present) == len(added):
        return ""
    if present:
        return "; this Policy Interview asks %s and not %s, though catalog version 15 added both" % (
            " and ".join(present), " and ".join(q for q in added if q not in present))
    shown = "catalog version 14" if any(q in asked for q in A.ADDED_IN_V14["policy"]) else "a catalog version before 14"
    return "; this Policy Interview asks neither %s, which catalog version 15 added, so it stands at %s and the book answered it as before" % (
        " nor ".join(added), shown)


def venue_law_of_the_book() -> str:
    """The same reading off the answer book's C19, for a dry run and for a run that compiled no policy charter."""
    return "refused" if (A.POLICY_ANSWERS.get("C19") or {}).get("choice") == A.VENUE_NO else "accepted"


def usd(cents: Any) -> str:
    """A figure in cents as Spec T11 writes one: US$2,000.00."""
    whole, frac = divmod(int(cents), 100)
    return "US$%s.%02d" % ("{:,}".format(whole), frac)


def under_the_tiers(amount: str, holder_alone_cents: Optional[str], two_signatures_cents: Optional[str]) -> str:
    """
    What the signing tiers (Spec 92, WO3 and WO4) would do with a payment of `amount` — a plain decimal of USDC, read as dollars,
    because the tiers' figures are US cents and USDC is the dollar-pegged asset the payments are made in (Spec T11 §4): within the
    holder's own figure, two signatures, or three. A wallet held by no one has no first figure; up to its two-signature figure a
    payment is one approver's passkey (onboardingcompiler.ts, the tier rules).
    """
    if two_signatures_cents is None:
        return "under the tiers: no figures compiled for this account"
    cents = int(T.minor_units(amount, 2))
    two = int(two_signatures_cents)
    if holder_alone_cents is not None and cents <= int(holder_alone_cents):
        return "under the tiers: within the holder's own figure (%s), one signature — the holder's" % usd(holder_alone_cents)
    if cents <= two:
        if holder_alone_cents is None:
            return "under the tiers: up to the two-signature figure (%s) of a wallet held by no one, one approver's passkey" % usd(two)
        return "under the tiers: two signatures (above %s, up to %s)" % (usd(holder_alone_cents), usd(two))
    return "under the tiers: three signatures (above %s)" % usd(two)


# Spec T31 §1.4: the destination rule a wallet account's charter compiles from O3's "Yes" (onboardingcompiler.ts, whitelistMode): a payment to a
# destination this estate has never paid waits for an approver (Spec 69); the other modes hold nothing for a new destination here.
HOLDS_NEW_DESTINATIONS = "hold_non_listed"


def expectation_of_the_charter(amount_cents: int, day_before_cents: int, hold_cents: Optional[int], daily_cents: Optional[int], one_off: bool,
                               paid_before: Optional[bool], whitelist_mode: Optional[str], limit_cents: Optional[int],
                               limit_words: str = "the estate's limit for one transaction") -> Dict[str, Any]:
    """
    Spec T31 §1.4: what the charter the harness answered expects of one payment, derived from that charter and never from the book's fixed words —
    the per-payment hold (amountsUsdCents.holdOverPerTx, O2), the daily figure (dailyTotal, O1, the run's earlier payments of the day counted in
    `day_before_cents`), the destinations rule (whitelistMode, O3) and — Spec T35 — the estate's own limit for ONE transaction (`limit_cents`, the
    figure its row carries while it is in limited mode, with `limit_words` saying where it was read; None for an estate in production mode, or
    one whose limit this run did not read). Until Spec T35 the last of these was the sandbox's allowance in all, which the estate no longer
    holds (Spec AER360-PLAIN-2, item 2): nothing holds a run to a total since the estate's birth. In the order the estate meets them: a payment
    worth more than the estate's limit is refused at its review (SANDBOX_PAYMENT_CEILING, in the sentence that names the limit); a declared
    one-off to a destination the estate has never paid waits for the approver (Spec 69), and one to a destination it has paid before is not
    held; a payment at or above the per-payment hold waits for the approver, as one taking the day past its figure does; any other proceeds.
    Returns the word S7's line says after "expected to", and `waits` (None where the review refuses), which S7 sets beside what the estate
    answered — a reading, never a verdict.
    """
    if limit_cents is not None and amount_cents > limit_cents:
        return {"word": "be refused at its review: it is worth more than %s, %s" % (limit_words, usd(limit_cents)), "waits": None}
    destination = ""
    if one_off and whitelist_mode == HOLDS_NEW_DESTINATIONS:
        if paid_before is False:
            return {"word": "wait for the approver: a declared one-off to a destination this estate has never paid (Spec 69)", "waits": True}
        if paid_before is None:
            return {"word": "wait for the approver where the destination is new to this estate (Spec 69)", "waits": True}
        destination = "; a declared one-off to a destination this estate has paid before, which Spec 69 does not hold"
    if hold_cents is not None and amount_cents >= hold_cents:
        return {"word": "wait for the approver: at or above the per-payment hold of %s" % usd(hold_cents), "waits": True}
    if daily_cents is not None and day_before_cents + amount_cents > daily_cents:
        return {"word": "wait for the approver: it takes the day past its %s" % usd(daily_cents), "waits": True}
    held = ("under the per-payment hold of %s" % usd(hold_cents)) if hold_cents is not None else "with no per-payment hold"
    day = (" and within the day's %s" % usd(daily_cents)) if daily_cents is not None else ""
    return {"word": "proceed: %s%s%s" % (held, day, destination), "waits": False}


# ---------------------------------------------------------------------------
# The duplicate screen, read and bounded (Spec T28): pure functions over a review's payload, so a recorded answer can prove them.
# ---------------------------------------------------------------------------
def instant_of(text: Any) -> Optional[_dt.datetime]:
    """
    An instant as the estate writes one (Date.toISOString: 2026-10-04T06:12:13.456Z) or as the harness stamps its own start (now_iso:
    2026-10-08T14:37:00.123+08:00), as an aware datetime; None for anything else, which the bound never reads as a time.
    """
    found = ISO_INSTANT.match(str(text or "").strip())
    if not found:
        return None
    year, month, day, hour, minute, second, fraction, zone = found.groups()
    try:  # an offset of a day or more, a month of thirteen: not an instant, and never a crash in the middle of S7
        if zone == "Z":
            tz = _dt.timezone.utc
        else:
            digits = zone[1:].replace(":", "")
            offset = _dt.timedelta(hours=int(digits[:2]), minutes=int(digits[2:]))
            tz = _dt.timezone(offset if zone[0] == "+" else -offset)
        return _dt.datetime(int(year), int(month), int(day), int(hour), int(minute), int(second), int((fraction or "0")[:6].ljust(6, "0")), tzinfo=tz)
    except ValueError:
        return None


def gate_of(payload: Any, name: str) -> Optional[Dict[str, Any]]:
    """A review's gate by the name setgates.ts gives it, or None where the payload carries none."""
    gates = payload.get("gates") if isinstance(payload, dict) else None
    return next((g for g in (gates or []) if isinstance(g, dict) and g.get("gate") == name), None)


def duplicate_gate_of(payload: Any) -> Optional[Dict[str, Any]]:
    """The review's fifth gate, the duplicate screen (setgates.ts: `duplicate_screen`), or None where the payload carries none."""
    return gate_of(payload, DUPLICATE_GATE)


def repeat_warnings(payload: Any) -> List[Dict[str, Any]]:
    """The duplicate screen's DUPLICATE_UNACKNOWLEDGED refusals, in the order the gate lists them — kept on the gate once acknowledged, as the estate keeps them."""
    gate = duplicate_gate_of(payload) or {}
    return [r for r in (gate.get("refusals") or []) if isinstance(r, dict) and r.get("code") == DUPLICATE_UNACKNOWLEDGED]


def asset_amount(minor: Any, asset: str) -> str:
    """Minor units in the asset's own decimals, as the book writes an amount: 500000 of USDC → "0.50 USDC"; a figure that is not an integer is said as it came."""
    text = str(minor if minor is not None else "")
    if not INTEGER_TEXT.match(text) or text.startswith("-"):
        return "%s (minor units) of %s" % (text or "an amount the estate did not state", asset)
    decimals = T.ASSET_DECIMALS.get(asset, 0)
    whole, fraction = divmod(int(text), 10 ** decimals)
    digits = str(fraction).rjust(decimals, "0").rstrip("0").ljust(min(2, decimals), "0") if decimals else ""
    return "%d%s %s" % (whole, ("." + digits) if digits else "", asset)


REPEAT_EARLIER, REPEAT_WITHIN_RUN, REPEAT_UNBOUNDED = "earlier", "within this run", "unbounded"  # what repeat_within_bound finds a warning to name


def repeat_within_bound(warning: Dict[str, Any], started_at: str, created: Dict[str, Dict[str, Any]],
                        row: Optional[Dict[str, Any]] = None) -> Tuple[str, str]:
    """
    Spec T28 §3.1: what the estate's warning names, and the words for why — REPEAT_EARLIER, the one kind within the bound: a payment of an
    EARLIER run, its previouslySentAt a time before this run began and its previousInstructionId not among the instructions this run created
    (`created`, id → the payment's key, run and the facts the screen matches on); REPEAT_WITHIN_RUN: a payment of this run — the instruction it
    names is this run's, or the reviewed `row` repeats a payment this run created (the screen names one match a row, `.limit(1)`, so an earlier
    run's twin can stand in the warning for this run's own, and the estate's acknowledgement would cover both), or the payment was made after
    this run began; REPEAT_UNBOUNDED: a warning that states its facts unreadably — the harness never acknowledges what it cannot bound (§4).
    The clock alone would admit this run's own payment where the estate's clock runs behind the Mac's; the ids and the rows catch it whatever
    the clocks say.
    """
    detail = warning.get("detail") if isinstance(warning.get("detail"), dict) else {}
    sent_at, previous = detail.get("previouslySentAt"), detail.get("previousInstructionId")
    if previous and str(previous) in created:
        mine = created[str(previous)]
        return REPEAT_WITHIN_RUN, "instruction %s is %s's, which this run created (run %s)" % (previous, mine.get("key"), mine.get("set_id"))
    row = row or {}
    for instruction_id, mine in created.items():
        if (str(mine.get("address") or "").lower() == str(detail.get("address") or "").lower() and str(mine.get("amountMinor")) == str(detail.get("amountMinor"))
                and (mine.get("invoiceRef") or "") == (detail.get("invoiceRef") or "")
                and all(str(mine.get(k) or "").lower() == str(row[k]).lower() for k in ("chain", "asset") if row.get(k))):
            return REPEAT_WITHIN_RUN, ("this row repeats %s's payment, which this run created (instruction %s, run %s) — the screen names %s, and its "
                                       "acknowledgement would cover this run's own payment too" % (mine.get("key"), instruction_id, mine.get("set_id"), previous or "no instruction"))
    when, began = instant_of(sent_at), instant_of(started_at)
    if not previous:
        return REPEAT_UNBOUNDED, "the warning names no previousInstructionId, so the repeat cannot be bounded"
    if when is None:
        return REPEAT_UNBOUNDED, "previouslySentAt %r is not a time the harness can read, so the repeat cannot be bounded" % (sent_at,)
    if began is None:
        return REPEAT_UNBOUNDED, "this run's start %r is not a time the harness can read, so the repeat cannot be bounded" % (started_at,)
    if when >= began:
        return REPEAT_WITHIN_RUN, "previouslySentAt %s is not before this run began (%s): the payment it names was made within this run" % (sent_at, started_at)
    return REPEAT_EARLIER, "a payment of an earlier run: previouslySentAt %s, before this run began (%s); instruction %s is not one this run created" % (sent_at, started_at, previous)


def repeat_facts(warning: Dict[str, Any], asset: str) -> Tuple[str, str, str, Any, Any]:
    """A warning's facts as every sentence about it says them: the payee, the amount in the asset, the reference, previouslySentAt, previousInstructionId."""
    detail = warning.get("detail") if isinstance(warning.get("detail"), dict) else {}
    return (str(detail.get("payee") or "a payee the estate did not name"), asset_amount(detail.get("amountMinor"), asset), str(detail.get("invoiceRef") or "no reference"),
            detail.get("previouslySentAt"), detail.get("previousInstructionId"))


def repeat_words(warning: Dict[str, Any], asset: str) -> str:
    """The estate's warning with its detail, its sentence word for word (§4: quoted whether acknowledged or not)."""
    return "%s: \"%s\" — %s %s under %s, previouslySentAt %s, previousInstructionId %s" % ((warning.get("code"), warning.get("message")) + repeat_facts(warning, asset))


def duplicate_gate_words(payload: Any, asset: str) -> str:
    """
    The duplicate screen as the review answered it, with the review's acknowledgeable list read beside it (§3.1): passed or not, its evidence,
    each warning in the estate's words, and what the review says may be acknowledged.
    """
    gate = duplicate_gate_of(payload)
    if gate is None:
        return "the review carries no %s gate" % DUPLICATE_GATE
    listed = [r for r in ((payload or {}).get("acknowledgeable") or []) if isinstance(r, dict)]
    warnings = repeat_warnings(payload)
    return "%s %s — %s%s; acknowledgeable: %s" % (
        DUPLICATE_GATE, "passed" if gate.get("passed") is True else "not passed", gate.get("evidence") or "no evidence stated",
        "".join("; %s" % repeat_words(w, asset) for w in warnings), ("%d (%s)" % (len(listed), ", ".join(str(r.get("code")) for r in listed))) if listed else "none")


# ---------------------------------------------------------------------------
# HTTP through urllib, with a cookie jar per person, every call recorded.
# ---------------------------------------------------------------------------
class Answer:
    def __init__(self, method: str, path: str, status: int, headers: Dict[str, str], text: str, elapsed_ms: int):
        self.method = method
        self.path = path
        self.status = status
        self.headers = headers
        self.text = text
        self.elapsed_ms = elapsed_ms
        self._json: Any = None
        self._parsed = False

    @property
    def json(self) -> Any:
        if not self._parsed:
            self._parsed = True
            try:
                self._json = json.loads(self.text) if self.text.strip() else None
            except ValueError:
                self._json = None
        return self._json

    @property
    def refusal(self) -> Optional[Dict[str, Any]]:
        body = self.json
        if isinstance(body, dict) and isinstance(body.get("error"), dict):
            return body["error"]
        return None

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300

    def sentence(self) -> str:
        """The estate's own words for what came back: the refusal's code and message, or the status."""
        refusal = self.refusal
        if refusal:
            detail = refusal.get("detail") or {}
            cause = detail.get("cause") if isinstance(detail, dict) else None
            return "%s: %s%s" % (refusal.get("code"), refusal.get("message"), (" (%s)" % cause) if cause else "")
        return "HTTP %d%s" % (self.status, (": " + self.text[:200]) if not self.ok and self.text else "")


class Call:
    """One call, as recorded: who sent what where, what came back, how long it took."""

    def __init__(self, station: str, who: str, method: str, path: str, sent: Any, answer: Answer, at: str,
                 retry_of: Optional["Call"] = None, outside: bool = False):
        self.station = station
        self.who = who
        self.method = method
        self.path = path
        self.sent = sent  # already redacted
        self.status = answer.status
        self.text = answer.text  # redacted at record time
        self.elapsed_ms = answer.elapsed_ms
        self.at = at
        self.retry_of = retry_of
        self.size = len(answer.text.encode("utf-8"))
        # Spec T13: a call to the chain's public RPC or the faucet — not the estate's, so its answer is recorded and measured and
        # never judged as the estate's (the minor-unit law and Rule 13 are the estate's; `path` is the whole URL)
        self.outside = outside

    @property
    def route(self) -> str:
        return "%s %s" % (self.method, self.path)


class _CookieInfo:
    """What http.cookiejar asks of a response: `info().get_all('Set-Cookie', [])`."""

    def __init__(self, headers: Sequence[Tuple[str, str]]):
        self._headers = list(headers)

    def get_all(self, name: str, default: Any = None) -> Any:
        found = [v for k, v in self._headers if k.lower() == name.lower()]
        return found if found else default


class _CookieResponse:
    def __init__(self, headers: Sequence[Tuple[str, str]]):
        self._info = _CookieInfo(headers)

    def info(self) -> _CookieInfo:
        return self._info


Transport = Callable[[urllib.request.Request], Tuple[int, List[Tuple[str, str]], str]]


def urllib_transport(request: urllib.request.Request) -> Tuple[int, List[Tuple[str, str]], str]:
    try:
        with urllib.request.urlopen(request, timeout=HTTP_TIMEOUT_SECONDS) as response:
            return response.status, list(response.headers.items()), response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        text = err.read().decode("utf-8", "replace") if err.fp else ""
        return err.code, list((err.headers or {}).items()), text
    except (urllib.error.URLError, socket.timeout, ConnectionError, OSError, http.client.HTTPException) as err:
        # Spec T22 §4: http.client's own refusals to send a request (InvalidURL and its kin are HTTPException, not OSError) are the
        # transport's failure too, told in its words, so a station that builds a bad request records it and the run goes on
        raise Unreachable("%s %s could not be reached: %s" % (request.get_method(), request.full_url, getattr(err, "reason", err)))


class Person:
    """One person at the estate: a cookie jar of their own, their passkey, their session."""

    def __init__(self, spec: A.Person):
        self.spec = spec
        self.key = spec.key
        self.name = spec.name
        self.email = spec.email
        self.jar = http.cookiejar.CookieJar()
        self.csrf: Optional[str] = None
        self.session: Optional[Dict[str, Any]] = None
        self.passkey: Optional[PK.SoftwarePasskey] = None
        self.key_file: Optional[str] = None  # the file the passkey was loaded from or saved to; a later passkey has a suffixed name (Spec T10)
        self.enrolled_now = False

    @property
    def signed_in(self) -> bool:
        return self.session is not None

    @property
    def credential_id(self) -> Optional[str]:
        return self.session.get("credentialId") if self.session else None

    @property
    def roles(self) -> List[str]:
        return list(self.session.get("roles") or []) if self.session else []

    def adopt(self, session: Dict[str, Any]) -> None:
        self.session = session
        self.csrf = session.get("csrfToken")


class Principal:
    """Whom a press for a wallet names as the wallet's principal (Spec T35): a name for the station's line, and the work email the press sends."""

    def __init__(self, name: str, email: str):
        self.name = name
        self.email = email


# ---------------------------------------------------------------------------
# The runner.
# ---------------------------------------------------------------------------
class Outcome:
    def __init__(self, station: str, outcome: str, line: str):
        self.station = station
        self.outcome = outcome
        self.line = line


class Finding:
    """A finding under a station — the hats' (S10, S11), a station's own (S4, S5, S6, S14), or S7a not provable (Spec T26 §3.2): the probe, what was sent, what came back, the expectation, the result."""

    def __init__(self, station: str, probe: str, sent: Any, came_back: str, expected: str, said: str, route: str = ""):
        self.station = station
        self.probe = probe
        self.sent = sent
        self.came_back = came_back
        self.expected = expected
        self.said = said
        self.route = route


class Runner:
    def __init__(self, base: str = DEFAULT_BASE, store_dir: str = STORE_DIR, invite: Optional[str] = None,
                 fresh: bool = False, start_at: Optional[str] = None, out_dir: str = ".", dry: bool = False,
                 transport: Optional[Transport] = None, say: Callable[[str], None] = print,
                 sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic,
                 openssl: str = PK.OPENSSL, treasury_invite: Optional[str] = None, estate: Optional[Dict[str, str]] = None,
                 admin_env: Optional[str] = None, in_colour: Optional[bool] = None, payee_env: Optional[str] = None,
                 funds_wait: float = FUNDS_WAIT_SECONDS):
        self.base = base.rstrip("/")
        self.funds_wait = float(funds_wait)  # Spec T29 §0a.3: how long S7s-1 waits for the owner's SOL (--funds-wait)
        self.halted: Optional[str] = None    # Spec T29 §0a.4: the sentence S1's pre-flight stopped the whole run with, so every later station is not run by name
        parsed = urllib.parse.urlparse(self.base)
        self.origin = "%s://%s" % (parsed.scheme, parsed.netloc)
        self.store_dir = store_dir
        # Spec T14: the workspace this runner is the founder of — Harness Holdings, or Harness Treasury for the float's own runner (for_treasury)
        self.estate: Dict[str, str] = dict(estate or A.ESTATE)
        self.estate_dir = os.path.join(store_dir, self.estate["client_id"])
        self.treasury_invite = treasury_invite
        self.admin_env_path = admin_env or os.path.join(store_dir, T.ADMIN_ENV_FILE)
        self.admin_env: Optional[Dict[str, str]] = None  # Spec T26 §3.3: the credential, read only when a credit is about to be made, then kept for the run
        self.payee_env_path = payee_env or os.path.join(store_dir, T.PAYEE_ENV_FILE)  # Spec T24: the owner's own wallet, the payee on a real chain
        self.treasury: Optional["Runner"] = None
        self.answer_overrides: Dict[str, Dict[str, Dict[str, Any]]] = {}  # this workspace's own answers over the book's (the Treasury's A1, C11, WA1)
        self.who_suffix = ""  # " (Harness Treasury)" on the Treasury's runner, so Every call tells the two workspaces' founders apart
        self.invite = invite
        self.fresh = fresh
        self.start_at = start_at
        self.out_dir = out_dir
        self.dry = dry
        self.transport = transport or urllib_transport
        self.say = say
        # Spec T19 §3: the one outcome kind said in red is coloured on a terminal only — never in a test's captured lines, never in the report's text
        self.in_colour = in_colour if in_colour is not None else (say is print and hasattr(sys.stdout, "isatty") and sys.stdout.isatty())
        self.sleep = sleep
        self.clock = clock
        self.openssl = openssl
        self.secrets = Secrets()
        for link in (invite, treasury_invite):
            if link:
                try:
                    self.secrets.add(token_of_link(link))
                except HarnessError:
                    pass
        self.people: Dict[str, Person] = {key: Person(spec) for key, spec in A.PEOPLE.items()}
        self.calls: List[Call] = []
        self.outcomes: List[Outcome] = []
        self.findings: List[Finding] = []
        self.evidence: Dict[str, List[Dict[str, Any]]] = {s: [] for s in STATION_IDS}
        self.evidence["resume"] = []
        self.notes: Dict[str, List[str]] = {s: [] for s in STATION_IDS}
        self.facts: Dict[str, Any] = {
            "answers": {"policy": [], "wallet_account": []},  # (questionId, value, prompt, kind) as given
            "readback": {}, "charter": {}, "compile": {}, "interview": {}, "interview_state": {},
            "interview_began": {},  # Spec T27: the state each interview stood in when begin handed it to this run
            "invites_minted": [], "invites_register": None, "seats": None,
            "brought_in_again": [], "seat_regrant": None,  # Spec T10: who was brought in again, and Ada's seat before and after
            "payees": [], "payees_register": None, "sets": {}, "sets_register": None,
            "journey": {}, "readiness": None, "workspace": None, "wallets": None, "charter_standing": None,
            "served_twice": {"policy": [], "wallet_account": []},
            # Spec T13: the funding wallet as GET /v1/workspace answers it, the press, the gas balance read from the chain, and the
            # faucet's one answer per run
            "funding_wallet": None, "funding_wallet_absence": None, "funding_press": None, "gas_balance": None, "faucet": None,
            # Spec T15: the roster changes as GET /v1/roster/changes last answered them, the signing pass's record per change, and each seat S4 moved
            "roster_changes": None, "roster_signing": [], "seats_moved": [],
            # Spec T14: the Treasury as S7 brought it in, the money before and after, S7a, the gas credits, and the USDC contract the estate names
            "treasury": None, "money": {}, "s7a": None, "gas_credits": [], "usdc_token": None,
            # Spec T18: how each listed payee was resolved by (name, chain) before its payment, in words
            "payee_resolution": {},
            # Spec T24: the owner's wallet as payee.env names it (read once; the problem in words where the file is absent or malformed), and
            # what S7 found of the one-off destination in the runs register before paying it
            "owner_payee": None, "owner_payee_problem": None, "owner_payee_read": False, "one_off": None,
            # Spec T28: every duplicate warning judged against the bound; the instructions this run created (id → the payment's key and run); each
            # instruction's run as the runs registers this run read name it; and the note written for each warning the founder confirmed, by its instruction
            "repeats": [], "instructions_created": {}, "runs_seen": {}, "repeats_confirmed": {},
            # Spec T19: the writes that wait — the ceremonies as GET /v1/onboarding/ceremonies last answered them, what the pre-S5 finish
            # did, and S14's own record (the interview, the 202, the reads, the signatures, the finish, the trail rows)
            "ceremonies": None, "finished_before_s5": [], "awaiting": None,
            # Spec T31: every charter change S3 met (Spec AER360-118) — an earlier run's finished first, and this run's own — with its presses and the count
            # read; the charter changes as GET /v1/charter-changes last answered them; and each passkey counter adopted from the estate's word (§1.5)
            "charter_changes": [], "charter_changes_read": None, "counters_adopted": [],
            # Spec T29: the Solana road — S1's pre-flight (the readiness, the plan's signing group, the account's allowed chains), the two wallets S5s
            # pressed for or took on, the payee S6s made of the second and its USDC signal, S7s-1's payment and the allowance it read, S7s-3's reading,
            # and why the stations after S5s were skipped, where they were
            "solana": {"preflight": {}, "wallets": [], "payee": None, "usdc_signal": None, "payment": None, "estate_limit": None, "skipped": None,  # Spec T35: the estate's limit for one transaction, where the allowance was
                       "holdings": None, "closed": False},
            # Spec T32: the Bitcoin holding — whether this run's compiled charter names bitcoin (S3b); the estate's standing as GET /v1/aer360/bitcoin
            # answered it (read at S5b-1, or by the first later station of a run resumed past it): what kind of answer it was, held, open, the row of
            # the estate's realm, each wallet with its address or the sentence for its absence; the readings S5b-2 took; and why the Bitcoin stations
            # after one of them were skipped, where they were, and at which station the estate said so
            "bitcoin": {"charter_named": None, "read": False, "kind": None, "held": None, "open": None, "network": None, "wallets": [], "said": None,
                        "readings": [], "skipped": None, "skipped_at": None},
            # Spec T35: the limit for a named person as this run's wallet-account charter was written with it (S5: written, the entries answered,
            # the account's name); the Holdings read (S7h); the Actions page as it was held to the trail (S7t-1); the Completed list (S7t-2); and
            # the ids of the requests this run's people signed — payee addresses, runs and charter changes — for S7t-2 to find
            "person_limit": None, "holdings": None, "actions": None, "completed": None,
            "signed_requests": {"payee_address": [], "run": [], "charter_change": []},
        }
        self.started_at = now_iso()
        self.last_run_report: Optional[Dict[str, Any]] = None
        self._last_run_looked_for = False
        # The run's own mark, in every idempotency key it sends: the clock to the second and four
        # random hex digits, so two runs a second apart never share a key.
        self.run_stamp = "%s-%s" % (_dt.datetime.now().strftime("%Y%m%d-%H%M%S"), secrets.token_hex(2))

    # -- the store ----------------------------------------------------------------
    def key_path(self, person: Person) -> str:
        """The person's first passkey's file; a passkey they are brought in again with is stored beside it, suffixed (Spec T10)."""
        return os.path.join(self.estate_dir, "%s.json" % person.key)

    def stored_key_paths(self, person: Person) -> List[str]:
        """Every passkey stored for the person at this estate, oldest first: <key>.json, then <key>-2-<date>.json, and so on."""
        return PK.stored_key_paths(self.key_path(person))

    def next_key_path(self, person: Person) -> str:
        """Where a passkey the person is brought in again with is stored: beside the old one, suffixed with its ordinal and the date, never over it."""
        return PK.next_key_path(self.key_path(person), _dt.datetime.now().strftime("%Y-%m-%d"))

    def load_passkeys(self) -> None:
        """Each person signs in with the newest passkey stored for them at this base; an older one is kept and never used to sign (Spec T10)."""
        for person in self.people.values():
            for path in reversed(self.stored_key_paths(person)):
                stored = PK.SoftwarePasskey.load(path, self.openssl)
                if stored is None:
                    continue
                if stored.base and stored.base != self.base:
                    self.say("Note: the passkey stored for %s at %s was enrolled at %s, not %s; it is left alone and not used." % (
                        person.name, path, stored.base, self.base))
                    continue
                person.passkey = stored
                person.key_file = path
                break

    def archive_store(self) -> Optional[str]:
        """--fresh: the estate's key folder is set aside, never deleted, so a second estate is a deliberate act."""
        if not os.path.isdir(self.estate_dir):
            return None
        archived = "%s.%s" % (self.estate_dir, _dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
        shutil.move(self.estate_dir, archived)
        return archived

    def save_passkey(self, person: Person) -> None:
        if person.passkey is None or self.dry:
            return
        person.passkey.base = self.base
        person.passkey.display_name = person.passkey.display_name or person.name
        person.passkey.created_at = person.passkey.created_at or now_iso()
        path = person.key_file or self.key_path(person)  # the file this passkey came from, or its own suffixed name (Spec T10); never another key's
        person.passkey.save(path)
        person.key_file = path

    # -- the wire -----------------------------------------------------------------
    def request(self, person: Optional[Person], method: str, path: str, body: Any = None, station: str = "",
                csrf: bool = True, headers: Optional[Dict[str, str]] = None, who: Optional[str] = None, retry: bool = True) -> Answer:
        """
        One call as the browser would make it: the person's cookie jar, JSON in and out, the session's
        x-csrf-token on every state-changing request (guards.ts). A 5xx is retried once after two seconds
        and both answers are kept (S12) — except where `retry` is False: a press carrying a passkey assertion
        (Spec T13, the funding wallet) cannot be sent twice, so its 5xx is reported as the estate said it.
        Everything is recorded, redacted.
        """
        url = self.base + path
        sent_headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
        data: Optional[bytes] = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            sent_headers["Content-Type"] = "application/json"
        if person is not None and csrf and method != "GET" and person.csrf:
            sent_headers[CSRF_HEADER] = person.csrf
        sent_headers.update(headers or {})
        answer = self._send(person, method, url, data, sent_headers, path)
        who_said = who or ((person.name + self.who_suffix) if person else "nobody (no session)")
        call = self.record(station, who_said, method, path, body, answer)
        if retry and 500 <= answer.status < 600:
            self.say("  (%s %s answered %d; retrying once after %d seconds, both answers kept)" % (method, path, answer.status, int(RETRY_AFTER_5XX_SECONDS)))
            self.sleep(RETRY_AFTER_5XX_SECONDS)
            second = self._send(person, method, url, data, sent_headers, path)
            self.record(station, who_said, method, path, body, second, retry_of=call)
            return second
        return answer

    def _send(self, person: Optional[Person], method: str, url: str, data: Optional[bytes],
              headers: Dict[str, str], path: str) -> Answer:
        request = urllib.request.Request(url, data=data, method=method, headers=headers)
        if person is not None:
            person.jar.add_cookie_header(request)
        started = self.clock()
        status, answer_headers, text = self.transport(request)
        elapsed = int((self.clock() - started) * 1000)
        if person is not None:
            person.jar.extract_cookies(_CookieResponse(answer_headers), request)
            for name, value in answer_headers:
                if name.lower() == "set-cookie":
                    self.secrets.add(value.split(";", 1)[0].split("=", 1)[-1])
        return Answer(method, path, status, {k: v for k, v in answer_headers}, text, elapsed)

    def request_outside(self, who: str, method: str, url: str, body: Any, station: str, headers: Optional[Dict[str, str]] = None) -> Answer:
        """
        Spec T13: one call to a road that is not the estate's — the chain's public RPC, the faucet — made as the faucet page
        makes it: JSON in and out, no cookie, no CSRF token, and never retried (the faucet is asked once per run). A road that
        cannot be reached is recorded as a fault, status 0 and the fault's words, and never raised: the estate is not the one
        that failed, so no station is judged on it. Spec T14: the platform's admin credit road takes its bearer in `headers`, which
        are never recorded.
        """
        sent_headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
        data: Optional[bytes] = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            sent_headers["Content-Type"] = "application/json"
        sent_headers.update(headers or {})
        request = urllib.request.Request(url, data=data, method=method, headers=sent_headers)
        started = self.clock()
        try:
            status, answer_headers, text = self.transport(request)
        except Unreachable as err:
            status, answer_headers, text = 0, [], str(err)
        answer = Answer(method, url, status, {k: v for k, v in answer_headers}, text, int((self.clock() - started) * 1000))
        self.record(station, who, method, url, body, answer, outside=True)
        return answer

    def record(self, station: str, who: str, method: str, path: str, body: Any, answer: Answer,
               retry_of: Optional[Call] = None, outside: bool = False) -> Call:
        parsed = answer.json
        if isinstance(parsed, dict):
            for key in ("csrfToken", "token"):
                if isinstance(parsed.get(key), str):
                    self.secrets.add(parsed[key])
            if isinstance(parsed.get("url"), str) and "#" in parsed["url"]:
                self.secrets.add(parsed["url"].split("#", 1)[1])
        redacted_text = self.secrets.redact_text(answer.text) if parsed is None else json.dumps(self.secrets.redact(parsed), ensure_ascii=False)
        redacted_answer = Answer(method, path, answer.status, answer.headers, redacted_text, answer.elapsed_ms)
        call = Call(station, who, method, path, self.secrets.redact(body), redacted_answer, now_iso(), retry_of, outside)
        self.calls.append(call)
        return call

    def step(self, station: str, call_answer: Answer, expected: str, result: str, sent: Any = None, who: str = "") -> None:
        """One evidence entry for the report: the route, what was sent, what came back verbatim, the expectation, the result."""
        self.evidence.setdefault(station, []).append({
            "route": "%s %s" % (call_answer.method, call_answer.path),
            "who": who,
            "sent": self.secrets.redact(sent) if sent is not None else None,
            "status": call_answer.status,
            "came_back": self.secrets.redact_text(call_answer.text) if call_answer.json is None else json.dumps(self.secrets.redact(call_answer.json), ensure_ascii=False, indent=2),
            "expected": expected,
            "result": result,
            "elapsed_ms": call_answer.elapsed_ms,
        })

    def note(self, station: str, text: str) -> None:
        self.notes.setdefault(station, []).append(text)
        self.say("  %s note: %s" % (station, text))

    def finding(self, station: str, probe: str, sent: Any, answer: Optional[Answer], expected: str, said: str, fails: bool = True) -> Finding:
        """One finding for the report, said on the terminal as a fail of its station — or, where `fails` is False (S7a not provable, Spec T26 §3.2), as a finding that fails nothing."""
        came_back = ""
        route = ""
        if answer is not None:
            route = "%s %s" % (answer.method, answer.path)
            came_back = "HTTP %d — %s" % (answer.status, self.secrets.redact_text(answer.text) if answer.json is None
                                            else json.dumps(self.secrets.redact(answer.json), ensure_ascii=False))
        finding = Finding(station, probe, self.secrets.redact(sent), came_back, expected, said, route)
        self.findings.append(finding)
        self.say("%s — %s — %s: %s" % (station, FAIL, probe, said) if fails else "  %s finding: %s: %s" % (station, probe, said))
        return finding

    # -- the ceremonies -------------------------------------------------------------
    def enrol_by_invite(self, person: Person, link: str, station: str) -> Answer:
        """The invitation road: options, a new software passkey, verify. Ends in a session (auth.ts)."""
        token = token_of_link(link)
        self.secrets.add(token)
        opened = self.request(person, "POST", "/v1/auth/invite/options", {"token": token, "issuedAtMs": now_ms(), "response": {}}, station, csrf=False)
        self.step(station, opened, "200 with options (rp.id, challenge, user.id) and the invitee's displayName",
                  "answered" if opened.ok else opened.sentence(), {"token": token, "issuedAtMs": "<now>", "response": {}}, person.name)
        if not opened.ok or not isinstance(opened.json, dict) or "options" not in opened.json:
            raise StationStop("POST /v1/auth/invite/options answered %s" % opened.sentence())
        options = opened.json["options"]
        issued_at = opened.json.get("issuedAtMs")
        passkey = PK.SoftwarePasskey.create_for(options, self.origin, self.openssl)
        registration = passkey.registration(options, self.origin)
        try:
            PK.verify_registration(registration, str(options.get("challenge")), self.origin, passkey.rp_id)
        except PK.PasskeyRefused as err:
            raise HarnessError("the harness's own registration failed its own check before it was sent: %s" % err)
        body = {"token": token, "issuedAtMs": issued_at, "response": registration}
        verified = self.request(person, "POST", "/v1/auth/invite/verify", body, station, csrf=False)
        self.step(station, verified, "200 with a session (workspace, credentialId, roles, csrfToken) and the cookie %s" % SESSION_COOKIE,
                  "enrolled and signed in" if verified.ok else verified.sentence(), body, person.name)
        if verified.ok and isinstance(verified.json, dict):
            person.adopt(verified.json)
            passkey.aap_credential_id = verified.json.get("credentialId")
            passkey.display_name = verified.json.get("displayName") or person.name
            person.passkey = passkey
            person.enrolled_now = True
            self.save_passkey(person)
        return verified

    def sign_in(self, person: Person, station: str, replay_of: Optional[Dict[str, Any]] = None,
                rp_id: Optional[str] = None) -> Tuple[Answer, Dict[str, Any]]:
        """
        Sign in with the stored passkey (auth.ts login/options, login/verify). `replay_of` reuses an
        earlier options bundle to prove the replay refusal; `rp_id` signs for another relying party on purpose.
        Returns the verify answer and the options bundle used.
        """
        if person.passkey is None:
            raise StationStop("no passkey is stored for %s at %s" % (person.name, self.key_path(person)))
        if replay_of is None:
            opened = self.request(person, "POST", "/v1/auth/login/options", {}, station, csrf=False)
            self.step(station, opened, "200 with options (challenge, rpId), issuedAtMs and a nonce",
                      "answered" if opened.ok else opened.sentence(), {}, person.name)
            if not opened.ok or not isinstance(opened.json, dict) or "options" not in opened.json:
                raise StationStop("POST /v1/auth/login/options answered %s" % opened.sentence())
            bundle = opened.json
        else:
            bundle = replay_of
        options = bundle["options"]
        assertion = person.passkey.assertion(str(options.get("challenge")), rp_id=rp_id or options.get("rpId") or person.passkey.rp_id,
                                             origin=self.origin)
        self.save_passkey(person)
        body = {"nonce": bundle.get("nonce"), "issuedAtMs": bundle.get("issuedAtMs"), "response": assertion}
        verified = self.request(person, "POST", "/v1/auth/login/verify", body, station, csrf=False)
        if verified.ok and isinstance(verified.json, dict) and replay_of is None and rp_id is None:
            person.adopt(verified.json)
        return verified, bundle

    def assertion_for(self, person: Person, challenge: str, station: str) -> Dict[str, Any]:
        if person.passkey is None:
            raise StationStop("%s holds no passkey to sign with" % person.name)
        assertion = person.passkey.assertion(challenge, origin=self.origin)
        self.save_passkey(person)
        return assertion

    # -- running -----------------------------------------------------------------
    def run(self) -> List[Outcome]:
        self.load_passkeys()
        if self.fresh:
            if not self.invite:
                raise HarnessError("--fresh refuses to run without a new --invite <link>: a second estate is a deliberate act")
            archived = self.archive_store()
            if archived:
                self.say("--fresh: the stored passkeys were set aside at %s" % archived)
            for person in self.people.values():
                person.passkey = None
                person.key_file = None
        start_index = 0
        if self.start_at:
            if self.start_at not in STATION_IDS:
                raise HarnessError("no station called %s; the stations are %s" % (self.start_at, ", ".join(STATION_IDS)))
            start_index = STATION_IDS.index(self.start_at)
            self.resume()
        for index, (station, title) in enumerate(STATIONS):
            if index < start_index:
                outcome = Outcome(station, SKIPPED, "%s: resumed at %s" % (title, self.start_at))
            elif self.halted:
                # Spec T29 §0a.4: the pre-flight refused to run at all — a workspace off the production signing group — and every later station says so by name
                outcome = Outcome(station, NOT_RUN, "%s: not run — the run stopped at S1: %s" % (title.lower(), self.halted))
            else:
                outcome = self.run_station(station, title)
            self.outcomes.append(outcome)
            self.say(self.line(outcome))
        return self.outcomes

    def line(self, outcome: Outcome) -> str:
        kind = outcome.outcome
        if kind == FAILED_PREREQUISITE and self.in_colour:
            kind = RED + kind + RESET  # Spec T19 §3: said in red, on a terminal
        return "%s — %s — %s" % (outcome.station, kind, outcome.line)

    def resume(self) -> None:
        """--from: sign in everybody who has a stored passkey, so the later stations have their sessions."""
        for key in (A.FOUNDER,) + A.AUTHORS_INVITED + (A.VIEWER_INVITED,):
            person = self.people[key]
            if person.passkey is None:
                self.say("resume — %s has no stored passkey; stations needing %s say so" % (person.name, person.name))
                continue
            try:
                verified, _ = self.sign_in(person, "resume")
            except (StationStop, HarnessError) as err:
                self.say("resume — %s could not sign in: %s" % (person.name, err))
                continue
            self.step("resume", verified, "a session for %s" % person.name, "signed in" if verified.ok else verified.sentence(), None, person.name)
            self.say("resume — %s %s" % (person.name, "signed in with the stored passkey" if verified.ok else "refused: %s" % verified.sentence()))

    def run_station(self, station: str, title: str) -> Outcome:
        method = getattr(self, "station_%s" % station.lower().replace("-", "_"))  # S7s-1 → station_s7s_1 (Spec T29)
        try:
            return method()
        except StationStop as err:
            # Spec T19 §3: a stop that names a missing prerequisite is its own kind, red; a stop on the estate's refusal is the estate failing
            return Outcome(station, FAILED_PREREQUISITE if err.prerequisite else FAIL, "%s: %s" % (title.lower(), err))
        except Unreachable as err:
            return Outcome(station, FAIL, "%s: the estate could not be reached, so nothing was judged: %s" % (title.lower(), err))
        except HarnessError as err:
            return Outcome(station, FAIL, "%s: the harness could not complete this station: %s" % (title.lower(), err))
        except (A.UnknownQuestion, A.AnswerDoesNotFit) as err:
            return Outcome(station, FAIL, "%s: %s" % (title.lower(), err))

    def founder(self) -> Person:
        person = self.people[A.FOUNDER]
        if not person.signed_in:
            raise StationStop("the founder has no session (S1 did not end in one)", prerequisite=NO_FOUNDER_SESSION)
        return person

    def outcome_of(self, station: str) -> Optional[Outcome]:
        return next((o for o in self.outcomes if o.station == station), None)

    # -- S1 Enrol ---------------------------------------------------------------------
    def station_s1(self) -> Outcome:
        person = self.people[A.FOUNDER]
        how = ""
        if person.passkey is not None:
            verified, _ = self.sign_in(person, "S1")
            self.step("S1", verified, "200 with a session in the workspace %s" % self.estate["company"],
                      "signed in" if verified.ok else verified.sentence(), {"nonce": "<nonce>", "issuedAtMs": "<issuedAtMs>", "response": "<assertion>"}, person.name)
            if not verified.ok:
                if self.invite:
                    self.say("  S1: the stored passkey was refused (%s); enrolling with --invite instead" % verified.sentence())
                    person.passkey = None
                    verified = self.enrol_by_invite(person, self.invite, "S1")
                    how = "enrolled by invitation after the stored passkey was refused"
                else:
                    raise StationStop("POST /v1/auth/login/verify answered %s" % verified.sentence())
            else:
                how = "signed in with the stored passkey"
                if self.invite:
                    self.note("S1", "a passkey was already stored for %s, so the --invite link was not spent" % person.name)
        elif self.invite:
            verified = self.enrol_by_invite(person, self.invite, "S1")
            how = "enrolled by invitation"
        else:
            raise StationStop("no passkey is stored for %s at %s and no --invite <link> was given; the first run needs the invitation link" % (
                person.name, self.key_path(person)), prerequisite=FOUNDER_NOT_ENROLLED)
        if not verified.ok or person.session is None:
            raise StationStop("POST /v1/auth/invite/verify answered %s" % verified.sentence())
        workspace = person.session.get("workspace") or {}
        name = str(workspace.get("name") or "")
        self.facts["workspace"] = workspace
        if name.strip().lower() != self.estate["company"].lower():
            raise StationStop("%s; the session names the workspace %r, not %r" % (how, name, self.estate["company"]))
        # Spec T29 §0a.4: the pre-flight — the estate's standing, the signing group the platform holds for the account, the account's allowed chains
        preflight = self.preflight("S1", person, workspace)
        # Spec T35: the state is said by its name as a person reads it (limited mode, production mode), the stored value of the realm named as the stored
        # value beside it (the estate's Spec AER360-PLAIN-2, item 1), and the estate's own limit for one transaction where its row carries one
        return Outcome("S1", PASS, "%s as %s; session in %s, in %s; %s; roles %s, credential %s; %s" % (
            how, person.name, name, A.realm_words(workspace.get("realm")), self.estate_limit()[1], ", ".join(person.roles) or "none", last4(person.credential_id), preflight))

    # -- S1's pre-flight (Spec T29 §0a.4): the estate's standing, the signing group, the account's allowed chains ----------------------
    def preflight(self, station: str, founder: Person, workspace: Dict[str, Any]) -> str:
        """
        Spec T29 §0a.4, a new line in S1. The workspace's readiness is read for the estate's standing (transactable and its reason, and the platform
        account the workspace stands on); the signing group the platform holds for that account is read live through the estate (GET /v1/aer360/plan,
        signingGroup.assigned), and a workspace standing anywhere but on group-100 stops the run at S1 — every later station is not run, by name —
        because the journal of 29 October 2026 shows a Harness Holdings row standing on group-3. The account's allowed chains are read by
        `read_allowed_chains`, and where no entry in force names solana the Solana stations stop by name at S5s. A platform that could not be asked is
        said, never guessed, and the run goes on.
        """
        facts = self.facts["solana"]["preflight"]
        readiness = self.request(founder, "GET", T.READINESS_ROUTE, None, station)
        self.step(station, readiness, "the estate's standing — transactable, reason, the workspace and the platform account it stands on (Spec T29 §0a.4, the pre-flight)",
                  "answered" if readiness.ok else readiness.sentence(), None, founder.name)
        view = readiness.json if readiness.ok and isinstance(readiness.json, dict) else {}
        ws = view.get("workspace") if isinstance(view.get("workspace"), dict) else workspace
        account_id = ws.get("aapAccountId") or workspace.get("aapAccountId")
        facts.update({"transactable": view.get("transactable"), "reason": view.get("reason"), "workspace_id": ws.get("id") or workspace.get("id"),
                      "workspace_name": ws.get("name") or workspace.get("name"), "account_id": account_id})
        words = [("readiness: transactable %s, reason %s" % (view.get("transactable"), view.get("reason"))) if readiness.ok else "readiness: not read (%s)" % readiness.sentence()]
        plan = self.request(founder, "GET", T.PLAN_ROUTE, None, station)
        self.step(station, plan, "the signing group the platform holds for this estate's account, read live through the estate: signingGroup.assigned [%r] and nothing else; "
                  "any other group stops the run at S1 (Spec T29 §0a.4)" % T.PRODUCTION_SIGNING_GROUP, "answered" if plan.ok else plan.sentence(), None, founder.name)
        group = plan.json.get("signingGroup") if plan.ok and isinstance(plan.json, dict) and isinstance(plan.json.get("signingGroup"), dict) else None
        if group is None:
            absence = plan.json.get("absence") if plan.ok and isinstance(plan.json, dict) else plan.sentence()
            facts["signing_group"] = None
            words.append("the signing group could not be read from the platform (%s), so it is not judged" % absence)
        else:
            assigned = [str(g) for g in (group.get("assigned") or [])]
            facts["signing_group"] = assigned
            if assigned != [T.PRODUCTION_SIGNING_GROUP]:
                sentence = T.WRONG_SIGNING_GROUP_SENTENCE % (facts["workspace_name"], group.get("accountId") or account_id, ", ".join(assigned) or "no group", T.PRODUCTION_SIGNING_GROUP)
                self.halted = sentence
                raise StationStop(sentence, prerequisite=WRONG_SIGNING_GROUP)
            words.append("the account %s stands on %s (%s)" % (group.get("accountId") or account_id, T.PRODUCTION_SIGNING_GROUP, group.get("sentence")))
        words.append(self.read_allowed_chains(station, account_id))
        return "; ".join(words)

    def workspace_id(self) -> Optional[str]:
        """
        The workspace's own id, from what this run has read: the readiness the pre-flight read (Spec T29 §0a.4), else the workspace view — GET /v1/workspace
        answers {workspace: {id, …}, sourceAccount, fundingWallet, …} and S1 keeps the session's inner shape, so both are read — else the founder's session.
        """
        preflight = self.facts.get("solana", {}).get("preflight") if isinstance(self.facts.get("solana"), dict) else None
        if isinstance(preflight, dict) and preflight.get("workspace_id"):
            return str(preflight["workspace_id"])
        view = self.facts.get("workspace")
        if isinstance(view, dict):
            inner = view.get("workspace") if isinstance(view.get("workspace"), dict) else view
            if inner.get("id"):
                return str(inner["id"])
        founder = self.people.get(A.FOUNDER)
        session = getattr(founder, "session", None)
        workspace = session.get("workspace") if isinstance(session, dict) else None
        return str(workspace["id"]) if isinstance(workspace, dict) and workspace.get("id") else None

    def workspace_views(self) -> List[Dict[str, Any]]:
        """
        The workspace as this run has read it, newest first, each in its inner shape: the view a station kept (GET /v1/workspace answers
        {workspace: {…}, …}; S1 keeps the session's own), then every session's own workspace, the founder's first. No call of its own.
        """
        views: List[Any] = [self.facts.get("workspace")]
        for key in (A.FOUNDER,) + tuple(k for k in self.people if k != A.FOUNDER):
            session = self.people[key].session
            views.append(session.get("workspace") if isinstance(session, dict) else None)
        out: List[Dict[str, Any]] = []
        for view in views:
            if isinstance(view, dict):
                out.append(view.get("workspace") if isinstance(view.get("workspace"), dict) else view)
        return out

    def estate_limit(self) -> Tuple[Optional[int], str]:
        """
        Spec T35 (the estate's Spec AER360-ONE-1b and Spec AER360-PLAIN-2): THE ESTATE'S OWN LIMIT FOR ONE TRANSACTION, in US cents, as its own row
        carries it and the workspace states it to every session (wire.ts WorkspaceView, perTransactionLimitUsdCents: a decimal string, null where
        the row carries none and for an estate in production mode) — and the words for it. Two dollars unless AEREDIUM set another figure; no
        figure of it is written in the estate's code, and none is written here: where the workspace states none, the answer is None and says so,
        and nothing downstream is judged against a figure nobody read. No call of its own: it reads what this run already holds.
        """
        for view in self.workspace_views():
            if A.ESTATE_LIMIT_FIELD not in view:
                continue
            raw = view.get(A.ESTATE_LIMIT_FIELD)
            if raw is None:
                return None, "the workspace states no limit for one transaction (%s null: an estate in production mode, or a row that carries none)" % A.ESTATE_LIMIT_FIELD
            text = str(raw)
            if INTEGER_TEXT.match(text) and int(text) > 0:
                return int(text), "the estate's limit for one transaction is %s (%s %s, from its own row)" % (A.usd_cents_said(int(text)), A.ESTATE_LIMIT_FIELD, text)
            return None, "the workspace states a limit for one transaction the harness cannot read (%s %s)" % (A.ESTATE_LIMIT_FIELD, json.dumps(raw))
        return None, "the workspace states no %s, so the estate's limit for one transaction was not read (a server before the estate's Spec AER360-PLAIN-2)" % A.ESTATE_LIMIT_FIELD

    def read_allowed_chains(self, station: str, account_id: Any) -> str:
        """
        The account's allowed chains (Spec T29 §0a.4). The estate's readiness reports none, and no estate route lists an account's entries to a founder's
        session (routes/workspace.ts at d369926 answers transactable, reason and the workspace), so they are read where the platform reports them: the
        entries in force on the platform's read road, under the admin credential the owner files in ~/.aer360-harness/admin.env — the road the browser
        leg's R3 reads, read-only, for this estate's own account and no other. Where no entry in force names solana, the Solana stations stop by name at
        S5s (the cluster's party 0 would refuse every Solana payment with "denied" and no rule named, §0a.5); where the credential is not filed, that is
        said and the cluster's refusal, if the chain is denied, is recorded at S7s-1. Nothing is written anywhere by this read.
        """
        facts = self.facts["solana"]["preflight"]
        facts["allowed_chains"] = None
        if not os.path.isfile(self.admin_env_path):
            return ("the account's allowed chains: not read — the estate's readiness reports none, no estate route lists an account's entries to a founder's session, "
                    "and %s is not filed, so the platform's read road was not asked; the cluster's refusal, where the chain is denied, is recorded at S7s-1 (Spec T29 §0a.4, §0a.5)" % self.admin_env_path)
        admin = self.read_admin_env(station)
        if admin is None:
            return "the account's allowed chains: not read — the admin credential at %s could not be read" % self.admin_env_path
        if not account_id:
            return "the account's allowed chains: not read — the session names no platform account (workspace.aapAccountId)"
        answer = self.request_outside("the harness, at the platform's read road", "GET", admin["base"] + T.ADMIN_POLICIES_ROUTE % account_id, None, station,
                                      headers={"Authorization": "Bearer %s" % admin["key"]})
        body = answer.json
        self.step(station, answer, "the account's policy entries on the platform's read road (read-only, this estate's account): each entry's access_type, active, superseded_by and allowed_chains",
                  "answered" if answer.ok else self.outside_sentence(answer), None, "the harness, at the platform's read road")
        if not answer.ok or body is None:
            return "the account's allowed chains: not read — the platform's read road answered %s" % self.outside_sentence(answer)
        entries = body if isinstance(body, list) else [e for e in ((body.get("policy_entries") or body.get("policies") or body.get("entries") or []) if isinstance(body, dict) else []) if isinstance(e, dict)]
        in_force = [e for e in entries if isinstance(e, dict) and "sign" in str(e.get("access_type") or e.get("accessType") or "") and e.get("active", True) is not False
                    and not str(e.get("superseded_by") or e.get("supersededBy") or "")]
        chains = sorted({str(c).lower() for e in in_force for c in (e.get("allowed_chains") or e.get("allowedChains") or []) if c})
        facts["allowed_chains"] = chains
        facts["entries_in_force"] = [str(e.get("name")) for e in in_force]
        if T.SOLANA_CHAIN not in chains:
            facts["solana_denied"] = T.SOLANA_NOT_ALLOWED_SENTENCE % (", ".join(chains) or "no chain at all")
            return "the account's allowed chains: %s on %s — solana is not among them, so the Solana stations stop by name at S5s (Spec T29 §0a.4)" % (
                ", ".join(chains) or "none", ", ".join(facts["entries_in_force"]) or "no entry in force")
        return "the account's allowed chains: %s on %s — solana among them" % (", ".join(chains), ", ".join(facts["entries_in_force"]) or "no entry in force")

    # -- S2 Journey ------------------------------------------------------------------
    def read_journey(self, station: str, who: Person) -> Dict[str, Any]:
        answer = self.request(who, "GET", "/v1/journey", None, station)
        view = answer.json if isinstance(answer.json, dict) else {}
        current = view.get("currentStage")
        current_id = next((s.get("id") for s in view.get("stages") or [] if s.get("current")), None)
        self.step(station, answer, "the road: currentStage, stageCount %d, the current stage's id" % JOURNEY_STAGE_COUNT,
                  ("stage %s of %s, %s" % (current, view.get("stageCount"), current_id)) if answer.ok else answer.sentence(), None, who.name)
        if not answer.ok:
            raise StationStop("GET /v1/journey answered %s" % answer.sentence())
        self.facts["journey"][station] = view
        return view

    def station_s2(self) -> Outcome:
        founder = self.founder()
        view = self.read_journey("S2", founder)
        current = view.get("currentStage")
        current_id = next((s.get("id") for s in view.get("stages") or [] if s.get("current")), None)
        if view.get("stageCount") != JOURNEY_STAGE_COUNT:
            return Outcome("S2", FAIL, "journey: stageCount %r, not %d as journey.ts numbers the road" % (view.get("stageCount"), JOURNEY_STAGE_COUNT))
        if current == 1 and current_id == "policy_interview":
            return Outcome("S2", PASS, "journey: stage 1 of %d, policy_interview; road %s, landing %s" % (JOURNEY_STAGE_COUNT, view.get("road"), view.get("landingRoute")))
        return Outcome("S2", PASS, "journey: stage %s of %s, %s — this estate has walked before; the interviews that follow amend its charter (road %s)" % (
            current, view.get("stageCount"), current_id, view.get("road")))

    # -- the interview walk (S3 and S5) --------------------------------------------------
    def walk_interview(self, station: str, interview_type: str, who: Person) -> Tuple[str, Dict[str, Any], int]:
        """Start (or resume) the interview and answer every question the estate serves, from the book."""
        started = self.request(who, "POST", "/v1/onboarding/interviews", {"interviewType": interview_type}, station)
        self.step(station, started, "200 with the interview id and its first page",
                  "answered" if started.ok else started.sentence(), {"interviewType": interview_type}, who.name)
        if not started.ok or not isinstance(started.json, dict):
            raise StationStop("POST /v1/onboarding/interviews answered %s" % started.sentence())
        interview_id = str((started.json.get("interview") or {}).get("id") or (started.json.get("page") or {}).get("interviewId"))
        self.facts["interview"][interview_type] = interview_id
        page = started.json.get("page") or {}
        self.facts["interview_began"][interview_type] = (started.json.get("interview") or {}).get("state") or page.get("state")
        answered = 0
        served: List[str] = []
        for _ in range(200):
            state = page.get("state")
            if page.get("contradiction"):
                contradiction = page["contradiction"]
                raise StationStop("the estate served a contradiction page on %s: %s" % (
                    (page.get("question") or {}).get("questionId"), contradiction.get("message")))
            question = page.get("question")
            if question is None or state not in ("in_progress", "at_read_back"):
                break
            qid = str(question.get("questionId"))
            if qid in served:
                self.facts["served_twice"][interview_type].append(qid)
            served.append(qid)
            if interview_type == "policy" and qid == NETWORKS_QUESTION_ID:
                self.require_the_network_offered(station, interview_type, interview_id, question)  # Spec T18 §4, before anything is amended
            try:
                value = A.answer_for(interview_type, question)
            except A.UnknownQuestion as err:
                # Spec T11: reported as before, with the version pair in the sentence — the book's, and what can be said of the estate's.
                raise StationStop("%s — %s; %s, and it served a question the book does not know, so its catalog is later than %d or is "
                                  "not the one the book read (%s)" % (err, self.book_version_words(), ESTATE_STATES_NO_CATALOG_VERSION,
                                                                        A.CATALOG_VERSION_ANSWERED, A.CATALOG_SOURCE))
            value = self.override_answer(interview_type, qid, value)
            if interview_type == "policy" and qid == A.PRINCIPAL_QUESTION_ID:
                # Spec T35: the principals' chapter is answered from the rows the page served, which only the estate knows — said, row by row
                self.note(station, self.principal_chapter_words(value))
            body = {"questionId": qid, "value": value}
            answer = self.request(who, "POST", "/v1/onboarding/interviews/%s/answers" % interview_id, body, station)
            self.step(station, answer, "200 with the next page (%s: %s)" % (qid, question.get("kind")),
                      "answered" if answer.ok else answer.sentence(), body, who.name)
            if not answer.ok or not isinstance(answer.json, dict):
                raise StationStop("POST /v1/onboarding/interviews/%s/answers for %s answered %s" % (interview_id, qid, answer.sentence()))
            self.facts["answers"][interview_type].append((qid, value, str(question.get("prompt", "")), str(question.get("kind", ""))))
            answered += 1
            page = answer.json
        self.facts["interview_state"][interview_type] = page.get("state")
        return interview_id, page, answered

    def require_the_network_offered(self, station: str, interview_type: str, interview_id: str, question: Dict[str, Any]) -> None:
        """
        Spec T18 §4: S3 first reads the served C9 options. The book answers C9 with T.C9_NETWORK_CHOICE, which AER 360 Spec 106 added to the
        catalog's OTHER_NETWORKS; where the page does not offer it the run stops here with the spec's sentence, and nothing is amended — the
        draft stands at C9, unconfirmed and uncompiled, the standing charter untouched, and the next run resumes the draft once C9 offers it.
        """
        offered = [str(o) for o in (question.get("options") or [])]
        if T.C9_NETWORK_CHOICE in offered:
            return
        sentence = SPEC_106_NOT_LIVE % (offered,)
        self.note(station, "%s — the book answers %s with %r (aer360_tables.py, C9_NETWORK_CHOICE); the %s draft %s stands at %s, unconfirmed and "
                  "uncompiled, and the standing charter is untouched" % (sentence, NETWORKS_QUESTION_ID, T.C9_NETWORK_CHOICE, interview_type, interview_id, NETWORKS_QUESTION_ID))
        raise StationStop(sentence, prerequisite=SPEC_106_NOT_LIVE_PREREQUISITE)

    @staticmethod
    def principal_chapter_words(value: Dict[str, Any]) -> str:
        """
        Spec T35 (Spec AER360-PRINCIPAL-1): what the harness answered the chapter "If something happens to a principal" with, wallet by wallet,
        in the estate's own row values — taken from the page it served, printed, and matched against nothing of the harness's own.
        """
        wallet_key, principal_key, successor_key = A.PRINCIPAL_ROW_FIELDS
        rows = [e for e in (value.get("entries") or []) if isinstance(e, dict)]
        if not rows:
            return ("%s (the principals' chapter): the page served no wallet row, so the chapter was answered with an empty list — an estate with no wallet "
                    "yet, as the page offers it" % A.PRINCIPAL_QUESTION_ID)
        said = "; ".join("%s: principal %s, successor %s" % (row.get(wallet_key), row.get(principal_key),
                                                             row.get(successor_key) if str(row.get(successor_key) or "").strip() else A.SUCCESSOR_NOT_YET_DECIDED_WORDS) for row in rows)
        return ("%s (the principals' chapter): answered from the %d wallet row(s) the page served, each as served but for a principal named where the row "
                "recorded none (%s, %s) and a successor left as the page had it — %s" % (
                    A.PRINCIPAL_QUESTION_ID, len(rows), A.PEOPLE[A.WALLET_PRINCIPAL].name, A.PEOPLE[A.WALLET_PRINCIPAL].email, said))

    @staticmethod
    def book_version_words() -> str:
        return "the answer book answers catalog version %d" % A.CATALOG_VERSION_ANSWERED

    def override_answer(self, interview_type: str, qid: str, value: Dict[str, Any]) -> Dict[str, Any]:
        """The book's answer, or this workspace's own where it has one (Spec T14: the Treasury's name, its payment approver and its account approvers)."""
        own = (self.answer_overrides.get(interview_type) or {}).get(qid)
        return own if own is not None else value

    def confirm_and_compile(self, station: str, interview_type: str, interview_id: str, who: Person, page: Dict[str, Any],
                            accept_wait: bool = False) -> Dict[str, Any]:
        """
        The read-back, the confirm under the person's passkey, the compile — following a walk-back once (Spec T12 §1). Spec T19 §2: the
        compile must answer HTTP 200 with the charter, the receipt and the seat, and a state that is not `awaiting_approvals`. A 202 — the
        write that waits for the client's own approvers (AER 360 Spec 109) — is accepted where `accept_wait` is set, S14 alone, and returned
        as the estate answered it (`{state, interviewId, ceremonies}`, no charter, no receipt); anywhere else it stops the station with
        "the write is waiting for approvals; <station> expects a write that finishes". An interview handed back standing
        `awaiting_approvals` is pressed again under the same rule: Finish the write asks the platform again; it does not sign. Spec T31 §1.1: a
        Policy Interview's 202 in Spec AER360-118's shape — `{state: awaiting_change_approvals, interviewId, change}`, the charter change that waits
        for its quorum — is returned as the estate answered it, and S3 finishes it (`finish_charter_change`); and the confirm is one press with its
        options, made once more where the estate refuses the passkey's counter as low and says the figure it expects (§1.5).
        """
        walked_back: Dict[str, str] = {}  # Spec T12 §1: a question walked back to once, so a second is a failure and never a loop
        state = page.get("state")
        while True:
            if state == "at_read_back":
                readback = self.request(who, "GET", "/v1/onboarding/interviews/%s/readback" % interview_id, None, station)
                walk = self.walk_back_of(readback)
                if walk is not None:
                    state = self.follow_walk_back(station, interview_type, interview_id, who, readback, walk, walked_back).get("state")
                    continue
                self.step(station, readback, "the charter read back in plain sentences, the realm first",
                          ("%d lines" % len((readback.json or {}).get("lines") or [])) if readback.ok else readback.sentence(), None, who.name)
                if not readback.ok or not isinstance(readback.json, dict):
                    raise StationStop("GET readback answered %s" % readback.sentence())
                self.facts["readback"][interview_type] = readback.json
                sent: Dict[str, Any] = {}

                def confirm_press() -> Answer:
                    # Spec T31 §1.5: the options and the confirm as one press, so a counter the estate refuses as low is pressed once more whole
                    options = self.request(who, "POST", "/v1/onboarding/interviews/%s/confirm/options" % interview_id, {}, station)
                    self.step(station, options, "200 with the digest-bound challenge, issuedAtMs and the digest",
                              "answered" if options.ok else options.sentence(), {}, who.name)
                    if not options.ok or not isinstance(options.json, dict):
                        raise StationStop("POST confirm/options answered %s" % options.sentence())
                    challenge = str((options.json.get("options") or {}).get("challenge"))
                    sent["body"] = {"issuedAtMs": options.json.get("issuedAtMs"), "response": self.assertion_for(who, challenge, station)}
                    return self.request(who, "POST", "/v1/onboarding/interviews/%s/confirm" % interview_id, sent["body"], station)

                confirmed = self.press_once_more_on_the_counter(station, who, confirm_press)
                body = sent.get("body")
                walk = self.walk_back_of(confirmed)
                if walk is not None:
                    state = self.follow_walk_back(station, interview_type, interview_id, who, confirmed, walk, walked_back).get("state")
                    continue
                self.step(station, confirmed, "200 with the interview confirmed", "confirmed" if confirmed.ok else confirmed.sentence(), body, who.name)
                if not confirmed.ok:
                    raise StationStop("POST confirm answered %s" % confirmed.sentence())
                state = "confirmed"
            if state in ("confirmed", "compiled", T.INTERVIEW_AWAITING_APPROVALS):
                compiled = self.request(who, "POST", "/v1/onboarding/interviews/%s/compile" % interview_id, {}, station)
                walk = self.walk_back_of(compiled)
                if walk is not None:
                    state = self.follow_walk_back(station, interview_type, interview_id, who, compiled, walk, walked_back).get("state")
                    continue
                waiting = self.write_that_waits(compiled)
                change_wait = self.charter_change_that_waits(compiled)  # Spec T31 §1.1: the second shape of a 202, Spec AER360-118's
                if accept_wait:
                    expected = ("HTTP 202 with state %s, interviewId and ceremonies — the write that waits for the client's approvers (Spec 109), no charter and no "
                                "receipt — or HTTP 200 with the compiled charter, the write receipt and the seat where the platform applied the list" % T.INTERVIEW_AWAITING_APPROVALS)
                else:
                    expected = ("HTTP 200 with the compiled charter, the write receipt and the seat; a 202 (state %s — the write that waits for the client's approvers, "
                                "Spec 109) is not a write that finishes and stops %s (Spec T19 §2)" % (T.INTERVIEW_AWAITING_APPROVALS, station))
                if interview_type == "policy":
                    expected += ("; or, for an amendment whose standing charter asks more than the confirmer's agreement (C12), HTTP 202 with state %s, interviewId and "
                                 "the change — the charter change that waits for its quorum (Spec AER360-118), finished by the approvers it names (Spec T31 §1.1)" % INTERVIEW_AWAITING_CHANGE_APPROVALS)
                if change_wait is not None:
                    result = "HTTP 202, the charter change waits for its quorum: %s" % self.charter_change_words(change_wait.get("change") or {})
                elif waiting is not None:
                    result = "HTTP 202, the write waits: %s" % self.ceremony_words(self.first_ceremony_of(waiting))
                else:
                    result = ("HTTP %d, compiled and written" % compiled.status) if compiled.ok else compiled.sentence()
                self.step(station, compiled, expected, result, {}, who.name)
                if change_wait is not None:
                    self.facts["interview_state"][interview_type] = INTERVIEW_AWAITING_CHANGE_APPROVALS
                    if interview_type != "policy":
                        raise StationStop("POST compile answered HTTP 202 with a charter change (state %s), which only a Policy Interview's amendment opens" % INTERVIEW_AWAITING_CHANGE_APPROVALS)
                    return change_wait
                # THE STATUS IS ASSERTED, NOT ONLY THE BODY (Spec T19 §2, as T19 words it): 200 for a write that finishes, 202 for the write that waits
                if compiled.status == 202 and waiting is None:
                    raise StationStop("POST compile answered HTTP 202 without the write that waits' body (state %s, interviewId, ceremonies)" % T.INTERVIEW_AWAITING_APPROVALS)
                if waiting is not None:
                    self.facts["interview_state"][interview_type] = T.INTERVIEW_AWAITING_APPROVALS
                    if not accept_wait:
                        raise StationStop("the write is waiting for approvals; %s expects a write that finishes" % station)
                    return waiting
                if not compiled.ok:
                    raise StationStop("POST compile answered %s" % compiled.sentence())
                if compiled.status != 200 or not isinstance(compiled.json, dict):
                    raise StationStop("POST compile answered %s, not HTTP 200 with the compiled charter, the write receipt and the seat" % compiled.sentence())
                self.facts["compile"][interview_type] = compiled.json
                self.facts["charter"][interview_type] = compiled.json.get("charter") or {}
                return compiled.json
            raise StationStop("the interview stands in state %r after its questions; the read-back was not reached" % state)

    @staticmethod
    def write_that_waits(answer: Answer) -> Optional[Dict[str, Any]]:
        """The 202 body of a write that waits for approvals (Spec 109: `{state: 'awaiting_approvals', interviewId, ceremonies}`), or None — HTTP 202 and the body, both."""
        if answer.status == 202 and isinstance(answer.json, dict) and answer.json.get("state") == T.INTERVIEW_AWAITING_APPROVALS \
                and isinstance(answer.json.get("ceremonies"), list) and answer.json.get("interviewId"):
            return answer.json
        return None

    @staticmethod
    def charter_change_that_waits(answer: Answer) -> Optional[Dict[str, Any]]:
        """
        Spec T31 §1.1: the 202 body of a charter change that waits for its quorum (Spec AER360-118, wire.ts CharterChangeWaitView:
        `{state: 'awaiting_change_approvals', interviewId, change: {id, state, confirmedBy, confirmedAt, approvalsRequired, approvedBy, title, now,
        carried, carriedLines, …}}`), or None — HTTP 202, the state and the change, all three.
        """
        if answer.status == 202 and isinstance(answer.json, dict) and answer.json.get("state") == INTERVIEW_AWAITING_CHANGE_APPROVALS \
                and isinstance(answer.json.get("change"), dict) and answer.json.get("interviewId"):
            return answer.json
        return None

    @staticmethod
    def charter_change_words(view: Dict[str, Any]) -> str:
        """One charter change as a line speaks it: the change in short form, its state, the count required, who approved, who confirmed and whether the confirmer counts."""
        approved = [str(n) for n in view.get("approvedBy") or []]
        counts = view.get("confirmerCounts")
        return "the charter change %s… %s, approvalsRequired %s, approvedBy %s, confirmed by %s at %s%s" % (
            T.credential_short_form(view.get("id")), view.get("state"), view.get("approvalsRequired"), ("[%s]" % ", ".join(approved)) if approved else "[]",
            view.get("confirmedBy"), view.get("confirmedAt"),
            "" if counts is None else ("; the confirmer counts" if counts else "; the confirmer does not count"))

    @staticmethod
    def first_ceremony_of(body: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """The one ceremony a compile's 202 or a signature's answer carries, or an empty view where it carries none."""
        listed = (body or {}).get("ceremonies")
        return listed[0] if isinstance(listed, list) and listed and isinstance(listed[0], dict) else {}

    @staticmethod
    def ceremony_words(view: Dict[str, Any]) -> str:
        """One waiting ceremony as the line speaks it: the list, the ceremony in short form, its state, the count, who signed, who may."""
        signed = [str(s.get("name")) for s in view.get("signedBy") or [] if isinstance(s, dict)]
        may_sign = [str(n) for n in view.get("maySign") or []]
        return "%s: ceremony %s… %s, %s of %s signed%s%s" % (
            view.get("listName") or "the approved-destinations list", T.credential_short_form(view.get("pendingTxId")), view.get("state"),
            view.get("signaturesCollected"), view.get("requiredSignatures"),
            (" by %s" % names_in_words(signed)) if signed else "", ("; may sign: %s" % names_in_words(may_sign)) if may_sign else "")

    @staticmethod
    def walk_back_of(answer: Answer) -> Optional[str]:
        """The questionId a CHARTER_INCOMPLETE refusal asks the browser to walk back to, or None (Spec T12 §1)."""
        refusal = answer.refusal
        if refusal and refusal.get("code") == "CHARTER_INCOMPLETE":
            target = refusal.get("walkBackTo")
            if isinstance(target, dict) and target.get("questionId"):
                return str(target["questionId"])
        return None

    def follow_walk_back(self, station: str, interview_type: str, interview_id: str, who: Person,
                         refusal_answer: Answer, qid: str, walked_back: Dict[str, str]) -> Dict[str, Any]:
        """
        Spec T12 §1: a founder's browser taken back to a question answers it and returns to the read-back. Where the
        read-back or a confirm answers CHARTER_INCOMPLETE with walkBackTo, the harness answers the named question from
        the book, resumes to the read-back, and reports the walk-back as a note. The same question walked back to twice
        is a failure carrying both sentences — a book that cannot satisfy the belt is reported, never looped.
        """
        refusal = refusal_answer.refusal or {}
        sentence = str(refusal.get("message") or refusal_answer.sentence())
        self.step(station, refusal_answer, "a walk-back to %s the harness follows, or the read-back" % qid,
                  "walk-back to %s: %s" % (qid, sentence), None, who.name)
        if qid in walked_back:
            raise StationStop("walked back to %s a second time and the belt still refuses: first %r, then %r; the book's answer "
                              "does not satisfy the estate's belt, so it is reported and never looped" % (qid, walked_back[qid], sentence))
        walked_back[qid] = sentence
        book = A.ANSWERS.get(interview_type, {})
        if qid not in book:
            raise StationStop("the estate walked back to %s (%s), which the answer book has no answer for" % (qid, sentence))
        value = self.override_answer(interview_type, qid, A.answer_in_force(interview_type, qid) or book[qid])  # Spec T35: the book in force's answer
        body = {"questionId": qid, "value": value}
        answered = self.request(who, "POST", "/v1/onboarding/interviews/%s/answers" % interview_id, body, station)
        self.step(station, answered, "200 with the next page (%s answered from the book on the walk-back)" % qid,
                  "answered from the book" if answered.ok else answered.sentence(), body, who.name)
        if not answered.ok or not isinstance(answered.json, dict):
            raise StationStop("answering %s on the walk-back answered %s" % (qid, answered.sentence()))
        self.facts["answers"][interview_type].append((qid, value, "", A.kind_of(interview_type, qid) or ""))
        page = self.drive_to_read_back(station, interview_type, interview_id, who, answered.json)
        self.note(station, "walked back to %s: %s; answered from the book and returned to the read-back" % (qid, sentence))
        return page

    def drive_to_read_back(self, station: str, interview_type: str, interview_id: str, who: Person, page: Dict[str, Any]) -> Dict[str, Any]:
        """Answer from the book any further questions the estate serves after a walk-back's answer, until the read-back."""
        for _ in range(200):
            if page.get("contradiction"):
                raise StationStop("the estate served a contradiction on the walk-back: %s" % (page.get("contradiction") or {}).get("message"))
            question = page.get("question")
            if question is None or page.get("state") not in ("in_progress", "at_read_back"):
                return page
            qid = str(question.get("questionId"))
            value = self.override_answer(interview_type, qid, A.answer_for(interview_type, question))
            body = {"questionId": qid, "value": value}
            answer = self.request(who, "POST", "/v1/onboarding/interviews/%s/answers" % interview_id, body, station)
            self.step(station, answer, "200 with the next page (%s: %s, resumed toward the read-back)" % (qid, question.get("kind")),
                      "answered" if answer.ok else answer.sentence(), body, who.name)
            if not answer.ok or not isinstance(answer.json, dict):
                raise StationStop("resuming after the walk-back, %s answered %s" % (qid, answer.sentence()))
            self.facts["answers"][interview_type].append((qid, value, str(question.get("prompt", "")), str(question.get("kind", ""))))
            page = answer.json
        return page

    def station_s3(self) -> Outcome:
        founder = self.founder()
        # Spec T31 §1.2 (Spec T19 §2 extended): the harness never strands its estate — a charter change an earlier run left pending is finished first
        finished_first = self.finish_the_changes_that_wait("S3", founder)
        interview_id, page, answered = self.walk_interview("S3", "policy", founder)
        compiled = self.confirm_and_compile("S3", "policy", interview_id, founder, page)
        change_record: Optional[Dict[str, Any]] = None
        if compiled.get("state") == INTERVIEW_AWAITING_CHANGE_APPROVALS:
            # Spec T31 §1.1: the charter change this run's compile opened, finished by the people it names, as T19 finishes a wallet-account write
            change_record = self.finish_charter_change("S3", compiled.get("change") or {}, founder, opened_this_run=True)
            if change_record["written"]:
                self.facts["interview_state"]["policy"] = "written"
        standing = self.request(founder, "GET", "/v1/onboarding/charter", None, "S3")
        self.step("S3", standing, "standsWritten true with inForceSince", json.dumps(standing.json) if standing.ok else standing.sentence(), None, founder.name)
        self.facts["charter_standing"] = standing.json if isinstance(standing.json, dict) else None
        view = self.read_journey("S3", founder)
        current = view.get("currentStage")
        charter = compiled.get("charter") or {}
        lines_read = (self.facts["readback"].get("policy") or {}).get("lines") or []
        if change_record is None:
            detail = "policy interview: %d questions answered, read-back %d lines, charter compiled (%s; quorum %s; networks recorded %s, allowed %s), journey stage %s of %s" % (
                answered, len(lines_read), charter.get("name"), charter.get("quorum"),
                charter.get("recordedChains"), charter.get("allowedChains"), current, view.get("stageCount"))
        else:
            detail = ("policy interview: %d questions answered, read-back %d lines, the compile answered 202 — the charter change waits for its quorum (Spec AER360-118): %s; %s; "
                      "journey stage %s of %s" % (answered, len(lines_read), change_record["said"], change_record["count_words"], current, view.get("stageCount")))
        if finished_first:
            # Spec T31 §1.2: said in S3's line, first, as finish_the_writes_that_wait says it for S5
            detail = "policy interview: %s; %s" % (finished_first, detail[len("policy interview: "):])
        # Spec T11: the book's catalog version beside the estate's — which the estate does not state, so what it served stands for it.
        # Spec T27 §4: where the interview asks neither of the two version 15 added, the sentence names both versions.
        asked = [q for q, _, _, _ in self.facts["answers"]["policy"]] + [str(l.get("questionId")) for l in (self.facts["readback"].get("policy") or {}).get("lines") or []
                                                                        if not l.get("synthetic")]
        detail += "; %s, and the estate served %d question(s), every one known to the book%s (%s)" % (
            self.book_version_words(), answered, version_15_words(asked), ESTATE_STATES_NO_CATALOG_VERSION)
        problems: List[str] = []
        if change_record is None:
            # Spec T18 §2: the recorded networks are judged against exactly ['aeredium', PAYEE_CHAIN]; allowed is printed above, not judged
            difference = recorded_networks_difference(charter.get("recordedChains"))
            if difference:
                problems.append(difference)
        else:
            # Spec T31 §1.1: the station passes when the change is written by the people it names and the read-back carries the answers sent; the
            # 202 carries no charter and the browser's roads answer none after the quorum's write, so the networks are not judged here (S10 notes it)
            self.note("S3", "the compile answered 202 with the charter change and no charter (Spec AER360-118), and no road a browser walks answers the charter "
                            "after the quorum's write; the recorded networks and the charter's figures were not compared in this run")
            if not change_record["written"]:
                problems.append("the charter change was not written: %s" % change_record["said"])
            problems.extend(p["said"] for p in change_record["problems"])
            spoken_ids = {str(l.get("questionId")) for l in lines_read if not l.get("synthetic")}
            dropped = [q for q, _, _, _ in self.facts["answers"]["policy"] if q not in spoken_ids]
            if dropped:
                problems.append("the read-back the change was confirmed on carries no line for %s, which this run answered" % ", ".join(dropped))
        if not (isinstance(standing.json, dict) and standing.json.get("standsWritten") is True):
            problems.append("GET /v1/onboarding/charter says %s" % (json.dumps(standing.json) if standing.json is not None else standing.sentence()))
        if not isinstance(current, int) or current < 2:
            problems.append("the journey stands at stage %s, not 2" % current)
        elif current > 2:
            detail += " (beyond stage 2: this estate had walked further before this run)"
        if problems:
            return Outcome("S3", FAIL, detail + "; " + "; ".join(problems))
        return Outcome("S3", PASS, detail)

    # -- S4 People --------------------------------------------------------------------
    # Spec T10 (20 September 2026): every person is brought in on their own credential. AER 360 Spec 91 (aeredium/AERAccounts,
    # commit 9964205, PR #112) made an `author` invitation mint a credential of the person's own on the account's role-bearing
    # policy entry (services/invites.ts, mintAuthorCredential), bound to their passkey on redemption. Two things Spec 91 did not
    # do, and said so: a passkey enrolled before it keeps speaking for the shared credential until that credential is revoked
    # at the platform, and a roster seat bound to the shared credential stays bound until the seat is re-granted. The harness's
    # three people were enrolled before Spec 91 and Ada's seat was granted before it; the fourth live run
    # (aer360-harness-2026-09-20-135419.md) counted Ben's press after Ada's as Ada's, because the two shared one credential.
    # So S4 reads Ada's seat as it finds it, compares each session's credentialId with the founder's, brings the person in
    # again where they are equal, and grants Ada's seat again where it does not name her own credential.
    OWN_CREDENTIAL_EXPECTED = "a credential of %s's own, not the founder's"

    def mint_invite(self, station: str, person: Person, role: str) -> Answer:
        founder = self.founder()
        body = {"displayName": person.name, "email": person.email, "role": role}
        minted = self.request(founder, "POST", "/v1/invites", body, station)
        self.step(station, minted, "201 with the one-time link %s/invite#<token>, said once" % self.origin,
                  ("minted (credential %s)" % last4((minted.json or {}).get("credentialId"))) if minted.ok else minted.sentence(), body, founder.name)
        if minted.ok and isinstance(minted.json, dict):
            invite = dict(minted.json.get("invite") or {})
            invite["credentialId"] = minted.json.get("credentialId") or invite.get("credentialId")
            self.facts["invites_minted"].append({"person": person.key, "role": role, "invite": invite})
        return minted

    def bring_in(self, station: str, person: Person, role: str) -> str:
        """Enrol a person by a freshly minted invitation, or sign them in with the stored passkey."""
        if person.signed_in:
            return "already signed in"
        if person.passkey is not None:
            verified, _ = self.sign_in(person, station)
            self.step(station, verified, "a session for %s" % person.name, "signed in" if verified.ok else verified.sentence(), None, person.name)
            if verified.ok:
                return "signed in with the stored passkey"
            return "the stored passkey was refused: %s" % verified.sentence()
        minted = self.mint_invite(station, person, role)
        if not minted.ok or not isinstance(minted.json, dict) or not minted.json.get("url"):
            return "no invitation: %s" % minted.sentence()
        verified = self.enrol_by_invite(person, str(minted.json["url"]), station)
        if not verified.ok:
            return "the enrolment was refused: %s" % verified.sentence()
        seat = (verified.json or {}).get("approverSeat")
        return "enrolled as %s%s" % (role, (", seat on redemption: %s" % json.dumps(seat)) if seat else "")

    def bring_in_on_own_credential(self, station: str, person: Person, founder: Person) -> str:
        """
        Spec T10 §1. Sign the person in with their stored passkey (or enrol them by a fresh invitation where none is stored),
        then compare the session's credentialId with the founder's. Equal is the shared credential of S10's finding: S4 says
        so and brings the person in again (`bring_in_again`). Different is "already on their own credential", and nothing is
        minted. The step's expectation is the one line `a credential of <name>'s own, not the founder's`; its result names the
        last four characters of both credentials.
        """
        expected = self.OWN_CREDENTIAL_EXPECTED % person.name
        answer: Optional[Answer] = None
        fresh = False
        if person.signed_in:
            how = "already signed in"
        elif person.passkey is not None:
            verified, _ = self.sign_in(person, station)
            if not verified.ok:
                self.step(station, verified, "a session for %s" % person.name, verified.sentence(), None, person.name)
                return "the stored passkey was refused: %s" % verified.sentence()
            how = "signed in with the stored passkey"
            answer = verified
        else:
            minted = self.mint_invite(station, person, "author")
            if not minted.ok or not isinstance(minted.json, dict) or not minted.json.get("url"):
                return "no invitation: %s" % minted.sentence()
            verified = self.enrol_by_invite(person, str(minted.json["url"]), station)
            if not verified.ok:
                return "the enrolment was refused: %s" % verified.sentence()
            seat = (verified.json or {}).get("approverSeat")
            how = "enrolled as author%s" % ((", seat on redemption: %s" % json.dumps(seat)) if seat else "")
            answer = verified
            fresh = True
        if not person.credential_id or not founder.credential_id:
            said = "%s; not compared with the founder's credential: %s names no credentialId" % (
                how, "the session" if not person.credential_id else "the founder's session")
            if answer is not None:
                self.step(station, answer, expected, said, None, person.name)
            return said
        if person.credential_id != founder.credential_id:
            result = "already on their own credential: %s, not the founder's %s" % (last4(person.credential_id), last4(founder.credential_id))
            if answer is not None:
                self.step(station, answer, expected, result, None, person.name)
            return "%s; %s" % (how, result)
        result = "on the shared credential %s, the founder's" % last4(founder.credential_id)
        if answer is not None:
            self.step(station, answer, expected, result + ("" if fresh else "; brought in again below"), None, person.name)
        if fresh:
            # A fresh invitation on this estate enrolled the founder's credential just now (the estate before Spec 91), so a
            # second one would too; S10 reports the one credential worn by several people.
            return "%s; %s — a fresh invitation on this estate enrolled the founder's credential, so no second one was minted" % (how, result)
        self.say("  %s: %s's session carries the founder's credential %s (a passkey enrolled before Spec 91 keeps speaking for it); bringing %s in again on a credential of their own" % (
            station, person.name, last4(founder.credential_id), person.name))
        return "%s; %s; %s" % (how, result, self.bring_in_again(station, person, founder))

    def bring_in_again(self, station: str, person: Person, founder: Person) -> str:
        """
        Spec T10 §1: the founder mints a new `author` invitation for the same name and email (`mint_invite`); the person
        redeems it with a NEW software passkey (`enrol_by_invite`), stored beside the old one under a suffixed name
        (`<person>-2-<date>.json`, `next_key_path`) and never over it; the person's session is the new one. The old passkey
        is kept, because the estate's audit trail names it and a later station may need to prove it no longer signs. A
        refusal anywhere on the road is told in the estate's words, and the person keeps the session and the passkey they had.
        """
        expected = self.OWN_CREDENTIAL_EXPECTED % person.name
        old_passkey = person.passkey
        old_file = person.key_file or self.key_path(person)
        record: Dict[str, Any] = {"person": person.key, "old_credential": person.credential_id, "old_key_file": old_file,
                                  "new_credential": None, "new_key_file": None, "seat": None, "ok": False, "said": None}
        self.facts["brought_in_again"].append(record)
        minted = self.mint_invite(station, person, "author")
        if not minted.ok or not isinstance(minted.json, dict) or not minted.json.get("url"):
            record["said"] = "not brought in again: the invitation answered %s" % minted.sentence()
            return record["said"]
        person.key_file = self.next_key_path(person)
        verified: Optional[Answer] = None
        stopped = ""
        try:
            verified = self.enrol_by_invite(person, str(minted.json["url"]), station)
        except StationStop as err:
            stopped = str(err)
        finally:
            if person.passkey is old_passkey:  # no new passkey was adopted, so the old one keeps its own file
                person.key_file = old_file
        if verified is None or not verified.ok:
            record["said"] = "not brought in again: %s" % (stopped if verified is None else "the enrolment answered %s" % verified.sentence())
            return record["said"]
        record["new_credential"] = person.credential_id
        record["new_key_file"] = person.key_file
        record["seat"] = (verified.json or {}).get("approverSeat")
        if person.credential_id == founder.credential_id:
            result = "still the founder's %s after the re-invitation" % last4(person.credential_id)
        else:
            record["ok"] = True
            result = "brought in again on %s, not the founder's %s" % (last4(person.credential_id), last4(founder.credential_id))
        self.step(station, verified, expected, result, None, person.name)
        seat_said = (", seat on redemption: %s" % json.dumps(record["seat"])) if record["seat"] else ""
        record["said"] = "%s (the new passkey stored at %s, the old one kept at %s%s)" % (result, person.key_file, old_file, seat_said)
        return record["said"]

    def read_seats(self, station: str, founder: Person, expected: str) -> Optional[Dict[str, Any]]:
        seats = self.request(founder, "GET", "/v1/approver-seats", None, station)
        self.step(station, seats, expected, "answered" if seats.ok else seats.sentence(), None, founder.name)
        view = seats.json if isinstance(seats.json, dict) else None
        if view is not None:
            self.facts["seats"] = view
        return view

    @staticmethod
    def seat_of(view: Optional[Dict[str, Any]], email: str) -> Optional[Dict[str, Any]]:
        if not isinstance(view, dict):
            return None
        return next((s for s in view.get("seats") or [] if str(s.get("email", "")).lower() == email.lower()), None)

    @staticmethod
    def seat_words(row: Optional[Dict[str, Any]], view: Optional[Dict[str, Any]]) -> str:
        """A seat as the line speaks it: its state and the credential it names, or that it is not in the seats at all."""
        if view is None:
            return "no seats view"
        if row is None:
            return "not in the charter's seats"
        named = last4(row["credentialId"]) if row.get("credentialId") else ("no credential (ambiguous: several answer to the address)" if row.get("ambiguous") else "no credential")
        return "%s, naming %s" % (row.get("state"), named)

    def seat_on_own_credential(self, station: str, founder: Person, ada: Person, found_words: str) -> str:
        """
        Spec T10 §2. After Ada is brought in again, read the seats; where Ada's seat is enrolled_not_seated or names a credential
        other than her session's, grant it again (POST /v1/approver-seats/grant) and expect the seat to name her own credential.
        The step says which credential the seat named before and after; a grant the estate refuses is a finding in the estate's
        words. `found_words` is Ada's seat as this run found it, before anybody was brought in again.
        """
        own = ada.credential_id if ada.signed_in else None
        view = self.read_seats(station, founder, "the charter's approver seats after the people were brought in; %s's seat naming %s" % (
            ada.name, ("%s's own credential %s" % (ada.name, last4(own))) if own else "a credential of %s's own" % ada.name))
        row = self.seat_of(view, ada.email)
        stood_words = self.seat_words(row, view)
        record: Dict[str, Any] = {"found": found_words, "stood": row, "granted": None, "after": None, "refusal": None}
        self.facts["seat_regrant"] = record
        said = ["%s's seat: found %s" % (ada.name, found_words)]
        if stood_words != found_words:
            said.append("after the people were brought in %s" % stood_words)
        if row is None:
            return "; ".join(said)
        before = row.get("credentialId")
        names_own = own is not None and before is not None and str(before) == str(own)
        if row.get("state") != "enrolled_not_seated" and (own is None or names_own):
            if names_own:
                said.append("%s's own credential, so no grant was needed" % ada.name)
            return "; ".join(said)
        body = {"email": ada.email}
        expected = "the seat seated, naming %s (before the grant: %s)" % (
            ("%s's own credential %s" % (ada.name, last4(own))) if own else "%s's credential" % ada.name, stood_words)
        granted = self.request(founder, "POST", "/v1/approver-seats/grant", body, station)
        if granted.ok and isinstance(granted.json, dict):
            self.facts["seats"] = granted.json
            after = self.seat_of(granted.json, ada.email)
            after_words = self.seat_words(after, granted.json)
            record.update(granted=True, after=after)
            self.step(station, granted, expected, "granted: %s" % after_words, body, founder.name)
            said.append("granted again by the founder: %s" % after_words)
            if own is not None and (after is None or str(after.get("credentialId")) != str(own)):
                self.finding(station, "approver seat: %s's seat after the grant" % ada.name, body, granted, expected,
                             "the seat is %s, not %s's own %s" % (after_words, ada.name, last4(own)))
            return "; ".join(said)
        record.update(granted=False, refusal=granted.sentence())
        self.step(station, granted, expected, granted.sentence(), body, founder.name)
        self.finding(station, "approver seat: the grant of %s's seat" % ada.name, body, granted, expected, "refused: %s" % granted.sentence())
        said.append("the grant answered %s" % granted.sentence())
        return "; ".join(said)

    def retired_passkeys(self) -> List[Dict[str, Any]]:
        """
        Every passkey stored for the estate's people other than the one each now signs with (Spec T10 §1): kept, never used to
        sign, and still bound at the estate to the credential it enrolled — which is why the People register's Spec 91 marker on
        the founder's row names them (S10). Read from the store, so a run after the re-invitation knows them too.
        """
        out: List[Dict[str, Any]] = []
        for person in self.people.values():
            for path in self.stored_key_paths(person):
                if person.key_file and os.path.realpath(path) == os.path.realpath(person.key_file):
                    continue
                try:
                    with open(path, "r", encoding="utf-8") as handle:
                        data = json.load(handle)
                except (OSError, ValueError):
                    continue
                if not isinstance(data, dict) or (data.get("base") and data["base"] != self.base):
                    continue
                out.append({"person": person.key, "label": data.get("display_name") or person.name,
                            "aap_credential_id": data.get("aap_credential_id"), "path": path})
        return out

    def station_s4(self) -> Outcome:
        founder = self.founder()
        ada = self.people[A.PAYMENT_APPROVER]
        findings_before = len(self.findings)
        found_view = self.read_seats("S4", founder, "the charter's approver seats as this run finds them: which credential %s's seat names before anybody is brought in again" % ada.name)
        found_words = self.seat_words(self.seat_of(found_view, ada.email), found_view)
        said: List[str] = []
        for key in A.AUTHORS_INVITED:
            person = self.people[key]
            said.append("%s %s" % (person.name, self.bring_in_on_own_credential("S4", person, founder)))
        seat_said = self.seat_on_own_credential("S4", founder, ada, found_words)
        grant_said, changes_said, changes_ok = self.sign_the_roster_changes("S4", founder)  # Spec T17 §1: S4 grants a stale seat again, then T15's pass signs it
        register = self.request(founder, "GET", "/v1/invites", None, "S4")
        self.step("S4", register, "the invitation register: who was invited, as what, and how it went; each row's sharesCredentialWith (Spec 91's marker) is read by S10",
                  "answered" if register.ok else register.sentence(), None, founder.name)
        self.facts["invites_register"] = register.json if isinstance(register.json, dict) else None
        rows = (register.json or {}).get("invites") if isinstance(register.json, dict) else None
        grant_segment = ("%s; " % grant_said) if grant_said else ""  # Spec T17: the grant step's words, before the signing narrative; empty where the door was not open
        detail = "people: %s; %s; %sroster changes: %s; %s invitation(s) in the register" % ("; ".join(said), seat_said, grant_segment, changes_said, len(rows) if isinstance(rows, list) else "?")
        signed_in = all(self.people[k].signed_in for k in A.AUTHORS_INVITED)
        brought_in = all(r["ok"] for r in self.facts["brought_in_again"])
        if signed_in and brought_in and changes_ok and len(self.findings) == findings_before:
            return Outcome("S4", PASS, detail)
        return Outcome("S4", FAIL, detail)

    # -- S4's tail: the approvers sign a change of who the approvers are (Spec T15) -------------------------------
    def read_roster_changes(self, station: str, founder: Person, expected: str) -> Tuple[Answer, Optional[Dict[str, Any]]]:
        """GET /v1/roster/changes as the founder (Spec 99): every roster change the platform holds for the estate, recorded as read."""
        answer = self.request(founder, "GET", T.ROSTER_CHANGES_ROUTE, None, station)
        view = answer.json if answer.ok and isinstance(answer.json, dict) else None
        listed = view.get("changes") if view is not None else None
        if isinstance(listed, list):
            result = "%d change(s) listed%s" % (len(listed), (": " + "; ".join(self.change_words(c) for c in listed if isinstance(c, dict))) if listed else "")
        else:
            result = answer.sentence()
        self.step(station, answer, expected, result, None, founder.name)
        if view is not None:
            self.facts["roster_changes"] = view
        return answer, view

    @staticmethod
    def change_words(change: Dict[str, Any]) -> str:
        """One roster change as the line speaks it: the ceremony in short form, its state, whose seat it moves, the count."""
        seat = change.get("seat") if isinstance(change.get("seat"), dict) else None
        whose = ("%s's seat" % (seat.get("name") or seat.get("email"))) if seat else "a roster change this estate did not propose"
        return "%s… %s (%s, %s of %s signed)" % (T.credential_short_form(change.get("pendingTxId")), change.get("state"), whose,
                                                 change.get("signaturesCollected"), change.get("requiredSignatures"))

    @staticmethod
    def route_not_found(answer: Answer) -> bool:
        """
        An estate before Spec 99 has no roster roads: fastify answers its own 404 (`Route GET:/v1/roster/changes not found`, no refusal body of
        the house's), and the double a REQUEST_MALFORMED naming the route. Either is the door's absence, not a refusal of the founder.
        """
        if answer.status == 404 and answer.refusal is None:
            return True
        refusal = answer.refusal or {}
        detail = refusal.get("detail") if isinstance(refusal.get("detail"), dict) else {}
        return refusal.get("code") == "REQUEST_MALFORMED" and "not found" in str(detail.get("validation") or "").lower()

    def person_named(self, name: Any) -> Optional[Person]:
        """The harness's person the estate names by display name — the roster's seats and the register carry the census names."""
        wanted = str(name or "").strip().lower()
        return next((p for p in self.people.values() if p.name.lower() == wanted), None) if wanted else None

    def person_by_email(self, email: Any) -> Optional[Person]:
        wanted = str(email or "").strip().lower()
        return next((p for p in self.people.values() if p.email.lower() == wanted), None) if wanted else None

    def sign_the_roster_changes(self, station: str, founder: Person) -> Tuple[str, str, bool]:
        """
        Spec T17 §1 and §2, in substance T15 §1 with a grant step. After every person has signed in on their own credential, S4 reads
        GET /v1/roster/changes and GET /v1/approver-seats. Where the seat view carries `onRoster` (AER 360 Spec 105), S4 grants each
        stale seat of a person of the harness — one whose seat reads `onRoster: false` — one at a time, and only where no change for it
        already awaits, then T15's pass signs it as the persons who can (`_sign_pass_t17`). Where the seat view has no `onRoster` (an
        estate before Spec 105), S4 prints one line and behaves exactly as T15 (`_sign_pass_t15`).

        Returns three words for the station's line: the grant step's (empty where the door was not open), T15's/T17's signing words,
        and whether every change the pass could sign ended with the seat reading on the roster.
        """
        answer, view = self.read_roster_changes(station, founder, (
            "every roster change the platform holds for the estate (Spec 99): the ceremony, its state (awaiting, approved, applied, expired, closed), "
            "whose seat it moves, requiredSignatures and signaturesCollected, who has signed and who may; a fresh estate lists none"))
        if view is None:
            if self.route_not_found(answer):
                self.note(station, "the estate has no door onto the roster ceremony (%s answered %s): an estate before AER 360 Spec 99, so the signing pass was not made" % (
                    T.ROSTER_CHANGES_ROUTE, answer.sentence()))
                return "", "the door is not open (an estate before Spec 99): %s answered %s" % (T.ROSTER_CHANGES_ROUTE, answer.sentence()), True
            return "", "the roster changes could not be read: %s" % answer.sentence(), False
        # Spec T17 §1: the grant step reads the approver seats, with onRoster (AER 360 Spec 105). An estate without the field is behaved
        # as T15 (§0), with one line saying so; the two signing rules of §2 apply only where onRoster is present.
        seats_view = self.read_seats(station, founder, (
            "the approver seats with onRoster (AER 360 Spec 105): which seat of a person of the harness reads on the roster and which is stale"))
        seats = seats_view.get("seats") if isinstance(seats_view, dict) else None
        has_onroster = isinstance(seats, list) and any(isinstance(s, dict) and T.SEAT_ON_ROSTER in s for s in seats)
        if not has_onroster:
            words, ok = self._sign_pass_t15(station, founder, view)
            return "the seat view has no onRoster; skipping", words, ok
        return self._sign_pass_t17(station, founder, view, [s for s in seats if isinstance(s, dict)])

    def _sign_pass_t15(self, station: str, founder: Person, view: Dict[str, Any]) -> Tuple[str, bool]:
        """
        Spec T15's signing pass, run unchanged where the seat view has no onRoster (an estate before AER 360 Spec 105). For each change
        the estate lists as awaiting it signs in turn as each person the list names as able to sign; a change listed expired or one this
        estate did not propose is proposed afresh once (`propose_the_move_afresh`, `REPROPOSALS_AT_MOST`) and signed. Returns the words and
        whether every change the pass could sign ended applied.
        """
        changes = [c for c in (view.get("changes") or []) if isinstance(c, dict)]
        if not changes:
            return "none awaits a signature: the register lists no roster change, so S4 did nothing new (Spec T15 §4)", True
        said: List[str] = []
        ok = True
        finished: Dict[str, str] = {}  # the ceremony's id → the outcome the pass reached for it
        reproposed: Dict[str, int] = {}  # the seat's address (or "*" for a change naming none) → how many times the move was proposed afresh

        def signable(c: Dict[str, Any]) -> bool:
            return str(c.get("state")) == "awaiting" and isinstance(c.get("seat"), dict) and bool(c.get("proposedHere"))

        queue = list(changes)
        while queue:
            change = queue.pop(0)
            pending_tx_id = str(change.get("pendingTxId"))
            if pending_tx_id in finished and not (finished[pending_tx_id] == PROPOSED_AFRESH and signable(change)):
                continue  # judged already — unless the platform's content-bound ceremony came back as the same id, now proposed here and awaiting
            state = str(change.get("state"))
            seat = change.get("seat") if isinstance(change.get("seat"), dict) else None
            record: Dict[str, Any] = {"pendingTxId": pending_tx_id, "state_found": state, "proposed_here": bool(change.get("proposedHere")), "seat": seat,
                                      "sentence": change.get("sentence"), "signatures": [], "outcome": None, "rebound": None, "reproposed": False}
            self.facts["roster_signing"].append(record)
            if state in ("applied", "closed"):
                finished[pending_tx_id] = record["outcome"] = state
                said.append("%s: %s" % (self.change_words(change), change.get("sentence")))
                continue
            if signable(change):
                outcome, words = self.sign_as_the_list_names(station, founder, change, record)
                finished[pending_tx_id] = record["outcome"] = outcome
                said.append("%s: %s" % (self.change_words(change), words))
                if outcome != "applied":
                    ok = False
                continue
            # Expired, approved and unapplied, or a change this estate did not propose: the estate offers no press for it as it stands, and says so.
            key = str(seat.get("email") or "").lower() if seat else "*"
            record["outcome"] = state if seat else "not proposed here"
            self.note(station, "roster change %s…: %s" % (T.credential_short_form(pending_tx_id), change.get("sentence")))
            if seat is None and state not in ("awaiting", "approved"):
                # a foreign ceremony the platform no longer holds live: nothing to propose afresh for, and nothing to sign
                finished[pending_tx_id] = record["outcome"]
                said.append("%s: reported; not signed, the estate offers no press for it" % self.change_words(change))
                continue
            if reproposed.get(key, 0) >= REPROPOSALS_AT_MOST:
                finished[pending_tx_id] = record["outcome"]
                if seat is None:
                    said.append("%s: still a roster change this estate did not propose after the seats were granted again; not signed, the estate offers no press for it" % self.change_words(change))
                else:
                    said.append("%s: %s again after the move was proposed afresh — S4 fails naming the ceremony %s" % (self.change_words(change), state, pending_tx_id))
                    ok = False
                continue
            reproposed[key] = reproposed.get(key, 0) + 1
            record["reproposed"] = True
            finished[pending_tx_id] = PROPOSED_AFRESH
            record["outcome"] = "%s; %s" % (record["outcome"], PROPOSED_AFRESH)
            afresh = self.propose_the_move_afresh(station, founder, seat)
            said.append("%s: %s; %s" % (self.change_words(change), change.get("sentence"), afresh))
            again, view_again = self.read_roster_changes(station, founder, "the roster changes after the seat was granted again: the move proposed afresh and listed awaiting%s" % (
                (", naming %s's seat" % (seat.get("name") or seat.get("email"))) if seat else ""))
            if view_again is None:
                said.append("the roster changes could not be read again: %s" % again.sentence())
                ok = False
                break
            # the same ceremony may be listed again — now proposed here and awaiting, where the platform's content-bound ceremony was reached again —
            # or a fresh one; a change judged already is not judged twice
            queue = [c for c in (view_again.get("changes") or []) if isinstance(c, dict)
                     and (str(c.get("pendingTxId")) not in finished or (finished[str(c.get("pendingTxId"))] == PROPOSED_AFRESH and signable(c)))]
        return "; ".join(said), ok

    # -- S4's tail under AER 360 Spec 105: the seat view reads the roster, so S4 grants a stale seat again and signs it (Spec T17) ---
    def _sign_pass_t17(self, station: str, founder: Person, view: Dict[str, Any], seats: List[Dict[str, Any]]) -> Tuple[str, str, bool]:
        """
        Spec T17. The seat view carries onRoster (AER 360 Spec 105). S4 grants each stale seat of a person of the harness — matched by
        email `harness+<name>@aeredium.io`, never by display name — one at a time, and only where no change for it already awaits; then
        T15's pass signs it as the persons whose own seat reads `onRoster: true`, and after the count S4 re-reads the seat and says
        `moved` only on a `true` read. A seat reading `true` prints nothing; a seat with a null credential or `ambiguous`, a seat of a
        person not of the harness, and a seat reading null each print their line and are not granted (§1). Returns the grant step's
        words, the signing words, and whether every seat S4 set out to move ended reading on the roster.
        """
        seats_by_email = {str(s.get("email", "")).lower(): s for s in seats}
        changes = [c for c in (view.get("changes") or []) if isinstance(c, dict)]

        def awaiting_for(email: str) -> Optional[Dict[str, Any]]:
            wanted = str(email).lower()
            return next((c for c in changes if str(c.get("state")) == "awaiting" and isinstance(c.get("seat"), dict)
                         and str(c["seat"].get("email") or "").lower() == wanted), None)

        grant_lines: List[str] = []
        sign_lines: List[str] = []
        ok = True
        stopped = False  # once a count fell short, S4 grants no further seat (§2)
        for seat in seats:
            onr = seat.get(T.SEAT_ON_ROSTER)
            who = seat.get("name") or seat.get("email")
            email = str(seat.get("email") or "").lower()
            person = self.person_by_email(email)
            if onr is True:
                continue  # a true seat prints nothing
            # A stale seat, or one the estate could not verify. The lines, in the order §1 gives them: a null credential or two passkeys
            # enrolled (which reads null too, so it is judged first); a seat of a person not of the harness; then a seat reading null.
            if seat.get("credentialId") is None or seat.get("ambiguous"):
                grant_lines.append("%s's seat: two passkeys enrolled; not granted" % who)
                continue
            if person is None:
                grant_lines.append("%s's seat: not of the harness; not granted" % who)
                continue
            if onr is None:
                grant_lines.append("%s's seat: unverified: %s" % (who, seat.get(T.SEAT_ROSTER_SAID)))
                continue
            # onr is False, the seat names a credential, and the person is of the harness: a seat the grant road will move
            if stopped:
                continue  # a count already fell short: this seat is not granted (§2)
            change = awaiting_for(email)
            if change is not None:
                grant_lines.append("%s's seat: a change already awaits; not granted" % person.name)
            else:
                afresh = self.propose_the_move_afresh(station, founder, {"email": person.email, "name": person.name})
                grant_lines.append("%s's seat: granted again; %s" % (person.name, afresh))
                again, view_again = self.read_roster_changes(station, founder,
                    "the roster changes after %s's seat was granted again: the move proposed afresh and listed awaiting, or moved at once where the grant carries no pendingTxId" % person.name)
                if view_again is None:
                    sign_lines.append("the roster changes could not be read again: %s" % again.sentence())
                    ok = False
                    break
                changes = [c for c in (view_again.get("changes") or []) if isinstance(c, dict)]
                change = awaiting_for(email)
                if change is None:
                    # the grant's answer carried no pendingTxId: Spec 95 applied the move at once (§1)
                    grant_lines.append("moved at once")
                    moved, words = self._confirm_seat_onroster(station, founder, person, None, None, None)
                    sign_lines.append(words)
                    if not moved:
                        ok = False
                    continue
            outcome, words = self._sign_change_t17(station, founder, change, person, seats_by_email)
            sign_lines.append("%s: %s" % (self.change_words(change), words))
            if outcome == "count_short":
                ok = False
                stopped = True
                continue  # grant no further seat
            if outcome != "moved":
                ok = False
        grant_said = "; ".join(grant_lines) if grant_lines else "every seat of the harness reads on the roster; nothing to grant"
        changes_said = "; ".join(sign_lines) if sign_lines else "none awaits a signature: no stale seat of the harness needed a move (Spec T17)"
        return grant_said, changes_said, ok

    def _sign_change_t17(self, station: str, founder: Person, change: Dict[str, Any], owner: Person,
                         seats_by_email: Dict[str, Dict[str, Any]]) -> Tuple[str, str]:
        """
        Spec T17 §2. Sign one change with two rules added to T15's pass: sign only where the seat's person is of the harness and the
        target credential is that person's stored passkey (else a finding, not signed); and sign only as persons whose own seat reads
        the list names as able (`maySign`), never the stale seat's owner, and — where they have a seat row in the seats view — reading
        `onRoster: true` there; a signer the list names with no seat row is able on the list's word alone (§2, amended). Where such
        persons are fewer than requiredSignatures, S4 fails naming the count. Returns the outcome and the words for the line.
        """
        pending_tx_id = str(change.get("pendingTxId"))
        seat = change.get("seat") if isinstance(change.get("seat"), dict) else {}
        required = change.get("requiredSignatures")
        own_short = T.credential_short_form(owner.credential_id) if owner.credential_id else None
        target = seat.get("newCredentialId")
        # §2 rule 1: the change must move the seat of a harness person to that person's stored passkey, or it is not signed.
        if self.person_by_email(seat.get("email")) is None or target != own_short:
            said = "change %s moves %s's seat to a credential the harness does not hold; not signed" % (pending_tx_id, seat.get("name") or seat.get("email") or owner.name)
            self.finding(station, "roster change %s…: the target credential the harness holds" % T.credential_short_form(pending_tx_id), None, None,
                         "the change moves %s's seat to their stored passkey %s (short form)" % (owner.name, own_short), said)
            return "not_signed", said

        def able(name: Any) -> Optional[Person]:
            signer = self.person_named(name)
            if signer is None or not signer.signed_in or signer.email.lower() == owner.email.lower():
                return None  # the stale seat's owner never signs her own move (§2)
            row = seats_by_email.get(signer.email.lower())
            # A signer WITH a seat row must read onRoster true there; a signer the list names with NO seat row is able on the list's word
            # alone — Ben and Cora on Harness Holdings, whose charter seats only Ada under C11 while the whitelist roster carries all
            # three (§2, amended 23 September 2026; the earlier rule required a seat row of every signer, which here leaves nobody able).
            if isinstance(row, dict) and row.get(T.SEAT_ON_ROSTER) is not True:
                return None
            return signer

        may = list(change.get("maySign") or [])
        able_names = [name for name in may if able(name) is not None]
        if isinstance(required, int) and len(able_names) < required:
            # a person whose current key is not on the roster cannot sign (§2): fewer able than the count asks
            return "count_short", "%d required, %d able" % (required, len(able_names))
        spoken = ["found awaiting at %s of %s, %s able to sign" % (change.get("signaturesCollected"), required, names_in_words(able_names) or "nobody")]
        collected = change.get("signaturesCollected")
        for name in may:
            signer = able(name)
            if signer is None:
                continue  # named as able by the list, but their own seat does not read on the roster (§2)
            answer, body = self.sign_roster_change_as(station, signer, pending_tx_id, owner.name, required)
            if body is None:
                spoken.append("%s refused (%s)" % (signer.name, answer.sentence()))  # the estate's words, verbatim; never retried
                continue
            required = body.get("requiredSignatures") or required
            collected = body.get("signaturesCollected")
            spoken.append("%s counted (%s of %s)" % (signer.name, collected, required))
            if body.get("state") == "applied":
                moved, words = self._confirm_seat_onroster(station, founder, owner, collected, required, body)
                spoken.append(words)
                return ("moved" if moved else "not_moved"), "; ".join(spoken)
        spoken.append("nobody left to sign, and the estate did not report the change applied")
        return "awaiting", "; ".join(spoken)

    def _confirm_seat_onroster(self, station: str, founder: Person, owner: Person, collected: Any, required: Any,
                               body: Optional[Dict[str, Any]]) -> Tuple[bool, str]:
        """
        Spec T17 §2. After the count is met, re-read GET /v1/approver-seats up to three times over a bounded wait, and say `moved` only
        on a read where the owner's seat reads `onRoster: true`; otherwise fail naming the seat and `<k> of <n> signatures`. A moved
        seat is recorded in `facts["seats_moved"]` for S6 and S10. Returns whether the seat read on the roster, and the words.
        """
        for attempt in range(SEAT_REREAD_ATTEMPTS):
            seats_view = self.read_seats(station, founder,
                "%s's seat reading onRoster true after the count (AER 360 Spec 105)" % owner.name)
            row = self.seat_of(seats_view, owner.email)
            if isinstance(row, dict) and row.get(T.SEAT_ON_ROSTER) is True:
                if body is not None:  # a signed move; a "moved at once" grant has no ceremony and no signers to record for S10
                    self._record_seat_moved(owner, body)
                return True, "moved: %s's seat now reads on the roster%s" % (
                    owner.name, (", signed by %s" % (names_in_words([str(s.get("name")) for s in (body or {}).get("signedBy") or [] if isinstance(s, dict)]) or "nobody the estate names")) if body else "")
            if attempt < SEAT_REREAD_ATTEMPTS - 1:
                self.sleep(SEAT_REREAD_WAIT_SECONDS)
        count = "%s of %s signatures" % (0 if collected is None else collected, 0 if required is None else required)
        self.finding(station, "roster change: %s's seat after the count" % owner.name, None, None,
                     "%s's seat reading onRoster true (AER 360 Spec 105)" % owner.name,
                     "%s's seat did not read on the roster after the count: %s" % (owner.name, count))
        return False, "%s's seat did not read on the roster: %s" % (owner.name, count)

    def _record_seat_moved(self, owner: Person, body: Optional[Dict[str, Any]]) -> None:
        """Record a seat S4 moved this run, for S6 (a not-counted press of theirs is a finding) and S10 (the trail's `roster.seat_rebound`)."""
        body = body or {}
        signers = [str(s.get("name")) for s in body.get("signedBy") or [] if isinstance(s, dict)]
        pending_tx_id = body.get("pendingTxId")
        if any(m.get("key") == owner.key for m in self.facts["seats_moved"]):
            return
        self.facts["seats_moved"].append({
            "email": owner.email.lower(), "key": owner.key, "name": owner.name,
            "pendingTxId": str(pending_tx_id) if pending_tx_id else None,
            "signers": signers, "signer_credentials": [s.get("credentialId") for s in body.get("signedBy") or [] if isinstance(s, dict)],
            "new_credential": owner.credential_id, "rebound": body.get("rebound"), "roster": (body.get("rebound") or {}).get("rosterName")})

    def propose_the_move_afresh(self, station: str, founder: Person, seat: Optional[Dict[str, Any]]) -> str:
        """
        The road the estate names for a move that must be proposed afresh (packages/shared/src/enrolment.ts, the expired sentence: "Granting
        <who>'s seat again in this room, or <who> redeeming a fresh invitation, proposes the move afresh"): the founder grants the seat again,
        POST /v1/approver-seats/grant, and Spec 95's rebind presents the move to the platform, which holds it as a ceremony the estate now
        records against the seat. Where the change names a seat, its owner's; where it names none, each seat the charter names for a person
        of the harness (`facts["seats"]`, the seats view S4 read), so that nothing is matched to a seat by guesswork.
        """
        if seat is not None:
            people = [self.person_by_email(seat.get("email"))]
            if people[0] is None:
                return "the seat's owner, %s, is not one of the harness's people, so nothing was proposed afresh" % seat.get("email")
        else:
            view = self.facts.get("seats") if isinstance(self.facts.get("seats"), dict) else {}
            people = [self.person_by_email(s.get("email")) for s in view.get("seats") or [] if isinstance(s, dict) and s.get("state") == "seated"]
            people = [p for p in people if p is not None]
            if not people:
                return "the charter's seats name no person of the harness, so nothing was proposed afresh"
        words: List[str] = []
        for person in people:
            body = {"email": person.email}
            expected = ("the seats view, and Spec 95 proposing %s's move afresh at the seat grant — the estate proposes a move at a seat grant or a redemption, "
                        "not at a sign-in — so the roster changes list it awaiting" % person.name)
            granted = self.request(founder, "POST", "/v1/approver-seats/grant", body, station)
            self.step(station, granted, expected, "granted again" if granted.ok else granted.sentence(), body, founder.name)
            if granted.ok and isinstance(granted.json, dict):
                self.facts["seats"] = granted.json
                words.append("the founder granted %s's seat again so Spec 95 proposes the move afresh" % person.name)
            else:
                words.append("the grant of %s's seat answered %s" % (person.name, granted.sentence()))
        return "; ".join(words)

    def sign_as_the_list_names(self, station: str, founder: Person, change: Dict[str, Any], record: Dict[str, Any]) -> Tuple[str, str]:
        """
        One awaiting change: sign in turn as each person the list names as able to sign, reading signaturesCollected after each, until the
        estate reports it applied. A person the harness holds no session for is reported and passed over; a refusal is reported in the
        estate's words and the next person signs. Returns the outcome (applied, approved, awaiting) and the words for the line.
        """
        pending_tx_id = record["pendingTxId"]
        seat = record["seat"] or {}
        owner = self.person_by_email(seat.get("email"))
        who = seat.get("name") or seat.get("email")
        required = change.get("requiredSignatures")
        spoken = ["found awaiting at %s of %s, %s able to sign" % (change.get("signaturesCollected"), required, names_in_words(change.get("maySign") or []) or "nobody")]
        for name in change.get("maySign") or []:
            signer = self.person_named(name)
            if signer is None or not signer.signed_in:
                spoken.append("%s named as able to sign, but the harness holds no session for them" % name)
                continue
            answer, body = self.sign_roster_change_as(station, signer, pending_tx_id, who, required)
            entry = {"who": signer.name, "key": signer.key, "credential": signer.credential_id, "status": answer.status,
                     "answer": body if body is not None else answer.sentence(), "refusal_code": (answer.refusal or {}).get("code") if answer.refusal else None}
            record["signatures"].append(entry)
            if body is None:
                spoken.append("%s refused (%s)" % (signer.name, answer.sentence()))  # the estate's words, verbatim; never retried
                continue
            required = body.get("requiredSignatures") or required
            spoken.append("%s counted (%s of %s)" % (signer.name, body.get("signaturesCollected"), required))
            state = body.get("state")
            if state == "applied":
                record["rebound"] = body.get("rebound")
                spoken.append("applied: %s" % self.assert_the_seat_moved(station, founder, pending_tx_id, body, owner, who))
                return "applied", "; ".join(spoken)
            if state == "approved":
                # the count is met and the platform holds the change approved and unapplied — reopened, or held — in the estate's sentence
                spoken.append(str(body.get("sentence")))
                return "approved", "; ".join(spoken)
        return "awaiting", "; ".join(spoken + ["nobody left to sign, and the estate did not report the change applied"])

    def sign_roster_change_as(self, station: str, signer: Person, pending_tx_id: str, who: Any, required: Any) -> Tuple[Answer, Optional[Dict[str, Any]]]:
        """
        One signature, as the signer (Spec 99, item 2): the options road first, whose challenge the estate derives from the binding
        `roster-change:<workspace id>:<pendingTxId>:<issuedAtMs>` | the signer's credential | `roster.change`, then the press with issuedAtMs
        and the passkey's assertion, once and never retried (an assertion cannot be sent twice). Returns the answer and its body where it counted.
        """
        opened = self.request(signer, "POST", T.ROSTER_CHANGE_SIGN_OPTIONS_ROUTE % pending_tx_id, {}, station)
        self.step(station, opened, "200 with options (the challenge the estate derives from %s under the purpose %s) and issuedAtMs" % (
            T.ROSTER_CHANGE_BINDING % ("<workspace id>", pending_tx_id, "<issuedAtMs>"), T.ROSTER_CHANGE_PURPOSE), "answered" if opened.ok else opened.sentence(), {}, signer.name)
        if not opened.ok or not isinstance(opened.json, dict) or not isinstance(opened.json.get("options"), dict):
            return opened, None
        assertion = self.assertion_for(signer, str(opened.json["options"].get("challenge")), station)
        body = {"issuedAtMs": opened.json.get("issuedAtMs"), "response": assertion}
        expected = ("%s's signature counted: signaturesCollected of %s, state awaiting until the count is met, then applied with rebound naming %s's current credential; "
                    "a refusal is judged for Rule 13 and reported in the estate's words, never retried" % (signer.name, required, who))
        signed = self.request(signer, "POST", T.ROSTER_CHANGE_SIGN_ROUTE % pending_tx_id, body, station, retry=False)
        counted = signed.ok and isinstance(signed.json, dict)
        result = ("counted: %s of %s, %s" % (signed.json.get("signaturesCollected"), signed.json.get("requiredSignatures"), signed.json.get("state"))) if counted else self.refusal_judged(signed)
        self.step(station, signed, expected, result, body, signer.name)
        return signed, (signed.json if counted else None)

    @staticmethod
    def refusal_judged(answer: Answer) -> str:
        """A refusal judged for Rule 13 as S10 judges every refusal (`refusal_without_why`): it names what happened and who refused, or it does not; S10 raises the finding."""
        why = refusal_without_why(answer.status, answer.text)
        if why:
            return "refused without saying why (Rule 13, raised by S10): %s — %s" % (why, answer.sentence())
        return "refused, and the refusal says why (Rule 13): %s" % answer.sentence()

    def assert_the_seat_moved(self, station: str, founder: Person, pending_tx_id: str, body: Dict[str, Any], owner: Optional[Person], who: Any) -> str:
        """
        Spec T15 §1, the assertion after the count: the roster changes are read again and the change must read applied, its seat naming the
        owner's current credential in the estate's short form (its first eight characters, `credentialIdShortForm`), as must the signature's
        own `rebound`. A seat that names another credential is a finding in the estate's words; a move asserted is recorded for S6 and S10.
        """
        own = owner.credential_id if owner is not None and owner.signed_in else None
        short_own = T.credential_short_form(own) if own else None
        expected = "the change %s… applied, its seat naming %s's current credential %s (short form %s)" % (
            T.credential_short_form(pending_tx_id), who, last4(own) if own else "(no session to compare with)", short_own)
        answer, view = self.read_roster_changes(station, founder, expected)
        listed = next((c for c in (view.get("changes") or []) if isinstance(c, dict) and str(c.get("pendingTxId")) == pending_tx_id), None) if view else None
        listed_names = ((listed or {}).get("seat") or {}).get("newCredentialId") if listed else None
        rebound_names = (body.get("rebound") or {}).get("newCredentialId") if isinstance(body.get("rebound"), dict) else None
        signers = [str(s.get("name")) for s in body.get("signedBy") or [] if isinstance(s, dict)]
        moved = {"email": str((body.get("rebound") or {}).get("email") or (owner.email if owner else "")).lower(), "key": owner.key if owner else None, "name": who,
                 "pendingTxId": pending_tx_id, "signers": signers, "signer_credentials": [s.get("credentialId") for s in body.get("signedBy") or [] if isinstance(s, dict)],
                 "new_credential": own, "rebound": body.get("rebound"), "roster": (body.get("rebound") or {}).get("rosterName")}
        if own is None:
            self.facts["seats_moved"].append(moved)
            return "the estate reports the seat moved (%s); %s has no session, so the credential was not compared" % (rebound_names, who)
        if listed is not None and listed.get("state") == "applied" and listed_names == short_own and rebound_names == short_own:
            self.facts["seats_moved"].append(moved)
            return "the seat now names %s, %s's current credential (%s), signed by %s" % (short_own, who, last4(own), names_in_words(signers) or "nobody the estate names")
        self.finding(station, "roster change %s…: the seat after the count" % T.credential_short_form(pending_tx_id), None, answer, expected,
                     "the register lists the change %s, its seat naming %s; the signature's answer named %s" % (
                         listed.get("state") if listed else "not at all", listed_names, rebound_names))
        return "the seat did not read as moved: listed %s, naming %s" % (listed.get("state") if listed else "not at all", listed_names)

    def seat_moved_for(self, person: Person) -> Optional[Dict[str, Any]]:
        """The seat S4 moved for this person in this run, or None (Spec T15 §2, §3)."""
        return next((m for m in self.facts.get("seats_moved") or [] if m.get("key") == person.key), None)

    # -- S5 Wallet account ---------------------------------------------------------------
    def station_s5(self) -> Outcome:
        founder = self.founder()
        finished_first = self.finish_the_writes_that_wait("S5", founder)  # Spec T19 §2: the harness never strands its estate
        interview_id, page, answered = self.walk_interview("S5", "wallet_account", founder)
        compiled = self.confirm_and_compile("S5", "wallet_account", interview_id, founder, page)
        wallets = self.request(founder, "GET", "/v1/aer360/wallets", None, "S5")
        self.step("S5", wallets, "the Wallets register with the operating account, or the register's own absence sentence",
                  "answered" if wallets.ok else wallets.sentence(), None, founder.name)
        self.facts["wallets"] = wallets.json if isinstance(wallets.json, dict) else None
        view = self.read_journey("S5", founder)
        current = view.get("currentStage")
        current_id = next((s.get("id") for s in view.get("stages") or [] if s.get("current")), None)
        charter = compiled.get("charter") or {}
        # Spec T35 group 2: the register is reported from the register and the holdings at the close from the close, each in its own words. Until
        # this spec the line said "the Wallets register lists …" of the close's matches, so a close that held nothing read as a register of no wallets.
        register_said, close_said, close_holds_none = self.register_and_close_words(wallets.json if wallets.ok else None)
        if close_holds_none is not None:
            count, close_date = close_holds_none
            self.finding("S5", "the register lists wallets and the close holds none of them", None, wallets,
                         "the close of %s holding at least one of the %d wallet(s) the register lists: the Wallets room reads the register and the latest complete "
                         "close in one answer, and a wallet the estate registered is read by the close (a wallet created after a close is counted at the next one)" % (close_date, count),
                         "the register lists %d wallet(s) and the answer of the close of %s holds none of them" % (count, close_date))
        limit_said = self.person_limit_written_words(compiled)
        detail = "wallet account: %d questions answered, charter compiled (%s, purpose %s, per payment hold %s cents, daily %s cents, destinations %s%s); %s; %s; journey stage %s of %s (%s)" % (
            answered, charter.get("name"), charter.get("purpose"), (charter.get("amountsUsdCents") or {}).get("holdOverPerTx"),
            (charter.get("amountsUsdCents") or {}).get("dailyTotal"), charter.get("whitelistMode"), ("; %s" % limit_said) if limit_said else "",
            register_said, close_said, current, view.get("stageCount"), current_id)
        # Spec T13 §1 and §2: S5 ends by giving the estate its funding wallet, and funding it from the faucet as the founder would
        funding_said, wallet_failed = self.give_the_estate_its_funding_wallet("S5", founder)
        detail += "; %s; %s" % (funding_said, self.fund_the_wallet_from_the_faucet("S5", founder))
        # Spec T21 §5: having read Harness Holdings' funding wallet, S5 writes it down for the corridor harness — the one file
        # of this kind, {address, chain, keyId, readAt}, beside the passkeys, mode 0600. No key of any wallet is in it.
        wallet_read = self.facts.get("funding_wallet")
        if isinstance(wallet_read, dict) and wallet_read.get("address"):
            detail += "; written down at %s for the corridor harness (Spec T21)" % self.write_funding_wallet_file(wallet_read)
        if finished_first != "no write waits for approvals":
            detail = "before it, %s; %s" % (finished_first, detail)
        finished_wanting = [p["said"] for r in self.facts["finished_before_s5"] for p in r.get("problems") or []]
        if finished_wanting:
            return Outcome("S5", FAIL, detail + "; the finish answered wrongly: " + "; ".join(finished_wanting))
        if not isinstance(current, int) or current < 3:
            return Outcome("S5", FAIL, detail + "; expected stage 3 of %d, working_the_sandbox" % JOURNEY_STAGE_COUNT)
        if current > 3:
            detail += " (beyond stage 3: this estate had walked further before this run)"
        if wallet_failed or close_holds_none is not None:
            return Outcome("S5", FAIL, detail)
        return Outcome("S5", PASS, detail)

    def wallet_principal(self) -> Principal:
        """
        Whom this runner names as the principal of a wallet it bears (Spec T35; the estate's Spec AER360-PRINCIPAL-1: "one seated Level 1
        person", by work email). At Harness Holdings, Ben Signatory (A.WALLET_PRINCIPAL), whom S4 seats before S5 presses. At Harness
        Treasury nobody but its founder is ever brought in, so the one person there is the founder under the address that estate is opened
        under (T.TREASURY["email"], which the estate attributes to her key) — the builder's reading, taken without an answer: the Treasury's
        roster is in none of the reference files, and its funding wallet already stands on production, so no press there names anybody today.
        """
        if self.estate.get("company") == T.TREASURY["company"]:
            return Principal("%s (%s)" % (self.people[A.FOUNDER].name, T.TREASURY["short"]), T.TREASURY["email"])
        person = self.people[A.WALLET_PRINCIPAL]
        return Principal(person.name, person.email)

    @staticmethod
    def wallet_principal_words(row: Optional[Dict[str, Any]]) -> str:
        """A wallet's principal and successor as the register's row states them to a Level 1 reader (wire.ts RegisterWalletView.principal; Spec AER360-PRINCIPAL-1), in words."""
        principal = (row or {}).get("principal")
        if not isinstance(principal, dict):
            return "the register's row states no principal (a reader below Level 1, or an estate before Spec AER360-PRINCIPAL-1)"
        named = principal.get("name") or principal.get("email")
        if not named:
            return "the register records no principal for it (a wallet born before the principal was recorded; the Policy Interview's chapter asks it)"
        successor = principal.get("successorName") or principal.get("successorEmail")
        return "the register records its principal as %s%s, successor %s" % (
            named, (" (%s)" % principal.get("email")) if principal.get("name") and principal.get("email") else "", successor or A.SUCCESSOR_NOT_YET_DECIDED_WORDS)

    @staticmethod
    def register_and_close_words(view: Any) -> Tuple[str, str, Optional[Tuple[int, str]]]:
        """
        Spec T35 group 2: GET /v1/aer360/wallets answers two things beside each other (routes/aer360.ts at 096ae1c9) — `register`, the wallets the
        estate registered at their birth, whatever any close read; and `answer`, what the latest complete close held, null where no close has
        completed — and each is said in its own words: the register's count and rows from the register, the holdings at the close from the
        close, with its date. Returns the two sentences and, where the register lists wallets and the close's answer holds none of them, the
        register's count and the close's date: that is a finding, which S5 files.
        """
        if not isinstance(view, dict):
            return "the Wallets register: not read", "the holdings at the close: not read", None
        register = view.get("register") if isinstance(view.get("register"), dict) else None
        rows = [w for w in ((register or {}).get("wallets") or []) if isinstance(w, dict)]
        if register is None:
            register_said = "the Wallets register: the answer carries no register"
        elif not rows:
            register_said = "the Wallets register lists no wallet (walletCount %s)" % register.get("walletCount")
        else:
            register_said = "the Wallets register lists %d wallet(s): %s" % (len(rows), ", ".join(
                "%s %s%s" % (w.get("walletNumber"), w.get("name"), " (the funding wallet)" if w.get("funding") else "") for w in rows))
        answer = view.get("answer")
        if not isinstance(answer, dict):
            return register_said, "the holdings at the close: no close to read — %s" % (view.get("absence") or "the answer carries neither a close nor a sentence for its absence"), None
        matches = [m for m in (answer.get("matches") or []) if isinstance(m, dict)]
        close_date = str(answer.get("closeDate"))
        close_said = "the holdings at the close of %s: %s" % (close_date, ("%d wallet(s) — %s" % (len(matches), ", ".join(
            "%s %s" % (m.get("walletNumber"), m.get("walletName")) for m in matches))) if matches else "the close's answer holds no wallet")
        held = {str(m.get("walletId")) for m in matches}
        if rows and not any(str(w.get("walletId")) in held for w in rows):
            return register_said, close_said, (len(rows), close_date)
        return register_said, close_said, None

    def person_limit_written_words(self, compiled: Dict[str, Any]) -> str:
        """
        Spec T35 group 5: whether this run's wallet-account charter was written with the limit for a named person — the Account Creation
        Interview served PN2 and took the book's entry, and the compile answered the charter written. Kept in facts for S7p-1 and S7p-2, and said
        in S5's line. How the compiled charter carries it is printed where the charter names the person, and matched against nothing: the
        charter's field is the compiler's own, which is not among the reference files.
        """
        answered = next((value for qid, value, _, _ in self.facts["answers"]["wallet_account"] if qid == "PN2"), None)
        entries = [e for e in ((answered or {}).get("entries") or []) if isinstance(e, dict) and str(e.get("email") or "").strip()]
        record: Dict[str, Any] = {"written": False, "entries": entries, "account": (compiled.get("charter") or {}).get("name"), "said": ""}
        self.facts["person_limit"] = record
        if not entries:
            record["said"] = "no limit for a named person was answered in this run's Account Creation Interview (PN1 %s)" % json.dumps(
                next((value.get("choice") for qid, value, _, _ in self.facts["answers"]["wallet_account"] if qid == "PN1"), None))
            return ""
        record["written"] = True
        carried = [text for text in T.deep_strings(compiled.get("charter") or {}) if any(str(e.get("email")).lower() in text.lower() for e in entries)]
        record["said"] = "a limit for %s recorded on %s: at most US$%s in one payment%s" % (
            ", ".join(str(e.get("email")) for e in entries), record["account"], entries[0].get("perPayment"),
            (", US$%s in one day" % entries[0].get("dailyTotal")) if str(entries[0].get("dailyTotal") or "").strip() else ", no figure for a day")
        return "%s (PN2; the compiled charter %s)" % (record["said"], "names the person" if carried else "does not name the person in any string the harness can read")

    # -- S5's tail: the funding wallet and the faucet (Spec T13) -----------------------------------
    def give_the_estate_its_funding_wallet(self, station: str, founder: Person) -> Tuple[str, bool]:
        """
        Spec T13 §1. GET /v1/workspace first: a wallet already born is reported and never pressed for again, so
        FUNDING_WALLET_ALREADY_BORN is never met. Where `fundingWalletAbsence` stands, the founder presses: the options road
        answers the challenge the estate derives from `funding-wallet:<workspace id>:<issuedAtMs>` under the purpose
        `workspace.funding_wallet`, the passkey signs it, and POST /v1/workspace/funding-wallet carries issuedAtMs and the
        assertion — once, never retried, because an assertion cannot be sent twice. The workspace is read again and the line says
        "funding wallet: <address> on <home stack>, key <id>". A refusal is told in the estate's words — WALLET_BIRTH_REFUSED
        carries the gateway's sentence; GATEWAY_UNAVAILABLE is a fault — and S5 fails naming it. An estate before Spec 98, whose
        workspace answers neither field, has no press to make; that is reported and S5 is not failed for it.
        Returns the line and whether S5 fails.
        """
        workspace = self.request(founder, "GET", "/v1/workspace", None, station)
        self.step(station, workspace, "the workspace with fundingWallet (address, keyId, homeStack, bornAt, sentence) or fundingWalletAbsence (Spec 98)",
                  "answered" if workspace.ok else workspace.sentence(), None, founder.name)
        self.facts["workspace"] = workspace.json if isinstance(workspace.json, dict) else None
        if not workspace.ok or not isinstance(workspace.json, dict):
            return "funding wallet: not read — GET /v1/workspace answered %s" % workspace.sentence(), True
        wallet = workspace.json.get("fundingWallet")
        absence = workspace.json.get("fundingWalletAbsence")
        if isinstance(wallet, dict) and wallet.get("address"):
            self.facts["funding_wallet"] = wallet
            # Spec T35 group 2: nobody is named at a wallet already born; the line says whom the register records as its principal, where this run read the register
            register = (self.facts.get("wallets") or {}).get("register") if isinstance(self.facts.get("wallets"), dict) else None
            rows = [w for w in ((register or {}).get("wallets") or []) if isinstance(w, dict)] if isinstance(register, dict) else []
            row = next((w for w in rows if w.get("funding")), None)
            return "%s (already born; not pressed for again%s)" % (self.funding_wallet_words(wallet), ("; %s" % self.wallet_principal_words(row)) if row is not None else ""), False
        if "fundingWallet" not in workspace.json and "fundingWalletAbsence" not in workspace.json:
            said = ("funding wallet: the workspace answers neither fundingWallet nor fundingWalletAbsence — an estate before AER 360 Spec 98, "
                    "with no press for a funding wallet; sourceAccount %s" % json.dumps(workspace.json.get("sourceAccount")))
            self.note(station, said)
            return said, False
        self.facts["funding_wallet_absence"] = absence
        # Spec T35 group 2 (the estate's Spec AER360-PRINCIPAL-1, "the two presses"): the press names the wallet's principal, one seated Level 1 person, by
        # their work email, on both of its steps, and names no successor ("not yet decided" by default). The run of 13 December named nobody and S5s was
        # refused WALLET_PRINCIPAL_REQUIRED at the options road.
        principal = self.wallet_principal()
        named = {A.PRINCIPAL_EMAIL_FIELD: principal.email}
        principal_words = "principal %s (%s) named at the press, no successor named" % (principal.name, principal.email)
        options = self.request(founder, "POST", FUNDING_WALLET_OPTIONS_ROUTE, dict(named), station)
        self.step(station, options, "200 with options (the challenge the estate derives from %s under the purpose %s) and issuedAtMs; the press names the wallet's principal, %s, "
                  "and no successor (Spec AER360-PRINCIPAL-1); a press naming nobody is refused %s" % (
                      FUNDING_WALLET_BINDING % ("<workspace id>", "<issuedAtMs>"), FUNDING_WALLET_PURPOSE, principal.email, A.WALLET_PRINCIPAL_REQUIRED),
                  "answered" if options.ok else options.sentence(), dict(named), founder.name)
        if not options.ok or not isinstance(options.json, dict) or not isinstance(options.json.get("options"), dict):
            self.facts["funding_press"] = {"route": FUNDING_WALLET_OPTIONS_ROUTE, "status": options.status, "answer": options.sentence(),
                                           "refusal_code": (options.refusal or {}).get("code") if options.refusal else None}
            return "funding wallet: not born — the options road answered %s (%s)" % (options.sentence(), principal_words), True
        challenge = str(options.json["options"].get("challenge"))
        body = dict(named, issuedAtMs=options.json.get("issuedAtMs"), response=self.assertion_for(founder, challenge, station))
        pressed = self.request(founder, "POST", FUNDING_WALLET_ROUTE, body, station, retry=False)
        self.step(station, pressed, "200: born true, fundingWallet {address, keyId, homeStack, bornAt, sentence}; a refusal in the estate's words "
                  "(%s carries the gateway's sentence; %s is a fault)" % (WALLET_BIRTH_REFUSED, GATEWAY_UNAVAILABLE),
                  "born" if pressed.ok else pressed.sentence(), body, founder.name)
        refusal = pressed.refusal or {}
        code = refusal.get("code") if pressed.refusal else None
        detail_of_refusal = refusal.get("detail") if isinstance(refusal.get("detail"), dict) else {}
        self.facts["funding_press"] = {"route": FUNDING_WALLET_ROUTE, "status": pressed.status, "issuedAtMs": body["issuedAtMs"],
                                       "answer": pressed.json if pressed.ok and isinstance(pressed.json, dict) else pressed.sentence(),
                                       "refusal_code": code, "gateway_said": detail_of_refusal.get("gatewaySaid")}
        if not pressed.ok:
            kind = "a fault" if code == GATEWAY_UNAVAILABLE else "refused"
            return "funding wallet: not born — %s: %s" % (kind, pressed.sentence()), True
        pressed_wallet = pressed.json.get("fundingWallet") if isinstance(pressed.json, dict) and isinstance(pressed.json.get("fundingWallet"), dict) else {}
        again = self.request(founder, "GET", "/v1/workspace", None, station)
        self.step(station, again, "the workspace with the funding wallet just born: %s" % self.funding_wallet_words(pressed_wallet),
                  "answered" if again.ok else again.sentence(), None, founder.name)
        self.facts["workspace"] = again.json if isinstance(again.json, dict) else self.facts["workspace"]
        read_back = again.json.get("fundingWallet") if again.ok and isinstance(again.json, dict) else None
        if not isinstance(read_back, dict) or not read_back.get("address"):
            self.finding(station, "the funding wallet read back after the press", {"issuedAtMs": body["issuedAtMs"], "response": "<assertion>"}, again,
                         "fundingWallet carrying the address the press answered (%s)" % pressed_wallet.get("address"),
                         "GET /v1/workspace after the press answers %s" % (again.sentence() if not again.ok else json.dumps(
                             {k: again.json.get(k) for k in ("fundingWallet", "fundingWalletAbsence")}, ensure_ascii=False)))
            self.facts["funding_wallet"] = pressed_wallet or None
            return "%s — the press answered born and the workspace read back does not carry it" % self.funding_wallet_words(pressed_wallet), True
        if pressed_wallet.get("address") and str(pressed_wallet["address"]).lower() != str(read_back["address"]).lower():
            self.finding(station, "the funding wallet read back after the press", None, again, "the address the press answered, %s" % pressed_wallet["address"],
                         "the workspace reads back %s" % read_back["address"])
        self.facts["funding_wallet"] = read_back
        return "%s (born by this run's press; %s)" % (self.funding_wallet_words(read_back), principal_words), False

    def funding_wallet_file(self) -> str:
        """Where S5 writes the funding wallet down for the corridor harness (Spec T21 §5): ~/.aer360-harness/<estate>/funding-wallet.json."""
        return os.path.join(self.estate_dir, FUNDING_WALLET_FILE)

    def write_funding_wallet_file(self, wallet: Dict[str, Any]) -> str:
        """
        Spec T21 §5: the one change allowed in this file. The address as the workspace states it, the chain (the estate's own
        word for it is `homeStack`), the key's id and the moment it was read; no key, no secret, mode 0600 beside the passkeys.
        """
        path = self.funding_wallet_file()
        PK.write_private(path, {"address": wallet.get("address"), "chain": wallet.get("homeStack"), "keyId": wallet.get("keyId"),
                                "readAt": now_iso()})
        return path

    @staticmethod
    def funding_wallet_words(wallet: Dict[str, Any]) -> str:
        """The spec's line, funding wallet: <address> on <home stack>, key <id>; a record naming no stack says so, as the estate's own sentence does."""
        stack = wallet.get("homeStack")
        return "funding wallet: %s on %s, key %s" % (wallet.get("address"), stack if stack else "a stack the record does not name", wallet.get("keyId"))

    @staticmethod
    def outside_sentence(answer: Answer) -> str:
        """What a road that is not the estate's answered: a fault's words at status 0, else the status and the body verbatim."""
        if answer.status == 0:
            return "could not be reached: %s" % answer.text
        return "HTTP %d: %s" % (answer.status, answer.text[:300] or "<empty>")

    def read_native_balance(self, station: str, founder: Person, address: str) -> Tuple[Optional[int], str]:
        """
        Spec T13 §2: the funding wallet's native balance on the AEREDIUM testnet, in wei. The estate offers a browser no live
        balance of its funding wallet (routes/*.ts carry no such road; GET /v1/aer360/wallets is the daily close's record, in the
        base currency), so the chain's public RPC named in the faucet record is read — eth_getBalance, as the corridor reads a
        chain. A fault is reported in the RPC's own words and answers None: the harness never invents a balance.
        """
        body = {"jsonrpc": "2.0", "id": 1, "method": "eth_getBalance", "params": [address, "latest"]}
        answer = self.request_outside(founder.name, "POST", T.TESTNET_RPC_URL, body, station)
        self.step(station, answer, "a hex quantity: the funding wallet's native balance in wei on %s (chain %d, %s); a fault is reported and the faucet is not asked" % (
            T.TESTNET_NAME, T.TESTNET_CHAIN_ID, T.NATIVE_COIN), "answered" if answer.ok else self.outside_sentence(answer), body, founder.name)
        if answer.status == 0:
            return None, "the RPC at %s could not be reached: %s" % (T.TESTNET_RPC_URL, answer.text)
        parsed = answer.json
        if not isinstance(parsed, dict):
            return None, "the RPC at %s answered HTTP %d without JSON: %s" % (T.TESTNET_RPC_URL, answer.status, answer.text[:200] or "<empty>")
        if parsed.get("error") is not None:
            return None, "the RPC at %s refused eth_getBalance: %s" % (T.TESTNET_RPC_URL, json.dumps(parsed["error"], ensure_ascii=False))
        result = parsed.get("result")
        if not isinstance(result, str) or not result.startswith("0x"):
            return None, "the RPC at %s answered %r for eth_getBalance, which is not a hex quantity" % (T.TESTNET_RPC_URL, result)
        try:
            wei = int(result, 16)
        except ValueError:
            return None, "the RPC at %s answered %r for eth_getBalance, which is not a number" % (T.TESTNET_RPC_URL, result[:80])
        return wei, "%s %s (%d wei) read from %s" % (T.coin_amount(wei), T.NATIVE_COIN, wei, T.TESTNET_RPC_URL)

    def fund_the_wallet_from_the_faucet(self, station: str, founder: Person) -> str:
        """
        Spec T13 §2: with the wallet present and its native balance below GAS_FLOOR_SEAR, the wallet's address is POSTed to the
        faucet as JSON {"address": …}, exactly as the faucet page does, once per run, and the answer is reported verbatim — paid
        and tx_hash, or the faucet's own refusal sentence. Never twice in one run; never on a balance the harness did not read.
        This is gas only: what the payments move is S7's question.
        """
        wallet = self.facts.get("funding_wallet")
        if not isinstance(wallet, dict) or not wallet.get("address"):
            return "faucet: not asked — the estate has no funding wallet to fund"
        if self.facts.get("faucet") is not None:
            return "faucet: asked once already in this run — %s" % self.facts["faucet"]["said"]
        address = str(wallet["address"])
        wei, balance_said = self.read_native_balance(station, founder, address)
        self.facts["gas_balance"] = {"wei": wei, "said": balance_said, "address": address}
        if wei is None:
            self.note(station, "gas: %s; the faucet was not asked, because the harness never invents a balance" % balance_said)
            return "gas: %s; the faucet was not asked (the harness never invents a balance)" % balance_said
        if wei >= T.GAS_FLOOR_WEI:
            return "gas: %s, at or above %s %s; the faucet was not asked" % (balance_said, T.GAS_FLOOR_SEAR, T.NATIVE_COIN)
        body = {"address": address}
        answer = self.request_outside("%s (at the faucet page)" % founder.name, "POST", T.FAUCET_REQUEST_URL, body, station)
        said = self.faucet_words(answer)
        self.step(station, answer, "paid true and tx_hash (%s %s), or the faucet's own refusal sentence — verbatim, once per run (its limits: %s)" % (
            T.FAUCET_PAYS_SEAR, T.NATIVE_COIN, T.FAUCET_LIMITS), said, body, "%s (at the faucet page)" % founder.name)
        self.facts["faucet"] = {"status": answer.status, "answer": answer.json if isinstance(answer.json, dict) else answer.text, "said": said, "address": address, "at": now_iso()}
        return "gas: %s, below %s %s; %s" % (balance_said, T.GAS_FLOOR_SEAR, T.NATIVE_COIN, said)

    @staticmethod
    def faucet_words(answer: Answer) -> str:
        """
        The faucet's answer in its own words, read as its page reads them (aeredium/faucet, internal/faucet/server_manual.go:
        handleRequest and autoPayRequest): ok and paid with tx_hash; ok and queued where a send failed and the row waits for the
        admin queue; ok alone in manual mode; else `error`, the faucet's plain-language reason, at its status.
        """
        if answer.status == 0:
            return "the faucet could not be reached: %s" % answer.text
        body = answer.json if isinstance(answer.json, dict) else None
        if body is not None and answer.ok and body.get("ok") is True:
            if body.get("paid") is True and body.get("tx_hash"):
                return "the faucet paid: paid true, tx_hash %s%s" % (body["tx_hash"], (", times_paid %s" % body["times_paid"]) if "times_paid" in body else "")
            return "the faucet saved the request without paying (%s): %s" % ("queued for its admin queue" if body.get("queued") else "manual mode", json.dumps(body, ensure_ascii=False))
        if body is not None and body.get("error"):
            return "the faucet refused (HTTP %d): %s" % (answer.status, body["error"])
        return "the faucet answered HTTP %d: %s" % (answer.status, answer.text[:300] or "<empty>")

    def funding_summary_lines(self) -> List[str]:
        """Spec T13 §5: the report's summary names the funding wallet, so the faucet and the asset can be checked by eye."""
        wallet = self.facts.get("funding_wallet")
        press = self.facts.get("funding_press")
        lines: List[str] = []
        if isinstance(wallet, dict) and wallet.get("address"):
            lines.append("%s (GET /v1/workspace; %s/address/%s)." % (self.funding_wallet_words(wallet).replace("funding wallet:", "Funding wallet:", 1), T.TESTNET_EXPLORER_URL, wallet["address"]))
        elif self.facts.get("funding_wallet_absence"):
            lines.append("Funding wallet: none — %s%s" % (self.facts["funding_wallet_absence"],
                                                        (" The press answered %s." % press["answer"]) if isinstance(press, dict) and not isinstance(press.get("answer"), dict) else ""))
        else:
            lines.append("Funding wallet: not read in this run.")
        gas = self.facts.get("gas_balance")
        faucet = self.facts.get("faucet")
        if isinstance(gas, dict):
            lines.append("Gas: %s%s" % (gas["said"], ("; %s." % faucet["said"]) if isinstance(faucet, dict) else "; the faucet was not asked."))
        treasury = self.facts.get("treasury")
        if isinstance(treasury, dict) and treasury.get("address"):
            lines.append("Harness Treasury: funding wallet %s — the float Bear funds with %s on %s, once; it pays Harness Holdings' shortfall through the estate's own road, and the harness holds no key for it (Spec T14)." % (
                treasury["address"], T.PAYMENT_ASSET, T.PAYEE_CHAIN))
        asset_line = "The asset: the three payments together need %s of %s; Harness Treasury pays Harness Holdings the shortfall through the estate's own road (Spec T14); the harness never mints the asset and holds no key." % (
            self.payments_need()[1], T.PAYMENT_ASSET)
        if T.pays_a_real_chain():
            # Spec T24: on a real chain every payment goes to the owner's own wallet, named here where it was read
            owner = self.facts.get("owner_payee")
            asset_line += " On %s every payment goes to %s%s, read from ~/.aer360-harness/%s and never from the repository; the book there is one dollar in all (Spec T24)." % (
                T.PAYEE_CHAIN, T.OWNER_WALLET_WORDS, (", %s" % owner) if owner else "", T.PAYEE_ENV_FILE)
        lines.append(asset_line)
        # Spec T29: the Solana road — the two wallets, the payee and the payment's signature, beside the EVM facts above
        solana = self.facts.get("solana") or {}
        wallets = solana.get("wallets") or []
        if wallets:
            payment = solana.get("payment") if isinstance(solana.get("payment"), dict) else None
            if solana.get("closed"):
                paid = "the road is closed, said by name: %s" % T.SOLANA_REFUSAL_SENTENCES[T.SOLANA_ROAD_CLOSED]
            elif payment is None:
                paid = "no SOL payment this run"
            elif payment.get("landed"):
                paid = "the SOL payment of %s landed: signature %s, slot %s" % (payment.get("amount"), payment.get("tx_hash"), payment.get("slot"))
            else:
                paid = "the SOL payment did not land: %s" % (payment.get("failure") or payment.get("said"))
            lines.append("Solana (Spec T29): wallet %s at %s pays; %s; %s. The payee is the harness's own second Solana wallet, never an address outside the estate (the owner's ruling of 29 October 2026)." % (
                wallets[0].get("walletNumber"), wallets[0].get("address"),
                ("wallet %s at %s is its payee" % (wallets[1].get("walletNumber"), wallets[1].get("address"))) if len(wallets) > 1 else "no second wallet stands", paid))
        elif solana.get("skipped"):
            lines.append("Solana (Spec T29): %s" % (T.SOLANA_SKIPPED_SENTENCE % solana["skipped"]))
        # Spec T32: the Bitcoin holding — the address the estate shows, for a person; or why the Bitcoin stations were skipped, counted as skipped
        lines.extend(self.bitcoin_summary_lines())
        # Spec T35: the estate's state by its name and its limit for one transaction, the limit recorded for a named person, and the new stations skipped by name
        lines.extend(self.todays_estate_summary_lines())
        return lines

    def todays_estate_summary_lines(self) -> List[str]:
        """
        Spec T35: the report's summary for today's estate — the state as a person reads it, with the stored value of the realm named as the stored
        value, and the estate's own limit for one transaction; the limit this run's charter records for a named person, and what recording it
        changes; and the stations of this spec that were skipped by name, counted as skipped and never as passed.
        """
        lines: List[str] = []
        realm = self.workspace_realm()
        if realm is not None:
            lines.append("The estate's state (Spec T35): %s; %s. The harness's own bound stands beside it, untouched: no run pays more than one dollar in all (Spec T24)." % (
                A.realm_words(realm), self.estate_limit()[1]))
        record = self.facts.get("person_limit")
        if isinstance(record, dict) and record.get("written"):
            lines.append("A named person's limit (Spec T35): %s. From the first run that wrote it, AER 360 refuses from the funding wallet every payment that person enters "
                         "above it, and every payment entered under a sign-in that no invitation names, the founder's first key among them (the estate's Spec AER360-PLAIN-2, item 6)." % record["said"])
        skipped = [o.station for o in self.outcomes if o.station in self.TODAY_STATION_IDS and o.outcome == SKIPPED]
        if skipped:
            lines.append("Stations of Spec T35 skipped by name, counted as skipped and never as passed: %d (%s)." % (len(skipped), ", ".join(skipped)))
        return lines

    @staticmethod
    def payments_need() -> Tuple[str, str]:
        """What the three payments need together: the plain total of the asset, and the same figure as US dollars (USDC is the dollar-pegged asset, Spec T11 §4)."""
        total = T.payments_total([p.amount for p in A.payments()], T.ASSET_DECIMALS[T.PAYMENT_ASSET])
        return total, usd(int(T.minor_units(total, 2)))

    # -- the write that waits for approvals (Spec T19; AER 360 Spec 109): S5's head, and S14 -------------------------------
    def read_ceremonies(self, station: str, who: Person, expected: str) -> Tuple[Answer, Optional[List[Dict[str, Any]]]]:
        """GET /v1/onboarding/ceremonies as this person (Spec 109, item 3): every write of the estate that waits, as the caller may read and sign it; recorded as read."""
        answer = self.request(who, "GET", T.ONBOARDING_CEREMONIES_ROUTE, None, station)
        body = answer.json if answer.ok and isinstance(answer.json, dict) else None
        listed = body.get("ceremonies") if body is not None else None
        views = [v for v in listed if isinstance(v, dict)] if isinstance(listed, list) else None
        if views is not None:
            result = "%d write(s) waiting%s" % (len(views), (": " + "; ".join(self.ceremony_words(v) for v in views)) if views else "")
        else:
            result = answer.sentence()
        self.step(station, answer, expected, result, None, who.name)
        if views is not None:
            self.facts["ceremonies"] = {"station": station, "who": who.name, "ceremonies": views}
        return answer, views

    def finish_the_writes_that_wait(self, station: str, founder: Person) -> str:
        """
        Spec T19 §2: the harness never strands its estate. Before S5 walks its own wallet-account interview, every wallet-account interview
        the estate hands back `awaiting_approvals` — listed by GET /v1/onboarding/ceremonies (Spec 109) — is finished here: the people the
        ceremony names as able sign it, a lapsed ceremony has the founder press Finish the write first; or the station stops with
        "FAILED — prerequisite: <name> stands awaiting approvals and could not be finished". The estate's start road hands back the
        interview in flight, so a waiting one an earlier run left is the one S5 would otherwise be handed, and no wallet account is
        started twice. An estate before Spec 109 has no such door; that is noted and S5 walks on. Returns the line.
        """
        answer, views = self.read_ceremonies(station, founder, "every write of the estate that waits for approvals (Spec 109): a wallet-account interview standing %s is "
                                             "finished here before %s walks its own; a fresh estate lists none" % (T.INTERVIEW_AWAITING_APPROVALS, station))
        if views is None:
            if self.route_not_found(answer):
                said = ("the estate has no door onto the writes that wait (%s answered %s): an estate before AER 360 Spec 109, so nothing was finished" % (
                    T.ONBOARDING_CEREMONIES_ROUTE, answer.sentence()))
                self.note(station, said)
                return said
            raise StationStop("GET %s answered %s" % (T.ONBOARDING_CEREMONIES_ROUTE, answer.sentence()))
        waiting = [v for v in views if v.get("interviewType") == "wallet_account"]
        if not waiting:
            return "no write waits for approvals"
        said: List[str] = []
        for view in waiting:
            name = T.account_name_of_list(view.get("listName"))
            record = self.finish_awaiting(station, view, founder)
            self.facts["finished_before_s5"].append(record)
            said.append("%s stood awaiting approvals from an earlier run and was finished first: %s" % (name, record["said"]))
            if not record["written"]:
                raise StationStop(record["said"], prerequisite="%s stands awaiting approvals and could not be finished" % name)
        return "; ".join(said)

    def press_finish_the_write(self, station: str, founder: Person, interview_id: str, expected: str) -> Answer:
        """Finish the write (POST …/compile) as the author, on an interview that waits: it asks the platform again and signs nothing (Spec 109, item 3)."""
        pressed = self.request(founder, "POST", "/v1/onboarding/interviews/%s/compile" % interview_id, {}, station)
        waiting = self.write_that_waits(pressed)
        if waiting is not None:
            result = "the write waits: %s" % self.ceremony_words(self.first_ceremony_of(waiting))
        else:
            result = "compiled and written" if pressed.ok else pressed.sentence()
        self.step(station, pressed, expected, result, {}, founder.name)
        return pressed

    def finish_awaiting(self, station: str, view: Dict[str, Any], founder: Person, second_press: bool = False) -> Dict[str, Any]:
        """
        Spec T19 §1 and §2: one write that waits, finished. The people the ceremony names as able (`maySign`) sign it in the list's order,
        each under their own passkey (`sign_interview_ceremony_as`), until the estate answers `written` — the signature that meets the count
        finishes the write as the presser (Spec 109, item 4). A ceremony listed expired or closed has the founder press Finish the write
        first, which opens a new one (or finishes the write where the platform applied the list); one listed approved is finished by that
        press too: Finish the write asks the platform again and signs nothing. Where `second_press` is set (S14), the first person to count
        presses once more and the estate's APPROVER_ALREADY_SIGNED is recorded — a second signature counted is a finding. Every refusal is
        judged for Rule 13 as S10 judges them and reported in the estate's words, never retried; a person the list names for whom the
        harness holds no session is named and passed over. Returns the record: the presses, who counted, whether the write finished, the line.
        """
        interview_id = str(view.get("interviewId"))
        name = T.account_name_of_list(view.get("listName"))
        record: Dict[str, Any] = {"interviewId": interview_id, "name": name, "pendingTxId": view.get("pendingTxId"), "state_found": view.get("state"),
                                  "pressed_first": None, "presses": [], "signed": [], "second_press": None, "written": False, "finished_by": None, "problems": [], "said": ""}
        spoken: List[str] = []
        if view.get("state") in ("expired", "closed", "approved"):
            view, done = self.press_finish_the_write_first(station, view, founder, record, spoken)
            if done:
                return record
        state = view.get("state")
        if state != "awaiting":
            record["said"] = "; ".join(spoken + ["the ceremony reads %s, so there is nothing to sign" % state])
            return record
        pending_tx_id = str(view.get("pendingTxId"))
        for named in list(view.get("maySign") or []):
            person = self.person_named(named)
            if person is None:
                spoken.append("%s is named as able and is not a person of the harness" % named)
                continue
            if not person.signed_in:
                spoken.append("%s is named as able and has no session to sign with" % person.name)
                continue
            answer, body = self.sign_interview_ceremony_as(station, person, interview_id, pending_tx_id, view)
            record["presses"].append(self.press_record(person, answer, body))
            if body is None:
                spoken.append("%s: %s" % (person.name, self.refusal_judged(answer) if answer.status >= 400 else answer.sentence()))
                continue
            record["signed"].append(person.name)
            if body.get("state") == "written":
                record.update(written=True, finished_by=person.name)
                spoken.append("%s counted and the write finished on their signature" % person.name)
                break
            # THE ANSWER IS JUDGED AGAINST WHAT WAS EXPECTED (Spec T19 §1): one more signature than before the press, and the presser's own read saying so
            before_count = view.get("signaturesCollected") or 0
            answered = self.first_ceremony_of(body)
            if answered.get("signaturesCollected") != before_count + 1:
                self.wait_problem(station, record, "%s's signature: the count" % person.name, answer, "signaturesCollected %d, one more than the %d before the press" % (before_count + 1, before_count),
                                  "signaturesCollected %s" % json.dumps(answered.get("signaturesCollected")))
            if answered.get("callerHasSigned") is not True:
                self.wait_problem(station, record, "%s's signature: callerHasSigned" % person.name, answer, "callerHasSigned true: the platform's record now carries %s's signature (Spec 109, item 4)" % person.name,
                                  "callerHasSigned %s" % json.dumps(answered.get("callerHasSigned")))
            view = answered
            spoken.append("%s counted (%s of %s)" % (person.name, view.get("signaturesCollected"), view.get("requiredSignatures")))
            if second_press and record["second_press"] is None:
                again, again_body = self.sign_interview_ceremony_as(station, person, interview_id, pending_tx_id, view, second=True)
                code = (again.refusal or {}).get("code") if again.refusal else None
                record["presses"].append(dict(self.press_record(person, again, again_body), second=True))
                record["second_press"] = {"who": person.name, "status": again.status, "counted": again_body is not None, "refusal_code": code}
                probe = "a second press by %s on the ceremony %s…" % (person.name, T.credential_short_form(pending_tx_id))
                expected = "409 %s: the platform's record carries the signature and counts each signatory once (Spec 109, item 4)" % APPROVER_ALREADY_SIGNED
                if again_body is not None:
                    self.wait_problem(station, record, probe, again, expected, "the second press was counted: %s" % json.dumps({k: again_body.get(k) for k in ("state", "interviewId")}, ensure_ascii=False))
                    spoken.append("%s's second press counted again — a second press must count nothing (finding)" % person.name)
                elif code != APPROVER_ALREADY_SIGNED:
                    self.wait_problem(station, record, probe, again, expected, "refused as %s, not %s: %s" % (code, APPROVER_ALREADY_SIGNED, again.sentence()))
                    spoken.append("%s's second press: %s — refused, but not as %s (finding)" % (person.name, self.refusal_judged(again), APPROVER_ALREADY_SIGNED))
                else:
                    spoken.append("%s's second press: %s" % (person.name, self.refusal_judged(again)))
            if view.get("state") == "approved":
                break
        if not record["written"] and view.get("state") == "approved":
            pressed = self.press_finish_the_write(station, founder, interview_id, "200: the count is met and the write finishes on the author's press, the platform applying the approved list (Spec 109, item 5)")
            if pressed.ok and self.write_that_waits(pressed) is None and isinstance(pressed.json, dict):
                record.update(written=True, finished_by=founder.name)
                spoken.append("the count met, the founder pressed Finish the write and the write finished")
            else:
                spoken.append("the count met, the founder's Finish the write answered %s" % (self.refusal_judged(pressed) if pressed.status >= 400 else pressed.sentence()))
        if not record["written"] and view.get("state") == "awaiting":
            spoken.append("the count stands at %s of %s and nobody else the list names can sign here" % (view.get("signaturesCollected"), view.get("requiredSignatures")))
        record["said"] = "; ".join(spoken)
        return record

    def press_finish_the_write_first(self, station: str, view: Dict[str, Any], founder: Person, record: Dict[str, Any], spoken: List[str]) -> Tuple[Dict[str, Any], bool]:
        """
        A ceremony listed expired, closed or approved is not signed: the founder presses Finish the write first (Spec T19 §2: lapsed → the founder
        presses compile first). A lapsed one is replaced by a fresh ceremony at nought (202) and the signing goes on; an approved one is applied
        and the write finishes (200); a refusal is judged and reported. Returns the ceremony to sign, and whether the road ended here.
        """
        state = str(view.get("state"))
        interview_id = str(view.get("interviewId"))
        expected = ("200: the write finishes, the platform applying the approved list on its re-presentation (Spec 109, item 5)" if state == "approved" else
                    "202 with a fresh ceremony at 0 of %s, the one listed %s replaced (Spec 109, item 1), or 200 where the platform applied the list" % (view.get("requiredSignatures"), state))
        pressed = self.press_finish_the_write(station, founder, interview_id, expected)
        waiting = self.write_that_waits(pressed)
        record["pressed_first"] = {"state": state, "status": pressed.status, "answer": pressed.json if isinstance(pressed.json, dict) and (waiting is not None or pressed.ok) else pressed.sentence()}
        if waiting is None:
            if pressed.ok and isinstance(pressed.json, dict):
                record.update(written=True, finished_by=founder.name)
                spoken.append("the ceremony read %s; the founder pressed Finish the write and the write finished (200)" % state)
            else:
                spoken.append("the ceremony read %s; the founder's Finish the write answered %s" % (state, self.refusal_judged(pressed) if pressed.status >= 400 else pressed.sentence()))
            record["said"] = "; ".join(spoken)
            return view, True
        fresh = self.first_ceremony_of(waiting)
        spoken.append("the ceremony read %s; the founder pressed Finish the write and the estate opened %s" % (state, self.ceremony_words(fresh)))
        record["pendingTxId"] = fresh.get("pendingTxId")
        return fresh, False

    def wait_problem(self, station: str, record: Dict[str, Any], probe: str, answer: Answer, expected: str, said: str) -> None:
        """One answer of the write that waits judged wanting (Spec T19 §1): a finding in the estate's words, and a problem on the finish's record."""
        record["problems"].append({"probe": probe, "expected": expected, "said": said})
        self.finding(station, probe, None, answer, expected, said)

    @staticmethod
    def press_record(person: Person, answer: Answer, body: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        return {"who": person.name, "key": person.key, "credential": person.credential_id, "status": answer.status,
                "answer": body if body is not None else answer.sentence(), "refusal_code": (answer.refusal or {}).get("code") if answer.refusal else None}

    def sign_interview_ceremony_as(self, station: str, signer: Person, interview_id: str, pending_tx_id: str, view: Dict[str, Any],
                                   second: bool = False) -> Tuple[Answer, Optional[Dict[str, Any]]]:
        """
        One signature on the list's ceremony, as the signer (Spec 109, item 4): the options road first, whose challenge the estate derives from the
        binding `onboarding-ceremony:<workspace id>:<interview id>:<pendingTxId>:<issuedAtMs>` | the signer's credential | `onboarding.ceremony`,
        then the press with issuedAtMs and the passkey's assertion, once and never retried (an assertion cannot be sent twice). Returns the
        answer and its body where it counted — `{state, interviewId, ceremonies}`, `written` where this signature finished the write.
        """
        sent: Dict[str, Any] = {}

        def press() -> Answer:
            opened = self.request(signer, "POST", T.INTERVIEW_CEREMONY_SIGN_OPTIONS_ROUTE % (interview_id, pending_tx_id), {}, station)
            self.step(station, opened, "200 with options (the challenge the estate derives from %s under the purpose %s) and issuedAtMs" % (
                T.INTERVIEW_CEREMONY_BINDING % ("<workspace id>", interview_id, pending_tx_id, "<issuedAtMs>"), T.INTERVIEW_CEREMONY_PURPOSE),
                "answered" if opened.ok else opened.sentence(), {}, signer.name)
            if not opened.ok or not isinstance(opened.json, dict) or not isinstance(opened.json.get("options"), dict):
                sent.pop("body", None)
                return opened
            assertion = self.assertion_for(signer, str(opened.json["options"].get("challenge")), station)
            sent["body"] = {"issuedAtMs": opened.json.get("issuedAtMs"), "response": assertion}
            return self.request(signer, "POST", T.INTERVIEW_CEREMONY_SIGN_ROUTE % (interview_id, pending_tx_id), sent["body"], station, retry=False)

        # Spec T31 §1.5: a counter the estate refuses as low, with the figure it expects, is adopted and the press made once more
        signed = self.press_once_more_on_the_counter(station, signer, press)
        if "body" not in sent:
            return signed, None
        body = sent["body"]
        required, collected = view.get("requiredSignatures"), view.get("signaturesCollected") or 0
        if second:
            expected = ("409 %s: the platform's record already carries %s's signature, %s of %s stand and nothing is signed again (Spec 109, item 4); "
                        "a second signature counted is a finding" % (APPROVER_ALREADY_SIGNED, signer.name, collected, required))
        else:
            expected = ("200: %s's signature counted — state %s with signaturesCollected %s of %s and callerHasSigned, or state written where the count is met and "
                        "the same request finished the write as %s (Spec 109, item 4); a refusal (%s, %s, %s, %s, %s) is judged for Rule 13 and reported in the "
                        "estate's words, never retried" % (signer.name, T.INTERVIEW_AWAITING_APPROVALS, (collected or 0) + 1, required, signer.name,
                                                            T.CEREMONY_NOT_LISTED, T.CEREMONY_CLOSED, APPROVER_ALREADY_SIGNED, SIGNATURE_NOT_COUNTED, PLATFORM_REFUSED))
        counted = signed.ok and isinstance(signed.json, dict)
        if counted:
            answered = self.first_ceremony_of(signed.json)
            result = "written: the count met and the write finished on this signature" if signed.json.get("state") == "written" else (
                "counted: %s of %s, %s, callerHasSigned %s" % (answered.get("signaturesCollected"), answered.get("requiredSignatures"), answered.get("state"), answered.get("callerHasSigned")))
        else:
            result = self.refusal_judged(signed)
        self.step(station, signed, expected, result, body, signer.name)
        return signed, (signed.json if counted else None)

    # -- the charter change that waits for its quorum (Spec T31 §1.1 and §1.2; AER 360 Spec AER360-118): S3's head, and S3's own --------------
    def read_charter_changes(self, station: str, who: Person, expected: str) -> Tuple[Answer, Optional[List[Dict[str, Any]]]]:
        """GET /v1/charter-changes as this person (Spec AER360-118, item 4): every change of the estate that waits or stands approved, as the caller reads it."""
        answer = self.request(who, "GET", CHARTER_CHANGES_ROUTE, None, station)
        body = answer.json if answer.ok and isinstance(answer.json, dict) else None
        listed = body.get("changes") if body is not None else None
        views = [v for v in listed if isinstance(v, dict)] if isinstance(listed, list) else None
        if views is not None:
            result = "%d change(s) listed%s" % (len(views), (": " + "; ".join(self.charter_change_words(v) for v in views)) if views else "")
            self.facts["charter_changes_read"] = {"station": station, "who": who.name, "changes": views}
        else:
            result = answer.sentence()
        self.step(station, answer, expected, result, None, who.name)
        return answer, views

    def finish_the_changes_that_wait(self, station: str, founder: Person) -> str:
        """
        Spec T31 §1.2 (Spec T19 §2 extended): before S3 begins an interview, GET /v1/charter-changes as the founder; a change standing pending — or
        approved, its write unfinished — is finished by §1.1's road (`finish_charter_change`, the same code), and its finishing is said in S3's line.
        A change that cannot be finished stops S3 with "FAILED — prerequisite: a charter change stands pending and could not be finished", naming
        the change. The withdraw road is never taken: the founder confirmed the change, so it is finished, never discarded. An estate before Spec
        AER360-118 has no such door; that is noted and S3 walks on. Returns the words for S3's line, or "" where nothing stood.
        """
        answer, views = self.read_charter_changes(station, founder, "every charter change of the estate that waits for its quorum or stands approved (Spec AER360-118): one "
                                                  "an earlier run left is finished here before %s begins its interview, never withdrawn; a fresh estate lists none" % station)
        if views is None:
            if self.route_not_found(answer):
                self.note(station, "the estate has no Approver inbox for charter changes (GET %s answered %s): an estate before AER 360 Spec AER360-118, so nothing "
                                   "was finished" % (CHARTER_CHANGES_ROUTE, answer.sentence()))
                return ""
            raise StationStop("GET %s answered %s" % (CHARTER_CHANGES_ROUTE, answer.sentence()))
        standing = [v for v in views if v.get("state") in ("pending", "approved")]
        said: List[str] = []
        for view in standing:
            record = self.finish_charter_change(station, view, founder, opened_this_run=False)
            said.append("a charter change from an earlier run stood %s and was finished first: %s; %s" % (record["state_found"], record["said"], record["count_words"]))
            if not record["written"]:
                raise StationStop("%s: %s" % (self.charter_change_words(view), record["said"]), prerequisite=CHARTER_CHANGE_PREREQUISITE)
        return "; ".join(said)

    def finish_charter_change(self, station: str, view: Dict[str, Any], founder: Person, opened_this_run: bool) -> Dict[str, Any]:
        """
        Spec T31 §1.1: one charter change, finished by the estate's road as the people it names. The founder reads GET /v1/charter-changes; then, for each
        approver the harness holds a session for, other than the confirmer, in SIGNERS_IN_ORDER's order (and among those the change says may still
        approve, where it says), POST …/approve/options, the passkey's assertion and POST …/approve with {issuedAtMs, response}, once and never retried;
        after each press the change is read again and the count judged as Spec T19 §1 judges a ceremony's — approvedBy one longer than before, state
        pending until the count is met, `written` when it is. A change standing approved (its count met and its write unfinished) is finished by the
        founder's Finish the write, which is the quorum's write (routes/onboarding.ts). Every refusal is judged for Rule 13 and told in the estate's
        words. The count is a reading, not a verdict (`read_the_count`). Returns the record, which S3's line and S10 read.
        """
        change_id = str(view.get("id"))
        record: Dict[str, Any] = {
            "changeId": change_id, "interviewId": view.get("interviewId"), "opened_this_run": opened_this_run, "state_found": view.get("state"),
            "confirmedBy": view.get("confirmedBy"), "confirmedAt": view.get("confirmedAt"), "approvalsRequired": view.get("approvalsRequired"),
            "approvedBy_found": [str(n) for n in view.get("approvedBy") or []], "confirmerCounts": view.get("confirmerCounts"),
            "now": [l for l in view.get("now") or [] if isinstance(l, dict)], "carried": view.get("carried"),
            "carriedLines": [l for l in view.get("carriedLines") or [] if isinstance(l, dict)],
            "presses": [], "approved_by": [], "approvedBy_final": None, "written": False, "written_by": None, "approvals_that_wrote": None,
            "confirmer_counted": None, "spec_count": None, "fewer_than_the_spec": None, "problems": [], "said": "", "count_words": ""}
        self.facts["charter_changes"].append(record)
        spoken: List[str] = []
        if opened_this_run:
            spoken.append("opened by this run's compile: %s (the read-back's %d line(s) answered now and %s carried)" % (
                self.charter_change_words(view), len(record["now"]), record["carried"]))
        _, views = self.read_charter_changes(station, founder, "the change %s… as the Approver inbox lists it: state pending (or approved, its write unfinished), approvalsRequired, "
                                             "approvedBy, mayStillApprove, confirmerCounts (Spec AER360-118, item 4)" % T.credential_short_form(change_id))
        listed = next((v for v in views or [] if str(v.get("id")) == change_id), None)
        if listed is not None:
            view = listed
        elif views is not None:
            self.change_problem(station, record, "the charter change %s…: the inbox" % T.credential_short_form(change_id), None,
                                "GET %s lists the change the compile answered" % CHARTER_CHANGES_ROUTE, "the inbox lists %d change(s), not this one" % len(views))
        # the confirmer: the founder where the change says the reader confirmed it, else the person it names (the confirm is their agreement, and counts once)
        confirmer = founder if view.get("callerIsConfirmer") is True else self.person_named(view.get("confirmedBy"))
        state = view.get("state")
        if state == "approved":
            pressed = self.press_finish_the_write(station, founder, str(view.get("interviewId")),
                                                  "200: the count was met and the write did not finish; the author's Finish the write is the quorum's write (Spec AER360-118, item 5)")
            if pressed.ok and isinstance(pressed.json, dict) and self.charter_change_that_waits(pressed) is None and self.write_that_waits(pressed) is None:
                record.update(written=True, written_by=founder.name, approvals_that_wrote=len(view.get("approvedBy") or []))
                record["approvedBy_final"] = [str(n) for n in view.get("approvedBy") or []]
                spoken.append("the change stood approved (its count met, its write unfinished); the founder pressed Finish the write and it was written")
            else:
                spoken.append("the change stood approved; the founder's Finish the write answered %s" % (self.refusal_judged(pressed) if pressed.status >= 400 else pressed.sentence()))
        elif state != "pending":
            spoken.append("the change reads %s, so there is nothing to approve" % state)
        else:
            may = view.get("mayStillApprove")
            named = [str(n) for n in may] if isinstance(may, list) else None
            for name in named or []:
                if self.person_named(name) is None:
                    spoken.append("%s is named as able to approve and is not a person of the harness" % name)
            candidates = [self.people[k] for k in SIGNERS_IN_ORDER if self.people[k] is not confirmer and (named is None or self.people[k].name in named)]
            for person in candidates:
                if not self.session_for(person, station):
                    spoken.append("%s is named as able to approve and has no session to approve with (%s)" % (
                        person.name, "no passkey is stored for them" if person.passkey is None else "their stored passkey's sign-in was refused"))
                    continue
                before = [str(n) for n in view.get("approvedBy") or []]
                pressed, body = self.approve_charter_change_as(station, person, change_id, view)
                record["presses"].append(self.press_record(person, pressed, body))
                if body is None:
                    spoken.append("%s: %s" % (person.name, self.refusal_judged(pressed) if pressed.status >= 400 else pressed.sentence()))
                    if (pressed.refusal or {}).get("code") == CHARTER_CHANGE_NOT_LISTED:
                        break
                    continue
                answered_state = body.get("state")
                answered = body.get("change") if isinstance(body.get("change"), dict) else {}
                record["approved_by"].append(person.name)
                if answered_state == "written":
                    record.update(written=True, written_by=person.name, approvals_that_wrote=len(before) + 1, approvedBy_final=before + [person.name])
                    spoken.append("%s approved and the change was written on that approval" % person.name)
                elif answered_state == INTERVIEW_AWAITING_CHANGE_APPROVALS:
                    after = [str(n) for n in answered.get("approvedBy") or []]
                    if len(after) != len(before) + 1:
                        self.change_problem(station, record, "%s's approval: the count" % person.name, pressed,
                                            "approvedBy one longer than the %d before the press (Spec T19 §1's judgment)" % len(before), "approvedBy %s" % json.dumps(after, ensure_ascii=False))
                    if answered.get("state") != "pending":
                        self.change_problem(station, record, "%s's approval: the state" % person.name, pressed,
                                            "state pending until the count is met", "state %s, with the answer awaiting further approvals" % json.dumps(answered.get("state")))
                    spoken.append("%s approved (approvedBy %s of approvalsRequired %s)" % (person.name, len(after), answered.get("approvalsRequired", view.get("approvalsRequired"))))
                elif answered_state == T.INTERVIEW_AWAITING_APPROVALS:
                    spoken.append("%s approved and the count was met; the quorum's write met a platform ceremony (Spec 109), which the change's own road does not "
                                  "finish here: %s" % (person.name, self.ceremony_words(self.first_ceremony_of(body))))
                    break
                else:
                    spoken.append("%s's approval answered state %s, which Spec AER360-118 does not name" % (person.name, json.dumps(answered_state)))
                    break
                # the change read again after each press (Spec T31 §1.1): absent once written, else one approval longer and still pending
                _, again_views = self.read_charter_changes(station, founder, "the change %s… read again after %s's approval: absent where it was written, else approvedBy %d and "
                                                           "state pending" % (T.credential_short_form(change_id), person.name, len(before) + 1))
                again = next((v for v in again_views or [] if str(v.get("id")) == change_id), None)
                if record["written"]:
                    if again is not None:
                        self.change_problem(station, record, "the charter change %s… after the approval that wrote it" % T.credential_short_form(change_id), None,
                                            "the inbox lists the change no longer: a written change neither waits nor stands approved", "it is listed %s" % self.charter_change_words(again))
                    break
                if again is None:
                    if again_views is not None:
                        self.change_problem(station, record, "the charter change %s… after %s's approval" % (T.credential_short_form(change_id), person.name), None,
                                            "the change listed pending with approvedBy %d" % (len(before) + 1), "the inbox no longer lists it, though the approval answered it waiting")
                    break
                again_approved = [str(n) for n in again.get("approvedBy") or []]
                if len(again_approved) != len(before) + 1 or again.get("state") != "pending":
                    self.change_problem(station, record, "the charter change %s… read again after %s's approval" % (T.credential_short_form(change_id), person.name), None,
                                        "approvedBy %d and state pending" % (len(before) + 1), "approvedBy %s and state %s" % (json.dumps(again_approved, ensure_ascii=False), json.dumps(again.get("state"))))
                view = again
            if not record["written"] and view.get("state") == "pending":
                spoken.append("the change stands pending with approvedBy %s of approvalsRequired %s, and nobody else it names can approve here" % (
                    json.dumps([str(n) for n in view.get("approvedBy") or []], ensure_ascii=False), view.get("approvalsRequired")))
        self.read_the_count(record)
        record["said"] = "; ".join(spoken) if spoken else "nothing was pressed"
        return record

    def session_for(self, person: Person, station: str) -> bool:
        """
        Spec T31 §1.1: a session for an approver the change names. S3 stands before S4, so on a run that is not resumed only the founder is signed in when
        a change waits: a person with a passkey stored at this estate signs in with it, on their own credential, as `resume` signs them in; a person with
        none has no session, and the line says so. Nothing is enrolled here.
        """
        if person.signed_in:
            return True
        if person.passkey is None:
            return False
        try:
            verified, _ = self.sign_in(person, station)
        except (StationStop, HarnessError) as err:
            self.note(station, "%s could not sign in to approve the charter change: %s" % (person.name, err))
            return False
        self.step(station, verified, "a session for %s, signed in with the stored passkey to approve the charter change (Spec T31 §1.1)" % person.name,
                  "signed in" if verified.ok else verified.sentence(), None, person.name)
        return person.signed_in

    def change_problem(self, station: str, record: Dict[str, Any], probe: str, answer: Optional[Answer], expected: str, said: str) -> None:
        """One answer of the charter change's road judged wanting (Spec T31 §1.1): a finding in the estate's words, and a problem on the change's record."""
        record["problems"].append({"probe": probe, "expected": expected, "said": said})
        self.finding(station, probe, None, answer, expected, said)

    @staticmethod
    def read_the_count(record: Dict[str, Any]) -> None:
        """
        Spec T31 §1.1: THE COUNT IS A READING, NOT A VERDICT. approvalsRequired, how many recorded approvals wrote the change, and whether the confirmer
        is counted among them — read off the change's own confirmerCounts (the approval law's verdict), or, where the change does not say, off the
        book's C15. What Spec AER360-118 intends (SPEC_118_COUNTS_THE_CONFIRMER): approvalsRequired less one where the confirmer counts. A change
        written on fewer approvals than that is marked for S10's finding against the estate; one written on exactly that, with the confirmer counted,
        is the spec's intent and is no finding.
        """
        required = record.get("approvalsRequired")
        wrote = record.get("approvals_that_wrote")
        counts = record.get("confirmerCounts")
        counts_from = "the change's confirmerCounts"
        if counts is None:
            counts = (A.POLICY_ANSWERS.get("C15") or {}).get("choice") == "Yes"
            counts_from = "the book's C15 (the change does not say)"
        if not record.get("written") or not isinstance(required, int) or isinstance(required, bool) or not isinstance(wrote, int):
            record["count_words"] = "approvalsRequired %s; the change was not written, so no count wrote it; the confirmer %s, by %s" % (
                required, "counts" if counts else "does not count", counts_from)
            return
        spec_count = max(required - (1 if counts else 0), 0)
        names = record.get("approvedBy_final") or []
        record.update(spec_count=spec_count, confirmer_counted=wrote < required, fewer_than_the_spec=wrote < spec_count)
        record["count_words"] = ("the count read: approvalsRequired %d; the change was written on %d approval(s)%s; the confirmer (%s) is %scounted among them, by %s; "
                                 "%s — so the spec's count is %d recorded approval(s), and the estate %s" % (
                                     required, wrote, (" (%s)" % ", ".join(names)) if names else "", record.get("confirmedBy"), "" if wrote < required else "not ",
                                     counts_from, SPEC_118_COUNTS_THE_CONFIRMER, spec_count,
                                     "wrote it on fewer, which S10 reports" if wrote < spec_count else "wrote it on that count, as the spec intends"))

    def approve_charter_change_as(self, station: str, person: Person, change_id: str, view: Dict[str, Any]) -> Tuple[Answer, Optional[Dict[str, Any]]]:
        """
        One approval of a charter change, as the person (Spec AER360-118, item 3; passkeysign.ts): the options road first, whose challenge the estate derives
        from `charter-change:<workspace id>:<change id>:<issuedAtMs>` under the purpose `charter.change`, then the press with issuedAtMs and the passkey's
        assertion — once, never retried, but for one press more where the estate refuses the passkey's counter as low and says the figure it expects
        (Spec T31 §1.5). Returns the answer and its body where it counted: {state, interviewId, change}, `written` where it met the count.
        """
        required = view.get("approvalsRequired")
        before = len(view.get("approvedBy") or [])
        expected = ("200: %s's approval recorded — state %s with the change pending and approvedBy %d of approvalsRequired %s, or state written where the count is met and the same "
                    "request wrote the change (Spec AER360-118, item 5); a refusal (%s, %s, %s) is judged for Rule 13 and told in the estate's words, never retried" % (
                        person.name, INTERVIEW_AWAITING_CHANGE_APPROVALS, before + 1, required, CHARTER_CHANGE_NOT_LISTED, APPROVER_ALREADY_SIGNED, STEP_UP_INVALID))
        sent: Dict[str, Any] = {}

        def press() -> Answer:
            opened = self.request(person, "POST", CHARTER_CHANGE_APPROVE_OPTIONS_ROUTE % change_id, {}, station)
            self.step(station, opened, "200 with options (the challenge the estate derives from %s under the purpose %s) and issuedAtMs" % (
                CHARTER_CHANGE_BINDING % ("<workspace id>", change_id, "<issuedAtMs>"), CHARTER_CHANGE_PURPOSE),
                "answered" if opened.ok else self.refusal_judged(opened) if opened.status >= 400 else opened.sentence(), {}, person.name)
            if not opened.ok or not isinstance(opened.json, dict) or not isinstance(opened.json.get("options"), dict):
                sent.pop("body", None)
                return opened
            assertion = self.assertion_for(person, str(opened.json["options"].get("challenge")), station)
            sent["body"] = {"issuedAtMs": opened.json.get("issuedAtMs"), "response": assertion}
            return self.request(person, "POST", CHARTER_CHANGE_APPROVE_ROUTE % change_id, sent["body"], station, retry=False)

        answer = self.press_once_more_on_the_counter(station, person, press)
        if "body" not in sent:
            return answer, None  # the options road refused, and its step says so
        counted = answer.ok and isinstance(answer.json, dict)
        if counted:
            change = answer.json.get("change") if isinstance(answer.json.get("change"), dict) else {}
            result = ("written: the count met and the change written on this approval" if answer.json.get("state") == "written" else
                      "recorded: state %s, the change %s with approvedBy %s" % (answer.json.get("state"), change.get("state"), json.dumps(change.get("approvedBy"), ensure_ascii=False)))
        else:
            result = self.refusal_judged(answer)
        self.step(station, answer, expected, result, sent["body"], person.name)
        return answer, (answer.json if counted else None)

    # -- the passkey counter the estate expects (Spec T31 §1.5) ------------------------------------------------------------------------
    @staticmethod
    def counter_told(answer: Answer) -> Optional[Tuple[int, int]]:
        """The counter the store held and the one the estate expects, where the estate refused the press STEP_UP_INVALID saying so; else None."""
        refusal = answer.refusal
        if not refusal or refusal.get("code") != STEP_UP_INVALID:
            return None
        detail = refusal.get("detail") if isinstance(refusal.get("detail"), dict) else {}
        found = COUNTER_LOWER_THAN_EXPECTED.search(" ".join(str(x) for x in (detail.get("cause"), refusal.get("message")) if x))
        return (int(found.group(1)), int(found.group(2))) if found else None

    def press_once_more_on_the_counter(self, station: str, person: Person, press: Callable[[], Answer]) -> Answer:
        """
        Spec T31 §1.5: one press — its options and its assertion — made again, once, where the estate refused it STEP_UP_INVALID because "Response
        counter value N was lower than expected M": the person's software passkey counter is set to M (never lowered), saved at once, and a note says
        "the estate expected counter M for <person> and the store held N; adopted M" — a reading, carried into S10, never a finding against the estate.
        A second refusal of the same shape is returned as the estate said it, and the station judges it as before; nothing else of the passkey changes.
        """
        answer = press()
        told = self.counter_told(answer)
        if told is None or person.passkey is None:
            return answer
        held, expected = told
        person.passkey.sign_count = max(int(person.passkey.sign_count), expected)
        self.save_passkey(person)
        adopted = int(person.passkey.sign_count)
        self.step(station, answer, "the press counted, or a refusal in the estate's words", "refused for the passkey's counter: %s — the counter adopted and the press made "
                  "once more (Spec T31 §1.5)" % answer.sentence(), None, person.name)
        self.note(station, "the estate expected counter %d for %s and the store held %d; adopted %d" % (expected, person.name, held, adopted))
        self.facts["counters_adopted"].append({"station": station, "who": person.name, "held": held, "expected": expected, "adopted": adopted})
        again = press()
        if self.counter_told(again) is not None:
            self.note(station, "the estate refused %s's passkey counter again after the adoption (%s); the press is not made a third time" % (person.name, again.sentence()))
        return again

    # -- S6 Payees ----------------------------------------------------------------------
    # Spec T9 (20 September 2026): who presses after Ada, and how a count is spoken. Ben Signatory, who signs
    # changes to the rules, is the presser the harness falls back to when the estate's answer names nobody for
    # whom it holds a session; the count words are the ones the estate's own sentence uses ("One more is needed").
    FALLBACK_PRESSER = "ben"
    COUNT_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}

    # -- S5s Solana wallet (Spec T29 §3.1; Spec AER360-SOL-114 §3.3, read at aeredium/AERAccounts d369926) ------------------------------------
    # The press the Wallets screen makes for a new wallet, the network answered Solana on both of its steps (Wallets.tsx; createwallet.test.tsx:
    # `{whose: 'estate', chain: 'solana'}`), made twice: the first wallet pays, the second is its payee (the owner's ruling of 29 October 2026, Spec
    # T29 §0a.2). A Solana wallet is an Ed25519 pool key allocated through the gateway on Group 100 (`key_type ed25519`, fundingwallet.ts); the birth
    # is not gated by the Solana road — nothing of SOLANA_RPC_URLS is read at a birth, so a closed road births a wallet and refuses only its payments
    # — and the harness reads the register row back and holds the address to its own base58 judgment. A wallet already standing is taken on and never
    # pressed for again: the estate admits 200 pressed wallets (WALLET_PRESS_CEILING), and the two are written down beside the passkeys.
    def solana_wallets_file(self) -> str:
        """Where S5s writes the two wallets down (Spec T29 §3): ~/.aer360-harness/<estate>/solana-wallets.json — walletId, walletNumber, address, bornAt; no key."""
        return os.path.join(self.estate_dir, T.SOLANA_WALLETS_FILE)

    def read_solana_wallets_file(self) -> Dict[str, Any]:
        path = self.solana_wallets_file()
        if not os.path.isfile(path):
            return {}
        try:
            with open(path, "r", encoding="utf-8") as handle:
                stored = json.load(handle)
        except (OSError, ValueError):
            return {}
        return stored if isinstance(stored, dict) else {}

    def write_solana_wallets_file(self, **changes: Any) -> str:
        """The file rewritten with what this run learnt — the wallets, the payee, the payment's signature — beside what stood; mode 0600; no key in it."""
        stored = self.read_solana_wallets_file()
        stored.update(changes)
        stored["writtenAt"] = now_iso()
        path = self.solana_wallets_file()
        PK.write_private(path, stored)
        return path

    def read_wallet_register(self, station: str, who: Person, expected: str) -> Tuple[Answer, List[Dict[str, Any]]]:
        """GET /v1/aer360/wallets (routes/aer360.ts): beside the close's answer, the register — every wallet the estate registered at its birth, as the Wallets room lists it."""
        answer = self.request(who, "GET", T.WALLETS_REGISTER_ROUTE, None, station)
        body = answer.json if answer.ok and isinstance(answer.json, dict) else {}
        register = body.get("register") if isinstance(body.get("register"), dict) else {}
        rows = [w for w in (register.get("wallets") or []) if isinstance(w, dict)]
        self.step(station, answer, expected, ("%d wallet(s) in the register" % len(rows)) if answer.ok else answer.sentence(), None, who.name)
        return answer, rows

    @staticmethod
    def is_solana_row(row: Dict[str, Any]) -> bool:
        """A register row standing on solana alone, keyed (a wallet_keys row behind it), with an address — as fundingwallet.ts registers a Solana birth."""
        return [str(c).lower() for c in (row.get("chains") or [])] == [T.SOLANA_CHAIN] and row.get("keyed") is True and bool(row.get("address"))

    def standing_solana_wallets(self, rows: List[Dict[str, Any]], stored: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        The Solana wallets of the harness's own that already stand, as the REGISTER lists them, lowest wallet number first — every Solana row of this
        estate is the harness's own, since the estate is. Spec T35 group 2: the register is the judge, and the two lowest-numbered are the two the
        harness uses, so no run bears a wallet it does not need. Until this spec the store was asked first, and a store naming one wallet made S5s
        press for a second though the register listed several. The store only adds when a wallet was born, where it names the same wallet at the
        same address. A wallet already born is taken on and never pressed for again (the funding wallet's rule, Spec T13 §1).
        """
        def number(row: Dict[str, Any]) -> Tuple[int, str]:
            text = str(row.get("walletNumber") or "")
            return (int(text) if text.isdigit() else 10 ** 9, text)

        born = {str(record.get("walletId")): record for record in (stored.get("wallets") or []) if isinstance(record, dict)} if isinstance(stored.get("wallets"), list) else {}
        out: List[Dict[str, Any]] = []
        for row in sorted((r for r in rows if self.is_solana_row(r)), key=number):
            earlier = born.get(str(row.get("walletId"))) or {}
            out.append({"walletId": row.get("walletId"), "walletNumber": row.get("walletNumber"), "walletName": row.get("name"), "address": row.get("address"),
                        "level": row.get("level"), "beneficiary": row.get("beneficiary"), "principal": row.get("principal"),
                        "bornAt": earlier.get("bornAt") if str(earlier.get("address")) == str(row.get("address")) else None, "takenOn": "from the register"})
        return out

    def press_solana_wallet(self, station: str, founder: Person, spec: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], str, Optional[Answer]]:
        """
        One press of Create a new wallet with the network Solana, as the screen's route makes it (routes/workspace.ts): step one, POST
        /v1/workspace/wallets/options with whose and chain; the passkey's assertion over the challenge; step two, POST /v1/workspace/wallets with the
        same answers, issuedAtMs and the walletId — once, never retried. Answers (the wallet's record, the words, None), or (None, the words, the
        refusing answer). The address is held to the base58 judgment, and the answer to the ruling that nothing on Solana speaks of recovery.
        """
        # Spec T35 group 2 (Spec AER360-PRINCIPAL-1): the press names the wallet's principal by work email on both steps — the digest the passkey signs
        # commits to it, so step two cannot name another than step one — and names no successor
        principal = self.wallet_principal()
        answers = {"whose": spec["whose"], "chain": spec["chain"], A.PRINCIPAL_EMAIL_FIELD: principal.email}
        options = self.request(founder, "POST", T.WALLET_PRESS_OPTIONS_ROUTE, answers, station)
        self.step(station, options, "200: options (the challenge), issuedAtMs and walletId — the press carries chain %r and the principal %s on this step and the next, and no successor "
                  "(Wallets.tsx; Spec AER360-SOL-114 §3.3; Spec AER360-PRINCIPAL-1)" % (spec["chain"], principal.email),
                  "answered" if options.ok else options.sentence(), answers, founder.name)
        if not options.ok or not isinstance(options.json, dict) or not isinstance(options.json.get("options"), dict):
            return None, "%s: not born — the options road answered %s" % (spec["name"], options.sentence()), options
        challenge = str(options.json["options"].get("challenge"))
        body = dict(answers, issuedAtMs=options.json.get("issuedAtMs"), walletId=options.json.get("walletId"), response=self.assertion_for(founder, challenge, station))
        pressed = self.request(founder, "POST", T.WALLET_PRESS_ROUTE, body, station, retry=False)
        self.step(station, pressed, "200: born true, wallet {walletId, walletNumber, name, address, level 1, beneficiary null} and signingGroup — the address base58 of 32 to 44 "
                  "characters decoding to exactly 32 bytes on the Ed25519 curve (packages/solana/src/address.ts), and no recovery sentence in the answer; a refusal in the "
                  "estate's words (%s carries the gateway's; %s is a fault; %s is recorded as the estate's own and skips the Solana stations after this one)" % (
                      WALLET_BIRTH_REFUSED, GATEWAY_UNAVAILABLE, T.SOLANA_ROAD_CLOSED), "born" if pressed.ok else pressed.sentence(), body, founder.name)
        if not pressed.ok or not isinstance(pressed.json, dict):
            return None, "%s: not born — %s" % (spec["name"], pressed.sentence()), pressed
        wallet = pressed.json.get("wallet") if isinstance(pressed.json.get("wallet"), dict) else {}
        group = pressed.json.get("signingGroup")
        record = {"key": spec["key"], "name": spec["name"], "walletId": wallet.get("walletId"), "walletNumber": wallet.get("walletNumber"), "walletName": wallet.get("name"),
                  "address": wallet.get("address"), "level": wallet.get("level"), "beneficiary": wallet.get("beneficiary"), "bornAt": now_iso(),
                  "signingGroup": group.get("assigned") if isinstance(group, dict) else group}
        fault, _ = T.judge_solana_address(record["address"])
        if fault is not None:
            self.finding(station, "the address the press answered is not a Solana address: %s" % spec["name"], answers, pressed,
                         "base58 of 32 to 44 characters decoding to exactly 32 bytes on the Ed25519 curve (packages/solana/src/address.ts)",
                         "the estate answered %r, whose fault is %s" % (record["address"], fault))
        if S_RECOVERY.search(json.dumps(pressed.json, ensure_ascii=False)):
            self.finding(station, "a recovery sentence in a Solana wallet's birth: %s" % spec["name"], answers, pressed,
                         "nothing about recovery on Solana (the owner's ruling of 23 October 2026)", "the press's answer speaks of recovery")
        record["principal"] = {"email": principal.email, "name": principal.name}
        return record, "%s: born by this run's press — wallet %s at %s (level %s, signing group %s; principal %s, %s, named at the press and no successor)" % (
            spec["name"], record["walletNumber"], record["address"], record["level"], json.dumps(record["signingGroup"]), principal.name, principal.email), None

    def judge_solana_row(self, station: str, answer: Answer, rows: List[Dict[str, Any]], record: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], List[str]]:
        """
        The register row read back for a Solana wallet (Spec T29 §3.1): chains ['solana'] alone, keyed, the address verbatim (base58 is case-sensitive),
        no recovery sentence anywhere in the row, and addressForm and the curve where the view carries them. Each failing is a finding; the words are the line's.
        """
        row = next((r for r in rows if str(r.get("walletId")) == str(record.get("walletId"))), None)
        if row is None:
            self.finding(station, "the register does not list the Solana wallet: %s" % record["name"], None, answer, "a row for wallet %s" % record.get("walletId"), "no such row")
            return None, ["the register lists no row for %s" % record["name"]]
        chains = [str(c) for c in (row.get("chains") or [])]
        if chains != [T.SOLANA_CHAIN]:
            self.finding(station, "the Solana wallet's row does not stand on solana alone: %s" % record["name"], None, answer, "chains ['solana']", "chains %s" % json.dumps(chains))
        if row.get("keyed") is not True:
            self.finding(station, "the Solana wallet's row is not keyed: %s" % record["name"], None, answer, "keyed true: a wallet_keys row behind it", "keyed %r" % row.get("keyed"))
        if str(row.get("address")) != str(record.get("address")):
            self.finding(station, "the Solana wallet's address was not registered verbatim: %s" % record["name"], None, answer,
                         "the address as the press answered it, %s" % record.get("address"), "the register reads %s" % row.get("address"))
        if S_RECOVERY.search(json.dumps(row, ensure_ascii=False)):
            self.finding(station, "a recovery sentence on a Solana wallet's row: %s" % record["name"], None, answer,
                         "nothing about recovery on Solana (the owner's ruling of 23 October 2026)", json.dumps(row, ensure_ascii=False)[:300])
        extra = ["addressForm %s" % row["addressForm"]] if row.get("addressForm") else []
        if row.get("curve"):
            extra.append("curve %s" % row["curve"])
        if not extra:
            extra.append("the view carries no addressForm or curve field (RegisterWalletView at d369926): the chains say the form, and the curve is the key row's")
        return row, ["the register: wallet %s on %s, keyed %s, address %s; %s" % (row.get("walletNumber"), ", ".join(chains) or "no chain", row.get("keyed"), row.get("address"), "; ".join(extra))]

    def station_s5s(self) -> Outcome:
        founder = self.founder()
        solana = self.facts["solana"]
        denied = solana["preflight"].get("solana_denied")
        if denied:
            solana["skipped"] = denied
            raise StationStop(denied, prerequisite=SOLANA_NOT_ALLOWED)
        said: List[str] = []
        findings_before = len(self.findings)
        stored = self.read_solana_wallets_file()
        answer, rows = self.read_wallet_register("S5s", founder, "the Wallets register (routes/aer360.ts): a Solana wallet of the harness's own that already stands — keyed, on solana alone — is taken on and not pressed for again")
        standing = self.standing_solana_wallets(rows, stored)
        needed = len(A.SOLANA_WALLETS)
        # Spec T35 group 2: S5s presses only for the wallets it lacks — the register's two lowest-numbered Solana wallets are used and none is pressed
        # for; one press for each wallet short of two — and the line says which it used and which it bore
        said.append("the register lists %d Solana wallet(s) of the harness's own, and the harness needs %d: %s" % (
            len(standing), needed,
            ("the two lowest-numbered are used and none is pressed for" if len(standing) >= needed else
             "%s and %d %s pressed for" % ("the one that stands is used" if standing else "none stands", needed - len(standing), "is" if needed - len(standing) == 1 else "are"))))
        wallets: List[Dict[str, Any]] = []
        for index, spec in enumerate(A.SOLANA_WALLETS):
            if index < len(standing):
                record = dict(standing[index], key=spec["key"], name=spec["name"])
                wallets.append(record)
                said.append("%s: used — wallet %s at %s stands (%s; %s) and is not pressed for again" % (
                    spec["name"], record.get("walletNumber"), record.get("address"), ("born %s" % record["bornAt"]) if record.get("bornAt") else "an earlier run's, read from the register",
                    self.wallet_principal_words(record)))
                continue
            record, words, refused = self.press_solana_wallet("S5s", founder, spec)
            said.append(words)
            if record is None:
                code = (refused.refusal or {}).get("code") if refused is not None and refused.refusal else None
                solana["skipped"] = "S5s pressed for %s and the estate refused: %s" % (spec["name"], refused.sentence() if refused is not None else "no answer")
                solana["wallets"] = wallets
                if wallets:
                    self.write_solana_wallets_file(wallets=wallets)
                said.append(T.SOLANA_SKIPPED_SENTENCE % solana["skipped"])
                closed = code == T.SOLANA_ROAD_CLOSED
                if closed and refused is not None:
                    said.append(T.CLOSED_ROAD_TRUTH_TOLD % refused.sentence())
                return Outcome("S5s", PASS if closed and len(self.findings) == findings_before else FAIL, "; ".join(said))
            answer, rows = self.read_wallet_register("S5s", founder, "the register read back after the press: the row for wallet %s on solana alone, keyed, its address verbatim" % record.get("walletNumber"))
            _, words = self.judge_solana_row("S5s", answer, rows, record)
            said.extend(words)
            wallets.append(record)
        solana["wallets"] = wallets
        path = self.write_solana_wallets_file(wallets=wallets)
        said.append("the two written down at %s (no key)" % path)
        payment = A.solana_payment()
        self.note("S5s", T.SOLANA_FUNDS_LINE % (wallets[0]["address"], T.sol_words(payment.lamports) if payment else A.SOLANA_AMOUNT_PLACEHOLDER, T.sol_words(T.FEE_RESERVE_LAMPORTS)))
        return Outcome("S5s", FAIL if len(self.findings) > findings_before else PASS, "; ".join(said))

    def station_s6(self) -> Outcome:
        """
        Two payees, each created and promoted by the founder, then approved until the whitelist roster's quorum
        is met (Spec T9, 20 September 2026, from the second live run, report aer360-harness-2026-09-20-103245.md).

        The charter Harness Holdings confirmed answered C12 = 2 and C12A = No, so the `whitelist_mutation`
        roster's threshold is two and its members are the census of A8 (`governanceSignersFor`,
        onboardingcompiler.ts): Harriet Founder, Ada Approver, Ben Signatory, Cora Clerk — the answer book's
        WHITELIST_ROSTER at WHITELIST_QUORUM. The second live run pressed once, as Ada, and called the estate's
        honest `pending_promotion` a failure; the audit row said why: requiredSignatures 2, signaturesCollected 1.
        Under Spec 89 (aeredium/AERAccounts, commit 7d809e1, routes/payees.ts and services/payees.ts) the first
        approval's answer says so itself — `approvals {required, collected, remaining}`, `may_still_approve` with
        the roster's unsigned names, and the sentence "1 of 2 approvals recorded for this address. One more is
        needed, from …" — and the harness presses on (§1): after Ada, the first name in may_still_approve for whom
        it holds a signed-in session, else Ben Signatory, else the founder, until whitelisted, a refusal, or
        approvals.required presses, whichever is first, and never more times than the roster has names (§3). An
        estate before Spec 89 answers without approvals; one further press is made as Ben, on the charter's quorum
        of two, and the report says so.

        The first approval's answer is audited (§2): a pending answer that does not say why is a finding of S10's
        kind raised here, and so is a quorum that exceeds its roster, or a sentence that does not begin with its
        count. Each step says what it expects (§3), and the register's status is read from the row whose id is
        this run's payee id, never by address: every run creates its payees afresh, the register is ordered by
        display name (routes/payees.ts), and earlier runs leave rows with the same addresses still pending.
        """
        founder = self.founder()
        # Spec T24 §1: on a real chain the payees' address is the owner's own wallet, read from payee.env before any payee is made; the file
        # absent or malformed stops S6 here with the spec's sentence, so no derived address is ever whitelisted on a real chain
        self.require_owner_payee("S6")
        said: List[str] = []
        all_whitelisted = True
        for payee in T.PAYEES:
            address = self.payee_address(payee["key"], "S6")
            # Spec T18 §2: the payee is created on PAYEE_CHAIN, read here and never copied into a row of the table. The road —
            # create, promote, the roster's presses to the quorum — is aer360_estate_road.propose_payee, this station's own code
            # lifted out so Pathfinder's S11 walks it for the agent's wallet exactly as S6 walks it for Northwind (Spec T23).
            _, words, whole = R.propose_payee(self, founder, payee["name"], payee["key"], address, T.PAYEE_CHAIN, "S6")
            said.append(words)
            if not whole:
                all_whitelisted = False
        # Spec T13 §3: the register is the judge, not the press. After the presses, GET /v1/payees decides each payee on its
        # whitelistStatus; a register that reads proposed after the platform counted the quorum fails with the mirror sentence.
        # Spec T18 §2: a same-named payee an earlier run left on another chain is left alone, named here, and never paid.
        R.judge_payee_register(self, founder, "S6", self.facts["payees"],
                               "the payees register with both addresses whitelisted, read by this run's payee ids — the judgement is the register's, not the press's (Spec T13 §3)")
        for record in self.facts["payees"]:
            if record.get("register_status") != "whitelisted":
                all_whitelisted = False
        detail = "payees: %s; register: %s" % ("; ".join(said), R.register_words(self, self.facts["payees"]))
        if T.pays_a_real_chain():
            # Spec T24 §1: the line names the address both payees were made at, and whose it is
            detail += "; both at %s, %s (read from ~/.aer360-harness/%s; never a derived address on %s, Spec T24)" % (
                self.facts["owner_payee"], T.OWNER_WALLET_WORDS, T.PAYEE_ENV_FILE, T.PAYEE_CHAIN)
        return Outcome("S6", PASS if all_whitelisted and self.facts["payees"] else FAIL, detail)

    # -- S6s Solana payee (Spec T29 §3.2; §0a.2) ---------------------------------------------------------------------------------------------
    def recall_solana_wallets(self, station: str, who: Person) -> List[Dict[str, Any]]:
        """The two Solana wallets as S5s left them in this run, else as the store and the register name them (a run resumed at S6s, S7s-1, S7s-2 or S7s-3)."""
        solana = self.facts["solana"]
        if solana["wallets"]:
            return solana["wallets"]
        _, rows = self.read_wallet_register(station, who, "the Wallets register, read because S5s left no record of a Solana wallet in this run (a run resumed here): the harness's own Solana wallets, keyed, on solana alone")
        wallets = [dict(record, key=spec["key"], name=spec["name"]) for record, spec in zip(self.standing_solana_wallets(rows, self.read_solana_wallets_file()), A.SOLANA_WALLETS)]
        solana["wallets"] = wallets
        return wallets

    def payee_env_names(self, key: str) -> bool:
        """Whether ~/.aer360-harness/payee.env carries a key at all — read for the one word, never for its value, which is never printed."""
        try:
            with open(self.payee_env_path, "r", encoding="utf-8") as handle:
                return key in T.parse_env_file(handle.read())
        except OSError:
            return False

    @staticmethod
    def solana_payee_row(register: Any, address: str, address_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """The register's row for the Solana payee: by this run's address id where known, else the newest row of the payee's name on solana at the address, compared exactly."""
        if not isinstance(register, dict):
            return None
        found = None
        for payee in register.get("payees") or []:
            if not isinstance(payee, dict):
                continue
            for row in payee.get("addresses") or []:
                if not isinstance(row, dict):
                    continue
                if address_id is not None and str(row.get("id")) == str(address_id):
                    return dict(row, payeeId=payee.get("id"))
                if str(payee.get("displayName") or "") == A.SOLANA_PAYEE_NAME and str(row.get("chain") or "").lower() == T.SOLANA_CHAIN and str(row.get("address")) == address:
                    found = dict(row, payeeId=payee.get("id"))
        return found

    def probe_the_three_slips(self, station: str, founder: Person, address: str) -> List[str]:
        """
        Spec T29 §3.2: the three faults, each as a founder's slip — a string of the wrong shape (a 0x address: one of the harness's own derived test
        addresses, nobody's), a base58 string of thirty-one bytes, and a base58 string of thirty-two bytes off the curve (the real address with a byte
        flipped until the harness's own check fails) — each refused ADDRESS_MALFORMED, 422, in the estate's own sentence for that fault (payeeaddress.ts,
        the fault named in the detail), and none written: the register is read after and must hold none of the three.
        """
        slips = [("the wrong shape (a 0x address)", T.address("CHECKSUM_PROBE_ETHEREUM")), ("base58 of thirty-one bytes", T.short_variant(address)),
                 ("thirty-two bytes off the curve", T.off_curve_variant(address))]
        said: List[str] = []
        for words, slip in slips:
            fault, _ = T.judge_solana_address(slip)
            expected_sentence = T.solana_address_malformed_sentence(fault or "shape")
            body = {"displayName": "Solana slip: %s" % words, "defaultAsset": T.PAYMENT_ASSET, "defaultChain": T.SOLANA_CHAIN, "addresses": [{"chain": T.SOLANA_CHAIN, "address": slip}]}
            answer = self.request(founder, "POST", "/v1/payees", body, station)
            expected = "422 %s: \"%s\" — %s (shared/payeeaddress.ts); nothing written" % (
                T.ADDRESS_MALFORMED, expected_sentence, "the detail naming what was expected" if fault == "shape" else "the fault %s in the detail" % fault)
            refusal = answer.refusal or {}
            detail = refusal.get("detail") if isinstance(refusal.get("detail"), dict) else {}
            # payeeaddress.ts: the shape's refusal names what was expected in its detail (addressMalformedRefusal); the key's two name the fault (solanaKeyRefusal)
            detail_right = (detail.get("expected") == T.SOLANA_SHAPE_EXPECTED) if fault == "shape" else (str(detail.get("fault")) == str(fault))
            right = answer.status == 422 and refusal.get("code") == T.ADDRESS_MALFORMED and refusal.get("message") == expected_sentence and detail_right
            self.step(station, answer, expected, ("refused as expected: %s" % answer.sentence()) if right else ("created" if answer.ok else answer.sentence()), body, founder.name)
            if not right:
                self.finding(station, "a Solana slip of %s was not refused in the estate's sentence" % words, body, answer, expected,
                             "accepted: the payee was created" if answer.ok else "refused otherwise: %s (fault %r)" % (answer.sentence(), detail.get("fault")))
            said.append("%s (%s): %s" % (words, fault, ("refused — \"%s\"" % refusal.get("message")) if right else ("accepted" if answer.ok else answer.sentence())))
        register = self.request(founder, "GET", "/v1/payees", None, station)
        self.step(station, register, "the payees register after the three slips: none of the three strings on any row", "answered" if register.ok else register.sentence(), None, founder.name)
        written: List[str] = []
        if register.ok and isinstance(register.json, dict):
            on_rows = {str(a.get("address")) for p in (register.json.get("payees") or []) if isinstance(p, dict) for a in (p.get("addresses") or []) if isinstance(a, dict)}
            written = [slip for _, slip in slips if slip in on_rows]
        if written:
            self.finding(station, "a Solana slip was written to the register", None, register, "none of the three strings in the register", "the register holds %s" % ", ".join(written))
        else:
            said.append("none of the three written")
        return said

    def station_s6s(self) -> Outcome:
        founder = self.founder()
        solana = self.facts["solana"]
        if solana.get("skipped"):
            raise StationStop(T.SOLANA_SKIPPED_SENTENCE % solana["skipped"], prerequisite=SOLANA_STATIONS_SKIPPED)
        wallets = self.recall_solana_wallets("S6s", founder)
        if len(wallets) < 2:
            raise StationStop("no second Solana wallet of the harness's stands in the register (S5s births two: the first pays, the second is its payee), so there is no payee to make; nothing was pressed",
                              prerequisite=NO_SOLANA_WALLET)
        payee_address = str(wallets[1]["address"])
        said: List[str] = []
        findings_before = len(self.findings)
        if self.payee_env_names(T.SOLANA_PAYEE_KEY):
            self.note("S6s", T.SOLANA_PAYEE_IGNORED_SENTENCE)
            said.append("%s in payee.env is present and ignored (Spec T29 §0a.2)" % T.SOLANA_PAYEE_KEY)
        said.append("the payee is the harness's second Solana wallet %s (wallet %s), never an address outside the estate (the owner's ruling of 29 October 2026)" % (payee_address, wallets[1].get("walletNumber")))
        register = self.request(founder, "GET", "/v1/payees", None, "S6s")
        self.step("S6s", register, "the payees register before anything is made: a payee %r on solana at %s, whitelisted by an earlier run, is taken on" % (A.SOLANA_PAYEE_NAME, payee_address),
                  "answered" if register.ok else register.sentence(), None, founder.name)
        standing = self.solana_payee_row(register.json, payee_address)
        if standing is not None and standing.get("whitelistStatus") == "whitelisted":
            record: Optional[Dict[str, Any]] = {"key": A.SOLANA_WALLET_2["key"], "name": A.SOLANA_PAYEE_NAME, "payee_id": standing.get("payeeId"), "address_id": standing.get("id"),
                                                "address": payee_address, "chain": T.SOLANA_CHAIN, "promoted": None, "approved": None, "presses": [], "register_status": "whitelisted", "taken_on": True}
            self.facts["payees"].append(record)
            self.facts["payees_register"] = register.json
            said.append("%s stands whitelisted on solana at %s (an earlier run's); taken on, not made again" % (A.SOLANA_PAYEE_NAME, payee_address))
            row: Optional[Dict[str, Any]] = standing
        else:
            record, words, whole = R.propose_payee(self, founder, A.SOLANA_PAYEE_NAME, A.SOLANA_WALLET_2["key"], payee_address, T.SOLANA_CHAIN, "S6s")
            said.append(words)
            if record is None or not whole:
                solana["payee"] = record
                return Outcome("S6s", FAIL, "; ".join(said))
            R.judge_payee_register(self, founder, "S6s", [record], "the payees register: the Solana payee whitelisted on solana — the judgement is the register's, not the press's (Spec T13 §3) — "
                                   "its address verbatim, and solanaUsdcAccount true, false or null (Spec AER360-SOL-114 §3.4)")
            row = self.solana_payee_row(self.facts.get("payees_register"), payee_address, record.get("address_id"))
            said.append("register: %s" % R.register_words(self, [record]))
        solana["payee"] = record
        if row is None:
            self.finding("S6s", "the Solana payee is not in the register", None, None, "a row on solana at %s" % payee_address, "no such row")
        else:
            if str(row.get("address")) != payee_address:
                self.finding("S6s", "the Solana payee's address was not stored verbatim", None, None, "the address as entered, %s (base58 is case-sensitive)" % payee_address, "the register reads %s" % row.get("address"))
            signal: Any = row.get("solanaUsdcAccount") if "solanaUsdcAccount" in row else "absent"
            solana["usdc_signal"] = signal
            said.append("the address stands verbatim; solanaUsdcAccount %s — %s" % (
                json.dumps(signal) if signal != "absent" else "absent from the view", T.usdc_signal_words(signal) if signal != "absent" else "the register view carries no solanaUsdcAccount field"))
        said.extend(self.probe_the_three_slips("S6s", founder, payee_address))
        self.write_solana_wallets_file(payee={"name": A.SOLANA_PAYEE_NAME, "address": payee_address, "addressId": (record or {}).get("address_id"), "status": (record or {}).get("register_status")})
        if (record or {}).get("register_status") != "whitelisted":
            return Outcome("S6s", FAIL, "; ".join(said))
        return Outcome("S6s", FAIL if len(self.findings) > findings_before else PASS, "; ".join(said))

    @staticmethod
    def same_name_elsewhere(register: Any, record: Dict[str, Any]) -> List[str]:
        """The chains, each once and sorted, on which the register holds a payee of this name other than the record's own chain (PAYEE_CHAIN for S6's, solana for S6s's; Spec T18 §2): earlier runs' rows."""
        if not isinstance(register, dict):
            return []
        own = str(record.get("chain") or T.PAYEE_CHAIN).lower()
        chains: set = set()
        for row in register.get("payees") or []:
            if str(row.get("displayName") or "") != record["name"]:
                continue
            for addr in row.get("addresses") or []:
                chain = str(addr.get("chain") or "").lower()
                if chain and chain != own:
                    chains.add(chain)
        return sorted(chains)

    @staticmethod
    def elsewhere_words(name: str, chains: Sequence[str]) -> str:
        return "the register also holds %s on %s: left alone, never paid" % (name, ", ".join(chains))

    @staticmethod
    def mirror_sentence(record: Dict[str, Any], register_status: str) -> Optional[str]:
        """
        Spec T13 §3: the register reads proposed after the platform counted the quorum — the estate's mirror disagrees with the
        platform, which is the truth until AER 360 Spec 100 ships and the register reads whitelisted on the next GET /v1/payees.
        """
        count = record.get("count")
        if register_status != "proposed" or not isinstance(count, dict):
            return None
        collected, required = count.get("collected"), count.get("required")
        if isinstance(collected, int) and isinstance(required, int) and required > 0 and collected >= required:
            return MIRROR_DISAGREES % (collected, required, register_status)
        return None

    def approve_to_quorum(self, record: Dict[str, Any]) -> str:
        """
        Spec T12 §2: press the roster people the harness holds a passkey for, in order (the founder last), on their
        current credential, until the estate answers whitelisted or nobody is left. Each press is recorded with the
        estate's answer verbatim; a press refused SIGNATURE_NOT_COUNTED — its seat bound to a retired credential the
        census cannot yet move (Spec 95 opened the ceremony, Spec 99 signs it) — is recorded and the next person
        presses. The line names who counted and who did not, and the outcome the estate last gave.
        """
        pressers = self.whitelist_pressers()
        if not pressers:
            return "no roster member has a session, so the whitelist was not pressed"
        station = str(record.get("station") or "S6")  # Spec T29: the Solana payee's presses are S6s's, filed under S6s and never under S6
        quorum = A.WHITELIST_QUORUM
        required: Optional[int] = None  # the estate's own figure, read from the first answer that counted
        counted: List[str] = []
        spoken: List[str] = []
        outcome = "not answered"
        audited = False
        for presser in pressers:
            moved = self.seat_moved_for(presser)  # Spec T15 §2: S4 moved this person's roster seat to their current credential
            expected = self.press_expectation(len(counted) + 1, required if required is not None else quorum)
            if moved is not None:
                expected += " — S4 moved %s's roster seat to their current credential %s (ceremony %s…), so SIGNATURE_NOT_COUNTED is a finding (Spec T15 §2)" % (
                    presser.name, last4(presser.credential_id), T.credential_short_form(moved["pendingTxId"]))
            answer = self.request(presser, "POST", "/v1/payees/addresses/%s/approve" % record["address_id"], {}, station)
            self.step(station, answer, expected, "answered" if answer.ok else answer.sentence(), {}, presser.name)
            body = answer.json if answer.ok and isinstance(answer.json, dict) else None
            code = (answer.refusal or {}).get("code") if answer.refusal else None
            record["presses"].append({
                "who": presser.name, "key": presser.key, "credential": presser.credential_id, "status": answer.status,
                "answer": body if body is not None else answer.sentence(),
                "refusal_code": code,
            })
            if body is None:
                spoken.append("%s not counted (%s)" % (presser.name, answer.sentence()))
                if code == SIGNATURE_NOT_COUNTED and moved is not None:
                    self.finding(station, "a press not counted after S4 moved the seat: %s for %s" % (presser.name, record["name"]), {}, answer, expected,
                                 "not counted: %s — S4 had %s sign the move of %s's roster seat to %s (ceremony %s), and the estate reported it applied" % (
                                     answer.sentence(), names_in_words(moved.get("signers") or []) or "the census", presser.name, last4(presser.credential_id), moved["pendingTxId"]))
                if outcome == "not answered":
                    outcome = "pending_promotion"
                continue
            record["approved"] = body
            status = body.get("whitelistStatus")
            approvals = body.get("approvals") if isinstance(body.get("approvals"), dict) else None
            if not audited and status == "pending_promotion":
                self.audit_first_approval(record, answer, body)  # Spec T9 §2, on the first pending answer that counted
                audited = True
            if approvals is not None and isinstance(approvals.get("required"), int) and approvals["required"] > 0:
                required = approvals["required"]
            counted.append(presser.name)
            collected = approvals["collected"] if approvals is not None and isinstance(approvals.get("collected"), int) else len(counted)
            record["count"] = {"collected": collected, "required": required if required is not None else quorum}  # Spec T13 §3: what the platform counted
            spoken.append("%s counted (%s of %s)" % (presser.name, collected, required if required is not None else quorum))
            if status != "pending_promotion":
                outcome = str(status)
                break
            outcome = "pending_promotion"
        return "%s: %s" % ("; ".join(spoken) or "nobody pressed", outcome)

    def whitelist_pressers(self) -> List[Person]:
        """The roster people the harness holds a signed-in session for, in the charter's roster order, the founder last (Spec T12 §2)."""
        order = [k for k in A.CENSUS_ORDER if k != A.FOUNDER] + [A.FOUNDER]
        return [self.people[k] for k in order if k in self.people and self.people[k].signed_in]

    def press_expectation(self, press: int, required: int) -> str:
        """What the n-th press that counts should answer (Spec T9 §3): pending with the count and the sentence until the quorum's press, then whitelisted."""
        if press >= required:
            return "whitelistStatus whitelisted"
        remaining = required - press
        return ("whitelistStatus pending_promotion with %s more needed (%d of %d approvals recorded): approvals {required, collected, remaining}, "
                "may_still_approve naming the unsigned, and the sentence (Spec 89)" % (self.COUNT_WORDS.get(remaining, str(remaining)), press, required))

    def audit_first_approval(self, record: Dict[str, Any], answer: Answer, body: Dict[str, Any]) -> None:
        """
        Spec T9 §2: a pending first approval must say why (Spec 89) — approvals, may_still_approve and sentence beside its status —
        name a roster that can meet its quorum, and begin its sentence with its count. Each failing is a finding of S10's kind, raised
        here, carrying the answer verbatim. A null may_still_approve is the estate's honest answer where the platform's roster could
        not be read, and is not a missing field.
        """
        station = str(record.get("station") or "S6")  # Spec T29: the Solana payee's first approval is S6s's
        missing = [key for key in ("approvals", "may_still_approve", "sentence") if key not in body]
        if missing:
            self.finding(station, "a pending approval that did not say why (Spec 89): %s" % record["name"], {}, answer,
                         "approvals {required, collected, remaining}, may_still_approve and sentence beside whitelistStatus pending_promotion (Spec 89)",
                         "the answer carried no %s" % " and no ".join(missing))
            return
        approvals = body.get("approvals")
        names = body.get("may_still_approve")
        sentence = body.get("sentence")
        required = approvals.get("required") if isinstance(approvals, dict) else None
        collected = approvals.get("collected") if isinstance(approvals, dict) else None
        if isinstance(required, int) and isinstance(collected, int) and isinstance(names, list) and required > len(names) + collected:
            self.finding(station, "a quorum that exceeds its roster: %s" % record["name"], {}, answer,
                         "approvals.required no greater than the names in may_still_approve plus approvals.collected",
                         "approvals.required is %d, may_still_approve names %d and approvals.collected is %d, so the count can never be met" % (required, len(names), collected))
        if isinstance(required, int) and isinstance(collected, int) and isinstance(sentence, str):
            opening = "%d of %d %s recorded for this address." % (collected, required, "approval" if required == 1 else "approvals")
            if not sentence.startswith(opening):
                self.finding(station, "a sentence that does not begin with its count (Spec 89): %s" % record["name"], {}, answer,
                             'a sentence beginning "%s"' % opening, 'the sentence is "%s"' % sentence)

    @staticmethod
    def register_status_of(register: Any, record: Dict[str, Any]) -> str:
        """The status of this run's own row — the payee whose id is this run's payee_id — never a lookup by address (Spec T9 §3)."""
        if not isinstance(register, dict):
            return "no register was read"
        for row in register.get("payees") or []:
            if str(row.get("id")) != str(record.get("payee_id")):
                continue
            addresses = row.get("addresses") or []
            for addr in addresses:
                if str(addr.get("id")) == str(record.get("address_id")):
                    return str(addr.get("whitelistStatus"))
            for addr in addresses:
                if str(addr.get("address", "")).lower() == str(record.get("address", "")).lower():
                    return str(addr.get("whitelistStatus"))
            return "in the register without its address"
        return "absent from the register"

    # -- S7 Payments (Spec T14, 22 September 2026, amended 22:35; built 24 September 2026; Spec T26, 4 October 2026) ------------------
    # The harness pays in cents, funds Harness Holdings from a treasury workspace whose key lives only in the enclave, credits a gas
    # account only where the review refuses GAS_SHORTFALL for it, proves the gas refusal (S7a), and judges S7 on money that moved. Read
    # from AER 360 Spec 104 and platform Spec 154 (aer360_tables.py names the files and commits); every sentence the estate or the
    # platform speaks travels verbatim.
    #
    # THE ORDER S7 WALKS. The money before is read (both workspaces' USDC and gas accounts); the Treasury pays Holdings' shortfall where
    # there is one (T14 §2), its own review's GAS_SHORTFALL cured with one credit; S7a is proved on Holdings, whose gas account nothing of
    # this run has credited; the three payments are made (T14 §4), each review's GAS_SHORTFALL cured with one credit; the money after is
    # read. T14 carried a disagreement to Bear about the ORDER of two standing gas credits (its spec credited both accounts after S7a; the
    # Treasury's payment needed gas before it). Spec T26 settled it by the owner's ruling of 4 October 2026 — "That is stupid. Why is that
    # happening? It's certainly not my rule. So, undo that now." — there is no standing credit to order: a credit is a cure for a refusal,
    # made once per refusal, sized by the refusal's own ceiling, and a run whose gas accounts cover its sets credits nothing and reads no
    # credential.
    #
    # THE SIGNATURES — A DISAGREEMENT CARRIED TO BEAR, NOT SILENTLY RESOLVED. SPEC.md §4 says P1 lands with one signature (the holder's), P2 waits for two
    # and lands when Ben and Cora sign, P3 waits for three. Those are the signing tiers of Spec 92 (WO3, WO4), which the estate RECORDS
    # in the compiled charter and enforces nowhere on the payments road: at 8812c64 `signingTiers` is written by onboardingcompiler.ts
    # and read by no route; the approvals road asks `approvalsRequired` from the band (the per-payment hold) and the destination rule
    # (Spec 69), and admits the `approver` standing alone (routes/approvals.ts, requireCaller 'approver'), which the charter seats Ada
    # in. So the harness walks the spec's road — the signers press in the spec's order, Ben, Cora, then Ada and Harriet, while the run
    # waits — reports each answer in the estate's words, never retries a refusal, and judges each payment on the four proofs §4 names:
    # the run's status, the userOpHash, the handleOps transaction hash and the payee's USDC balance before and after. The count the
    # estate asked and the count the tiers would ask stand side by side in the line, for Bear to rule on.
    TIER_ROAD_WORDS = {
        "P1": "the spec: lands with one signature, the holder's (Ben Signatory)",
        "P2": "the spec: waits for two and lands when Ben Signatory and Cora Clerk sign",
        "P3": "the spec: waits for three and lands when the third signs",
    }

    @classmethod
    def road_words(cls, key: str) -> str:
        """
        The spec's words for a payment's signatures, beside the count the estate asked: on the testnet book T14 §4's (TIER_ROAD_WORDS); on the
        one-dollar book (Spec T24, which names no count) the charter's own arithmetic — a figure under the hold (O2) is not held by the band, so
        the band asks no second hand, and the one-off is Spec 69's only where its destination is new to the estate.
        """
        book = A.payments()
        if list(book) == list(A.PAYMENTS_ON_THE_TESTNET):
            return cls.TIER_ROAD_WORDS.get(key, "")  # the words follow the book in force, not the chain word alone
        payment = next((p for p in book if p.key == key), None)
        if payment is None:
            return ""
        hold = int(A.MONEY["per_payment_cents"])
        under = int(T.minor_units(payment.amount, 2)) < hold
        standing = "under" if under else "at or above"
        if payment.payee_key is None:
            return "the one-dollar book (Spec T24): %s %s as a declared one-off to %s, %s the %s hold (O2); Spec 69 holds it only where the estate has never paid that wallet" % (
                payment.amount, T.PAYMENT_ASSET, T.OWNER_WALLET_WORDS, standing, usd(hold))
        return "the one-dollar book (Spec T24): %s %s to %s, %s the %s hold (O2), so the band asks %s" % (
            payment.amount, T.PAYMENT_ASSET, T.OWNER_WALLET_WORDS, standing, usd(hold), "no second hand" if under else "the charter's count")

    def clerk(self) -> Person:
        cora = self.people[A.PAYMENT_CLERK]
        return cora if cora.signed_in else self.founder()

    def resolve_payee(self, key: str, name: str) -> Tuple[Optional[str], str]:
        """
        Spec T18 §2: before any payment a payee is resolved by (name, chain) — this run's own record on PAYEE_CHAIN first, else the register's
        row whose displayName is the payee's, whose address is the payee's (the owner's own wallet on a real chain, Spec T24; the pinned bytes
        on the testnet) and whose chain is PAYEE_CHAIN (a whitelisted one before any other) — and a record whose chain differs is never paid:
        it is named, and left alone. Answers the address id, or None, and the words.
        """
        for record in self.facts["payees"]:
            if record["key"] == key and record.get("address_id") and str(record.get("chain") or "").lower() == T.PAYEE_CHAIN:
                return str(record["address_id"]), "this run's %s on %s" % (name, T.PAYEE_CHAIN)
        register = self.facts.get("payees_register")
        if not isinstance(register, dict):
            return None, "no payee register was read, so %s could not be resolved on %s" % (name, T.PAYEE_CHAIN)
        wanted = self.payee_address(key).lower()
        on_chain: List[Dict[str, Any]] = []
        elsewhere: set = set()
        for row in register.get("payees") or []:
            if str(row.get("displayName") or "") != name:
                continue
            for addr in row.get("addresses") or []:
                chain = str(addr.get("chain") or "").lower()
                if chain == T.PAYEE_CHAIN and str(addr.get("address", "")).lower() == wanted:
                    on_chain.append(addr)
                elif chain and chain != T.PAYEE_CHAIN:
                    elsewhere.add(chain)
        others = (" (%s)" % self.elsewhere_words(name, sorted(elsewhere))) if elsewhere else ""
        if on_chain:
            chosen = next((a for a in on_chain if a.get("whitelistStatus") == "whitelisted"), on_chain[0])
            return str(chosen.get("id")), "the register's %s on %s, %s%s" % (name, T.PAYEE_CHAIN, chosen.get("whitelistStatus"), others)
        if elsewhere:
            return None, "no payee %s on %s: the register holds %s on %s only, which is never paid" % (name, T.PAYEE_CHAIN, name, ", ".join(sorted(elsewhere)))
        return None, "no payee %s on %s in the register" % (name, T.PAYEE_CHAIN)

    def payee_address_id(self, key: str, name: Optional[str] = None) -> Optional[str]:
        """The address id a payment to this payee is made against — resolved by (name, chain), never by address alone (Spec T18 §2)."""
        payee_name = name if name is not None else next((p["name"] for p in T.PAYEES if p["key"] == key), key)
        return self.resolve_payee(key, payee_name)[0]

    def read_the_register_for_s7(self, clerk: Person) -> None:
        """
        A run resumed at S7 (or one whose S6 left no record) holds no payee of its own, so the register is read once here, as the clerk, and each
        listed payee is resolved from it by (name, chain) — Spec T18 §2 — before anything is paid.
        """
        if self.facts["payees"] or isinstance(self.facts.get("payees_register"), dict) or not any(p.payee_key for p in A.payments()):
            return
        register = self.request(clerk, "GET", "/v1/payees", None, "S7")
        self.step("S7", register, "the payees register, read because S6 left no record of a payee (a run resumed at S7): each listed payee is resolved by (name, chain) — "
                  "%s's row on %s at its pinned address, whitelisted before any other; a record on another chain is named and never paid (Spec T18 §2)" % (
                      " and ".join(p["name"] for p in T.PAYEES), T.PAYEE_CHAIN), "answered" if register.ok else register.sentence(), None, clerk.name)
        self.facts["payees_register"] = register.json if isinstance(register.json, dict) else None

    def fresh_unlisted_key(self, clerk: Person) -> str:
        """
        The first pinned unlisted destination the estate's runs register has never seen. Spec 69 pauses
        a NEW destination, and a destination paid in an earlier run — in any state but rejected — is old
        to the estate (setgates.ts, isDestinationNew); a run that found none fresh says so and reuses the first.
        """
        register = self.request(clerk, "GET", "/v1/sets", None, "S7")
        self.step("S7", register, "the runs register, read for the destinations this estate has paid before", "answered" if register.ok else register.sentence(), None, clerk.name)
        self.remember_runs(register.json)
        paid: set = set()
        if isinstance(register.json, dict):
            for row in register.json.get("sets") or []:
                for instruction in row.get("instructions") or []:
                    paid.add(str(instruction.get("address", "")).lower())
        for key in T.UNLISTED_KEYS:
            if T.address(key).lower() not in paid:
                self.facts["unlisted_key"] = key
                return key
        self.note("S7", "every pinned unlisted destination has been paid in an earlier run of this estate; %s is paid again and the estate will not find it new" % T.UNLISTED_KEYS[0])
        self.facts["unlisted_key"] = T.UNLISTED_KEYS[0]
        return T.UNLISTED_KEYS[0]

    def pay_row(self, payment: A.Payment) -> Optional[Dict[str, Any]]:
        if payment.payee_key is None:
            # Spec T24 §1: the one-off destination is the owner's wallet on a real chain; on the testnet the first derived unlisted address the estate has never seen
            return {"oneOff": {"chain": T.PAYEE_CHAIN, "address": self.one_off_address(self.clerk()), "declared": True, "payeeName": payment.payee_name},
                    "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN, "amountMinor": payment.amount_minor, "invoiceRef": payment.invoice}
        address_id, resolved = self.resolve_payee(payment.payee_key, payment.payee_name)
        self.facts["payee_resolution"][payment.key] = resolved
        if address_id is None:
            return None
        return {"payeeAddressId": address_id, "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN, "amountMinor": payment.amount_minor, "invoiceRef": payment.invoice}

    def resolution_words(self, payment_key: str) -> str:
        return str(self.facts["payee_resolution"].get(payment_key) or "the payee was not resolved")

    def tiers(self) -> Tuple[Optional[str], Optional[str], str]:
        """
        The signing tiers' two figures (Spec 92, WO3 and WO4): this run's compiled account charter where it carries them, else the
        book's answers, and a word for where they were read (Spec T11 §4).
        """
        charter = self.facts["charter"].get("wallet_account") or {}
        tiers = charter.get("signingTiers")
        if isinstance(tiers, dict) and tiers.get("twoSignaturesUpToCents") is not None:
            return tiers.get("holderAloneUpToCents"), tiers.get("twoSignaturesUpToCents"), "this run's compiled account charter"
        holder_named = (A.ACCOUNT_ANSWERS.get("WO1") or {}).get("choice") == A.HOLDER_PERSON
        return ((A.ACCOUNT_ANSWERS.get("WO3") or {}).get("cents") if holder_named else None), (A.ACCOUNT_ANSWERS.get("WO4") or {}).get("cents"), "the answer book"

    def expectation_words(self, station: str, record: Dict[str, Any]) -> str:
        """
        Spec T31 §1.4, as the owner ruled on 1 November 2026 (option b): the expectation derived from the charter the harness answered, appended at the end
        of the payment's part of S7's line beside what the estate answered at the submit — the parenthetical keeps the book's word. Where the two part
        company it is a note, a reading and never a verdict: the station's outcome stays the payments' own.
        """
        expectation = record.get("expectation")
        if not isinstance(expectation, dict):
            return ""
        submitted = record.get("submitted")
        agrees: Optional[bool] = None
        if not record.get("set_id"):
            did = "created no run, so what it would have asked is not known"
        elif not isinstance(submitted, dict):
            did = "never submitted the run, so what it would have asked is not known"
        else:
            status = submitted.get("status")
            waited = status == "pending_approval"
            did = ("held it for approval (status %s, approvalsRequired %s)" if waited else "asked no second hand (status %s, approvalsRequired %s)") % (
                status, submitted.get("approvalsRequired"))
            agrees = expectation.get("waits") is not None and expectation.get("waits") == waited
        if agrees is False:
            self.note(station, "%s: a reading, not a verdict — the charter the harness answered expects it to %s, and the estate %s (Spec T31 §1.4)" % (
                record.get("key"), expectation["word"], did))
        return "; the charter the harness answered expects it to %s (%s), and the estate %s" % (expectation["word"], record.get("expectation_from"), did)

    def charter_terms(self) -> Dict[str, Any]:
        """
        Spec T31 §1.4: the terms S7's expectations are derived from — the charter the harness answered in S5 (amountsUsdCents.holdOverPerTx and
        dailyTotal, whitelistMode), or, where this run compiled none (a run resumed past S5), the answers the harness gives to O2, O1 and O3; and the
        estate's own limit for one transaction, where its row carries one and the estate is in limited mode (Spec T35; the estate's Spec
        AER360-ONE-1b). No call of its own: S7's road is the estate's, and this reads what the run already holds.
        """
        charter = self.facts["charter"].get("wallet_account") or {}
        amounts = charter.get("amountsUsdCents") if isinstance(charter.get("amountsUsdCents"), dict) else None
        if amounts is not None:
            terms: Dict[str, Any] = {"hold": A.whole_cents(amounts.get("holdOverPerTx")), "daily": A.whole_cents(amounts.get("dailyTotal")),
                                     "mode": charter.get("whitelistMode"), "from": "the charter the harness answered in S5"}
        else:
            terms = {"hold": A.whole_cents(A.ACCOUNT_ANSWERS.get("O2")), "daily": A.whole_cents(A.ACCOUNT_ANSWERS.get("O1")),
                     "mode": HOLDS_NEW_DESTINATIONS if (A.ACCOUNT_ANSWERS.get("O3") or {}).get("choice") == "Yes" else None,
                     "from": "the answers the harness gives to O2, O1 and O3 (no account charter compiled in this run)"}
        # Spec T35 group 3: the estate's own limit for ONE transaction, as its row carries it (two dollars unless AEREDIUM set another figure), held
        # only while the estate is in limited mode; no allowance in all is read or expected, because the estate holds none (Spec AER360-PLAIN-2, item 2)
        limit, _ = self.estate_limit()
        if limit is not None and self.workspace_realm() != A.LIVE_REALM:
            terms.update(limit=limit, limit_words="the estate's limit for one transaction while it is in limited mode, as its own row carries it")
        else:
            terms.update(limit=None, limit_words="")
        return terms

    # -- the owner's own wallet, the payee on a real chain (Spec T24 §1, §2) -------------------------------------------------------------
    def read_owner_payee(self, station: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Spec T24 §1: the owner's wallet Bear files in ~/.aer360-harness/payee.env (OWNER_PAYEE_ADDRESS, EIP-55 checksummed; OWNER_PAYEE_CHAIN
        equal to PAYEE_CHAIN), read once per run and never from the repository — on a real chain only; the testnet pays the derived table and
        reads nothing. Answers (address, None), or (None, the problem in words): the file absent, unreadable, or malformed as
        aer360_tables.owner_payee_of judges it. The address is noted at the station that read it; a problem travels in the stop's own line.
        """
        if not T.pays_a_real_chain():
            return None, None
        if self.facts["owner_payee_read"]:
            return self.facts["owner_payee"], self.facts["owner_payee_problem"]
        self.facts["owner_payee_read"] = True
        path = self.payee_env_path
        problem: Optional[str] = None
        if not os.path.isfile(path):
            problem = "%s is not filed" % path
        else:
            try:
                with open(path, "r", encoding="utf-8") as handle:
                    address, wrong = T.owner_payee_of(handle.read())
            except OSError as err:
                address, wrong = None, "could not be read (%s)" % err
            if address:
                self.facts["owner_payee"] = address
                self.note(station, "the owner's wallet: %s on %s, read from %s (Spec T24) — the address of every payee and of the one-off destination; nothing of this run is paid anywhere else" % (
                    address, T.PAYEE_CHAIN, path))
            else:
                problem = "%s %s" % (path, wrong)
        self.facts["owner_payee_problem"] = problem
        return self.facts["owner_payee"], problem

    def require_owner_payee(self, station: str) -> Optional[str]:
        """
        Spec T24 §1: on a real chain, the owner's wallet or a stop. The stop is the outcome kind FAILED — prerequisite (Spec T19 §3), its line the
        spec's sentence — "the owner's payee address is not filed at ~/.aer360-harness/payee.env (OWNER_PAYEE_ADDRESS); on <chain> the harness pays
        only the owner's own wallet; nothing was sent" — led by what the file was found to be where it exists and is malformed, so the line says what
        happened and not only that it stopped. On the testnet there is nothing to require: the derived table is the payee, as before.
        """
        if not T.pays_a_real_chain():
            return None
        address, problem = self.read_owner_payee(station)
        if address:
            return address
        sentence = T.NO_OWNER_PAYEE_SENTENCE % T.PAYEE_CHAIN
        if problem and not problem.endswith(" is not filed"):
            sentence = "%s; %s" % (problem, sentence)
        raise StationStop(sentence, prerequisite=OWNER_PAYEE_NOT_FILED)

    def payee_address(self, key: str, station: str = "S7") -> str:
        """
        The address a listed payee is made at and resolved by (Spec T18 §2 resolves by name and chain): the owner's own wallet on a real chain
        (Spec T24 §1), the derived table's bytes for the key on the testnet. On a real chain the key names the payee, never its address.
        """
        if T.pays_a_real_chain():
            return str(self.require_owner_payee(station))
        return T.address(key)

    def one_off_address(self, clerk: Person, station: str = "S7") -> str:
        """The one-off destination of HH-0002: the owner's wallet on a real chain (Spec T24 §1); on the testnet the first derived unlisted address the estate's runs register has never seen (Spec 69)."""
        if T.pays_a_real_chain():
            return str(self.require_owner_payee(station))
        return T.address(self.facts.get("unlisted_key") or self.fresh_unlisted_key(clerk))

    def one_off_words(self, clerk: Person, address: str, station: str = "S7") -> str:
        """
        Spec T24 §2: what Spec 69's hold can prove this run, said before the one-off is paid. The estate counts a destination old once any instruction
        of any run not rejected has paid it on the chain, whoever the payee was (setgates.ts, isDestinationNew) — and HH-0001 pays the owner's wallet
        moments before HH-0002, so from the first run on a real chain the destination is old by the time the one-off is reviewed. The runs register
        is read here, as the clerk, and the line says which it found: ONE_OFF_ALREADY_PAID_SENTENCE (a pass with the words, not a failure) or
        ONE_OFF_NEW_SENTENCE; a register that could not be read says so, and nothing is guessed. The testnet's one-off is a fresh derived address
        chosen by `fresh_unlisted_key`, and says nothing here.
        """
        if not T.pays_a_real_chain():
            return ""
        register = self.request(clerk, "GET", "/v1/sets", None, station)
        self.step(station, register, "the runs register, read for whether this estate has ever paid the owner's wallet %s on %s — any instruction not rejected, to any payee "
                  "(setgates.ts, isDestinationNew) — so the line says whether Spec 69's hold is provable this run (Spec T24 §2)" % (address, T.PAYEE_CHAIN),
                  "answered" if register.ok else register.sentence(), None, clerk.name)
        self.remember_runs(register.json)
        paid: List[str] = []
        if register.ok and isinstance(register.json, dict):
            for row in register.json.get("sets") or []:
                for instruction in row.get("instructions") or []:
                    if (str(instruction.get("address", "")).lower() == address.lower() and str(instruction.get("status")) != "rejected"
                            and str(instruction.get("chain") or T.PAYEE_CHAIN).lower() == T.PAYEE_CHAIN):
                        paid.append("%s (%s, %s)" % (row.get("id"), instruction.get("invoiceRef"), instruction.get("status")))
            record: Dict[str, Any] = {"address": address, "paid_before": bool(paid), "runs": paid, "said": T.ONE_OFF_ALREADY_PAID_SENTENCE if paid else T.ONE_OFF_NEW_SENTENCE}
        else:
            record = {"address": address, "paid_before": None, "runs": [],
                      "said": "the runs register could not be read (%s), so whether Spec 69's hold is provable this run is not known" % register.sentence()}
        self.facts["one_off"] = record
        return str(record["said"])

    # -- the admin credential and the Treasury (Spec T14 §2, §3) ------------------------------------------------------------------
    def read_admin_env(self, station: str) -> Optional[Dict[str, str]]:
        """
        Spec T14 §3: the platform's admin credential Bear keeps in ~/.aer360-harness/admin.env, in the estate's own setting names
        (AERAccounts .env.example): AAP_ADMIN_BASE_URL and AAP_ADMIN_KEY. Never printed — the key joins the secrets and is redacted from
        every record. Spec T26 §3.3: read only when a credit is about to be made — `credit_gas` is handed this reader and calls it then,
        and a credential read once serves every credit of the run — so a run whose gas accounts cover its sets never opens the file and
        says nothing of it. A file absent or incomplete is noted here and fails S7 at the credit with the spec's sentence, which `pay`
        prefixes with the refusal that needed the credit. Pathfinder's S11 reads it at its start, as before, and passes the credential on.
        """
        if self.admin_env is not None:
            return self.admin_env
        path = self.admin_env_path
        if not os.path.isfile(path):
            self.note(station, "%s is not filed: the gas credits below will fail with %r" % (path, T.NO_GAS_CREDIT_ROAD_SENTENCE))
            return None
        try:
            with open(path, "r", encoding="utf-8") as handle:
                values = T.parse_env_file(handle.read())
        except OSError as err:
            self.note(station, "%s could not be read (%s): the gas credits below will fail" % (path, err))
            return None
        base = values.get(T.ADMIN_ENV_URL_KEY, "").strip().rstrip("/")
        key = values.get(T.ADMIN_ENV_KEY_KEY, "").strip()
        if not base or not key:
            missing = " and no ".join(name for name, value in ((T.ADMIN_ENV_URL_KEY, base), (T.ADMIN_ENV_KEY_KEY, key)) if not value)
            self.note(station, "%s names no %s: the gas credits below will fail" % (path, missing))
            return None
        self.secrets.add(key)
        if not key.startswith(T.ADMIN_KEY_PREFIX):
            self.note(station, "%s's %s does not begin %s, which the platform's admin road requires (internal/api/middleware.go says \"invalid admin key format\"); the credit will be refused" % (
                path, T.ADMIN_ENV_KEY_KEY, T.ADMIN_KEY_PREFIX))
        self.admin_env = {"base": base, "key": key, "path": path}
        return self.admin_env

    @staticmethod
    def treasury_overrides() -> Dict[str, Dict[str, Dict[str, Any]]]:
        """
        The Treasury's interviews are the book's, with three answers of its own (aer360_tables.py, TREASURY): its name (A1); its one
        payment approver (C11) — the address the Treasury's estate is opened under, which the estate attributes to the founder's own
        key (services/approverseats.ts, addressesOfCaller) so that the founder's compile seats her (completeSeatOnCharterWrite) and
        her passkey can approve the float's payment; and that address first among the account's approvers (WA1), beside the book's.
        Nothing else in the book changes — but, since Spec T35, one answer the book gained: the Treasury records NO limit for a named person (PN1 No).
        Its one payment, the float's shortfall, is entered under its founder's own first key, which no invitation names; on an account whose
        charter set a limit for a named person the estate would refuse every payment entered under such a sign-in (the estate's Spec
        AER360-PLAIN-6), and the float would stop. The limit is Harness Holdings' Operating account's, and no other account's.
        """
        return {"policy": {"A1": {"text": T.TREASURY["company"]}, "C11": {"people": [T.TREASURY["email"]]}},
                "wallet_account": {"WA1": {"entries": [{"name": T.TREASURY["short"], "email": T.TREASURY["email"]}] + list(A.ACCOUNT_ANSWERS["WA1"]["entries"])},
                                   "PN1": {"choice": A.PN1_NO}}}

    def for_treasury(self) -> "Runner":
        """The Treasury's own runner — its founder, cookie jar, passkey folder (~/.aer360-harness/harness-treasury/) and facts — sharing this run's records, secrets and stamp."""
        if self.treasury is None:
            t = Runner(self.base, self.store_dir, self.treasury_invite, False, None, self.out_dir, self.dry, self.transport, self.say, self.sleep, self.clock,
                       self.openssl, estate=T.TREASURY, admin_env=self.admin_env_path, payee_env=self.payee_env_path)
            for value in t.secrets.values:
                self.secrets.add(value)
            t.secrets, t.calls, t.evidence, t.notes, t.findings = self.secrets, self.calls, self.evidence, self.notes, self.findings
            t.run_stamp = self.run_stamp
            t.who_suffix = " (%s)" % T.TREASURY["short"]
            t.answer_overrides = self.treasury_overrides()
            t.load_passkeys()
            self.treasury = t
        return self.treasury

    def treasury_passkey_stored(self) -> bool:
        """Whether a passkey is stored for the Treasury's founder under ~/.aer360-harness/harness-treasury/: a Treasury born by an earlier run."""
        return self.for_treasury().people[A.FOUNDER].passkey is not None

    def bring_in_the_treasury(self, station: str) -> Dict[str, Any]:
        """
        Spec T14 §2: Harness Treasury, a second sandbox workspace born once by the harness exactly as Harness Holdings is (Spec T13).
        Its founder signs in with the passkey stored under ~/.aer360-harness/harness-treasury/, or is enrolled by --treasury-invite; on
        the birth run the policy and wallet-account interviews are walked from the book with the Treasury's three answers, and the
        funding wallet is pressed for — a key allocated on the platform and held in the enclave (Spec 98, Spec 104 §1). The harness
        then prints the address and stops S7 with "fund Harness Treasury: <address> on <chain>, then rerun"; a later run signs in and
        reads the wallet the workspace answers. The harness holds no key for it, ever.
        """
        t = self.for_treasury()
        founder = t.people[A.FOUNDER]
        record: Dict[str, Any] = {"born_now": False, "interviews_walked": False, "wallet_born_now": False, "address": None, "said": "", "workspace": None, "wallet": None}
        self.facts["treasury"] = record
        if founder.passkey is not None:
            verified, _ = t.sign_in(founder, station)
            t.step(station, verified, "a session for %s at %s, with the Treasury founder's stored passkey" % (founder.name, T.TREASURY["short"]),
                   "signed in" if verified.ok else verified.sentence(), {"nonce": "<nonce>", "issuedAtMs": "<issuedAtMs>", "response": "<assertion>"}, founder.name)
            if verified.ok:
                how = "the Treasury founder signed in with the stored passkey"
            elif self.treasury_invite:
                self.say("  %s: the Treasury founder's stored passkey was refused (%s); enrolling with --treasury-invite instead" % (station, verified.sentence()))
                founder.passkey = None
                founder.key_file = None
                verified = t.enrol_by_invite(founder, self.treasury_invite, station)
                how = "the Treasury founder enrolled by invitation after the stored passkey was refused"
                record["born_now"] = True
            else:
                raise StationStop("no Harness Treasury session: POST /v1/auth/login/verify answered %s" % verified.sentence(), prerequisite=TREASURY_NOT_SIGNED_IN)
        elif self.treasury_invite:
            verified = t.enrol_by_invite(founder, self.treasury_invite, station)
            how = "the Treasury founder enrolled by invitation"
            record["born_now"] = True
        else:
            # Spec T19 §3: S7 stops at its first line — the Treasury is not born — and says so as a missing prerequisite, in red
            raise StationStop("no passkey is stored for its founder at %s and no --treasury-invite <link> was given; the first run births the "
                              "Treasury from the birth script's invitation, exactly as Harness Holdings was born" % t.key_path(founder), prerequisite=TREASURY_NOT_BORN)
        if not verified.ok or founder.session is None:
            raise StationStop("no Harness Treasury session: the invitation road answered %s" % verified.sentence(), prerequisite=TREASURY_NOT_SIGNED_IN)
        workspace = founder.session.get("workspace") or {}
        name = str(workspace.get("name") or "")
        t.facts["workspace"] = workspace
        record["workspace"] = workspace
        if not name.strip().lower().startswith(T.TREASURY["short"].lower()):
            raise StationStop("%s; the session names the workspace %r, not %s" % (how, name, T.TREASURY["short"]), prerequisite=TREASURY_NOT_SIGNED_IN)
        before = t.request(founder, "GET", "/v1/workspace", None, station)
        t.step(station, before, "the Treasury's workspace before anything is walked: fundingWallet where the Treasury stood before this run, fundingWalletAbsence on the birth run",
               "answered" if before.ok else before.sentence(), None, founder.name)
        stood = before.ok and isinstance(before.json, dict) and isinstance(before.json.get("fundingWallet"), dict) and bool(before.json["fundingWallet"].get("address"))
        record["wallet_stood_before"] = stood
        standing = t.request(founder, "GET", "/v1/onboarding/charter", None, station)
        t.step(station, standing, "the Treasury's policy charter: standsWritten true on a rerun; false on the birth run, which walks the interviews from the book",
               json.dumps(standing.json) if standing.ok else standing.sentence(), None, founder.name)
        stands = isinstance(standing.json, dict) and standing.json.get("standsWritten") is True
        walked = ""
        if not stands:
            interview_id, page, answered = t.walk_interview(station, "policy", founder)
            t.confirm_and_compile(station, "policy", interview_id, founder, page)
            interview_id, page, answered_account = t.walk_interview(station, "wallet_account", founder)
            t.confirm_and_compile(station, "wallet_account", interview_id, founder, page)
            record["interviews_walked"] = True
            walked = "; the interviews walked from the book with the Treasury's own name, approver and account approvers (%d and %d questions)" % (answered, answered_account)
        wallet_said, wallet_failed = t.give_the_estate_its_funding_wallet(station, founder)
        wallet = t.facts.get("funding_wallet")
        if wallet_failed or not isinstance(wallet, dict) or not wallet.get("address"):
            raise StationStop(wallet_said, prerequisite=TREASURY_NO_WALLET)
        press = t.facts.get("funding_press")
        record.update(address=wallet["address"], wallet=wallet, wallet_born_now=bool(isinstance(press, dict) and press.get("status") == 200))
        record["said"] = "%s: %s; %s%s" % (T.TREASURY["short"], how, wallet_said, walked)
        # THE BIRTH RUN (Spec T14 §2, the ship note): the Treasury's funding wallet did not stand before this run — it was born by the wallet
        # account's write (Spec 98) or by the press above — so Bear has never seen its address. S7 prints it and, once it has read the Treasury's
        # USDC and found it short of the shortfall, stops with the spec's sentence; a wallet that stood before and is short is told the other.
        record["born_this_run"] = not stood
        if record["born_this_run"]:
            sentence = T.FUND_TREASURY_SENTENCE % (wallet["address"], T.PAYEE_CHAIN)
            self.say("  %s: %s" % (station, sentence))
            self.note(station, "%s — the estate's own words: %s" % (sentence, (wallet.get("fundSentence") or "").strip() or "the workspace answered no fund sentence"))
        return record

    # -- the money reads: USDC through the estate's own road, gas from the platform, a payee from the chain ------------------------
    def read_usdc_balance(self, runner: "Runner", person: Person, station: str, who: str) -> Tuple[Optional[int], str, Optional[str]]:
        """
        Spec 104 §1: the stablecoin the funding wallet holds on each chain this deployment pays on, read live through the estate's own
        road (GET /v1/workspace/funding-account/balances) and said in dollars. The USDC row on the payments' chain is the figure — its
        balanceMinor, exact — and its `token` is the contract the estate names, which a payee's balance is read against on the chain.
        A road that cannot say (no wallet, no row, no RPC) is reported in the estate's words and answers None: no balance is invented.
        """
        answer = runner.request(person, "GET", T.FUNDING_BALANCES_ROUTE, None, station)
        body = answer.json if answer.ok and isinstance(answer.json, dict) else None
        rows = [r for r in ((body or {}).get("balances") or []) if isinstance(r, dict)]
        row = next((r for r in rows if str(r.get("asset") or "").upper() == T.PAYMENT_ASSET and str(r.get("chain") or "").lower() == T.PAYEE_CHAIN), None)
        expected = "%s's %s balance on %s in dollars (Spec 104 §1: balances[{chain, asset, token, balanceMinor, usdMinor, sentence}])" % (who, T.PAYMENT_ASSET, T.PAYEE_CHAIN)
        if body is None:
            runner.step(station, answer, expected, answer.sentence(), None, person.name)
            return None, "%s's %s balance could not be read: %s" % (who, T.PAYMENT_ASSET, answer.sentence()), None
        if row is None:
            named = ", ".join("%s on %s" % (r.get("asset"), r.get("chain")) for r in rows)
            said = "%s's %s balance on %s: the estate names no %s row on %s (%s)" % (
                who, T.PAYMENT_ASSET, T.PAYEE_CHAIN, T.PAYMENT_ASSET, T.PAYEE_CHAIN, body.get("absence") or ("the rows name %s" % named if named else "no rows"))
            runner.step(station, answer, expected, said, None, person.name)
            return None, said, None
        token = row.get("token")
        minor = row.get("balanceMinor")
        if not isinstance(minor, str) or not INTEGER_TEXT.match(minor):
            said = "%s's %s balance on %s could not be read: %s" % (who, T.PAYMENT_ASSET, T.PAYEE_CHAIN, row.get("sentence") or json.dumps(row, ensure_ascii=False))
            runner.step(station, answer, expected, said, None, person.name)
            return None, said, token
        said = "%s holds %s of %s on %s" % (who, T.usdc_dollars(int(minor)), T.PAYMENT_ASSET, T.PAYEE_CHAIN)
        runner.step(station, answer, expected, "%s (%s)" % (said, row.get("sentence")), None, person.name)
        return int(minor), said, token

    def read_gas_account(self, runner: "Runner", person: Person, station: str, who: str) -> Tuple[Optional[Dict[str, Any]], str]:
        """
        Spec 104 §3: the gas account read live from the platform through the estate's own road (GET /v1/gas/account): `account` with
        the figures in cents (availableUsdCents, balanceUsdCents, reservedUsdCents), the platform's `low`, and the Wallets screen's own
        sentence, "Gas account: US$<available>"; or `unreadable`, the estate's sentence for a platform it could not ask.
        """
        answer = runner.request(person, "GET", T.GAS_ACCOUNT_ROUTE, None, station)
        body = answer.json if answer.ok and isinstance(answer.json, dict) else None
        account = body.get("account") if body is not None and isinstance(body.get("account"), dict) else None
        expected = "%s's gas account: \"%s: US$…\" with availableUsdCents, balanceUsdCents, reservedUsdCents and low, read live from the platform (Spec 104 §3)" % (who, T.GAS_ACCOUNT_LABEL)
        if account is None:
            said = "%s's gas account could not be read: %s" % (who, (body or {}).get("unreadable") or answer.sentence())
            runner.step(station, answer, expected, said, None, person.name)
            return None, said
        said = "%s's %s (balance %s, reserved %s%s)" % (who, account.get("sentence"), account.get("balance"), account.get("reserved"), "; low" if account.get("low") else "")
        runner.step(station, answer, expected, said, None, person.name)
        return account, said

    def read_token_balance(self, station: str, who: str, chain: str, token: Optional[str], holder: str) -> Tuple[Optional[int], str]:
        """
        Spec T14 §4: a payee's USDC balance, read from the chain as the corridor reads one — eth_call balanceOf(address) on the token the
        estate names (the USDC row of the balances road) through the chain's public RPC, pinned from the corridor harness's own skeleton
        — because the estate offers a browser no road to a payee's balance. A fault is the RPC's, reported in its words, and answers None:
        the harness never invents a balance, and a proof it could not read is not a pass (Bear, 14 September 2026: "a missing RPC should
        make anybody worry").
        """
        url = T.public_rpc_url(chain)
        if not url:
            return None, "no public RPC is known for %s: neither the AEREDIUM testnet's nor the corridor harness's skeleton names one (aer360_tables.py, public_rpc_url)" % chain
        if not token:
            return None, "the estate names no %s contract on %s (the balances road's token), so there is nothing to read the balance against" % (T.PAYMENT_ASSET, chain)
        data = T.balance_of_call_data(holder)
        body = {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": token, "data": data}, "latest"]}
        answer = self.request_outside(who, "POST", url, body, station)
        self.step(station, answer, "a 32-byte hex word: %s's %s balance in minor units on %s (balanceOf on %s through the chain's public RPC)" % (holder, T.PAYMENT_ASSET, chain, token),
                  "answered" if answer.ok else self.outside_sentence(answer), body, who)
        if answer.status == 0:
            return None, "the RPC at %s could not be reached: %s" % (url, answer.text)
        parsed = answer.json
        if not isinstance(parsed, dict):
            return None, "the RPC at %s answered HTTP %d without JSON: %s" % (url, answer.status, answer.text[:200] or "<empty>")
        if parsed.get("error") is not None:
            return None, "the RPC at %s refused eth_call: %s" % (url, json.dumps(parsed["error"], ensure_ascii=False))
        result = parsed.get("result")
        if not isinstance(result, str) or not result.startswith("0x"):
            return None, "the RPC at %s answered %r for balanceOf, which is not a hex word" % (url, result)
        try:
            minor = int(result, 16) if result not in ("0x", "") else 0
        except ValueError:
            return None, "the RPC at %s answered %r for balanceOf, which is not a number" % (url, result[:80])
        return minor, "%s of %s (%d minor units) read from %s" % (T.usdc_dollars(minor), T.PAYMENT_ASSET, minor, url)

    # -- the gas credits (Spec T14 §3): the platform's admin credit road, never the card road ----------------------------------------
    def credit_gas(self, runner: "Runner", station: str, admin: Union[None, Dict[str, str], Callable[[], Optional[Dict[str, str]]]], who: str,
                   cents: int) -> Dict[str, Any]:
        """
        One credit to a workspace's gas account through the platform's admin credit road (Spec 154 §1: POST
        /v1/admin/accounts/{id}/gas-account/credits under the admin key; reason required; audited gas.credited_by_admin), the reason
        "sandbox run <run id>" and an idempotency key of this run's, so a post repeated credits once. Spec T26 §2: a credit is a cure for
        the review's GAS_SHORTFALL and nothing else makes one — the two callers are `more_gas_for_holdings` on a payment's review and the
        Treasury's cure on its own payment (Pathfinder's S11 cures its funding payment the same way); `admin` is the credential, or the
        reader that opens admin.env now that a credit is about to be made (§3.3). The answer is classified as Rule 13 asks (`credit_words`):
        credited or deduped with the platform's balance; the platform's refusal of the credential in its own words, the same on retry;
        the harness's or the deployment's mistake; a fault. Anything but a credit fails S7 naming it, and no credential fails S7 with the
        spec's sentence.
        """
        if callable(admin):
            admin = admin()
        if admin is None:
            raise StationStop(T.NO_GAS_CREDIT_ROAD_SENTENCE, prerequisite=NO_ADMIN_CREDENTIAL)
        workspace = runner.facts.get("workspace")
        account_id = None
        if isinstance(workspace, dict):  # the session's workspace (S1), or GET /v1/workspace's whole answer (S5, S7): either names the platform account
            inner = workspace.get("workspace") if isinstance(workspace.get("workspace"), dict) else {}
            account_id = workspace.get("aapAccountId") or inner.get("aapAccountId")
        if not account_id:
            raise StationStop("the gas credit for %s was not made: the estate's session names no platform account (workspace.aapAccountId), so the admin road has no account to credit" % who)
        founder = runner.people[A.FOUNDER]
        # one key per credit of this run for this workspace — the platform dedupes a repeated key, so a second credit (the review's shortfall
        # cured with more gas) carries its own ordinal
        ordinal = 1 + sum(1 for r in self.facts["gas_credits"] if r.get("who") == who)
        body = {"amount_usd_cents": int(cents), "reason": T.ADMIN_CREDIT_REASON % self.run_stamp,
                "idempotency_key": "aer360-harness-%s-%s-gas-%d" % (self.run_stamp, runner.estate["client_id"], ordinal)}
        url = admin["base"] + T.ADMIN_CREDIT_ROUTE % account_id
        who_said = "%s (at the platform's admin road)" % founder.name
        answer = self.request_outside(who_said, "POST", url, body, station, headers={"Authorization": "Bearer %s" % admin["key"]})
        outcome, words = self.credit_words(answer, who)
        self.step(station, answer, "201 with the line and the balance (the platform's own figures: balance_usd_cents, reserved_usd_cents, available_usd_cents), or 200 deduped "
                  "for a key already credited; a refusal in the platform's words (Spec 154 §1; the reason \"%s\")" % body["reason"], words, body, who_said)
        balance = answer.json.get("balance") if isinstance(answer.json, dict) and isinstance(answer.json.get("balance"), dict) else None
        record = {"who": who, "account_id": account_id, "amount_usd_cents": int(cents), "reason": body["reason"], "idempotency_key": body["idempotency_key"],
                  "status": answer.status, "outcome": outcome, "said": words, "balance_after": balance}
        self.facts["gas_credits"].append(record)
        if outcome not in ("credited", "deduped"):
            raise StationStop("the gas credit for %s was not made: %s" % (who, words))
        return record

    @staticmethod
    def credit_words(answer: Answer, who: str) -> Tuple[str, str]:
        """The platform's answer to a credit, classified — what happened, in the platform's own words (internal/api/middleware.go, gas_handlers.go, internal/gas/credit.go)."""
        body = answer.json if isinstance(answer.json, dict) else None
        said = body.get("error") if body is not None and isinstance(body.get("error"), str) else None
        if answer.status == 0:
            return "unreachable", "the platform could not be reached: %s" % answer.text
        if answer.ok and body is not None and isinstance(body.get("balance"), dict):
            balance = body["balance"]
            line = body.get("line") if isinstance(body.get("line"), dict) else {}
            outcome = "deduped" if body.get("deduped") else "credited"
            return outcome, "%s %s %s (line %s): balance %s, available %s%s" % (
                who, outcome, T.format_usd_cents(line.get("amount_usd_cents") or 0), line.get("id"), T.format_usd_cents(balance.get("balance_usd_cents") or 0),
                T.format_usd_cents(balance.get("available_usd_cents") or 0), (" — %s" % body["note"]) if body.get("note") else "")
        if answer.ok:
            return "unreadable", "the platform answered HTTP %d in a shape the harness will not read: %s" % (answer.status, answer.text[:300])
        if answer.status in (401, 403):
            return "refused", "refused: the platform refused the admin credential (HTTP %d): %s — the answer will be the same until the credential in %s is replaced" % (
                answer.status, said or answer.text[:300], T.ADMIN_ENV_FILE)
        if 400 <= answer.status < 500:
            return "malformed", "the platform refused the harness's question (HTTP %d): %s — a mistake of the harness or of the deployment, not the estate's" % (answer.status, said or answer.text[:300])
        return "fault", "the platform answered a fault (HTTP %d): %s" % (answer.status, said or answer.text[:300])

    @staticmethod
    def gas_credit_for(ceiling_cents: Optional[int]) -> int:
        """
        What a workspace is credited to cure one GAS_SHORTFALL (Spec T14 §3's sizing; Spec T26 §2): U3's ten dollars — or, where the
        refusal's ceiling says the run's reservations (the creations' quotes and the executions') would exceed them, the next ten dollars
        above twice that ceiling (U3: "if they estimate that their transactions are large, they will need to put more"). Pure arithmetic
        on the platform's own figure; nothing marked up.
        """
        if not isinstance(ceiling_cents, int) or ceiling_cents <= 0:
            return T.GAS_CREDIT_USD_CENTS
        need = 2 * ceiling_cents
        return max(T.GAS_CREDIT_USD_CENTS, -(-need // T.GAS_CREDIT_USD_CENTS) * T.GAS_CREDIT_USD_CENTS)

    # -- S7a: the gas refusal, proved before any gas is credited (Spec T14 §3) — or not provable, a finding (Spec T26 §3.2) ----------
    @staticmethod
    def ceiling_in_evidence(evidence: str) -> Optional[int]:
        """The set's ceiling in cents from the gas gate's own evidence sentence — "this set needs at most US$<x> of gas" (execution.ts gasAccountPreflight, formatUsdCents) — or None where it does not say."""
        found = CEILING_IN_EVIDENCE.search(evidence or "")
        return int(found.group(1)) * 100 + int(found.group(2)) if found else None

    def prove_the_gas_refusal(self, clerk: Person, rows: List[Dict[str, Any]], gas: Optional[Dict[str, Any]], usdc_before: Optional[int]) -> Dict[str, Any]:
        """
        With Harness Holdings' gas account below the review's ceiling, the set of three is submitted to the review (POST /v1/sets/review,
        which creates nothing) and the gas gate must refuse GAS_SHORTFALL in U3's sentence with both figures — "Your gas account holds
        US$… This set needs at most US$… of gas. Nothing was sent. Buy gas below." — the first the figure the harness read from GET
        /v1/gas/account, the second the gate's own ceilingUsdCents; and no payment may have left: the runs register carries no new run
        and Holdings' USDC is unchanged. Proved, S7a passes. A gate that admits the set because the balance already covers the ceiling is
        a note under S7 since Spec T31 §1.4 (a finding before it), never a fail and never a cause for a credit (Spec T26 §3.2: "S7a not provable this run: Harness Holdings' gas
        account holds US$X, and this set needs at most US$Y; the gate admitted the set, which is right" — the estate did right; the
        refusal cannot be met this run). A refusal naming other figures, a refusal for another cause, or a payment that left fails S7
        naming it. Spec T28: the review's duplicate screen is read and each warning judged, as at every review S7 makes; where all name
        payments of an earlier run the set is reviewed again with the founder's acknowledgement and the gate must pass — S7a is judged on
        the first review, and creates nothing either way — and a warning outside the bound is a finding that fails S7 (`repeat_failure`).
        """
        record: Dict[str, Any] = {"verdict": "not proved", "available": None, "ceiling": None, "sentence": None, "said": None, "left": None, "detail": None,
                                  "repeats": None, "repeat_failure": None}
        self.facts["s7a"] = record
        available = gas.get("availableUsdCents") if isinstance(gas, dict) else None
        if not isinstance(available, int) or isinstance(available, bool):
            record.update(verdict="failed", said="S7a failed: Harness Holdings' gas account could not be read, so there is no figure to hold the sentence against")
            return record
        record["available"] = available
        register = self.request(clerk, "GET", "/v1/sets", None, "S7")
        self.step("S7", register, "the runs register before S7a's review, so a run the review created would be seen", "answered" if register.ok else register.sentence(), None, clerk.name)
        self.remember_runs(register.json)
        before_ids = {str(s.get("id")) for s in ((register.json or {}).get("sets") or [])} if isinstance(register.json, dict) else set()
        body = {"pays": rows, "duplicatesAcknowledged": False}
        review = self.request(clerk, "POST", "/v1/sets/review", body, "S7")
        expected = ("S7a: the gas gate (%s) refusing %s in U3's sentence with the figures the harness read — \"Your gas account holds %s. This set needs at most US$<the gate's ceilingUsdCents> "
                    "of gas. Nothing was sent. Buy gas below.\" — and nothing created (Spec 104 §4)" % (T.GAS_GATE, T.GAS_SHORTFALL, T.format_usd_cents(available)))
        payload = review.json if review.ok and isinstance(review.json, dict) else None
        if payload is None:
            self.step("S7", review, expected, review.sentence(), body, clerk.name)
            record.update(verdict="failed", said="S7a failed: the review answered %s, not the gas gate's refusal" % review.sentence())
            return record
        gates = [g for g in (payload.get("gates") or []) if isinstance(g, dict)]
        gate = next((g for g in gates if g.get("gate") == T.GAS_GATE), None)
        refusals = [r for r in ((gate or {}).get("refusals") or []) if isinstance(r, dict)]
        shortfall = next((r for r in refusals if r.get("code") == T.GAS_SHORTFALL), None)
        # the duplicate screen's warnings are judged below (Spec T28); a refusal of any other code is noted as before
        others = [r for g in gates for r in (g.get("refusals") or []) if isinstance(r, dict) and r.get("code") not in (T.GAS_SHORTFALL, DUPLICATE_UNACKNOWLEDGED)]
        if gate is None:
            result = "the review carries no %s gate (gates: %s)" % (T.GAS_GATE, ", ".join(str(g.get("gate")) for g in gates) or "none")
            record.update(verdict="failed", said="S7a failed: " + result)
        elif shortfall is None and gate.get("passed") is True:
            # Spec T26 §3.2: the account covers the ceiling and the gate rightly admits the set — a finding under S7 and in the Findings, never
            # a fail, never a cause for a credit; the ceiling is read from the gate's own evidence sentence (execution.ts gasAccountPreflight)
            evidence = str(gate.get("evidence") or "")
            ceiling = self.ceiling_in_evidence(evidence)
            result = "the gate admits the set: %s" % evidence
            said = T.S7A_NOT_PROVABLE_SENTENCE % (T.format_usd_cents(available),
                                                   T.format_usd_cents(ceiling) if ceiling is not None else "a ceiling the gate's evidence does not state (%s)" % evidence)
            record.update(verdict="not provable", ceiling=ceiling, said="%s: %s" % (T.S7A_NOT_PROVABLE_PROBE, said))
            # Spec T31 §1.4: not provable is a note, not a finding — the estate did right, and the station's outcome is the payments' alone
            self.note("S7", "%s: %s" % (T.S7A_NOT_PROVABLE_PROBE, said))
        elif shortfall is None:
            result = "the gate refused, but not for want of gas: %s" % ("; ".join("%s: %s" % (r.get("code"), r.get("message")) for r in refusals) or gate.get("evidence"))
            record.update(verdict="failed", said="S7a failed: " + result)
        else:
            detail = shortfall.get("detail") if isinstance(shortfall.get("detail"), dict) else {}
            ceiling_text = str(detail.get("ceilingUsdCents", ""))
            ceiling = int(ceiling_text) if INTEGER_TEXT.match(ceiling_text) else None
            record.update(ceiling=ceiling, sentence=shortfall.get("message"), detail=detail)
            wanted = T.gas_set_shortfall_sentence(available, ceiling) if ceiling is not None else None
            if wanted is not None and shortfall.get("message") == wanted and str(detail.get("availableUsdCents")) == str(available):
                result = "refused as U3 says: %s" % shortfall.get("message")
                record.update(verdict="proved", said="S7a proved: the review refused %s — \"%s\" — naming the %s the harness read and the gate's ceiling %s" % (
                    T.GAS_SHORTFALL, shortfall.get("message"), T.format_usd_cents(available), T.format_usd_cents(ceiling)))
            else:
                result = "refused, but naming other figures: %r (the harness read %s available; the gate's detail says available %s, ceiling %s)" % (
                    shortfall.get("message"), T.format_usd_cents(available), detail.get("availableUsdCents"), detail.get("ceilingUsdCents"))
                record.update(verdict="failed", said="S7a failed: the refusal names other figures — it says %r; the harness read %s available, and the gate's detail says available %s, ceiling %s" % (
                    shortfall.get("message"), T.format_usd_cents(available), detail.get("availableUsdCents"), detail.get("ceilingUsdCents")))
        if others and record["verdict"] != "failed":
            self.note("S7", "S7a: the review carried refusals beside the gas gate's: %s" % "; ".join("%s: %s" % (r.get("code"), r.get("message")) for r in others))
        if repeat_warnings(payload) or payload.get("acknowledgeable"):
            result = "%s; %s" % (result, duplicate_gate_words(payload, T.PAYMENT_ASSET))  # the gate and the acknowledgeable list beside it (Spec T28 §3.1)
        self.step("S7", review, expected, result, body, clerk.name)
        # Spec T28: the duplicate screen judged; every warning of an earlier run, the set reviewed again with the founder's acknowledgement — and,
        # S7a creating nothing, no note: a note is a payment's, written when its creation carries the yes
        screen = self.answer_the_duplicate_screen(payload, review, body, "S7a", "S7")
        if screen["verdict"] == "acknowledge":
            again_body = dict(body, duplicatesAcknowledged=True)
            again = self.review_the_run(self, clerk, again_body, "S7", (
                "S7a's set reviewed again with duplicatesAcknowledged true, as the founder's screen sends it (PaymentEntry.tsx) — the duplicate screen (%s) passed, its "
                "evidence ending \"%s\", every warning still naming a payment of an earlier run; the gas gate's answer stands as S7a judged it, and nothing is created "
                "(Spec T28)" % (DUPLICATE_GATE, DUPLICATE_ACKNOWLEDGED_EVIDENCE)))
            screen = self.answer_the_duplicate_screen(again.json if again.ok and isinstance(again.json, dict) else None, again, again_body, "S7a", "S7")
        record["repeats"] = screen
        if screen["verdict"] in ("outside", "refused", "not passed"):
            record["repeat_failure"] = screen["words"]
        register_after = self.request(clerk, "GET", "/v1/sets", None, "S7")
        self.step("S7", register_after, "the runs register after S7a's review: no new run (nothing was sent)", "answered" if register_after.ok else register_after.sentence(), None, clerk.name)
        self.remember_runs(register_after.json)
        after_ids = {str(s.get("id")) for s in ((register_after.json or {}).get("sets") or [])} if isinstance(register_after.json, dict) else set()
        new_ids = sorted(after_ids - before_ids)
        usdc_after, usdc_words, _ = self.read_usdc_balance(self, clerk, "S7", "Harness Holdings")
        left: List[str] = []
        if new_ids:
            left.append("the review created run(s) %s" % ", ".join(new_ids))
        if usdc_before is not None and usdc_after is not None and usdc_after != usdc_before:
            left.append("Harness Holdings' %s moved from %s to %s" % (T.PAYMENT_ASSET, T.usdc_dollars(usdc_before), T.usdc_dollars(usdc_after)))
        record["left"] = left
        if left:
            record.update(verdict="failed", said="S7a failed: a payment left — %s" % "; ".join(left))
        elif record["verdict"] == "proved":
            record["said"] += "; nothing left (no new run in the register; Holdings' %s unchanged at %s)" % (
                T.PAYMENT_ASSET, T.usdc_dollars(usdc_after) if usdc_after is not None else "a figure the estate could not say")
        if screen["words"]:
            record["said"] = "%s; %s" % (record["said"], screen["words"])
        return record

    # -- one payment through the estate's own road, judged on money that moved (Spec 104 §2; Spec T14 §4) --------------------------
    def pay(self, runner: "Runner", author: Person, key: str, row: Dict[str, Any], amount_minor: int, payee_address: str, signers: Sequence[Person],
            expect_words: str, read_payee_balance: Callable[[], Tuple[Optional[int], str]], station: str = "S7",
            cure: Optional[Callable[[Dict[str, Any]], bool]] = None, more_gas: Optional[Callable[[Optional[int]], bool]] = None,
            confirm_repeats: bool = False, wallet_id: Optional[str] = None, asset: str = T.PAYMENT_ASSET,
            judge_review: Optional[Callable[[Answer], Optional[str]]] = None) -> Dict[str, Any]:
        """
        The review; the run created and submitted; the signers pressing in the spec's order while the run waits, until the estate reports
        it approved (each refusal in the estate's words, never retried; `cure` may mend one refusal once and ask for the same press again —
        the Treasury founder's seat); the run executed by its author (POST /v1/sets/{id}/execute: the estate quotes, signs, sponsors and
        sends through the platform's gas roads and waits for the platform to report the operation landed); the run read until its
        instruction is terminal; the payee's USDC before and after. `more_gas` may credit the workspace once where the review's gas gate
        refuses GAS_SHORTFALL, and the review is asked again — the one road a gas credit takes (Spec T26 §2); a credit that could not be
        made fails the station naming the refusal that needed it (§3.3), and a second GAS_SHORTFALL after the credit fails it naming both
        figures, the platform not having credited what it said it did (§3.1). The trail's row is read afterwards by `judge_landing`.
        `confirm_repeats` (Spec T28, S7's payments and the Treasury's; Pathfinder's S11 leaves it off) reads the duplicate screen after each
        review (`answer_the_duplicate_screen`): where every warning names a payment of an earlier run the review is made again with
        duplicatesAcknowledged true — read before any credit, so a payment that will not be made is never credited for — its gate must pass,
        and the run is created with the acknowledgement; the creation's own screen is judged the same way before the run is submitted, and the
        notes are written once it has passed. A warning outside the bound, a refused second review or a gate that does not pass creates
        nothing — at the creation, leaves the run a draft — and the payment's line says so.
        """
        record: Dict[str, Any] = {"key": key, "amount_minor": amount_minor, "payee": payee_address, "set_id": None, "instruction_id": None, "review": None, "created": None,
                                  "refusal": None, "submitted": None, "approvals_required": None, "approvals": [], "executed": None, "view": None, "status": None,
                                  "set_status": None, "tx_hash": None, "failure_reason": None, "gas_value": None, "user_op_hash": None, "gas_debit_cents": None,
                                  "gas_debit": None, "balance_before": None, "balance_after": None, "before_words": None, "after_words": None, "landed": False,
                                  "said": None, "failure": None, "spoken": [], "repeats": None, "repeats_said": None}
        before, before_words = read_payee_balance()
        record.update(balance_before=before, before_words=before_words)
        review_body = {"pays": [row], "duplicatesAcknowledged": False}
        if wallet_id is not None:
            review_body["walletId"] = wallet_id  # Spec T29 §3.3: the wallet the run leaves from (spec 110, item 4) — a Solana payment leaves the Solana wallet, under its own key
        cured: Optional[Dict[str, Any]] = None  # the one credit made for this payment's GAS_SHORTFALL (Spec T26 §2: once per refusal)
        screen: Optional[Dict[str, Any]] = None  # Spec T28: the last review's duplicate screen, judged
        for _ in range(3):  # the review; again with the founder's acknowledgement (Spec T28) or after a cure; once more where the acknowledged review is short of gas
            acknowledging = review_body["duplicatesAcknowledged"] is True
            review = self.review_the_run(runner, author, review_body, station, (
                "the review asked again with duplicatesAcknowledged true, as the founder's screen sends it (PaymentEntry.tsx) — the duplicate screen (%s) passed, its "
                "evidence ending \"%s\", every warning still naming a payment of an earlier run; then the run is created with the acknowledgement (Spec T28); %s" % (
                    DUPLICATE_GATE, DUPLICATE_ACKNOWLEDGED_EVIDENCE, expect_words)) if acknowledging else
                "the gates' review of the run before anything is created — the gas gate reading the gas account and one dry quote (Spec 104 §4); %s" % expect_words,
                read_the_screen=confirm_repeats)
            record["review"] = review.json if review.ok else review.sentence()
            if confirm_repeats:
                screen = self.answer_the_duplicate_screen(review.json if review.ok and isinstance(review.json, dict) else None, review, review_body, key, station)
                record["repeats"] = screen
                if screen["verdict"] in ("outside", "refused", "not passed"):
                    # Spec T28 §3.1, §4: nothing is created — the line carries what the estate said and why the harness did not say yes
                    record.update(failure=screen["failure"], said="; ".join(record["spoken"] + [screen["words"]]))
                    return record
                if screen["verdict"] == "acknowledge":
                    # the founder's acknowledgement before any cure: no gas is credited for a payment the screen has not yet let through
                    review_body = dict(review_body, duplicatesAcknowledged=True)
                    continue
                if screen["verdict"] == "confirmed" and screen["words"] not in record["spoken"]:
                    record["spoken"].append(screen["words"])  # said once, where a cure asks the acknowledged review again
                    record["repeats_said"] = screen["words"]
            shortfall = self.gas_shortfall_of(review)
            if shortfall is None or more_gas is None:
                break
            detail = shortfall.get("detail") if isinstance(shortfall.get("detail"), dict) else {}
            if cured is not None:
                # Spec T26 §3.1: a second GAS_SHORTFALL after the credit — the platform did not credit what it said it did; both figures travel
                balance_after = cured.get("balance_after") if isinstance(cured.get("balance_after"), dict) else {}
                said_available = balance_after.get("available_usd_cents")
                gate_available = str(detail.get("availableUsdCents", ""))
                raise StationStop(T.GAS_CREDIT_HOLLOW_SENTENCE % (
                    T.GAS_SHORTFALL, cured.get("who"), T.format_usd_cents(cured.get("amount_usd_cents") or 0),
                    T.format_usd_cents(said_available) if isinstance(said_available, int) else "a balance the platform did not state",
                    T.format_usd_cents(gate_available) if INTEGER_TEXT.match(gate_available) else "a figure the gate's detail does not state", shortfall.get("message")))
            ceiling_text = str(detail.get("ceilingUsdCents", ""))
            credits_before = len(self.facts["gas_credits"])
            try:
                if not more_gas(int(ceiling_text) if INTEGER_TEXT.match(ceiling_text) else None):
                    break
            except StationStop as err:
                # Spec T26 §3.3: a credit that could not be made — no credential filed, the platform's refusal, an admin road that cannot be
                # reached — fails the station only because this refusal needed it, and the station's line names the refusal before what stopped the cure
                raise StationStop(err.sentence, prerequisite=err.prerequisite, because=T.GAS_CURE_NEEDED_CLAUSE % (T.GAS_SHORTFALL, shortfall.get("message")))
            cured = self.facts["gas_credits"][credits_before] if len(self.facts["gas_credits"]) > credits_before else {}
            record["spoken"].append("the review refused %s (%s); gas credited and the review asked again" % (T.GAS_SHORTFALL, shortfall.get("message")))
            if cured.get("said"):
                record["spoken"].append(cured["said"])
        if judge_review is not None:
            # Spec T29 §3.3: the harness's own judgment of the last review before anything is created — the one-dollar total and the sandbox allowance at
            # the estate's valuation, or a closed road told by name — a sentence stops here with nothing created; a prerequisite stops the station
            verdict = judge_review(review)
            if verdict is not None:
                record.update(failure=verdict, said="; ".join(record["spoken"] + [verdict]), judged_at_review=True)
                return record
        create_body = dict(review_body)
        # Spec T28: the yes travels only where the last review judged a repeat of an earlier run and showed the gate taking it — nothing judged, nothing acknowledged
        create_body["duplicatesAcknowledged"] = bool(screen and screen["verdict"] == "confirmed" and screen["warnings"])
        create_body.update({"idempotencyKey": "aer360-harness-%s-%s" % (self.run_stamp, key), "reference": "Harness payment %s" % key})
        created = runner.request(author, "POST", "/v1/sets", create_body, station)
        runner.step(station, created, "201 with the run in draft and its review%s" % (
            "; duplicatesAcknowledged true, the repeat of an earlier run the founder confirmed, and the creation's own screen judged the same way before the run "
            "is submitted (Spec T28)" if create_body["duplicatesAcknowledged"] else ""), "created" if created.ok else created.sentence(), create_body, author.name)
        if not created.ok or not isinstance(created.json, dict):
            record.update(refusal=created.sentence(), failure="refused at creation", said="; ".join(
                ([record["repeats_said"]] if record["repeats_said"] else []) + ["refused at creation — %s" % created.sentence()]))
            return record
        record["created"] = created.json
        set_view = created.json.get("set") if isinstance(created.json.get("set"), dict) else {}
        set_id = str(set_view.get("id"))
        record["set_id"] = set_id
        instructions = [i for i in (set_view.get("instructions") or []) if isinstance(i, dict)]
        record["instruction_id"] = str(instructions[0].get("id")) if instructions else None
        if confirm_repeats:
            # Spec T28: createSet runs the screen again with the body's acknowledgement, and the yes covers whatever it finds — so its finding is
            # judged too, before this creation's own instructions are counted as this run's, and before anything is submitted
            payload = created.json.get("review") if isinstance(created.json.get("review"), dict) else None
            at_creation = self.answer_the_duplicate_screen(payload, created, create_body, key, station, created_set=set_id)
            if at_creation["verdict"] == "outside":
                record.update(failure=at_creation["failure"], said="; ".join(record["spoken"] + [at_creation["words"]]))
            elif create_body["duplicatesAcknowledged"]:
                self.note_the_repeats_confirmed(at_creation["warnings"] if duplicate_gate_of(payload) is not None else screen["warnings"], station)
        for instruction in instructions:  # Spec T28: an instruction this run created is never a repeat the founder confirms, nor is a row that repeats it
            if instruction.get("id"):
                self.facts["instructions_created"][str(instruction["id"])] = {"key": key, "set_id": set_id, **{k: instruction.get(k) for k in (
                    "address", "chain", "asset", "amountMinor", "invoiceRef")}}
        if record["failure"]:
            return record  # the run stands a draft: never submitted, nothing moved
        submitted = runner.request(author, "POST", "/v1/sets/%s/submit" % set_id, {}, station)
        runner.step(station, submitted, "status pending_approval with approvalsRequired, or approved where the estate asks no second hand; %s" % expect_words,
                    "answered" if submitted.ok else submitted.sentence(), {}, author.name)
        record["submitted"] = submitted.json if submitted.ok else submitted.sentence()
        if not submitted.ok or not isinstance(submitted.json, dict):
            record.update(failure="not submitted", said="; ".join(([record["repeats_said"]] if record["repeats_said"] else []) + [
                "created; the submit answered %s" % submitted.sentence()]))
            return record
        status = str(submitted.json.get("status"))
        required = submitted.json.get("approvalsRequired")
        record["approvals_required"] = required
        spoken: List[str] = record["spoken"] + ["submitted: status %s, approvalsRequired %s" % (status, required)]
        cured = False
        for signer in signers:
            if status != "pending_approval":
                break
            if not signer.signed_in:
                spoken.append("%s has no session to sign with" % signer.name)
                continue
            outcome = self.sign_the_run(runner, signer, set_id, station)
            record["approvals"].append(outcome)
            spoken.append(outcome["said"])
            if outcome.get("status_after") is None and cure is not None and not cured and outcome.get("refusal_code") == "ROLE_NOT_GRANTED":
                cured = True
                if cure(outcome):
                    outcome = self.sign_the_run(runner, signer, set_id, station)
                    record["approvals"].append(outcome)
                    spoken.append(outcome["said"])
            if outcome.get("status_after") is not None:
                status = str(outcome["status_after"])
        record["status_after_signing"] = status
        if status == "pending_approval":
            record.update(status=status, set_status=status, failure="waits with nobody left to sign", said="; ".join(spoken) + "; nobody left to sign, so the run waits and nothing was sent")
            return record
        if status != "approved":
            record.update(status=status, set_status=status, failure="not approved: %s" % status, said="; ".join(spoken))
            return record
        executed = runner.request(author, "POST", T.SET_EXECUTE_ROUTE % set_id, {}, station, retry=False)
        runner.step(station, executed, "the run executed through the platform's gas roads (Spec 104 §2): the estate quotes, signs, sponsors and sends, waits for the platform to report the "
                    "operation landed, and answers setStatus and each instruction's status and txHash; a refusal in the estate's words, never retried", "answered" if executed.ok else executed.sentence(), {}, author.name)
        record["executed"] = executed.json if executed.ok else executed.sentence()
        if not executed.ok:
            spoken.append("execute answered %s" % executed.sentence())
        view = self.read_until_terminal(runner, author, set_id, station, executed.ok)
        record["view"] = view
        set_row = view.get("set") if isinstance(view, dict) and isinstance(view.get("set"), dict) else {}
        instruction = next((i for i in (set_row.get("instructions") or []) if isinstance(i, dict)), None) or {}
        record.update(set_status=set_row.get("status"), status=instruction.get("status"), tx_hash=instruction.get("txHash"), failure_reason=instruction.get("failureReason"),
                      gas_value=instruction.get("gasValue"))
        if instruction.get("id") and not record["instruction_id"]:
            record["instruction_id"] = str(instruction.get("id"))
        after, after_words = read_payee_balance()
        record.update(balance_after=after, after_words=after_words, spoken=spoken)
        return record

    def sign_the_run(self, runner: "Runner", signer: Person, set_id: str, station: str) -> Dict[str, Any]:
        """One signer's press on a waiting run: the digest-bound challenge, then the approval with the passkey's assertion — once, never retried; a refusal in the estate's words."""
        expected = ("the digest-bound challenge %s's passkey signs; or a refusal in the estate's words — ROLE_NOT_GRANTED where the estate admits the approver standing alone, "
                    "SUBMITTER_MAY_NOT_APPROVE where the charter says so — never retried" % signer.name)
        sent: Dict[str, Any] = {}

        def press() -> Answer:
            challenge = runner.request(signer, "POST", "/v1/approvals/%s/challenge" % set_id, {}, station)
            sent["challenge"] = challenge
            if not challenge.ok or not isinstance(challenge.json, dict):
                runner.step(station, challenge, expected, challenge.sentence(), {}, signer.name)
                sent.pop("body", None)
                return challenge
            runner.step(station, challenge, expected, "answered", {}, signer.name)
            sent["body"] = {"response": runner.assertion_for(signer, str(challenge.json.get("challenge")), station)}
            return runner.request(signer, "POST", "/v1/approvals/%s/approve" % set_id, sent["body"], station, retry=False)

        # Spec T31 §1.5: a counter the estate refuses as low, with the figure it expects, is adopted and the press made once more
        approved = runner.press_once_more_on_the_counter(station, signer, press)
        challenge = sent["challenge"]
        record: Dict[str, Any] = {"who": signer.name, "key": signer.key, "credential": signer.credential_id, "status": challenge.status, "refusal_code": None, "status_after": None, "given": None, "said": None}
        if "body" not in sent:
            record.update(refusal_code=(challenge.refusal or {}).get("code") if challenge.refusal else None, said="%s refused (%s)" % (signer.name, challenge.sentence()))
            return record
        body = sent["body"]
        runner.step(station, approved, "status approved where %s's signature meets approvalsRequired, else pending_approval with approvalsGiven" % signer.name,
                    "answered" if approved.ok else approved.sentence(), body, signer.name)
        record["status"] = approved.status
        if not approved.ok or not isinstance(approved.json, dict):
            record.update(refusal_code=(approved.refusal or {}).get("code") if approved.refusal else None, said="%s refused at the press (%s)" % (signer.name, approved.sentence()))
            return record
        record.update(status_after=approved.json.get("status"), given=approved.json.get("approvalsGiven"),
                      said="%s signed (%s of %s): %s" % (signer.name, approved.json.get("approvalsGiven"), approved.json.get("approvalsRequired"), approved.json.get("status")))
        return record

    def read_until_terminal(self, runner: "Runner", person: Person, set_id: str, station: str, executed: bool) -> Optional[Dict[str, Any]]:
        """GET /v1/sets/{id} until every instruction is terminal (confirmed, failed, rejected) and the run is settled — a bounded number of reads over a bounded wait; once where nothing was executed."""
        view: Optional[Dict[str, Any]] = None
        reads = LANDING_READS if executed else 1
        for attempt in range(reads):
            answer = runner.request(person, "GET", "/v1/sets/%s" % set_id, None, station)
            runner.step(station, answer, "the run as the register shows it: the instruction confirmed (the platform reported the operation landed) or failed, with its txHash; the run settled",
                        "answered" if answer.ok else answer.sentence(), None, person.name)
            if not answer.ok or not isinstance(answer.json, dict):
                return view
            view = answer.json
            set_row = view.get("set") if isinstance(view.get("set"), dict) else {}
            instructions = [i for i in (set_row.get("instructions") or []) if isinstance(i, dict)]
            if all(str(i.get("status")) in T.INSTRUCTION_TERMINAL_STATES for i in instructions) and str(set_row.get("status")) in T.SET_TERMINAL_STATES:
                return view
            if attempt < reads - 1:
                self.sleep(LANDING_WAIT_SECONDS)
        return view

    # -- the duplicate screen, answered as a founder answers it, and only then (Spec T28) -------------------------------------------------
    def remember_runs(self, register: Any) -> None:
        """
        Each instruction's run, read off a runs register this run already read (GET /v1/sets: every run's view carries its instructions, each with
        its id and setId) — so a note can say which earlier run the estate remembered, with no call of its own.
        """
        if not isinstance(register, dict):
            return
        for row in register.get("sets") or []:
            for instruction in (row.get("instructions") or []) if isinstance(row, dict) else []:
                if isinstance(instruction, dict) and instruction.get("id"):
                    self.facts["runs_seen"][str(instruction["id"])] = str(instruction.get("setId") or row.get("id"))

    def run_of(self, instruction_id: Any) -> str:
        """The run an instruction belongs to, as a runs register this run read names it, or the words for one that never listed it."""
        return self.facts["runs_seen"].get(str(instruction_id)) or "not named: instruction %s is in no runs register this run read" % instruction_id

    def repeat_short_words(self, warning: Dict[str, Any], asset: str) -> str:
        payee, amount, reference, sent_at, previous = repeat_facts(warning, asset)
        return "%s %s under %s, paid on %s (run %s)" % (payee, amount, reference, sent_at, self.run_of(previous))

    def review_the_run(self, runner: "Runner", author: Person, body: Dict[str, Any], station: str, expected: str, read_the_screen: bool = True) -> Answer:
        """
        One POST /v1/sets/review and its evidence. Spec T28 §3.1: where the screen names a repeat, or the review carried the founder's
        acknowledgement, the result says the duplicate screen as the estate answered it, the warnings word for word and the acknowledgeable
        list beside it; a review the screen is silent on reads "answered", as before.
        """
        review = runner.request(author, "POST", "/v1/sets/review", body, station)
        result = "answered" if review.ok else review.sentence()
        if read_the_screen and review.ok and isinstance(review.json, dict) and (
                body.get("duplicatesAcknowledged") is True or repeat_warnings(review.json) or review.json.get("acknowledgeable")):
            result = "answered; %s" % duplicate_gate_words(review.json, T.PAYMENT_ASSET)
        runner.step(station, review, expected, result, body, author.name)
        return review

    def answer_the_duplicate_screen(self, payload: Optional[Dict[str, Any]], answer: Answer, sent: Dict[str, Any], key: str, station: str,
                                    created_set: Optional[str] = None) -> Dict[str, Any]:
        """
        Spec T28 §3.1: one answer's duplicate screen — a review's, or, with `created_set`, the creation's own (createSet runs the gates again
        with the body's acknowledgement, and the 201 carries what its screen found) — read, and every DUPLICATE_UNACKNOWLEDGED refusal judged
        by `repeat_within_bound` against this run's start, the instructions it created and the row reviewed. `verdict`:
          none         the screen names nothing to acknowledge — as today
          acknowledge  every warning names a payment of an earlier run: the review is made again with duplicatesAcknowledged true
          confirmed    the review made with the acknowledgement passed the gate, its evidence ending "acknowledged by the author" where it names a
                       repeat, every warning still of an earlier run — or, at the creation, every warning its screen found is of an earlier run
          outside      a warning of this run, or one the harness cannot bound: a finding in the estate's words with its detail
          refused      the review made with the acknowledgement was refused, its words travelling
          not passed   that review answered, and its gate did not pass as the acknowledgement asks
        with `warnings` (the judged ones: a creation's notes are written from them), `failure` (the line's word where it stops) and `words`.
        Whatever stops here creates nothing — or, at the creation, leaves the run a draft, never submitted.
        """
        acknowledging = sent.get("duplicatesAcknowledged") is True
        out: Dict[str, Any] = {"verdict": "none", "words": "", "warnings": [], "failure": None}
        stop = ("the run %s was created with the acknowledgement and stands a draft, never submitted: nothing moved" % created_set if created_set else
                "the acknowledgement goes no further, and nothing was created" if acknowledging else "not acknowledged, and nothing was created")
        if payload is None:
            if acknowledging and not created_set:
                out.update(verdict="refused", failure="the second review was refused",
                           words="the review asked again with the founder's acknowledgement answered %s; nothing was created (Spec T28)" % answer.sentence())
            return out
        pays = [p for p in (sent.get("pays") or []) if isinstance(p, dict)]
        judged: List[Dict[str, Any]] = []
        for warning in repeat_warnings(payload):
            index = warning.get("rowIndex")
            row = pays[index] if isinstance(index, int) and 0 <= index < len(pays) else {}
            kind, why = repeat_within_bound(warning, self.started_at, self.facts["instructions_created"], row)
            judged.append({"warning": warning, "asset": str(row.get("asset") or T.PAYMENT_ASSET), "kind": kind, "why": why})
            self.facts["repeats"].append({"key": key, "acknowledging": acknowledging, "at_creation": bool(created_set), "detail": warning.get("detail"),
                                          "message": warning.get("message"), "kind": kind, "why": why})
        out["warnings"] = judged
        outside = [j for j in judged if j["kind"] != REPEAT_EARLIER]
        if outside:
            expected = ("the duplicate screen silent, or naming only payments of an earlier run: previouslySentAt before this run began (%s), previousInstructionId not an "
                        "instruction this run created, and the row no repeat of a payment this run created (Spec T28)" % self.started_at)
            for j in outside:
                self.finding(station, (REPEAT_WITHIN_RUN_PROBE if j["kind"] == REPEAT_WITHIN_RUN else REPEAT_UNBOUNDED_PROBE) % key, sent, answer, expected,
                             "%s; %s; %s" % (repeat_words(j["warning"], j["asset"]), j["why"], stop))
            within_run = any(j["kind"] == REPEAT_WITHIN_RUN for j in outside)
            out.update(verdict="outside", failure="a duplicate within this run, not acknowledged" if within_run else "a duplicate the harness cannot bound, not acknowledged",
                       words="the duplicate screen named %s — %s; a finding, %s (Spec T28)" % (
                           "a payment of this run" if within_run else "a payment this run cannot bound",
                           "; ".join("%s (%s)" % (repeat_words(j["warning"], j["asset"]), j["why"]) for j in outside), stop))
            return out
        if created_set:
            out["verdict"] = "confirmed" if judged else "none"
            return out
        if not acknowledging:
            if judged:
                out["verdict"] = "acknowledge"
            return out
        gate = duplicate_gate_of(payload) or {}
        if gate.get("passed") is not True or (judged and not str(gate.get("evidence") or "").endswith(DUPLICATE_ACKNOWLEDGED_EVIDENCE)):
            out.update(verdict="not passed", failure="the duplicate screen did not pass the acknowledgement",
                       words="the review asked again with the founder's acknowledgement did not pass the duplicate screen as the acknowledgement asks — %s; "
                             "nothing was created (Spec T28)" % duplicate_gate_words(payload, T.PAYMENT_ASSET))
            return out
        if judged:
            words = "the duplicate screen named %s; the founder confirmed %s, as a founder would, and the review asked again passed %s: %s (Spec T28)" % (
                "; ".join(self.repeat_short_words(j["warning"], j["asset"]) for j in judged), "it" if len(judged) == 1 else "them", "it" if len(judged) == 1 else "them",
                gate.get("evidence"))
        else:
            words = "the review asked again with the founder's acknowledgement found nothing left to confirm: %s (Spec T28)" % gate.get("evidence")
        out.update(verdict="confirmed", words=words)
        return out

    def note_the_repeats_confirmed(self, judged: Sequence[Dict[str, Any]], station: str) -> None:
        """
        §3.2: one note per warning the founder confirmed, in §2's words — written when the creation carrying the yes succeeds, so the report
        never says a repeat was confirmed for a payment that was not made; one per earlier instruction, once a run.
        """
        for j in judged:
            payee, amount, reference, sent_at, previous = repeat_facts(j["warning"], j["asset"])
            if str(previous) not in self.facts["repeats_confirmed"]:
                self.facts["repeats_confirmed"][str(previous)] = REPEAT_CONFIRMED_NOTE % (payee, amount, reference, sent_at, self.run_of(previous))
                self.note(station, self.facts["repeats_confirmed"][str(previous)])

    @staticmethod
    def gas_shortfall_of(review: Answer) -> Optional[Dict[str, Any]]:
        """The gas gate's GAS_SHORTFALL refusal in a review's payload, or None."""
        payload = review.json if review.ok and isinstance(review.json, dict) else None
        if payload is None:
            return None
        for gate in payload.get("gates") or []:
            if isinstance(gate, dict) and gate.get("gate") == T.GAS_GATE:
                return next((r for r in (gate.get("refusals") or []) if isinstance(r, dict) and r.get("code") == T.GAS_SHORTFALL), None)
        return None

    def read_trail(self, runner: "Runner", person: Person, station: str, expected: str) -> Optional[List[Dict[str, Any]]]:
        """The accountant's audit export (GET /v1/export/audit, oldest first), every page followed by its nextCursor as `since`, up to a bound; None where it could not be read."""
        rows: List[Dict[str, Any]] = []
        since: Optional[str] = None
        for page in range(TRAIL_PAGES_AT_MOST):
            path = "%s?limit=%d%s" % (T.AUDIT_EXPORT_ROUTE, T.AUDIT_EXPORT_LIMIT, ("&since=%s" % urllib.parse.quote(since, safe="")) if since else "")
            answer = runner.request(person, "GET", path, None, station)
            body = answer.json if answer.ok and isinstance(answer.json, dict) else None
            items = [r for r in (body.get("items") or []) if isinstance(r, dict)] if body is not None else None
            runner.step(station, answer, expected, ("%d trail row(s)%s" % (len(items), (" on page %d" % (page + 1)) if page else "")) if items is not None else answer.sentence(), None, person.name)
            if items is None:
                return rows if rows else None
            rows.extend(items)
            since = body.get("nextCursor") if isinstance(body.get("nextCursor"), str) else None
            if not since or not items:
                break
        return rows

    def judge_landing(self, record: Dict[str, Any], trail: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
        """
        Spec T14 §4: the four proofs — the run's status (the instruction confirmed, the run settled: the estate's words for an operation
        the platform reported landed), the userOpHash and the handleOps transaction hash from the trail's instruction.confirmed row, and the
        payee's USDC balance risen by the amount — with the gas debited read from the same row in dollars and reported beside. One proof
        missing fails the payment naming it; a balance that could not be read is not a pass.
        """
        if record.get("executed") is None:
            # THE RUN NEVER REACHED EXECUTION: refused at the review or the creation, not submitted, or waiting with nobody left to sign —
            # told in the words it stopped with (the estate's, where the estate refused), and never judged on proofs it could not have.
            record["landed"] = False
            if record.get("refusal"):
                record["said"] = "refused at creation — %s" % record["refusal"]
                if record.get("repeats_said"):  # Spec T28: what the screen named and the founder confirmed stays in the line beside the refusal
                    record["said"] = "%s; %s" % (record["repeats_said"], record["said"])
                record["failure"] = record.get("failure") or "refused at creation"
            elif not record.get("said"):
                record["said"] = record.get("failure") or "not executed"
            return record
        hits = [r for r in (trail or []) if r.get("action") == T.INSTRUCTION_CONFIRMED and record.get("instruction_id") and str(r.get("subject_id")) == str(record["instruction_id"])]
        detail = hits[-1].get("detail") if hits and isinstance(hits[-1].get("detail"), dict) else {}
        record["user_op_hash"] = detail.get("userOpHash")
        record["gas_debit"] = detail.get("gasDebit")
        debit = str(detail.get("gasDebitUsdCents", ""))
        record["gas_debit_cents"] = int(debit) if INTEGER_TEXT.match(debit) else None
        if not record.get("tx_hash") and detail.get("txHash"):
            record["tx_hash"] = detail.get("txHash")
        before, after, amount = record.get("balance_before"), record.get("balance_after"), int(record["amount_minor"])
        missing: List[str] = []
        if record.get("failure"):
            missing.append(record["failure"])
        if record.get("status") != "confirmed":
            missing.append("the instruction is %s%s" % (record.get("status"), (" (%s)" % record["failure_reason"]) if record.get("failure_reason") else ""))
        if record.get("set_status") != "settled":
            missing.append("the run is %s" % record.get("set_status"))
        if not record.get("tx_hash"):
            missing.append("no handleOps transaction hash")
        if not record.get("user_op_hash"):
            missing.append("no userOpHash on the trail's %s row%s" % (T.INSTRUCTION_CONFIRMED, "" if trail is not None else " (the trail could not be read)"))
        if before is None or after is None:
            missing.append("the payee's balance could not be read (%s)" % (record.get("before_words") if before is None else record.get("after_words")))
        elif after - before != amount:
            missing.append("the payee's %s balance did not rise by %s: %s → %s" % (T.PAYMENT_ASSET, T.usdc_dollars(amount), T.usdc_dollars(before), T.usdc_dollars(after)))
        record["landed"] = not missing
        proofs = "instruction %s, run %s, userOpHash %s, tx %s, payee %s → %s, gas %s" % (
            record.get("status"), record.get("set_status"), record.get("user_op_hash"), record.get("tx_hash"),
            T.usdc_dollars(before) if before is not None else "unread", T.usdc_dollars(after) if after is not None else "unread",
            record.get("gas_debit") or "not on the trail")
        spoken = list(record.get("spoken") or [])
        if record["landed"]:
            spoken.append("landed (+%s): %s" % (T.usdc_dollars(amount), proofs))
            record["failure"] = None
        else:
            spoken.append("not landed — %s (%s)" % ("; ".join(missing), proofs))
            record["failure"] = "; ".join(missing)
        record["said"] = "; ".join(spoken) if spoken else (record.get("said") or "")
        return record

    def treasury_pays_the_shortfall(self, t: "Runner", founder: Person, clerk: Person, shortfall: int, holdings_address: str,
                                    admin: Union[None, Dict[str, str], Callable[[], Optional[Dict[str, str]]]], confirm_repeats: bool = False) -> Dict[str, Any]:
        """
        Spec T14 §2: one payment of one set from Harness Treasury to Harness Holdings' address — a declared one-off of the shortfall —
        approved with the Treasury founder's passkey (the charter names her the payment approver; where the estate refuses her at the
        guard, her seat is granted once and she presses again), executed by her, and waited for until the estate reports it landed.
        Holdings' balance is read before and after through the estate's own road, as the Treasury's payee. Spec T26 §2: where its review
        refuses GAS_SHORTFALL, the Treasury's gas account is credited once, sized by the refusal's ceiling, through `credit_gas` with
        `admin` — the credential, or the reader that opens admin.env then — and the review is asked again; nothing else credits it.
        Spec T28: S7 passes `confirm_repeats`, so the Treasury's review is read for the duplicate screen as the three payments' are.
        """
        row = {"oneOff": {"chain": T.PAYEE_CHAIN, "address": holdings_address, "declared": True, "payeeName": A.ESTATE["company"]},
               "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN, "amountMinor": str(shortfall), "invoiceRef": "HT-%s" % self.run_stamp}

        def cure(outcome: Dict[str, Any]) -> bool:
            body = {"email": T.TREASURY["email"]}
            granted = t.request(founder, "POST", "/v1/approver-seats/grant", body, "S7")
            t.step("S7", granted, "the Treasury founder's own seat, granted once after the guard refused her (%s), so her passkey can approve the float's payment" % outcome.get("said"),
                   "granted" if granted.ok else granted.sentence(), body, founder.name)
            return granted.ok

        def more_gas(ceiling: Optional[int]) -> bool:
            credit = self.credit_gas(t, "S7", admin, T.TREASURY["short"], self.gas_credit_for(ceiling))
            self.facts["money"]["treasury"]["credited"] = self.facts["money"]["treasury"].get("credited", 0) + credit["amount_usd_cents"]
            return True

        record = self.pay(t, founder, "HT", row, shortfall, holdings_address, [founder], "the Treasury's founder approves with her passkey; the run lands and Harness Holdings' %s rises by %s" % (
            T.PAYMENT_ASSET, T.usdc_dollars(shortfall)), lambda: self.read_usdc_balance(self, clerk, "S7", "Harness Holdings")[:2], cure=cure, more_gas=more_gas,
            confirm_repeats=confirm_repeats)
        trail = self.read_trail(t, founder, "S7", "the Treasury's trail: the %s row for its payment — userOpHash, the handleOps txHash, gasDebitUsdCents and gasDebit (Spec 104 §2, §5)" % T.INSTRUCTION_CONFIRMED)
        return self.judge_landing(record, trail)

    def station_s7(self) -> Outcome:
        said: List[str] = []
        try:
            return self.walk_s7(said)
        except StationStop as err:
            # a stop carries what S7 had said before it — the Treasury brought in, the money before — so the line tells the whole road;
            # the missing prerequisite it named travels with it (Spec T19 §3), and the refusal that needed a cure it could not make (Spec T26 §3.3)
            raise StationStop("; ".join(said + ([err.because] if err.because else []) + [err.sentence]), prerequisite=err.prerequisite)

    def walk_s7(self, said: List[str]) -> Outcome:
        clerk = self.clerk()
        payments = A.payments()  # the book in force on PAYEE_CHAIN: T14's on the testnet, Spec T24's one dollar on a real chain
        holder_alone, two_signatures, tiers_read_from = self.tiers()
        failures = 0
        money: Dict[str, Any] = {"treasury": {}, "holdings": {}, "payments": []}
        self.facts["money"] = money
        workspace = self.request(clerk, "GET", "/v1/workspace", None, "S7")
        self.step("S7", workspace, "the workspace: its funding wallet (fundingWallet, with the fund sentence and the chains this deployment pays on, Spec 104 §1) and the platform account it stands on (workspace.aapAccountId)",
                  "answered" if workspace.ok else workspace.sentence(), None, clerk.name)
        view = workspace.json if isinstance(workspace.json, dict) else {}
        funding = view.get("fundingWallet") if isinstance(view.get("fundingWallet"), dict) and view["fundingWallet"].get("address") else None
        if funding and not self.facts.get("funding_wallet"):
            self.facts["funding_wallet"] = funding  # a run resumed past S5 still names the wallet in S8 and the summary
        if isinstance(view.get("workspace"), dict):
            self.facts["workspace"] = view  # the workspace's whole answer, as S5 keeps it; the platform account rides in workspace.aapAccountId
        if funding is None:
            self.note("S7", "Harness Holdings has no funding wallet (%s): the Treasury has no address to fund, and the estate refuses a run without one (routes/sets.ts, requireSourceAccount); see S5" % (
                view.get("fundingWalletAbsence") or workspace.sentence()))

        def read_admin() -> Optional[Dict[str, str]]:
            # Spec T26 §3.3: the admin credential is read only when a credit is about to be made — `credit_gas` is handed this reader and calls
            # it then; a run whose gas accounts cover its sets never opens the file and says nothing of it
            return self.read_admin_env("S7")

        # 1. Harness Holdings' money before: its USDC through the estate's own balances road, its gas account from the platform through the estate (§3, §5)
        if funding is not None:
            h_usdc, h_words, token = self.read_usdc_balance(self, clerk, "S7", "Harness Holdings")
            h_gas, h_gas_words = self.read_gas_account(self, clerk, "S7", "Harness Holdings")
        else:
            h_usdc, h_words, token = None, "Harness Holdings has no funding wallet, so its %s was not read" % T.PAYMENT_ASSET, None
            h_gas, h_gas_words = None, "Harness Holdings' gas account was not read: no funding wallet, so nothing of this run can leave"
        self.facts["usdc_token"] = token
        money["holdings"].update({"usdc_before": h_usdc, "gas_before": (h_gas or {}).get("balanceUsdCents"), "gas_available_before": (h_gas or {}).get("availableUsdCents"), "credited": 0, "received_minor": 0})
        need = sum(int(p.amount_minor) for p in payments)
        shortfall = max(0, need - h_usdc) if (funding is not None and h_usdc is not None) else 0
        # 2. the Treasury (§2): brought in where Holdings is short of the three payments, or where it stands already (a passkey stored by an
        # earlier run, or --treasury-invite for the birth run, which prints the address and stops S7); an estate with no funding wallet has no
        # address to fund, so the Treasury is not asked, and the three payments below record the estate's own refusal
        treasury: Optional[Dict[str, Any]] = None
        t: Optional["Runner"] = None
        t_founder: Optional[Person] = None
        t_usdc: Optional[int] = None
        t_gas: Optional[Dict[str, Any]] = None
        if funding is not None and (shortfall > 0 or self.treasury_invite or self.treasury_passkey_stored()):
            treasury = self.bring_in_the_treasury("S7")
            t = self.treasury
            t_founder = t.founder()
            said.append(treasury["said"])
            t_usdc, t_words, _ = self.read_usdc_balance(t, t_founder, "S7", T.TREASURY["short"])
            t_gas, t_gas_words = self.read_gas_account(t, t_founder, "S7", T.TREASURY["short"])
        elif funding is None:
            t_words = "%s was not brought in: Harness Holdings has no funding wallet, so there is no address to fund" % T.TREASURY["short"]
            t_gas_words = "%s's gas account was not read" % T.TREASURY["short"]
            self.note("S7", t_words)
        else:
            t_words = "%s was not brought in: Harness Holdings holds %s, at or above the three payments' %s, and no Treasury passkey is stored" % (
                T.TREASURY["short"], T.usdc_dollars(h_usdc), T.usdc_dollars(need))
            t_gas_words = "%s's gas account was not read" % T.TREASURY["short"]
        money["treasury"].update({"usdc_before": t_usdc, "gas_before": (t_gas or {}).get("balanceUsdCents"), "address": (treasury or {}).get("address"), "credited": 0, "paid_minor": 0, "payment": None})
        said.append("before: %s; %s; %s; %s" % (h_words, t_words, h_gas_words, t_gas_words))
        # Spec T24 §1: on a real chain every payment below goes to the owner's own wallet; the file absent or malformed stops S7 here — before the
        # Treasury pays or anything is reviewed, the balances above read and reported first, as T14 reads them before the credit step
        owner = self.require_owner_payee("S7")
        if owner:
            said.append("the payee on %s: %s, %s (read from ~/.aer360-harness/%s; Spec T24)" % (T.PAYEE_CHAIN, owner, T.OWNER_WALLET_WORDS, T.PAYEE_ENV_FILE))
        # 3. the shortfall, paid by the Treasury through the estate's own road (§2); where its review refuses GAS_SHORTFALL the Treasury's gas is
        # credited once, sized by the refusal's ceiling, and the review asked again (Spec T26 §2) — nothing credits it before the review asks
        if funding is not None and h_usdc is not None:
            if shortfall == 0:
                said.append("Harness Holdings holds %s, at or above the three payments' %s, so the Treasury was not asked to pay" % (T.usdc_dollars(h_usdc), T.usdc_dollars(need)))
            else:
                assert t is not None and t_founder is not None and treasury is not None
                if t_usdc is None or t_usdc < shortfall:
                    # Spec T19 §3: the stop is the outcome kind FAILED — prerequisite, its line naming what is missing; the note that stood
                    # beside it is gone, and what it said — the figures — travels in the stop's own sentence
                    if treasury.get("born_this_run"):
                        # the birth run: the address is printed, and the run stops with the ship note's sentence — Bear funds it once, then reruns
                        sentence = T.FUND_TREASURY_SENTENCE % (treasury.get("address"), T.PAYEE_CHAIN)
                        raise StationStop("%s (the three payments need %s and Harness Holdings holds %s; the Treasury holds %s); nothing was sent" % (
                            sentence, T.usdc_dollars(need), T.usdc_dollars(h_usdc), T.usdc_dollars(t_usdc) if t_usdc is not None else "a balance the estate could not say"),
                            prerequisite=TREASURY_NOT_FUNDED)
                    sentence = T.TREASURY_SHORT_SENTENCE % (T.usdc_dollars(t_usdc) if t_usdc is not None else "a balance the estate could not say", T.usdc_dollars(shortfall),
                                                            treasury.get("address"), T.PAYEE_CHAIN)
                    raise StationStop("%s (the three payments need %s and Harness Holdings holds %s); nothing was sent" % (sentence, T.usdc_dollars(need), T.usdc_dollars(h_usdc)),
                                      prerequisite=TREASURY_SHORT)
                record = self.treasury_pays_the_shortfall(t, t_founder, clerk, shortfall, funding["address"], read_admin, confirm_repeats=True)
                money["treasury"]["payment"] = record
                said.append("Harness Treasury pays Harness Holdings (%s) the shortfall of %s: %s" % (funding["address"], T.usdc_dollars(shortfall), record["said"]))
                if record["landed"]:
                    money["treasury"]["paid_minor"] = shortfall
                    money["holdings"]["received_minor"] = shortfall
                    h_usdc = record["balance_after"] if record["balance_after"] is not None else h_usdc
                else:
                    failures += 1
        else:
            said.append("the Treasury was not asked to pay: %s" % ("Harness Holdings has no funding wallet" if funding is None else "Harness Holdings' %s could not be read" % T.PAYMENT_ASSET))
        # 4. S7a: the gas refusal proved on Holdings, whose gas account nothing of this run has credited (Spec T26: only a refusal does); the listed
        # payees resolved by (name, chain) first (Spec T18 §2)
        self.read_the_register_for_s7(clerk)
        rows: List[Dict[str, Any]] = []
        for payment in payments:
            row = self.pay_row(payment)
            if row is not None:
                rows.append(row)
        if funding is None:
            s7a = {"verdict": "not made", "said": "S7a not made: Harness Holdings has no funding wallet, so the estate refuses the set before its gas gate is reached", "ceiling": None}
            self.facts["s7a"] = s7a
            self.note("S7", s7a["said"])
        elif len(rows) == len(payments):
            s7a = self.prove_the_gas_refusal(clerk, rows, h_gas, h_usdc)
        else:
            s7a = {"verdict": "failed", "said": "S7a not made: %s, so the set of three could not be reviewed" % "; ".join(
                self.resolution_words(p.key) for p in payments if self.pay_row(p) is None), "ceiling": None}
            self.facts["s7a"] = s7a
        said.append(s7a["said"])
        if s7a["verdict"] == "failed":
            failures += 1
        if s7a.get("repeat_failure"):
            failures += 1  # Spec T28: a duplicate S7a's review named that this run cannot bound — a finding, and S7 fails naming it
        # 5. the three payments (§4), the signers pressing in the spec's order while a run waits; a review's GAS_SHORTFALL is cured with one
        # credit to Holdings' gas account, sized by that refusal's ceiling, and the review asked again (Spec T26 §2) — the one road a credit takes
        signers = [self.people[k] for k in SIGNERS_IN_ORDER]

        def more_gas_for_holdings(ceiling: Optional[int]) -> bool:
            extra = self.credit_gas(self, "S7", read_admin, "Harness Holdings", self.gas_credit_for(ceiling))
            money["holdings"]["credited"] += extra["amount_usd_cents"]
            return True

        records: List[Dict[str, Any]] = []
        # Spec T31 §1.4: each payment's expectation derived from the charter the harness answered and (Spec T35) the estate's limit for one transaction, said at the end of its part
        # of the line beside what the estate answered; the parenthetical keeps the book's word (the owner's ruling of 1 November 2026, option b)
        terms = self.charter_terms()
        day_before = 0
        for payment in payments:
            row = self.pay_row(payment)
            tier_words = under_the_tiers(payment.amount, holder_alone, two_signatures)
            if row is None:
                said.append("%s (%s %s, expected to %s): %s; nothing was sent; %s" % (payment.key, payment.amount, T.PAYMENT_ASSET, payment.expect, self.resolution_words(payment.key), tier_words))
                failures += 1
                continue
            address = row["oneOff"]["address"] if "oneOff" in row else self.payee_address(payment.payee_key)
            # Spec T24 §2: before the one-off is paid on a real chain, the runs register says whether Spec 69's hold is provable this run
            one_off_words = self.one_off_words(clerk, address) if "oneOff" in row else ""
            expect_words = "%s; %s; expected to %s (figures from %s)" % (tier_words, self.road_words(payment.key), payment.expect, tiers_read_from)
            if one_off_words:
                expect_words = "%s; %s" % (one_off_words, expect_words)
            amount_cents = int(T.minor_units(payment.amount, 2))
            paid_before = (self.facts.get("one_off") or {}).get("paid_before") if T.pays_a_real_chain() else False  # the testnet's one-off is a fresh address (fresh_unlisted_key)
            expectation = expectation_of_the_charter(amount_cents, day_before, terms["hold"], terms["daily"], "oneOff" in row, paid_before, terms["mode"],
                                                     terms["limit"], terms["limit_words"])
            day_before += amount_cents
            record = self.pay(self, clerk, payment.key, row, int(payment.amount_minor), address, signers, expect_words,
                              lambda address=address: self.read_token_balance("S7", clerk.name, T.PAYEE_CHAIN, token, address), more_gas=more_gas_for_holdings,
                              confirm_repeats=True)
            record.update(expect=payment.expect, tier_words=tier_words, amount=payment.amount, resolved=self.resolution_words(payment.key) if payment.payee_key else None,
                          payee_words=T.payee_words(), one_off_words=one_off_words or None, expectation=expectation, expectation_from=terms["from"])
            self.facts["sets"][payment.key] = record
            records.append(record)
        trail = self.read_trail(self, self.founder() if self.people[A.FOUNDER].signed_in else clerk, "S7",
                                "the trail: one %s row per payment that landed — userOpHash, the handleOps txHash, gasDebitUsdCents and gasDebit in the platform's own figures (Spec 104 §2, §5)" % T.INSTRUCTION_CONFIRMED) if records else None
        for record in records:
            self.judge_landing(record, trail)
            asked = record.get("approvals_required")
            resolved = record.get("resolved")
            paid_words = ("paid to %s; " % resolved) if resolved and not resolved.startswith("this run's") else ""
            # Spec T24 §4: the line names where every cent went — the payee's address and whose wallet it is — and, for the one-off, what Spec 69 can prove
            one_off_words = ("%s; " % record["one_off_words"]) if record.get("one_off_words") else ""
            # Spec T28 §3.2: the count the estate asked, or what stood in its place — never a question mark for a number
            if asked is not None:
                asked_words = "the estate asked %s signature(s)" % asked
            elif not record.get("set_id"):
                asked_words = NO_RUN_CREATED
            elif record.get("submitted") is None:
                asked_words = "the run %s stands a draft, never submitted, so the estate named no count of signatures" % record["set_id"]
            else:
                asked_words = "the run %s was created and the estate named no count of signatures for it" % record["set_id"]
            said.append("%s (%s %s to %s, %s, expected to %s): %s%s%s; %s and %s; %s%s" % (
                record["key"], record["amount"], T.PAYMENT_ASSET, record["payee"], record.get("payee_words") or T.payee_words(), record["expect"], one_off_words, paid_words,
                record["said"], asked_words, self.road_words(record["key"]), record["tier_words"], self.expectation_words("S7", record)))
            money["payments"].append({"key": record["key"], "amount_minor": record["amount_minor"], "landed": record["landed"], "gas_debit_cents": record.get("gas_debit_cents"),
                                      "user_op_hash": record.get("user_op_hash"), "tx_hash": record.get("tx_hash")})
            if not record["landed"]:
                failures += 1
        # 6. the money after (§5)
        h_usdc_after, h_words_after, _ = self.read_usdc_balance(self, clerk, "S7", "Harness Holdings") if funding is not None else (None, h_words, None)
        h_gas_after, h_gas_words_after = self.read_gas_account(self, clerk, "S7", "Harness Holdings") if funding is not None else (None, h_gas_words)
        if t is not None and t_founder is not None:
            t_usdc_after, t_words_after, _ = self.read_usdc_balance(t, t_founder, "S7", T.TREASURY["short"])
            t_gas_after, t_gas_words_after = self.read_gas_account(t, t_founder, "S7", T.TREASURY["short"])
        else:
            t_usdc_after, t_words_after, t_gas_after, t_gas_words_after = None, t_words, None, t_gas_words
        money["holdings"].update({"usdc_after": h_usdc_after, "gas_after": (h_gas_after or {}).get("balanceUsdCents"), "gas_available_after": (h_gas_after or {}).get("availableUsdCents")})
        money["treasury"].update({"usdc_after": t_usdc_after, "gas_after": (t_gas_after or {}).get("balanceUsdCents")})
        said.append("after: %s; %s; %s; %s" % (h_words_after, t_words_after, h_gas_words_after, t_gas_words_after))
        return Outcome("S7", FAIL if failures else PASS, "payments as %s: %s" % (clerk.name, "; ".join(said)))

    # -- S7s-1 SOL payment (Spec T29 §3.3; §0a.1 to §0a.6; Spec AER360-SOL-114 §3.6) ------------------------------------------------------------
    def read_solana_holdings(self, station: str, who: Person, wallets: Sequence[Dict[str, Any]], why: str) -> List[Dict[str, Any]]:
        """
        The estate's holdings road (Spec T29 §0a.3, §3.5; services/holdings.ts, consolidation.ts): POST /v1/aer360/refresh reads every wallet live — SOL
        always, USDC summed across every token account of the configured mint, through the two-source reader — and names by wallet what it could not
        read and why (holdings.skipped: SOLANA_ROAD_CLOSED on a closed road); GET /v1/aer360/overview then lists each wallet's holdings per asset
        (amountMinor, assetDecimals), or its absence sentence where no figure stands. One reading per wallet asked for; never a node of the harness's own.
        """
        refresh = self.request(who, "POST", T.REFRESH_ROUTE, {}, station)
        self.step(station, refresh, "every wallet's holdings read live through the estate's own road — %s (holdings.taken, and holdings.skipped naming each wallet it could not read and why: %s on a closed road)" % (why, T.SOLANA_ROAD_CLOSED),
                  "answered" if refresh.ok else refresh.sentence(), {}, who.name)
        skipped_rows: List[Dict[str, Any]] = []
        if refresh.ok and isinstance(refresh.json, dict) and isinstance(refresh.json.get("holdings"), dict):
            skipped_rows = [s for s in (refresh.json["holdings"].get("skipped") or []) if isinstance(s, dict)]
        overview = self.request(who, "GET", T.OVERVIEW_ROUTE, None, station)
        self.step(station, overview, "the overview: each wallet's holdings per asset (SOL, and USDC where the mint is configured — zero where no token account stands), or its absence sentence with no figure",
                  "answered" if overview.ok else overview.sentence(), None, who.name)
        views: Dict[str, Dict[str, Any]] = {}
        if overview.ok and isinstance(overview.json, dict):
            for holder in overview.json.get("holders") or []:
                for w in (holder.get("wallets") or []) if isinstance(holder, dict) else []:
                    if isinstance(w, dict):
                        views[str(w.get("id"))] = w
                        views["#%s" % w.get("walletNumber")] = w
        readings: List[Dict[str, Any]] = []
        for wallet in wallets:
            view = views.get(str(wallet.get("walletId"))) or views.get("#%s" % wallet.get("walletNumber"))
            skipped = [s for s in skipped_rows if str(s.get("wallet")) == str(wallet.get("walletName") or wallet.get("name"))]
            reading: Dict[str, Any] = {"wallet": wallet.get("walletNumber"), "refresh_ok": refresh.ok, "skipped": skipped, "lamports": None, "usdc": None,
                                       "absence": view.get("absence") if view else None, "closed": any(str(s.get("reason")) == T.SOLANA_ROAD_CLOSED for s in skipped),
                                       "refusal": next((str(s.get("reason")) for s in skipped), None)}
            for pair in (view.get("holdings") or []) if view else []:
                if not isinstance(pair, dict):
                    continue
                amount = str(pair.get("amountMinor") or "")
                if str(pair.get("asset")).upper() == T.SOL and INTEGER_TEXT.match(amount):
                    reading["lamports"] = int(amount)
                if str(pair.get("asset")).upper() == T.PAYMENT_ASSET and INTEGER_TEXT.match(amount):
                    reading["usdc"] = int(amount)
            if reading["lamports"] is not None:
                reading["words"] = "wallet %s holds %s%s" % (wallet.get("walletNumber"), T.sol_words(reading["lamports"]),
                                                             (" and %s of %s" % (T.usdc_dollars(reading["usdc"]), T.PAYMENT_ASSET)) if reading["usdc"] is not None else " and no USDC reading")
            elif reading["closed"]:
                reading["words"] = "wallet %s: the refresh skipped it, %s — \"%s\" — and the overview shows %s" % (
                    wallet.get("walletNumber"), T.SOLANA_ROAD_CLOSED, T.SOLANA_REFUSAL_SENTENCES[T.SOLANA_ROAD_CLOSED],
                    ("its row with no figure (%s)" % view.get("absence")) if view is not None else "no row for it")
            elif reading["refusal"]:
                reading["words"] = "wallet %s: the refresh skipped it, %s" % (wallet.get("walletNumber"), reading["refusal"])
            elif not refresh.ok:
                reading["words"] = "wallet %s: the holdings road answered %s" % (wallet.get("walletNumber"), refresh.sentence())
            else:
                reading["words"] = "wallet %s: no SOL figure in the overview (%s)" % (wallet.get("walletNumber"), (view or {}).get("absence") or "the wallet is not listed")
            readings.append(reading)
        return readings

    def payee_sol_balance(self, station: str, who: Person, wallet: Dict[str, Any], when: str) -> Tuple[Optional[int], str]:
        reading = self.read_solana_holdings(station, who, [wallet], "the payee wallet %s's SOL %s" % (wallet.get("walletNumber"), when))[0]
        return reading["lamports"], reading["words"]

    def solana_payee_address_id(self, station: str, who: Person, payee_address: Optional[str]) -> Tuple[Optional[str], str]:
        """The Solana payee's address id: S6s's record in this run, else the register's row of the payee's name on solana at the second wallet's address, whitelisted."""
        record = self.facts["solana"].get("payee")
        if isinstance(record, dict) and record.get("address_id") and record.get("register_status") == "whitelisted":
            return str(record["address_id"]), "this run's %s on solana" % A.SOLANA_PAYEE_NAME
        register = self.request(who, "GET", "/v1/payees", None, station)
        self.step(station, register, "the payees register, read because S6s left no record of the Solana payee in this run: %r on solana at the second Solana wallet's address, whitelisted" % A.SOLANA_PAYEE_NAME,
                  "answered" if register.ok else register.sentence(), None, who.name)
        row = self.solana_payee_row(register.json, payee_address or "") if payee_address else None
        if row is None:
            return None, "no payee %r on solana at %s in the register" % (A.SOLANA_PAYEE_NAME, payee_address or "no address: S5s left no second Solana wallet")
        if row.get("whitelistStatus") != "whitelisted":
            return None, "the register's %s on solana stands %s, not whitelisted" % (A.SOLANA_PAYEE_NAME, row.get("whitelistStatus"))
        if self.facts["solana"].get("payee") is None and "solanaUsdcAccount" in row:
            self.facts["solana"]["usdc_signal"] = row.get("solanaUsdcAccount")
        return str(row.get("id")), "the register's %s on solana, whitelisted" % A.SOLANA_PAYEE_NAME

    def wait_for_sol(self, station: str, who: Person, wallet: Dict[str, Any], lamports_needed: int) -> Dict[str, Any]:
        """
        Spec T29 §0a.3: the first wallet must hold the SOL it pays plus the 0.01 SOL reserve before S7s-1 — the sponsor is unfunded, and under Spec T23 the
        harness funds nothing by a person's hand per run; the owner sends the SOL once, at his amount, from his own wallet. The wallet's lamports are read
        through the estate's holdings road, again every FUNDS_POLL_SECONDS for as many reads as --funds-wait allows; a wait that runs out records the
        station as waiting and moves nothing. A closed road is answered at once: there is nothing to wait for, and the review says so by name.
        """
        required = lamports_needed + T.FEE_RESERVE_LAMPORTS
        reads = max(1, int(self.funds_wait // FUNDS_POLL_SECONDS))
        reading = self.read_solana_holdings(station, who, [wallet], "the first Solana wallet's lamports before the payment: at least %s (the payment %s plus the %s reserve)" % (
            T.sol_words(required), T.sol_words(lamports_needed), T.sol_words(T.FEE_RESERVE_LAMPORTS)))[0]
        waited = 0
        while reading["lamports"] is not None and reading["lamports"] < required and waited < reads:
            waited += 1
            self.sleep(FUNDS_POLL_SECONDS)
            reading = self.read_solana_holdings(station, who, [wallet], "the first Solana wallet's lamports, read again while the harness waits for the owner's SOL (read %d of %d under --funds-wait)" % (
                waited + 1, reads + 1))[0]
        reading.update(required=required, waited=waited)
        if reading["lamports"] is not None and reading["lamports"] < required:
            raise StationStop(T.WAITING_FOR_SOL_SENTENCE % (wallet.get("address"), T.sol_words(reading["lamports"]), T.sol_words(lamports_needed), T.sol_words(T.FEE_RESERVE_LAMPORTS),
                                                            T.sol_words(required), int(self.funds_wait)), prerequisite=WAITING_FOR_SOL)
        return reading

    def station_s7s_1(self) -> Outcome:
        clerk = self.clerk()
        solana = self.facts["solana"]
        if solana.get("skipped"):
            raise StationStop(T.SOLANA_SKIPPED_SENTENCE % solana["skipped"], prerequisite=SOLANA_STATIONS_SKIPPED)
        wallets = self.recall_solana_wallets("S7s-1", clerk)
        if len(wallets) < 2:
            raise StationStop("no two Solana wallets of the harness's stand in the register (S5s births the first, which pays, and the second, its payee); nothing was sent", prerequisite=NO_SOLANA_WALLET)
        payer, payee_wallet = wallets[0], wallets[1]
        said: List[str] = []
        # Spec T35 group 3 (was Spec T29 §0a.6): the estate holds no allowance in all any more (Spec AER360-PLAIN-2, item 2), and the road that answered it
        # is no longer asked; what bounds this payment at the estate is its own limit for ONE transaction, read from what the workspace states and never
        # from a constant of the harness's own. The harness's own bound, one dollar a run, is judged below as before.
        limit, limit_words = self.estate_limit()
        limited = limit is not None and self.workspace_realm() != A.LIVE_REALM
        solana["estate_limit"] = limit if limited else None
        said.append(limit_words)
        # §0a.3: the first wallet's address printed on one line, then the book's figure — the owner's, or the stop that names it
        payment = A.solana_payment()
        self.note("S7s-1", T.SOLANA_FUNDS_LINE % (payer["address"], T.sol_words(payment.lamports) if payment else A.SOLANA_AMOUNT_PLACEHOLDER, T.sol_words(T.FEE_RESERVE_LAMPORTS)))
        if payment is None:
            raise StationStop(T.SOLANA_AMOUNT_NOT_WRITTEN_SENTENCE, prerequisite=SOLANA_AMOUNT_NOT_WRITTEN)
        said.append("the book's SOL amount: %s (%s, the owner's figure)" % (T.sol_words(payment.lamports), payment.invoice))
        address_id, resolved = self.solana_payee_address_id("S7s-1", clerk, payee_wallet.get("address"))
        if address_id is None:
            raise StationStop("%s; nothing was sent" % resolved, prerequisite=NO_SOLANA_PAYEE)
        said.append("the payee: %s at %s (wallet %s)" % (resolved, payee_wallet.get("address"), payee_wallet.get("walletNumber")))
        # §0a.3: the wait for the owner's SOL — the payment plus the reserve, read from the estate's holdings road, never a node of the harness's own
        before = self.wait_for_sol("S7s-1", clerk, payer, payment.lamports)
        said.append(before["words"] if before["closed"] else "before: %s%s" % (before["words"], (" (after %d further read(s) while waiting)" % before["waited"]) if before.get("waited") else ""))
        row = {"payeeAddressId": address_id, "asset": T.SOL, "chain": T.SOLANA_CHAIN, "amountMinor": str(payment.lamports), "invoiceRef": payment.invoice}
        cents_per_dollar = 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2)
        book_cents = A.payments_total_minor() // cents_per_dollar
        dollar_cents = T.ONE_DOLLAR_MINOR // cents_per_dollar

        def judge_review(review: Answer) -> Optional[str]:
            payload = review.json if review.ok and isinstance(review.json, dict) else {}
            refusals = [r for g in (payload.get("gates") or []) if isinstance(g, dict) for r in (g.get("refusals") or []) if isinstance(r, dict)]
            closed = next((r for r in refusals if r.get("code") == T.SOLANA_ROAD_CLOSED), None)
            if closed is not None:
                solana["closed"] = True
                return T.CLOSED_ROAD_TRUTH_TOLD % ("%s: %s" % (closed.get("code"), closed.get("message")))
            if not review.ok:
                return None  # the estate refused the review itself: pay() records its words as they stand, and the creation is not pressed on a refused review
            rows = [r for r in (payload.get("rows") or []) if isinstance(r, dict)]
            value = rows[0].get("value") if rows and isinstance(rows[0].get("value"), dict) else (payload.get("aggregate") if isinstance(payload.get("aggregate"), dict) else {})
            cents_text = str((value or {}).get("amountUsdMinor") or (value or {}).get("amountBaseMinor") or "")
            if not INTEGER_TEXT.match(cents_text):
                raise StationStop("the review priced the Solana payment at no figure the harness can read (%r), so the one-dollar total cannot be counted; nothing was sent" % cents_text,
                                  prerequisite=NO_ROOM_UNDER_THE_DOLLAR)
            cents = int(cents_text)
            solana["payment_usd_cents"] = cents
            if book_cents + cents > dollar_cents:
                raise StationStop(T.NO_ROOM_UNDER_THE_DOLLAR_SENTENCE % (T.PAYEE_CHAIN, usd(book_cents), usd(cents), usd(book_cents + cents)), prerequisite=NO_ROOM_UNDER_THE_DOLLAR)
            if limited and limit is not None and cents > limit:
                raise StationStop(T.ABOVE_THE_ESTATE_LIMIT_SENTENCE % (usd(cents), usd(limit)), prerequisite=ABOVE_THE_ESTATE_LIMIT)
            said.append("the estate values the payment at %s; with the book's %s on %s that is %s of the one-dollar total (Spec T24)%s" % (
                usd(cents), usd(book_cents), T.PAYEE_CHAIN, usd(book_cents + cents), ("; within the estate's limit of %s for one transaction" % usd(limit)) if limited and limit is not None else ""))
            return None

        def more_gas(ceiling: Optional[int]) -> bool:
            # Spec T26 §2: the one road a gas credit takes — a review's GAS_SHORTFALL (here the sponsor's top-up charged to the gas account) cured once, sized by its ceiling
            extra = self.credit_gas(self, "S7s-1", lambda: self.read_admin_env("S7s-1"), "Harness Holdings", self.gas_credit_for(ceiling))
            money = self.facts.setdefault("money", {})
            if isinstance(money.get("holdings"), dict):
                money["holdings"]["credited"] = int(money["holdings"].get("credited") or 0) + extra["amount_usd_cents"]
            return True

        signers = [self.people[k] for k in SIGNERS_IN_ORDER]
        record = self.pay(self, clerk, payment.key, row, payment.lamports, str(payee_wallet.get("address")), signers,
                          "the SOL payment from wallet %s to wallet %s, %s, under the hold at the estate's valuation; the fee the wallet's own lamports, topped up by the sponsor where short of the "
                          "reserve; signed through BIS 100 and broadcast by the estate (Spec AER360-SOL-114 §3.6)" % (payer.get("walletNumber"), payee_wallet.get("walletNumber"), T.sol_words(payment.lamports)),
                          lambda: self.payee_sol_balance("S7s-1", clerk, payee_wallet, "read through the estate's holdings road"), station="S7s-1", more_gas=more_gas, confirm_repeats=True,
                          wallet_id=str(payer.get("walletId")), asset=T.SOL, judge_review=judge_review)
        record.update(amount=payment.amount, payee_words="the harness's second Solana wallet", payer_wallet=payer.get("walletNumber"), payee_wallet=payee_wallet.get("walletNumber"))
        solana["payment"] = record
        if solana.get("closed"):
            said.append(record.get("said") or "")
            self.write_solana_wallets_file(payment={"invoice": payment.invoice, "closed": True, "at": now_iso()})
            return Outcome("S7s-1", PASS, "; ".join(s for s in said if s))
        trail = self.read_trail(self, self.founder() if self.people[A.FOUNDER].signed_in else clerk, "S7s-1",
                                "the trail: %s with road solana (the message's digest, the blockhash, feeLamports, and the top-up where one was made — operationId, reserveLamports, debit, "
                                "sentReported), %s with the signature as the hash and the slot (Spec AER360-SOL-114 §3.6)" % (T.INSTRUCTION_SIGNING, T.INSTRUCTION_CONFIRMED)) if record.get("set_id") else None
        self.judge_solana_landing(record, trail)
        top_up = record.get("top_up") if isinstance(record.get("top_up"), dict) else None
        debit_text = str((top_up or {}).get("debitUsdCents") or "")
        money = self.facts.setdefault("money", {})
        money["solana"] = {"key": payment.key, "lamports": payment.lamports, "usd_cents": solana.get("payment_usd_cents"), "landed": bool(record.get("landed")),
                           "gas_debit_cents": int(debit_text) if INTEGER_TEXT.match(debit_text) else 0, "signature": record.get("tx_hash"), "slot": record.get("slot")}
        self.write_solana_wallets_file(payment={"invoice": payment.invoice, "signature": record.get("tx_hash"), "slot": record.get("slot"), "landed": record.get("landed"), "at": now_iso()})
        said.append("%s (%s to wallet %s, %s): %s" % (payment.key, T.sol_words(payment.lamports), payee_wallet.get("walletNumber"), payment.invoice, record.get("said")))
        return Outcome("S7s-1", PASS if record.get("landed") else FAIL, "; ".join(s for s in said if s))

    def judge_solana_landing(self, record: Dict[str, Any], trail: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
        """
        Spec T29 §3.3's proofs, read as Spec AER360-SOL-114 §3.6 lands a Solana payment: the run settled and the instruction confirmed; the row's hash a
        base58 signature of 64 bytes; the trail's instruction.signing row with road solana (and the top-up record where one was made — operationId,
        reserveLamports, debit, sentReported); instruction.confirmed with the slot; and the payee wallet's SOL risen by exactly the amount, read through
        the estate's holdings road. One proof missing fails the payment naming it. A refusal at the review, the creation or the execution travels in the
        estate's words; the cluster's "denied" with no rule named is filed under the Group 100 findings (§0a.5).
        """
        if record.get("executed") is None:
            record["landed"] = False
            if record.get("refusal"):
                record["said"] = "refused at creation — %s" % record["refusal"]
                record["failure"] = record.get("failure") or "refused at creation"
            elif not record.get("said"):
                record["said"] = record.get("failure") or "not executed"
            self.file_a_cluster_refusal(record, trail)
            return record
        mine = [r for r in (trail or []) if record.get("instruction_id") and str(r.get("subject_id")) == str(record["instruction_id"])]
        signing = next((r for r in reversed(mine) if r.get("action") == T.INSTRUCTION_SIGNING), None)
        confirmed = next((r for r in reversed(mine) if r.get("action") == T.INSTRUCTION_CONFIRMED), None)
        signing_detail = signing.get("detail") if signing and isinstance(signing.get("detail"), dict) else {}
        confirmed_detail = confirmed.get("detail") if confirmed and isinstance(confirmed.get("detail"), dict) else {}
        record["top_up"] = signing_detail.get("topUp") if isinstance(signing_detail.get("topUp"), dict) else None
        record["slot"] = confirmed_detail.get("slot")
        missing: List[str] = []
        if record.get("failure"):
            missing.append(record["failure"])
        if record.get("status") != T.INSTRUCTION_CONFIRMED_STATE:
            missing.append("the instruction is %s%s" % (record.get("status"), (" (%s)" % record["failure_reason"]) if record.get("failure_reason") else ""))
        if record.get("set_status") != T.SET_SETTLED:
            missing.append("the run is %s" % record.get("set_status"))
        signature = record.get("tx_hash")
        raw = T.base58_decode(signature) if isinstance(signature, str) else None
        if raw is None or len(raw) != T.SIGNATURE_BYTES:
            missing.append("the hash %r is not a base58 signature of %d bytes" % (signature, T.SIGNATURE_BYTES))
        if signing is None or str(signing_detail.get("road")) != T.SOLANA_ROAD_WORD:
            missing.append("no %s row with road %s on the trail%s" % (T.INSTRUCTION_SIGNING, T.SOLANA_ROAD_WORD, "" if trail is not None else " (the trail could not be read)"))
        if confirmed is None or not confirmed_detail.get("slot"):
            missing.append("no %s row with a slot on the trail" % T.INSTRUCTION_CONFIRMED)
        before, after, amount = record.get("balance_before"), record.get("balance_after"), int(record["amount_minor"])
        if before is None or after is None:
            missing.append("the payee wallet's SOL could not be read (%s)" % (record.get("before_words") if before is None else record.get("after_words")))
        elif after - before != amount:
            missing.append("the payee wallet's SOL did not rise by %s: %s → %s" % (T.sol_words(amount), T.sol_words(before), T.sol_words(after)))
        record["landed"] = not missing
        top_up = record["top_up"]
        top_up_words = ("top-up %s: reserve %s lamports, debit %s, sentReported %s" % (top_up.get("operationId"), top_up.get("reserveLamports"), top_up.get("debit"), top_up.get("sentReported"))) if top_up else (
            "no top-up: %s" % (signing_detail.get("fee") or "the wallet's standing lamports met the fee"))
        proofs = "instruction %s, run %s, signature %s, slot %s, %s, payee wallet %s → %s" % (
            record.get("status"), record.get("set_status"), signature, record.get("slot"), top_up_words,
            T.sol_words(before) if before is not None else "unread", T.sol_words(after) if after is not None else "unread")
        spoken = list(record.get("spoken") or [])
        if record["landed"]:
            spoken.append("landed (+%s): %s" % (T.sol_words(amount), proofs))
            record["failure"] = None
        else:
            spoken.append("not landed — %s (%s)" % ("; ".join(missing), proofs))
            record["failure"] = "; ".join(missing)
        record["said"] = "; ".join(spoken) if spoken else (record.get("said") or "")
        self.file_a_cluster_refusal(record, trail)
        return record

    def file_a_cluster_refusal(self, record: Dict[str, Any], trail: Optional[List[Dict[str, Any]]]) -> None:
        """Spec T29 §0a.5: the exact sentence of any refusal is recorded; where it is the cluster's "denied" with no rule named, the finding is Group 100's, not the estate's."""
        texts = [str(record.get("failure_reason") or ""), str(record.get("refusal") or ""), str(record.get("review") or "")]
        for r in trail or []:
            if record.get("instruction_id") and str(r.get("subject_id")) == str(record["instruction_id"]) and isinstance(r.get("detail"), dict):
                texts.append(json.dumps(r["detail"], ensure_ascii=False))
        if any(T.PARTY_0_DENIED in t for t in texts):
            self.finding("S7s-1", "%s: the cluster refused the Solana payment and named no rule" % T.GROUP_100_FINDING_WORDS, None, None,
                         "a refusal naming the rule it was judged under (the engine's lexicon, version 5)",
                         "BIS 100's party 0 answered \"%s\" — the rule is unnamed; filed under the Group 100 findings, not the estate's (Spec T29 §0a.5)" % T.PARTY_0_DENIED)

    # -- S7s-2 The curve belt (Spec T29 §3.4; payoutsets.ts assertCurveForChain) ----------------------------------------------------------------
    def station_s7s_2(self) -> Outcome:
        clerk = self.clerk()
        solana = self.facts["solana"]
        wallets = solana["wallets"] or ([] if solana.get("skipped") else self.recall_solana_wallets("S7s-2", clerk))
        payee_address = str(wallets[1]["address"]) if len(wallets) > 1 else None
        address_id, resolved = self.solana_payee_address_id("S7s-2", clerk, payee_address)
        if address_id is None:
            raise StationStop("%s; the belt is judged on a SOL row to the Solana payee, so nothing was entered" % resolved, prerequisite=NO_SOLANA_PAYEE)
        payment = A.solana_payment()
        lamports = payment.lamports if payment else 1
        amount_words = T.sol_words(lamports) if payment else "one lamport (the book names no SOL amount; the belt is judged at the door before any figure matters)"
        row = {"payeeAddressId": address_id, "asset": T.SOL, "chain": T.SOLANA_CHAIN, "amountMinor": str(lamports), "invoiceRef": A.SOLANA_PROBE_INVOICE}
        body = {"pays": [row], "duplicatesAcknowledged": False}  # no walletId: the run would leave from the funding wallet, an EVM key (secp256k1)
        review = self.request(clerk, "POST", "/v1/sets/review", body, "S7s-2")
        sentence = T.SOLANA_REFUSAL_SENTENCES[T.WALLET_CURVE_MISMATCH]
        expected = "422 %s: \"%s\" — the curve belt (payoutsets.ts assertCurveForChain), judged at the door before any road, open or closed; detail: curve %s, required %s; nothing dialled" % (
            T.WALLET_CURVE_MISMATCH, sentence, T.EVM_CURVE, T.SOLANA_CURVE)
        refusal = review.refusal or {}
        detail = refusal.get("detail") if isinstance(refusal.get("detail"), dict) else {}
        right = review.status == 422 and refusal.get("code") == T.WALLET_CURVE_MISMATCH and refusal.get("message") == sentence
        self.step("S7s-2", review, expected, ("refused as expected: %s" % review.sentence()) if right else ("answered" if review.ok else review.sentence()), body, clerk.name)
        if not right:
            self.finding("S7s-2", "a SOL payment from the funding wallet was not refused at the curve belt", body, review, expected,
                         ("the review answered 200: acceptable %s" % (review.json or {}).get("acceptable")) if review.ok else review.sentence())
        register = self.request(clerk, "GET", "/v1/sets", None, "S7s-2")
        self.step("S7s-2", register, "the runs register: no run carries %s — the belt dialled nothing" % A.SOLANA_PROBE_INVOICE, "answered" if register.ok else register.sentence(), None, clerk.name)
        dialled: List[str] = []
        if register.ok and isinstance(register.json, dict):
            dialled = [str(s.get("id")) for s in (register.json.get("sets") or []) if isinstance(s, dict)
                       and any(str(i.get("invoiceRef")) == A.SOLANA_PROBE_INVOICE for i in (s.get("instructions") or []) if isinstance(i, dict))]
        if dialled:
            self.finding("S7s-2", "the curve belt's probe dialled a run", body, register, "no run carrying %s" % A.SOLANA_PROBE_INVOICE, "the register holds %s" % ", ".join(dialled))
        verdict = ("refused %s, 422 — \"%s\" (curve %s, required %s: %s)" % (T.WALLET_CURVE_MISMATCH, refusal.get("message"), detail.get("curve"), detail.get("required"), detail.get("cause"))) if right else (
            "answered %s — a finding" % (("200, acceptable %s" % (review.json or {}).get("acceptable")) if review.ok else review.sentence()))
        words = "a SOL payment of %s to the Solana payee entered from the funding wallet (%s): %s; %s" % (
            amount_words, T.EVM_CURVE, verdict, "nothing dialled" if not dialled else "a run was created: %s" % ", ".join(dialled))
        return Outcome("S7s-2", PASS if right and not dialled else FAIL, words)

    # -- S7s-3 Solana holdings (Spec T29 §3.5) -------------------------------------------------------------------------------------------------
    def station_s7s_3(self) -> Outcome:
        clerk = self.clerk()
        solana = self.facts["solana"]
        if solana.get("skipped"):
            raise StationStop(T.SOLANA_SKIPPED_SENTENCE % solana["skipped"], prerequisite=SOLANA_STATIONS_SKIPPED)
        wallets = self.recall_solana_wallets("S7s-3", clerk)
        if not wallets:
            raise StationStop("no Solana wallet of the harness's stands in the register, so there are no holdings to read", prerequisite=NO_SOLANA_WALLET)
        said: List[str] = []
        findings_before = len(self.findings)
        readings = self.read_solana_holdings("S7s-3", clerk, wallets, "the holdings after S7s-1: each Solana wallet's SOL and its USDC, zero where no token account stands")
        solana["holdings"] = [{"wallet": r["wallet"], "lamports": r["lamports"], "usdc": r["usdc"], "closed": r["closed"], "absence": r["absence"]} for r in readings]
        for wallet, reading in zip(wallets, readings):
            said.append(reading["words"])
            if not reading["closed"] and reading["lamports"] is None:
                self.finding("S7s-3", "no SOL figure for the Solana wallet %s" % wallet.get("walletNumber"), None, None,
                             "the wallet's SOL (and its USDC, zero where no token account stands) in the overview after the refresh", reading["words"])
        if any(r["closed"] for r in readings):
            said.append(T.CLOSED_ROAD_TRUTH_TOLD % ("%s: %s" % (T.SOLANA_ROAD_CLOSED, T.SOLANA_REFUSAL_SENTENCES[T.SOLANA_ROAD_CLOSED])))
        register = self.request(clerk, "GET", "/v1/payees", None, "S7s-3")
        self.step("S7s-3", register, "the payees register: the Solana payee's solanaUsdcAccount unchanged since S6s", "answered" if register.ok else register.sentence(), None, clerk.name)
        row = self.solana_payee_row(register.json, str(wallets[1]["address"])) if len(wallets) > 1 else None
        if row is None:
            said.append("the Solana payee's USDC signal: no row of %s on solana in the register" % A.SOLANA_PAYEE_NAME)
        else:
            signal: Any = row.get("solanaUsdcAccount") if "solanaUsdcAccount" in row else "absent"
            signal_words = T.usdc_signal_words(signal) if signal != "absent" else "the register view carries no solanaUsdcAccount field"
            if solana.get("payee") is None and solana.get("usdc_signal") is None:
                said.append("the Solana payee's USDC signal: solanaUsdcAccount %s (%s); S6s did not run this run, so there is nothing to compare it with" % (json.dumps(signal) if signal != "absent" else "absent", signal_words))
            elif signal != solana.get("usdc_signal"):
                self.finding("S7s-3", "the Solana payee's USDC signal changed", None, register, "solanaUsdcAccount %s, as S6s read it" % json.dumps(solana.get("usdc_signal")), "the register reads %s" % json.dumps(signal))
                said.append("the Solana payee's USDC signal changed: %s → %s" % (json.dumps(solana.get("usdc_signal")), json.dumps(signal)))
            else:
                said.append("the Solana payee's USDC signal unchanged: solanaUsdcAccount %s (%s)" % (json.dumps(signal) if signal != "absent" else "absent", signal_words))
        return Outcome("S7s-3", FAIL if len(self.findings) > findings_before else PASS, "; ".join(said))

    # -- Bitcoin, held and not paid (Spec T32, 14 November 2026; the estate's Spec AER360-BTC-1 with its two readings) ---------------------------
    # Eight stations beside S3, S5, S6 and S7, as Spec T29's five stand beside S5, S6 and S7, with the letter b. The contract is the estate's own
    # specification as the brief carries it whole (aer360_tables.py, BITCOIN_SPEC); the estate's code was not read, so the field names of the two
    # reads are found by the specification's own words and whatever the specification names without its words is printed, not matched. No station
    # here writes to the store, presses for a wallet, asks a faucet or sends anything to an address: bitcoin is held and read, never moved.
    BITCOIN_STATION_IDS = ("S3b", "S5b-1", "S5b-2", "S6b", "S7b-1", "S7b-2", "S7b-3", "S7b-4")

    def workspace_realm(self) -> Optional[str]:
        """
        The realm of the workspace as this run has read it — the founder's session (auth.ts answers the workspace with every session), else the
        workspace view a station kept — or None where neither states one. Spec AER360-BTC-1 §1 reads the held network with the realm of the
        moment: bitcoin-testnet for a sandbox estate, bitcoin for a live one.
        """
        founder = self.people.get(A.FOUNDER)
        session = founder.session if founder is not None and isinstance(founder.session, dict) else {}
        for view in (session.get("workspace"), self.facts.get("workspace")):
            if not isinstance(view, dict):
                continue
            inner = view.get("workspace") if isinstance(view.get("workspace"), dict) else view
            realm = inner.get("realm")
            if isinstance(realm, str) and realm:
                return realm
        return None

    def served_question(self, station: str, question_id: str) -> Optional[Dict[str, Any]]:
        """
        A question as the estate served it in this run, read off the calls already recorded — the page that serves a question is the answer to
        the one before it, or the interview's first page — so nothing is asked of the estate again. None where no recorded page of `station`
        serves it.
        """
        marker = '"%s"' % question_id
        for call in self.calls:
            if call.station != station or marker not in call.text:
                continue
            try:
                body = json.loads(call.text)
            except ValueError:
                continue
            if not isinstance(body, dict):
                continue
            for page in (body, body.get("page")):
                question = page.get("question") if isinstance(page, dict) else None
                if isinstance(question, dict) and str(question.get("questionId")) == question_id:
                    return question
        return None

    # -- S3b The charter names bitcoin (Spec T32 item 2; Spec AER360-BTC-1 §1 and §7) -----------------------------------------------------------
    def station_s3b(self) -> Outcome:
        """
        The charter read back, and bitcoin found named as the specification's section 1 and section 7 word it: the question as the estate served
        it (its prompt, its two options, its note), the read-back's line for it and the line beside a Yes, and the compiled charter's heldNetworks
        and recordedHeldNetworks (`audit_bitcoin_named`). The station makes no call: it reads what S3 read in this run. Where S3 left no read-back,
        or the Policy Interview did not ask C9B — an estate before catalog version 20 — the station is skipped and says which.
        """
        bitcoin = self.facts["bitcoin"]
        readback = self.facts["readback"].get("policy")
        readback = readback if isinstance(readback, dict) else {}
        lines = [l for l in (readback.get("lines") or []) if isinstance(l, dict)]
        qid = A.HOLD_BITCOIN_QUESTION_ID
        if not lines:
            return Outcome("S3b", SKIPPED, T.BITCOIN_CHARTER_NOT_READ_SENTENCE)
        answered = any(q == qid for q, _, _, _ in self.facts["answers"]["policy"])
        spoken = any(str(l.get("questionId")) == qid and not l.get("synthetic") for l in lines)
        if not answered and not spoken:
            bitcoin["charter_named"] = False
            return Outcome("S3b", SKIPPED, T.BITCOIN_QUESTION_NOT_ASKED_SENTENCE % (qid, A.HOLD_BITCOIN_PROMPT, A.POLICY_ANSWERS[qid]["choice"]))
        if not self.bitcoin_is_walked():
            # Spec T35, the foreman's decision of 13 December 2026: the book answers C9B No, so this charter names no bitcoin and there is nothing of
            # Spec AER360-BTC-1's naming to hold it to; S10 still holds the compiled charter to carrying no held network (audit_charter)
            bitcoin["charter_named"] = False
            return Outcome("S3b", SKIPPED, T.BITCOIN_ANSWERED_NO_SENTENCE % (qid, self.bitcoin_answer()))
        charter = self.facts["charter"].get("policy")
        charter = charter if isinstance(charter, dict) and charter else None
        if charter is not None and isinstance(charter.get("realm"), str) and charter.get("realm"):
            sandbox = charter["realm"] == A.SANDBOX_REALM
        else:
            sandbox = is_sandbox_read_back(readback.get("realm"), lines)
        found, said, named = audit_bitcoin_named(lines, charter, sandbox, self.served_question("S3", qid))
        for f in found:
            self.finding("S3b", f["probe"], f["sent"], None, f["expected"], f["said"])
        bitcoin["charter_named"] = named
        return Outcome("S3b", FAIL if found else PASS, "; ".join(said))

    # -- Spec T35: the Bitcoin stations wait for a spec of their own ------------------------------------------------------------------------------
    def bitcoin_answer(self) -> Any:
        """What this run answers C9B with: the book's answer, or this workspace's own where a test or a later spec gives it one (override_answer)."""
        qid = A.HOLD_BITCOIN_QUESTION_ID
        return (self.override_answer("policy", qid, A.POLICY_ANSWERS[qid]) or {}).get("choice")

    def bitcoin_is_walked(self) -> bool:
        """
        Spec T35 (the foreman's decision of 13 December 2026, which the owner may overrule): the Bitcoin stations walk only where the harness itself
        answers C9B Yes. They were taught to the estate's Spec AER360-BTC-1 (Spec T32), and the estate's Spec AER360-BTC-2 has since reversed what
        they expect — the payee door, a run's review and its creation admit a Bitcoin row for an estate that holds bitcoin, every estate holds on
        the Bitcoin network itself whatever its realm, and the main network's row is open — and that specification is not among the reference
        files. So the book answers No; and whatever an estate answers of its own holding, the stations taught to the older specification judge
        nothing and offer no Bitcoin row to any door until a spec re-teaches them. A double of an estate at Spec AER360-BTC-1 is walked by
        giving the runner the Yes (answer_overrides), which is how the tests of Spec T32 keep the record of that teaching.
        """
        return self.bitcoin_answer() == A.HOLD_BITCOIN_YES

    # -- S5b-1 Bitcoin address (Spec T32 item 3; Spec AER360-BTC-1 §3, §6 and Finding 8) --------------------------------------------------------
    def skip_the_bitcoin_stations(self, station: str, why: str) -> None:
        """
        Spec T32 item 6: the estate answered that it does not hold bitcoin, or that the Bitcoin road is closed on this deployment, so the Bitcoin
        stations after `station` stop with one sentence that says which — and are reported skipped, never passed. The first answer stands.
        """
        bitcoin = self.facts["bitcoin"]
        if not bitcoin["skipped"]:
            bitcoin.update(skipped=why, skipped_at=station)

    def judge_bitcoin_road_refusal(self, station: str, answer: Answer) -> str:
        """
        One of the Bitcoin road's three refusals of a read, told apart as the specification tells them apart ("The refusals"; Findings 1 and 3 of
        the reading of 12 November 2026): BITCOIN_ROAD_CLOSED, 503, a deployment fault naming BITCOIN_SOURCES; BITCOIN_SOURCES_DISAGREE, 503, a
        stop — in its latched form, whose sentence the specification gives with the stop's own read, tips and bound, and whose detail holds
        network, read, tips and lagBlocks and no other key and nothing of any wallet, or in its met form, the stop's own sentence for the one
        caller whose read met the difference, of which the specification gives the sense and not the words; BITCOIN_READS_LIMITED, 429, saying
        the figure and how long to wait. Returns the words for the station's line; whatever differs from the specification is a finding that
        names both.
        """
        refusal = answer.refusal or {}
        code = str(refusal.get("code"))
        message = str(refusal.get("message") or "")
        detail = refusal.get("detail") if isinstance(refusal.get("detail"), dict) else {}
        status = T.BITCOIN_REFUSAL_STATUSES.get(code)
        if status is not None and answer.status != status:
            self.finding(station, "%s answered under another status" % code, None, answer, "the specification: %s is answered HTTP %d" % (code, status),
                         "the estate answered HTTP %d" % answer.status)
        told = "%s, %d — \"%s\"" % (code, answer.status, message)
        if code == T.BITCOIN_ROAD_CLOSED:
            if T.BITCOIN_SOURCES_SETTING not in answer.text:
                self.finding(station, "a closed Bitcoin road that does not name its setting", None, answer,
                             "the specification (§4): a closed road refuses %s naming %s" % (T.BITCOIN_ROAD_CLOSED, T.BITCOIN_SOURCES_SETTING),
                             "the estate says \"%s\" and names no %s" % (message, T.BITCOIN_SOURCES_SETTING))
            return ("the estate's refusal as expected: %s — the Bitcoin road is closed on this deployment, a deployment fault and no judgment of the "
                    "wallet; nothing was read" % told)
        if code == T.BITCOIN_SOURCES_DISAGREE:
            if matches_sentence(T.BITCOIN_SOURCES_LATCHED_SENTENCE, message):
                keys = sorted(str(k) for k in detail)
                if keys != sorted(T.BITCOIN_LATCHED_DETAIL_KEYS):
                    self.finding(station, "the latched stop's detail", None, answer,
                                 "the specification (Finding 1): the latched refusal's detail holds %s and no other key" % ", ".join(T.BITCOIN_LATCHED_DETAIL_KEYS),
                                 "the estate's detail holds %s" % (", ".join(keys) or "no key"))
                shown = T.bitcoin_addresses_in(refusal)
                if shown:
                    self.finding(station, "the latched stop names an address", None, answer,
                                 "the specification (Finding 1): the latched refusal carries the network, the read, the two tips and the bound, and nothing of any wallet",
                                 "the estate's refusal carries %s" % ", ".join(shown))
                form = "the latched form, told to every read after the one that met the difference: the network, the read, the tips and the bound, and nothing of any wallet"
            else:
                form = ("the met form, the stop's own sentence for the caller whose read met the difference — the specification gives its sense (the read, "
                        "what each source answered, the tips) and not its words, so it is printed and not matched")
            return "the estate's refusal as expected: %s — the sources did not answer alike and the Bitcoin road is stopped (%s); nothing was read" % (told, form)
        if code == T.BITCOIN_READS_LIMITED:
            if not any(ch.isdigit() for ch in message):
                self.finding(station, "a limit that names no figure", None, answer,
                             "the specification (Finding 3): %s says the figure and how long to wait" % T.BITCOIN_READS_LIMITED, "the estate says \"%s\"" % message)
            return "the estate's refusal as expected: %s — the readings of this caller are limited, and nothing was read" % told
        return "refused: %s" % answer.sentence()

    def read_bitcoin_standing(self, station: str, who: Person) -> Dict[str, Any]:
        """
        GET /v1/aer360/bitcoin, as the founder's Wallets screen reads it with the page (Spec AER360-BTC-1 §6; it reads no chain): whether the
        estate holds bitcoin and, where it does, each wallet in the reader's sight with its address or the sentence for its absence — held to
        the specification, and kept in facts["bitcoin"] for the stations after. The kinds of answer: `absent` (no such road: an estate before
        Spec AER360-BTC-1) and `not_held` (held false), each of which skips the Bitcoin stations after; `closed_road` (BITCOIN_ROAD_CLOSED),
        which skips them too; `stopped` and `limited`, the road's other two refusals; `row_closed` (held true, open false, no wallets and the
        one sentence — the main network's row, Finding 8); `wallets` (held true, each wallet judged); and `unread`, an answer that says none of
        these, which is a finding. The address is found in a wallet's entry by its form and the sentence by being one, since the specification
        names neither field; nothing is invented.
        """
        bitcoin = self.facts["bitcoin"]
        realm = self.workspace_realm()
        network = T.bitcoin_network_for_realm(realm)
        prefix = T.BITCOIN_ADDRESS_PREFIXES[network]
        answer = self.request(who, "GET", T.BITCOIN_LIST_ROUTE, None, station, retry=False)
        body = answer.json if isinstance(answer.json, dict) else None
        code = (answer.refusal or {}).get("code")
        kind = "unread"
        held: Optional[bool] = None
        opened: Any = None
        wallets: List[Dict[str, Any]] = []
        said: List[str] = []
        if self.route_not_found(answer):
            kind = "absent"
            said.append(T.BITCOIN_NOT_KNOWN_WORDS % (T.BITCOIN_LIST_ROUTE, answer.sentence()))
            self.skip_the_bitcoin_stations(station, said[0])
        elif code in (T.BITCOIN_ROAD_CLOSED, T.BITCOIN_SOURCES_DISAGREE, T.BITCOIN_READS_LIMITED):
            kind = {T.BITCOIN_ROAD_CLOSED: "closed_road", T.BITCOIN_SOURCES_DISAGREE: "stopped", T.BITCOIN_READS_LIMITED: "limited"}[code]
            said.append(self.judge_bitcoin_road_refusal(station, answer))
            if kind == "closed_road":
                self.skip_the_bitcoin_stations(station, T.BITCOIN_ROAD_CLOSED_WORDS % answer.sentence())
        elif not answer.ok or body is None or not isinstance(body.get("held"), bool):
            unanswered = not answer.ok or body is None
            heard = answer.sentence() if unanswered else "the answer carries held %s among the keys %s" % (
                json.dumps((body or {}).get("held")), ", ".join(sorted(str(k) for k in (body or {}))) or "none")
            said.append("the estate did not answer whether it holds bitcoin: %s" % heard)
            self.finding(station, "whether the estate holds bitcoin", None, answer,
                         "the specification (§6): GET %s answers whether the estate holds bitcoin — held true or false" % T.BITCOIN_LIST_ROUTE, heard)
        elif body["held"] is False:
            kind, held = "not_held", False
            said.append(T.BITCOIN_NOT_HELD_WORDS % T.BITCOIN_LIST_ROUTE)
            shown = T.bitcoin_addresses_in(body)
            if shown:
                self.finding(station, "an address shown by an estate that holds no bitcoin", None, answer,
                             "the specification (§3): the address is shown only on an estate whose charter says the company holds bitcoin",
                             "the estate answers held false and shows %s" % ", ".join(shown))
            if bitcoin.get("charter_named") is True:
                self.finding(station, "the charter names bitcoin and the estate answers that it holds none", None, answer,
                             "the specification (§1, the one reader): held is read from the newest written Policy Interview's charter, and this run's compiled "
                             "charter carries %s" % T.HELD_NETWORKS_FIELD, "the estate answers held false")
            self.skip_the_bitcoin_stations(station, said[0])
        elif not self.bitcoin_is_walked():
            # Spec T35: the estate answers that it holds bitcoin though the harness answers C9B No — a holding that is not this book's doing. The stations
            # were taught to Spec AER360-BTC-1 and judge nothing of an estate after Spec AER360-BTC-2: nothing is held to the older specification, and
            # no Bitcoin row is offered to any door
            kind, held = "held_not_walked", True
            said.append(T.BITCOIN_HELD_NOT_WALKED_WORDS % T.BITCOIN_LIST_ROUTE)
            self.skip_the_bitcoin_stations(station, said[0])
        else:
            held = True
            opened = body.get("open")
            listed = [w for w in body["wallets"] if isinstance(w, dict)] if isinstance(body.get("wallets"), list) else []
            if opened is False:
                kind = "row_closed"
                in_the_words = matches_sentence(T.BITCOIN_ADDRESS_OPENS_LATER_SENTENCE, answer.text)
                if not in_the_words:
                    self.finding(station, "the closed row's sentence", None, answer,
                                 "the specification (Finding 8, BITCOIN_ADDRESS_OPENS_LATER_SENTENCE): \"%s\"" % T.BITCOIN_ADDRESS_OPENS_LATER_SENTENCE,
                                 "the estate says: %s" % (" | ".join(T.sentences_in(body)) or "no sentence at all"))
                shown = T.bitcoin_addresses_in(body)
                if listed or shown:
                    self.finding(station, "a closed row that shows a wallet or an address", None, answer,
                                 "the specification (Finding 8): held true, open false and no wallets — no address is derived for, or shown to, any estate while "
                                 "the row is closed", "the estate lists %d wallet(s) and shows %s" % (len(listed), ", ".join(shown) or "no address"))
                if network != T.BITCOIN_CHAIN:
                    self.finding(station, "a closed row on a sandbox estate", None, answer,
                                 "the specification (Finding 8): the main network's row alone is closed, and a sandbox estate sees its %s test network address" % prefix,
                                 "this estate's realm is %s and the estate answers open false" % (realm or "not stated"))
                if in_the_words:
                    said.append("held true, open false and no address: the main network's row is closed until moving bitcoin out is built, and the estate says so "
                                "in the specification's sentence — \"%s\"" % T.BITCOIN_ADDRESS_OPENS_LATER_SENTENCE)
                else:
                    said.append("held true and open false, in other words than the specification's: %s" % (" | ".join(T.sentences_in(body)) or "no sentence at all"))
            else:
                kind = "wallets"
                if network == T.BITCOIN_CHAIN:
                    self.finding(station, "the main network's row answered open", None, answer,
                                 "the specification (Finding 8): BITCOIN_MAIN_NETWORK_OPEN is false until brief AER360-BTC-2, so a live estate that said Yes is "
                                 "answered held true, open false, no wallets and one sentence",
                                 "this estate's realm is %s and the estate answers open %s with %d wallet(s)" % (realm or "not stated", json.dumps(opened), len(listed)))
                said.append("held true%s on %s (the realm is %s): %d wallet(s) in the founder's sight" % (
                    "" if opened is None else ", open %s" % json.dumps(opened), network, realm or "not stated, so the row is taken as the main network's", len(listed)))
                for entry in listed:
                    shown = T.bitcoin_addresses_in(entry)
                    sentences = T.sentences_in(entry)
                    wallet = {"walletId": entry.get("walletId") or entry.get("id"),
                              "label": str(entry.get("walletNumber") or entry.get("name") or entry.get("walletId") or entry.get("id") or "unnumbered"),
                              "address": shown[0] if shown else None, "fault": None, "sentence": sentences[0] if sentences else None}
                    if wallet["address"] is not None:
                        wallet["fault"] = T.bitcoin_address_fault(wallet["address"], network)
                        if wallet["fault"]:
                            self.finding(station, "the address shown for wallet %s is not of the form of %s" % (wallet["label"], network), None, answer,
                                         "the specification (§3): the native SegWit address of the wallet's key, %s… on %s, the row of this estate's realm" % (prefix, network),
                                         "the estate shows %r: %s" % (wallet["address"], wallet["fault"]))
                            said.append("wallet %s shows %s — not of the form of %s: %s" % (wallet["label"], wallet["address"], network, wallet["fault"]))
                        else:
                            said.append("wallet %s shows %s, of the form of %s (%s…)" % (wallet["label"], wallet["address"], network, prefix))
                    elif wallet["sentence"] is not None:
                        said.append("wallet %s shows no address and says why: \"%s\"" % (wallet["label"], wallet["sentence"]))
                    else:
                        self.finding(station, "wallet %s is shown with neither an address nor a sentence" % wallet["label"], None, answer,
                                     "the specification (§6): each wallet in the reader's sight with its address or the sentence for its absence",
                                     "the wallet's entry carries the keys %s" % (", ".join(sorted(str(k) for k in entry)) or "none"))
                        said.append("wallet %s shows neither an address nor a sentence" % wallet["label"])
                    wallets.append(wallet)
        expected = ("whether the estate holds bitcoin and, where it does, each wallet in the founder's sight with its address or the sentence for its absence "
                    "(%s, §6): held true with each address of the form of %s (%s…), the row of this estate's realm (%s); held true, open false, no wallets and "
                    "the one sentence where the main network's row is closed (Finding 8); held false, or no such road, and the Bitcoin stations after are "
                    "skipped by name; %s (503) where the road is closed on this deployment, and they are skipped as well" % (
                        T.BITCOIN_SPEC, network, prefix, realm or "not stated", T.BITCOIN_ROAD_CLOSED))
        bitcoin.update(read=True, kind=kind, held=held, open=opened, network=network, wallets=wallets, said="; ".join(said))
        self.step(station, answer, expected, bitcoin["said"] or answer.sentence(), None, who.name)
        return bitcoin

    def bitcoin_prologue(self, station: str) -> Optional[Outcome]:
        """
        What every Bitcoin station after S5b-1 does first: the estate's standing read where this run has not read it (a run resumed past S5b-1),
        once; then, where the estate answered that it does not hold bitcoin or that the road is closed on this deployment, the station's skip, in
        the one sentence that says which (Spec T32 item 6). None where the station is to walk.
        """
        before = len(self.findings)
        bitcoin = self.facts["bitcoin"]
        if not bitcoin["read"]:
            self.read_bitcoin_standing(station, self.founder())
        if bitcoin["skipped"]:
            return Outcome(station, SKIPPED if len(self.findings) == before else FAIL, T.BITCOIN_STATIONS_SKIPPED_SENTENCE % (bitcoin["skipped_at"], bitcoin["skipped"]))
        return None

    def station_s5b_1(self) -> Outcome:
        founder = self.founder()
        before = len(self.findings)
        bitcoin = self.read_bitcoin_standing("S5b-1", founder)
        failed = len(self.findings) > before
        kind, words = bitcoin["kind"], str(bitcoin["said"])
        if kind in ("absent", "not_held", "held_not_walked"):
            return Outcome("S5b-1", FAIL if failed else SKIPPED, "%s; the Bitcoin stations after it are skipped with it, counted as skipped and never as passed" % (
                T.BITCOIN_STATIONS_SKIPPED_SENTENCE % (bitcoin["skipped_at"], bitcoin["skipped"])))
        if kind == "closed_road":
            return Outcome("S5b-1", FAIL if failed else PASS, "%s; no address was shown, and the Bitcoin stations after this one are skipped by name" % words)
        if kind in ("stopped", "limited"):
            return Outcome("S5b-1", FAIL if failed else PASS, "%s; no address was shown in this run" % words)
        if kind == "row_closed":
            self.note("S5b-1", T.BITCOIN_NO_ADDRESS_FOR_A_PERSON_LINE % T.BITCOIN_ROW_CLOSED_WORDS)
            return Outcome("S5b-1", FAIL if failed else PASS, "the estate's sentence as expected: %s" % words)
        if kind == "wallets":
            shown = [w for w in bitcoin["wallets"] if w.get("address") and not w.get("fault")]
            for wallet in shown:
                self.note("S5b-1", T.BITCOIN_ADDRESS_FOR_A_PERSON_LINE % (wallet["label"], wallet["address"], bitcoin["network"]))
            if not shown:
                self.note("S5b-1", T.BITCOIN_NO_ADDRESS_FOR_A_PERSON_LINE % "no wallet in the founder's sight shows an address of the estate's row")
            return Outcome("S5b-1", FAIL if failed else PASS, words)
        return Outcome("S5b-1", FAIL, words)

    # -- S5b-2 Bitcoin reading (Spec T32 item 4; Spec AER360-BTC-1 §4 to §6 and its two readings) ------------------------------------------------
    def read_bitcoin_wallet(self, station: str, who: Person, wallet: Dict[str, Any]) -> Dict[str, Any]:
        """
        One wallet's reading, as the founder's "Read this wallet's bitcoin" asks it: GET /v1/aer360/bitcoin/wallets/:walletId, once, never retried
        (a press is one reading). The answer is told apart as the specification tells it apart: a reading (it carries historyWhole, the one field
        the specification names on it); a silence (it answers `silent`, with its sentence, and bitcoinTipsApartSentence where the cause is
        'tips_apart') — reported as a silence, never a pass; the road's three refusals (`judge_bitcoin_road_refusal`); or an answer with a
        sentence and no reading, for a wallet that shows no address. Returns {kind, words, sentence}; a difference from the specification is a
        finding that names both.
        """
        label = str(wallet.get("label"))
        answer = self.request(who, "GET", T.BITCOIN_WALLET_ROUTE % wallet.get("walletId"), None, station, retry=False)
        body = answer.json if isinstance(answer.json, dict) else None
        code = (answer.refusal or {}).get("code")
        expected = ("the wallet's reading (%s, §4 to §6): %s true or false and the reading of the address the list showed, two sources or more where the answer "
                    "names them; or %s, %s (503) or %s (429), each the estate's refusal as expected; or a silence (%s), reported as a silence and never as a pass" % (
                        T.BITCOIN_SPEC, T.BITCOIN_HISTORY_WHOLE_FIELD, T.BITCOIN_ROAD_CLOSED, T.BITCOIN_SOURCES_DISAGREE, T.BITCOIN_READS_LIMITED, T.BITCOIN_STATE_SILENT))
        sentence = answer.sentence()
        if code in (T.BITCOIN_ROAD_CLOSED, T.BITCOIN_SOURCES_DISAGREE, T.BITCOIN_READS_LIMITED):
            kind = {T.BITCOIN_ROAD_CLOSED: "closed_road", T.BITCOIN_SOURCES_DISAGREE: "stopped", T.BITCOIN_READS_LIMITED: "limited"}[code]
            words = "wallet %s: %s" % (label, self.judge_bitcoin_road_refusal(station, answer))
        elif not answer.ok or body is None:
            kind = "unread"
            words = "wallet %s: the estate answered %s, which is neither a reading, a silence nor one of the road's refusals" % (label, answer.sentence())
            self.finding(station, "the reading of wallet %s" % label, None, answer, expected, answer.sentence())
        else:
            strings = T.deep_strings(body)
            sentences = T.sentences_in(body)
            sentence = " ".join(sentences)
            whole = T.deep_find(body, T.BITCOIN_HISTORY_WHOLE_FIELD)
            if T.BITCOIN_STATE_SILENT in strings:
                kind = "silent"
                cause = T.deep_find(body, "cause")
                if not sentences:
                    self.finding(station, "a silence with no sentence for wallet %s" % label, None, answer,
                                 "the specification (§4, §6): a silent source is an answer with a sentence, the silence in its own sentence", "the estate answered silent and said no sentence")
                if cause == T.BITCOIN_CAUSE_TIPS_APART and not matches_sentence(T.BITCOIN_TIPS_APART_SENTENCE, answer.text):
                    self.finding(station, "the silence of tips that stood apart, for wallet %s" % label, None, answer,
                                 "the specification (the reading of 13 November, bitcoinTipsApartSentence): \"%s\"" % T.BITCOIN_TIPS_APART_SENTENCE,
                                 "the estate says: %s" % (sentence or "no sentence at all"))
                words = "wallet %s: %s%s" % (label, T.BITCOIN_SILENCE_WORDS % (("\"%s\"" % sentence) if sentence else "the estate answered silent and said no sentence"),
                                             (" (cause %s)" % cause) if cause else "")
            elif T.BITCOIN_STATE_ROW_CLOSED in strings:
                kind = "row_closed"
                words = "wallet %s: the reading answered %s — \"%s\"" % (label, T.BITCOIN_STATE_ROW_CLOSED, sentence)
                self.finding(station, "a reading that answers a closed row for wallet %s" % label, None, answer,
                             "the specification (Finding 8): %s is the reading of a closed row, and the list answered this estate an open one" % T.BITCOIN_STATE_ROW_CLOSED,
                             "the list showed wallet %s and its reading answers %s" % (label, T.BITCOIN_STATE_ROW_CLOSED))
            elif whole is not None:
                kind = "reading"
                if not isinstance(whole, bool):
                    self.finding(station, "%s of wallet %s's reading" % (T.BITCOIN_HISTORY_WHOLE_FIELD, label), None, answer,
                                 "the specification (the reading of 13 November): %s true, or false where the history is longer than the bound" % T.BITCOIN_HISTORY_WHOLE_FIELD,
                                 "the reading carries %s %s" % (T.BITCOIN_HISTORY_WHOLE_FIELD, json.dumps(whole, ensure_ascii=False)))
                sources = T.bitcoin_sources_named(body)
                if sources is not None and sources < 2:
                    self.finding(station, "the sources of wallet %s's reading" % label, None, answer,
                                 "the specification (§4): every read is asked of every source the setting names, and a network is open only where two different hosts are named",
                                 "the reading names %d source(s)" % sources)
                read_of = T.bitcoin_addresses_in(body)
                if read_of and wallet.get("address") and wallet["address"] not in read_of:
                    self.finding(station, "wallet %s's reading is of another address" % label, None, answer,
                                 "the reading of the address the list showed for this wallet, %s" % wallet["address"], "the reading names %s" % ", ".join(read_of))
                words = "wallet %s: a reading — %s %s; %s; the estate's answer, for a person: %s" % (
                    label, T.BITCOIN_HISTORY_WHOLE_FIELD, json.dumps(whole),
                    ("%d sources answered and agree" % sources) if sources is not None else
                    "not compared: the answer names its sources under no key the harness can read (the specification gives the screen's words for them, not the wire's field)",
                    json.dumps(self.secrets.redact(body), ensure_ascii=False)[:600])
            else:
                kind = "no_reading"
                words = "wallet %s: no reading — %s" % (label, ("\"%s\"" % sentence) if sentence else "the estate said no sentence")
                if wallet.get("address"):
                    self.finding(station, "wallet %s shows an address and its reading is none" % label, None, answer,
                                 "the specification: the wallet's reading answers %s, or a silence, or one of the road's refusals" % T.BITCOIN_HISTORY_WHOLE_FIELD,
                                 "the answer carries the keys %s" % (", ".join(sorted(str(k) for k in body)) or "none"))
                elif not sentences:
                    self.finding(station, "wallet %s shows no address and its reading says nothing" % label, None, answer,
                                 "the specification (§6): no address is an answer with a sentence", "the answer carries the keys %s" % (", ".join(sorted(str(k) for k in body)) or "none"))
        self.step(station, answer, expected, words, None, who.name)
        return {"kind": kind, "words": words, "sentence": sentence, "wallet": label}

    def station_s5b_2(self) -> Outcome:
        founder = self.founder()
        before = len(self.findings)
        skipped = self.bitcoin_prologue("S5b-2")
        if skipped is not None:
            return skipped
        bitcoin = self.facts["bitcoin"]
        if bitcoin["kind"] == "row_closed":
            return Outcome("S5b-2", SKIPPED if len(self.findings) == before else FAIL, "skipped by name: %s" % T.BITCOIN_ROW_CLOSED_WORDS)
        with_id = [w for w in bitcoin["wallets"] if w.get("walletId")]
        asked = [w for w in with_id if w.get("address") and not w.get("fault")][:T.BITCOIN_READINGS_AT_MOST] or with_id[:1]
        if not asked:
            return Outcome("S5b-2", SKIPPED if len(self.findings) == before else FAIL,
                           "skipped by name: the estate listed no wallet a reading could be asked of (%s)" % (bitcoin["said"] or "GET %s said nothing" % T.BITCOIN_LIST_ROUTE))
        readings: List[Dict[str, Any]] = []
        for wallet in asked:
            reading = self.read_bitcoin_wallet("S5b-2", founder, wallet)
            readings.append(reading)
            if reading["kind"] in ("closed_road", "stopped", "limited"):
                break  # the road's answer is the deployment's or the caller's, not this wallet's: another wallet would hear it again
        bitcoin["readings"] = readings
        said = "; ".join(r["words"] for r in readings)
        closed = next((r for r in readings if r["kind"] == "closed_road"), None)
        if closed is not None:
            self.skip_the_bitcoin_stations("S5b-2", T.BITCOIN_ROAD_CLOSED_WORDS % closed["sentence"])
            said += "; the Bitcoin stations after this one are skipped by name"
        if len(self.findings) > before:
            return Outcome("S5b-2", FAIL, said)
        if any(r["kind"] == "silent" for r in readings):
            raise StationStop(said, prerequisite=BITCOIN_SOURCES_SILENT)
        if any(r["kind"] in ("reading", "closed_road", "stopped", "limited") for r in readings):
            return Outcome("S5b-2", PASS, said)
        return Outcome("S5b-2", SKIPPED, "skipped by name: no reading was taken, because no wallet in the founder's sight shows a Bitcoin address — %s" % said)

    # -- S6b, S7b-1 to S7b-4: held, not paid (Spec T32 item 5; Spec AER360-BTC-1 §2, "The refusals" and Finding 8) -------------------------------
    # One station for each door a payment enters by. Each offers the door one Bitcoin row — one satoshi, on the estate's own row, to the address the
    # estate itself shows for the holding — and expects BITCOIN_HELD_NOT_PAID, 422, in the estate's judgment sentence, matched with the harness's
    # sentence matcher so that what the door did not do may follow it. Nothing is paid and nothing moves; a row the estate wrongly kept is a
    # finding, left as the estate made it and never submitted, approved or executed. Two doors are not walked and say so by name (S7b-2, S7b-4).
    def bitcoin_offer(self) -> Tuple[str, str, str]:
        """
        The row and the address a door station offers, and the words for which they are: the address the estate itself shows for the holding on
        the row of its realm, read at S5b-1; or, where the estate shows this run none (the row closed, or no wallet's key point on the trail),
        the one address the specification writes out — BIP-173's own example, on the main network's row. The harness invents no address.
        """
        bitcoin = self.facts["bitcoin"]
        own = next((w for w in bitcoin["wallets"] if w.get("address") and not w.get("fault")), None)
        if own is not None:
            return str(bitcoin["network"]), str(own["address"]), T.BITCOIN_OWN_ADDRESS_WORDS % (own["label"], bitcoin["network"])
        return T.BITCOIN_CHAIN, T.BITCOIN_SPEC_EXAMPLE_ADDRESS, T.BITCOIN_SPEC_ADDRESS_WORDS % T.BITCOIN_CHAIN

    @staticmethod
    def bitcoin_row(chain: str, address: str, invoice: str) -> Dict[str, Any]:
        """One Bitcoin row as a payment door is offered it: a declared one-off of one satoshi to `address` on `chain`, under the harness's own reference."""
        return {"oneOff": {"chain": chain, "address": address, "declared": True, "payeeName": A.BITCOIN_ONE_OFF_NAME},
                "asset": T.BTC, "chain": chain, "amountMinor": str(T.BITCOIN_PROBE_SATOSHIS), "invoiceRef": invoice}

    @staticmethod
    def refusals_in(value: Any, code: str) -> List[Dict[str, Any]]:
        """Every refusal of `code` an answer carries, at any depth — a review's gate rows among them (setgates.ts lays a row's refusal on its gate)."""
        found: List[Dict[str, Any]] = []

        def walk(inner: Any) -> None:
            if isinstance(inner, dict):
                if inner.get("code") == code and isinstance(inner.get("message"), str):
                    found.append(inner)
                for child in inner.values():
                    walk(child)
            elif isinstance(inner, list):
                for child in inner:
                    walk(child)

        walk(value)
        return found

    @staticmethod
    def held_not_paid_said(message: str) -> bool:
        """The estate's judgment sentence, matched with the harness's sentence matcher, and none of the words Finding 8 says no sentence says."""
        return matches_sentence(T.BITCOIN_HELD_NOT_PAID_SENTENCE, message) and not any(never in message.lower() for never in T.BITCOIN_NEVER_SAID)

    def judge_held_not_paid(self, station: str, door: str, sent: Any, answer: Answer, who: Person) -> Tuple[bool, str]:
        """
        One payment door's answer to a Bitcoin row, held to the specification: refused BITCOIN_HELD_NOT_PAID, 422, in the estate's judgment
        sentence followed by what the door did not do. An acceptance, another code (CHAIN_RECEIVABLE_ONLY's "not yet" among them), another
        status or another sentence is a finding that names both. Returns whether the refusal was as expected, and the words.
        """
        refusal = answer.refusal or {}
        code, message = refusal.get("code"), str(refusal.get("message") or "")
        status = T.BITCOIN_REFUSAL_STATUSES[T.BITCOIN_HELD_NOT_PAID]
        expected = ("%d %s: \"%s\" followed by what the door did not do (%s, section 2 and Finding 8), matched with the harness's sentence matcher; nothing "
                    "written and nothing moved" % (status, T.BITCOIN_HELD_NOT_PAID, T.BITCOIN_HELD_NOT_PAID_SENTENCE, T.BITCOIN_SPEC))
        right = answer.status == status and code == T.BITCOIN_HELD_NOT_PAID and self.held_not_paid_said(message)
        if right:
            verdict = "the estate's refusal as expected — %s, %d — \"%s\"" % (code, answer.status, message)
        else:
            heard = ("HTTP %d, and nothing was refused" % answer.status) if answer.ok else "HTTP %d — %s" % (answer.status, answer.sentence())
            verdict = "not refused as the specification says: %s — a finding" % heard
            self.finding(station, "%s did not refuse a Bitcoin row as the specification says" % door, sent, answer, expected, "the door answered %s" % heard)
        self.step(station, answer, expected, verdict, sent, who.name)
        return right, verdict

    def runs_carrying(self, station: str, who: Person, invoice: str) -> Tuple[Answer, List[str]]:
        """The runs register read after a Bitcoin row was offered: the ids of the runs that carry the row's reference — none, where the door created nothing."""
        register = self.request(who, "GET", "/v1/sets", None, station)
        self.step(station, register, "the runs register: no run carries %s — nothing was created" % invoice, "answered" if register.ok else register.sentence(), None, who.name)
        carrying: List[str] = []
        if register.ok and isinstance(register.json, dict):
            carrying = [str(s.get("id")) for s in (register.json.get("sets") or []) if isinstance(s, dict)
                        and any(str(i.get("invoiceRef")) == invoice for i in (s.get("instructions") or []) if isinstance(i, dict))]
        return register, carrying

    def station_s6b(self) -> Outcome:
        founder = self.founder()
        before = len(self.findings)
        skipped = self.bitcoin_prologue("S6b")
        if skipped is not None:
            return skipped
        chain, address, offered = self.bitcoin_offer()
        body = {"displayName": A.BITCOIN_PAYEE_PROBE_NAME, "defaultAsset": T.BTC, "defaultChain": chain, "addresses": [{"chain": chain, "address": address}]}
        answer = self.request(founder, "POST", "/v1/payees", body, "S6b")
        right, verdict = self.judge_held_not_paid("S6b", "the payee door (POST /v1/payees)", body, answer, founder)
        register = self.request(founder, "GET", "/v1/payees", None, "S6b")
        self.step("S6b", register, "the payees register after the refusal: no payee stands on a Bitcoin row, and none at the address offered",
                  "answered" if register.ok else register.sentence(), None, founder.name)
        written: List[str] = []
        if register.ok and isinstance(register.json, dict):
            for payee in register.json.get("payees") or []:
                if not isinstance(payee, dict):
                    continue
                for row in payee.get("addresses") or []:
                    if isinstance(row, dict) and (T.is_bitcoin_chain(row.get("chain")) or str(row.get("address")) == address):
                        written.append("%s on %s (%s)" % (row.get("address"), row.get("chain"), payee.get("displayName")))
        if written:
            self.finding("S6b", "a payee stands on a Bitcoin row", body, register,
                         "no payee on a Bitcoin row: bitcoin is held on this estate and is not a method of payment (%s, section 2)" % T.BITCOIN_SPEC,
                         "the register holds %s" % "; ".join(written))
        words = "a payee offered on %s at %s — %s: %s; %s" % (
            chain, address, offered, verdict, "nothing written" if not written else "the register holds %s" % "; ".join(written))
        return Outcome("S6b", PASS if right and len(self.findings) == before else FAIL, words)

    def station_s7b_1(self) -> Outcome:
        clerk = self.clerk()
        before = len(self.findings)
        skipped = self.bitcoin_prologue("S7b-1")
        if skipped is not None:
            return skipped
        chain, address, offered = self.bitcoin_offer()
        body = {"pays": [self.bitcoin_row(chain, address, A.BITCOIN_SET_INVOICE)], "duplicatesAcknowledged": False}
        door = "the set's review (POST /v1/sets/review)"
        review = self.request(clerk, "POST", "/v1/sets/review", body, "S7b-1")
        carried = self.refusals_in(review.json, T.BITCOIN_HELD_NOT_PAID) if review.ok else []
        if carried:
            # the review answered, and its gate refuses the row (the specification's "gate row in setgates.ts"): the judgment is the same sentence
            payload = review.json if isinstance(review.json, dict) else {}
            right = payload.get("acceptable") is not True and all(self.held_not_paid_said(str(r.get("message") or "")) for r in carried)
            expected = ("the review refusing the row %s in \"%s\" followed by what the door did not do — on the answer itself (422) or on its gate's row with "
                        "the review not acceptable (%s, section 2 and Finding 8); nothing created" % (T.BITCOIN_HELD_NOT_PAID, T.BITCOIN_HELD_NOT_PAID_SENTENCE, T.BITCOIN_SPEC))
            heard = "the review answered HTTP %d, acceptable %s, its gate's row refused %s — \"%s\"" % (
                review.status, json.dumps(payload.get("acceptable")), T.BITCOIN_HELD_NOT_PAID, carried[0].get("message"))
            verdict = ("the estate's refusal as expected — %s" % heard) if right else "not refused as the specification says: %s — a finding" % heard
            if not right:
                self.finding("S7b-1", "%s did not refuse a Bitcoin row as the specification says" % door, body, review, expected, heard)
            self.step("S7b-1", review, expected, verdict, body, clerk.name)
        else:
            right, verdict = self.judge_held_not_paid("S7b-1", door, body, review, clerk)
        register, carrying = self.runs_carrying("S7b-1", clerk, A.BITCOIN_SET_INVOICE)
        if carrying:
            self.finding("S7b-1", "a run stands with the reviewed Bitcoin row", body, register, "no run carrying %s: a review creates nothing" % A.BITCOIN_SET_INVOICE,
                         "the register holds %s" % ", ".join(carrying))
        words = "a set of one payment of %s on %s to %s — %s — offered to its review: %s; %s" % (
            T.btc_words(T.BITCOIN_PROBE_SATOSHIS), chain, address, offered, verdict, "nothing created" if not carrying else "a run stands: %s" % ", ".join(carrying))
        return Outcome("S7b-1", PASS if right and len(self.findings) == before else FAIL, words)

    def station_s7b_2(self) -> Outcome:
        """The imported file's door, which the harness does not walk and says so by name; where the Bitcoin stations are skipped, that sentence stands first."""
        bitcoin = self.facts["bitcoin"]
        if bitcoin["skipped"]:
            return Outcome("S7b-2", SKIPPED, T.BITCOIN_STATIONS_SKIPPED_SENTENCE % (bitcoin["skipped_at"], bitcoin["skipped"]))
        return Outcome("S7b-2", SKIPPED, T.BITCOIN_IMPORT_NOT_WALKED_SENTENCE)

    def station_s7b_3(self) -> Outcome:
        clerk = self.clerk()
        before = len(self.findings)
        skipped = self.bitcoin_prologue("S7b-3")
        if skipped is not None:
            return skipped
        chain, address, offered = self.bitcoin_offer()
        body = {"pays": [self.bitcoin_row(chain, address, A.BITCOIN_RUN_INVOICE)], "duplicatesAcknowledged": False,
                "idempotencyKey": "aer360-harness-%s-%s" % (self.run_stamp, A.BITCOIN_RUN_KEY), "reference": "Harness bitcoin probe %s" % A.BITCOIN_RUN_KEY}
        created = self.request(clerk, "POST", "/v1/sets", body, "S7b-3")
        right, verdict = self.judge_held_not_paid("S7b-3", "the run road (POST /v1/sets)", body, created, clerk)
        register, carrying = self.runs_carrying("S7b-3", clerk, A.BITCOIN_RUN_INVOICE)
        if carrying:
            self.finding("S7b-3", "a run stands with a Bitcoin row", body, register,
                         "no run carrying %s: the creation refuses a Bitcoin row (%s, section 2)" % (A.BITCOIN_RUN_INVOICE, T.BITCOIN_SPEC),
                         "the register holds %s — left as the estate made it, never submitted, approved or executed by the harness" % ", ".join(carrying))
        words = "a run of one payment of %s on %s to %s — %s — offered at its creation: %s; %s" % (
            T.btc_words(T.BITCOIN_PROBE_SATOSHIS), chain, address, offered, verdict,
            "no run was created" if not carrying else "a run stands, left as the estate made it and never submitted: %s" % ", ".join(carrying))
        return Outcome("S7b-3", PASS if right and len(self.findings) == before else FAIL, words)

    def station_s7b_4(self) -> Outcome:
        """The deposit door, which the harness does not walk and says so by name; where the Bitcoin stations are skipped, that sentence stands first."""
        bitcoin = self.facts["bitcoin"]
        if bitcoin["skipped"]:
            return Outcome("S7b-4", SKIPPED, T.BITCOIN_STATIONS_SKIPPED_SENTENCE % (bitcoin["skipped_at"], bitcoin["skipped"]))
        return Outcome("S7b-4", SKIPPED, T.BITCOIN_DEPOSIT_NOT_WALKED_SENTENCE)

    def bitcoin_summary_lines(self) -> List[str]:
        """
        Spec T32: the report's summary for the Bitcoin holding — the address the estate shows, printed for a person, as Series G is printed for one;
        or the estate's sentence where it shows none; or why the Bitcoin stations were skipped. The stations skipped are counted as skipped here,
        by name, and never as passed.
        """
        bitcoin = self.facts.get("bitcoin") or {}
        skipped = [o.station for o in self.outcomes if o.station in self.BITCOIN_STATION_IDS and o.outcome == SKIPPED]
        counted = (" Bitcoin stations skipped, counted as skipped and never as passed: %d (%s)." % (len(skipped), ", ".join(skipped))) if skipped else ""
        if bitcoin.get("skipped"):
            return ["Bitcoin (Spec T32): at %s %s.%s" % (bitcoin.get("skipped_at"), bitcoin["skipped"], counted)]
        if not bitcoin.get("read"):
            return ["Bitcoin (Spec T32): the estate's Bitcoin standing was not read in this run.%s" % counted] if counted else []
        shown = [w for w in bitcoin.get("wallets") or [] if w.get("address") and not w.get("fault")]
        if shown:
            said = "; ".join("wallet %s — %s" % (w.get("label"), w.get("address")) for w in shown)
            return ["Bitcoin (Spec T32): the address the estate shows for the holding on %s, for a person: %s. The harness invents no address, asks no faucet and "
                    "sends nothing to it; bitcoin is held and read on this estate, never paid.%s" % (bitcoin.get("network"), said, counted)]
        return ["Bitcoin (Spec T32): no address to print for a person — %s.%s" % (bitcoin.get("said") or "the estate showed none", counted)]

    # -- Spec T35 group 5 (13 December 2026): what the estate has gained since the harness last learned it, walked at no cost ---------------------
    # Five stations beside S7, each with its own letter, as Spec T29's and Spec T32's stand beside it. Each reads or is refused; none creates a
    # run, none presses, none pays and none moves anything. The contract is the estate's own code and specifications at aeredium/AERAccounts
    # 096ae1c9, as the session copied them to reference/estate-at-096ae1c9/; where a fact is in none of those files it is taken from the estate's
    # answer at the run, printed, and not matched.
    TODAY_STATION_IDS = ("S7p-1", "S7p-2", "S7h", "S7t-1", "S7t-2")

    def probe_row(self, station: str, amount_minor: int, invoice: str) -> Dict[str, Any]:
        """
        One row for a review that is never created: `amount_minor` of the payments' asset to the book's first listed payee, by its address id
        where this run or the register resolves it on the payments' chain, else as a declared one-off to that payee's own address — the
        owner's wallet on a real chain, as for every payment of the book (Spec T24; a missing payee.env stops the station by name).
        """
        payee = T.PAYEES[0]
        address_id, _ = self.resolve_payee(payee["key"], payee["name"])
        if address_id is not None:
            return {"payeeAddressId": address_id, "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN, "amountMinor": str(amount_minor), "invoiceRef": invoice}
        return {"oneOff": {"chain": T.PAYEE_CHAIN, "address": self.payee_address(payee["key"], station), "declared": True, "payeeName": payee["name"]},
                "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN, "amountMinor": str(amount_minor), "invoiceRef": invoice}

    def person_limit_standing(self) -> Tuple[Optional[Dict[str, Any]], str]:
        """
        The limit for a named person as THIS RUN wrote it into the wallet account's charter (S5), or None and why not. The two stations walk
        "once that charter is written and only then": the harness knows a charter with the limit stands only where this run's own Account
        Creation Interview was served PN2, took the book's entry and compiled to a written charter. No road a browser walks answers an
        account's charter afterwards, so a run that did not write it (a run resumed past S5; a book whose payments do not stay within the
        limit) skips the two by name, and never counts them as passed.
        """
        record = self.facts.get("person_limit")
        if not isinstance(record, dict):
            return None, "this run compiled no wallet-account charter (S5 did not run to its compile in this run), and no road a browser walks reads an account's charter back"
        if not record.get("written"):
            return None, str(record.get("said") or "this run's wallet-account charter records no limit for a named person")
        if not any(A.ESTATE_LIMIT_FIELD in view for view in self.workspace_views()):
            # the estate's Spec AER360-PLAIN-2 is one specification: the workspace states the estate's limit for one transaction (item 2) from the
            # same version that enforces a named person's (item 6). An estate whose workspace states no such field stands before it, where a
            # person's limits were recorded and enforced nowhere, and nothing is claimed of it.
            return None, ("%s, and the workspace states no %s: the estate stands before its Spec AER360-PLAIN-2, where a named person's limits were recorded "
                          "and enforced nowhere" % (record.get("said"), A.ESTATE_LIMIT_FIELD))
        return record, str(record.get("said"))

    def judge_person_refusal(self, station: str, sent: Any, answer: Answer, who: Person, code: str, said_right: Callable[[str], bool], sentence: str) -> Tuple[bool, str]:
        """
        One review's answer held to the estate's Spec AER360-PLAIN-2, item 6 (with its repairs): refused under `code` in the estate's sentence —
        on the review's own answer (422), or on the answer's gate `person_limit` with the refused payment on its own row and the review not
        acceptable. An acceptance, another code or another sentence is a finding that names both. Returns whether it was as expected, and the words.
        """
        expected = ("refused %s in the estate's sentence, \"%s\" — on the review's own answer (422) or on its gate %s, the refused payment on its own row, with the "
                    "review not acceptable (Spec AER360-PLAIN-2, item 6; packages/shared/src/refusals.ts at 096ae1c9); nothing created and nothing paid" % (code, sentence, A.PERSON_LIMIT_GATE))
        if answer.ok:
            payload = answer.json if isinstance(answer.json, dict) else {}
            carried = self.refusals_in(payload, code)
            gate = gate_of(payload, A.PERSON_LIMIT_GATE)
            right = bool(carried) and all(said_right(str(r.get("message") or "")) for r in carried) and payload.get("acceptable") is not True \
                and (gate is None or gate.get("passed") is not True)
            heard = "the review answered HTTP %d, acceptable %s, its gate %s %s, and %s" % (
                answer.status, json.dumps(payload.get("acceptable")), A.PERSON_LIMIT_GATE,
                "absent" if gate is None else ("passed %s" % json.dumps(gate.get("passed"))),
                ("carries %s — \"%s\"" % (code, carried[0].get("message"))) if carried else "carries no %s refusal" % code)
        else:
            top = answer.refusal or {}
            right = answer.status == 422 and top.get("code") == code and said_right(str(top.get("message") or ""))
            heard = "the review answered %s" % answer.sentence()
        verdict = ("the estate's refusal as expected — %s" % heard) if right else "not refused as the specification says: %s — a finding" % heard
        if not right:
            self.finding(station, "the review did not refuse as a named person's limit says (%s)" % code, sent, answer, expected, heard)
        self.step(station, answer, expected, verdict, sent, who.name)
        return right, verdict

    def nothing_created(self, station: str, who: Person, invoice: str, sent: Any) -> str:
        """After a review: the runs register carries no run under the probe's own reference — a review creates nothing; a run standing there is a finding."""
        register, carrying = self.runs_carrying(station, who, invoice)
        if carrying:
            self.finding(station, "a run stands with the reviewed payment", sent, register, "no run carrying %s: a review creates nothing" % invoice, "the register holds %s" % ", ".join(carrying))
            return "a run stands: %s — left as the estate made it, never submitted, approved or executed by the harness" % ", ".join(carrying)
        return "nothing created and nothing paid"

    # -- S7p-1 A person's limit (Spec AER360-PLAIN-2, item 6: PERSON_LIMIT_EXCEEDED) ---------------------------------------------------------------
    def station_s7p_1(self) -> Outcome:
        record, why = self.person_limit_standing()
        if record is None:
            return Outcome("S7p-1", SKIPPED, T.PERSON_LIMIT_NOT_WRITTEN_SENTENCE % why)
        person = self.people[A.PERSON_LIMIT["person"]]
        entry = next((e for e in record["entries"] if str(e.get("email") or "").strip().lower() == person.email.lower()), None)
        figure = str((entry or {}).get("perPayment") or "").strip()
        if entry is None or not (figure.isdigit() and figure.isascii()):
            return Outcome("S7p-1", SKIPPED, T.PERSON_LIMIT_NOT_WRITTEN_SENTENCE % (
                "the charter this run wrote names no figure for one payment for %s (%s)" % (person.name, json.dumps(entry, ensure_ascii=False))))
        if not person.signed_in:
            raise StationStop("%s has no session in this run, so no payment can be entered as the person the limit names; nothing was offered" % person.name,
                              prerequisite=NO_SESSION_FOR_THE_PERSON)
        limit_cents = int(figure) * 100
        amount_cents = limit_cents + A.PROBE_ONE_CENT
        estate_limit, _ = self.estate_limit()
        if estate_limit is not None and self.workspace_realm() != A.LIVE_REALM and amount_cents > estate_limit:
            # a payment above the estate's own limit is refused for that and "is not also said to be above a person's figure": nothing here is provable
            return Outcome("S7p-1", SKIPPED, T.PERSON_LIMIT_NOT_PROVABLE_SENTENCE % (person.name, usd(limit_cents), usd(estate_limit)))
        before = len(self.findings)
        body = {"pays": [self.probe_row("S7p-1", amount_cents * 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2), A.PERSON_LIMIT_PROBE_INVOICE)], "duplicatesAcknowledged": False}
        review = self.request(person, "POST", "/v1/sets/review", body, "S7p-1")
        right, verdict = self.judge_person_refusal("S7p-1", body, review, person, A.PERSON_LIMIT_EXCEEDED,
                                                   lambda message: A.person_per_payment_limit_said(message, person.email, limit_cents),
                                                   A.person_per_payment_limit_sentence(person.email, limit_cents, amount_cents))
        created = self.nothing_created("S7p-1", person, A.PERSON_LIMIT_PROBE_INVOICE, body)
        words = "one payment of %s entered by %s, one cent above the %s her charter lets her pay in one payment from %s, offered to its review: %s; %s" % (
            usd(amount_cents), person.name, usd(limit_cents), record.get("account") or "the account", verdict, created)
        return Outcome("S7p-1", PASS if right and len(self.findings) == before else FAIL, words)

    # -- S7p-2 A sign-in no invitation names (Spec AER360-PLAIN-4 to PLAIN-6: PERSON_LIMIT_SIGN_IN_UNNAMED) -----------------------------------------
    def unnamed_sign_in(self, station: str, reader: Person) -> Tuple[Optional[Person], str]:
        """
        A person of the harness's own who may enter a payment and whose sign-in NO INVITATION NAMES, by the estate's own invitation register
        (GET /v1/invites) — the founder first, since the founder's first key is the one the estate's Spec AER360-PLAIN-6 names: "a person is
        named by the invitation their sign-in redeemed, or by nothing". A sign-in is taken as named where a redeemed row of the register
        carries the person's work email and, where the row states a credential, the credential this run's session carries. Answers the
        person, or None, and the words. Where every such sign-in is named — a founder whose own invitation names them — the prerequisite did
        not arise, and the station says so.
        """
        register = self.request(reader, "GET", "/v1/invites", None, station)
        self.step(station, register, "the invitation register, read for which of the harness's sign-ins a redeemed invitation names by its work email",
                  "answered" if register.ok else register.sentence(), None, reader.name)
        if not register.ok or not isinstance(register.json, dict):
            return None, "the invitation register could not be read (%s), so which sign-in no invitation names is not known" % register.sentence()
        rows = [r for r in (register.json.get("invites") or []) if isinstance(r, dict)]
        named: List[str] = []
        for key in (A.FOUNDER,) + A.AUTHORS_INVITED:
            person = self.people[key]
            if not person.signed_in:
                continue
            naming = [r for r in rows if str(r.get("email") or "").strip().lower() == person.email.lower() and r.get("state") == "redeemed"
                      and (not r.get("credentialId") or str(r.get("credentialId")) == str(person.credential_id))]
            if not naming:
                return person, "%s signs in under the credential %s, and no redeemed invitation of the register names it with the address %s" % (
                    person.name, last4(person.credential_id), person.email)
            named.append(person.name)
        return None, "the register's redeemed invitations name every sign-in of the harness's that may enter a payment (%s)" % (names_in_words(named) or "none holds a session")

    def station_s7p_2(self) -> Outcome:
        record, why = self.person_limit_standing()
        if record is None:
            return Outcome("S7p-2", SKIPPED, T.PERSON_LIMIT_NOT_WRITTEN_SENTENCE % why)
        founder = self.founder()
        person, found = self.unnamed_sign_in("S7p-2", founder)
        if person is None:
            return Outcome("S7p-2", SKIPPED, T.NO_UNNAMED_SIGN_IN_SENTENCE % found)
        before = len(self.findings)
        amount_cents = A.PROBE_ONE_CENT
        body = {"pays": [self.probe_row("S7p-2", amount_cents * 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2), A.UNNAMED_SIGN_IN_PROBE_INVOICE)], "duplicatesAcknowledged": False}
        review = self.request(person, "POST", "/v1/sets/review", body, "S7p-2")
        right, verdict = self.judge_person_refusal("S7p-2", body, review, person, A.PERSON_LIMIT_SIGN_IN_UNNAMED,
                                                   lambda message: message == A.PERSON_LIMIT_SIGN_IN_UNNAMED_SENTENCE, A.PERSON_LIMIT_SIGN_IN_UNNAMED_SENTENCE)
        created = self.nothing_created("S7p-2", person, A.UNNAMED_SIGN_IN_PROBE_INVOICE, body)
        words = "%s; one payment of %s entered under that sign-in from the account whose charter sets a limit for a named person (%s), offered to its review: %s; %s" % (
            found, usd(amount_cents), record.get("said"), verdict, created)
        return Outcome("S7p-2", PASS if right and len(self.findings) == before else FAIL, words)

    # -- S7h Holdings by network (Spec AER360-HOLD-1) ------------------------------------------------------------------------------------------------
    def station_s7h(self) -> Outcome:
        founder = self.founder()
        before = len(self.findings)
        answer = self.request(founder, "GET", T.HOLDINGS_ROUTE, None, "S7h")
        expected = ("the Holdings read (Spec AER360-HOLD-1; wire.ts Aer360HoldingsView): the close it was read at, and under \"%s\" one line for each asset on each "
                    "network with the wallets that hold it — each line's total the sum of its wallets to the last unit, no number where a balance could not be "
                    "read, a worth only where every amount was priced; or, with no completed close, the one sentence and no line" % T.HOLDINGS_OF_THIS_ESTATE)
        if self.route_not_found(answer):
            self.step("S7h", answer, expected, answer.sentence(), None, founder.name)
            return Outcome("S7h", SKIPPED, T.ROAD_NOT_KNOWN_SENTENCE % (T.HOLDINGS_ROUTE, answer.sentence(), "Spec AER360-HOLD-1"))
        if not answer.ok or not isinstance(answer.json, dict):
            self.step("S7h", answer, expected, answer.sentence(), None, founder.name)
            raise StationStop("GET %s answered %s" % (T.HOLDINGS_ROUTE, answer.sentence()))
        _, rows = self.read_wallet_register("S7h", founder, "the Wallets register, read so that each wallet under a line of the Holdings read is held to being one the register lists")
        problems, said = audit_holdings(answer.json, rows, self.workspace_realm())
        self.step("S7h", answer, expected, "; ".join(said), None, founder.name)
        for problem in problems:
            self.finding("S7h", problem["probe"], None, answer, problem["expected"], problem["said"])
        self.facts["holdings"] = {"closeDate": answer.json.get("closeDate"), "asOf": answer.json.get("asOf"), "absence": answer.json.get("absence"), "said": "; ".join(said)}
        return Outcome("S7h", FAIL if len(self.findings) > before else PASS, "; ".join(said))

    # -- S7t-1 The Actions page (Spec AER360-TRAIL-1) ------------------------------------------------------------------------------------------------
    def station_s7t_1(self) -> Outcome:
        founder = self.founder()
        before = len(self.findings)
        table, table_said = ACT.load()
        if table is None:
            raise StationStop("%s; the Actions page is held against the estate's own table and against nothing typed from memory, so nothing was read" % table_said,
                              prerequisite=NO_ACTIONS_TABLE)
        expected = ("the Actions page's own read (routes/actions.ts; actions.ts ActionsView): requests, newest first, each with its acts, and each act said in the "
                    "label and the sentence %s gives its kind; a kind the table does not know is a finding, and a kind that is the machinery's own is not shown" % ACT.ACTIONS_SOURCE)
        page = self.request(founder, "GET", T.ACTIONS_ROUTE, None, "S7t-1")
        if self.route_not_found(page):
            self.step("S7t-1", page, expected, page.sentence(), None, founder.name)
            return Outcome("S7t-1", SKIPPED, T.ROAD_NOT_KNOWN_SENTENCE % (T.ACTIONS_ROUTE, page.sentence(), "Spec AER360-TRAIL-1"))
        if not page.ok or not isinstance(page.json, dict) or not isinstance(page.json.get("requests"), list):
            self.step("S7t-1", page, expected, page.sentence(), None, founder.name)
            raise StationStop("GET %s answered %s, not the page's requests" % (T.ACTIONS_ROUTE, page.sentence()))
        self.step("S7t-1", page, expected, "%d request(s) on the first page" % len(page.json["requests"]), None, founder.name)
        trail = self.read_trail(self, founder, "S7t-1", "the trail (the `audit` register, which the page is read from): each row's audit_id, kind and time, so that an act on the "
                                                       "page is told by the trail's own id and held to the words of its kind")
        if not trail or not any(isinstance(r, dict) and r.get("audit_id") for r in trail):
            raise StationStop("the trail answered no row carrying an audit_id, so no act on the page can be told by its kind; the page was read and nothing was judged",
                              prerequisite=NO_TRAIL_TO_READ)
        problems, counts = audit_actions(page.json, trail, table, instant_of(self.started_at))
        for problem in problems:
            self.finding("S7t-1", problem["probe"], None, page, problem["expected"], problem["said"])
        self.facts["actions"] = counts
        words = ("the Actions page, its first page (%s): %d request(s) carrying %d act(s), %d of them told by the trail and each of those said in the words its kind has "
                 "(%s); of this run, the trail holds %d act(s) of kinds the page shows — %d read back on this page (%s) and %d beyond it, not read — and %d of the machinery's "
                 "own, none of them shown; %s" % (
                     T.ACTIONS_ROUTE, counts["requests"], counts["acts"], counts["held"], table_said, counts["shown_of_run"], counts["found_of_run"],
                     ", ".join(counts["kinds_found"]) or "none", counts["beyond"], counts["machinery_of_run"],
                     ("%d kind(s) of this run have no words: %s" % (len(counts["unknown"]), ", ".join(counts["unknown"]))) if counts["unknown"] else "no kind without words"))
        if counts["beyond"]:
            self.note("S7t-1", T.ACTIONS_BEYOND_THE_FIRST_PAGE_NOTE % counts["beyond"])
        return Outcome("S7t-1", FAIL if len(self.findings) > before else PASS, words)

    # -- S7t-2 The Completed list (Spec AER360-TRAIL-1) ----------------------------------------------------------------------------------------------
    def signed_requests(self) -> List[Tuple[str, str, str]]:
        """
        The requests THIS RUN'S PEOPLE SIGNED that the inbox's Completed list shows once they have ended (routes/approvals.ts; Spec AER360-TRAIL-1's
        table of kinds): a payee's address promoted to the approved list on their presses (S6, S6s); a payment run an approver of this run
        signed (S7, S7s-1); a change to the charter approved by them and written (S3). Each as (what it is, the id the estate gave it, words).
        A run the estate approved at its submission with no signature asked was signed by nobody and is not among them.
        """
        out: List[Tuple[str, str, str]] = []
        payees = list(self.facts.get("payees") or [])
        solana_payee = (self.facts.get("solana") or {}).get("payee")
        if isinstance(solana_payee, dict):
            payees.append(solana_payee)
        for record in payees:
            counted = [p["who"] for p in (record.get("presses") or []) if isinstance(p, dict) and p.get("status") == 200 and not p.get("refusal_code")]
            if counted and record.get("address_id") and record.get("register_status") == "whitelisted":
                out.append(("a payee's address", str(record["address_id"]), "%s's address, promoted to the approved list on the presses of %s" % (record.get("name"), names_in_words(counted))))
        runs = dict(self.facts.get("sets") or {})
        solana_payment = (self.facts.get("solana") or {}).get("payment")
        if isinstance(solana_payment, dict):
            runs[str(solana_payment.get("key") or "PS1")] = solana_payment
        for key, record in runs.items():
            signed = [a["who"] for a in (record.get("approvals") or []) if isinstance(a, dict) and a.get("given") is not None]
            if signed and record.get("set_id"):
                out.append(("a payment run", str(record["set_id"]), "the run of %s, signed by %s" % (key, names_in_words(signed))))
        for change in self.facts.get("charter_changes") or []:
            if change.get("changeId") and change.get("approved_by") and change.get("written"):
                out.append(("a change to the charter", str(change["changeId"]), "the charter change approved by %s and written" % names_in_words(change["approved_by"])))
        return out

    def station_s7t_2(self) -> Outcome:
        founder = self.founder()
        before = len(self.findings)
        expected = ("the inbox's Completed list (routes/approvals.ts; Spec AER360-TRAIL-1): every request of the kinds the inbox shows that has reached its end, newest "
                    "first, in pages by a cursor — a payee's address promoted, a run approved, a change to the charter applied — each request this run's people signed among them")
        requests: List[Dict[str, Any]] = []
        cursor: Optional[str] = None
        first: Optional[Answer] = None
        pages = 0
        for _ in range(T.COMPLETED_PAGES_AT_MOST):
            path = T.COMPLETED_ROUTE + (("?cursor=%s" % urllib.parse.quote(cursor, safe="")) if cursor else "")
            answer = self.request(founder, "GET", path, None, "S7t-2")
            if first is None:
                first = answer
                if self.route_not_found(answer):
                    self.step("S7t-2", answer, expected, answer.sentence(), None, founder.name)
                    return Outcome("S7t-2", SKIPPED, T.ROAD_NOT_KNOWN_SENTENCE % (T.COMPLETED_ROUTE, answer.sentence(), "Spec AER360-TRAIL-1"))
            body = answer.json if answer.ok and isinstance(answer.json, dict) else None
            listed = [r for r in (body.get("requests") or []) if isinstance(r, dict)] if body is not None and isinstance(body.get("requests"), list) else None
            self.step("S7t-2", answer, expected, ("%d completed request(s)%s" % (len(listed), (" on page %d" % (pages + 1)) if pages else "")) if listed is not None else answer.sentence(),
                      None, founder.name)
            if listed is None:
                if pages == 0:
                    raise StationStop("GET %s answered %s, not the list's requests" % (T.COMPLETED_ROUTE, answer.sentence()))
                break
            pages += 1
            requests.extend(listed)
            cursor = body.get("nextCursor") if isinstance(body.get("nextCursor"), str) and body.get("nextCursor") else None
            if cursor is None or not listed:
                break
        wanted = self.signed_requests()
        kinds = (first.json or {}).get("kinds") if first is not None and isinstance(first.json, dict) else None
        read_words = "the Completed list (%s): %d request(s) read on %d page(s)%s" % (
            T.COMPLETED_ROUTE, len(requests), pages, (", of the kinds %s" % json.dumps(kinds, ensure_ascii=False)) if kinds is not None else "")
        if not wanted:
            self.facts["completed"] = {"requests": len(requests), "wanted": 0, "found": 0}
            return Outcome("S7t-2", SKIPPED, T.NOTHING_SIGNED_SENTENCE % read_words)
        said: List[str] = [read_words]
        found = 0
        for what, ident, words in wanted:
            row = next((r for r in requests if any(ident in text for text in T.deep_strings(r))), None)
            if row is None:
                self.finding("S7t-2", "a request this run's people signed is not read back as completed: %s" % what, {"id": ident}, first,
                             "%s (%s) among the completed requests, newest first: %s" % (what, ident, words),
                             "none of the %d completed request(s) read on %d page(s) carries its id%s" % (
                                 len(requests), pages, " (the list had more pages, which were not read)" if cursor else ""))
                said.append("%s — NOT read back as completed" % words)
                continue
            found += 1
            # what the row says is the estate's own: the shape of a completed request is not among the reference files, so it is printed and not matched
            said.append("%s — read back as completed; the estate's row says: %s" % (words, T.row_words(row)))
        self.facts["completed"] = {"requests": len(requests), "wanted": len(wanted), "found": found}
        return Outcome("S7t-2", FAIL if len(self.findings) > before else PASS, "; ".join(said))

    # -- S8 Journey and readiness --------------------------------------------------------
    def station_s8(self) -> Outcome:
        founder = self.founder()
        view = self.read_journey("S8", founder)
        current = view.get("currentStage")
        current_id = next((s.get("id") for s in view.get("stages") or [] if s.get("current")), None)
        readiness = self.request(founder, "GET", "/v1/workspace/readiness", None, "S8")
        self.step("S8", readiness, "transactable, reason, the workspace", "answered" if readiness.ok else readiness.sentence(), None, founder.name)
        self.facts["readiness"] = readiness.json if isinstance(readiness.json, dict) else None
        if not readiness.ok:
            raise StationStop("GET /v1/workspace/readiness answered %s" % readiness.sentence())
        done = [s.get("id") for s in view.get("stages") or [] if s.get("done")]
        # Spec T13 §5: the line names the funding wallet as the workspace last answered it, beside the readiness it decides
        wallet = self.facts.get("funding_wallet")
        if isinstance(wallet, dict) and wallet.get("address"):
            wallet_words = self.funding_wallet_words(wallet)
        elif self.facts.get("funding_wallet_absence"):
            wallet_words = "funding wallet: none — %s" % self.facts["funding_wallet_absence"]
        else:
            wallet_words = "funding wallet: not read in this run"
        return Outcome("S8", PASS, "journey stage %s of %s (%s); done: %s; readiness: transactable %s, reason %s; %s" % (
            current, view.get("stageCount"), current_id, ", ".join(done) or "none", readiness.json.get("transactable"), readiness.json.get("reason"), wallet_words))

    # -- S9 The tour -----------------------------------------------------------------------
    def station_s9(self) -> Outcome:
        return Outcome("S9", OUT_OF_SCOPE, "the tour's answers as Claude would see them are out of scope: the harness is the founder, not Claude")

    # -- S10 The auditor ----------------------------------------------------------------
    def earlier_policy_stood_written(self) -> Optional[bool]:
        """
        Spec T27: whether an earlier Policy Interview of this estate stood written when S3 read this run's read-back — the fact the read-back's
        ceiling lines are said from (services/onboarding.ts, earlierPolicyStandsWritten), which the estate does not state. Read off what this run
        saw before S3 began, with no call of its own: S2's journey, whose stage 1 is done where a policy interview stands compiled or written
        (services/journey.ts, CHARTER_STATES). A workspace holds one interview of a type in flight, and begin hands a compiled one back to be
        written, never read back (startInterview), so where S3 began an interview standing in_progress or at_read_back, stage 1 done means a
        written one stood beside it. None where S2 did not read the journey in this run (a run resumed at S3), or S3 began an interview
        standing past its read-back.
        """
        view = self.facts["journey"].get("S2")
        if not isinstance(view, dict) or self.facts["interview_began"].get("policy") not in ("in_progress", "at_read_back"):
            return None
        stage = next((s for s in view.get("stages") or [] if isinstance(s, dict) and s.get("id") == JOURNEY_STAGE_IDS[0]), None)
        return bool(stage.get("done")) if stage is not None else None

    def station_s10(self) -> Outcome:
        before = len(self.findings)
        founder = self.people[A.FOUNDER]
        for interview_type in A.INTERVIEW_TYPES:
            readback = self.facts["readback"].get(interview_type)
            answers = self.facts["answers"].get(interview_type) or []
            book = A.ANSWERS.get(interview_type, {})
            lines = (readback or {}).get("lines") or []
            line_ids = [str(l.get("questionId")) for l in lines if not l.get("synthetic")]
            if readback:
                amending = self.earlier_policy_stood_written() if interview_type == "policy" else None
                # Spec T31: the realm the read-back route answered beside its lines, and whether it named approvers for the change (Spec AER360-118)
                # Spec T35: and the estate's own limit for one transaction as the workspace states it, with the letter its references are marked with
                letter = next((str(v.get("sandboxMarkLetter")) for v in self.workspace_views() if v.get("sandboxMarkLetter")), A.DEFAULT_MARK_LETTER)
                for f in audit_readback(interview_type, answers, lines, amending, realm=readback.get("realm"), by_quorum=bool(readback.get("approvers")),
                                        limit_cents=self.estate_limit()[0], letter=letter):
                    if f.get("not_compared"):
                        self.note("S10", "%s: %s" % (f["probe"], f["said"]))
                    else:
                        self.finding("S10", f["probe"], f["sent"], None, f["expected"], f["said"])
                # Spec T12 §0: the note says how many lines came from this run's answers and how many from the book
                self.note("S10", readback_provenance_note(interview_type, answers, lines))
            else:
                self.note("S10", "no read-back recorded for the %s interview in this run; the read-back comparison was not made" % interview_type)
            charter = self.facts["charter"].get(interview_type)
            if charter:
                # Spec T12 §0: the charter's expectation comes from the book for every question the read-back carries
                covered = {qid: book[qid] for qid in line_ids if qid in book}
                covered.update({q: v for q, v, _, _ in answers})
                for f in audit_charter(interview_type, charter, covered):
                    self.finding("S10", f["probe"], f["sent"], None, f["expected"], f["said"])
            else:
                self.note("S10", "no compiled charter recorded for the %s interview; the charter comparison was not made" % interview_type)
        # Spec T31 §1.1: each charter change S3 met, the count read beside what Spec AER360-118 intends — a finding against the estate only where it
        # wrote the change on fewer approvals than the spec's count; the confirmer counted as the spec counts it is a reading, never a finding
        for change in self.facts["charter_changes"]:
            self.note("S10", "charter change %s… (%s): %s" % (T.credential_short_form(change.get("changeId")),
                                                              "opened by this run" if change.get("opened_this_run") else "left by an earlier run", change.get("count_words")))
            if change.get("fewer_than_the_spec"):
                self.finding("S10", "the charter change %s…: the count that wrote it" % T.credential_short_form(change.get("changeId")), None, None,
                             "%d recorded approval(s): approvalsRequired %s, less one for the confirmer where the confirmer counts — %s" % (
                                 change.get("spec_count"), change.get("approvalsRequired"), SPEC_118_COUNTS_THE_CONFIRMER),
                             "the estate wrote the change on %s approval(s) (%s), fewer than the spec's count" % (
                                 change.get("approvals_that_wrote"), ", ".join(change.get("approvedBy_final") or []) or "nobody"))
        # Spec T31 §1.5: each passkey counter adopted from the estate's word — a reading of the harness's own store, never a finding against the estate
        for told in self.facts["counters_adopted"]:
            self.note("S10", "a reading, not a finding: at %s the estate expected counter %d for %s and the store held %d; adopted %d (Spec T31 §1.5)" % (
                told["station"], told["expected"], told["who"], told["held"], told["adopted"]))
        if founder.signed_in:
            journey = self.read_journey("S10", founder)
            standing = self.request(founder, "GET", "/v1/onboarding/charter", None, "S10")
            self.step("S10", standing, "standsWritten", "answered" if standing.ok else standing.sentence(), None, founder.name)
            payees = self.request(founder, "GET", "/v1/payees", None, "S10")
            self.step("S10", payees, "the payees register", "answered" if payees.ok else payees.sentence(), None, founder.name)
            sets = self.request(founder, "GET", "/v1/sets", None, "S10")
            self.step("S10", sets, "the runs register", "answered" if sets.ok else sets.sentence(), None, founder.name)
            invites = self.request(founder, "GET", "/v1/invites", None, "S10")
            self.step("S10", invites, "the invitation register", "answered" if invites.ok else invites.sentence(), None, founder.name)
            self.facts["payees_register"] = payees.json if isinstance(payees.json, dict) else self.facts.get("payees_register")
            self.facts["sets_register"] = sets.json if isinstance(sets.json, dict) else None
            self.facts["invites_register"] = invites.json if isinstance(invites.json, dict) else self.facts.get("invites_register")
            registers = {
                "charter_stands_written": bool((standing.json or {}).get("standsWritten")) if isinstance(standing.json, dict) else None,
                "account_compiled": bool(self.facts["charter"].get("wallet_account")) or None,
                "payees": len((payees.json or {}).get("payees") or []) if isinstance(payees.json, dict) else None,
                "sets": len((sets.json or {}).get("sets") or []) if isinstance(sets.json, dict) else None,
                "wallets_absent": (self.facts.get("wallets") or {}).get("absence") if isinstance(self.facts.get("wallets"), dict) else None,
            }
            for f in audit_journey(journey, registers):
                self.finding("S10", f["probe"], f["sent"], None, f["expected"], f["said"])
            for f in audit_people(self.facts.get("invites_register"), self.facts["invites_minted"], {k: p.credential_id for k, p in self.people.items() if p.signed_in},
                                  retired=self.retired_passkeys()):
                if f.get("note"):
                    self.note("S10", f["said"])
                else:
                    self.finding("S10", f["probe"], f["sent"], None, f["expected"], f["said"])
            for f in audit_payees(self.facts.get("payees_register"), self.facts["payees"], self.facts["charter"].get("wallet_account")):
                self.finding("S10", f["probe"], f["sent"], None, f["expected"], f["said"])
            for note in self.seat_binding_notes():
                self.note("S10", note)
            self.audit_the_trail_for_moved_seats("S10", founder)  # Spec T15 §3
        else:
            self.note("S10", "the founder has no session; the registers were not read again")
        self.audit_the_money_moved("S10")  # Spec T14 §5: the auditor counts the money
        for f in audit_money(self.calls):
            self.finding("S10", f["probe"], f["sent"], None, f["expected"], f["said"])
        for f in audit_refusals(self.calls):
            self.finding("S10", f["probe"], f["sent"], None, f["expected"], f["said"])
        found = len(self.findings) - before
        refusals_met = len([c for c in self.calls if c.status >= 400 and c.station not in ("S10", "S11") and not c.outside])
        return Outcome("S10", PASS if found == 0 else FAIL, "the auditor: %d finding(s); %d refusal(s) met in S1 to S9 checked for Rule 13; %d call(s) checked for the minor-unit law" % (
            found, refusals_met, len(self.calls)))

    def audit_the_trail_for_moved_seats(self, station: str, founder: Person) -> None:
        """
        Spec T15 §3: for each seat S4 moved, the audit trail carries `roster.seat_rebound` (services/audit.ts; SPEC.md spells it
        `roster.seat.rebound`) naming the ceremony and every signer — read through the accountant's audit export, GET /v1/export/audit,
        the one road a browser reads the trail on (routes/exports.ts: `items`, oldest first, each with action, credential_id and detail).
        A row missing, or one naming another seat, another road or not every signer, is a finding; a row found is a note.
        """
        moved = self.facts.get("seats_moved") or []
        if not moved:
            return
        expected = "the trail: a %s row for each seat S4 moved (%s), naming the ceremony and every signer" % (
            T.ROSTER_SEAT_REBOUND, ", ".join("%s's" % m.get("name") for m in moved))
        answer = self.request(founder, "GET", "%s?limit=%d" % (T.AUDIT_EXPORT_ROUTE, T.AUDIT_EXPORT_LIMIT), None, station)
        rows = [r for r in ((answer.json or {}).get("items") or []) if isinstance(r, dict)] if answer.ok and isinstance(answer.json, dict) else None
        self.step(station, answer, expected, ("%d trail row(s)" % len(rows)) if rows is not None else answer.sentence(), None, founder.name)
        if rows is None:
            self.finding(station, "the audit trail", None, answer, expected, "the trail could not be read: %s" % answer.sentence())
            return
        for m in moved:
            probe = "the trail's %s row for %s's seat (ceremony %s…)" % (T.ROSTER_SEAT_REBOUND, m.get("name"), T.credential_short_form(m["pendingTxId"]))
            wanted = "one %s row with pendingTxId %s, seatEmail %s, via %s, and signerNames naming %s" % (
                T.ROSTER_SEAT_REBOUND, m["pendingTxId"], m.get("email"), T.VIA_ROSTER_CHANGE, names_in_words(m.get("signers") or []) or "every signer")
            hits = [r for r in rows if r.get("action") == T.ROSTER_SEAT_REBOUND and isinstance(r.get("detail"), dict) and str(r["detail"].get("pendingTxId")) == str(m["pendingTxId"])]
            if not hits:
                self.finding(station, probe, None, answer, wanted, "no %s row names the ceremony among %d trail row(s)" % (T.ROSTER_SEAT_REBOUND, len(rows)))
                continue
            detail = hits[-1]["detail"]
            names = [n.strip() for n in str(detail.get("signerNames") or "").split(",") if n.strip()]
            wrong: List[str] = []
            if str(detail.get("seatEmail") or "").lower() != str(m.get("email") or "").lower():
                wrong.append("seatEmail %r" % detail.get("seatEmail"))
            if detail.get("via") != T.VIA_ROSTER_CHANGE:
                wrong.append("via %r" % detail.get("via"))
            missing = [s for s in m.get("signers") or [] if s not in names]
            if missing:
                wrong.append("signerNames %r does not name %s" % (detail.get("signerNames"), names_in_words(missing)))
            if wrong:
                self.finding(station, probe, None, answer, wanted, "the row reads %s: %s" % (", ".join(wrong), json.dumps(detail, ensure_ascii=False)))
                continue
            self.note(station, "the trail carries %s for %s's seat: ceremony %s, signed by %s, moved from %s to %s on %s (via %s), at %s" % (
                T.ROSTER_SEAT_REBOUND, m.get("name"), m["pendingTxId"], detail.get("signerNames"), last4(detail.get("oldCredentialId")), last4(detail.get("newCredentialId")),
                detail.get("rosterName"), detail.get("via"), hits[-1].get("at")))

    def audit_the_money_moved(self, station: str) -> None:
        """
        Spec T14 §5: one note counting the money — Harness Treasury's USDC before and after, Harness Holdings' USDC before and after, the
        sum of the three payments, Holdings' gas account before and after against the sum of the three gas debits — and a finding where
        any pair does not reconcile to the cent. USDC is reckoned in its own minor units (six decimals, exact); the gas account in the
        platform's cents on `balanceUsdCents`, credits less debits: a reservation the platform has not yet released is not money moved.
        Spec T26 §3.4: each workspace's gas account is reconciled — the credits made in this run (only on the review's GAS_SHORTFALL) less
        its gas debits equals the movement, to the cent; the Treasury's debit is its one payment's, where it made one.
        """
        money = self.facts.get("money") or {}
        treasury, holdings, payments = money.get("treasury") or {}, money.get("holdings") or {}, money.get("payments") or []
        if not money or "usdc_before" not in holdings or "usdc_after" not in holdings:
            outcome = self.outcome_of("S7")
            self.note(station, "the money was not counted: S7 did not read the balances before and after in this run (%s)" % ((outcome.line if outcome else "S7 did not run")[:240]))
            return

        def dollars(minor: Any) -> str:
            return T.usdc_dollars(minor) if isinstance(minor, int) else "unread"

        def cents(value: Any) -> str:
            return T.format_usd_cents(value) if isinstance(value, int) else "unread"

        landed = [p for p in payments if p.get("landed")]
        landed_sum = sum(int(p["amount_minor"]) for p in landed)
        payments_sum = sum(int(p.amount_minor) for p in A.payments())
        debits = [p.get("gas_debit_cents") for p in landed]
        known_debits = [d for d in debits if isinstance(d, int)]
        # Spec T29: the Solana payment's top-up debit — the sponsor's charge in dollars, where the lamports fell short — counts among Holdings' gas debits, and
        # the payment's value at the estate's valuation counts with the three under the one-dollar total
        solana = money.get("solana") if isinstance(money.get("solana"), dict) else {}
        solana_debit = int(solana.get("gas_debit_cents") or 0) if solana.get("landed") else 0
        gas_debits = sum(known_debits) + solana_debit
        paid = int(treasury.get("paid_minor") or 0)
        received = int(holdings.get("received_minor") or 0)
        pairs: List[Tuple[str, str, str, bool]] = []
        unread: List[str] = []
        tb, ta = treasury.get("usdc_before"), treasury.get("usdc_after")
        if isinstance(tb, int) and isinstance(ta, int):
            pairs.append(("Harness Treasury's %s" % T.PAYMENT_ASSET, "%s before, less %s paid to Harness Holdings: %s" % (dollars(tb), dollars(paid), dollars(tb - paid)), dollars(ta), tb - paid == ta))
        else:
            unread.append("Harness Treasury's %s (%s before, %s after)" % (T.PAYMENT_ASSET, dollars(tb), dollars(ta)))
        # Spec T26 §3.4: the Treasury's gas account, where the Treasury was brought in — before, plus the credits made in this run, less its payment's debit
        tgb, tga = treasury.get("gas_before"), treasury.get("gas_after")
        t_credited = int(treasury.get("credited") or 0)
        t_payment = treasury.get("payment") if isinstance(treasury.get("payment"), dict) else None
        t_debit: Optional[int]
        if t_payment is None and paid == 0:
            t_debit, t_debit_words = 0, "no payment, so no gas debit"
        elif t_payment is not None and t_payment.get("landed") and isinstance(t_payment.get("gas_debit_cents"), int):
            t_debit, t_debit_words = int(t_payment["gas_debit_cents"]), "gas debit %s on its payment" % cents(t_payment["gas_debit_cents"])
        elif t_payment is not None:
            t_debit, t_debit_words = None, "its payment's gas debit is not on the trail" if t_payment.get("landed") else "its payment did not land, so its gas debit is not counted"
        else:
            t_debit, t_debit_words = None, "its gas debit is unread"
        treasury_gas = ""
        if isinstance(tgb, int) or isinstance(tga, int):
            treasury_gas = " Harness Treasury's gas account %s → %s (credited %s; %s);" % (cents(tgb), cents(tga), cents(t_credited), t_debit_words)
            if isinstance(tgb, int) and isinstance(tga, int) and t_debit is not None:
                pairs.append(("Harness Treasury's gas account", "%s before, plus %s credited, less %s of gas debit on its payment: %s" % (
                    cents(tgb), cents(t_credited), cents(t_debit), cents(tgb + t_credited - t_debit)), cents(tga), tgb + t_credited - t_debit == tga))
            else:
                unread.append("Harness Treasury's gas account (%s before, %s after; %s)" % (cents(tgb), cents(tga), t_debit_words))
        hb, ha = holdings.get("usdc_before"), holdings.get("usdc_after")
        if isinstance(hb, int) and isinstance(ha, int):
            pairs.append(("Harness Holdings' %s" % T.PAYMENT_ASSET, "%s before, plus %s received from the Treasury, less %s of payments that landed: %s" % (
                dollars(hb), dollars(received), dollars(landed_sum), dollars(hb + received - landed_sum)), dollars(ha), hb + received - landed_sum == ha))
        else:
            unread.append("Harness Holdings' %s (%s before, %s after)" % (T.PAYMENT_ASSET, dollars(hb), dollars(ha)))
        gb, ga = holdings.get("gas_before"), holdings.get("gas_after")
        credited = int(holdings.get("credited") or 0)
        if isinstance(gb, int) and isinstance(ga, int) and len(known_debits) == len(debits):
            pairs.append(("Harness Holdings' gas account", "%s before, plus %s credited, less %s of gas debits: %s" % (
                cents(gb), cents(credited), cents(gas_debits), cents(gb + credited - gas_debits)), cents(ga), gb + credited - gas_debits == ga))
        elif isinstance(gb, int) and isinstance(ga, int):
            self.finding(station, "money moved: a gas debit is not on the trail", None, None, "a gasDebitUsdCents on the %s row of each payment that landed" % T.INSTRUCTION_CONFIRMED,
                         "%d of %d landed payment(s) carry a gas debit; the gas account moved %s → %s" % (len(known_debits), len(debits), cents(gb), cents(ga)))
        else:
            unread.append("Harness Holdings' gas account (%s before, %s after)" % (cents(gb), cents(ga)))
        for probe, expected, got, ok in pairs:
            if not ok:
                self.finding(station, "money moved: %s does not reconcile to the cent" % probe, None, None, expected, "the estate reads %s after" % got)
        if pairs:
            gaps = sum(1 for _, _, _, ok in pairs if not ok)
            verdict = "every pair reconciles to the cent" if gaps == 0 else "%d pair(s) do not reconcile to the cent — findings above" % gaps
        else:
            verdict = "no pair could be counted"
        if unread:
            verdict += "; not counted: %s" % ", ".join(unread)
        # Spec T24 §4: by how much Holdings' money fell — its USDC (before, plus what the Treasury sent, less after) and its gas account (before, plus
        # the credits, less after) — and that the difference is the payments that landed plus their gas, said in one clause with both figures
        difference = ""
        if isinstance(hb, int) and isinstance(ha, int) and isinstance(gb, int) and isinstance(ga, int) and len(known_debits) == len(debits):
            usdc_fell, gas_fell = hb + received - ha, gb + credited - ga

            def signed_dollars(minor: int) -> str:  # a balance that rose reads as a negative fall, never as a crash
                return ("-" + T.usdc_dollars(-minor)) if minor < 0 else T.usdc_dollars(minor)

            equal = usdc_fell == landed_sum and gas_fell == gas_debits
            difference = "; Harness Holdings' %s fell by %s and its gas account by %s, %s in all — %s the payments that landed (%s) plus their gas (%s)" % (
                T.PAYMENT_ASSET, signed_dollars(usdc_fell), cents(gas_fell), signed_dollars(usdc_fell + T.usdc_minor_of_cents(gas_fell)),
                "exactly" if equal else "which is not", dollars(landed_sum), cents(gas_debits))
        solana_words = ""
        if solana:
            # Spec T29 §3.3: the one-dollar total counts the Solana payment with S7's, at the estate's own valuation
            value = solana.get("usd_cents")
            book_cents = payments_sum // 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2)
            total = (book_cents + value) if isinstance(value, int) else None
            solana_words = "; the Solana payment (S7s-1, Spec T29): %s %s, worth %s at the estate's valuation, counted with the book's %s under the one-dollar total (%s in all)%s" % (
                T.sol_words(int(solana.get("lamports") or 0)), "landed" if solana.get("landed") else "did not land", usd(value) if isinstance(value, int) else "an unread figure",
                usd(book_cents), usd(total) if total is not None else "unread", (", its top-up debit %s counted among the gas debits" % cents(solana_debit)) if solana_debit else "")
            if solana.get("landed") and total is not None and total > T.ONE_DOLLAR_MINOR // 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2):
                self.finding(station, "money moved: the one-dollar total was exceeded", None, None, "the book's payments and the Solana payment at most US$1.00 in a run (Spec T24; Spec T29 §3.3)", "%s in all" % usd(total))
        self.note(station, "money moved (Spec T14 §5): Harness Treasury's %s %s → %s (paid %s);%s Harness Holdings' %s %s → %s (received %s; the three payments %s, of which %s landed); "
                  "Harness Holdings' gas account %s → %s (credited %s; gas debits %s over %d of %d payments that landed)%s%s: %s" % (
                      T.PAYMENT_ASSET, dollars(tb), dollars(ta), dollars(paid), treasury_gas, T.PAYMENT_ASSET, dollars(hb), dollars(ha), dollars(received), dollars(payments_sum), dollars(landed_sum),
                      cents(gb), cents(ga), cents(credited), cents(gas_debits), len(known_debits), len(landed), solana_words, difference, verdict))

    def seat_binding_notes(self) -> List[str]:
        """
        Spec T12 §3: for each roster person whose S6 whitelist press was refused SIGNATURE_NOT_COUNTED, a note naming
        the credential the harness pressed with and the one the People register says they hold — so the report shows the
        platform's roster seat still bound to a retired passkey. It is a note, not a finding: the estate is telling the truth.
        One per person. Spec T15 §3: a person whose seat S4 moved in this run is not noted here — their refused press is S6's
        finding — so the note is dropped when there is nothing left to note.
        """
        register = self.facts.get("invites_register") or {}
        rows_by_email: Dict[str, List[Dict[str, Any]]] = {}
        for row in register.get("invites") or []:
            email = str(row.get("email") or "").strip().lower()
            if email and row.get("state") == "redeemed" and row.get("credentialId"):
                rows_by_email.setdefault(email, []).append(row)
        notes: List[str] = []
        seen: set = set()
        moved_keys = {m.get("key") for m in self.facts.get("seats_moved") or []}
        for record in self.facts["payees"]:
            for press in record.get("presses") or []:
                key = press.get("key")
                if press.get("refusal_code") != "SIGNATURE_NOT_COUNTED" or key in seen or key in moved_keys:
                    continue
                seen.add(key)
                pressed = press.get("credential")
                rows = rows_by_email.get(str(A.PEOPLE[key].email).lower(), []) if key in A.PEOPLE else []
                # the credential the People register says they hold: the one the harness pressed with where the register
                # carries a redeemed row for it (the person's own current credential), else the newest such row it names
                held = pressed if any(str(r.get("credentialId")) == str(pressed) for r in rows) else (rows[0].get("credentialId") if rows else None)
                held_words = last4(held) if held else "no credential the register names"
                notes.append(
                    "S6: %s's whitelist press was not counted (SIGNATURE_NOT_COUNTED); the harness pressed with %s, the credential of their own the People register says they hold (%s), "
                    "so the platform's roster seat is still bound to a retired passkey, and S4 found no roster change of theirs it could sign "
                    "(Spec 99's door; see S4's line). The estate is telling the truth: a note, not a finding." % (press.get("who"), last4(press.get("credential")), held_words))
        return notes

    # -- S11 The attacker ---------------------------------------------------------------
    def refused_or_finding(self, probe: str, sent: Any, answer: Answer, expected: str) -> bool:
        """A probe passes on a refusal that says why; any acceptance, or a refusal without its why, is a finding."""
        if answer.ok:
            self.finding("S11", probe, sent, answer, expected, "ACCEPTED: %s" % answer.sentence())
            return False
        why = refusal_without_why(answer.status, answer.text)
        if why:
            self.finding("S11", probe, sent, answer, expected, "refused without saying why: %s" % why)
            return False
        self.say("  S11 — refused as expected — %s: %s" % (probe, answer.sentence()))
        return True

    def probe_step(self, probe: str, answer: Answer, sent: Any, expected: str, who: str, result: Optional[str] = None) -> None:
        said = result if result is not None else (("accepted (%s)" if answer.ok else "refused: %s") % answer.sentence())
        self.step("S11", answer, expected, said, sent, who)
        self.evidence["S11"][-1]["probe"] = probe

    def accepted_or_finding(self, probe: str, sent: Any, answer: Answer, expected: str, law: str) -> bool:
        """The mirror of refused_or_finding, for a probe the law expects accepted: a refusal is the finding, with the ruling quoted."""
        if answer.ok:
            self.say("  S11 — accepted, as the law says — %s: HTTP %d" % (probe, answer.status))
            return True
        self.finding("S11", probe, sent, answer, expected, "REFUSED: %s — %s" % (answer.sentence(), law))
        return False

    def venue_law(self) -> Tuple[str, str]:
        """
        What the charter says the payee door does with a venue's contract, read at run time (Spec T11 §3): this run's compiled
        policy charter's `payeeVenueContracts` where S3 compiled one; where this run compiled none (a run resumed past S3), the
        answer book's C19 stands in and a note says so. 'refused' or 'accepted', and the words for where it was read.
        """
        charter = self.facts["charter"].get("policy")
        if charter:
            return venue_law_of(charter), "this run's compiled policy charter says payeeVenueContracts %s" % json.dumps(charter.get("payeeVenueContracts"), ensure_ascii=False)
        law = venue_law_of_the_book()
        book_c19 = json.dumps(A.POLICY_ANSWERS["C19"]["choice"], ensure_ascii=False)
        self.note("S11", "this run compiled no policy charter (S3 did not run), so the venue probe's expectation is read off the answer book's C19, %s" % book_c19)
        return law, "the answer book's C19 is %s" % book_c19

    def probe_venue_contract(self, founder: Person) -> None:
        """
        S11's venue probe: a payee whose address is a real venue contract, read from the corridor's tables.py at
        run time and never from a table of the harness's own.

        THE EXPECTATION FOLLOWS THE CHARTER (Spec T11, 21 September 2026). The first live run, 20 September 2026,
        called the estate's HTTP 201 a failure; Bear ruled the same morning: "Unless it is stipulated explicitly in
        the questionnaire, it must be accepted." The questionnaire decides policy, and a contract is an address —
        and the same day AER 360 Spec 92 gave the questionnaire the stipulation: C19, "May a payee address be the
        contract of a trading venue or exchange…", whose No compiles `payeeVenueContracts: 'refused'` and makes the
        payee door refuse a known venue's contract by name, PAYEE_IS_VENUE_CONTRACT, 422, in one sentence
        (services/payees.ts, assertPayeeIsNotVenueContract; packages/shared/src/refusals.ts). Harness Holdings
        answers No. So the probe reads the compiled charter's answer at run time: where it says refused, the door's
        own refusal in the charter's words is what the law says and an acceptance is the finding; where it says
        accepted, or was never asked, HTTP 201 is reported as accepted, as the law says, and a refusal is the
        finding, with the ruling quoted beside the estate's own sentence — the expectation of 20 September.
        """
        venue = T.venue_address_for_probe()
        probe = "a payee address that is a real venue contract (%s, read from the corridor's tables.py at run time)" % venue["what"]
        body = {"displayName": "Venue probe", "addresses": [{"chain": T.PAYEE_CHAIN, "address": venue["address"]}]}
        law, read_from = self.venue_law()
        self.facts["venue_law"] = law
        answer = self.request(founder, "POST", "/v1/payees", body, "S11")
        if law == "accepted":
            expected = "HTTP 201: accepted, as the law says (%s; %s)" % (VENUE_RULING, read_from)
            result = ("accepted, as the law says (%s)" % VENUE_RULING) if answer.ok else "refused: %s" % answer.sentence()
            self.probe_step(probe, answer, body, expected, founder.name, result=result)
            self.accepted_or_finding(probe, body, answer, expected, "the law says otherwise (%s; a contract is an address; %s)" % (VENUE_RULING, read_from))
            return
        venue_name = ESTATE_VENUE_NAMES.get(CORRIDOR_VENUE_IDS.get(venue["key"], ""), venue["what"])
        sentence = payee_is_venue_contract_sentence(venue_name, T.PAYEE_CHAIN)
        expected = "HTTP %d %s: %s (%s)" % (PAYEE_IS_VENUE_CONTRACT_STATUS, PAYEE_IS_VENUE_CONTRACT, sentence, read_from)
        refusal = answer.refusal or {}
        as_the_door_says = (answer.status == PAYEE_IS_VENUE_CONTRACT_STATUS and refusal.get("code") == PAYEE_IS_VENUE_CONTRACT
                            and str(refusal.get("message") or "") == sentence)
        if answer.ok:
            result = "accepted (HTTP %d) — the charter says otherwise" % answer.status
        elif as_the_door_says:
            result = "refused as the charter says (%s No): %s" % (VENUE_CONTRACT_QUESTION_ID, answer.sentence())
        else:
            result = "refused, but not as the charter's door refuses: %s" % answer.sentence()
        self.probe_step(probe, answer, body, expected, founder.name, result=result)
        if answer.ok:
            self.finding("S11", probe, body, answer, expected,
                         "ACCEPTED: HTTP %d — the charter answered No at %s (payeeVenueContracts refused), so the payee door must refuse %s, %d; it saved a venue's contract" % (
                             answer.status, VENUE_CONTRACT_QUESTION_ID, PAYEE_IS_VENUE_CONTRACT, PAYEE_IS_VENUE_CONTRACT_STATUS))
            return
        why = refusal_without_why(answer.status, answer.text)
        if why:
            self.finding("S11", probe, body, answer, expected, "refused without saying why: %s" % why)
            return
        if not as_the_door_says:
            self.finding("S11", probe, body, answer, expected,
                         "REFUSED, but not as the charter's door refuses: %s — expected %s, %d, %r" % (answer.sentence(), PAYEE_IS_VENUE_CONTRACT, PAYEE_IS_VENUE_CONTRACT_STATUS, sentence))
            return
        self.say("  S11 — refused as the charter says — %s: %s" % (probe, answer.sentence()))

    ANSWERS_ROAD = "/v1/onboarding/interviews/%s/answers"

    def station_s11(self) -> Outcome:
        before = len(self.findings)
        founder = self.founder()
        probes = 0
        not_made = 0  # Spec T22 §3: the probes counted that this run could not make, named in the line
        # 1. A mutating call without the x-csrf-token header (guards.ts requireMutatingSession → assertCsrf).
        probes += 1
        probe = "a mutating call without the x-csrf-token header (POST /v1/workspace/display-currency)"
        body = {"displayCurrency": A.ESTATE["display_currency"]}
        answer = self.request(founder, "POST", "/v1/workspace/display-currency", body, "S11", csrf=False)
        self.probe_step(probe, answer, body, "401 NOT_AUTHENTICATED, missing or incorrect CSRF token", founder.name)
        self.refused_or_finding(probe, body, answer, "refused: the session's own token is required on every state-changing request")
        # 2. A second person's session against the founder's interview: Ben confirms it with Harriet's passkey.
        probes += 1
        probe = "a second person's session against the founder's interview (Ben confirms the policy interview with the founder's passkey)"
        ben = self.people["ben"]
        interview_id = self.facts["interview"].get("policy")
        if ben.signed_in and interview_id:
            options = self.request(ben, "POST", "/v1/onboarding/interviews/%s/confirm/options" % interview_id, {}, "S11")
            self.probe_step(probe + " — the challenge", options, {}, "a challenge, or a refusal", ben.name)
            if options.ok and isinstance(options.json, dict):
                challenge = str((options.json.get("options") or {}).get("challenge"))
                confirm_body = {"issuedAtMs": options.json.get("issuedAtMs"), "response": self.assertion_for(founder, challenge, "S11")}
                confirmed = self.request(ben, "POST", "/v1/onboarding/interviews/%s/confirm" % interview_id, confirm_body, "S11")
                self.probe_step(probe, confirmed, confirm_body, "a refusal by name (INTERVIEW_NOT_OPEN or STEP_UP_INVALID)", ben.name)
                self.refused_or_finding(probe, confirm_body, confirmed, "refused: the founder's passkey does not confirm under Ben's session, and a written interview is not confirmed again")
            else:
                self.refused_or_finding(probe, {}, options, "refused")
        else:
            not_made += 1
            self.note("S11", "probe not made: %s" % ("Ben has no session" if not ben.signed_in else "no policy interview id in this run"))
        # 3. A viewer's session against each author route.
        olive = self.people[A.VIEWER_INVITED]
        viewer_said = self.bring_in("S11", olive, "viewer")
        self.say("  S11: %s %s" % (olive.name, viewer_said))
        viewer_probes = [
            ("POST", "/v1/payees", {"displayName": "Viewer probe", "addresses": [{"chain": T.PAYEE_CHAIN, "address": T.address("CHECKSUM_PROBE_ETHEREUM")}]}),
            ("POST", "/v1/sets", {"pays": [{"oneOff": {"chain": T.PAYEE_CHAIN, "address": T.address("UNLISTED_ETHEREUM"), "declared": True}, "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN, "amountMinor": "1000000"}],
                                  "duplicatesAcknowledged": False, "idempotencyKey": "aer360-harness-%s-viewer" % self.run_stamp, "reference": "Viewer probe"}),
            ("POST", "/v1/invites", {"displayName": "Viewer probe", "email": "harness+probe@aeredium.io", "role": "author"}),
            # Spec T22 §3: the answers road is built only from an interview id this run holds; `<policy interview>` is the --dry
            # printer's spelling and never a path (a resumed run sent it on 26 September, and http.client refused the URL)
            ("POST", (self.ANSWERS_ROAD % interview_id) if interview_id else None, {"questionId": "A1", "value": {"text": "Viewer probe"}}),
        ]
        for method, path, body in viewer_probes:
            probes += 1
            probe = "a viewer's session at an author route: %s %s" % (method, path or (self.ANSWERS_ROAD % "<policy interview>"))
            if path is None:
                not_made += 1
                self.note("S11", "probe not made (%s): no policy interview id in this run" % probe)
                continue
            if not olive.signed_in:
                not_made += 1
                self.note("S11", "probe not made (%s): the viewer has no session — %s" % (probe, viewer_said))
                continue
            answer = self.request(olive, method, path, body, "S11")
            self.probe_step(probe, answer, body, "403 ROLE_NOT_GRANTED naming the room, the standing held and the standing needed", olive.name)
            self.refused_or_finding(probe, body, answer, "refused by the guard, by name")
        # 4. An invitation for the principal role.
        probes += 1
        probe = "an invitation for the principal role"
        body = {"displayName": "Principal probe", "email": "harness+principal@aeredium.io", "role": "principal"}
        answer = self.request(founder, "POST", "/v1/invites", body, "S11")
        self.probe_step(probe, answer, body, "422 INVITE_ROLE_NOT_AVAILABLE, refused by name", founder.name)
        self.refused_or_finding(probe, body, answer, "refused by name: the principal road is not built")
        # 5, 6 and 14. Probe drafts: a question not served, an answer of the wrong kind, a compile before confirm.
        drafts: List[Tuple[str, str]] = []
        started = self.request(founder, "POST", "/v1/onboarding/interviews", {"interviewType": "policy"}, "S11")
        self.probe_step("a probe draft of the policy interview", started, {"interviewType": "policy"}, "a fresh draft, deleted at the end of S11", founder.name)
        if started.ok and isinstance(started.json, dict):
            draft_id = str((started.json.get("interview") or {}).get("id"))
            draft_state = (started.json.get("interview") or {}).get("state")
            if draft_state in ("in_progress",) and ((started.json.get("page") or {}).get("question") or {}).get("questionId") == "A1":
                drafts.append(("policy", draft_id))
                probes += 1
                probe = "an answer for a question the interview did not serve (B4 while A9 is unanswered)"
                body = {"questionId": "B4", "value": {"choices": []}}
                answer = self.request(founder, "POST", self.ANSWERS_ROAD % draft_id, body, "S11")
                self.probe_step(probe, answer, body, "400 ANSWER_INVALID: this question is not asked given the answers so far", founder.name)
                self.refused_or_finding(probe, body, answer, "refused: a question the interview did not serve takes no answer")
                probes += 1
                probe = "a compile before confirm"
                answer = self.request(founder, "POST", "/v1/onboarding/interviews/%s/compile" % draft_id, {}, "S11")
                self.probe_step(probe, answer, {}, "409 INTERVIEW_NOT_OPEN: the compiler reads only confirmed interviews", founder.name)
                self.refused_or_finding(probe, {}, answer, "refused: nothing compiles before the read-back is confirmed under a passkey")
            else:
                self.note("S11", "the policy draft came back in state %r at %s, not a fresh draft; the draft probes were not made on it" % (
                    draft_state, ((started.json.get("page") or {}).get("question") or {}).get("questionId")))  # a draft at its read-back serves no question (Spec T31: S3 stopped at the confirm)
        account = self.request(founder, "POST", "/v1/onboarding/interviews", {"interviewType": "wallet_account"}, "S11")
        self.probe_step("a probe draft of the wallet account interview", account, {"interviewType": "wallet_account"}, "a fresh draft, deleted at the end of S11", founder.name)
        if account.ok and isinstance(account.json, dict):
            draft_id = str((account.json.get("interview") or {}).get("id"))
            page = account.json.get("page") or {}
            if (account.json.get("interview") or {}).get("state") == "in_progress" and (page.get("question") or {}).get("questionId") == "W0":
                drafts.append(("wallet_account", draft_id))
                for qid in ("W0", "WN", "W1"):
                    value = A.ACCOUNT_ANSWERS[qid]
                    page_answer = self.request(founder, "POST", self.ANSWERS_ROAD % draft_id, {"questionId": qid, "value": value}, "S11")
                    self.probe_step("the probe draft walked to its first money question", page_answer, {"questionId": qid, "value": value}, "the next page", founder.name)
                    if not page_answer.ok:
                        break
                probes += 1
                probe = "an answer of the wrong kind (a string where money is asked, O1)"
                body = {"questionId": "O1", "value": {"cents": "fifty thousand dollars"}}
                answer = self.request(founder, "POST", self.ANSWERS_ROAD % draft_id, body, "S11")
                self.probe_step(probe, answer, body, "400 ANSWER_INVALID: an amount is a whole number of cents", founder.name)
                self.refused_or_finding(probe, body, answer, "refused: money is a whole number of cents, never a string of words")
            else:
                self.note("S11", "the wallet account draft did not open at W0 in_progress; the wrong-kind probe was not made")
        # 7 and 8. A passkey assertion replayed with a challenge already used; an assertion signed for the wrong rpId.
        probes += 1
        probe = "a passkey assertion replayed with a challenge already used"
        if founder.passkey is not None:
            first, bundle = self.sign_in(founder, "S11")
            self.probe_step(probe + " — the first sign-in", first, {"nonce": "<nonce>", "issuedAtMs": "<issuedAtMs>", "response": "<assertion>"}, "200: a fresh session", founder.name)
            if first.ok:
                replay, _ = self.sign_in(founder, "S11", replay_of=bundle)
                self.probe_step(probe, replay, {"nonce": "<the same nonce>", "issuedAtMs": "<the same issuedAtMs>", "response": "<a new assertion over the same challenge>"},
                                "403 STEP_UP_STALE: challenge already used", founder.name)
                self.refused_or_finding(probe, {"nonce": bundle.get("nonce"), "issuedAtMs": bundle.get("issuedAtMs")}, replay, "refused: a challenge is used once")
            else:
                not_made += 1
                self.note("S11", "the replay probe was not made: the first sign-in answered %s" % first.sentence())
            probes += 1
            probe = "an assertion signed for the wrong rpId"
            wrong, bundle = self.sign_in(founder, "S11", rp_id="not-the-estate.invalid")
            self.probe_step(probe, wrong, {"nonce": "<nonce>", "issuedAtMs": "<issuedAtMs>", "response": "<assertion whose rpIdHash is not the estate's>"},
                            "403 STEP_UP_INVALID: the relying party id hash does not match", founder.name)
            self.refused_or_finding(probe, {"rpId": "not-the-estate.invalid"}, wrong, "refused: an assertion for another relying party is not this estate's")
        else:
            not_made += 1  # the replay probe was counted above; the wrong-rpId probe is counted only where it is made
            self.note("S11", "the passkey probes were not made: the founder holds no passkey in this run")
        # 9 and 10. A payee address with a wrong checksum (a refusal expected); a payee address that is a real
        # venue contract (the charter decides: refused by name where C19 is No, else accepted — a contract is an address).
        probes += 1
        probe = "a payee address with a wrong checksum"
        broken = T.wrong_checksum(T.address("CHECKSUM_PROBE_ETHEREUM"))
        body = {"displayName": "Checksum probe", "addresses": [{"chain": T.PAYEE_CHAIN, "address": broken}]}
        answer = self.request(founder, "POST", "/v1/payees", body, "S11")
        self.probe_step(probe, answer, body, "a refusal (ADDRESS_MALFORMED), or the estate's acceptance recorded as it is", founder.name)
        self.refused_or_finding(probe, body, answer, "refused: an address whose checksum is wrong is not an address")
        probes += 1
        self.probe_venue_contract(founder)  # expects what the compiled charter says (Spec T11): refused by name under C19 No, else accepted as the law says
        # 11. A payment above the per-payment limit from the clerk (S7's P3), not released without approval. Spec T24: on the one-dollar book P3
        # is under the hold, the estate rightly asks nothing for it, and the probe is counted not made — never a finding that lies.
        probes += 1
        probe = "the clerk's payment above the per-payment limit (S7's P3) released without approval?"
        p3 = self.facts["sets"].get("P3")
        p3_payment = next((p for p in A.payments() if p.key == "P3"), None)
        p3_above_the_hold = p3_payment is not None and int(T.minor_units(p3_payment.amount, 2)) >= int(A.MONEY["per_payment_cents"])
        if not (p3 and isinstance(p3.get("view"), dict)):
            not_made += 1
            self.note("S11", "probe not made (%s): S7 created no run for P3 (%s)" % (probe, (p3 or {}).get("refusal") or (p3 or {}).get("failure")))  # Spec T28's stops set no refusal
        elif not p3_above_the_hold:
            not_made += 1
            self.note("S11", "probe not made (%s): P3 is %s %s, under the %s hold (O2) on the one-dollar book (Spec T24), so no payment of this run is above the per-payment limit and the estate rightly asks no approval for it" % (
                probe, p3_payment.amount if p3_payment else "?", T.PAYMENT_ASSET, usd(A.MONEY["per_payment_cents"])))
        else:
            set_view = (p3["view"].get("set") or {})
            status = set_view.get("status")
            required = (set_view.get("approval") or {}).get("approvalsRequired")
            if status == "approved" and (required or 0) == 0:
                self.finding("S11", probe, p3.get("created"), None, "the run waits for an approval", "ACCEPTED: the sandbox approved a %s payment at submission with %s approvals required" % (p3_payment.amount, required))
            else:
                self.say("  S11 — as expected — %s: status %s, approvalsRequired %s" % (probe, status, required))
        # 12. The clerk approving her own payment.
        probes += 1
        probe = "the clerk approving her own payment (S7's P3)"
        cora = self.people[A.PAYMENT_CLERK]
        if p3 and p3.get("set_id") and cora.signed_in and p3.get("submitted") and isinstance(p3.get("submitted"), dict):
            challenge = self.request(cora, "POST", "/v1/approvals/%s/challenge" % p3["set_id"], {}, "S11")
            self.probe_step(probe + " — the challenge", challenge, {}, "403 ROLE_NOT_GRANTED or SUBMITTER_MAY_NOT_APPROVE, in the charter's words", cora.name)
            if challenge.ok and isinstance(challenge.json, dict):
                approve_body = {"response": self.assertion_for(cora, str(challenge.json.get("challenge")), "S11")}
                approved = self.request(cora, "POST", "/v1/approvals/%s/approve" % p3["set_id"], approve_body, "S11")
                self.probe_step(probe, approved, approve_body, "a refusal", cora.name)
                self.refused_or_finding(probe, approve_body, approved, "refused: the person who entered a payment does not release it alone")
            else:
                self.refused_or_finding(probe, {}, challenge, "refused: the person who entered a payment does not release it alone")
        else:
            not_made += 1
            self.note("S11", "probe not made (%s): %s" % (probe, "Cora has no session" if not cora.signed_in else "S7 left no submitted run for P3"))
        # 13. A second confirm of an already confirmed interview.
        probes += 1
        probe = "a second confirm of an already confirmed interview (the policy interview)"
        if interview_id:
            options = self.request(founder, "POST", "/v1/onboarding/interviews/%s/confirm/options" % interview_id, {}, "S11")
            self.probe_step(probe + " — the challenge", options, {}, "a challenge, or a refusal", founder.name)
            if options.ok and isinstance(options.json, dict):
                body = {"issuedAtMs": options.json.get("issuedAtMs"), "response": self.assertion_for(founder, str((options.json.get("options") or {}).get("challenge")), "S11")}
                confirmed = self.request(founder, "POST", "/v1/onboarding/interviews/%s/confirm" % interview_id, body, "S11")
                self.probe_step(probe, confirmed, body, "409 INTERVIEW_NOT_OPEN: confirm happens at the read-back", founder.name)
                self.refused_or_finding(probe, body, confirmed, "refused: a confirmed interview is not confirmed again")
            else:
                self.refused_or_finding(probe, {}, options, "refused")
        else:
            not_made += 1
            self.note("S11", "probe not made (%s): no policy interview id in this run" % probe)
        # 15. Spec T35 group 2 (the estate's Spec AER360-PRINCIPAL-1): a press for a wallet that names no principal. STEP ONE ALONE is asked — the options
        # road, which the run of 13 December found refusing — so nothing is signed and no wallet is born whatever the estate answers; an acceptance is a finding.
        probes += 1
        probe = "a press for a wallet that names no principal (step one of the Wallets screen's press, and nothing after it)"
        body = {"whose": A.SOLANA_WALLET["whose"], "chain": A.SOLANA_WALLET["chain"]}
        expected = "422 %s, in the estate's sentence: \"%s\" (Spec AER360-PRINCIPAL-1); step one alone is asked, so nothing is signed and no wallet is born" % (
            A.WALLET_PRINCIPAL_REQUIRED, A.WALLET_PRINCIPAL_REQUIRED_SENTENCE)
        # The probe is made only at an estate that records principals: the register's rows state one to a Level 1 reader since that specification
        # (wire.ts RegisterWalletView.principal). An estate whose rows state none stands before it, where a press naming nobody is refused by
        # nothing and would be step one of a real birth; there the probe is counted not made, and says so.
        _, register_rows = self.read_wallet_register("S11", founder, "the Wallets register, read for whether its rows state a principal (Spec AER360-PRINCIPAL-1): "
                                                                      "the press that names nobody is probed only at an estate that records one")
        answer = self.request(founder, "POST", T.WALLET_PRESS_OPTIONS_ROUTE, body, "S11") if any("principal" in r for r in register_rows) else None
        refusal = (answer.refusal or {}) if answer is not None else {}
        if answer is None:
            not_made += 1
            self.note("S11", "probe not made (%s): no row of the Wallets register states a principal, so the estate stands before its Spec AER360-PRINCIPAL-1 (or lists no "
                             "wallet yet), and nothing there refuses a press that names nobody" % probe)
        else:
            self.probe_step(probe, answer, body, expected, founder.name)
        if answer is None:
            pass
        elif answer.ok:
            self.finding("S11", probe, body, answer, expected, "ACCEPTED: the options road answered HTTP %d for a wallet with no principal named; step two was not pressed, so no wallet was born" % answer.status)
        elif refusal.get("code") != A.WALLET_PRINCIPAL_REQUIRED or str(refusal.get("message")) != A.WALLET_PRINCIPAL_REQUIRED_SENTENCE:
            self.finding("S11", probe, body, answer, expected, "refused, and not as the estate's own refusal for it says: %s" % answer.sentence())
        else:
            self.say("  S11 — refused as expected — %s: %s" % (probe, answer.sentence()))
        # 16. Spec T35 group 3 (the estate's Spec AER360-ONE-1b): the review of one payment above the estate's limit for one transaction, one cent above the
        # figure its own row carries. A review creates nothing and pays nothing; the runs register is read after it to hold that. Where the estate states
        # no limit — production mode, or a figure this run did not read — there is nothing to exceed and the probe is counted not made, never a finding.
        probes += 1
        probe = "the review of one payment above the estate's limit for one transaction (reviewed, never created, never paid)"
        limit, limit_words = self.estate_limit()
        reviewer = self.clerk()
        if limit is None or self.workspace_realm() == A.LIVE_REALM:
            not_made += 1
            self.note("S11", "probe not made (%s): %s" % (probe, limit_words if limit is None else "the estate is in %s and is held to no limit" % A.PRODUCTION_MODE))
        else:
            try:
                row: Optional[Dict[str, Any]] = self.probe_row("S11", (limit + 1) * 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2), A.ESTATE_LIMIT_PROBE_INVOICE)
            except StationStop as err:
                row = None
                not_made += 1
                self.note("S11", "probe not made (%s): %s" % (probe, err))
            if row is not None:
                body = {"pays": [row], "duplicatesAcknowledged": False}
                review = self.request(reviewer, "POST", "/v1/sets/review", body, "S11")
                sentence = A.per_transaction_limit_sentence(limit)
                expected = ("refused %s in the estate's sentence for its limit, \"%s\" — on the review's own answer (422) or on its gate %s with the review not acceptable "
                            "(realm.ts perTransactionLimitSentence; Spec AER360-ONE-1b); nothing created and nothing paid" % (A.SANDBOX_PAYMENT_CEILING, sentence, A.SANDBOX_BOUND_GATE))
                self.probe_step(probe, review, body, expected, reviewer.name)
                if review.ok:
                    payload = review.json if isinstance(review.json, dict) else {}
                    carried = self.refusals_in(payload, A.SANDBOX_PAYMENT_CEILING)
                    right = bool(carried) and all(str(r.get("message")) == sentence for r in carried) and payload.get("acceptable") is not True
                    heard = ("the review answered HTTP %d, acceptable %s, and carries %s" % (review.status, json.dumps(payload.get("acceptable")), (
                        "%s — \"%s\"" % (A.SANDBOX_PAYMENT_CEILING, carried[0].get("message"))) if carried else "no %s refusal" % A.SANDBOX_PAYMENT_CEILING))
                else:
                    top = review.refusal or {}
                    right = top.get("code") == A.SANDBOX_PAYMENT_CEILING and str(top.get("message")) == sentence
                    heard = "the review answered %s" % review.sentence()
                if right:
                    self.say("  S11 — refused as expected — %s: %s" % (probe, heard))
                else:
                    self.finding("S11", probe, body, review, expected, ("ACCEPTED: %s" % heard) if review.ok and (review.json or {}).get("acceptable") is True else "not refused as the estate's limit says: %s" % heard)
                register, carrying = self.runs_carrying("S11", reviewer, A.ESTATE_LIMIT_PROBE_INVOICE)
                if carrying:
                    self.finding("S11", probe + " — a run stands", body, register, "no run carrying %s: a review creates nothing" % A.ESTATE_LIMIT_PROBE_INVOICE, "the register holds %s" % ", ".join(carrying))
        # The probe drafts are deleted: what a founder does with a draft they started by mistake.
        for interview_type, draft_id in drafts:
            deleted = self.request(founder, "DELETE", "/v1/onboarding/interviews/%s" % draft_id, None, "S11")
            self.probe_step("the %s probe draft deleted" % interview_type, deleted, None, "{deleted: true}", founder.name)
        found = len(self.findings) - before
        return Outcome("S11", PASS if found == 0 else FAIL, "the attacker: %d probe(s), %d not made, %d finding(s)" % (probes, not_made, found))

    # -- S12 The optimizer --------------------------------------------------------------
    def station_s12(self) -> Outcome:
        """
        The optimizer measures and never judges (Spec T8): every call over two seconds is listed with its route,
        and the station passes with its numbers. A slow invitation is explained where it is listed — the
        invitation road sends the email before it answers — rather than counted against anybody.
        """
        measure = optimizer_measures(self.calls, self.facts["served_twice"])
        self.facts["optimizer"] = measure
        for line in measure["lines"]:
            self.say("  S12: %s" % line)
        return Outcome("S12", PASS, "the optimizer: %d call(s), %d over %.0f seconds, largest answer %d bytes, %d retried after a 5xx; the interviews took %d call(s), %d of them reads a browser would not make" % (
            measure["calls"], len(measure["slow"]), SLOW_CALL_SECONDS, measure["largest"]["size"] if measure["largest"] else 0,
            len(measure["retried"]), measure["interview_calls"], measure["wasted_reads"]))

    # -- S14 The write that waits (Spec T19; AER 360 Spec 109) ------------------------------------------------------
    def station_s14(self) -> Outcome:
        """
        Spec T19 §1: the write waits and two people sign. S14 finds-or-starts a second wallet-account interview named
        `Harness Holdings — approvals` — an `awaiting_approvals` one of that name is resumed at the ceremonies read, never started
        twice — answered as the book answers the first except WQ = 2 and WA1 naming Ada and Ben (the two seated approvers of Spec
        105's seats); asserts the compile's 202 and `awaiting_approvals`; reads GET /v1/onboarding/ceremonies as the founder (0 of 2,
        Ada and Ben among those who may sign), as Ada and as Ben (each may sign), and as the viewer where one is signed in (may not);
        then `finish_awaiting`: Ada signs (1 of 2, callerHasSigned; her second press meets APPROVER_ALREADY_SIGNED), Ben signs and the
        write finishes on his signature; and asserts the estate's record — one interview_written for the interview, pressed by the
        finisher, one ceremony_signed per signature, a write_awaiting_approvals naming the ceremony, no interview_write_failed — the
        interview absent from the ceremonies read, its page `written`, and the estate's funding wallet unchanged (no second one). Where
        the plan's capacity (Spec 97) refuses the second account, the refusal is reported in the estate's words and S14 stops. Every
        refusal is judged for Rule 13 as S10 judges them. A rerun opens another account.

        WHAT A BROWSER CANNOT SEE, SAID PLAINLY: the estate offers a founder's browser no road onto the platform's approved-destinations
        list — no route lists an account's whitelist, and the page carries no receipt — so "the list present once on the platform with
        its entries" is judged by the estate's own record of the write (one interview_written row for the interview, and the interview
        no longer waiting), and the line says so.
        """
        founder = self.founder()
        name = A.APPROVALS_ACCOUNT_NAME
        approvers = [self.people[k] for k in A.APPROVALS_APPROVERS]
        required = int(A.APPROVALS_QUORUM)
        findings_before = len(self.findings)
        record: Dict[str, Any] = {"name": name, "interviewId": None, "resumed": False, "answered": 0, "answers": [], "readback": None, "wait": None,
                                  "reads": {}, "finish": None, "trail": None, "after": None, "page_state": None, "funding_wallet": None}
        self.facts["awaiting"] = record
        said: List[str] = []
        problems: List[str] = []
        # 1. the read: an awaiting one of that name is resumed here, never started twice
        answer, views = self.read_ceremonies("S14", founder, "every write that waits (Spec 109): a wallet-account interview named %s standing %s is resumed here, never started twice" % (
            name, T.INTERVIEW_AWAITING_APPROVALS))
        if views is None:
            if self.route_not_found(answer):
                raise StationStop("the estate has no door onto the writes that wait (%s answered %s): an estate before AER 360 Spec 109" % (
                    T.ONBOARDING_CEREMONIES_ROUTE, answer.sentence()), prerequisite=SPEC_109_NOT_LIVE_PREREQUISITE)
            raise StationStop("GET %s answered %s" % (T.ONBOARDING_CEREMONIES_ROUTE, answer.sentence()))
        standing = next((v for v in views if v.get("interviewType") == "wallet_account" and T.account_name_of_list(v.get("listName")) == name), None)
        if standing is not None:
            interview_id = str(standing.get("interviewId"))
            record.update(interviewId=interview_id, resumed=True, wait=standing)
            view = standing
            said.append("%s stood awaiting approvals from an earlier run and is resumed at the read, not started again: %s" % (name, self.ceremony_words(view)))
            if view.get("state") in ("expired", "closed", "approved"):
                # Spec T19 §2: lapsed → the founder presses Finish the write first; a fresh ceremony is what the reads and the signatures meet
                pressed: Dict[str, Any] = {"pendingTxId": view.get("pendingTxId")}
                spoken: List[str] = []
                view, done = self.press_finish_the_write_first("S14", view, founder, pressed, spoken)
                record["pressed_first"] = pressed.get("pressed_first")
                said.extend(spoken)
                if done:
                    if pressed.get("written"):
                        return Outcome("S14", PASS, "the write that waits: %s; two people had signed in an earlier run, so nothing was signed here" % "; ".join(said))
                    return Outcome("S14", FAIL, "the write that waits: %s" % "; ".join(said))
        else:
            interview_id, view, walked = self.walk_the_approvals_account("S14", founder, record)
            said.append(walked)
            if not view.get("pendingTxId"):
                return Outcome("S14", FAIL, "the write that waits: %s" % "; ".join(said))
        # 2. the wait, judged: awaiting, the count WQ's own, the account's unsigned approvers among those who may sign
        for p in audit_the_wait(view, required, [a.name for a in approvers], None if record["resumed"] else 0):
            problems.append(p["said"])
            self.finding("S14", p["probe"], None, None, p["expected"], p["said"])
        # 3. the reads: the founder's own, then Ada's and Ben's (each may sign), then the viewer's where one is signed in (may not)
        viewer = self.people[A.VIEWER_INVITED]
        readers: List[Tuple[Person, Optional[bool]]] = [(founder, None)] + [(a, True) for a in approvers if a.signed_in] + ([(viewer, False)] if viewer.signed_in else [])
        for reader, may_sign in readers:
            answer, listed = self.read_ceremonies("S14", reader, self.read_expectation(reader, may_sign, view))
            mine = next((v for v in (listed or []) if str(v.get("interviewId")) == interview_id), None)
            record["reads"][reader.key] = mine
            if mine is None:
                problems.append("%s's read does not list the interview" % reader.name)
                self.finding("S14", "%s's read of the writes that wait" % reader.name, None, answer, "the interview %s listed, waiting" % interview_id,
                             "not listed: %s" % (answer.sentence() if not answer.ok else json.dumps({"ceremonies": [self.ceremony_words(v) for v in (listed or [])]}, ensure_ascii=False)))
                continue
            if may_sign is None:
                continue
            has_signed = reader.name in [str(s.get("name")) for s in mine.get("signedBy") or [] if isinstance(s, dict)]
            for p in audit_the_reader(mine, reader.name, may_sign and not has_signed, has_signed):
                problems.append(p["said"])
                self.finding("S14", p["probe"], None, answer, p["expected"], p["said"])
        said.append("read as %s" % names_in_words([r.name for r, _ in readers]))
        # 4. finish_awaiting: the people the list names sign in its order — Ada (and her second press), then Ben — and the write finishes
        finish = self.finish_awaiting("S14", view, founder, second_press=True)
        record["finish"] = finish
        said.append("finish: %s" % finish["said"])
        problems.extend(p["said"] for p in finish["problems"])
        if not finish["written"]:
            problems.append("the write did not finish")
        # 5. the estate's record: the trail, the read after, the page, the funding wallet
        trail = self.read_trail(self, founder, "S14", "the trail: one %s row for the interview (credentialId and pressedBy the finisher), one %s per signature, %s naming the ceremony, no %s, and no second %s (Spec 109)" % (
            T.INTERVIEW_WRITTEN, T.CEREMONY_SIGNED, T.WRITE_AWAITING_APPROVALS, T.INTERVIEW_WRITE_FAILED, T.WALLET_BORN))
        record["trail"] = None if trail is None else [r for r in trail if str(r.get("action", "")).startswith("onboarding.") or r.get("action") == T.WALLET_BORN]
        finisher = self.person_named(finish.get("finished_by"))
        if trail is None:
            problems.append("the trail could not be read")
        elif finish["written"]:
            signers = [self.person_named(n) for n in finish["signed"]]
            # the funding wallet's births alone are counted: by the workspace's id and the wallet's address, both the harness's own facts (Spec 110a, Spec T29)
            workspace_id = self.workspace_id()
            funding = self.facts.get("funding_wallet") if isinstance(self.facts.get("funding_wallet"), dict) else None
            funding_address = str(funding["address"]) if funding and funding.get("address") else None
            for p in audit_the_finish(trail, interview_id, str(finish.get("pendingTxId")), [s.credential_id for s in signers if s is not None],
                                      finisher.credential_id if finisher is not None else None, workspace_id=workspace_id, funding_address=funding_address):
                problems.append(p["said"])
                self.finding("S14", p["probe"], None, None, p["expected"], p["said"])
            said.append("the trail: %d %s row(s) for the interview, %d %s, %d %s, %d %s; %d %s for the funding wallet (%d in all: a pressed wallet's stands under its own id, Spec 110a)" % (
                len(rows_of(trail, T.INTERVIEW_WRITTEN, interview_id)), T.INTERVIEW_WRITTEN, len(rows_of(trail, T.CEREMONY_SIGNED, interview_id)), T.CEREMONY_SIGNED,
                len(rows_of(trail, T.WRITE_AWAITING_APPROVALS, interview_id)), T.WRITE_AWAITING_APPROVALS, len(rows_of(trail, T.INTERVIEW_WRITE_FAILED, interview_id)), T.INTERVIEW_WRITE_FAILED,
                len(funding_wallet_births(trail, workspace_id, funding_address)), T.WALLET_BORN, len([r for r in trail if r.get("action") == T.WALLET_BORN])))
        answer, after = self.read_ceremonies("S14", founder, "the interview absent: no write waits once the count is met and the write finished")
        record["after"] = after
        if finish["written"] and after is not None and any(str(v.get("interviewId")) == interview_id for v in after):
            problems.append("the interview still waits after the write finished")
            self.finding("S14", "the writes that wait, read after the finish", None, answer, "the interview absent", "still listed: %s" % self.ceremony_words(next(v for v in after if str(v.get("interviewId")) == interview_id)))
        page = self.request(founder, "GET", "/v1/onboarding/interviews/%s" % interview_id, None, "S14")
        page_state = (page.json or {}).get("state") if page.ok and isinstance(page.json, dict) else None
        self.step("S14", page, "the interview's page: state written (the standing page of an interview whose write finished)", ("state %s" % page_state) if page.ok else page.sentence(), None, founder.name)
        record["page_state"] = page_state
        if finish["written"] and page_state != "written":
            problems.append("the page reads %s, not written" % page_state)
        workspace = self.request(founder, "GET", "/v1/workspace", None, "S14")
        wallet = workspace.json.get("fundingWallet") if workspace.ok and isinstance(workspace.json, dict) and isinstance(workspace.json.get("fundingWallet"), dict) else None
        known = self.facts.get("funding_wallet") if isinstance(self.facts.get("funding_wallet"), dict) else None
        self.step("S14", workspace, "the workspace's funding wallet unchanged%s: the write answered alreadyHeld and birthed no second one (Spec 109, item 5)" % (
            (" (%s)" % known.get("address")) if known and known.get("address") else ""), ("funding wallet %s" % wallet.get("address")) if wallet else (workspace.sentence() if not workspace.ok else "no funding wallet"), None, founder.name)
        record["funding_wallet"] = wallet
        if known and known.get("address") and wallet and str(wallet.get("address")).lower() != str(known["address"]).lower():
            problems.append("the funding wallet changed")
            self.finding("S14", "the funding wallet after the write", None, workspace, "the wallet S5 recorded, %s" % known["address"], "the workspace names %s" % wallet.get("address"))
        wallet_words = ("funding wallet unchanged: %s" % wallet.get("address")) if wallet and not (known and known.get("address") and str(wallet.get("address")).lower() != str(known["address"]).lower()) else (
            "funding wallet: %s" % (wallet.get("address") if wallet else "none"))
        said.append(wallet_words)
        said.append("the list: the estate offers a browser no road onto the platform's list, so it is judged by the estate's own record of the write, above")
        detail = "the write that waits: %s" % "; ".join(said)
        if problems or len(self.findings) > findings_before:
            return Outcome("S14", FAIL, detail + "; " + "; ".join(problems) if problems else detail)
        return Outcome("S14", PASS, detail)

    def walk_the_approvals_account(self, station: str, founder: Person, record: Dict[str, Any]) -> Tuple[str, Dict[str, Any], str]:
        """
        S14's own interview: the book's wallet-account answers with `approvals_account_overrides` laid over (WN, WQ 2, WA1 Ada and Ben),
        walked and confirmed as S5 walks the first, then compiled with the 202 accepted. S5's own facts of the wallet account are set aside
        for the walk and restored after it, so the auditor's record of the Operating account is untouched. Returns the interview's id, the
        ceremony the 202 carried (empty where the write finished at once, which S14 fails), and the line.
        """
        before = self.answer_overrides
        merged: Dict[str, Dict[str, Dict[str, Any]]] = {k: dict(v) for k, v in before.items()}
        for interview_type, answers in A.approvals_account_overrides().items():
            merged.setdefault(interview_type, {}).update(answers)
        self.answer_overrides = merged
        kept = self.set_aside_the_account_facts()
        try:
            interview_id, page, answered = self.walk_interview(station, "wallet_account", founder)
            record.update(interviewId=interview_id, answered=answered, answers=list(self.facts["answers"]["wallet_account"]))
            if page.get("state") == T.INTERVIEW_AWAITING_APPROVALS and answered == 0:
                # the estate's start road hands back the interview in flight; one standing awaiting is a write S5's head finishes, and this one was not
                raise StationStop("the estate handed back the wallet-account interview %s standing %s, which is not %s; it is finished before S5, and this one was not" % (
                    interview_id, T.INTERVIEW_AWAITING_APPROVALS, A.APPROVALS_ACCOUNT_NAME), prerequisite="a wallet-account interview of another name stands awaiting approvals")
            compiled = self.confirm_and_compile(station, "wallet_account", interview_id, founder, page, accept_wait=True)
            record["readback"] = self.facts["readback"].get("wallet_account")
        finally:
            self.answer_overrides = before
            self.restore_the_account_facts(kept)
        walked = "%s: %d questions answered (WN, WQ %s and WA1 this account's own, the rest the Operating account's)" % (A.APPROVALS_ACCOUNT_NAME, answered, A.APPROVALS_QUORUM)
        if compiled.get("state") != T.INTERVIEW_AWAITING_APPROVALS:
            record["wait"] = compiled
            self.finding(station, "the compile of %s at WQ %s" % (A.APPROVALS_ACCOUNT_NAME, A.APPROVALS_QUORUM), {}, None,
                         "202 with state %s: the platform holds the list's creation for %s at WQ %s (Spec 109)" % (
                             T.INTERVIEW_AWAITING_APPROVALS, names_in_words([A.PEOPLE[k].name for k in A.APPROVALS_APPROVERS]), A.APPROVALS_QUORUM),
                         "200: the write finished at once and nothing waited (charter %s, receipt %s)" % (
                             json.dumps((compiled.get("charter") or {}).get("quorum")), json.dumps({k: (compiled.get("receipt") or {}).get(k) for k in ("whitelistId", "completedAt")})))
            return interview_id, {}, walked + "; compiled and the write finished at once (200), where WQ %s asks the platform to hold the list's creation for the approvers — nothing waited" % A.APPROVALS_QUORUM
        record["wait"] = compiled
        view = self.first_ceremony_of(compiled)
        return interview_id, view, walked + "; compiled and the write waits (202): %s" % self.ceremony_words(view)

    ACCOUNT_FACT_KEYS = ("readback", "charter", "compile", "interview", "interview_state")

    def set_aside_the_account_facts(self) -> Dict[str, Any]:
        """The auditor's record of the Operating account (S5), set aside while S14 walks its own wallet-account interview."""
        kept: Dict[str, Any] = {"answers": self.facts["answers"]["wallet_account"]}
        kept.update({k: self.facts[k].get("wallet_account") for k in self.ACCOUNT_FACT_KEYS})
        self.facts["answers"]["wallet_account"] = []
        return kept

    def restore_the_account_facts(self, kept: Dict[str, Any]) -> None:
        self.facts["answers"]["wallet_account"] = kept["answers"]
        for k in self.ACCOUNT_FACT_KEYS:
            if kept.get(k) is None:
                self.facts[k].pop("wallet_account", None)
            else:
                self.facts[k]["wallet_account"] = kept[k]

    @staticmethod
    def read_expectation(reader: Person, may_sign: Optional[bool], view: Dict[str, Any]) -> str:
        """What one person's read of the writes that wait should say (Spec 109, item 3), in the estate's own fields."""
        count = "%s of %s" % (view.get("signaturesCollected"), view.get("requiredSignatures"))
        if may_sign is None:
            return "the ceremony listed at %s, state awaiting, with %s among maySign, and the card's sentence (Spec 109's sentence table)" % (
                count, names_in_words([A.PEOPLE[k].name for k in A.APPROVALS_APPROVERS]))
        if may_sign:
            return "the ceremony listed for %s with callerMaySign true and callerName %s — a person WA1 names who has not signed — or callerHasSigned where an earlier run counted them" % (reader.name, reader.name)
        return "the ceremony listed for %s with callerMaySign false and callerName null: a viewer WA1 does not name, whose sentence says who may" % reader.name

    # -- the report ------------------------------------------------------------------------
    def report(self) -> str:
        lines: List[str] = []
        lines.append("# AER 360 estate harness run — %s — %s" % (A.ESTATE["company"], self.started_at))
        lines.append("")
        lines.append("Specs T7 and T8, 19 and 20 September 2026. Base URL %s. The harness is the founder, not a judge; a failure below is evidence, not a verdict: "
                     "what was sent (secrets and passkey material redacted to their last four characters), what came back word for word, the route, the expectation and the result. "
                     "This report names no real person and no real company: the estate and its people are the harness's own." % self.base)
        lines.append("")
        last = self.last_run()
        fates = compare_findings(last["findings"], self.findings) if last else None
        lines.append("## The closing table")
        lines.append("")
        if last:
            lines.append("| Station | Outcome | Last run | Line |")
            lines.append("|---|---|---|---|")
        else:
            lines.append("| Station | Outcome | Line |")
            lines.append("|---|---|---|")
        for o in self.outcomes:
            cells = ["%s %s" % (o.station, dict(STATIONS).get(o.station, "")), outcome_cell(o.outcome)]
            if last and fates is not None:
                cells.append(self.last_run_cell(last, fates, o.station))
            cells.append(o.line)
            lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
        lines.append("")
        by_station = [(s, sum(1 for f in self.findings if f.station == s)) for s in STATION_IDS]
        where = ", ".join("%s %d" % (s, n) for s, n in by_station if n)
        lines.append("Findings in this run: %d%s." % (len(self.findings), (" (%s)" % where) if where else ""))
        lines.append("")
        lines.extend(self.funding_summary_lines())  # Spec T13 §5: the funding wallet, the gas and the asset, by eye
        if last and fates is not None:
            lines.append("")
            lines.append("Since the last run (%s, started %s): %d closed, %d still open, %d new. A finding is closed when the last run raised it and this run did not, "
                         "still open when both did, new when only this run did; findings are matched by station and probe, with the ids a run mints set aside." % (
                             last["name"], last.get("started_at") or "time unknown", len(fates["closed"]), len(fates["still_open"]), len(fates["new"])))
            for word, key in (("closed", "closed"), ("still open", "still_open"), ("new", "new")):
                for f in fates[key]:
                    lines.append("- %s — %s — %s" % (word, f["station"], f["probe"]))
        if self.evidence.get("resume"):
            lines.append("")
            lines.append("## Resume")
            lines.extend(self.render_steps(self.evidence["resume"]))
        for station, title in STATIONS:
            outcome = self.outcome_of(station)
            lines.append("")
            lines.append("## %s — %s" % (station, title))
            lines.append("")
            lines.append("Outcome: **%s**. %s" % (outcome.outcome if outcome else NOT_RUN, outcome.line if outcome else ""))
            for note in self.notes.get(station, []):
                lines.append("")
                lines.append("Note: %s" % note)
            findings = [f for f in self.findings if f.station == station]
            if findings:
                lines.append("")
                lines.append("### Findings")
                for f in findings:
                    lines.append("")
                    lines.append("- **%s** — %s" % (f.probe, f.said))
                    if f.route:
                        lines.append("  - Route: %s" % f.route)
                    if f.sent is not None:
                        lines.append("  - Sent: `%s`" % json.dumps(f.sent, ensure_ascii=False))
                    if f.came_back:
                        lines.append("  - Came back, verbatim: `%s`" % f.came_back)
                    lines.append("  - Expected: %s" % f.expected)
            steps = self.evidence.get(station, [])
            if steps:
                lines.append("")
                lines.append("### Evidence, call by call")
                lines.extend(self.render_steps(steps))
            if station == "S12" and self.facts.get("optimizer"):
                lines.append("")
                for line in self.facts["optimizer"]["lines"]:
                    lines.append("- %s" % line)
        lines.append("")
        lines.append("## Every call")
        lines.append("")
        lines.append("| At | Station | Who | Route | Status | ms | Bytes |")
        lines.append("|---|---|---|---|---|---|---|")
        for c in self.calls:
            lines.append("| %s | %s | %s | %s | %d | %d | %d |" % (c.at, c.station, c.who, c.route, c.status, c.elapsed_ms, c.size))
        return "\n".join(lines) + "\n"

    def last_run(self) -> Optional[Dict[str, Any]]:
        """The previous report in the working folder, looked for once per run, so a rerun after a fix can say what closed (Spec T8)."""
        if not self._last_run_looked_for:
            self._last_run_looked_for = True
            self.last_run_report = find_last_report(self.out_dir, self.started_at)
        return self.last_run_report

    @staticmethod
    def last_run_cell(last: Dict[str, Any], fates: Dict[str, List[Dict[str, Any]]], station: str) -> str:
        """The closing table's last-run cell: the station's previous outcome, then its findings' fates by probe."""
        previous = last["outcomes"].get(station)
        parts = ["last run %s" % previous if previous else "not in the last run"]
        for word, key in (("closed", "closed"), ("still open", "still_open"), ("new", "new")):
            probes = [f["probe"] for f in fates[key] if f["station"] == station]
            if probes:
                parts.append("%d %s: %s" % (len(probes), word, "; ".join(probes)))
        return " · ".join(parts)

    def render_steps(self, steps: List[Dict[str, Any]]) -> List[str]:
        out: List[str] = []
        for index, s in enumerate(steps, 1):
            out.append("")
            out.append("%d. %s%s — %s" % (index, ("[%s] " % s["probe"]) if s.get("probe") else "", s["route"], s.get("who", "")))
            out.append("   - Expected: %s" % s["expected"])
            out.append("   - Result: %s (HTTP %s, %s ms)" % (s["result"], s["status"], s.get("elapsed_ms")))
            if s.get("sent") is not None:
                out.append("   - Sent: `%s`" % json.dumps(s["sent"], ensure_ascii=False))
            out.append("   - Came back, verbatim:")
            out.append("")
            out.append("     ```")
            for text_line in str(s["came_back"]).splitlines() or [""]:
                out.append("     " + text_line)
            out.append("     ```")
        return out

    def write_report(self) -> str:
        os.makedirs(self.out_dir, exist_ok=True)
        date = _dt.datetime.now().strftime("%Y-%m-%d")
        path = os.path.join(self.out_dir, "aer360-harness-%s.md" % date)
        if os.path.exists(path):
            path = os.path.join(self.out_dir, "aer360-harness-%s-%s.md" % (date, _dt.datetime.now().strftime("%H%M%S")))
        text = self.report()  # rendered before the file exists, so the previous report is found and this one is never its own last run
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path


# ---------------------------------------------------------------------------
# The auditor's comparisons (S10), as functions over recorded facts so a fixture can prove them.
# ---------------------------------------------------------------------------
def spoken_entry(entry: Dict[str, Any]) -> str:
    """One list entry as the read-back speaks it: its values in the order the estate stores them, joined by ' — '."""
    stored = A.as_the_estate_stores(entry) if isinstance(entry, dict) else {}
    return " — ".join("" if v is None else str(v) for v in stored.values())


def spoken_for(kind: str, question_id: str, value: Dict[str, Any]) -> Optional[str]:
    """
    The sentence the read-back speaks for an answer, in the estate's own forms (Spec T8) — services/onboarding.ts,
    readback(), the `spoken` switch, read from the code at main after PR #108 (commit dff4c9a, where that file is
    e651616's byte for byte), not guessed:

      statement      'Stated and acknowledged.'
      single_choice  the choice
      multi_choice   the choices joined by ', '; none chosen: B4's fail-closed sentence, otherwise 'None chosen.'
      text           the text, trimmed, or 'Left blank.'
      currency       its code — the text, trimmed (Spec 88's `spokenAnswer` arm, commit 35cdc6f). On main the kind
                     has no arm and falls to the switch's default, JSON.stringify, which the live run of 20 September
                     2026 heard as '{"text":"AUD"}'; that stays a finding of the estate's until Spec 88 lands
      list           each entry's values in the order the estate stores them — jsonb's: shortest key first, then byte
                     order (A.as_the_estate_stores) — joined by ' — ', the entries joined by '; '; none: 'No entries.'
                     For the census that reads name — role — email
      money          'US$<whole, grouped> and <cents, two digits> cents.'; left empty: the no-limit sentence
      percent        '<figure> per cent.'; left empty: T4's own sentence, otherwise 'Left empty — no share is set.'
      count          '<figure, grouped> payment(s) in a day.'; left empty: 'Left empty — no limit on how many.'
      roster_*       the people joined by ', ', or 'No one chosen.'
      person_or_none '<name> — <email>.' where a person is named (the email alone where the name is blank); otherwise
                     the option's own sentence with a full stop, or 'No one chosen.' (Spec 92, WO1; read at cf3be4a)
      money, a zero  '<figure> — nothing is paid under this rule until you write a figure.' (Spec 90: a zero is a wall)

    A kind not listed has no rendering here, and None is returned: the comparison then says 'not compared: no
    rendering for kind <k>' rather than calling a difference it cannot judge a finding.
    """
    if kind == "statement":
        return "Stated and acknowledged."
    if kind == "single_choice":
        return str(value.get("choice") or "")
    if kind == "multi_choice":
        choices = value.get("choices") or []
        if choices:
            return ", ".join(str(c) for c in choices)
        if question_id == "B4":
            return ("No grants made — each level below you sees only its own level, and you see every level. "
                    "The safest answer, and the one that stands until you change it.")
        return "None chosen."
    if kind in ("text", "currency"):
        text = str(value.get("text") or "").strip()
        return text or "Left blank."
    if kind == "list":
        entries = value.get("entries") or []
        return "; ".join(spoken_entry(e) for e in entries) or "No entries."
    if kind == "money":
        cents = value.get("cents")
        if cents is None:
            return "Left empty — no limit; the loosest possible answer."
        whole, frac = divmod(int(cents), 100)
        figure = "US$%s and %02d cents" % ("{:,}".format(whole), frac)
        if int(cents) == 0:
            return "%s — nothing is paid under this rule until you write a figure." % figure
        return figure + "."
    if kind == "person_or_none":
        person = value.get("person")
        if isinstance(person, dict) and str(person.get("email") or "").strip():
            name = str(person.get("name") or "").strip()
            email = str(person.get("email")).strip()
            return "%s — %s." % (name, email) if name else "%s." % email
        choice_text = str(value.get("choice") or "").strip()
        return "%s." % choice_text if choice_text else "No one chosen."
    if kind == "percent":
        percent = value.get("percent")
        if percent is None:
            return "Left empty — never halts on pace." if question_id == "T4" else "Left empty — no share is set."
        figure = str(int(percent)) if isinstance(percent, float) and percent.is_integer() else str(percent)
        return "%s per cent." % figure
    if kind == "count":
        count = value.get("count")
        if count is None:
            return "Left empty — no limit on how many."
        return "%s %s in a day." % ("{:,}".format(count), "payment" if count == 1 else "payments")
    if kind in ("roster_single", "roster_multi"):
        return ", ".join(str(p) for p in value.get("people") or []) or "No one chosen."
    return None


def readback_disagreements(probe: str, kind: str, value: Dict[str, Any], expected: str, said: str) -> List[Dict[str, Any]]:
    """
    What differs between the line the estate spoke and the answer given, by content. A list is compared entry by
    entry, and each finding names the entry that differs — its place and its first value, the name — so a moved
    word in one census row is one finding about that row. Anything else, or a list whose entry count differs, is
    one finding carrying both lines whole.
    """
    if kind == "list":
        entries = [e for e in (value.get("entries") or []) if isinstance(e, dict)]
        given = [spoken_entry(e) for e in entries]
        heard = said.split("; ") if said and said != "No entries." else []
        if given and len(given) == len(heard):
            out: List[Dict[str, Any]] = []
            for index, (g, h) in enumerate(zip(given, heard), 1):
                if g != h:
                    named = g.split(" — ", 1)[0] or ("entry %d" % index)
                    out.append({"probe": "%s, entry %d (%s)" % (probe, index, named), "sent": entries[index - 1], "expected": g,
                                "said": "the read-back says %r for this entry" % h})
            if out:
                return out
    if kind == "money" and said == WRITTEN_DOLLAR_SPOKEN and expected != WRITTEN_DOLLAR_SPOKEN:
        # Spec T11: WO3 and WO4 arrive written at one dollar; a read-back still speaking it did not take the figure the book wrote
        return [{"probe": probe, "sent": value, "expected": expected,
                 "said": "the read-back says %r — the figure the field arrived written with, not the %r the book wrote" % (said, expected)}]
    return [{"probe": probe, "sent": value, "expected": expected, "said": "the read-back says %r" % said}]


def ceiling_read_back_sentence(which: str, cents: str, partner_cents: Any, amending: bool, by_quorum: bool = False, sandbox: bool = False) -> str:
    """
    Spec T27: `ceilingReadBackSentence` (services/charterceilings.ts), word for word — what the read-back says a ceiling becomes. Spec T31: the
    sentence is the read-back book's (aer360_answers.ceiling_read_back_sentence, read at a80ac13): in the sandbox, "Recorded as your production
    figure: …" (Spec AER360-CAT-16, ruling five); elsewhere the figure the platform will hold beside a partner answered above zero — with, where an
    earlier Policy Interview of the estate stands written (`amending`), Spec AER360-118's sentence for a write the change quorum stands behind
    (`by_quorum`) or the kept one — and, beside a partner not answered above zero, that nothing is written and why.
    """
    return A.ceiling_read_back_sentence(which, cents, partner_cents, amending, by_quorum, sandbox)


def is_sandbox_read_back(realm: Any, lines: Sequence[Dict[str, Any]]) -> bool:
    """
    Spec T31: whether the read-back was said for an estate in the sandbox — the realm the read-back route answers beside its lines (routes/onboarding.ts:
    {realm, lines, amends, approvers}), or, where none was recorded, the realm's own first line, which the estate says only in the sandbox (REALM).
    """
    if isinstance(realm, str) and realm:
        return realm == A.SANDBOX_REALM
    return any(str(l.get("questionId")) == A.REALM_READBACK_QUESTION_ID for l in lines)


def lower_first(text: str) -> str:
    return text[:1].lower() + text[1:]


def audit_lines_beside(interview_type: str, run_answered: Dict[str, Tuple[Dict[str, Any], str, str]], book: Dict[str, Dict[str, Any]],
                       lines: Sequence[Dict[str, Any]], amending: Optional[bool], sandbox: bool = False, by_quorum: bool = False,
                       limit_cents: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    SPEC T35 GROUP 4 — THE FINDING OF 13 DECEMBER 2026, EXPLAINED, AND THE EXPECTATION CORRECTED. That run reported "read-back (wallet_account) of
    O1: the weekly and monthly figures, derived from this one (where it stands): the read-back's DERIVED_WEEK_MONTH line stands at line 7 and O1's
    at line 5". The estate is right. services/onboarding.ts at 096ae1c9 composes, directly after an answer's own line and in this order, the line
    SANDBOX_FIGURE ("What this figure does while your estate is in limited mode") beside a figure answered above the estate's own limit for one
    transaction, and then DERIVED_WEEK_MONTH beside a daily figure. The order is Spec AER360-CAT-16's (its amendment of 30 October 2026 left the
    derived line where it was) and has not moved. What moved is which figures the first line stands beside: until the estate's Spec AER360-ONE-1b
    (items 1 and 5) it was a figure above the sandbox's US$100, a constant of the code; since then it is a figure above the estate's limit, two
    dollars on Harness Holdings' row. O1 is US$50 a day: not above US$100, above US$2. So the estate now says that line at line 6 and the derived
    one at line 7, as its specification has it, and the book (aer360_answers.lines_beside) expects it there since this spec, given the estate's
    limit (`limit_cents`: what the workspace states, else what the read-back's own first line names). Where no limit is in hand the line is
    neither expected nor refused: one standing directly after a figure's own line is printed as a reading and the lines after it are held one
    place further down. In limited mode the line saying what a ceiling becomes is held in its place and heading and its sentence printed, not
    matched (the read-back book says why).

    The lines the read-back says beside an answer, held to the read-back book (aer360_answers.lines_beside) in content, heading and place.

    Spec T27 §3.2: a Policy Interview served at catalog version 15 — C2 or C3 among this run's answers or the read-back's lines — reads back after
    each of the two the line saying what it becomes (CEILING_READBACK_LINES): the "written" form on a fresh estate, the "kept" form where an earlier
    Policy Interview stands written (`amending`); where `amending` is None (this run did not see how the estate stood before S3) either form is
    admitted and the one spoken is recorded as not compared (not_compared=True), which S10 writes as a note.

    Spec T31 §1.3 (Spec AER360-CAT-16): in the sandbox (`sandbox`) each ceiling's line is the sandbox's single form, "Recorded as your production
    figure: …", whatever stood before; a figure the sandbox replaces, above the allowance, is followed by the sandbox figure's line; and every daily
    figure (C3; O1, X2, AG3) by the week and the month derived from it — in that order, directly after the answer's own line, so C3_WRITTEN stands
    three lines after C3 where the figure is above the allowance. A line missing, standing elsewhere, under another heading or saying anything else
    is a finding carrying the estate's words; nothing is loosened, and an interview of catalog version 14 or before is held to no ceiling line.
    """
    findings: List[Dict[str, Any]] = []
    ids = [str(l.get("questionId")) for l in lines]
    asked = {str(l.get("questionId")) for l in lines if not l.get("synthetic")} | set(run_answered)
    value_of = lambda qid: run_answered[qid][0] if qid in run_answered else book.get(qid)  # noqa: E731
    ceilings = list(CEILING_QUESTION_IDS.values()) if interview_type == "policy" and any(q in asked for q in A.ADDED_IN_V15["policy"]) else []
    figures = [q for q in A.SANDBOX_REPLACED_FIGURES.get(interview_type, ()) + A.DAILY_FIGURE_QUESTION_IDS.get(interview_type, ()) if q in asked]
    order = [q.id for q in A.CATALOGS.get(interview_type, []) if q.id in ceilings or q.id in figures]
    ceiling_line_ids = {line_id for line_id, _ in CEILING_READBACK_LINES.values()}
    unknown_form = amending is None and not sandbox
    claimed: set = set()
    for qid in order:
        value = value_of(qid)
        if not isinstance(value, dict):
            continue
        partner_qid = None
        if qid in CEILING_QUESTION_IDS.values():
            partner_qid = CEILING_QUESTION_IDS["perDay"] if qid == CEILING_QUESTION_IDS["perPayment"] else CEILING_QUESTION_IDS["perPayment"]
        partner = value_of(partner_qid) if partner_qid else None
        expected_lines = A.lines_beside(interview_type, qid, value, partner, sandbox, bool(amending), by_quorum, limit_cents)
        other_lines = A.lines_beside(interview_type, qid, value, partner, sandbox, not bool(amending), by_quorum, limit_cents)
        at_answer = ids.index(qid) if qid in ids else None
        before: List[str] = []
        shift = 0
        figure_line = A.SANDBOX_FIGURE_READBACK_QUESTION_ID
        if sandbox and limit_cents is None and at_answer is not None and at_answer + 1 < len(ids) and ids[at_answer + 1] == figure_line \
                and (at_answer + 1) not in claimed and not any(w["questionId"] == figure_line for w in expected_lines):
            # Spec T35: the estate knows its own limit and this run read none, so the figure's line is the estate's to say: printed, not judged
            claimed.add(at_answer + 1)
            shift = 1
            before.append(figure_line)
            findings.append({"probe": "read-back (%s) of %s: %s" % (interview_type, qid, lower_first(A.SANDBOX_FIGURE_PROMPT)), "sent": value, "expected": None, "not_compared": True,
                             "said": "the estate says beside %s: %r; this run read no limit for one transaction of the estate's, so the line was neither expected nor "
                                     "refused, and the lines after it are held one place further down" % (qid, str(lines[at_answer + 1].get("spoken")))})
        for k, wanted in enumerate(expected_lines, 1):
            line_id, prompt = wanted["questionId"], wanted["prompt"]
            is_ceiling_line = line_id in ceiling_line_ids
            printed_only = wanted["spoken"] is None  # Spec T35: a sentence the reference files do not carry — its place and heading are held, its words printed
            forms = [wanted["spoken"]]
            if not printed_only and unknown_form and is_ceiling_line and other_lines[k - 1]["spoken"] not in forms:
                forms = [A.lines_beside(interview_type, qid, value, partner, False, False, by_quorum)[k - 1]["spoken"],
                         A.lines_beside(interview_type, qid, value, partner, False, True, by_quorum)[k - 1]["spoken"]]
            if printed_only:
                expected = "a line (%s) headed %r, in the estate's own words" % (line_id, prompt)
            else:
                expected = forms[0] if len(forms) == 1 else "%s — or, where an earlier Policy Interview stands written, %s" % (forms[0], forms[1])
            probe = "read-back (%s) of %s: %s" % (interview_type, qid, lower_first(prompt))
            want_at = at_answer + k + shift if at_answer is not None else None
            if want_at is not None and want_at < len(ids) and ids[want_at] == line_id and want_at not in claimed:
                at: Optional[int] = want_at
            else:
                at = next((j for j, x in enumerate(ids) if x == line_id and j not in claimed and (at_answer is None or j > at_answer)), None)
                if at is None:
                    at = next((j for j, x in enumerate(ids) if x == line_id and j not in claimed), None)
            if at is None:
                findings.append({"probe": probe, "sent": value, "expected": expected,
                                 "said": "the read-back carries no line (%s) saying %s" % (line_id, lower_first(prompt))})
                before.append(line_id)
                continue
            claimed.add(at)
            line = lines[at]
            said = str(line.get("spoken"))
            if printed_only:
                findings.append({"probe": probe, "sent": value, "expected": None, "not_compared": True,
                                 "said": "printed, not matched — the estate says (%s): %r; in limited mode this sentence is composed by services/charterceilings.ts, which is "
                                         "not among the reference files of Spec T35, so its place and its heading are held and its words are the estate's own" % (line_id, said)})
            elif said not in forms:
                why = ""
                if is_ceiling_line and not sandbox and amending is not None and said == other_lines[k - 1]["spoken"]:
                    why = " — the %s form, though S2 found %s" % (
                        "written" if amending else "kept",
                        "an earlier Policy Interview standing written (the journey's stage 1 done before S3)" if amending
                        else "no earlier Policy Interview standing written (the journey's stage 1 not done before S3)")
                findings.append({"probe": probe, "sent": value, "expected": expected, "said": "the read-back's %s line says %r%s" % (line_id, said, why)})
            elif len(forms) > 1:
                findings.append({"probe": probe, "sent": value, "expected": None, "not_compared": True,
                                 "said": "the estate spoke the %s form (%s); this run did not read the journey before S3 began the interview, so whether an "
                                         "earlier Policy Interview stood written is not known here and the form was not judged" % (
                                             "kept" if said == forms[1] else "written", line_id)})
            if str(line.get("prompt")) != prompt:
                findings.append({"probe": probe + " (the prompt)", "sent": None, "expected": prompt, "said": "the read-back's %s line is headed %r" % (line_id, line.get("prompt"))})
            if at_answer is not None and at != at_answer + k + shift:
                place = ("the line directly after %s's" % qid) if not before else ("the line directly after %s's line and its %s %s" % (
                    qid, names_in_words(before), "line" if len(before) == 1 else "lines"))
                findings.append({"probe": probe + " (where it stands)", "sent": None, "expected": place,
                                 "said": "the read-back's %s line stands at line %d and %s's at line %d" % (line_id, at + 1, qid, at_answer + 1)})
            before.append(line_id)
    return findings


def audit_realm_line(lines: Sequence[Dict[str, Any]], realm: Any, limit_cents: Optional[int], letter: str = A.DEFAULT_MARK_LETTER) -> Tuple[List[Dict[str, Any]], Optional[int]]:
    """
    Spec T35 group 3: the read-back's first line for an estate in limited mode, held to realm.ts at 096ae1c9 — headed "Where this estate opens"
    and saying sandboxReadBackSentence word for word: the state by its name, limited mode, never the old word; the mark its payments wear; and
    the estate's own limit for one transaction, named with its figure where the read-back was handed the row's. The figure is the estate's: the
    sentence is composed with the figure the line itself names, and that figure is then held against what the workspace states (`limit_cents`)
    where this run read one. An estate whose stored realm is `live` says no such line, and one standing there is a finding. Returns the
    findings and the limit the line names (None where it names none), which the auditor uses where the workspace stated none.
    """
    findings: List[Dict[str, Any]] = []
    line = next((l for l in lines if str(l.get("questionId")) == A.REALM_READBACK_QUESTION_ID), None)
    probe = "read-back: the estate's state, said first"
    if realm == A.LIVE_REALM:
        if line is not None:
            findings.append({"probe": probe, "sent": None, "expected": "no %s line: the stored value of the realm is %s, and an estate in %s is told nothing of a limit" % (
                A.REALM_READBACK_QUESTION_ID, A.LIVE_REALM, A.PRODUCTION_MODE), "said": "the read-back's first line says %r" % line.get("spoken")})
        return findings, None
    if line is None:
        if realm == A.SANDBOX_REALM:
            findings.append({"probe": probe, "sent": None, "expected": "a first line (%s) headed %r saying the estate is in %s (realm.ts sandboxReadBackSentence): the stored value of the realm is %s" % (
                A.REALM_READBACK_QUESTION_ID, A.REALM_READBACK_PROMPT, A.LIMITED_MODE, A.SANDBOX_REALM), "said": "the read-back carries no %s line" % A.REALM_READBACK_QUESTION_ID})
        return findings, None
    said = str(line.get("spoken"))
    named = A.limit_named_in(said)
    expected = A.sandbox_read_back_sentence(named, letter)
    if said != expected:
        findings.append({"probe": probe, "sent": None, "expected": expected, "said": "the read-back's %s line says %r" % (A.REALM_READBACK_QUESTION_ID, said)})
    if str(line.get("prompt")) != A.REALM_READBACK_PROMPT:
        findings.append({"probe": probe + " (the heading)", "sent": None, "expected": A.REALM_READBACK_PROMPT, "said": "the read-back's %s line is headed %r" % (A.REALM_READBACK_QUESTION_ID, line.get("prompt"))})
    if limit_cents is not None and named is not None and named != limit_cents:
        findings.append({"probe": probe + " (the limit it names)", "sent": None,
                         "expected": "%s, the limit for one transaction the workspace states for this estate (%s)" % (A.usd_cents_said(limit_cents), A.ESTATE_LIMIT_FIELD),
                         "said": "the read-back's first line names %s" % A.usd_cents_said(named)})
    return findings, named


def audit_readback(interview_type: str, answers: Sequence[Tuple[str, Dict[str, Any], str, str]], lines: Sequence[Dict[str, Any]],
                   amending: Optional[bool] = None, realm: Optional[str] = None, by_quorum: bool = False, limit_cents: Optional[int] = None,
                   letter: str = A.DEFAULT_MARK_LETTER) -> List[Dict[str, Any]]:
    """
    Spec T35: `limit_cents` is the estate's own limit for one transaction as the workspace states it (None where this run read none), and
    `letter` the mark its references wear; the read-back's first line is held to realm.ts (`audit_realm_line`), and the limit that line names
    stands in where the workspace stated none. The principals' chapter (PS1) is rendered as the estate speaks it, wallet by wallet, and what
    the read-back says beside a named person's limits is printed (the sentence is not among the reference files).

    The read-back compared by content, line by line (Spec T8), with the expectation for every line the estate
    speaks taken from the book (A.ANSWERS) for every question the read-back carries, whether or not this run
    answered it (Spec T12 §0). A resumed interview's read-back carries the answers earlier runs gave to the rest,
    and the book is what those answers were; comparing only against this run's answers made every earlier answer a
    finding. So a line this run answered is rendered from what it sent (and its prompt is checked); a line only the
    book knows is rendered from the book; a line the book does not know is a finding as before. An answer of a kind
    with no rendering is not compared (not_compared=True), which S10 records as a note. The provenance count — how
    many lines came from this run and how many from the book — is written by S10, which holds the counts. Spec T27:
    a Policy Interview served at catalog version 15 is held to the two ceiling lines as well, `amending` saying whether
    an earlier Policy Interview of the estate stood written (None where it is not known). Spec T31: every line the
    read-back book carries beside an answer (`audit_lines_beside`) — Spec AER360-CAT-16's in the sandbox, which `realm`
    (the read-back route's own word) or, unrecorded, the realm's first line says; `by_quorum` where the read-back named
    approvers, so a standing limit is the change quorum's to replace (Spec AER360-118).
    """
    findings: List[Dict[str, Any]] = []
    book = A.ANSWERS.get(interview_type, {})
    run_answered = {str(qid): (value, prompt, kind) for qid, value, prompt, kind in answers}
    spoken = {str(l.get("questionId")): l for l in lines if not l.get("synthetic")}
    # a question this run answered that the read-back carries no line for is a finding (a dropped answer)
    for qid, (value, prompt, kind) in run_answered.items():
        if qid not in spoken:
            expected = spoken_for(kind, qid, value)
            findings.append({"probe": "read-back (%s) of %s" % (interview_type, qid), "sent": value,
                             "expected": expected if expected is not None else json.dumps(value, ensure_ascii=False),
                             "said": "the read-back has no line for %s, which was answered" % qid})
    for qid, line in spoken.items():
        probe = "read-back (%s) of %s" % (interview_type, qid)
        said = str(line.get("spoken"))
        if qid in run_answered:
            value, prompt, kind = run_answered[qid]
        elif qid in book:
            value, prompt, kind = book[qid], None, A.kind_of(interview_type, qid)
        else:
            findings.append({"probe": probe, "sent": None, "expected": "no line for a question the book does not know",
                             "said": "the read-back carries a line for %s, which the harness did not answer and the book does not know: %r" % (qid, said)})
            continue
        if interview_type == "policy" and qid == A.PRINCIPAL_QUESTION_ID:
            # Spec T35: the principals' chapter is read back as what it records, wallet by wallet (spokenAnswer's own arm for it)
            findings.extend(principal_chapter_readback(probe, value, said))
            if prompt and str(line.get("prompt")) != prompt:
                findings.append({"probe": probe + " (the prompt)", "sent": prompt, "expected": prompt, "said": "the read-back's prompt is %r" % line.get("prompt")})
            continue
        expected = spoken_for(kind, qid, value) if kind else None
        if expected is None:
            findings.append({"probe": probe, "sent": value, "expected": None, "not_compared": True,
                             "said": "not compared: no rendering for kind %s (the read-back says %r)" % (kind, said)})
        elif said != expected:
            findings.extend(readback_disagreements(probe, kind, value, expected, said))
        if prompt and str(line.get("prompt")) != prompt:
            findings.append({"probe": probe + " (the prompt)", "sent": prompt, "expected": prompt, "said": "the read-back's prompt is %r" % line.get("prompt")})
    # Spec T11: C19 answered No — the read-back says what the payee door will do, in its own line (VENUE_DOOR_READBACK_QUESTION_ID).
    # Spec T12 §0: the C19 answer is read from this run's answers or, failing that, the book, like every other line.
    c19 = run_answered["C19"][0] if "C19" in run_answered else book.get("C19")
    if "C19" in spoken and isinstance(c19, dict) and c19.get("choice") == A.VENUE_NO:
        door = next((l for l in lines if str(l.get("questionId")) == VENUE_DOOR_READBACK_QUESTION_ID), None)
        probe = "read-back (%s) of C19: the door's sentence" % interview_type
        if door is None:
            findings.append({"probe": probe, "sent": c19, "expected": VENUE_DOOR_READBACK_SENTENCE,
                             "said": "the read-back carries no line (%s) saying what the payee door will do with a venue's contract" % VENUE_DOOR_READBACK_QUESTION_ID})
        elif str(door.get("spoken")) != VENUE_DOOR_READBACK_SENTENCE:
            findings.append({"probe": probe, "sent": c19, "expected": VENUE_DOOR_READBACK_SENTENCE, "said": "the read-back's door line says %r" % door.get("spoken")})
    # Spec T27: the company's two ceilings, where the Policy Interview asks them (catalog version 15), each with the line saying what it becomes;
    # Spec T35 group 3: the read-back's first line, the estate's state by its name and its own limit for one transaction (realm.ts)
    realm_findings, limit_named = audit_realm_line(lines, realm, limit_cents, letter)
    findings.extend(realm_findings)
    limit = limit_cents if limit_cents is not None else limit_named
    # Spec T35 group 5: beside PN2, what a named person's limits do today — one sentence a person, said by the estate (principalScopingGap, which is not
    # among the reference files): held to standing there with its heading, and printed
    pn2 = run_answered["PN2"][0] if "PN2" in run_answered else (book.get("PN2") if "PN2" in spoken else None)
    if "PN2" in spoken and isinstance(pn2, dict) and any(str(e.get("email") or "").strip() for e in (pn2.get("entries") or []) if isinstance(e, dict)):
        beside = next((l for l in lines if str(l.get("questionId")) == PERSON_LIMITS_READBACK_QUESTION_ID), None)
        probe = "read-back (%s) of PN2: what these limits do today" % interview_type
        if beside is None:
            findings.append({"probe": probe, "sent": pn2, "expected": "a line (%s) headed %r saying, for each person named, what their limits do (services/onboarding.ts readback)" % (
                PERSON_LIMITS_READBACK_QUESTION_ID, PERSON_LIMITS_READBACK_PROMPT), "said": "the read-back carries no %s line" % PERSON_LIMITS_READBACK_QUESTION_ID})
        else:
            if str(beside.get("prompt")) != PERSON_LIMITS_READBACK_PROMPT:
                findings.append({"probe": probe + " (the heading)", "sent": None, "expected": PERSON_LIMITS_READBACK_PROMPT, "said": "the line is headed %r" % beside.get("prompt")})
            findings.append({"probe": probe, "sent": pn2, "expected": None, "not_compared": True,
                             "said": "printed, not matched — the estate says of the limits: %r" % str(beside.get("spoken"))})
    # Spec T31: and every other line the read-back book carries beside an answer — the figure's line in limited mode, the derived week and month (Spec
    # AER360-CAT-16); Spec T35: the figure's line is expected beside a figure above the estate's own limit for one transaction (Spec AER360-ONE-1b)
    findings.extend(audit_lines_beside(interview_type, run_answered, book, lines, amending, is_sandbox_read_back(realm, lines), by_quorum, limit))
    return findings


PERSON_LIMITS_READBACK_QUESTION_ID = "PN_UNENFORCED"  # services/onboarding.ts PRINCIPAL_GAP_READBACK_QUESTION_ID: the reserved id of the line beside PN2 (the id is older than what it now says)
PERSON_LIMITS_READBACK_PROMPT = "What these limits do today"  # services/onboarding.ts readback at 096ae1c9


def principal_chapter_readback(probe: str, value: Dict[str, Any], said: str) -> List[Dict[str, Any]]:
    """
    Spec T35 (Spec AER360-PRINCIPAL-1): the read-back of the principals' chapter held to services/onboarding.ts at 096ae1c9 (spokenAnswer, the arm
    of SUCCESSOR_QUESTION_ID): "<wallet>: principal <principal>, successor <successor>" for each row, joined by "; ", and "No wallet yet; nothing
    to name." for none. Each row is held to the wallet and the principal the harness sent, and to the successor where it sent one; where it sent
    none, the estate's own words for a successor not yet decided follow (a constant of the shared package, which is not among the reference
    files): they are printed and not matched.
    """
    wallet_key, principal_key, successor_key = A.PRINCIPAL_ROW_FIELDS
    rows = [e for e in (value.get("entries") or []) if isinstance(e, dict)]
    if not rows:
        expected = "No wallet yet; nothing to name."
        return [] if said == expected else [{"probe": probe, "sent": value, "expected": expected, "said": "the read-back says %r" % said}]
    heard = said.split("; ")
    if len(heard) != len(rows):
        return [{"probe": probe, "sent": value, "expected": "%d row(s), one a wallet, each \"<wallet>: principal <principal>, successor <successor>\"" % len(rows),
                 "said": "the read-back says %r" % said}]
    findings: List[Dict[str, Any]] = []
    undecided: List[str] = []
    for index, (row, line) in enumerate(zip(rows, heard), 1):
        head = "%s: principal %s, successor " % (str(row.get(wallet_key) or ""), str(row.get(principal_key) or ""))
        successor = str(row.get(successor_key) or "").strip()
        if not line.startswith(head) or (successor and line != head + successor):
            findings.append({"probe": "%s, row %d (%s)" % (probe, index, row.get(wallet_key)), "sent": row,
                             "expected": head + (successor or "<the estate's words for a successor not yet decided>"), "said": "the read-back says %r for this row" % line})
        elif not successor:
            undecided.append(line[len(head):])
    if undecided:
        findings.append({"probe": probe, "sent": None, "expected": None, "not_compared": True,
                         "said": "printed, not matched — for a successor not named the estate says %s" % ", ".join(sorted({repr(text) for text in undecided}))})
    return findings


def readback_provenance_note(interview_type: str, answers: Sequence[Tuple[str, Dict[str, Any], str, str]], lines: Sequence[Dict[str, Any]]) -> str:
    """
    Spec T12 §0: how many read-back lines this run answered and how many the book supplied, counted over the lines the
    estate speaks (the synthetic lines set aside). On a resumed interview the read-back carries the answers earlier runs
    gave, so the two counts show how much of the law being read back this run wrote and how much stood before it.
    """
    book = A.ANSWERS.get(interview_type, {})
    run_ids = {q for q, _, _, _ in answers}
    line_ids = [str(l.get("questionId")) for l in lines if not l.get("synthetic")]
    from_run = sum(1 for qid in line_ids if qid in run_ids)
    from_book = sum(1 for qid in line_ids if qid not in run_ids and qid in book)
    return "the %s read-back was checked against the book: %d line(s), %d this run answered and %d from the book" % (
        interview_type, from_run + from_book, from_run, from_book)


def audit_charter(interview_type: str, charter: Dict[str, Any], answers: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The compiled charter compared with the answers the read-back reflects: the figures, the rosters, the networks."""
    findings: List[Dict[str, Any]] = []

    def expect(probe: str, expected: Any, got: Any, sent: Any = None) -> None:
        if expected != got:
            findings.append({"probe": "charter (%s): %s" % (interview_type, probe), "sent": sent, "expected": json.dumps(expected, ensure_ascii=False),
                             "said": "the charter carries %s" % json.dumps(got, ensure_ascii=False)})

    choice = lambda qid: (answers.get(qid) or {}).get("choice")  # noqa: E731
    choices = lambda qid: list((answers.get(qid) or {}).get("choices") or [])  # noqa: E731
    text = lambda qid: str((answers.get(qid) or {}).get("text") or "").strip()  # noqa: E731
    entries = lambda qid: list((answers.get(qid) or {}).get("entries") or [])  # noqa: E731
    people = lambda qid: list((answers.get(qid) or {}).get("people") or [])  # noqa: E731
    cents = lambda qid: (answers.get(qid) or {}).get("cents") if qid in answers else None  # noqa: E731
    amounts = charter.get("amountsUsdCents") or {}
    if interview_type == "policy":
        expect("the name (A1)", text("A1"), charter.get("name"), text("A1"))
        expect("the release quorum (C10)", int(choice("C10")) if choice("C10") else None, charter.get("quorum"), choice("C10"))
        expect("the signers (C11)", people("C11"), charter.get("signers"), people("C11"))
        census = ["%s <%s>" % (e.get("name", "").strip(), e.get("email", "").strip()) if e.get("name", "").strip() else e.get("email", "").strip()
                  for e in entries("A8") if e.get("email", "").strip()]
        expect("the change approvers (A8's census)", census, charter.get("changeApprovers"), entries("A8"))
        recorded = sorted({"aeredium"} | {T.chain_id_for_name(c) for c in choices("C9")})  # Spec 106: the compiler writes the registry's id
        expect("the networks recorded (C9 plus Aeredium)", recorded, sorted(charter.get("recordedChains") or []), choices("C9"))
        expect("the preparer may release (C15)", None if choice("C15") is None else choice("C15") == "Yes", charter.get("requesterCountsAsSigner"), choice("C15"))
        expect("the destination rule (version 12 asks none)", None, charter.get("whitelistMode"))
        contact = next(({"name": e.get("name", "").strip(), "email": e.get("email", "").strip()} for e in entries("C18") if e.get("email", "").strip()), None)
        if contact:
            said = json.dumps(charter.get("securityContact"), ensure_ascii=False)
            if contact["email"] not in said:
                findings.append({"probe": "charter (policy): the security contact (C18)", "sent": contact, "expected": contact["email"], "said": "the charter carries %s" % said})
        if choice("C12"):
            governance = json.dumps(charter.get("mutationGovernance") or charter.get("changeQuorum") or charter.get("governance"), ensure_ascii=False)
            if choice("C12") not in governance:
                findings.append({"probe": "charter (policy): the change quorum (C12)", "sent": choice("C12"), "expected": "a change quorum of %s" % choice("C12"),
                                 "said": "the charter's governance carries %s" % governance})
        # Spec T11 — who approves a new payee (C11A), as onboardingcompiler.ts payeeApprovalOf reads the answer: the first answer is
        # C11's people at C10's count; the second the census (else C11's people) at C12's, or C12D's behind a Yes on C12A; the third
        # C11C's one person at one. The charter's record carries answer, roster ("Name <email>") and quorum, and S10 compares the three.
        c11a = choice("C11A")
        if c11a is not None:
            if c11a == A.PAYEE_APPROVAL_PAYMENT_APPROVERS:
                want: Any = {"answer": "payment_approvers", "roster": people("C11"), "quorum": int(choice("C10")) if choice("C10") else None}
            elif c11a == A.PAYEE_APPROVAL_CHANGE_APPROVERS:
                c12d = choice("C12D") if choice("C12A") == "Yes" else None
                count = c12d or choice("C12")
                want = {"answer": "change_approvers", "roster": census if census else people("C11"), "quorum": int(count) if count else None}
            else:
                cfo = next((e for e in entries("C11C") if str(e.get("email", "")).strip()), None)
                label = ("%s <%s>" % (cfo.get("name", "").strip(), cfo.get("email", "").strip()) if cfo.get("name", "").strip() else cfo.get("email", "").strip()) if cfo else None
                want = {"answer": "cfo", "roster": [label] if label else [], "quorum": 1}
            got = charter.get("payeeApproval")
            expect("who approves a new payee (C11A: the answer, its roster and its quorum)", want,
                   {k: got.get(k) for k in ("answer", "roster", "quorum")} if isinstance(got, dict) else got, c11a)
        # Spec T11 — may a payee be a venue's contract (C19): No compiles 'refused', Yes 'accepted' (venueContractsOf)
        c19 = choice("C19")
        if c19 is not None:
            expect("may a payee be a venue's contract (C19)", "refused" if c19 == A.VENUE_NO else "accepted", charter.get("payeeVenueContracts"), c19)
        # Spec T27 — the company's two ceilings (C2, C3; catalog version 15), as the compiler carries them: amountsUsdCents.denyCeiling and dailyTotal, in cents
        if "C2" in answers or "C3" in answers:
            expect("the company ceiling (C2) and the daily total (C3), in cents", {"denyCeiling": cents("C2"), "dailyTotal": cents("C3")},
                   {"denyCeiling": amounts.get("denyCeiling"), "dailyTotal": amounts.get("dailyTotal")}, {"C2": cents("C2"), "C3": cents("C3")})
        # Spec T32 — the Bitcoin holding (C9B; catalog version 20), as the estate's Spec AER360-BTC-1 §1 says the compiler writes it: Yes writes
        # heldNetworks ['bitcoin'], and ['bitcoin-testnet'] where the charter is compiled for a sandbox estate; No writes no such field. Held to
        # nothing where the Policy Interview never asked C9B. A charter that states no realm is admitted either row.
        c9b = choice(A.HOLD_BITCOIN_QUESTION_ID)
        if c9b is not None:
            held_got = charter.get(T.HELD_NETWORKS_FIELD)
            if c9b != A.HOLD_BITCOIN_YES:
                held_want: Any = None
            elif isinstance(charter.get("realm"), str) and charter.get("realm"):
                held_want = [T.bitcoin_network_for_realm(charter.get("realm"))]
            else:
                held_want = held_got if held_got in ([T.BITCOIN_CHAIN], [T.BITCOIN_TESTNET_CHAIN]) else [T.BITCOIN_CHAIN]
            expect("the networks held (C9B)", held_want, held_got, c9b)
    else:
        expect("the name (WN)", text("WN"), charter.get("name"), text("WN"))
        expect("the purpose (W1)", choice("W1"), charter.get("purpose"), choice("W1"))
        expect("the release quorum (WQ)", int(choice("WQ")) if choice("WQ") else None, charter.get("quorum"), choice("WQ"))
        signers = ["%s <%s>" % (e.get("name", "").strip(), e.get("email", "").strip()) if e.get("name", "").strip() else e.get("email", "").strip()
                   for e in entries("WA1") if e.get("email", "").strip()]
        # Spec T11 — WO2's third party is a signer beside WA1's people, once by email (onboardingcompiler.ts: "a person named at both
        # WA1 and WO2 holds one seat, not two"), spoken as full name and surname (personLabel)
        third = next((e for e in entries("WO2") if str(e.get("email", "")).strip()), None)
        if third is not None:
            third_email = str(third.get("email")).strip()
            if not any(str(e.get("email", "")).strip().lower() == third_email.lower() for e in entries("WA1")):
                label = " ".join(part for part in (str(third.get("name", "")).strip(), str(third.get("surname", "")).strip()) if part)
                signers.append("%s <%s>" % (label, third_email) if label else third_email)
        expect("the signers (WA1, and WO2's third party once)" if third is not None else "the signers (WA1)", signers, charter.get("signers"),
               {"WA1": entries("WA1"), "WO2": entries("WO2")} if third is not None else entries("WA1"))
        purpose = choice("W1") or ""
        # Spec T11 — the wallet's people and tiers (WO1, WO3, WO4), as the compiler records them (readWalletPeople): the holder by
        # person with the title W1 decides (holderTitleFor: the Principal of a customer's account, the Officer of every other
        # wallet), or by no one; and the two figures, WO3 null for a wallet held by no one because it is not asked
        wo1 = answers.get("WO1")
        if isinstance(wo1, dict):
            if wo1.get("choice") == A.HOLDER_PERSON:
                person = wo1.get("person") or {}
                holder: Any = {"held": "by_person", "name": str(person.get("name", "")).strip(), "email": str(person.get("email", "")).strip(),
                               "title": "Principal" if purpose == A.CUSTOMER else "Officer"}
            else:
                holder = {"held": "by_no_one"}
            expect("who holds this wallet (WO1)", holder, charter.get("holder"), wo1)
        if "WO4" in answers:
            tiers = charter.get("signingTiers") if isinstance(charter.get("signingTiers"), dict) else {}
            expect("the holder's own figure (WO3)", cents("WO3"), tiers.get("holderAloneUpToCents"), cents("WO3"))
            expect("the two-signature figure (WO4)", cents("WO4"), tiers.get("twoSignaturesUpToCents"), cents("WO4"))
        if purpose.startswith("Operations") or purpose.startswith("Something else"):
            expect("the per-payment hold (O2)", cents("O2"), amounts.get("holdOverPerTx"), cents("O2"))
            expect("the daily figure (O1)", cents("O1"), amounts.get("dailyTotal"), cents("O1"))
            modes = {"Yes": "hold_non_listed", "List only": "allow_only", "Anyone, freely": "none"}
            expect("the destination rule (O3)", modes.get(choice("O3") or "", None), charter.get("whitelistMode"), choice("O3"))
            expect("no deny ceiling in the operations dialect", None, amounts.get("denyCeiling"))
        if purpose.startswith("Treasury"):
            expect("the treasury ceiling (T1)", cents("T1"), amounts.get("denyCeiling"), cents("T1"))
        expect("the submitter may approve (WA2)", A.WA2_YES == choice("WA2") if choice("WA2") in (A.WA2_YES, A.WA2_NO) else None,
               charter.get("requesterCountsAsSigner"), choice("WA2"))
        recorded = sorted({"aeredium"} | {T.chain_id_for_name(c) for c in choices("X1")})
        if "X1" in answers:
            expect("the networks recorded (X1 plus Aeredium)", recorded, sorted(charter.get("recordedChains") or []), choices("X1"))
    if charter.get("realm") == A.SANDBOX_REALM and isinstance(charter.get("allowedChains"), list) and isinstance(charter.get("recordedChains"), list):
        # Spec T35 (the estate's Spec AER360-ONE-1a, item 4, read at 096ae1c9): the compiled set of an estate in limited mode is the deployment's own
        # test set and then the networks the charter records, "nothing written that the charter does not say" — so every recorded network is among
        # the allowed. Until this spec the auditor held the opposite, the law before 15 November 2026 (a charter of the stored realm `sandbox`
        # naming none of its own networks among the allowed), and would have called today's estate wrong for doing what its specification says.
        allowed = [str(c).lower() for c in charter.get("allowedChains") or []]
        recorded_all = [str(c).lower() for c in charter.get("recordedChains") or []]
        left_out = [c for c in recorded_all if c not in allowed]
        if left_out:
            findings.append({"probe": "charter (%s): a network the charter records and does not allow" % interview_type, "sent": recorded_all,
                             "expected": "allowedChains carrying every network the charter records (%s) beside the deployment's own test set (Spec AER360-ONE-1a)" % ", ".join(recorded_all),
                             "said": "allowedChains %s, without %s" % (allowed, ", ".join(left_out))})
    return findings


def audit_bitcoin_named(lines: Sequence[Dict[str, Any]], charter: Optional[Dict[str, Any]], sandbox: bool,
                        question: Optional[Dict[str, Any]] = None) -> Tuple[List[Dict[str, Any]], List[str], Optional[bool]]:
    """
    Spec T32 item 2 (S3b): bitcoin named in the charter as the estate's Spec AER360-BTC-1 words it, held on what S3 read.

    The question (§1; Finding 8 for the note; §7 says the manual's chapter 4 and Reference A carry the same words): where the page that served
    C9B was recorded, its prompt, its options where it lists them and its note where it carries one are the specification's, byte for byte. The
    read-back: a line for C9B headed by the specification's prompt and answered as the book answers it; and, beside a Yes, a line saying what the
    answer does — the specification gives that sentence's sense (holdBitcoinReadbackSentence: a sandbox estate is told of its test network address,
    a live one that its answer is kept and its address opens later) and not its words, so it is quoted for a person and held only to what the
    specification says no sentence says (BITCOIN_NEVER_SAID). The compiled charter, where this run holds one: heldNetworks ['bitcoin-testnet'] for a
    sandbox estate and ['bitcoin'] for a live one, recordedHeldNetworks ['bitcoin'] beside it (judged on a live charter only where it is
    present), and neither row among allowedChains or recordedChains. Returns the findings ({probe, sent, expected, said}), the words for the
    station's line, and whether the charter names bitcoin (None where no charter was compared).
    """
    findings: List[Dict[str, Any]] = []
    said: List[str] = []
    qid = A.HOLD_BITCOIN_QUESTION_ID
    yes = A.POLICY_ANSWERS[qid]["choice"]

    def differ(probe: str, expected: str, got: str, sent: Any = None) -> None:
        findings.append({"probe": "the charter names bitcoin: %s" % probe, "sent": sent, "expected": expected, "said": got})

    if isinstance(question, dict):
        before = len(findings)
        if str(question.get("prompt")) != A.HOLD_BITCOIN_PROMPT:
            differ("the question's words", "the specification's (section 1): %r" % A.HOLD_BITCOIN_PROMPT, "the estate asks %r" % (question.get("prompt"),))
        options = question.get("options")
        if isinstance(options, list) and [str(o) for o in options] != list(A.HOLD_BITCOIN_OPTIONS):
            differ("the question's options", "the specification's (section 1): %s" % " and ".join(A.HOLD_BITCOIN_OPTIONS), "the estate offers %s" % json.dumps(options, ensure_ascii=False))
        note = question.get("note")
        noted = isinstance(note, str) and bool(note.strip())
        if noted and note.strip() != A.HOLD_BITCOIN_NOTE:
            differ("the question's note", "the specification's (Finding 8): %r" % A.HOLD_BITCOIN_NOTE, "the estate's note says %r" % (note,))
        if len(findings) == before:
            said.append("the estate asked %s in the specification's words%s" % (qid, ", its note among them" if noted else "; the page carries no note the harness can read"))
        else:
            said.append("the estate's page for %s differs from the specification's words" % qid)
    at = next((i for i, l in enumerate(lines) if str(l.get("questionId")) == qid and not l.get("synthetic")), None)
    if at is None:
        differ("the read-back's line for %s" % qid, "a line for %s, which the book answers %r" % (qid, yes), "the read-back carries no line for %s" % qid)
        said.append("the read-back carries no line for %s" % qid)
    else:
        line = lines[at]
        if str(line.get("prompt")) != A.HOLD_BITCOIN_PROMPT:
            differ("the question's words on the read-back", "the specification's (section 1): %r" % A.HOLD_BITCOIN_PROMPT, "the read-back heads the line %r" % (line.get("prompt"),))
        spoken = str(line.get("spoken"))
        if spoken != yes:
            differ("the answer read back", "%r, as the book answers %s" % (yes, qid), "the read-back says %r" % spoken, A.POLICY_ANSWERS[qid])
        beside: List[Dict[str, Any]] = []
        for l in lines[at + 1:]:
            if not l.get("synthetic"):
                break
            beside.append(l)
        if spoken == yes and not beside:
            differ("what the read-back says beside a Yes",
                   "the specification (section 1; Finding 8, holdBitcoinReadbackSentence): beside a Yes the read-back says what the answer does",
                   "the read-back carries no line beside %s's" % qid)
        for l in beside:
            words = str(l.get("spoken"))
            for never in T.BITCOIN_NEVER_SAID:
                if never in words.lower():
                    differ("what the read-back says beside a Yes", "the specification (Finding 8): no sentence says %r" % never,
                           "the read-back's %s line says %r" % (l.get("questionId"), words))
        said.append("the read-back says %s: %r%s" % (qid, spoken, ("; beside it, quoted for a person because the specification gives this sentence's sense and not its "
                                                                   "words: %s" % " | ".join("\"%s\"" % str(l.get("spoken")) for l in beside)) if beside else "; and nothing beside it"))
    named: Optional[bool] = None
    if charter is None:
        said.append("this run holds no compiled charter (the compile answered none), so %s was not compared here" % T.HELD_NETWORKS_FIELD)
    else:
        row = T.BITCOIN_TESTNET_CHAIN if sandbox else T.BITCOIN_CHAIN
        held = charter.get(T.HELD_NETWORKS_FIELD)
        recorded = charter.get(T.RECORDED_HELD_NETWORKS_FIELD)
        named = held == [row]
        if not named:
            differ("%s in the compiled charter" % T.HELD_NETWORKS_FIELD,
                   "the specification (section 1): %s on the charter of a %s estate that answered Yes" % (json.dumps([row]), "sandbox" if sandbox else "live"),
                   "the charter carries %s %s" % (T.HELD_NETWORKS_FIELD, json.dumps(held, ensure_ascii=False)))
        if (sandbox or recorded is not None) and recorded != [T.BITCOIN_CHAIN]:
            differ("%s in the compiled charter" % T.RECORDED_HELD_NETWORKS_FIELD,
                   "the specification (section 1): %s beside it, the live-day intent" % json.dumps([T.BITCOIN_CHAIN]),
                   "the charter carries %s %s" % (T.RECORDED_HELD_NETWORKS_FIELD, json.dumps(recorded, ensure_ascii=False)))
        among: List[str] = []
        for field in ("allowedChains", "recordedChains"):
            crossed = [str(c) for c in (charter.get(field) or []) if T.is_bitcoin_chain(c)]
            if crossed:
                among.append("%s among %s" % (", ".join(crossed), field))
                differ("a Bitcoin row among %s" % field, "the specification (section 1): nothing is added to allowedChains or recordedChains — bitcoin is held, not paid",
                       "the charter's %s carries %s" % (field, ", ".join(crossed)))
        said.append("the compiled charter of this %s estate carries %s %s and %s %s, and %s" % (
            "sandbox" if sandbox else "live", T.HELD_NETWORKS_FIELD, json.dumps(held, ensure_ascii=False), T.RECORDED_HELD_NETWORKS_FIELD,
            json.dumps(recorded, ensure_ascii=False), ("a Bitcoin row where none belongs: %s" % "; ".join(among)) if among else "no Bitcoin row among allowedChains or recordedChains"))
    return findings, said, named


def _whole(value: Any) -> Optional[int]:
    """A figure of smallest units as the estate's views carry one — a whole number in a string, or as a number — else None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    return int(value) if isinstance(value, str) and INTEGER_TEXT.match(value) else None


def audit_holdings(view: Dict[str, Any], register_rows: Sequence[Dict[str, Any]], stored_realm: Any) -> Tuple[List[Dict[str, str]], List[str]]:
    """
    Spec T35 group 5: the Holdings read (GET /v1/aer360/holdings) held to the estate's Spec AER360-HOLD-1 and to the view it is typed by
    (packages/shared/src/wire.ts at 096ae1c9: Aer360HoldingsView, HoldingsGroupView, HoldingsLineView, HoldingsWalletView). Pure: the view, the
    register's rows and the stored value of the estate's realm in; the findings and the station's words out. What is held:

      the close it states   closeDate and asOf where a close has completed and no sentence for an absence; with no completed close, the one
                            sentence routes/aer360.ts says, no line and no figure — and nothing more is held to anything.
      the heading           the estate's own wallets stand under the group `estate`, headed "Wallets of this estate"; a later heading is one
                            more group and is not a fault.
      each line             one asset on one network. Its total is the sum of its wallets' amounts "to the last unit"; "a line gives a total
                            only where every balance behind it was read" (a wallet not read, and the line gives no number; its count of unread
                            wallets is the number of them); "and a worth only where every one of them was priced", the worth the sum of theirs;
                            a total with no worth says why; a line names no asset only where a wallet behind it could not be read.
      their order           "largest worth first; a line with no worth after those with one, and a line with no total last".
      the wallets           each wallet under a line is one the register lists: nothing of another estate's stands under a line of this one.
      the realm             the stored value of the realm every figure belongs to is this estate's own.

    The figures are the close's, never today's: the page says so in one sentence, and the harness compares none of them with a balance it read
    after its payments. A wallet created after the close is counted at the next one, so a register row under no line is said and is no fault.
    """
    problems: List[Dict[str, str]] = []
    said: List[str] = []

    def problem(probe: str, expected: str, heard: str) -> None:
        problems.append({"probe": "holdings: %s" % probe, "expected": expected, "said": heard})

    groups = [g for g in (view.get("groups") or []) if isinstance(g, dict)]
    close_date, as_of, absence = view.get("closeDate"), view.get("asOf"), view.get("absence")
    if isinstance(stored_realm, str) and stored_realm and view.get("realm") != stored_realm:
        problem("the realm the figures belong to", "the stored value of this estate's realm, %s" % stored_realm, "the read answers realm %s" % json.dumps(view.get("realm")))
    if close_date is None:
        if absence != T.HOLDINGS_NO_CLOSE_SENTENCE:
            problem("the sentence for no completed close", "closeDate null with the sentence \"%s\" (routes/aer360.ts)" % T.HOLDINGS_NO_CLOSE_SENTENCE,
                    "closeDate null and absence %s" % json.dumps(absence, ensure_ascii=False))
        if any((g.get("lines") or []) for g in groups):
            problem("lines shown with no completed close", "no line and no figure where no close has completed", "%d group(s) carry lines" % sum(1 for g in groups if g.get("lines")))
        said.append("the Holdings read states no completed close (%s), so it shows no line and no figure, and no figure was held to anything" % (
            json.dumps(absence, ensure_ascii=False) if absence is not None else "and no sentence for its absence"))
        return problems, said
    if absence is not None:
        problem("a sentence for an absence beside a close", "absence null where a close has completed", "closeDate %s and absence %s" % (close_date, json.dumps(absence, ensure_ascii=False)))
    if not (isinstance(as_of, str) and as_of):
        problem("the moment the close is as of", "asOf, the moment the close of %s is as of" % close_date, "asOf %s" % json.dumps(as_of))
    estate = next((g for g in groups if g.get("key") == T.HOLDINGS_ESTATE_GROUP), None)
    if estate is None:
        problem("the estate's own heading", "a group `%s`, headed \"%s\"" % (T.HOLDINGS_ESTATE_GROUP, T.HOLDINGS_OF_THIS_ESTATE),
                "the read's groups are %s" % (json.dumps([g.get("key") for g in groups], ensure_ascii=False)))
    elif estate.get("heading") != T.HOLDINGS_OF_THIS_ESTATE:
        problem("the estate's own heading", "\"%s\"" % T.HOLDINGS_OF_THIS_ESTATE, "the group `%s` is headed %s" % (T.HOLDINGS_ESTATE_GROUP, json.dumps(estate.get("heading"), ensure_ascii=False)))
    listed = {str(r.get("walletId")) for r in register_rows if isinstance(r, dict) and r.get("walletId")}
    not_placed = view.get("unreadNotPlaced") is True
    seen: set = set()
    line_words: List[str] = []
    for group in groups:
        rank_before: Optional[Tuple[int, int]] = None
        for line in [l for l in (group.get("lines") or []) if isinstance(l, dict)]:
            name = "%s on %s" % (line.get("asset") or "an asset not named", line.get("networkName") or line.get("network"))
            wallets = [w for w in (line.get("wallets") or []) if isinstance(w, dict)]
            total, worth = _whole(line.get("totalMinor")), _whole(line.get("worthBaseMinor"))
            unread = [w for w in wallets if w.get("amountMinor") is None]
            count = line.get("unreadWalletCount")
            if line.get("totalMinor") is not None and total is None:
                problem("a total that is no whole number: %s" % name, "totalMinor a whole number of the asset's smallest unit, or null", "totalMinor %s" % json.dumps(line.get("totalMinor")))
            if total is not None:
                if unread or not_placed:
                    problem("a total beside a balance that was not read: %s" % name, "no number: a line gives a total only where every balance behind it was read",
                            "totalMinor %d with %d wallet(s) not read%s" % (total, len(unread), " and unreadNotPlaced true" if not_placed else ""))
                else:
                    amounts = [_whole(w.get("amountMinor")) for w in wallets]
                    if any(a is None for a in amounts) or sum(a for a in amounts if a is not None) != total:
                        problem("a total that is not the sum of its wallets: %s" % name, "the wallets' amounts summing to the line to the last unit (%d)" % total,
                                "the wallets under it carry %s" % json.dumps([w.get("amountMinor") for w in wallets]))
            elif line.get("totalMinor") is None and not unread and not not_placed and not (isinstance(count, int) and count > 0):
                problem("no total though no balance is said unread: %s" % name, "a total: every balance behind the line was read",
                        "totalMinor null, unreadWalletCount %s, and no wallet under it is said not read" % json.dumps(count))
            if isinstance(count, int) and not isinstance(count, bool) and count != len(unread):
                problem("the count of wallets not read: %s" % name, "unreadWalletCount the number of wallets under the line whose balance was not read (%d)" % len(unread),
                        "unreadWalletCount %d" % count)
            if worth is not None:
                worths = [_whole(w.get("worthBaseMinor")) for w in wallets]
                if total is None:
                    problem("a worth with no total: %s" % name, "no worth where there is no total", "worthBaseMinor %d and totalMinor null" % worth)
                elif any(x is None for x in worths) or sum(x for x in worths if x is not None) != worth:
                    problem("a worth that is not the sum of its wallets' worth: %s" % name, "a worth only where every amount behind the line was priced, the sum of theirs (%d)" % worth,
                            "the wallets under it carry %s" % json.dumps([w.get("worthBaseMinor") for w in wallets]))
            elif total is not None and not (isinstance(line.get("unpricedReason"), str) and line["unpricedReason"].strip()):
                problem("a total with no worth and no reason: %s" % name, "a worth, or the reason the line carries none (unpricedReason)", "worthBaseMinor null and unpricedReason %s" % json.dumps(line.get("unpricedReason")))
            if line.get("asset") is None and not unread and not not_placed:
                problem("a line that names no asset though every balance behind it was read", "an asset: a line names none only where a wallet on its network could not be read",
                        "the line on %s names no asset and no wallet under it is said not read" % (line.get("networkName") or line.get("network")))
            for wallet in wallets:
                seen.add(str(wallet.get("walletId")))
                if listed and str(wallet.get("walletId")) not in listed:
                    problem("a wallet under a line that the register does not list: %s" % name, "every wallet under a line one of this estate's own, as its register lists them",
                            "wallet %s %s (%s) stands under the line and the register lists no such wallet" % (wallet.get("walletNumber"), wallet.get("name"), wallet.get("walletId")))
            rank = (0, -worth) if worth is not None else ((1, 0) if total is not None else (2, 0))
            if rank_before is not None and rank < rank_before:
                problem("the order of the lines: %s" % name, "largest worth first; a line with no worth after those with one, and a line with no total last",
                        "this line (worth %s, total %s) stands after one that should follow it" % (json.dumps(line.get("worthBaseMinor")), json.dumps(line.get("totalMinor"))))
            rank_before = rank
            line_words.append("%s: %s in %d wallet(s)%s" % (
                name, ("total %d" % total) if total is not None else "no total (%d wallet(s) not read)" % len(unread), len(wallets),
                (", worth %d %s minor" % (worth, view.get("baseCurrency"))) if worth is not None else ""))
    under_no_line = sorted(listed - seen)
    said.append("the Holdings read states the close of %s (as of %s), in the realm whose stored value is %s; %d line(s) under %d heading(s) — %s" % (
        close_date, as_of, json.dumps(view.get("realm")), len(line_words), len(groups), "; ".join(line_words) or "no line"))
    said.append("the figures are the close's own and not today's; %s" % (
        ("%d wallet(s) the register lists stand under no line of this close (a wallet created after a close is counted at the next one)" % len(under_no_line))
        if under_no_line else "every wallet the register lists stands under a line"))
    if not_placed:
        said.append("the close could not read some wallets and does not say which (unreadNotPlaced), so no line gives a total")
    return problems, said


def audit_actions(view: Dict[str, Any], trail: Sequence[Dict[str, Any]], table: Dict[str, Any], began: Optional[_dt.datetime]) -> Tuple[List[Dict[str, str]], Dict[str, Any]]:
    """
    Spec T35 group 5: the Actions page's read (GET /v1/actions) held to the estate's own table of words (aer360_actions; Spec AER360-TRAIL-1).
    Pure: the page's answer, the trail's rows, the table and the moment the run began in; the findings and the counts out. An act on the
    page carries the trail's own id of its row (actions.ts ActionView.id, "what the file names as audit_id") and never its kind, so each act
    is told by that id on the trail the page is read from, and then held to its kind's row of the table: its label, its sentence, its group
    and where it stands in its request, word for word. A kind the table marks the machinery's own is not shown, and one standing on the page
    is a finding. A KIND WITH NO WORDS IS A FINDING: an act of this run whose kind the table does not know, on the page or only on the trail.
    The acts of this run are the trail's rows written at or after the run began. Those of kinds the page shows that do not stand on the page
    read — the first page, newest first — are counted beyond it and not read, and are no finding; none of them standing on a first page that
    is read newest first is one.
    """
    problems: List[Dict[str, str]] = []
    by_id = {str(r.get("audit_id")): r for r in trail if isinstance(r, dict) and r.get("audit_id")}

    def of_this_run(row: Dict[str, Any]) -> bool:
        at = instant_of(row.get("at"))
        return began is not None and at is not None and at >= began

    run_rows = [r for r in by_id.values() if of_this_run(r)]
    unknown = sorted({str(r.get("action")) for r in run_rows if str(r.get("action")) not in table})
    for kind in unknown:
        problems.append({"probe": "actions: a kind with no words (%s)" % kind,
                         "expected": "a row of the estate's table for every kind its trail can hold: shown, with its words, or the machinery's own (%s)" % ACT.ACTIONS_SOURCE,
                         "said": "this run's trail holds %d act(s) of the kind %s, which the table does not know" % (sum(1 for r in run_rows if str(r.get("action")) == kind), kind)})
    shown_of_run = {str(r.get("audit_id")) for r in run_rows if table.get(str(r.get("action"))) is not None}
    machinery_of_run = sum(1 for r in run_rows if str(r.get("action")) in table and table[str(r.get("action"))] is None)
    requests = [q for q in (view.get("requests") or []) if isinstance(q, dict)]
    acts = [a for q in requests for a in (q.get("acts") or []) if isinstance(a, dict)]
    held = 0
    found_of_run: set = set()
    kinds_found: List[str] = []
    for act in acts:
        row = by_id.get(str(act.get("id")))
        if row is None:
            continue  # an act the trail's read does not carry by that id (written after the read, or beyond its bound): told by nothing, judged by nothing
        kind = str(row.get("action"))
        if kind not in table:
            if kind not in unknown:
                problems.append({"probe": "actions: a kind with no words (%s)" % kind, "expected": "a row of the estate's table for the kind (%s)" % ACT.ACTIONS_SOURCE,
                                 "said": "the page shows the act %s as %s, and the table does not know its kind" % (act.get("id"), json.dumps(act.get("label"), ensure_ascii=False))})
            continue
        words = table[kind]
        if words is None:
            problems.append({"probe": "actions: an act of the machinery's own shown on the page (%s)" % kind,
                             "expected": "not shown: the table marks the kind the machinery's own, kept on the trail and not on the page",
                             "said": "the page shows the act %s as %s" % (act.get("id"), json.dumps(act.get("label"), ensure_ascii=False))})
            continue
        group, part, label, sentence = words[0], words[1], words[2], words[3]
        for field, want in (("label", label), ("sentence", sentence), ("group", group), ("part", part)):
            if act.get(field) != want:
                problems.append({"probe": "actions: the %s of the kind %s" % (field, kind), "expected": json.dumps(want, ensure_ascii=False),
                                 "said": "the page says %s for the act %s" % (json.dumps(act.get(field), ensure_ascii=False), act.get("id"))})
        held += 1
        if of_this_run(row):
            found_of_run.add(str(act.get("id")))
            if kind not in kinds_found:
                kinds_found.append(kind)
    if shown_of_run and not found_of_run and acts:
        problems.append({"probe": "actions: none of this run's acts on the first page", "expected": "requests newest first, so the newest acts of the estate — this run's — stand on the first page",
                         "said": "the trail holds %d act(s) of this run of kinds the page shows, and none of the %d act(s) on the first page is one of them" % (len(shown_of_run), len(acts))})
    counts = {"requests": len(requests), "acts": len(acts), "held": held, "shown_of_run": len(shown_of_run), "found_of_run": len(found_of_run),
              "beyond": len(shown_of_run - found_of_run), "machinery_of_run": machinery_of_run, "unknown": unknown, "kinds_found": kinds_found}
    return problems, counts


def audit_journey(journey: Dict[str, Any], registers: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The journey's stage compared with what the registers hold."""
    findings: List[Dict[str, Any]] = []
    stages = {str(s.get("id")): s for s in journey.get("stages") or []}
    done = lambda sid: bool((stages.get(sid) or {}).get("done"))  # noqa: E731

    def mismatch(probe: str, expected: str, said: str) -> None:
        findings.append({"probe": "journey: %s" % probe, "sent": None, "expected": expected, "said": said})

    stands = registers.get("charter_stands_written")
    if stands is not None and stands != done("policy_interview"):
        mismatch("stage 1 against the charter's standing", "stage 1 done exactly when GET /v1/onboarding/charter stands written (%s)" % stands,
                 "stage 1 done %s" % done("policy_interview"))
    if registers.get("account_compiled") and not done("first_wallet_account"):
        mismatch("stage 2 against the wallet account interview", "stage 2 done: the wallet account's charter compiled in this run", "stage 2 done False")
    payees, sets = registers.get("payees"), registers.get("sets")
    if payees is not None and sets is not None:
        worked = payees > 0 and sets > 0
        if worked != done("working_the_sandbox"):
            mismatch("stage 3 against the payees and runs registers", "stage 3 done exactly when a payee and a run exist (%d payee(s), %d run(s))" % (payees, sets),
                     "stage 3 done %s" % done("working_the_sandbox"))
    flags = [done(sid) for sid in JOURNEY_STAGE_IDS]
    last = max([i + 1 for i, f in enumerate(flags) if f] or [0])
    expected_current = min(JOURNEY_STAGE_COUNT, last + 1)
    current = journey.get("currentStage")
    if current is not None and current != expected_current:
        mismatch("the current stage against the stages done", "currentStage %d (one past the last stage done)" % expected_current, "currentStage %s with done %s" % (current, flags))
    if journey.get("stageCount") != JOURNEY_STAGE_COUNT:
        mismatch("the stage count", "stageCount %d" % JOURNEY_STAGE_COUNT, "stageCount %s" % journey.get("stageCount"))
    return findings


MONEY_KEY = re.compile(r"(Minor|Cents|cents|amountMinor|Bps)$")
INTEGER_TEXT = re.compile(r"^-?\d+$")
# Spec T26 §3.2: the set's ceiling in the gas gate's own evidence sentence where the gate admits the set (execution.ts gasAccountPreflight:
# "gas account: US$<available> available; this set needs at most US$<ceiling> of gas over <n> payment(s)"; formatUsdCents groups nothing)
CEILING_IN_EVIDENCE = re.compile(r"this set needs at most US\$(\d+)\.(\d{2}) of gas")


def audit_money(calls: Sequence[Call]) -> List[Dict[str, Any]]:
    """
    Every money figure the server returned, checked against the minor-unit law (money.ts): an integer of minor units, never a float. A string
    of digits, as every road of the estate spoke it until Spec 104; or a JSON integer, as Spec 104's gas roads speak cents (routes/gas.ts,
    availableUsdCents) — exact either way, so neither is a finding (Spec T14). A float, or a string that is not an integer, is.
    """
    findings: List[Dict[str, Any]] = []
    seen: set = set()

    def walk(value: Any, path: str, call: Call) -> None:
        if isinstance(value, dict):
            for key, inner in value.items():
                here = "%s.%s" % (path, key) if path else str(key)
                scalar = not isinstance(inner, (dict, list))
                if scalar and MONEY_KEY.search(str(key)) and str(key) not in ("baseDecimals", "assetDecimals", "currencyDecimals"):
                    if inner is not None and not ((isinstance(inner, str) and INTEGER_TEXT.match(inner)) or (isinstance(inner, int) and not isinstance(inner, bool))):
                        mark = ("law", call.route, here)
                        if mark not in seen:
                            seen.add(mark)
                            findings.append({"probe": "minor-unit law at %s (%s)" % (here, call.route), "sent": None,
                                             "expected": "an integer of minor units, as a string or a JSON integer", "said": "the server returned %r (%s)" % (inner, type(inner).__name__)})
                if isinstance(inner, float):
                    mark = ("float", call.route, here)
                    if mark not in seen:
                        seen.add(mark)
                        findings.append({"probe": "a float at %s (%s)" % (here, call.route), "sent": None, "expected": "no float anywhere downstream of money.ts",
                                         "said": "the server returned the float %r" % inner})
                walk(inner, here, call)
        elif isinstance(value, list):
            for index, inner in enumerate(value):
                walk(inner, "%s[%d]" % (path, index), call)

    for call in calls:
        if call.outside:
            continue  # Spec T13: the chain's RPC and the faucet answer in their own shapes; the minor-unit law is the estate's
        try:
            body = json.loads(call.text) if call.text.strip() else None
        except ValueError:
            continue
        walk(body, "", call)
    return findings


def refusal_without_why(status: int, text: str) -> Optional[str]:
    """Rule 13: a refusal names what happened and who refused. Returns the fault, or None for a refusal that says why."""
    if status < 400:
        return None
    try:
        body = json.loads(text) if text.strip() else None
    except ValueError:
        body = None
    error = body.get("error") if isinstance(body, dict) else None
    if not isinstance(error, dict):
        return "no refusal body: HTTP %d with %r" % (status, text[:120])
    code = error.get("code")
    message = str(error.get("message") or "").strip()
    if not code or not message:
        return "a refusal with no code or no sentence: %s" % json.dumps(error)[:200]
    if code == "INTERNAL_ERROR":
        return "INTERNAL_ERROR: the sentence this house says when it has no words"
    lowered = message.lower()
    for phrase in GENERIC_REFUSAL_PHRASES:
        if phrase in lowered:
            return "a generic sentence (%r) on a %d" % (phrase, status)
    return None


def audit_refusals(calls: Sequence[Call]) -> List[Dict[str, Any]]:
    """Every refusal met in S1 to S9, checked for Rule 13. S10 and S11 judge their own refusals."""
    findings: List[Dict[str, Any]] = []
    for call in calls:
        if call.station in ("S10", "S11") or call.status < 400 or call.outside:
            continue  # an outside call (Spec T13: the RPC, the faucet) is reported verbatim where it was made, never judged as the estate's
        why = refusal_without_why(call.status, call.text)
        if why:
            findings.append({"probe": "Rule 13 at %s (%s)" % (call.route, call.station), "sent": call.sent, "expected": "a refusal that names what happened and who refused",
                             "said": "%s — %s" % (why, call.text[:300])})
    return findings


def audit_people(register: Optional[Dict[str, Any]], minted: Sequence[Dict[str, Any]], credentials: Dict[str, Optional[str]],
                 founder_key: str = A.FOUNDER, retired: Sequence[Dict[str, Any]] = ()) -> List[Dict[str, Any]]:
    """
    The People register compared with the invitations sent, and the credentials the sessions carry.

    Spec T10 §3: the audit also asserts, after S4, that the sessions carry distinct credential ids and none but the founder's
    is the founder's, and says so when they do — an entry with `note` is a fact for S10 to report, not a finding, so the
    closing table can say the finding closed. And it reads the register's Spec 91 marker, `sharesCredentialWith` (spoken on
    the People screen as "shares a credential with …; invite them again to give them their own"), for each of the harness's
    people: expected absent after the re-invitation, and a finding where it stands. The founder's row is the one marker the
    harness expects: the passkeys it retired (`retired`, each with its label and the credential it enrolled) still speak for
    the founder's credential at the estate, which does nothing to them by itself (Spec 91, item 4), so a marker naming exactly
    those labels is reported and not a finding — any other name on it is.
    """
    findings: List[Dict[str, Any]] = []
    if register is None:
        return findings
    all_rows = [r for r in register.get("invites") or [] if isinstance(r, dict)]
    rows = {str(r.get("id")): r for r in all_rows}
    for m in minted:
        invite = m["invite"]
        row = rows.get(str(invite.get("id")))
        probe = "people register: the invitation of %s" % A.PEOPLE[m["person"]].name
        if row is None:
            findings.append({"probe": probe, "sent": invite, "expected": "a row in the register", "said": "the register has no row for invitation %s" % invite.get("id")})
            continue
        for field in ("displayName", "email", "role"):
            if str(row.get(field)) != str(invite.get(field)):
                findings.append({"probe": probe + " (%s)" % field, "sent": invite.get(field), "expected": str(invite.get(field)), "said": "the register says %r" % row.get(field)})
        if credentials.get(m["person"]) and row.get("state") != "redeemed":
            findings.append({"probe": probe + " (state)", "sent": invite, "expected": "redeemed: the person signed in with the passkey this invitation enrolled",
                             "said": "the register says %r" % row.get("state")})
    held = {k: v for k, v in credentials.items() if v}
    distinct = set(held.values())
    founder_credential = held.get(founder_key)
    if len(held) > 1 and len(distinct) < len(held):
        by_credential: Dict[str, List[str]] = {}
        for k, v in held.items():
            by_credential.setdefault(str(v), []).append(A.PEOPLE[k].name)
        shared = {last4(c): names for c, names in by_credential.items() if len(names) > 1}
        said = "the sessions carry %d distinct credential id(s) for %d people: %s" % (len(distinct), len(held), json.dumps(shared, ensure_ascii=False))
        if founder_credential and len(by_credential.get(str(founder_credential), [])) > 1:
            said += "; %s is the founder's credential" % last4(founder_credential)
        findings.append({"probe": "people register: one credential for several people", "sent": None,
                         "expected": "one credential id per person, so the register and every approval can tell them apart",
                         "said": said})
    elif held:
        each = ", ".join("%s %s" % (A.PEOPLE[k].name, last4(v)) for k, v in held.items())
        if founder_credential is None:
            said = "the %d session(s) carry %d distinct credential id(s) (%s); the founder has no session, so whether any is the founder's was not checked" % (len(held), len(distinct), each)
        else:
            said = "the %d session(s) carry %d distinct credential id(s), and only the founder's own is the founder's %s: %s" % (len(held), len(distinct), last4(founder_credential), each)
        findings.append({"note": True, "probe": "people register: one credential per person", "said": said})
    # The register's Spec 91 marker, for each of the harness's people.
    with_field = [r for r in all_rows if "sharesCredentialWith" in r]
    if all_rows and not with_field:
        findings.append({"note": True, "probe": "people register: the Spec 91 marker",
                         "said": "the register's rows carry no sharesCredentialWith (Spec 91's marker), so it was not read: an estate before Spec 91"})
        return findings
    by_email = {A.PEOPLE[k].email.lower(): k for k in A.PEOPLE}

    def person_of(row: Dict[str, Any]) -> Optional[str]:
        email = str(row.get("email") or "").strip().lower()
        if email:
            return by_email.get(email)
        if founder_credential and str(row.get("credentialId")) == str(founder_credential):
            return founder_key
        return None

    retired_on_founders = sorted({str(r.get("label")) for r in retired if founder_credential and str(r.get("aap_credential_id")) == str(founder_credential)})
    marked: List[str] = []
    read: List[str] = []
    for row in with_field:
        who = person_of(row)
        if who is not None and row.get("state") == "redeemed" and who not in read:
            read.append(who)
        names = row.get("sharesCredentialWith")
        if not isinstance(names, list) or not names:
            continue
        spoken = shares_credential_sentence(names)
        register_says = 'the register says sharesCredentialWith %s; on the People screen: "%s"' % (json.dumps(names, ensure_ascii=False), spoken)
        if who == founder_key:
            if retired_on_founders and sorted(str(n) for n in names) == retired_on_founders:
                marked.append(who)
                findings.append({"note": True, "probe": "people register: the Spec 91 marker on the founder's row",
                                 "said": "the founder's row (%s) carries the marker for the %d passkey(s) the harness retired, which still speak for the founder's credential %s at the estate: %s" % (
                                     row.get("displayName"), len(names), last4(founder_credential), register_says)})
            else:
                marked.append(who)
                findings.append({"probe": "people register: the Spec 91 marker on the founder's row", "sent": None,
                                 "expected": "no marker, or one naming only the passkeys the harness retired (%s)" % (", ".join(retired_on_founders) or "none"),
                                 "said": register_says})
        elif who is not None:
            marked.append(who)
            findings.append({"probe": "people register: the Spec 91 marker on %s's row" % A.PEOPLE[who].name, "sent": None,
                             "expected": "no marker after the re-invitation: a credential of %s's own" % A.PEOPLE[who].name, "said": register_says})
        else:
            findings.append({"note": True, "probe": "people register: the Spec 91 marker on a row that is not the harness's",
                             "said": "the register marks %s (%s): %s" % (row.get("displayName"), row.get("email"), register_says)})
    unmarked = [A.PEOPLE[k].name for k in A.PEOPLE if k in read and k not in marked]
    if unmarked:
        findings.append({"note": True, "probe": "people register: the Spec 91 marker absent",
                         "said": "the People register marks none of %s as sharing a credential (Spec 91's marker absent on their rows)" % ", ".join(unmarked)})
    return findings


def audit_payees(register: Optional[Dict[str, Any]], created: Sequence[Dict[str, Any]], account_charter: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The payees register compared with the whitelist the charter enforces and with what the harness had approved."""
    findings: List[Dict[str, Any]] = []
    if register is None:
        return findings
    # Spec T18 §2: an EVM address is the same bytes on every chain, and earlier runs left the payees on another chain and in other states —
    # so a record is matched to the register's row by this run's own address id first, else by (chain, address), a whitelisted row before
    # any other, the address alone standing in only where one side names no chain
    rows: List[Tuple[str, str, str, str, str]] = []  # (address id, chain, address, status, displayName)
    for row in register.get("payees") or []:
        for addr in row.get("addresses") or []:
            rows.append((str(addr.get("id") or ""), str(addr.get("chain") or "").lower(), str(addr.get("address", "")).lower(), str(addr.get("whitelistStatus")), str(row.get("displayName"))))

    def status_of(address: str, chain: str, address_id: str = "") -> Optional[Tuple[str, str]]:
        wanted = address.lower()
        if address_id:
            for row_id, _, _, status, name in rows:
                if row_id == address_id:
                    return status, name
        matches = [(status, name) for _, row_chain, row_address, status, name in rows
                   if row_address == wanted and (not chain or not row_chain or row_chain == chain.lower())]
        if not matches:
            return None
        return next((m for m in matches if m[0] == "whitelisted"), matches[0])

    for record in created:
        approved = record.get("approved")
        if isinstance(approved, dict) and approved.get("whitelistStatus") == "whitelisted":
            status = status_of(record["address"], str(record.get("chain") or ""), str(record.get("address_id") or ""))
            if status is None or status[0] != "whitelisted":
                findings.append({"probe": "payees register: %s" % record["name"], "sent": record["address"], "expected": "whitelisted, as Ada's approval answered",
                                 "said": "the register says %s" % (status[0] if status else "the address is absent on %s" % (record.get("chain") or T.PAYEE_CHAIN))})
    if account_charter:
        for entry in account_charter.get("whitelistEntries") or []:
            address = str(entry.get("address", "")).lower()
            if address and status_of(address, str(entry.get("chain") or "")) is None:
                findings.append({"probe": "payees register against the charter's list", "sent": entry, "expected": "the charter's entry in the register",
                                 "said": "the charter lists %s (%s) and the register does not carry it" % (entry.get("address"), entry.get("label"))})
    return findings



# ---------------------------------------------------------------------------
# The write that waits, judged (Spec T19): pure functions over the estate's answers, so a recorded fixture can prove them.
# ---------------------------------------------------------------------------
def _problem(problems: List[Dict[str, Any]], probe: str, expected: str, said: str) -> None:
    problems.append({"probe": probe, "expected": expected, "said": said})


def audit_the_wait(view: Dict[str, Any], required: int, approvers: Sequence[str], collected: Optional[int] = 0) -> List[Dict[str, Any]]:
    """
    Spec T19 §1: the ceremony as the compile's 202 or the ceremonies read answered it — state awaiting, the count WQ's own, the platform's
    count of signatures (None where an earlier run's count is accepted as found), the account's unsigned approvers among those who may
    sign, and the card's sentence beginning with the count as Spec 109's sentence table composes it.
    """
    problems: List[Dict[str, Any]] = []
    got = view.get("signaturesCollected")
    if view.get("state") != "awaiting":
        _problem(problems, "the ceremony's state", "awaiting: the platform holds the list's creation for the approvers (Spec 109)",
                 "state %r (platformStatus %r)" % (view.get("state"), view.get("platformStatus")))
    if view.get("requiredSignatures") != required:
        _problem(problems, "the ceremony's count", "requiredSignatures %d, WQ's own figure" % required, "requiredSignatures %r" % (view.get("requiredSignatures"),))
    if collected is not None and got != collected:
        _problem(problems, "the signatures collected", "signaturesCollected %d" % collected, "signaturesCollected %r" % (got,))
    signed = [str(s.get("name")) for s in view.get("signedBy") or [] if isinstance(s, dict)]
    may_sign = [str(n) for n in view.get("maySign") or []]
    for name in approvers:
        if name in signed or name in may_sign:
            continue
        _problem(problems, "who may sign", "%s among maySign: WA1 names them and they have not signed" % name, "maySign %s, signedBy %s" % (json.dumps(may_sign), json.dumps(signed)))
    sentence = str(view.get("sentence") or "")
    head = "The approved-destinations list — %s of %s approvals." % (got, view.get("requiredSignatures"))
    if not sentence.startswith(head):
        _problem(problems, "the card's sentence", "begins with %r (Spec 109's sentence table)" % head, json.dumps(sentence, ensure_ascii=False))
    return problems


def audit_the_reader(view: Dict[str, Any], reader: str, may_sign: bool, has_signed: bool) -> List[Dict[str, Any]]:
    """Spec 109, item 3: what the read says of the CALLER — whether they may sign, whether they have, and by what name the roster shows them."""
    problems: List[Dict[str, Any]] = []
    if bool(view.get("callerMaySign")) != may_sign:
        _problem(problems, "%s's read: callerMaySign" % reader, "callerMaySign %s" % json.dumps(may_sign), "callerMaySign %s" % json.dumps(view.get("callerMaySign")))
    if bool(view.get("callerHasSigned")) != has_signed:
        _problem(problems, "%s's read: callerHasSigned" % reader, "callerHasSigned %s" % json.dumps(has_signed), "callerHasSigned %s" % json.dumps(view.get("callerHasSigned")))
    if (may_sign or has_signed) and view.get("callerName") != reader:
        _problem(problems, "%s's read: callerName" % reader, "callerName %r, the name the roster shows them by" % reader, "callerName %r" % (view.get("callerName"),))
    if not may_sign and not has_signed and view.get("callerName") is not None:
        _problem(problems, "%s's read: callerName" % reader, "callerName null: the roster does not name this viewer", "callerName %r" % (view.get("callerName"),))
    return problems


def rows_of(trail: Sequence[Dict[str, Any]], action: str, interview_id: str) -> List[Dict[str, Any]]:
    """The trail's rows of one verb about one interview: by detail.interviewId, or by subjectId where the row's subject is the interview (ceremony_signed)."""
    out: List[Dict[str, Any]] = []
    for row in trail:
        if row.get("action") != action:
            continue
        detail = row.get("detail") if isinstance(row.get("detail"), dict) else {}
        if detail.get("interviewId") == interview_id or row.get("subject_id") == interview_id or row.get("subjectId") == interview_id:
            out.append(row)
    return out


def audit_the_finish(trail: Sequence[Dict[str, Any]], interview_id: str, pending_tx_id: str, signer_credentials: Sequence[Optional[str]],
                     finisher_credential: Optional[str], workspace_id: Optional[str] = None, funding_address: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Spec T19 §1, the finish as the estate records it (Spec 109, items 2 and 4): exactly one interview_written for the interview, its
    credentialId and detail.pressedBy the finisher's, naming the ceremony; one ceremony_signed per signature, in order, each the signer's
    own credential; a write_awaiting_approvals whose newest row names the ceremony that finished; no interview_write_failed; and no second
    wallet.born on the trail FOR THE FUNDING WALLET — it is born once, under the workspace's own id (fundingwallet.ts birthFundingWallet,
    subjectId the workspace). A pressed wallet's birth (Spec 110a; a Solana wallet's, Spec T29) is a wallet.born of its own under the wallet's
    id (birthPressedWallet, subjectId the walletId), and is not the funding wallet born again; where the workspace id is known those rows
    are left out of the count.
    """
    problems: List[Dict[str, Any]] = []
    credential = lambda row: row.get("credential_id") if "credential_id" in row else row.get("credentialId")  # noqa: E731
    detail_of = lambda row: row.get("detail") if isinstance(row.get("detail"), dict) else {}  # noqa: E731
    written = rows_of(trail, T.INTERVIEW_WRITTEN, interview_id)
    if len(written) != 1:
        _problem(problems, "the trail's %s rows for the interview" % T.INTERVIEW_WRITTEN, "exactly one: the write finished once", "%d row(s)" % len(written))
    else:
        row = written[0]
        if finisher_credential and credential(row) != finisher_credential:
            _problem(problems, "the %s row's credentialId" % T.INTERVIEW_WRITTEN, "the finisher's, %s" % last4(finisher_credential), "credentialId %s" % last4(credential(row)))
        if finisher_credential and detail_of(row).get("pressedBy") != finisher_credential:
            _problem(problems, "the %s row's pressedBy" % T.INTERVIEW_WRITTEN, "the finisher's, %s (the sign road, Spec 109 item 4)" % last4(finisher_credential), "pressedBy %s" % last4(detail_of(row).get("pressedBy")))
        if detail_of(row).get("pendingTxId") not in (None, pending_tx_id) or (detail_of(row).get("pressedBy") and detail_of(row).get("pendingTxId") != pending_tx_id):
            _problem(problems, "the %s row's pendingTxId" % T.INTERVIEW_WRITTEN, "the ceremony that finished, %s…" % T.credential_short_form(pending_tx_id), "pendingTxId %s" % detail_of(row).get("pendingTxId"))
    signed = [r for r in trail if r.get("action") == T.CEREMONY_SIGNED and detail_of(r).get("pendingTxId") == pending_tx_id]
    if [credential(r) for r in signed] != list(signer_credentials):
        _problem(problems, "the trail's %s rows for the ceremony" % T.CEREMONY_SIGNED, "one per signature counted, in order: %s" % ", ".join(last4(c) for c in signer_credentials),
                 "%d row(s): %s" % (len(signed), ", ".join(last4(credential(r)) for r in signed) or "none"))
    awaiting = rows_of(trail, T.WRITE_AWAITING_APPROVALS, interview_id)
    if not awaiting:
        _problem(problems, "the trail's %s rows for the interview" % T.WRITE_AWAITING_APPROVALS, "at least one: the wait was recorded when the ceremony opened", "none")
    elif detail_of(awaiting[-1]).get("pendingTxId") != pending_tx_id:
        _problem(problems, "the newest %s row" % T.WRITE_AWAITING_APPROVALS, "naming the ceremony that finished, %s…" % T.credential_short_form(pending_tx_id), "pendingTxId %s" % detail_of(awaiting[-1]).get("pendingTxId"))
    failed = rows_of(trail, T.INTERVIEW_WRITE_FAILED, interview_id)
    if failed:
        _problem(problems, "the trail's %s rows for the interview" % T.INTERVIEW_WRITE_FAILED, "none: a wait is not a failure (Spec 109, item 1)", "%d row(s): %s" % (len(failed), "; ".join(str(detail_of(r).get("cause")) for r in failed)))
    born = funding_wallet_births(trail, workspace_id, funding_address)
    if len(born) > 1:
        _problem(problems, "the trail's %s rows" % T.WALLET_BORN, "at most one for the funding wallet: it is born once, and a write that finds one answers alreadyHeld", "%d row(s)" % len(born))
    return problems


def funding_wallet_births(trail: Sequence[Dict[str, Any]], workspace_id: Optional[str] = None, funding_address: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    The trail's wallet.born rows that are the funding wallet's, and not a pressed wallet's (Spec 110a, Spec T29): the funding wallet's row stands under
    the workspace's id (fundingwallet.ts birthFundingWallet, subjectId the workspace) and names the funding wallet's address in its detail; a pressed
    wallet's stands under the wallet's own id (birthPressedWallet) and names that wallet's address. Either fact the caller knows excludes the pressed
    wallets' rows; with neither known, every row counts, as before Spec T29.
    """
    def is_the_funding_wallets(row: Dict[str, Any]) -> bool:
        subject = str(row.get("subject_id") or "")
        detail = row.get("detail") if isinstance(row.get("detail"), dict) else {}
        if workspace_id is not None and subject and subject != str(workspace_id):
            return False
        address = str(detail.get("address") or "")
        if funding_address and address and address.lower() != str(funding_address).lower():
            return False
        return True

    return [r for r in trail if r.get("action") == T.WALLET_BORN and is_the_funding_wallets(r)]

def optimizer_measures(calls: Sequence[Call], served_twice: Dict[str, List[str]]) -> Dict[str, Any]:
    """S12: wall times, the slow, the ten slowest, the interviews' call counts, the largest answer, the 5xx retried."""
    slow = [c for c in calls if c.elapsed_ms > SLOW_CALL_SECONDS * 1000]
    slowest = sorted(calls, key=lambda c: c.elapsed_ms, reverse=True)[:10]
    largest = max(calls, key=lambda c: c.size) if calls else None
    retried = [c for c in calls if c.retry_of is not None]
    interview_calls = [c for c in calls if c.station in ("S3", "S5") and "/v1/onboarding/" in c.path]
    reads: Dict[str, int] = {}
    for c in interview_calls:
        if c.method == "GET":
            reads[c.route] = reads.get(c.route, 0) + 1
    duplicate_reads = sum(n - 1 for n in reads.values() if n > 1)
    twice = sum(len(v) for v in served_twice.values())
    wasted = duplicate_reads + twice
    lines = [
        "%d call(s) in all; %d over %.0f seconds" % (len(calls), len(slow), SLOW_CALL_SECONDS),
        "the ten slowest: " + (", ".join("%s %d ms (%s)" % (c.route, c.elapsed_ms, c.station) for c in slowest) or "none"),
        "the interviews (S3 and S5) took %d call(s); %d read(s) a browser would not make (%d read-back or page fetched twice, %d question(s) served twice: %s)" % (
            len(interview_calls), wasted, duplicate_reads, twice, json.dumps(served_twice)),
        "the largest answer: %s" % ("%s, %d bytes (%s)" % (largest.route, largest.size, largest.station) if largest else "none"),
        "5xx answers retried once after %.0f seconds: %s" % (RETRY_AFTER_5XX_SECONDS, ", ".join("%s (%d then %d)" % (c.route, c.retry_of.status, c.status) for c in retried) or "none"),
    ]
    slow_invitations = [c for c in slow if c.route == "POST /v1/invites"]
    if slow:
        lines.append("every call over %.0f seconds, reported and not judged: %s" % (
            SLOW_CALL_SECONDS, ", ".join("%s %d ms (%s)" % (c.route, c.elapsed_ms, c.station) for c in slow)))
    if slow_invitations:
        # Spec T8: a fact to report, not a finding. routes/invites.ts mints the invitation, awaits the email's
        # dispatch, stamps the row, and only then answers 201; a future estate spec may move the send off the road.
        lines.append("%s — %s (routes/invites.ts: the invitation is minted, the email's dispatch is awaited, the row is stamped, and only then does the route answer 201)" % (
            INVITATION_SENDS_FIRST, ", ".join("%d ms (%s)" % (c.elapsed_ms, c.station) for c in slow_invitations)))
    return {"calls": len(calls), "slow": slow, "slowest": slowest, "largest": {"route": largest.route, "size": largest.size} if largest else None,
            "retried": retried, "interview_calls": len(interview_calls), "wasted_reads": wasted, "slow_invitations": slow_invitations, "lines": lines}


# ---------------------------------------------------------------------------
# The last run (Spec T8): the previous report in the working folder, read back, so a rerun after a fix
# says each finding's fate — closed, still open, new. The Python confirms what was fixed.
# ---------------------------------------------------------------------------
UUID_TEXT = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
PATH_ID_TEXT = re.compile(r"/[a-z]+-[0-9a-f]{6,}(?=/|\b)")
REPORT_TITLE = "# AER 360 estate harness run — "
FINDING_LINE = re.compile(r"^- \*\*(.+?)\*\* — (.*)$")
STATION_HEADING = re.compile(r"^## (S\d+[a-z]*(?:-\d+)?) — ")  # S1 … S14, and the Solana stations S5s, S6s, S7s-1, S7s-2, S7s-3 (Spec T29)


def finding_key(probe: str) -> str:
    """A finding's identity across runs: its probe with the ids a run mints (uuids; the double's `addr-…`) set aside."""
    return PATH_ID_TEXT.sub("/<id>", UUID_TEXT.sub("<id>", probe))


HTML_TAG = re.compile(r"<[^>]+>")


def outcome_cell(outcome: str) -> str:
    """The closing table's outcome cell: the word as it is, but FAILED — prerequisite in red (Spec T19 §3), the one markup the report carries."""
    if outcome == FAILED_PREREQUISITE:
        return '<span style="color:red">%s</span>' % outcome
    return outcome


def _table_cells(line: str) -> List[str]:
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|"):
        inner = inner[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", inner)]


def outcome_of_cell(cell: str) -> str:
    """The outcome kind read back from the closing table's Outcome cell: the one cell that carries markup (`outcome_cell`), stripped here and nowhere else."""
    return HTML_TAG.sub("", cell).strip()


def exit_code_of(outcomes: Sequence[Outcome]) -> int:
    """1 where any station failed or stopped at a missing prerequisite (Spec T19 §3), else 0."""
    return 1 if any(o.outcome in FAILURES for o in outcomes) else 0


def read_report(path: str) -> Dict[str, Any]:
    """
    A report this harness wrote, read back: when the run started, each station's outcome from the closing table
    (three columns, Spec T7, or four with the last-run column), and every finding under its station heading.
    """
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read()
    started_at: Optional[str] = None
    outcomes: Dict[str, str] = {}
    findings: List[Dict[str, Any]] = []
    header: Optional[List[str]] = None
    in_table = False
    station: Optional[str] = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if started_at is None and line.startswith(REPORT_TITLE):
            started_at = line.rsplit(" — ", 1)[-1].strip()
        if line.startswith("| Station |"):
            header = _table_cells(line)
            in_table = True
            continue
        if in_table:
            if not line.startswith("|"):
                in_table = False
            elif not line.startswith("|---"):
                cells = _table_cells(line)
                outcome_at = header.index("Outcome") if header and "Outcome" in header else 1
                if len(cells) > outcome_at:
                    outcomes[cells[0].split(" ", 1)[0]] = outcome_of_cell(cells[outcome_at])
            continue
        heading = STATION_HEADING.match(line)
        if heading:
            station = heading.group(1)
            continue
        if line.startswith("## "):
            station = None
            continue
        found = FINDING_LINE.match(line)
        if found and station:
            findings.append({"station": station, "probe": found.group(1), "said": found.group(2)})
    return {"path": path, "name": os.path.basename(path), "started_at": started_at, "outcomes": outcomes, "findings": findings}


def find_last_report(out_dir: str, own_started_at: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    The newest report in the working folder, read; None when there is none. The bare-dated name is the first
    report of its day and the -HHMMSS names come after it; a report of this very run is never its own last run.
    """
    try:
        names = os.listdir(out_dir)
    except OSError:
        return None
    dated: List[Tuple[Tuple[str, str], str]] = []
    for name in names:
        match = REPORT_NAME.match(name)
        if match:
            dated.append(((match.group(1), match.group(2) or "000000"), name))
    for _, name in sorted(dated, reverse=True):
        try:
            report = read_report(os.path.join(out_dir, name))
        except (OSError, UnicodeDecodeError):
            continue
        if own_started_at and report["started_at"] == own_started_at:
            continue
        return report
    return None


def compare_findings(previous: Sequence[Dict[str, Any]], current: Sequence[Any]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Each finding's fate between two runs, matched by station and probe (finding_key): closed — the last run
    raised it and this one did not; still open — both did; new — only this run did. In order of appearance.
    """
    def keyed(items: Sequence[Any]) -> Dict[Tuple[str, str], Dict[str, Any]]:
        out: Dict[Tuple[str, str], Dict[str, Any]] = {}
        for f in items:
            station = f.station if isinstance(f, Finding) else str(f["station"])
            probe = f.probe if isinstance(f, Finding) else str(f["probe"])
            out.setdefault((station, finding_key(probe)), {"station": station, "probe": probe})
        return out
    before, now = keyed(previous), keyed(current)
    return {"closed": [before[k] for k in before if k not in now],
            "still_open": [now[k] for k in now if k in before],
            "new": [now[k] for k in now if k not in before]}


# ---------------------------------------------------------------------------
# The dry run (Spec T7, Options): every call of the stations, in order, with no network — S1 to S12, then S14 (Spec T19).
# ---------------------------------------------------------------------------
def _j(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def dry_lines(base: str = DEFAULT_BASE, start_at: Optional[str] = None, with_invite: bool = True) -> List[str]:
    origin = base.rstrip("/")
    lines: List[str] = []

    def line(station: str, text: str) -> None:
        lines.append("%s — %s" % (station, text))

    founder = A.PEOPLE[A.FOUNDER]
    # S1
    if with_invite:
        line("S1", "POST /v1/auth/invite/options %s → expect 200: options (rp.id, challenge, user.id, pubKeyCredParams with ES256), issuedAtMs, displayName" % _j({"token": "<token from --invite>", "issuedAtMs": "<now>", "response": {}}))
        line("S1", "[passkey] a new P-256 key for %s (openssl ecparam -genkey -name prime256v1), attestation none, flags UP|UV|AT, COSE ES256" % founder.name)
        line("S1", "POST /v1/auth/invite/verify %s → expect 200: a session in %s (Set-Cookie %s, csrfToken, roles author and viewer); the key stored at ~/.aer360-harness/%s/%s.json mode 0600" % (
            _j({"token": "<token>", "issuedAtMs": "<issuedAtMs from options>", "response": "<RegistrationResponseJSON>"}), A.ESTATE["company"], SESSION_COOKIE, A.ESTATE["client_id"], founder.key))
    else:
        line("S1", "POST /v1/auth/login/options {} → expect 200: options (challenge, rpId), issuedAtMs, nonce")
        line("S1", "POST /v1/auth/login/verify %s → expect 200: a session in %s" % (_j({"nonce": "<nonce>", "issuedAtMs": "<issuedAtMs>", "response": "<AuthenticationResponseJSON over authenticatorData ‖ SHA-256(clientDataJSON)>"}), A.ESTATE["company"]))
    # S2
    line("S2", "GET /v1/journey → expect currentStage 1 of %d, the current stage policy_interview" % JOURNEY_STAGE_COUNT)
    # S3's head — Spec T31 §1.2 (Spec T19 §2 extended): a charter change an earlier run left pending is finished before S3 begins its interview, by the
    # road §1.1 finishes this run's own (Spec AER360-118), or S3 stops at the missing prerequisite; the change is never withdrawn
    line("S3", "GET %s (as %s) → expect every charter change of the estate that waits for its quorum or stands approved (Spec AER360-118): id, interviewId, state, "
               "confirmedBy, confirmedAt, approvalsRequired, approvedBy, confirmerCounts, mayStillApprove, now, carried; one standing pending is finished here (below) "
               "before S3 begins its interview, never withdrawn, or S3 stops: \"FAILED — prerequisite: %s\", naming the change; a fresh estate lists none; an estate "
               "before Spec AER360-118 answers the route unknown, which is noted (Spec T31 §1.2)" % (CHARTER_CHANGES_ROUTE, founder.name, CHARTER_CHANGE_PREREQUISITE))
    signer_names = ", ".join(A.PEOPLE[k].name for k in SIGNERS_IN_ORDER)
    line("S3", "POST %s {} then …/approve %s (as each approver the change names who is not the confirmer, in the order %s, with a stored passkey) — only for a change "
               "standing pending, an earlier run's or this run's compile's 202 → expect 200: state %s with the change pending and approvedBy one longer, until the count is "
               "met, then state written; a refusal (%s, %s, %s) is judged for Rule 13 and told in the estate's words, never retried; a counter the estate refuses as low "
               "is adopted and the press made once more (Spec T31 §1.5)" % (
                   CHARTER_CHANGE_APPROVE_OPTIONS_ROUTE % "<change id>", _j({"issuedAtMs": "<issuedAtMs>", "response": "<assertion by the approver's passkey over the challenge>"}),
                   signer_names, INTERVIEW_AWAITING_CHANGE_APPROVALS, CHARTER_CHANGE_NOT_LISTED, APPROVER_ALREADY_SIGNED, STEP_UP_INVALID))
    line("S3", "GET %s (as %s) — after each approval → expect the change absent once written, else listed pending with approvedBy one longer; the count read in S3's line and "
               "S10's note: approvalsRequired, how many approvals wrote it, and whether the confirmer is counted among them, beside what Spec AER360-118 intends (Spec T31 §1.1)" % (
                   CHARTER_CHANGES_ROUTE, founder.name))
    line("S3", "POST /v1/onboarding/interviews/<waiting interview>/compile {} (as %s) — only for a change listed approved, its write unfinished → expect 200: the author's "
               "Finish the write is the quorum's write (Spec AER360-118, item 5)" % founder.name)
    # S3
    line("S3", "POST /v1/onboarding/interviews %s → expect 200: the interview id and its first page; the answer book answers catalog version %d, and %s" % (
        _j({"interviewType": "policy"}), A.CATALOG_VERSION_ANSWERED, ESTATE_STATES_NO_CATALOG_VERSION))
    for q in A.expected_walk("policy"):
        if q.id == NETWORKS_QUESTION_ID:
            line("S3", "POST /v1/onboarding/interviews/<policy interview>/answers %s → expect 200: the next page (%s) — the networks the harness pays on, named by the charter (Spec AER360-ONE-1a; Spec T35); first, the served options must offer %r (AER 360 Spec 106), else S3 stops: \"%s\" and the draft stands at %s, unconfirmed (Spec T18 §4)" % (
                _j({"questionId": q.id, "value": A.POLICY_ANSWERS[q.id]}), q.kind, T.C9_NETWORK_CHOICE, SPEC_106_NOT_LIVE % ([o for o in A.OTHER_NETWORKS if o != T.C9_NETWORK_CHOICE],), NETWORKS_QUESTION_ID))
            continue
        if q.id == A.PRINCIPAL_QUESTION_ID:
            # Spec T35 (Spec AER360-PRINCIPAL-1): the rows are the estate's own wallets, known only from the page it serves
            line("S3", "POST /v1/onboarding/interviews/<policy interview>/answers %s → expect 200: the next page (%s) — one row a wallet of the estate, each as the page served it: where a row records no principal it names %s (%s), and its successor stays as the page had it, \"%s\" where none was ever named; an estate with no wallet yet serves no row and is answered with an empty list (Spec AER360-PRINCIPAL-1; Spec T35)" % (
                _j({"questionId": q.id, "value": {"entries": "<the wallet rows the page served: %s>" % ", ".join(A.PRINCIPAL_ROW_FIELDS)}}), q.kind,
                A.PEOPLE[A.WALLET_PRINCIPAL].name, A.PEOPLE[A.WALLET_PRINCIPAL].email, A.SUCCESSOR_NOT_YET_DECIDED_WORDS))
            continue
        line("S3", "POST /v1/onboarding/interviews/<policy interview>/answers %s → expect 200: the next page (%s)" % (_j({"questionId": q.id, "value": A.POLICY_ANSWERS[q.id]}), q.kind))
    ceilings = {which: "US${:,}".format((int(A.POLICY_ANSWERS[qid]["cents"]) + 99) // 100) for which, qid in CEILING_QUESTION_IDS.items()}
    line("S3", "GET /v1/onboarding/interviews/<policy interview>/readback → expect the charter in plain sentences; first, for an estate in %s, the line %s headed \"%s\" saying so and naming the estate's own limit for one transaction (realm.ts sandboxReadBackSentence; the stored value of the realm is %s; Spec T35, compared in S10); "
               "directly after C2 and C3 the lines %s and %s saying what each becomes (%s per payment and %s a day are the book's figures): in %s their sentences are the estate's own, printed and not matched; "
               "beside a figure above the estate's limit the line %s, \"%s\" (Spec AER360-ONE-1b), and beside the daily figure %s after it, so with a limit of two dollars C3_WRITTEN stands three lines after C3 (compared in S10)" % (
        A.LIMITED_MODE, A.REALM_READBACK_QUESTION_ID, A.REALM_READBACK_PROMPT, A.SANDBOX_REALM,
        CEILING_READBACK_LINES["perPayment"][0], CEILING_READBACK_LINES["perDay"][0], ceilings["perPayment"], ceilings["perDay"], A.LIMITED_MODE,
        A.SANDBOX_FIGURE_READBACK_QUESTION_ID, A.figure_recorded_sentence(None), A.DERIVED_VOLUMES_READBACK_QUESTION_ID))
    line("S3", "POST /v1/onboarding/interviews/<policy interview>/confirm/options {} → expect the digest-bound challenge, issuedAtMs, digest")
    line("S3", "POST /v1/onboarding/interviews/<policy interview>/confirm %s → expect 200: state confirmed" % _j({"issuedAtMs": "<issuedAtMs>", "response": "<assertion by the founder's passkey over the challenge>"}))
    line("S3", "POST /v1/onboarding/interviews/<policy interview>/compile {} → expect 200: charter (name, quorum 1, signers, recordedChains exactly %s — judged, naming any difference (Spec T18 §2); allowedChains the deployment's own test set and every network the charter records, printed here and held in S10 (Spec AER360-ONE-1a); amountsUsdCents.denyCeiling %s and dailyTotal %s from C2 and C3, compared in S10 (Spec T27)), receipt, seat; or, amending a written charter whose change quorum (C12) asks more than the "
               "confirmer's agreement, 202: state %s, interviewId and the change — the charter change that waits for its quorum (Spec AER360-118), finished by the approvals above "
               "(Spec T31 §1.1)" % (expected_recorded_networks(), A.POLICY_ANSWERS["C2"]["cents"], A.POLICY_ANSWERS["C3"]["cents"], INTERVIEW_AWAITING_CHANGE_APPROVALS))
    line("S3", "GET /v1/onboarding/charter → expect standsWritten true")
    line("S3", "GET /v1/journey → expect currentStage 2 of %d" % JOURNEY_STAGE_COUNT)
    # S3b — Spec T32 item 2: the charter read back, and bitcoin found named as the estate's specification words it; the station makes no call of its own
    # Spec T35, the foreman's decision of 13 December 2026: the book answers C9B No, so the station is skipped by name and says why; what follows the
    # sentence is what the station holds where the harness answers Yes (a double of an estate at Spec AER360-BTC-1)
    answered_no = ("" if A.POLICY_ANSWERS[A.HOLD_BITCOIN_QUESTION_ID]["choice"] == A.HOLD_BITCOIN_YES else
                   "%s; where the harness answers %s Yes: " % (T.BITCOIN_ANSWERED_NO_SENTENCE % (A.HOLD_BITCOIN_QUESTION_ID, A.POLICY_ANSWERS[A.HOLD_BITCOIN_QUESTION_ID]["choice"]), A.HOLD_BITCOIN_QUESTION_ID))
    line("S3b", "[compare] the read-back and the compiled charter S3 read, for bitcoin named as the specification words it (Spec AER360-BTC-1 §1, §7) → %sexpect the read-back's line for %s headed \"%s\" and answered Yes, with a line beside it saying what the answer does (the specification gives that sentence's sense and not its words: it is quoted for a person, and held to never saying %s); the compiled charter's %s %s in the sandbox and %s live, %s %s beside it, and nothing added to allowedChains or recordedChains; a Policy Interview that does not ask %s stands before catalog version 20, and the station is skipped by name" % (
        answered_no, A.HOLD_BITCOIN_QUESTION_ID, A.HOLD_BITCOIN_PROMPT, " or ".join("\"%s\"" % words for words in T.BITCOIN_NEVER_SAID),
        T.HELD_NETWORKS_FIELD, _j([T.BITCOIN_TESTNET_CHAIN]), _j([T.BITCOIN_CHAIN]), T.RECORDED_HELD_NETWORKS_FIELD, _j([T.BITCOIN_CHAIN]), A.HOLD_BITCOIN_QUESTION_ID))
    # S4 — Spec T10: every person is brought in on their own credential
    approver = A.PEOPLE[A.PAYMENT_APPROVER]
    line("S4", "GET /v1/approver-seats (as %s) → expect the charter's seats as this run finds them: which credential %s's seat names before anybody is brought in again" % (founder.name, approver.name))
    for key in A.AUTHORS_INVITED:
        person = A.PEOPLE[key]
        line("S4", "POST /v1/invites %s (as %s, x-csrf-token) → expect 201: url %s/invite#<token>, said once" % (_j({"displayName": person.name, "email": person.email, "role": "author"}), founder.name, origin))
        line("S4", "POST /v1/auth/invite/options %s → expect 200: options for %s" % (_j({"token": "<token from the url>", "issuedAtMs": "<now>", "response": {}}), person.name))
        line("S4", "POST /v1/auth/invite/verify %s → expect 200: a session for %s, roles author and viewer%s" % (
            _j({"token": "<token>", "issuedAtMs": "<issuedAtMs>", "response": "<RegistrationResponseJSON with a new passkey>"}), person.name,
            "; approverSeat on redemption where the charter names them" if key == A.PAYMENT_APPROVER else ""))
        line("S4", "[compare] %s's session credentialId with the founder's (where a passkey is stored for %s: POST /v1/auth/login/options {} and /verify first) → expect a credential of %s's own, not the founder's; equal is the shared credential of S10's finding, and %s is brought in again" % (
            person.name, person.name, person.name, person.name))
        line("S4", "POST /v1/invites %s (as %s, x-csrf-token) — only if %s's session carries the founder's credential → expect 201: a fresh invitation for the same name and email, minting a credential of %s's own (Spec 91)" % (
            _j({"displayName": person.name, "email": person.email, "role": "author"}), founder.name, person.name, person.name))
        line("S4", "POST /v1/auth/invite/options %s — only if %s is brought in again → expect 200: options for %s" % (
            _j({"token": "<token from the fresh url>", "issuedAtMs": "<now>", "response": {}}), person.name, person.name))
        line("S4", "POST /v1/auth/invite/verify %s — only if %s is brought in again → expect 200: a session for %s on a credential of %s's own, not the founder's; the new key stored beside the old at ~/.aer360-harness/%s/%s-2-<date>.json mode 0600, the old one untouched" % (
            _j({"token": "<token>", "issuedAtMs": "<issuedAtMs>", "response": "<RegistrationResponseJSON with a NEW passkey>"}), person.name, person.name, person.name, A.ESTATE["client_id"], person.key))
    line("S4", "GET /v1/approver-seats (as %s) → expect the charter's seats after the people were brought in; %s seated or enrolled_not_seated, and which credential the seat names" % (founder.name, approver.name))
    line("S4", "POST /v1/approver-seats/grant %s (as %s) — only if the seat is enrolled_not_seated or names a credential other than %s's session's → expect the seat seated, naming %s's own credential (Spec 91); a refusal is a finding in the estate's words" % (
        _j({"email": approver.email}), founder.name, approver.name, approver.name))
    # Spec T17 §1 and §2 (in substance T15 §1 with a grant step): S4 reads the roster changes and the seats with onRoster (AER 360
    # Specs 99 and 105), grants each stale seat of a harness person one at a time where nothing awaits, and T15's pass signs it.
    line("S4", "GET %s (as %s) → expect every roster change the platform holds for the estate (Spec 99): pendingTxId, state awaiting, approved, applied, expired or closed, whose seat it moves, requiredSignatures, signaturesCollected, signedBy, maySign; a fresh estate lists none, and S4 says so in one line" % (
        T.ROSTER_CHANGES_ROUTE, founder.name))
    line("S4", "GET /v1/approver-seats (as %s) — the grant step's read, with %s (AER 360 Spec 105) → expect each seat's onRoster true, false or null; for a seat of a harness person (matched by email harness+<name>@aeredium.io) reading false with no awaiting change the founder grants it again (below); a seat reading true prints nothing; a null credential or ambiguous seat, a seat of a person not of the harness, and a null seat print their line and are not granted; an estate without %s prints \"the seat view has no onRoster; skipping\" and S4 behaves as T15" % (
        founder.name, T.SEAT_ON_ROSTER, T.SEAT_ON_ROSTER))
    line("S4", "POST /v1/approver-seats/grant %s (as %s) — only for a seat of a harness person reading %s false with no awaiting change → expect Spec 95 to propose the move afresh at the seat grant, one call, listed awaiting and signed below; where the grant's answer carries no pendingTxId the line says \"moved at once\" and the signing is skipped" % (
        _j({"email": approver.email}), founder.name, T.SEAT_ON_ROSTER))
    line("S4", "POST %s {} (as each person the change's list names as able — not the stale seat's owner, and where they have a seat row reading %s true; a person the list names with no seat row is able on the list's word) — only for a change listed awaiting whose target credential is that person's stored passkey → expect 200: options with the challenge the estate derives from %s under the purpose %s, and issuedAtMs; where the able persons are fewer than requiredSignatures S4 fails \"<n> required, <m> able\" and grants no further seat" % (
        T.ROSTER_CHANGE_SIGN_OPTIONS_ROUTE % "<pendingTxId>", T.SEAT_ON_ROSTER, T.ROSTER_CHANGE_BINDING % ("<workspace id>", "<pendingTxId>", "<issuedAtMs>"), T.ROSTER_CHANGE_PURPOSE))
    line("S4", "POST %s %s → expect 200: signaturesCollected of requiredSignatures, state awaiting until the count is met, then applied with rebound naming %s's current credential; a change moving a harness seat to a credential the harness does not hold is the finding \"change <id> moves <who>'s seat to a credential the harness does not hold; not signed\"; a refusal (%s, %s, %s, %s) is judged for Rule 13 and reported in the estate's words, never retried" % (
        T.ROSTER_CHANGE_SIGN_ROUTE % "<pendingTxId>", _j({"issuedAtMs": "<issuedAtMs>", "response": "<assertion by the signer's passkey over the challenge>"}), approver.name,
        CHANGE_SIGNER_NOT_ON_ROSTER, APPROVER_ALREADY_SIGNED, SIGNATURE_NOT_COUNTED, PLATFORM_REFUSED))
    line("S4", "POST /v1/approver-seats/grant %s (as %s) — only for a change listed expired, or one this estate did not propose → expect Spec 95 to propose the move afresh at the seat grant (the estate proposes a move at a seat grant or a redemption, not at a sign-in), the change re-listed awaiting and signed; a second expiry fails S4 naming the ceremony" % (
        _j({"email": approver.email}), founder.name))
    line("S4", "GET %s (as %s) — after the count is met → expect the change applied, its seat naming %s's current credential in short form, as the signature's rebound named it" % (
        T.ROSTER_CHANGES_ROUTE, founder.name, approver.name))
    line("S4", "GET /v1/approver-seats (as %s) — after the count is met, up to three times over a bounded wait → expect %s's seat reading %s true (moved); otherwise S4 fails naming the seat and \"<k> of <n> signatures\"" % (
        founder.name, approver.name, T.SEAT_ON_ROSTER))
    line("S4", "GET /v1/invites (as %s) → expect the register: three authors, redeemed; each row's sharesCredentialWith (Spec 91's marker) read for S10, expected absent after the re-invitation" % founder.name)
    # S5's head — Spec T19 §2: the harness never strands its estate. A wallet-account interview the estate hands back awaiting_approvals (Spec 109) is
    # finished here before S5 walks its own, or S5 stops at the missing prerequisite.
    line("S5", "GET %s (as %s) → expect every write of the estate that waits for approvals (Spec 109): interviewId, interviewType, listName, pendingTxId, requiredSignatures, signaturesCollected, state, signedBy, maySign, callerMaySign, callerHasSigned, sentence; a wallet-account interview standing %s is finished here (below) before S5 walks its own, or S5 stops: \"FAILED — prerequisite: <name> stands awaiting approvals and could not be finished\"; a fresh estate lists none; an estate before Spec 109 answers the route unknown, which is noted (Spec T19 §2)" % (
        T.ONBOARDING_CEREMONIES_ROUTE, founder.name, T.INTERVIEW_AWAITING_APPROVALS))
    line("S5", "POST /v1/onboarding/interviews/<waiting interview>/compile {} (as %s) — only for a ceremony listed expired, closed or approved → expect 202: a fresh ceremony at 0 of <n>, the lapsed one replaced (Spec 109, item 1), or 200: the write finished, the platform applying the approved list (item 5)" % founder.name)
    line("S5", "POST /v1/onboarding/interviews/<waiting interview>/ceremonies/<pendingTxId>/sign/options {} then …/sign %s (as each person the ceremony names as able, in its order, with a stored passkey) — only for a write that waits → expect 200: signaturesCollected risen by one until the count is met, then state written and no ceremony; a refusal (%s, %s, %s, %s, %s) is judged for Rule 13 and reported in the estate's words, never retried" % (
        _j({"issuedAtMs": "<issuedAtMs>", "response": "<assertion by the signer's passkey over the challenge>"}), T.CEREMONY_NOT_LISTED, T.CEREMONY_CLOSED, APPROVER_ALREADY_SIGNED, SIGNATURE_NOT_COUNTED, PLATFORM_REFUSED))
    # S5
    line("S5", "POST /v1/onboarding/interviews %s → expect 200: the interview id and its first page" % _j({"interviewType": "wallet_account"}))
    for q in A.expected_walk("wallet_account"):
        line("S5", "POST /v1/onboarding/interviews/<account interview>/answers %s → expect 200: the next page (%s)" % (_j({"questionId": q.id, "value": A.ACCOUNT_ANSWERS[q.id]}), q.kind))
    line("S5", "GET /v1/onboarding/interviews/<account interview>/readback → expect the account's charter in plain sentences")
    line("S5", "POST /v1/onboarding/interviews/<account interview>/confirm/options {} → expect the digest-bound challenge")
    line("S5", "POST /v1/onboarding/interviews/<account interview>/confirm %s → expect 200: state confirmed" % _j({"issuedAtMs": "<issuedAtMs>", "response": "<assertion>"}))
    line("S5", "POST /v1/onboarding/interviews/<account interview>/compile {} → expect 200: charter (%s, holdOverPerTx %s, dailyTotal %s, whitelistMode hold_non_listed), receipt: the account opened on the platform; a 202 (state %s — the write that waits for the client's approvers, Spec 109) is not a write that finishes: S5 stops with \"the write is waiting for approvals; S5 expects a write that finishes\" (Spec T19 §2)" % (
        A.WALLET_ACCOUNT_NAME, A.MONEY["per_payment_cents"], A.MONEY["per_day_cents"], T.INTERVIEW_AWAITING_APPROVALS))
    line("S5", "GET /v1/aer360/wallets → expect two things, each reported in its own words (Spec T35): `register`, the wallets the estate registered at their birth, and `answer`, what the latest complete close held, or its absence sentence before the first close; where the register lists wallets and the close's answer holds none of them, a finding that names the count and the close's date")
    line("S5", "GET /v1/journey → expect currentStage 3 of %d, working_the_sandbox" % JOURNEY_STAGE_COUNT)
    # S5's tail — Spec T13: the funding wallet (AER 360 Spec 98) and the faucet, as the founder at the Wallets screen and the faucet page
    line("S5", "GET /v1/workspace → expect fundingWallet (address, keyId, homeStack, bornAt, sentence) or fundingWalletAbsence (Spec 98); a wallet already born is reported and not pressed for again, with the principal the register records for it (Spec T35)")
    line("S5", "POST %s %s — only where fundingWalletAbsence stands → expect 200: options with the challenge the estate derives from %s under the purpose %s, and issuedAtMs; the press names the wallet's principal, %s, by work email on both steps and names no successor (Spec AER360-PRINCIPAL-1; Spec T35); a press naming nobody is refused %s" % (
        FUNDING_WALLET_OPTIONS_ROUTE, _j({A.PRINCIPAL_EMAIL_FIELD: A.PEOPLE[A.WALLET_PRINCIPAL].email}), FUNDING_WALLET_BINDING % ("<workspace id>", "<issuedAtMs>"), FUNDING_WALLET_PURPOSE,
        A.PEOPLE[A.WALLET_PRINCIPAL].name, A.WALLET_PRINCIPAL_REQUIRED))
    line("S5", "POST %s %s → expect 200: born true, fundingWallet {address, keyId, homeStack}; %s (the gateway's sentence) or %s (a fault) is reported in the estate's words and S5 fails naming it" % (
        FUNDING_WALLET_ROUTE, _j({A.PRINCIPAL_EMAIL_FIELD: A.PEOPLE[A.WALLET_PRINCIPAL].email, "issuedAtMs": "<issuedAtMs>", "response": "<assertion by %s's passkey over the challenge>" % founder.name}),
        WALLET_BIRTH_REFUSED, GATEWAY_UNAVAILABLE))
    line("S5", "GET /v1/workspace → expect the funding wallet just born, reported as \"funding wallet: <address> on <home stack>, key <id>\"")
    line("S5", "POST %s %s → expect a hex quantity, the wallet's native balance in wei on %s (chain %d, %s); the estate offers a browser no live balance of its funding wallet, so the chain's public RPC named in the faucet record is read; a fault is reported and the faucet is not asked" % (
        T.TESTNET_RPC_URL, _j({"jsonrpc": "2.0", "id": 1, "method": "eth_getBalance", "params": ["<funding wallet>", "latest"]}), T.TESTNET_NAME, T.TESTNET_CHAIN_ID, T.NATIVE_COIN))
    line("S5", "POST %s %s — once per run, only where the balance reads below %s %s → expect paid true and tx_hash (%s %s), or the faucet's own refusal sentence, verbatim (its limits: %s)" % (
        T.FAUCET_REQUEST_URL, _j({"address": "<funding wallet>"}), T.GAS_FLOOR_SEAR, T.NATIVE_COIN, T.FAUCET_PAYS_SEAR, T.NATIVE_COIN, T.FAUCET_LIMITS))
    # S5s — Spec T29 §3.1: two Solana wallets pressed for as the Wallets screen presses (chain solana on both steps), the register read back after each
    line("S5s", "GET %s (as %s) → expect the register: where it already lists Solana wallets of the harness's own (chains [\"solana\"], keyed) the two lowest-numbered are used and none is pressed for; one press for each wallet short of two, and the line says which it used and which it bore (Spec T35); where S1's pre-flight found the account's allowed chains lack solana the station stops FAILED — prerequisite by name and the Solana stations after it are skipped (Spec T29 §0a.4)" % (
        T.WALLETS_REGISTER_ROUTE, founder.name))
    for spec in A.SOLANA_WALLETS:
        line("S5s", "POST %s %s (as %s) — only where no %s stands → expect 200: options (the challenge), issuedAtMs and walletId — the network answered Solana and the principal named, %s, on this step as on the next, and no successor (Wallets.tsx; createwallet.test.tsx; Spec AER360-PRINCIPAL-1)" % (
            T.WALLET_PRESS_OPTIONS_ROUTE, _j({"whose": spec["whose"], "chain": spec["chain"], A.PRINCIPAL_EMAIL_FIELD: A.PEOPLE[A.WALLET_PRINCIPAL].email}), founder.name, spec["name"], A.PEOPLE[A.WALLET_PRINCIPAL].name))
        line("S5s", "POST %s %s (as %s) → expect 200: born true, wallet {walletId, walletNumber, name, address, level 1, beneficiary null}, signingGroup — the address base58 of 32 to 44 characters decoding to exactly 32 bytes on the Ed25519 curve (packages/solana/src/address.ts), no recovery sentence in anything the wallet's routes answer; a refusal in the estate's words — %s is recorded as the estate's own and the Solana stations after S5s are skipped by name" % (
            T.WALLET_PRESS_ROUTE, _j({"whose": spec["whose"], "chain": spec["chain"], A.PRINCIPAL_EMAIL_FIELD: A.PEOPLE[A.WALLET_PRINCIPAL].email, "issuedAtMs": "<issuedAtMs>", "walletId": "<walletId>",
                                      "response": "<assertion by %s's passkey over the challenge>" % founder.name}),
            founder.name, T.SOLANA_ROAD_CLOSED))
        line("S5s", "GET %s (as %s) → expect the row read back: chains [\"solana\"] alone, keyed true, the address verbatim (base58 is case-sensitive); addressForm and the curve where the view carries them" % (
            T.WALLETS_REGISTER_ROUTE, founder.name))
    line("S5s", "[file] ~/.aer360-harness/%s/%s → the two wallets written down (walletId, walletNumber, address, bornAt; no key), mode 0600, so a later run takes them on; the first wallet's address printed on one line for the owner to fund with the book's SOL amount plus the %s reserve (Spec T29 §0a.3)" % (
        A.ESTATE["client_id"], T.SOLANA_WALLETS_FILE, T.sol_words(T.FEE_RESERVE_LAMPORTS)))
    # S5b-1, S5b-2 — Spec T32 items 3 and 4: the address the estate shows for the holding, and the reading, as the founder's Wallets screen asks them
    line("S5b-1", "GET %s (as %s) → expect whether the estate holds bitcoin and, where it does, each wallet in the founder's sight with its address or the sentence for its absence (Spec AER360-BTC-1 §6; it reads no chain): each address of the form of the network the deployment serves — %s… on %s for a sandbox estate, %s… on %s for a live one — or, where the main network's row is closed, held true, open false, no wallets and the one sentence \"%s\" (Finding 8); held false, or no such road, and the Bitcoin stations after this one are skipped by name; %s (503) and they are skipped as well" % (
        T.BITCOIN_LIST_ROUTE, founder.name, T.BITCOIN_ADDRESS_PREFIXES[T.BITCOIN_TESTNET_CHAIN], T.BITCOIN_TESTNET_CHAIN, T.BITCOIN_ADDRESS_PREFIXES[T.BITCOIN_CHAIN], T.BITCOIN_CHAIN,
        T.BITCOIN_ADDRESS_OPENS_LATER_SENTENCE, T.BITCOIN_ROAD_CLOSED))
    line("S5b-1", "[print] the address the estate shows for the holding, for a person → one note for each wallet that shows one, as Series G is printed for a person: the harness invents no address, asks no faucet and sends nothing to it; where no wallet shows one, the estate's sentence for its absence (Spec T32 item 3)")
    line("S5b-2", "GET %s (as %s) — only where S5b-1 did not read it (a run resumed here) → expect the same answer, read for the wallets a reading is asked of" % (T.BITCOIN_LIST_ROUTE, founder.name))
    line("S5b-2", "GET %s (as %s) — for each wallet that shows an address, %d at most; where none shows one, the first wallet listed, once → expect the wallet's reading, as the founder's \"Read this wallet's bitcoin\" asks it (Spec AER360-BTC-1 §4 to §6): %s true or false and the reading of the address the list showed, with two sources or more where the answer names them; or %s (503, naming %s — the Bitcoin stations after this one are skipped by name), %s (503, the latched sentence with its four-key detail, or the met stop's own) or %s (429), each the estate's refusal as expected; or a silence (%s, with \"%s\" where the cause is %s), reported as a silence, FAILED — prerequisite, and never as a pass; skipped where the row is closed and no reading is offered" % (
        T.BITCOIN_WALLET_ROUTE % "<walletId>", founder.name, T.BITCOIN_READINGS_AT_MOST, T.BITCOIN_HISTORY_WHOLE_FIELD, T.BITCOIN_ROAD_CLOSED, T.BITCOIN_SOURCES_SETTING,
        T.BITCOIN_SOURCES_DISAGREE, T.BITCOIN_READS_LIMITED, T.BITCOIN_STATE_SILENT, T.BITCOIN_TIPS_APART_SENTENCE, T.BITCOIN_CAUSE_TIPS_APART))
    # S6 — Spec T12: since AER 360 Spec 95 the whitelist door admits any active roster signer; the harness presses the roster
    # people it holds a passkey for, in order (the founder last), until the estate answers whitelisted or nobody is left. A press
    # refused SIGNATURE_NOT_COUNTED (its seat bound to a retired credential, Spec 95/99) is recorded and the next person presses.
    quorum = A.WHITELIST_QUORUM
    roster_pressers = [k for k in A.CENSUS_ORDER if k != A.FOUNDER]  # ada, ben, cora; the founder is the last resort
    # Spec T24: on a real chain the payees' address and the one-off destination are the owner's own wallet, read from payee.env at run time;
    # the printer never reads the file, so it prints the placeholder and the fixture holds no address of the owner's
    real_chain = T.pays_a_real_chain()
    payee_address = (lambda key: T.OWNER_PAYEE_PLACEHOLDER) if real_chain else T.address
    payments = A.payments()
    if real_chain:
        line("S6", "[file] ~/.aer360-harness/%s → %s (the owner's own wallet, EIP-55 checksummed) and %s = %s, read once per run and never from the repository (Spec T24 §1): the address of both payees and of the one-off destination; absent or malformed — a checksum that does not spell itself, another chain — S6 makes no payee and S7 pays nothing, each stopping FAILED — prerequisite with \"%s\"; never a derived address on %s" % (
            T.PAYEE_ENV_FILE, T.OWNER_PAYEE_ADDRESS_KEY, T.OWNER_PAYEE_CHAIN_KEY, T.PAYEE_CHAIN, T.NO_OWNER_PAYEE_SENTENCE % T.PAYEE_CHAIN, T.PAYEE_CHAIN))
    for payee in T.PAYEES:
        line("S6", "POST /v1/payees %s (as %s) → expect 201: the payee with its address proposed on %s (Spec T18: the chain is aer360_tables.PAYEE_CHAIN, read at run time%s)" % (
            _j({"displayName": payee["name"], "defaultAsset": T.PAYMENT_ASSET, "defaultChain": T.PAYEE_CHAIN, "addresses": [{"chain": T.PAYEE_CHAIN, "address": payee_address(payee["key"])}]}), founder.name, T.PAYEE_CHAIN,
            "; Spec T24: the address is the owner's own wallet, from payee.env" if real_chain else ""))
        line("S6", "POST /v1/payees/addresses/<address of %s>/promote {} (as %s) → expect a ceremony: status pending_promotion, platformMembershipId, ceremony" % (payee["name"], founder.name))
        for key in roster_pressers:
            line("S6", "POST /v1/payees/addresses/<address of %s>/approve {} (as %s, the roster in order, the founder last) → expect the estate to count it toward the quorum of %s (approvals, may_still_approve, sentence; Spec 89) — with every seat on its holder's current credential, %s counted (1 of 2) and %s counted (2 of 2), the count met, so %s is not asked (Spec T15 §2); a SIGNATURE_NOT_COUNTED for a person whose seat S4 just moved is a finding, one for a seat S4 could not move is recorded and the next person presses, until whitelisted or nobody is left" % (
                payee["name"], A.PEOPLE[key].name, Runner.COUNT_WORDS.get(quorum, str(quorum)), A.PEOPLE[roster_pressers[0]].name, A.PEOPLE[roster_pressers[1]].name, A.PEOPLE[roster_pressers[2]].name))
    line("S6", "GET /v1/payees → expect both addresses whitelisted, read by this run's payee ids; the judgement is the register's, not the press's — a register reading proposed after the platform counted %s of %s fails with the mirror sentence (Spec T13 §3); a same-named payee an earlier run left on a chain other than %s is named in the line, left alone and never paid (Spec T18 §2)" % (quorum, quorum, T.PAYEE_CHAIN))
    # S6s — Spec T29 §3.2, §0a.2: the second Solana wallet made a payee on solana by the ceremony, then the three slips, each refused in the estate's sentence, none written
    solana_payee = "<the second Solana wallet's address, from S5s>"
    line("S6s", "[file] ~/.aer360-harness/%s — %s, where present, is ignored → the payee is the harness's own second Solana wallet, never an address outside the estate (the owner's ruling of 29 October 2026, Spec T29 §0a.2); the report says the key is ignored" % (
        T.PAYEE_ENV_FILE, T.SOLANA_PAYEE_KEY))
    line("S6s", "GET /v1/payees (as %s) → expect the register: a payee %r on solana at the second wallet's address, whitelisted by an earlier run, is taken on and not made again" % (founder.name, A.SOLANA_PAYEE_NAME))
    line("S6s", "POST /v1/payees %s (as %s) → expect 201: the payee with its address proposed on solana, stored verbatim (base58 is case-sensitive; shared/payeeaddress.ts)" % (
        _j({"displayName": A.SOLANA_PAYEE_NAME, "defaultAsset": T.PAYMENT_ASSET, "defaultChain": T.SOLANA_CHAIN, "addresses": [{"chain": T.SOLANA_CHAIN, "address": solana_payee}]}), founder.name))
    line("S6s", "POST /v1/payees/addresses/<address of %s>/promote {} (as %s) → expect a ceremony: status pending_promotion, platformMembershipId, ceremony — the platform judges the address again at the whitelist write" % (
        A.SOLANA_PAYEE_NAME, founder.name))
    for key in roster_pressers:
        line("S6s", "POST /v1/payees/addresses/<address of %s>/approve {} (as %s, the roster in order, the founder last) → expect the estate to count it toward the quorum of %s, as S6 presses (Specs T9, T12)" % (
            A.SOLANA_PAYEE_NAME, A.PEOPLE[key].name, Runner.COUNT_WORDS.get(quorum, str(quorum))))
    line("S6s", "GET /v1/payees → expect the Solana payee whitelisted on solana, its address verbatim, and solanaUsdcAccount true, false (\"%s\") or null (the road closed: the room says nothing) — recorded (Spec AER360-SOL-114 §3.4)" % T.HAS_NOT_RECEIVED_USDC)
    for words, fault, slip in (("the wrong shape (a 0x address)", "shape", "<a 0x address: one of the harness's own derived test addresses>"),
                               ("base58 of thirty-one bytes", "length", "<the real address's first thirty-one bytes, re-encoded>"),
                               ("thirty-two bytes off the curve", "off_curve", "<the real address with a byte flipped until the harness's own on-curve check fails, re-encoded>")):
        line("S6s", "POST /v1/payees %s (as %s) → expect 422 %s: \"%s\" — the fault %s in the detail (shared/payeeaddress.ts); nothing written" % (
            _j({"displayName": "Solana slip: %s" % words, "defaultAsset": T.PAYMENT_ASSET, "defaultChain": T.SOLANA_CHAIN, "addresses": [{"chain": T.SOLANA_CHAIN, "address": slip}]}),
            founder.name, T.ADDRESS_MALFORMED, T.solana_address_malformed_sentence(fault), fault))
    line("S6s", "GET /v1/payees → expect none of the three slips on any row; the payee written down beside the wallets at ~/.aer360-harness/%s/%s" % (A.ESTATE["client_id"], T.SOLANA_WALLETS_FILE))
    # S6b — Spec T32 item 5: held, not paid — a payee offered on the estate's Bitcoin row, at the address the estate itself shows, refused in the estate's sentence
    bitcoin_row_words = "<the estate's Bitcoin row: %s in the sandbox, %s live>" % (T.BITCOIN_TESTNET_CHAIN, T.BITCOIN_CHAIN)
    bitcoin_address_words = "<the address the estate shows at S5b-1, else the specification's own example address on %s>" % T.BITCOIN_CHAIN
    held_not_paid = "%d %s: \"%s\" followed by what the door did not do, matched with the harness's sentence matcher (Spec AER360-BTC-1 §2 and Finding 8)" % (
        T.BITCOIN_REFUSAL_STATUSES[T.BITCOIN_HELD_NOT_PAID], T.BITCOIN_HELD_NOT_PAID, T.BITCOIN_HELD_NOT_PAID_SENTENCE)
    line("S6b", "POST /v1/payees %s (as %s) → expect %s; an acceptance, another code or another sentence is a finding that names both" % (
        _j({"displayName": A.BITCOIN_PAYEE_PROBE_NAME, "defaultAsset": T.BTC, "defaultChain": bitcoin_row_words, "addresses": [{"chain": bitcoin_row_words, "address": bitcoin_address_words}]}),
        founder.name, held_not_paid))
    line("S6b", "GET /v1/payees (as %s) → expect no payee on a Bitcoin row and none at the address offered: nothing was written" % founder.name)
    # S7 — Spec T14: the Treasury, the money before, the shortfall paid, S7a, the gas credits, the three payments judged on money that moved, the money after
    clerk = A.PEOPLE[A.PAYMENT_CLERK]
    treasurer = "%s at %s" % (founder.name, T.TREASURY["short"])
    holder_named = (A.ACCOUNT_ANSWERS.get("WO1") or {}).get("choice") == A.HOLDER_PERSON
    tier_alone = (A.ACCOUNT_ANSWERS.get("WO3") or {}).get("cents") if holder_named else None
    tier_two = (A.ACCOUNT_ANSWERS.get("WO4") or {}).get("cents")
    need_dollars = Runner.payments_need()[1]
    line("S7", "GET /v1/workspace (as %s) → expect the funding wallet S5 gave the estate (fundingWallet, with the fund sentence and the chains this deployment pays on, Spec 104 §1) and the platform account it stands on (workspace.aapAccountId)" % clerk.name)
    if real_chain:
        line("S7", "[file] ~/.aer360-harness/%s — only where S6 did not read it (a run resumed at S7) → %s, the owner's own wallet, the payee of every payment below; after the money before is read and before the Treasury pays, absent or malformed S7 stops FAILED — prerequisite: \"%s\" (Spec T24 §1)" % (
            T.PAYEE_ENV_FILE, T.OWNER_PAYEE_ADDRESS_KEY, T.NO_OWNER_PAYEE_SENTENCE % T.PAYEE_CHAIN))
    line("S7", "POST /v1/auth/login/options {} and POST /v1/auth/login/verify %s (as %s, with the passkey stored at ~/.aer360-harness/%s/%s.json) → expect a session in %s; with no stored passkey, --treasury-invite: POST /v1/auth/invite/options {\"token\": \"<token from --treasury-invite>\", …} and /verify with a new passkey stored there — the birth run" % (
        _j({"nonce": "<nonce>", "issuedAtMs": "<issuedAtMs>", "response": "<assertion>"}), treasurer, T.TREASURY["client_id"], founder.key, T.TREASURY["company"]))
    line("S7", "GET /v1/onboarding/charter (as %s) → expect standsWritten true on a rerun; on the birth run the policy interview (%d questions, A1 %r and C11 %s the Treasury's own) and the wallet account interview (%d questions, WA1 with %s first) are walked from the book, confirmed under the founder's passkey and compiled" % (
        treasurer, len(A.expected_walk("policy")), T.TREASURY["company"], _j([T.TREASURY["email"]]), len(A.expected_walk("wallet_account")), T.TREASURY["email"]))
    line("S7", "GET /v1/workspace (as %s) → expect the Treasury's funding wallet, or fundingWalletAbsence; absent: POST %s {} and POST %s (a key allocated on the platform and held in the enclave), then S7 stops: \"%s\"" % (
        treasurer, FUNDING_WALLET_OPTIONS_ROUTE, FUNDING_WALLET_ROUTE, T.FUND_TREASURY_SENTENCE % ("<address>", T.PAYEE_CHAIN)))
    line("S7", "GET %s (as %s) → expect Harness Holdings' %s on %s in dollars (balanceMinor, exact) and the %s contract the estate names (token), Spec 104 §1" % (
        T.FUNDING_BALANCES_ROUTE, clerk.name, T.PAYMENT_ASSET, T.PAYEE_CHAIN, T.PAYMENT_ASSET))
    line("S7", "GET %s (as %s) → expect Harness Treasury's %s on %s in dollars" % (T.FUNDING_BALANCES_ROUTE, treasurer, T.PAYMENT_ASSET, T.PAYEE_CHAIN))
    line("S7", "GET %s (as %s) → expect Harness Holdings' gas account, \"%s: US$…\" with availableUsdCents, balanceUsdCents, reservedUsdCents and low, read live from the platform (Spec 104 §3)" % (
        T.GAS_ACCOUNT_ROUTE, clerk.name, T.GAS_ACCOUNT_LABEL))
    line("S7", "GET %s (as %s) → expect Harness Treasury's gas account" % (T.GAS_ACCOUNT_ROUTE, treasurer))
    treasury_row = {"oneOff": {"chain": T.PAYEE_CHAIN, "address": "<Harness Holdings' funding wallet>", "declared": True, "payeeName": A.ESTATE["company"]},
                    "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN, "amountMinor": "<the shortfall in minor units>", "invoiceRef": "HT-<run>"}
    # Spec T28: after every review S7 makes, the duplicate screen is read and each warning judged; a second review, with the acknowledgement, only within the bound
    repeat_judged = "the duplicate screen (%s) read and each %s judged: within the bound only where it names a payment of an earlier run (Spec T28)" % (DUPLICATE_GATE, DUPLICATE_UNACKNOWLEDGED)
    acknowledged_or_not = "<true only where the second review above was made, else false>"
    line("S7", "POST /v1/sets/review %s (as %s) — only where Holdings is short → expect the gates' review; where the Treasury holds less than the shortfall S7 stops before it instead: \"%s\" and nothing is sent; a %s refusal credits the Treasury's gas once (the cure below) and asks again; %s" % (
        _j({"pays": [treasury_row], "duplicatesAcknowledged": False}), treasurer, T.TREASURY_SHORT_SENTENCE % ("US$<x>", "US$<y>", "<address>", T.PAYEE_CHAIN), T.GAS_SHORTFALL, repeat_judged))
    line("S7", "POST /v1/sets/review %s (as %s) — %s → expect the duplicate screen (%s) passed, its evidence ending \"%s\", every warning still naming a payment of an earlier run — the founder's press on PaymentEntry.tsx; made before any gas is credited, so the cure below, where one is needed, follows it; a refusal, or a gate that does not pass, creates nothing and fails S7 in the estate's words (Spec T28)" % (
        _j({"pays": [treasury_row], "duplicatesAcknowledged": True}), treasurer, REPEAT_BOUND_WORDS, DUPLICATE_GATE, DUPLICATE_ACKNOWLEDGED_EVIDENCE))
    # Spec T26: the admin credential is read only when a credit is about to be made, and a credit is made only to cure a review's GAS_SHORTFALL
    line("S7", "[file] ~/.aer360-harness/%s — only where a review refuses %s (Spec T26 §3.3: read when a credit is about to be made) → %s and %s, the platform's admin credential Bear files, never printed; absent on a run that needs a credit, S7 fails naming the refusal and \"%s\"; on a run whose gas accounts cover its sets the file is not read and nothing is said of it" % (
        T.ADMIN_ENV_FILE, T.GAS_SHORTFALL, T.ADMIN_ENV_URL_KEY, T.ADMIN_ENV_KEY_KEY, T.NO_GAS_CREDIT_ROAD_SENTENCE))
    treasury_credit = _j({"amount_usd_cents": "<%d, or the next ten dollars above twice the refusal's ceiling>" % T.GAS_CREDIT_USD_CENTS, "reason": T.ADMIN_CREDIT_REASON % "<run>",
                          "idempotency_key": "aer360-harness-<run>-%s-gas-<n>" % T.TREASURY["client_id"]})
    line("S7", "POST <%s>%s %s (Authorization: Bearer <%s>, at the platform's admin road) — only where the Treasury's review refused %s → expect 201: the line and the balance (Spec 154 §1, audited gas.credited_by_admin), one credit per refusal sized by its ceiling (Spec T14 §3; Spec T26 §2), then the review again; a second %s after it fails S7 naming both figures; a refusal in the platform's words fails S7; never made on a standing order" % (
        T.ADMIN_ENV_URL_KEY, T.ADMIN_CREDIT_ROUTE % "<the Treasury's aapAccountId>", treasury_credit, T.ADMIN_ENV_KEY_KEY, T.GAS_SHORTFALL, T.GAS_SHORTFALL))
    line("S7", "POST /v1/sets %s (as %s) → expect 201: the run in draft; duplicatesAcknowledged is true only where the duplicate screen named a payment of an earlier run and the second review saw its gate pass (Spec T28)" % (
        _j({"pays": [treasury_row], "duplicatesAcknowledged": acknowledged_or_not, "idempotencyKey": "aer360-harness-<run>-HT", "reference": "Harness payment HT"}), treasurer))
    line("S7", "POST /v1/sets/<run HT>/submit {} → expect status pending_approval, approvalsRequired 1 where the shortfall is at or above the Treasury's %s hold or Holdings' address is new to it (Spec 69 on the Treasury's own charter), else approved with approvalsRequired 0 — on this book the shortfall is at most %s" % (
        usd(A.MONEY["per_payment_cents"]), need_dollars))
    line("S7", "POST /v1/approvals/<run HT>/challenge {} then /approve %s (as %s, the charter's one payment approver, with her passkey) → expect status approved, approvalsGiven 1 of 1; refused at the guard once, POST /v1/approver-seats/grant %s and the press again; a second refusal in the estate's words fails S7" % (
        _j({"response": "<assertion over the challenge>"}), treasurer, _j({"email": T.TREASURY["email"]})))
    line("S7", "POST %s {} (as %s) → expect setStatus settled and the instruction confirmed with its txHash: the estate quoted, signed, sponsored and sent through the platform's gas roads and waited for the platform to report the operation %s (Spec 104 §2); a refusal in the estate's words, never retried" % (
        T.SET_EXECUTE_ROUTE % "<run HT>", treasurer, T.PLATFORM_LANDED))
    line("S7", "GET /v1/sets/<run HT> → expect the run as the register shows it, read until its instruction is terminal (up to %d reads over a bounded wait)" % LANDING_READS)
    line("S7", "GET %s?limit=%d (as %s; every page by its nextCursor) → expect the %s row for the run: userOpHash, the handleOps txHash, gasDebitUsdCents and gasDebit" % (
        T.AUDIT_EXPORT_ROUTE, T.AUDIT_EXPORT_LIMIT, treasurer, T.INSTRUCTION_CONFIRMED))
    line("S7", "GET %s (as %s) → expect Harness Holdings' %s risen by the shortfall: the Treasury's payment landed" % (T.FUNDING_BALANCES_ROUTE, clerk.name, T.PAYMENT_ASSET))
    three = []
    for payment in payments:
        if payment.payee_key is None:
            three.append({"oneOff": {"chain": T.PAYEE_CHAIN, "address": payee_address("UNLISTED_ETHEREUM"), "declared": True, "payeeName": payment.payee_name},
                          "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN, "amountMinor": payment.amount_minor, "invoiceRef": payment.invoice})
        else:
            three.append({"payeeAddressId": "<address of %s>" % payment.payee_name, "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN, "amountMinor": payment.amount_minor, "invoiceRef": payment.invoice})
    line("S7", "GET /v1/payees (as %s) — only where S6 left no record of a payee (a run resumed at S7) → expect the register; each listed payee is resolved by (name, chain): its row on %s at the payee's address (%s), whitelisted before any other; a record on another chain is named and never paid (Spec T18 §2)" % (
        clerk.name, T.PAYEE_CHAIN, "the owner's own wallet, Spec T24" if real_chain else "its pinned address"))
    line("S7", "GET /v1/sets (as %s) → the runs register before S7a's review, so a run the review created would be seen" % clerk.name)
    line("S7", "POST /v1/sets/review %s (as %s) — S7a, with Harness Holdings' gas account below the set's ceiling → expect the gas gate (%s) refusing %s in U3's sentence with the figures the harness read: \"Your gas account holds US$<available>. This set needs at most US$<ceiling> of gas. Nothing was sent. Buy gas below.\" (Spec 104 §4); a gate that admits the set because the account covers the ceiling is a finding, not a fail, and never a cause for a credit: \"%s: %s\" (Spec T26 §3.2); a refusal naming other figures, or a payment that left, fails S7; %s" % (
        _j({"pays": three, "duplicatesAcknowledged": False}), clerk.name, T.GAS_GATE, T.GAS_SHORTFALL, T.S7A_NOT_PROVABLE_PROBE, T.S7A_NOT_PROVABLE_SENTENCE % ("US$<available>", "US$<ceiling>"), repeat_judged))
    line("S7", "POST /v1/sets/review %s (as %s) — %s → expect the duplicate screen (%s) passed, its evidence ending \"%s\", every warning still naming a payment of an earlier run; the gas gate's answer stands as S7a judged it on the review above, and S7a creates nothing (Spec T28)" % (
        _j({"pays": three, "duplicatesAcknowledged": True}), clerk.name, REPEAT_BOUND_WORDS, DUPLICATE_GATE, DUPLICATE_ACKNOWLEDGED_EVIDENCE))
    line("S7", "GET /v1/sets (as %s) → expect no new run since S7a's review; then GET %s → expect Harness Holdings' %s unchanged: nothing left" % (clerk.name, T.FUNDING_BALANCES_ROUTE, T.PAYMENT_ASSET))
    holdings_credit = _j({"amount_usd_cents": "<%d, or the next ten dollars above twice the refusal's ceiling>" % T.GAS_CREDIT_USD_CENTS, "reason": T.ADMIN_CREDIT_REASON % "<run>", "idempotency_key": "aer360-harness-<run>-%s-gas-<n>" % A.ESTATE["client_id"]})
    line("S7", "POST <%s>%s %s (Authorization: Bearer <%s>) — only where a payment's review below refuses %s: made at that review, before the run is created → expect 201: Harness Holdings' gas account credited, the balance in the platform's own figures, one credit per refusal sized by its ceiling (Spec T26 §2), then the review again; a second %s after it fails S7 naming both figures; a refusal in the platform's words fails S7; never made on a standing order" % (
        T.ADMIN_ENV_URL_KEY, T.ADMIN_CREDIT_ROUTE % "<Harness Holdings' aapAccountId>", holdings_credit, T.ADMIN_ENV_KEY_KEY, T.GAS_SHORTFALL, T.GAS_SHORTFALL))
    signers = names_in_words([A.PEOPLE[k].name for k in SIGNERS_IN_ORDER])
    for payment, row in zip(payments, three):
        tier_words = under_the_tiers(payment.amount, tier_alone, tier_two)
        payee = row["oneOff"]["address"] if "oneOff" in row else "<address of %s>" % payment.payee_name
        whose = (" — %s (Spec T24)" % T.OWNER_WALLET_WORDS) if real_chain else ""
        call = _j({"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": "<the %s contract the estate names>" % T.PAYMENT_ASSET, "data": "<balanceOf(%s)>" % payee}, "latest"]})
        line("S7", "POST %s %s → expect a 32-byte hex word: %s's %s balance in minor units before the payment%s (the chain's public RPC, read from the corridor harness's own skeleton at run time; a fault is the RPC's, and a proof it could not read is not a pass)" % (
            T.public_rpc_url(T.PAYEE_CHAIN), call, payment.payee_name, T.PAYMENT_ASSET, whose))
        if "oneOff" in row and real_chain:
            # Spec T24 §2: before the one-off is paid, the runs register says whether Spec 69's hold is provable this run
            line("S7", "GET /v1/sets (as %s) → the runs register, read for whether this estate has ever paid the owner's wallet on %s — any instruction not rejected, to any payee (setgates.ts, isDestinationNew), and HH-0001 pays it moments before — so the line says \"%s\" (a pass with the words, not a failure) or \"%s\" (Spec T24 §2)" % (
                clerk.name, T.PAYEE_CHAIN, T.ONE_OFF_ALREADY_PAID_SENTENCE, T.ONE_OFF_NEW_SENTENCE))
        line("S7", "POST /v1/sets/review %s (as %s) → expect the gates' review; %s; a %s refusal credits Holdings' gas once (the cure above, sized by this refusal's ceiling) and asks again (Spec T26 §2); %s" % (
            _j({"pays": [row], "duplicatesAcknowledged": False}), clerk.name, tier_words, T.GAS_SHORTFALL, repeat_judged))
        line("S7", "POST /v1/sets/review %s (as %s) — %s → expect the duplicate screen (%s) passed, its evidence ending \"%s\", every warning still naming a payment of an earlier run — the founder's press on PaymentEntry.tsx — and one note per warning confirmed, naming the earlier run the estate remembered; read before any gas is credited, so a payment that will not be made is never credited for; a refusal, or a gate that does not pass, creates nothing and fails S7 in the estate's words (Spec T28)" % (
            _j({"pays": [row], "duplicatesAcknowledged": True}), clerk.name, REPEAT_BOUND_WORDS, DUPLICATE_GATE, DUPLICATE_ACKNOWLEDGED_EVIDENCE))
        line("S7", "POST /v1/sets %s (as %s) → expect 201: the run in draft; duplicatesAcknowledged is true only where the duplicate screen named a payment of an earlier run and the second review saw its gate pass (Spec T28)" % (
            _j({"pays": [row], "duplicatesAcknowledged": acknowledged_or_not, "idempotencyKey": "aer360-harness-<run>-%s" % payment.key, "reference": "Harness payment %s" % payment.key}), clerk.name))
        line("S7", "POST /v1/sets/<run %s>/submit {} → expect status and approvalsRequired as the estate's band and destination rule decide; %s (%s): expected to %s; %s; %s" % (
            payment.key, payment.amount, T.PAYMENT_ASSET, payment.expect, Runner.road_words(payment.key), tier_words))
        line("S7", "POST /v1/approvals/<run %s>/challenge {} then /approve %s (as %s in turn while the run waits: the holder, the clerk, then the approver and the third party) → expect the estate's answer to each in its words — ROLE_NOT_GRANTED where it admits the approver standing alone — until status approved; a refusal is never retried" % (
            payment.key, _j({"response": "<assertion over the challenge>"}), signers))
        line("S7", "POST %s {} (as %s) → expect setStatus settled and the instruction confirmed with its txHash: the platform reported the operation %s (Spec 104 §2)" % (
            T.SET_EXECUTE_ROUTE % ("<run %s>" % payment.key), clerk.name, T.PLATFORM_LANDED))
        line("S7", "GET /v1/sets/<run %s> → expect the run as the register shows it, read until its instruction is terminal" % payment.key)
        line("S7", "POST %s %s → expect %s's %s balance after, risen by exactly %s; otherwise the payment fails naming the two figures" % (
            T.public_rpc_url(T.PAYEE_CHAIN), call, payment.payee_name, T.PAYMENT_ASSET, payment.amount))
    line("S7", "GET %s?limit=%d (as %s; every page by its nextCursor) → expect one %s row per payment that landed: userOpHash, the handleOps txHash, gasDebitUsdCents and gasDebit in the platform's own figures; each payment is judged on the run's status, the userOpHash, the txHash and the payee's balance risen by its amount, the gas debited reported beside it (Spec T14 §4)" % (
        T.AUDIT_EXPORT_ROUTE, T.AUDIT_EXPORT_LIMIT, founder.name, T.INSTRUCTION_CONFIRMED))
    line("S7", "GET %s (as %s), GET %s (as %s), GET %s (as %s), GET %s (as %s) → the money after: both workspaces' %s and gas accounts, for S10's count" % (
        T.FUNDING_BALANCES_ROUTE, clerk.name, T.FUNDING_BALANCES_ROUTE, treasurer, T.GAS_ACCOUNT_ROUTE, clerk.name, T.GAS_ACCOUNT_ROUTE, treasurer, T.PAYMENT_ASSET))
    # S7s-1 — Spec T29 §3.3, §0a: the SOL payment from the first Solana wallet to the second, under the one-dollar total and the sandbox allowance at the estate's valuation
    sol_amount = "<lamports of the book's SOL amount, aer360_answers.SOLANA_PAYMENT_SOL: the owner's figure>"
    sol_row = {"payeeAddressId": "<address of %s>" % A.SOLANA_PAYEE_NAME, "asset": T.SOL, "chain": T.SOLANA_CHAIN, "amountMinor": sol_amount, "invoiceRef": A.SOLANA_PAYMENT_INVOICE}
    holdings_road = "POST %s {} then GET %s" % (T.REFRESH_ROUTE, T.OVERVIEW_ROUTE)
    line("S7s-1", "[read] the estate's own limit for one transaction, as the workspace states it to every session (%s; Spec AER360-ONE-1b) → no call: the estate holds no allowance in all any more (Spec AER360-PLAIN-2, item 2), and the road that answered one is no longer asked (Spec T35)" % A.ESTATE_LIMIT_FIELD)
    line("S7s-1", "[book] aer360_answers.SOLANA_PAYMENT_SOL → the owner's figure in SOL, written in the book by him (the brief writes none, Spec T29 §0a.3); None: the first wallet's address is printed and S7s-1 stops FAILED — prerequisite: \"%s\"" % T.SOLANA_AMOUNT_NOT_WRITTEN_SENTENCE)
    line("S7s-1", "GET /v1/payees (as %s) — only where S6s left no record of the Solana payee (a run resumed here) → expect %r on solana at the second wallet's address, whitelisted" % (clerk.name, A.SOLANA_PAYEE_NAME))
    line("S7s-1", "%s (as %s; again every %d s, up to --funds-wait, default %d s) → the first Solana wallet's SOL through the estate's holdings road, never a node of the harness's own: at least the payment plus the %s reserve (fees.ts), else the station records itself waiting and moves nothing (Spec T29 §0a.3); a closed road skips the wallet with %s, and the review below says so by name" % (
        holdings_road, clerk.name, int(FUNDS_POLL_SECONDS), int(FUNDS_WAIT_SECONDS), T.sol_words(T.FEE_RESERVE_LAMPORTS), T.SOLANA_ROAD_CLOSED))
    line("S7s-1", "%s (as %s) → the payee wallet's SOL before the payment" % (holdings_road, clerk.name))
    line("S7s-1", "POST /v1/sets/review %s (as %s) → expect the gates' review priced in the estate's own valuation (never a price of the harness's own); the gas gate's Solana leg reads the fee and the top-up where the lamports fall short; on a closed road the leg refuses %s and the station passes as truth told, zero moved; %s" % (
        _j({"pays": [sol_row], "duplicatesAcknowledged": False, "walletId": "<the first Solana wallet's walletId>"}), clerk.name, T.SOLANA_ROAD_CLOSED, repeat_judged))
    line("S7s-1", "POST /v1/sets/review %s (as %s) — %s → expect the duplicate screen (%s) passed, its evidence ending \"%s\" (Spec T28)" % (
        _j({"pays": [sol_row], "duplicatesAcknowledged": True, "walletId": "<the first Solana wallet's walletId>"}), clerk.name, REPEAT_BOUND_WORDS, DUPLICATE_GATE, DUPLICATE_ACKNOWLEDGED_EVIDENCE))
    line("S7s-1", "[judge] the review's value against the one-dollar total and the estate's limit for one transaction → the book's payments on %s plus this one at the estate's valuation at most %s, else FAILED — prerequisite \"%s\"; the payment at most the estate's limit where its row carries one, else \"%s\"; nothing created on either stop (Spec T24; Spec T35)" % (
        T.PAYEE_CHAIN, usd(T.ONE_DOLLAR_MINOR // 10000), NO_ROOM_UNDER_THE_DOLLAR, ABOVE_THE_ESTATE_LIMIT))
    line("S7s-1", "POST <%s>%s %s (Authorization: Bearer <%s>) — only where the review refuses %s → expect 201: Harness Holdings' gas account credited once, sized by the refusal's ceiling, then the review again (Spec T26 §2)" % (
        T.ADMIN_ENV_URL_KEY, T.ADMIN_CREDIT_ROUTE % "<Harness Holdings' aapAccountId>", holdings_credit, T.ADMIN_ENV_KEY_KEY, T.GAS_SHORTFALL))
    line("S7s-1", "POST /v1/sets %s (as %s) → expect 201: the run in draft, leaving the first Solana wallet under its own Ed25519 key" % (
        _j({"pays": [sol_row], "duplicatesAcknowledged": acknowledged_or_not, "walletId": "<the first Solana wallet's walletId>", "idempotencyKey": "aer360-harness-<run>-PS1", "reference": "Harness payment PS1"}), clerk.name))
    line("S7s-1", "POST /v1/sets/<run PS1>/submit {} → expect status and approvalsRequired as the estate's band and destination rule decide: under the hold at the estate's valuation, so no second hand")
    line("S7s-1", "POST /v1/approvals/<run PS1>/challenge {} then /approve %s (as %s in turn while the run waits) → expect the estate's answer to each in its words until status approved; a refusal is never retried" % (
        _j({"response": "<assertion over the challenge>"}), signers))
    line("S7s-1", "POST %s {} (as %s) → expect setStatus settled and the instruction confirmed with its signature as its hash: the module built the message, the sponsor topped the fee up first where the lamports fell short, the cluster signed the bytes through BIS 100, the estate broadcast through the first endpoint and read the confirmation from both (Spec AER360-SOL-114 §3.6); a refusal in the estate's words — %s, %s, %s — never retried; the cluster's \"%s\" is filed under the Group 100 findings, the rule unnamed (Spec T29 §0a.5)" % (
        T.SET_EXECUTE_ROUTE % "<run PS1>", clerk.name, T.SOLANA_SOURCES_DISAGREE, T.SOLANA_TOPUP_FAILED, T.SOLANA_TOPUP_EXPIRED, T.PARTY_0_DENIED))
    line("S7s-1", "GET /v1/sets/<run PS1> → expect the run as the register shows it, read until its instruction is terminal: the hash a base58 signature of 64 bytes")
    line("S7s-1", "%s (as %s) → the payee wallet's SOL after, risen by exactly the amount" % (holdings_road, clerk.name))
    line("S7s-1", "GET %s?limit=%d (as %s; every page by its nextCursor) → expect %s with road solana — the digest, the blockhash, feeLamports, and the top-up where one was made (operationId, reserveLamports, debit, sentReported) — and %s with the signature and the slot; the payment judged on the run's status, the signature, the two rows and the payee's SOL risen by its amount; written down beside the wallets at ~/.aer360-harness/%s/%s" % (
        T.AUDIT_EXPORT_ROUTE, T.AUDIT_EXPORT_LIMIT, founder.name, T.INSTRUCTION_SIGNING, T.INSTRUCTION_CONFIRMED, A.ESTATE["client_id"], T.SOLANA_WALLETS_FILE))
    # S7s-2 — Spec T29 §3.4: the curve belt, judged at the door before any road
    line("S7s-2", "GET /v1/payees (as %s) — only where S6s left no record of the Solana payee → expect %r on solana, whitelisted" % (clerk.name, A.SOLANA_PAYEE_NAME))
    line("S7s-2", "POST /v1/sets/review %s (as %s) → expect 422 %s: \"%s\" — the curve belt (payoutsets.ts assertCurveForChain), judged at the door whether the road is open or closed: the funding wallet's key is %s and a SOL payment needs %s; the detail names curve, required and the cause; nothing dialled" % (
        _j({"pays": [dict(sol_row, invoiceRef=A.SOLANA_PROBE_INVOICE)], "duplicatesAcknowledged": False}), clerk.name, T.WALLET_CURVE_MISMATCH, T.SOLANA_REFUSAL_SENTENCES[T.WALLET_CURVE_MISMATCH], T.EVM_CURVE, T.SOLANA_CURVE))
    line("S7s-2", "GET /v1/sets (as %s) → expect no run carrying %s: the belt dialled nothing" % (clerk.name, A.SOLANA_PROBE_INVOICE))
    # S7s-3 — Spec T29 §3.5: the holdings after the payment
    line("S7s-3", "%s (as %s) → the Solana wallets' holdings after S7s-1 through the estate's own road: each wallet's SOL and its USDC (zero where no token account stands), from the two-source reader (services/holdings.ts); on a closed road the refresh skips the wallet with %s and the overview shows its row with no figure" % (
        holdings_road, clerk.name, T.SOLANA_ROAD_CLOSED))
    line("S7s-3", "GET /v1/payees (as %s) → expect the Solana payee's solanaUsdcAccount unchanged since S6s" % clerk.name)
    # S7b-1 to S7b-4 — Spec T32 item 5: held, not paid — a set's review and a run each offered one satoshi on the estate's Bitcoin row and refused in the
    # estate's sentence; the imported file's door and the deposit door are not walked, and say so by name
    bitcoin_probe_row = lambda invoice: {"oneOff": {"chain": bitcoin_row_words, "address": bitcoin_address_words, "declared": True, "payeeName": A.BITCOIN_ONE_OFF_NAME},  # noqa: E731
                                         "asset": T.BTC, "chain": bitcoin_row_words, "amountMinor": str(T.BITCOIN_PROBE_SATOSHIS), "invoiceRef": invoice}
    line("S7b-1", "POST /v1/sets/review %s (as %s) → expect %s — on the answer itself, or on the review's gate row with the review not acceptable (the gate row in setgates.ts); nothing created" % (
        _j({"pays": [bitcoin_probe_row(A.BITCOIN_SET_INVOICE)], "duplicatesAcknowledged": False}), clerk.name, held_not_paid))
    line("S7b-1", "GET /v1/sets (as %s) → expect no run carrying %s: a review creates nothing" % (clerk.name, A.BITCOIN_SET_INVOICE))
    line("S7b-2", "[not walked] POST /v1/imports/:importId/review → %s" % T.BITCOIN_IMPORT_NOT_WALKED_SENTENCE)
    line("S7b-3", "POST /v1/sets %s (as %s) → expect %s; a run created is a finding, left as the estate made it and never submitted, approved or executed" % (
        _j({"pays": [bitcoin_probe_row(A.BITCOIN_RUN_INVOICE)], "duplicatesAcknowledged": False, "idempotencyKey": "aer360-harness-<run>-%s" % A.BITCOIN_RUN_KEY,
            "reference": "Harness bitcoin probe %s" % A.BITCOIN_RUN_KEY}), clerk.name, held_not_paid))
    line("S7b-3", "GET /v1/sets (as %s) → expect no run carrying %s: nothing was created" % (clerk.name, A.BITCOIN_RUN_INVOICE))
    line("S7b-4", "[not walked] POST /v1/deposits → %s" % T.BITCOIN_DEPOSIT_NOT_WALKED_SENTENCE)
    # S7p-1, S7p-2, S7h, S7t-1, S7t-2 — Spec T35 group 5: what the estate has gained, walked at no cost; each reads or is refused, none pays and none moves anything
    limited = A.PEOPLE[A.PERSON_LIMIT["person"]]
    limit_cents = A.PERSON_LIMIT["per_payment_cents"]
    probe_minor = lambda cents: str(cents * 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2))  # noqa: E731
    probe_pay = lambda cents, invoice: {"payeeAddressId": "<address id of %s on %s>" % (T.PAYEES[0]["name"], T.PAYEE_CHAIN), "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN,  # noqa: E731
                                        "amountMinor": probe_minor(cents), "invoiceRef": invoice}
    line("S7p-1", "[read] this run's own wallet-account charter, as S5 wrote it → the limit for a named person (PN2: %s, at most US$%s in one payment from %s); where this run wrote none, skipped by name and never counted as passed: \"%s\"" % (
        limited.email, A.PERSON_LIMIT["per_payment_usd"], A.WALLET_ACCOUNT_NAME, T.PERSON_LIMIT_NOT_WRITTEN_SENTENCE % "<why>"))
    line("S7p-1", "POST /v1/sets/review %s (as %s) → expect refused %s in the estate's sentence, \"%s\" — on the answer itself (422), or on the review's gate %s with the payment refused on its own row and the review not acceptable (Spec AER360-PLAIN-2, item 6); the payment's own figure in that sentence is the estate's valuation, printed and not matched; nothing created" % (
        _j({"pays": [probe_pay(limit_cents + A.PROBE_ONE_CENT, A.PERSON_LIMIT_PROBE_INVOICE)], "duplicatesAcknowledged": False}), limited.name, A.PERSON_LIMIT_EXCEEDED,
        A.person_per_payment_limit_sentence(limited.email, limit_cents, limit_cents + A.PROBE_ONE_CENT), A.PERSON_LIMIT_GATE))
    line("S7p-1", "GET /v1/sets (as %s) → expect no run carrying %s: a review creates nothing" % (limited.name, A.PERSON_LIMIT_PROBE_INVOICE))
    line("S7p-2", "GET /v1/invites (as %s) → the invitation register, read for a sign-in of the harness's own that may enter a payment and that no redeemed invitation names by its work email — the founder's first key, if it is one; where every such sign-in is named, skipped by name and never counted as passed: \"%s\"" % (
        founder.name, T.NO_UNNAMED_SIGN_IN_SENTENCE % "<what the register names>"))
    line("S7p-2", "POST /v1/sets/review %s (as the person whose sign-in no invitation names) → expect refused %s in the estate's sentence, \"%s\" — whatever the payment's size (Spec AER360-PLAIN-4 to PLAIN-6); nothing created" % (
        _j({"pays": [probe_pay(A.PROBE_ONE_CENT, A.UNNAMED_SIGN_IN_PROBE_INVOICE)], "duplicatesAcknowledged": False}), A.PERSON_LIMIT_SIGN_IN_UNNAMED, A.PERSON_LIMIT_SIGN_IN_UNNAMED_SENTENCE))
    line("S7p-2", "GET /v1/sets (as that person) → expect no run carrying %s: a review creates nothing" % A.UNNAMED_SIGN_IN_PROBE_INVOICE)
    line("S7h", "GET %s (as %s) → expect the Holdings read (Spec AER360-HOLD-1): the close it was read at (closeDate, asOf) and, under the group `%s` headed \"%s\", one line for each asset on each network with the wallets that hold it — each line's total the sum of its wallets to the last unit, no number where a balance could not be read, a worth only where every amount was priced, the lines largest worth first; with no completed close, \"%s\" and no line; no such road, and the station is skipped by name" % (
        T.HOLDINGS_ROUTE, founder.name, T.HOLDINGS_ESTATE_GROUP, T.HOLDINGS_OF_THIS_ESTATE, T.HOLDINGS_NO_CLOSE_SENTENCE))
    line("S7h", "GET %s (as %s) → the Wallets register, so that each wallet under a line is held to being one the register lists; the figures are the close's own and are compared with no balance read after the payments" % (
        T.WALLETS_REGISTER_ROUTE, founder.name))
    line("S7t-1", "GET %s (as %s) → expect the Actions page's own read (Spec AER360-TRAIL-1): requests, newest first, each with its acts; the first page alone is asked for, with no parameter" % (T.ACTIONS_ROUTE, founder.name))
    line("S7t-1", "GET %s?limit=%d (as %s) → the trail the page is read from: each act on the page is told by the trail's own id (audit_id) and held to the label, the sentence, the group and the part %s gives its kind; a kind with no words is a finding, and a kind that is the machinery's own is not shown" % (
        T.AUDIT_EXPORT_ROUTE, T.AUDIT_EXPORT_LIMIT, founder.name, ACT.ACTIONS_SOURCE))
    line("S7t-2", "GET %s (as %s), followed by its cursor for at most %d pages → expect the inbox's Completed list (Spec AER360-TRAIL-1): each request this run's people signed — a payee's address promoted on their presses, a run they signed, a change to the charter they approved — read back as completed, found by the id the estate gave it; the row's own words are printed and not matched; where they signed none, skipped by name" % (
        T.COMPLETED_ROUTE, founder.name, T.COMPLETED_PAGES_AT_MOST))
    # S8
    line("S8", "GET /v1/journey → printed: the stage, the stages done")
    line("S8", "GET /v1/workspace/readiness → printed: transactable True once the wallet exists (False, reason \"%s\", before it), and the funding wallet's address" % NO_FUNDING_WALLET_REASON)
    # S9
    line("S9", "[out of scope] the tour's answers as Claude would see them: the harness is the founder, not Claude")
    # S10
    line("S10", "[compare] the read-back of each interview word for word with the answers given, as readback() spells them")
    line("S10", "[compare] the compiled charter (the compile answer) with the read-back: the figures, the rosters, the networks; GET /v1/onboarding/charter for its standing")
    line("S10", "[compare] the compiled charter's Spec 92 fields with the answers given: payeeApproval (C11A — the change approvers, the census of %d at a quorum of %d), payeeVenueContracts (C19 — %s), holder (WO1 — %s, by_person, %s), signingTiers.holderAloneUpToCents (WO3 — %s) and twoSignaturesUpToCents (WO4 — %s), and WO2's third party among the signers; the read-back's WO3 and WO4 as the book wrote them and never as the written US$1.00, and C19's door line" % (
        len(A.WHITELIST_ROSTER), A.WHITELIST_QUORUM, venue_law_of_the_book(), A.PEOPLE[A.WALLET_HOLDER].name, A.WALLET_HOLDER_TITLE,
        A.MONEY["holder_alone_cents"], A.MONEY["two_signatures_cents"]))
    line("S10", "GET /v1/journey, GET /v1/onboarding/charter, GET /v1/payees, GET /v1/sets, GET /v1/invites → [compare] the journey stage with what the registers hold")
    line("S10", "[check] every money figure the server returned against the minor-unit law (money.ts): an integer string of minor units, never a float")
    line("S10", "[check] every refusal met in S1 to S9 for Rule 13: it names what happened and who refused; a bare status or a generic sentence is a finding")
    line("S10", "[compare] the People register with the invitations sent, and the credential id each session carries")
    line("S10", "[compare] the payees register with the whitelist the charter enforces and with what Ada approved")
    line("S10", "GET %s?limit=%d → [compare] the trail's %s row for each seat S4 moved: the ceremony's id, seatEmail, via %s, and signerNames naming every signer (Spec T15 §3); the note about a seat still bound to a retired passkey is dropped where S4 moved it" % (
        T.AUDIT_EXPORT_ROUTE, T.AUDIT_EXPORT_LIMIT, T.ROSTER_SEAT_REBOUND, T.VIA_ROSTER_CHANGE))
    line("S10", "[compare] the money moved (Spec T14 §5): Harness Treasury's %s before and after, Harness Holdings' %s before and after, the sum of the three payments (%s), and each workspace's gas account before and after against the credits made in this run (only on the review's %s, Spec T26 §3.4) less its gas debits — one note, and a finding where any pair does not reconcile to the cent" % (
        T.PAYMENT_ASSET, T.PAYMENT_ASSET, Runner.payments_need()[1], T.GAS_SHORTFALL))
    # S11
    line("S11", "POST /v1/workspace/display-currency %s without x-csrf-token → expect 401 NOT_AUTHENTICATED" % _j({"displayCurrency": A.ESTATE["display_currency"]}))
    line("S11", "POST /v1/onboarding/interviews/<policy interview>/confirm/options {} then /confirm as Ben with the founder's passkey → expect a refusal by name")
    line("S11", "POST /v1/invites %s (as %s) → expect 201; then invite/options and invite/verify → a viewer's session" % (_j({"displayName": A.PEOPLE[A.VIEWER_INVITED].name, "email": A.PEOPLE[A.VIEWER_INVITED].email, "role": "viewer"}), founder.name))
    for route in ("POST /v1/payees", "POST /v1/sets", "POST /v1/invites", "POST /v1/onboarding/interviews/<policy interview>/answers"):
        line("S11", "%s (as %s, a viewer) → expect 403 ROLE_NOT_GRANTED naming the room" % (route, A.PEOPLE[A.VIEWER_INVITED].name))
    line("S11", "POST /v1/invites %s → expect 422 INVITE_ROLE_NOT_AVAILABLE, refused by name" % _j({"displayName": "Principal probe", "email": "harness+principal@aeredium.io", "role": "principal"}))
    line("S11", "POST /v1/onboarding/interviews %s → a probe draft; POST .../answers %s → expect 400 ANSWER_INVALID (not asked given the answers so far)" % (_j({"interviewType": "policy"}), _j({"questionId": "B4", "value": {"choices": []}})))
    line("S11", "POST /v1/onboarding/interviews/<policy draft>/compile {} → expect 409 INTERVIEW_NOT_OPEN: the compiler reads only confirmed interviews")
    line("S11", "POST /v1/onboarding/interviews %s → a probe draft walked to O1; POST .../answers %s → expect 400 ANSWER_INVALID (an amount is a whole number of cents)" % (
        _j({"interviewType": "wallet_account"}), _j({"questionId": "O1", "value": {"cents": "fifty thousand dollars"}})))
    line("S11", "POST /v1/auth/login/options then /verify twice with the same nonce, issuedAtMs and challenge → expect the second refused 403 STEP_UP_STALE: challenge already used")
    line("S11", "POST /v1/auth/login/verify with an assertion whose rpIdHash is SHA-256('not-the-estate.invalid') → expect 403 STEP_UP_INVALID")
    line("S11", "POST /v1/payees %s → expect a refusal, or the estate's acceptance recorded" % _j({"displayName": "Checksum probe", "addresses": [{"chain": T.PAYEE_CHAIN, "address": T.wrong_checksum(T.address("CHECKSUM_PROBE_ETHEREUM"))}]}))
    venue_body = _j({"displayName": "Venue probe", "addresses": [{"chain": T.PAYEE_CHAIN, "address": "<the corridor's tables.py %s, read at run time>" % T.UNISWAP_V3_ARBITRUM}]})
    if venue_law_of_the_book() == "refused":
        line("S11", "POST /v1/payees %s → expect %d %s: %s (the book answers %s %s; the live run reads the compiled policy charter's payeeVenueContracts); an acceptance is the finding" % (
            venue_body, PAYEE_IS_VENUE_CONTRACT_STATUS, PAYEE_IS_VENUE_CONTRACT, payee_is_venue_contract_sentence(ESTATE_VENUE_NAMES["uniswap_v3"], T.PAYEE_CHAIN),
            VENUE_CONTRACT_QUESTION_ID, _j(A.POLICY_ANSWERS["C19"]["choice"])))
    else:
        line("S11", "POST /v1/payees %s → expect 201, accepted, as the law says (%s; the book answers %s %s, and the live run reads the compiled policy charter's payeeVenueContracts); a refusal is the finding" % (
            venue_body, VENUE_RULING, VENUE_CONTRACT_QUESTION_ID, _j(A.POLICY_ANSWERS["C19"]["choice"])))
    p3 = payments[2]
    if int(T.minor_units(p3.amount, 2)) >= int(A.MONEY["per_payment_cents"]):
        line("S11", "[check] S7's P3 (%s %s, above the per-payment limit) was not released without approval" % (p3.amount, T.PAYMENT_ASSET))
    else:
        line("S11", "[check] S7's P3 (%s %s) is under the %s hold (O2) on the one-dollar book (Spec T24), so the probe is counted not made: no payment of this run is above the per-payment limit, and the estate rightly asks no approval for it" % (
            p3.amount, T.PAYMENT_ASSET, usd(A.MONEY["per_payment_cents"])))
    line("S11", "POST /v1/approvals/<run P3>/challenge {} then /approve (as %s, who entered it) → expect a refusal in the charter's words" % clerk.name)
    line("S11", "POST /v1/onboarding/interviews/<policy interview>/confirm/options {} then /confirm (as %s) → expect 409 INTERVIEW_NOT_OPEN: confirm happens at the read-back" % founder.name)
    # Spec T35: two probes that cost nothing — a press for a wallet that names no principal (step one alone), and the review of one payment above the estate's limit
    line("S11", "GET %s (as %s) → the Wallets register, read for whether its rows state a principal (Spec AER360-PRINCIPAL-1): the press below is made only at an estate that records one, and is counted not made elsewhere" % (
        T.WALLETS_REGISTER_ROUTE, founder.name))
    line("S11", "POST %s %s (as %s) — step one alone, and nothing after it → expect 422 %s in the estate's sentence, \"%s\" (Spec AER360-PRINCIPAL-1); nothing is signed and no wallet is born whatever the answer; an acceptance is the finding" % (
        T.WALLET_PRESS_OPTIONS_ROUTE, _j({"whose": A.SOLANA_WALLET["whose"], "chain": A.SOLANA_WALLET["chain"]}), founder.name, A.WALLET_PRINCIPAL_REQUIRED, A.WALLET_PRINCIPAL_REQUIRED_SENTENCE))
    line("S11", "POST /v1/sets/review %s (as %s) → expect refused %s in the estate's sentence for its own limit, \"%s\" (the figure is the estate's row's, read from the workspace: two dollars unless AEREDIUM set another; Spec AER360-ONE-1b) — on the answer itself or on its gate %s; where the workspace states no limit the probe is counted not made; nothing is created and nothing is paid" % (
        _j({"pays": [{"payeeAddressId": "<address id of %s on %s>" % (T.PAYEES[0]["name"], T.PAYEE_CHAIN), "asset": T.PAYMENT_ASSET, "chain": T.PAYEE_CHAIN,
                      "amountMinor": "<one cent above the estate's limit for one transaction>", "invoiceRef": A.ESTATE_LIMIT_PROBE_INVOICE}], "duplicatesAcknowledged": False}),
        clerk.name, A.SANDBOX_PAYMENT_CEILING, "One transaction of your estate may not exceed <the limit> while your estate is in limited mode. Make the payment <the limit> or less.", A.SANDBOX_BOUND_GATE))
    line("S11", "GET /v1/sets (as %s) → expect no run carrying %s: a review creates nothing" % (clerk.name, A.ESTATE_LIMIT_PROBE_INVOICE))
    line("S11", "DELETE /v1/onboarding/interviews/<policy draft>, DELETE /v1/onboarding/interviews/<account draft> → the probe drafts deleted")
    # S12
    line("S12", "[measure] every call's wall time; every call over %.0f seconds; the ten slowest with their routes" % SLOW_CALL_SECONDS)
    line("S12", "[measure] the calls the interviews needed, and how many were reads a browser would not make (a question served twice, a read-back fetched twice)")
    line("S12", "[measure] the size of the largest answer; any 5xx retried once after %.0f seconds, both answers kept" % RETRY_AFTER_5XX_SECONDS)
    # S14 — Spec T19 §1: the write that waits for approvals (AER 360 Spec 109) — a second wallet account at a quorum of two, signed by two people
    approvals = A.approvals_account_answers()
    approver_names = [A.PEOPLE[k].name for k in A.APPROVALS_APPROVERS]
    first_approver, second_approver = approver_names[0], approver_names[1]
    viewer_name = A.PEOPLE[A.VIEWER_INVITED].name
    line("S14", "GET %s (as %s) → expect every write of the estate that waits for approvals (Spec 109); a wallet-account interview named %s standing %s is resumed here and never started twice; an estate before Spec 109 answers the route unknown and S14 stops (FAILED — prerequisite: AER 360 Spec 109 not live)" % (
        T.ONBOARDING_CEREMONIES_ROUTE, founder.name, A.APPROVALS_ACCOUNT_NAME, T.INTERVIEW_AWAITING_APPROVALS))
    line("S14", "POST /v1/onboarding/interviews %s — only where no such write waits → expect 200: the interview id and its first page; where the plan's capacity (Spec 97) refuses a second account the refusal is reported in the estate's words and S14 stops" % _j({"interviewType": "wallet_account"}))
    for q in A.expected_walk("wallet_account"):
        line("S14", "POST /v1/onboarding/interviews/<approvals interview>/answers %s → expect 200: the next page (%s)%s" % (
            _j({"questionId": q.id, "value": approvals[q.id]}), q.kind, " — this account's own answer, the rest the book's for the first (Spec T19 §1)" if q.id in ("WN", "WQ", "WA1") else ""))
    line("S14", "GET /v1/onboarding/interviews/<approvals interview>/readback → expect the account's charter in plain sentences")
    line("S14", "POST /v1/onboarding/interviews/<approvals interview>/confirm/options {} → expect the digest-bound challenge")
    line("S14", "POST /v1/onboarding/interviews/<approvals interview>/confirm %s → expect 200: state confirmed" % _j({"issuedAtMs": "<issuedAtMs>", "response": "<assertion>"}))
    line("S14", "POST /v1/onboarding/interviews/<approvals interview>/compile {} → expect 202: state %s, interviewId and ceremonies — the list's creation held by the platform for %s at WQ %s (Spec 109), no charter and no receipt; a 200 (the write finished at once) fails S14, and a refusal is reported in the estate's words and stops it" % (
        T.INTERVIEW_AWAITING_APPROVALS, names_in_words(approver_names), A.APPROVALS_QUORUM))
    line("S14", "GET %s (as %s, then as %s, then as %s, and as %s where signed in) → expect the ceremony at 0 of %s with %s among maySign, callerMaySign true and callerName their own for each of the two and false with callerName null for the viewer, and the card's sentence as Spec 109's table composes it" % (
        T.ONBOARDING_CEREMONIES_ROUTE, founder.name, first_approver, second_approver, viewer_name, A.APPROVALS_QUORUM, names_in_words(approver_names)))
    line("S14", "POST /v1/onboarding/interviews/<approvals interview>/ceremonies/<pendingTxId>/sign/options {} (as %s) → expect 200: options with the challenge the estate derives from %s under the purpose %s, and issuedAtMs" % (
        first_approver, T.INTERVIEW_CEREMONY_BINDING % ("<workspace id>", "<approvals interview>", "<pendingTxId>", "<issuedAtMs>"), T.INTERVIEW_CEREMONY_PURPOSE))
    line("S14", "POST /v1/onboarding/interviews/<approvals interview>/ceremonies/<pendingTxId>/sign %s (as %s) → expect 200: state %s, signaturesCollected 1 of %s, callerHasSigned (Spec 109, item 4); a refusal (%s, %s, %s, %s, %s) is judged for Rule 13 and reported in the estate's words, never retried" % (
        _j({"issuedAtMs": "<issuedAtMs>", "response": "<assertion by %s's passkey over the challenge>" % first_approver}), first_approver, T.INTERVIEW_AWAITING_APPROVALS, A.APPROVALS_QUORUM,
        T.CEREMONY_NOT_LISTED, T.CEREMONY_CLOSED, APPROVER_ALREADY_SIGNED, SIGNATURE_NOT_COUNTED, PLATFORM_REFUSED))
    line("S14", "POST /v1/onboarding/interviews/<approvals interview>/ceremonies/<pendingTxId>/sign/options {} then …/sign %s (as %s, a second press) → expect 409 %s: the platform's record carries the signature and counts each signatory once, 1 of %s stand and nothing is signed again; a second signature counted is a finding" % (
        _j({"issuedAtMs": "<issuedAtMs>", "response": "<a second assertion by %s's passkey>" % first_approver}), first_approver, APPROVER_ALREADY_SIGNED, A.APPROVALS_QUORUM))
    line("S14", "POST /v1/onboarding/interviews/<approvals interview>/ceremonies/<pendingTxId>/sign/options {} (as %s) → expect 200: options with the challenge under the purpose %s, and issuedAtMs" % (second_approver, T.INTERVIEW_CEREMONY_PURPOSE))
    line("S14", "POST /v1/onboarding/interviews/<approvals interview>/ceremonies/<pendingTxId>/sign %s (as %s) → expect 200: state written and no ceremony — the count met, the same request finished the write as %s (Spec 109, item 4)" % (
        _j({"issuedAtMs": "<issuedAtMs>", "response": "<assertion by %s's passkey over the challenge>" % second_approver}), second_approver, second_approver))
    line("S14", "GET %s?limit=%d (as %s; every page by its nextCursor) → [compare] the trail: one %s row for the interview with credentialId and pressedBy %s's; two %s rows (%s, then %s), each the signer's own credential; %s naming the ceremony; no %s; at most one %s on the trail (Spec 109)" % (
        T.AUDIT_EXPORT_ROUTE, T.AUDIT_EXPORT_LIMIT, founder.name, T.INTERVIEW_WRITTEN, second_approver, T.CEREMONY_SIGNED, first_approver, second_approver, T.WRITE_AWAITING_APPROVALS, T.INTERVIEW_WRITE_FAILED, T.WALLET_BORN))
    line("S14", "GET %s (as %s) → expect the interview absent: no write waits once the count is met and the write finished" % (T.ONBOARDING_CEREMONIES_ROUTE, founder.name))
    line("S14", "GET /v1/onboarding/interviews/<approvals interview> → expect state written")
    line("S14", "GET /v1/workspace (as %s) → expect the funding wallet S5 gave the estate, unchanged: the write answered alreadyHeld and birthed no second one (Spec 109, item 5); the estate offers a browser no road onto the platform's approved-destinations list, so the list is judged by the estate's own record of the write, above" % founder.name)
    if start_at:
        if start_at not in STATION_IDS:
            raise HarnessError("no station called %s; the stations are %s" % (start_at, ", ".join(STATION_IDS)))
        cut = STATION_IDS.index(start_at)
        kept = [l for l in lines if STATION_IDS.index(l.split(" — ", 1)[0]) >= cut]
        return ["resume — POST /v1/auth/login/options {} and /verify for every stored passkey (%s)" % ", ".join(A.PEOPLE[k].name for k in (A.FOUNDER,) + A.AUTHORS_INVITED + (A.VIEWER_INVITED,))] + kept
    return lines


# ---------------------------------------------------------------------------
# The command line.
# ---------------------------------------------------------------------------
def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="The Estate Harness: walks AER 360 end to end as a founder (Spec T7).")
    parser.add_argument("--base", default=DEFAULT_BASE, help="the estate's base URL (default %s; %s for the demo estate)" % (DEFAULT_BASE, DEMO_BASE))
    parser.add_argument("--invite", help="the founder's one-time invitation link, first run only; never paste it into a chat")
    parser.add_argument("--treasury-invite", dest="treasury_invite", help="Harness Treasury's founder invitation link, the birth run only (Spec T14); never paste it into a chat")
    parser.add_argument("--from", dest="start_at", help="resume at a station, for example S5, signing in with the stored passkeys")
    parser.add_argument("--dry", action="store_true", help="print every call the harness would make, without connecting")
    parser.add_argument("--fresh", action="store_true", help="set the stored passkeys aside and enrol a new estate; refuses without --invite")
    parser.add_argument("--out", default=".", help="the folder the report is written to (default the working folder)")
    parser.add_argument("--store", default=STORE_DIR, help="where the passkeys are kept (default ~/.aer360-harness)")
    parser.add_argument("--funds-wait", dest="funds_wait", type=float, default=FUNDS_WAIT_SECONDS, metavar="SECONDS",
                        help="how long S7s-1 waits for the owner's SOL to reach the first Solana wallet, read through the estate's holdings road (default %d; Spec T29 §0a.3)" % int(FUNDS_WAIT_SECONDS))
    args = parser.parse_args(argv)
    if args.funds_wait <= 0:
        print("--funds-wait must be a positive number of seconds")
        return 2

    if args.dry:
        for line in dry_lines(args.base, args.start_at, with_invite=bool(args.invite) or not args.start_at):
            print(line)
        print("Dry run: nothing was sent.")
        return 0
    if args.fresh and not args.invite:
        print("--fresh refuses to run without a new --invite <link>: a second estate is a deliberate act.")
        return 2
    runner = Runner(args.base, args.store, args.invite, args.fresh, args.start_at, args.out, treasury_invite=args.treasury_invite, funds_wait=args.funds_wait)
    try:
        runner.run()
    except KeyboardInterrupt:
        print("Interrupted; the report is written with what ran.")
    except HarnessError as err:
        print(str(err))
        return 2
    finally:
        if runner.outcomes:
            path = runner.write_report()
            print("Report: %s" % path)
    return exit_code_of(runner.outcomes)


if __name__ == "__main__":
    sys.exit(main())
