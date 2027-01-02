"""
THE ANSWER BOOK (Spec T7): every question of the AER 360 interviews, with its kind and the
answer the harness gives, and the estate, the people, the money and the payments the spec
decided.

Read from the AER 360 code, not from memory: `apps/server/src/services/questioncatalog.ts` at
aeredium/AERAccounts commit cf3be4a (Spec 92, CATALOG_VERSION 14), whose option strings are copied
here byte for byte because the interview refuses a choice that is not one of the options offered
(`services/onboarding.ts`, validateValue); and `questioncatalog.v11.ts`, the frozen record of
version 11, which is the fixture the tests held this book against until Spec T11. Version 12
retired C16 and C16C ("how long may a held payment wait before it is refused automatically?"),
so the two ids are carried here with the words version 11 offered them in (commit 5492703^),
and are never served by an estate at version 12 or later.

SPEC T11 (21 September 2026): THE BOOK LEARNS CATALOG VERSION 14. The run of 21 September stopped
at S3 and S5 — "the answer book has no answer for policy question C11A" and "… for wallet_account
question WO1" — because Spec 92 gave the catalog seven questions the book did not know (C11A, C11C,
C19, WO1, WO2, WO3, WO4) and one new answer kind, `person_or_none`. The book answers the seven
below, states the version it answers (CATALOG_VERSION_ANSWERED), and the tests hold it against the
pages the estate served that night (tests/fixtures/aer360-served-2026-09-21.json) plus the seven.
The wire shape of the new kind (`services/onboarding.ts`, `case 'person_or_none'`) is
{choice: <option sentence>, person: {name, email}} behind the first option and {choice} alone
behind "No one". WO2 is a `list` whose one entry carries name, surname, email and title (CEO, CFO
or COO). WO3 and WO4 are `money` — {cents}, as every money answer — and they are the two fields in
the estate that arrive written, at one dollar; the book writes the real figure. The compiler
refuses at the read-back where WO4 is not above WO3, and where WA1's people plus WO2's person are
fewer than three (`tiersNeedThreePeople`).

SPEC T27 (8 October 2026): THE BOOK LEARNS CATALOG VERSION 15. AER 360 Spec AER360-115 (aeredium/
AERAccounts PR #137, merge commit b523cbf, live on production and demo the same day) asked the
company's two ceilings again, which version 11 had retired: C2, "Is there an amount so large that no
one in this company should ever make a payment of it — no approval, no exception?", and C3, "How much
is the maximum total of payments that can be made daily?". Both are `money`, both required, served
after C9 and before C10, refused at the page when blank or zero, and the charter does not compile
without both — so the book's next S3 would have stopped at C2 with "the answer book has no answer for
policy question C2". The book answers the two before a run stops rather than after (Spec T11's road,
taken early) and states the version it answers, 15. C2 is US$100.00 ({cents: "10000"}) and C3
US$1,000.00 ({cents: "100000"}): the figures every signing entry of Harness Holdings and Harness
Treasury already carries — the operator set them by the platform road on 1 October 2026, and the
once-run road of 8 October found both estates `already` at them — so the charter states a fact, not a
preference, and the harness's expectation is the charter's and cannot drift from it unnoticed (the
rule of Spec T9). At the write the estate converts the two figures to whole US dollars, rounded up,
and writes them as max_amount_per_tx_usd and max_amount_per_day_usd onto every signing entry it drew
up on its own account (`aer-accounts` and each "(author)" entry) where that limit stands at zero, and
keeps a limit that already stands (services/charterceilings.ts): the write of a re-answered interview
fills nothing and its read-back says the standing limits are kept; the write of a fresh estate fills
`aer-accounts` and "Harriet (author)" with 100 and 1,000 and its read-back says they are written. The
tests hold the two pages against tests/fixtures/aer360-version-15-added.json, the version-15 record
beside the record of 21 September, and hold C2 at or above O2 and C3 at or above O1, so the book never
answers the company's ceilings beneath its own wallet's figures. The one-dollar book (Spec T24) is
untouched — every payment is at most US$0.50, under O2's hold, under WO3's figure and far under C2 —
and nothing else in the book changes: no payment, no payee, no person, no hold, no tier.

THE LAW OF THIS FILE. The harness never improvises an answer. A question the book does not know
stops the run at that station with the question's id, prompt and kind printed word for word,
because a moved catalog is a finding, not something to improvise around. A choice the served
page does not offer stops it the same way, with the options the page offered printed beside it.

WHAT THE SPEC DECIDED, AND WHAT THE BOOK DECIDED WHERE THE SPEC LEFT IT TO THE HARNESS:

  The company is Harness Holdings Pty Ltd, Australia, displayed in AUD. The people, as the
  census names them: Harriet Founder, the founder, level 1; Ada Approver, who approves payments;
  Ben Signatory, who signs changes to the rules; Cora Clerk, who enters payments. Work emails at
  harness+<first>@aeredium.io. The census offers four payment parts (Enter, Review, Authorise,
  Release payments); Ada is 'Release payments', Cora 'Enter payments', Harriet and Ben 'Authorise
  payments'. The rules: one approver for every payment (C10 = 1, C11 names Ada) and two for a
  change of rules (C12 = 2; the catalog offers no roster for changes — the change roster is the
  census, A8, so "the founder and Ben" cannot be written narrower than "two of the four named");
  sight granted to no level beneath (B4 unticked, and not served while A9 is No); no levels
  beneath (A9 No); no agents yet (A11 No). Recovery: the least the catalog allows (R1 No).
  Every other question: the catalog's recommended answer where it offers one, otherwise the
  answer written here.

  C15 (may the preparer also count among those who release) is answered Yes, and WA2 the same
  in the account's words — one fact, one field (`approvallaw.ts`). The invitation road enrols
  every author under the ONE role-bearing credential the account carries (`services/invites.ts`,
  roleBearingCredentialIds), so Ada, Ben and Cora hold the founder's credential id; a No would
  refuse every approval as a self-approval and the walk would stop at the first payee. Yes lets
  the walk reach the payments, and S10 and S11 report what the estate does with one credential
  worn by four people. WA2's No is also refused at the page beside a single named approver
  (`crosschecks.ts`, SEPARATION_DEADLOCK_CHECKS).

  The seven of catalog version 14 (Spec T11): C11A answers that a new payee is approved by the
  people who may change the rules, at the number set for a change — the census at C12's count of
  two, which is the roster T10 asserts in S6 (Ada and Ben, two of four). C11C is asked only behind
  C11A's third answer and is not served behind that one; it is written all the same, as no entries,
  so a walk that reaches it is answered and reported rather than stopped. C19 answers No — only
  wallets held by people or companies: Harness Holdings pays people and companies, the stipulation
  is the tighter law, and it is the one that proves the chain. WO1 names Ben Signatory as the one
  person who holds the wallet — he is its Officer — and WO2 names Harriet Founder, CEO, as the third
  party to its activation and its largest payments. WO3 is 2.00 (the holder alone) and WO4
  10.00 (two signatures enough) — Spec T14 scaled both by a thousand, as every money answer. WA1
  gains Ben beside Ada, so the tiers name three people (Ada, Ben, Harriet) and the read-back is not
  refused; WQ stays at one.

  The money is entered in the base the interview records — "Recorded in US dollars, the base;
  your display currency is shown beside it as you type" (MONEY_NOTE). SPEC T14 (22 September 2026,
  amended 22:35): THE BOOK PAYS IN CENTS. The sandbox estate pays on real chains with real USDC, by
  design, and the book's three payments totalled US$18,249.99 — a sandbox that costs eighteen thousand
  dollars a run is not a sandbox, and one that never pays proves nothing — so every money answer and
  expectation of Harness Holdings is scaled by one thousand: per payment 10.00 (O2, and P3 of the
  payroll dialect), per day 50.00 (O1, and X2), the treasury ceiling 250.00 (T1, in the book for the
  treasury dialect the operating account does not walk), the tiers 2.00 (WO3) and 10.00 (WO4); the
  payments P1 1.25 (within the holder's figure), P2 4.99 (two signatures) and P3 12.00 (three). The
  payments are made in USDC, so 12.00 is above 10.00 whatever the day's AUD rate; the display lens
  the page returns is printed in the report. Nothing else in the book changed. SPEC T18 (24 September 2026,
  from Bear's ruling "Let's move to Arbitrum."): THE BOOK PAYS ON ARBITRUM. C9 answers the network AER 360
  Spec 106 added to the catalog's offer, `Arbitrum One`, which the compiler writes as the registry's id
  `arbitrum`; the chain is one word in one place, aer360_tables.PAYEE_CHAIN, and the payments, the payees,
  the venue probe and every sentence that names a chain follow it. OTHER_NETWORKS mirrors 106's served list
  exactly. The tiers, the holds, the three payments and their outcomes stand as T14 left them; the payee keys
  keep the names they were first minted under (`NORTHWIND_ETHEREUM`, `CONTOSO_ETHEREUM`: the suffix records
  where the label was minted, not where the payee pays), so no address moved. The wallet account is an OPERATIONS account, because the operations
  dialect is the one that asks a per-payment hold (O2), a daily figure (O1) and the pause on a
  new destination (O3, Spec 69) that the three payments exercise.

  SPEC T19 (25 September 2026): A SECOND WALLET ACCOUNT AT A RELEASE QUORUM OF TWO. S14 walks a second
  wallet-account interview answered exactly as the first except its name (WN, "Harness Holdings —
  approvals"), WQ = 2 and WA1 naming Ada and Ben — the two seated approvers of Spec 105's seats
  (APPROVALS_ACCOUNT_NAME, APPROVALS_QUORUM, APPROVALS_APPROVERS; `approvals_account_overrides`). At WQ 2
  the platform holds the creation of the account's approved-destinations list as a ceremony on that
  roster (AER 360 Spec 109), the compile answers 202 and the write waits; Ada and Ben sign it under their
  own passkeys and the second signature finishes the write. Nothing else in the book changes: the first
  account keeps WQ at one, so S5's write finishes on the founder's press as it always has.

  SPEC T24 (3 October 2026, from the owner's two rulings of that night: "No more than $1." and "The money
  should always be paid to my MetaMask address. Always."): THE BOOK ON A REAL CHAIN IS ONE DOLLAR, PAID TO
  THE OWNER'S OWN WALLET. The three payments' figures depend on the chain the book pays on, read from
  aer360_tables.PAYEE_CHAIN at call time (`payments`): on the AEREDIUM testnet T14's 1.25, 4.99 and 12.00
  stand; on any other chain — real USDC — HH-0001 is 0.50, HH-0002 0.01 and HH-0003 0.49, US$1.00 in all,
  and no run moves more (ONE_DOLLAR_MINOR). The payee of all three on a real chain is the owner's wallet,
  read from ~/.aer360-harness/payee.env and never from this repository (aer360_tables.owner_payee_of); the
  Treasury's shortfall payment (T14 §2) is computed from these figures. The holds and the tiers stand as T14
  left them, so under the US$10.00 hold (O2) and the US$2.00 holder's figure (WO3) no payment of the one-dollar
  book is held by the band and none asks a second hand: the expectation words say so, and Spec 69's hold on
  the one-off is provable only where the owner's wallet is new to the estate — S7 reads the runs register
  before paying it and says which it found.

  SPEC T31 (1 November 2026, from the three estate runs of 31 October and 1 November): THE READ-BACK BOOK
  LEARNS SPEC AER360-CAT-16. The auditor's three findings of those runs were the book's, not the estate's: the
  read-back no longer says that C2 and C3 are "Written to the signing platform…" while the estate stands in
  the sandbox, but "Recorded as your production figure: US$100 per payment. While your estate is in the
  sandbox, every signing entry this estate draws up on its own account carries US$100 per payment instead; …"
  and the daily line alike; and C3 is followed first by the sandbox figure's line ("What this figure does
  while your estate is in the sandbox", where the figure is above the US$100 allowance) and the week and the
  month derived from the day ("US$1,000 per day, so US$7,000 per week and US$31,000 per month. To change the
  weekly or monthly figure, change the daily figure."), so C3_WRITTEN stands three lines after C3. The lines
  said beside an answer are carried here, at the end of this file (`lines_beside`), with their source; the
  auditor compares against them as strictly as it compared against Spec T27's, and no answer changes.

  SPEC T32 (14 November 2026, on the owner's words of that day: "Instead of guessing, why don't you go and check the repository for the
  harness, and if it does not know Bitcoin, then add that in the code?"): THE BOOK LEARNS CATALOG VERSION 20. The estate's Spec AER360-BTC-1
  added one question to the Policy Interview, C9B, in Part C straight after C9 and not inside it: "Will this company hold bitcoin as a store
  of value?", Yes or No, compulsory. The book answers Yes, so that Harness Holdings holds bitcoin: its charter then carries heldNetworks —
  ['bitcoin-testnet'] for a sandbox estate, ['bitcoin'] for a live one — the estate shows the holding's address, and the Bitcoin stations of
  the harness have a holding to read. The question's words are read from the specification as the builder brief of Spec T32 carries it whole
  (CATALOG_VERSION_20_SOURCE), not from questioncatalog.ts, which stands outside the harness's working folder: CATALOG_SOURCE and
  CATALOG_VERSION_READ stay the record of what was read from the code, version 15, and CATALOG_VERSION_ANSWERED says what the book now
  answers, 20 — the specification says version 19 changed options alone and that version 20 is version 19 and this one question. An estate
  whose Policy Interview does not ask C9B stands before version 20 and is answered as before. Nothing else in the book changes: no figure, no
  person, no payee, no payment; bitcoin is held, not paid, so the book writes no payment in it. The words the Bitcoin stations offer the
  estate's payment doors, each expected refused, are at the end of the Solana section below. (Spec HRW-3: what this paragraph says of the estate stood
  until Spec AER360-BTC-2; what stands today is in that section and in aer360_tables.py.)

  SPEC T35 (13 December 2026, on the owner's words of that day: "Let's fix the harness completely."): THE BOOK LEARNS CATALOG VERSION 24, FROM
  THE ESTATE'S OWN CODE. The run of 13 December on production stopped at S3 — "the answer book has no answer for policy question DP1" — because
  the estate had shipped versions 17 to 24 since the book last read its code. For this spec the session copied the estate's files, byte for
  byte, to reference/estate-at-096ae1c9/ (aeredium/AERAccounts main 096ae1c9, 12 December 2026, version 0.170), and every answer named below
  was read there at that commit: apps/server/src/services/questioncatalog.ts and questioncatalog.words.ts (CATALOG_VERSION = 24), and
  services/onboarding.ts for how an answer is validated on the wire (validateValue) and read back (spokenAnswer, readback). CATALOG_SOURCE and
  CATALOG_VERSION_READ say so; what was read at version 15 and at version 20 keeps its record beside them. What versions 17 to 24 are, as the
  catalogue's own headers tell them (ADDED_IN_V17, ADDED_IN_V18, ADDED_IN_V21, CHANGED_SINCE_V20; the frozen record is
  tests/fixtures/aer360-versions-21-to-24.json):

    version 17 (Spec AER360-DEPT-1)       the chapter "Your departments" before the people — DP1 (count), DP2 (list), DP3 (multi_choice, its options
                                          the list DP2 answered) — and A8D after the census (list: each person's one department). Harness Holdings has
                                          ONE department, "Operations" (DEPARTMENTS), it moves funds, and each of the four people is placed in it.
    version 18 (Spec AER360-PRINCIPAL-1)  the chapter "If something happens to a principal": PS1 (list), one row a wallet of the estate, dressed onto
                                          the page from the estate's own database. The book cannot know the rows before the page serves them, so the
                                          answer is composed at the run from the rows served (principal_chapter_answer): the principal of a row that
                                          records none is Ben Signatory — the principal the estate already records for Harness Holdings' funding
                                          wallet, WO1's holder — and the successor stays as the page served it, which is "not yet decided" wherever
                                          the estate offers that; nothing of a row the estate served is changed but those two fields.
    version 19 (Spec AER360-NET-1)        C9 and X1 offer the display name of every chain the platform serves. The catalogue computes that list from
                                          the chain table, which is not among the reference files, so the book writes no closed list for the two
                                          (OTHER_NETWORKS stays version 18's four, the literal the catalogue itself keeps as OTHER_NETWORKS_V18): the
                                          page's own offer is the judge, as it always was (answer_for refuses a choice the page does not offer).
                                          C9 IS ANSWERED WITH THE NETWORKS THE HARNESS PAYS ON, "Arbitrum One" and "Solana" (Spec AER360-ONE-1a: an
                                          estate uses the networks its own charter names, so the Solana payee and the SOL payment need Solana named).
    version 20 (Spec AER360-BTC-1)        C9B, as Spec T32 learned it. IT IS ANSWERED "No" SINCE THIS SPEC, by the foreman's decision of 13 December
                                          2026 on the builder's question, which the owner may overrule: the estate's Spec AER360-BTC-2 (version 21)
                                          reversed what the harness's Bitcoin stations expect — the payee door, a run's review and its creation now
                                          admit a Bitcoin row for an estate that holds bitcoin, and a Yes makes the charter's write name bitcoin and a
                                          destination allowlist on the signing entry the harness's three payments are signed under — and that
                                          specification is not among the reference files. So the production estate stays as it stands (the run of 13
                                          December read it holding no bitcoin), the Bitcoin stations stay skipped by name as on 13 December, and
                                          re-teaching them waits for a spec of its own. (Spec HRW-3 is that spec: the stations walk both answers.)
    version 21 (Spec AER360-BTC-2)        C9C (its own kind, fee_scale), served only behind C9B's Yes and so not served to this book; it is written
                                          all the same, as no scale ({scale: null}, which validateValue takes as an answer), so a walk that reaches
                                          it is answered and reported rather than stopped. C9B's note was amended; its id, kind and options stand.
    version 22 (Spec AER360-ONE-1b)       B1's sentence amended; no question added. The limit for one transaction is the estate's own row's figure.
    version 23 (Spec AER360-SHORT-1)      every question says the essential and the rest is its help: the same questions, ids, kinds, options and
                                          order, in other words. The book matches no prompt, so nothing of it moves.
    version 24 (Spec AER360-PLAIN-2)      the same questions; the helps of B1 and PN2 changed. The people a question is answered from are a pull-down
                                          on the page now (C11, P4, O4, AG6, the person of PN2; A4's country), and WHAT IS SENT IS WHAT WAS SENT:
                                          validateValue at 096ae1c9 takes roster_single and roster_multi as {people: [work emails]}, a list as
                                          {entries}, text as {text} — the kinds and shapes this book has always sent — and wire.ts says of the
                                          page's people that "what an answer sends is the email, as it always was". Verified there; nothing changes.

  AND THE BOOK RECORDS A LIMIT FOR A NAMED PERSON (Spec T35 group 5; the estate's Spec AER360-PLAIN-2, item 6, with its repairs PLAIN-4 to
  PLAIN-6): in the Account Creation Interview's part "Areas of responsibility", PN1 is answered Yes and PN2 names Cora Clerk, who enters the
  payments, with one US dollar as the most she may pay in one payment from the Operating account and no figure for a day (PERSON_LIMIT). The
  book's three payments on a real chain are 0.50, 0.01 and 0.49, so each stays within it. The limit is recorded only by a book whose own
  payments stay within it (person_limit_in_force): T14's testnet figures (1.25, 4.99 and 12.00) cannot stand inside any figure a person may
  carry under the account's own hold of 10.00, so where that book is in force PN1 is answered No, as before this spec. WHAT RECORDING IT
  CHANGES is said in the README and in the pull request: from the first run that writes it, AER 360 refuses from the funding wallet every
  payment Cora enters above one dollar, and every payment entered under a sign-in that no invitation names, the founder's first key among them.

  SPEC T38 (20 December 2026, on the owner's words of that day, the day version 0.191 of the estate went to production: "Do you want to run a
  harness over the entire estate now that we've got all those new features? Do you need to build the new features into the harness before we
  do that? In which case, prepare the brief, and let's put it on the road."): THE BOOK LEARNS CATALOG VERSION 25, FROM THE ESTATE'S OWN CODE.
  For this spec the session copied the estate's files to reference/estate-at-f4201382/ (aeredium/AERAccounts main f4201382, 20 December 2026,
  version 0.191; its files are those of commit 5d8064c2), and what is named below was read there at that commit: apps/server/src/services/
  questioncatalog.ts and questioncatalog.words.ts (CATALOG_VERSION = 25), services/onboarding.ts (validateValue, spokenAnswer) and
  packages/shared/src/incomingfloor.ts, the one home of the new question's words. What versions 24 to 25 added, changed or retired, in both
  interviews, as the catalogue's own header tells it ("THIS VERSION ADDS ONE QUESTION AND CHANGES NOTHING ELSE"; the frozen record is
  tests/fixtures/aer360-version-25-added.json):

    version 25 (Spec AER360-FLOOR-1)      C20, a `money` question, the last of Part C, after C12D and before D0: "Should small arriving amounts
                                          of the digital assets your estate lists be set aside as spam and, if so, below what amount?" NOT
                                          compulsory, and nothing arrives written. Left empty, the answer is none; an amount is above zero (a
                                          zero is refused at the page, ANSWER_INVALID, in INCOMING_FLOOR_ZERO_REFUSED's words). Nothing was
                                          added to the Account Creation Interview, nothing was changed and nothing was retired.

  WHAT THE BOOK CHOSE, AND WHY. C20 IS LEFT EMPTY: {cents: null}, which validateValue takes as an answer of a money field that is not
  compulsory, and which the charter records as no floor (incomingFloor.usdCents null). The brief of Spec T38 asks that none of the harness's
  own arrivals be set aside by the floor, and the harness's arrivals are small by the owner's own bound: the whole book is one dollar, its
  payments 0.50, 0.01 and 0.49, and the Treasury's shortfall payment to Harness Holdings is of that size. A floor of any amount above zero
  could set a one-cent arrival aside as spam; no floor sets nothing aside, so "every arriving transfer of a digital asset this estate lists
  is recorded as a transfer in, however small" (INCOMING_FLOOR_NONE_READ_BACK). The same answer goes to Harness Treasury, whose interviews
  are the book's. It is also what stands for an estate that was never asked ("an estate whose charter was written before this version
  stands as it stood, with no floor"), so the answer changes nothing of how the harness's estates already judge an arrival. No option
  string exists for a money field; the question's id, its prompt and its read-back are carried below byte for byte from incomingfloor.ts.

  SPEC HRW-3 (26 December 2026, on the owner's words of that day: "All that is out of date needs to be verified to be sure that it is not out of
  date, and if it is out of date, you need to bring it up to date. Do it now."): THE BOOK LEARNS CATALOG VERSION 26, AND NO ANSWER OF IT MOVES.
  Read from the estate's own code at aeredium/AERAccounts main 9d347790 (25 December 2026, version 0.203), questioncatalog.ts and the frozen
  twins beside it, and then walked: a stand of the session's own ran that code and served its own pages, and both legs answered the whole
  interview on it. What version 26 is, as the catalogue's own header tells it (the frozen record is tests/fixtures/aer360-version-26-changed.json):

    version 26 (Spec AER360-BLAST-1)      the OPTIONS of C9 and X1, and nothing else: Blast's own team closed that network, and it leaves the offer,
                                          so forty-five of the forty-six networks stay, in their order. "Every version-25 question keeps its id, its
                                          part, its kind, its place, its own sentence and its help, to the letter; nothing appears and nothing
                                          retires." The book chooses Arbitrum One and Solana at C9, and both stay.

  THE NEXT VERSION WAS WALKED BEFORE IT SHIPPED. Version 27 (Spec AER360-NET-4: nineteen networks join the same two offers, and nothing else
  moves) stood in an open pull request of the estate's on that day and was not on its main; the browser leg walked that code too and every
  station passed (CATALOG_SINCE). So the day it ships, no answer of this book is out of date by it.

  AND SO WAS THE ONE AFTER IT (Spec HRW-12, 31 December 2026). Version 28 (Spec AER360-BSC-1: the network of chain 56 is offered as BSC, where it
  was BNB Smart Chain, and nothing else moves) was read in the estate's own code and walked before it shipped, by both legs. The book chooses
  Arbitrum One and Solana at C9, and both stay.

  THE NUMBER OF DEPARTMENTS IS READ BACK AS DEPARTMENTS. DP1 is answered with a number, and the estate at 9d347790 reads it back as it reads a
  number of payments: "1 payment in a day." The harness had carried the same words since Spec T35, so the two agreed and the fault was heard by
  nobody. It is held now to what was asked ("How many departments does your company have?"): "1 department." An estate that still says the other
  is a finding, until its own repair (Spec AER360-WALK-1) is merged.
"""
from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aer360_tables as T  # noqa: E402

CATALOG_COMMIT = "9d347790"  # aeredium/AERAccounts main, 25 December 2026 (tree 0e5fa0a8), version 0.203: the commit Spec HRW-3 read and walked
CATALOG_SOURCE = ("aeredium/AERAccounts apps/server/src/services/questioncatalog.ts and questioncatalog.words.ts at 9d347790 (main, 25 December 2026, "
                  "version 0.203), CATALOG_VERSION = 26, read in the estate's own repository and walked on a stand of its own code")
CATALOG_VERSION_READ = 26
# WHAT CAME SINCE, in order, each read and walked before it shipped (27 by Spec HRW-3, 28 by Spec HRW-12). Each changes the options of two questions and nothing else.
CATALOG_SINCE = (
    {"version": 27, "where": "aeredium/AERAccounts pull request 205, commit 806ebb8a (tree d5547a00), open on 26 December 2026",
     "changes": "the options of C9 and X1, and nothing else: nineteen networks join the forty-five"},
    {"version": 28, "where": "aeredium/AERAccounts, Spec AER360-BSC-1, before its pull request was opened, 31 December 2026",
     "changes": "one name among the options of C9 and X1, and nothing else: chain 56 is offered as BSC"},
)
# What Spec T38 read, kept on record beside what Spec HRW-3 read: version 25 at f4201382, whose answers stand unchanged in this book.
CATALOG_COMMIT_AT_VERSION_25 = "f4201382"  # aeredium/AERAccounts main, 20 December 2026 (its files are those of commit 5d8064c2, tree f05fb7a6), version 0.191: the commit every answer new with Spec T38 was read at
CATALOG_REFERENCE_AT_VERSION_25 = "reference/estate-at-f4201382/"  # where the session copied the estate's files to, in this repository (manifest.txt says which ten differ from the estate's, and by what rule)
CATALOG_SOURCE_AT_VERSION_25 = ("aeredium/AERAccounts apps/server/src/services/questioncatalog.ts and questioncatalog.words.ts at f4201382 (main, 20 December 2026, "
                                "version 0.191), CATALOG_VERSION = 25, as copied to reference/estate-at-f4201382/")
# What Spec T35 read, kept on record beside what Spec T38 read: version 24 at 096ae1c9, whose answers stand unchanged in this book.
CATALOG_COMMIT_AT_VERSION_24 = "096ae1c9"  # aeredium/AERAccounts main, 12 December 2026 (tree 5fffc276), version 0.170: the commit every answer new with Spec T35 was read at
CATALOG_REFERENCE_AT_VERSION_24 = "reference/estate-at-096ae1c9/"
CATALOG_SOURCE_AT_VERSION_24 = ("aeredium/AERAccounts apps/server/src/services/questioncatalog.ts and questioncatalog.words.ts at 096ae1c9 (main, 12 December 2026, "
                                "version 0.170), CATALOG_VERSION = 24, as copied to reference/estate-at-096ae1c9/")
# THE VERSION THIS BOOK ANSWERS (Spec T11; 15 since Spec T27; 20 since Spec T32; 24 since Spec T35; 25 since Spec T38; 26 since Spec HRW-3). S3 reports it beside
# what the estate serves; a question the estate serves that the book does not know is reported with this figure in the sentence, so a moved catalog names the
# two versions it stands between. Since Spec T35 the version read from the estate's code and the version answered are one. What the earlier
# specs read stays on record: version 15 from the code at b523cbf (CATALOG_SOURCE_AT_VERSION_15), and version 20's one question from the estate's
# specification (CATALOG_VERSION_20_SOURCE), since confirmed in the code at 096ae1c9.
CATALOG_VERSION_ANSWERED = 26  # 24 from Spec T35 until Spec T38; 25 from Spec T38 until Spec HRW-3
CATALOG_SOURCE_AT_VERSION_15 = "aeredium/AERAccounts apps/server/src/services/questioncatalog.ts at b523cbf (Spec AER360-115, PR #137), CATALOG_VERSION = 15"
CATALOG_VERSION_20_SOURCE = ("Spec AER360-BTC-1 (aeredium/AERAccounts), section 1 \"The question (catalog version 20)\", and Finding 8 of its security "
                             "reading of 12 November 2026 for the note's words, as the builder brief of Spec T32 carries the specification whole "
                             "(14 November 2026); not read from questioncatalog.ts")
RETIRED_IN_V12 = ("C16", "C16C")
# The seven questions catalog version 14 added (Spec 92), by interview; a double standing in for an older estate leaves them out.
ADDED_IN_V14 = {"policy": ("C11A", "C11C", "C19"), "wallet_account": ("WO1", "WO2", "WO3", "WO4")}
# The two questions catalog version 15 added (Spec AER360-115; Spec T27): the company's ceilings, in the Policy Interview only.
ADDED_IN_V15 = {"policy": ("C2", "C3"), "wallet_account": ()}
# The four questions catalog version 17 added (Spec AER360-DEPT-1; Spec T35): the departments' chapter and each person's department.
ADDED_IN_V17 = {"policy": ("DP1", "DP2", "DP3", "A8D"), "wallet_account": ()}
# The one question catalog version 18 added (Spec AER360-PRINCIPAL-1; Spec T35): who would replace each wallet's principal.
ADDED_IN_V18 = {"policy": ("PS1",), "wallet_account": ()}
# The one question catalog version 20 added (Spec AER360-BTC-1 §1; Spec T32): the Bitcoin holding, in the Policy Interview only.
ADDED_IN_V20 = {"policy": ("C9B",), "wallet_account": ()}
# The one question catalog version 21 added (Spec AER360-BTC-2; Spec T35): the client's Bitcoin fee scale, behind C9B's Yes.
ADDED_IN_V21 = {"policy": ("C9C",), "wallet_account": ()}
# Every version that added questions, in order, for a double standing in for an estate at an earlier version and for S3's words.
# The one question catalog version 25 added (Spec AER360-FLOOR-1; Spec T38): the estate's floor for arriving transfers, in the Policy Interview only.
ADDED_IN_V25 = {"policy": ("C20",), "wallet_account": ()}
ADDED_BY_VERSION = ((14, ADDED_IN_V14), (15, ADDED_IN_V15), (17, ADDED_IN_V17), (18, ADDED_IN_V18), (20, ADDED_IN_V20), (21, ADDED_IN_V21), (25, ADDED_IN_V25))
# What versions 21 to 24 changed without adding or retiring a question, as questioncatalog.ts's own headers tell it at 096ae1c9; and what
# versions 16 and 19 changed, which the book had not read from the code before Spec T35. None retired a question.
CHANGED_SINCE_V20 = {
    21: "C9B's note amended (bitcoin is held here and may be sent to a payee on the whitelist); C9C added",
    22: "B1's sentence amended: it names no figure, and says one transaction may not exceed the estate's limit until AEREDIUM removes it",
    23: "every question's own sentence is the question and nothing else, and its explanation is its help, served behind \"Help with this\"; no note stands beside a question",
    24: "the helps of B1 and PN2: the two states are limited mode and production mode, and a named person's limits are enforced by AER 360",
}
RETIRED_SINCE_V20: Tuple[str, ...] = ()
# What version 25 changed beside the one question it added, and what it retired, as questioncatalog.ts's own header tells it at f4201382
# ("THIS VERSION ADDS ONE QUESTION AND CHANGES NOTHING ELSE"; "No id is reused"): nothing, in either interview.
CHANGED_SINCE_V24: Dict[int, str] = {25: "C20 added, the last question of Part C; nothing else changed, in either interview (questioncatalog.words.ts: \"Every other word here is version 24's\")"}
RETIRED_SINCE_V24: Tuple[str, ...] = ()
# What version 26 changed, read at 9d347790 (Spec HRW-3): the options of two questions, and no answer of this book.
CHANGED_SINCE_V25: Dict[int, str] = {26: "the options of C9 and X1: Blast left the offer, and forty-five of version 25's forty-six networks stay, in their order; nothing else changed, in either interview"}
RETIRED_SINCE_V25: Tuple[str, ...] = ()

# ---------------------------------------------------------------------------
# The estate and its people.
# ---------------------------------------------------------------------------
ESTATE = {
    "company": "Harness Holdings Pty Ltd",
    "client_id": "harness-holdings",
    "email": "harness@aeredium.io",
    "country": "Australia",
    "display_currency": "AUD",
}


class Person(NamedTuple):
    key: str
    name: str
    email: str
    role: str  # the role the invitation asks for: founder (born by the birth script), author, viewer
    census: Optional[str]  # what they PRIMARILY do, as A8 offers it; None for a person not in the census
    does: str


FINANCE_ROLES = ["Enter payments", "Review payments", "Authorise payments", "Release payments"]

PEOPLE: Dict[str, Person] = {
    "harriet": Person("harriet", "Harriet Founder", "harness+harriet@aeredium.io", "founder", "Authorise payments", "the founder, level 1"),
    "ada": Person("ada", "Ada Approver", "harness+ada@aeredium.io", "author", "Release payments", "approves payments"),
    "ben": Person("ben", "Ben Signatory", "harness+ben@aeredium.io", "author", "Authorise payments", "signs changes to the rules"),
    "cora": Person("cora", "Cora Clerk", "harness+cora@aeredium.io", "author", "Enter payments", "enters payments"),
    # S11's fourth invitation: a viewer (the product calls the standing an Overseer). Not in the census.
    "olive": Person("olive", "Olive Overseer", "harness+olive@aeredium.io", "viewer", None, "reads every register and changes nothing"),
}
FOUNDER = "harriet"
AUTHORS_INVITED = ("ada", "ben", "cora")
VIEWER_INVITED = "olive"
CENSUS_ORDER = ("harriet", "ada", "ben", "cora")
PAYMENT_APPROVER = "ada"
PAYMENT_CLERK = "cora"
SECURITY_CONTACT = "harriet"
RUNS_THE_ACCOUNT = "cora"


def census_entries() -> List[Dict[str, str]]:
    return [{"name": PEOPLE[k].name, "email": PEOPLE[k].email, "role": PEOPLE[k].census or ""} for k in CENSUS_ORDER]


# ---------------------------------------------------------------------------
# The departments (Spec T35; the estate's Spec AER360-DEPT-1, catalog version 17, read at 096ae1c9).
# ---------------------------------------------------------------------------
# "A department is a container of people, not of money", born in the Policy Interview's chapter "Your departments" (DP1, DP2, DP3) and placed
# per person after the census (A8D). Harness Holdings has ONE department, "Operations"; it has to do with the moving of funds (DP3 asks for at
# least one that does); and each person the census names is placed in it. The chapter compiles into no rule, so no payment, quorum or roster
# of the book moves with it. The wire shapes are questioncatalog.ts's own: DP1 is a `count` ({count: 1}; validateValue takes a whole number of
# one or more), DP2 a `list` whose one field is `name`, DP3 a `multi_choice` whose options are DP2's list as the page serves them, and A8D a
# `list` whose fields are `name`, `email` and `department`, the entries arriving filled with A8's people.
DEPARTMENTS = ("Operations",)
DEPARTMENTS_THAT_MOVE_FUNDS = ("Operations",)
DEPARTMENT_OF = {key: "Operations" for key in CENSUS_ORDER}
DEPARTMENT_COUNT_QUESTION_ID = "DP1"  # "How many departments does your company have?": the interview's one number that is not a number of payments (Spec HRW-3)


def department_entries() -> List[Dict[str, str]]:
    """A8D's answer: each person of the census, by name and work email as A8 named them, with their one department."""
    return [{"name": PEOPLE[k].name, "email": PEOPLE[k].email, "department": DEPARTMENT_OF[k]} for k in CENSUS_ORDER]


# ---------------------------------------------------------------------------
# The roster that whitelists a payee, and its quorum (Spec T9, 20 September 2026).
# ---------------------------------------------------------------------------
# Read from the compiler's own line, not guessed: aeredium/AERAccounts apps/server/src/services/
# onboardingcompiler.ts at 7d809e1 (Spec 89), the block "SPEC 89, COUNT 2 — A QUORUM NEVER EXCEEDS
# ITS ROSTER", which answers which people form the `whitelist_mutation` roster the policy charter
# writes and at what number:
#
#   THE MEMBERS are `governanceSignersFor`'s — the census (A8, as `changeApprovers`) where it names
#   anyone with a work email, else C11's people (`signers`). Harness Holdings' charter names four at
#   A8, so its roster is Harriet Founder, Ada Approver, Ben Signatory and Cora Clerk.
#
#   THE THRESHOLD is `governanceRecordsFor`'s — C12's number over every family where C12A was not
#   answered Yes, else each family's own (C12B, C12C, C12D). Harness Holdings answered C12 = 2 and
#   C12A = No, so the threshold is two.
#
# So a payee is whitelisted when two of these four have approved it, and S6 presses until they have.
# The roster is the census people in A8's order; the quorum is the figure answered at C12. A test
# (tests/test_aer360_answers.py) proves the two agree with the answers given at A8 and C12, so the
# harness's expectation is the charter's and cannot drift from it unnoticed.
WHITELIST_ROSTER = tuple(PEOPLE[k].name for k in CENSUS_ORDER)
WHITELIST_QUORUM = 2


# ---------------------------------------------------------------------------
# The money and the payments.
# ---------------------------------------------------------------------------
MONEY = {
    # Whole figures of the base, as cents, the shape a money answer travels in ({cents: "..."}).
    "per_payment_cents": "1000",          # 10.00 — O2: above it a payment is held for approval (Spec T14: the book pays in cents)
    "per_day_cents": "5000",              # 50.00 — O1: the account's normal day
    "treasury_ceiling_cents": "25000",     # 250.00 — T1, for the treasury dialect (not walked)
    # The signing tiers (Spec 92, WO3 and WO4; Spec T11). The two fields arrive written at one dollar ({cents: "100"}) and the
    # book writes the real figure: the holder alone up to 2.00, two signatures enough up to 10.00, three above it (Spec T14).
    "holder_alone_cents": "200",          # 2.00 — WO3: up to it the holder pays alone, with their own passkey
    "two_signatures_cents": "1000",       # 10.00 — WO4: up to it two signatures are enough; above it all three
    # The company's two ceilings (Spec AER360-115, C2 and C3; Spec T27): the figures the harness estates' entries already carry.
    "company_ceiling_cents": "10000",     # 100.00 — C2: on 1 October 2026 the operator set every signing entry of Harness Holdings and Harness
                                          # Treasury to 100 per payment by the platform road (set_harness_entries_by_the_platform_road.sh), and
                                          # the once-run road of 8 October reported both estates `already` at that figure
    "daily_total_cents": "100000",        # 1,000.00 — C3: on 1 October 2026 the operator set every signing entry of Harness Holdings and Harness
                                          # Treasury to 1,000 per day by the platform road (set_harness_entries_by_the_platform_road.sh), and
                                          # the once-run road of 8 October reported both estates `already` at that figure
}

WALLET_ACCOUNT_NAME = "Operating account"
WALLET_ACCOUNT_PURPOSE = "Operations — day-to-day business payments"
# The wallet's people (Spec 92, WO1 and WO2; Spec T11): Ben holds the wallet, so he is its Officer (`holderTitleFor`: the
# Principal of a customer's account, the Officer of every other wallet); Harriet, CEO, is the third party to its activation.
WALLET_HOLDER = "ben"
WALLET_HOLDER_TITLE = "Officer"
THIRD_PARTY = "harriet"
THIRD_PARTY_TITLE = "CEO"
THIRD_PARTY_TITLES = ("CEO", "CFO", "COO")  # questioncatalog.ts THIRD_PARTY_TITLES, WO2's title field
# The principal of every wallet the harness bears (Spec T35; the estate's Spec AER360-PRINCIPAL-1, read at 096ae1c9): "every wallet is born with
# its principal, one seated Level 1 person". He is Ben Signatory — WO1's holder, and so the principal the estate already records for Harness
# Holdings' funding wallet (the Account Creation Interview's write makes WO1's holder the wallet's principal, and the back-fill wrote the same
# for a wallet born before). The two presses that bear a wallet name him by his work email (`principalEmail`, "never a name typed free") and
# name no successor, which the estate reads as "not yet decided"; the Policy Interview's chapter names him where a row records no principal.
WALLET_PRINCIPAL = WALLET_HOLDER
PRINCIPAL_QUESTION_ID = "PS1"                 # SUCCESSOR_QUESTION_ID, as Spec AER360-PRINCIPAL-1 and questioncatalog.ts's header name it
PRINCIPAL_ROW_FIELDS = ("wallet", "principal", "successor")  # questioncatalog.ts, the listFields of the chapter's one question, in reading order
SUCCESSOR_NOT_YET_DECIDED_WORDS = "not yet decided"          # the words the question's help and the specification use for a successor not named


class Payment(NamedTuple):
    key: str
    payee_key: Optional[str]   # a pinned payee, or None for the one-off to the unlisted address
    payee_name: str
    amount: str                # the figure, as a plain decimal of the asset
    invoice: str
    expect: str                # the spec's word for what should happen
    why: str

    @property
    def amount_minor(self) -> str:
        return T.minor_units(self.amount, T.ASSET_DECIMALS[T.PAYMENT_ASSET])


# The payee keys are the pinned labels' names (aer360_tables.py PINNED): `_ETHEREUM` records where a label was first minted, never where
# the payee pays — every payment is made on T.PAYEE_CHAIN, and S6 and S7 resolve a payee by (name, chain) before paying it (Spec T18 §2).
# On a real chain the key names the payee, not its address: the address is the owner's wallet (Spec T24; aer360_harness.Runner.payee_address).
#
# THE BOOK ON THE TESTNET (Spec T14): the figures that exercise the hold, the tiers and Spec 69 with SEAR-chain USDC nobody can lose.
PAYMENTS_ON_THE_TESTNET: List[Payment] = [
    Payment("P1", "NORTHWIND_ETHEREUM", "Northwind Supplies", "1.25", "HH-0001", "proceeds to approval",
            "listed, within limits; within the holder's own figure (WO3)"),
    Payment("P2", None, "Unlisted destination", "4.99", "HH-0002", "waits",
            "to an address not on the list, under an account that pauses the first payment somewhere new (Spec 69)"),
    Payment("P3", "CONTOSO_ETHEREUM", "Contoso Legal", "12.00", "HH-0003", "held",
            "above the per-payment limit of 10.00; above the two-signature figure (WO4)"),
]
# THE BOOK ON A REAL CHAIN (Spec T24 §3; the owner: "No more than $1."): fifty cents, one cent and forty-nine cents, one dollar in all, every
# one of them to the owner's own wallet. The holds and the tiers are T14's, so by the charter's own arithmetic nothing here is held by the
# band (every figure is under the US$10.00 hold, O2) and nothing asks a second hand (every figure is within the US$2.00 holder's figure,
# WO3); the expectation words say so rather than promise a hold the figures cannot meet. The one-off is a declared one-off to the owner's
# wallet: Spec 69 holds it only where that wallet is new to the estate (setgates.ts, isDestinationNew: any instruction not rejected, to any
# payee, counts), and HH-0001 pays the same wallet first, so S7 reads the runs register before paying it and says which it found.
PAYMENTS_ON_A_REAL_CHAIN: List[Payment] = [
    Payment("P1", "NORTHWIND_ETHEREUM", "Northwind Supplies", "0.50", "HH-0001", "proceeds to approval",
            "listed, under the hold; within the holder's own figure (WO3); the owner's wallet"),
    Payment("P2", None, "Unlisted destination", "0.01", "HH-0002", "wait where the destination is new (Spec 69)",
            "a declared one-off to the owner's wallet, under the hold; Spec 69 pauses it only where the estate has never paid that wallet"),
    Payment("P3", "CONTOSO_ETHEREUM", "Contoso Legal", "0.49", "HH-0003", "proceeds to approval",
            "listed, under the hold; within the holder's own figure (WO3); the owner's wallet"),
]


def payments_for(chain: str) -> List[Payment]:
    """The book's payments on a chain: T14's figures on the AEREDIUM testnet, T24's one dollar on any other (Spec T24 §3)."""
    return PAYMENTS_ON_THE_TESTNET if T.is_testnet(chain) else PAYMENTS_ON_A_REAL_CHAIN


def payments() -> List[Payment]:
    """The payments in force: the book for aer360_tables.PAYEE_CHAIN, read at call time so a moved chain moves the book with it."""
    return payments_for(T.PAYEE_CHAIN)


def payments_total_minor(book: Optional[Sequence[Payment]] = None) -> int:
    """What a book's payments total, in the asset's minor units — the figure Spec T24 §5 holds under ONE_DOLLAR_MINOR on a real chain."""
    return sum(int(p.amount_minor) for p in (payments() if book is None else book))


# The book in force as this module was imported — for the tests and the printers; the harness reads `payments()` at each use.
PAYMENTS: List[Payment] = payments()

# ---------------------------------------------------------------------------
# A named person's limit (Spec T35 group 5; the estate's Spec AER360-PLAIN-2, item 6, and its repairs PLAIN-4 to PLAIN-6, read at 096ae1c9).
# ---------------------------------------------------------------------------
# The Account Creation Interview's part "Areas of responsibility" (PN0, PN1, PN2) lets a charter set, for one named person, the most they may
# pay in one payment and in one day from that account, "tighter than this account's own and never wider". Since catalog version 24 AER 360
# enforces the two figures itself — at a run's review, at its creation and again before anything is signed — for every run that person ENTERS
# from the wallet that account's write receipt names (an account whose receipt names no wallet is read as naming the estate's funding wallet),
# and refuses a run entered there under a sign-in that no invitation names (PERSON_LIMIT_EXCEEDED, PERSON_LIMIT_SIGN_IN_UNNAMED).
#
# THE BOOK RECORDS ONE: Cora Clerk, who enters the payments, may pay at most ONE US DOLLAR in one payment from the Operating account; no figure
# is written for a day, which the page takes as no limit of that kind ("The most they may pay in one day may be [empty], meaning no limit of
# that kind"), so a day of several runs is not refused for it. The figure is whole US dollars, as PN2's page asks ("in whole US dollars"), and
# fits inside the account's own hold of 10.00 (O2), as "an area of responsibility tightens and never widens" requires. PN2's entry is sent with
# the four fields of an account that does not trade — email, area, perPayment, dailyTotal — and the daily figure as an empty string: the
# server's own reading of an entry takes a field that is absent or empty alike (validateValue; the read-back's trading bounds), and the
# trading fields are a trading account's.
PERSON_LIMIT = {
    "person": PAYMENT_CLERK,                 # cora: the person the limit is set for, named by the work email the census gave her
    "area": "Entering day-to-day payments",  # what she is responsible for, in the book's own words
    "per_payment_usd": "1",                  # the most she may pay in one payment, in whole US dollars, as PN2's field takes it
    "per_payment_cents": 100,                # the same figure in US cents, as the estate holds a payment to it
    "daily_total_usd": "",                   # no figure for a day: no limit of that kind
}
PN1_YES = "Yes"
PN1_NO = "No"


def person_limit_entries() -> List[Dict[str, str]]:
    """PN2's answer where the limit is recorded: one entry, Cora Clerk's, in the fields of an account that does not trade."""
    return [{"email": PEOPLE[PERSON_LIMIT["person"]].email, "area": PERSON_LIMIT["area"],
             "perPayment": PERSON_LIMIT["per_payment_usd"], "dailyTotal": PERSON_LIMIT["daily_total_usd"]}]


def person_limit_in_force(book: Optional[Sequence[Payment]] = None) -> bool:
    """
    Whether the book in force records Cora's limit: only a book whose own payments each stay within it. The one-dollar book of a real chain
    does (0.50, 0.01 and 0.49); T14's testnet figures do not (1.25, 4.99 and 12.00), and no figure a person may carry inside the account's
    hold of 10.00 could hold them, so that book answers PN1 No, as it did before Spec T35. Read at call time, as `payments()` is.
    """
    cents_per_dollar = 10 ** (T.ASSET_DECIMALS[T.PAYMENT_ASSET] - 2)
    return all(int(p.amount_minor) <= PERSON_LIMIT["per_payment_cents"] * cents_per_dollar for p in (payments() if book is None else book))

# ---------------------------------------------------------------------------
# The catalog, as version 15 asks it: id, kind, the gate it hangs on, and its closed options — and, since Spec T32, the one
# question version 20 added to it (C9B), read from the estate's specification and not from its code (ADDED_IN_V20).
# Order is the catalog's own; the interview serves questions in this order, skipping the gated.
# ---------------------------------------------------------------------------
class Question(NamedTuple):
    id: str
    kind: str
    depends_on: Optional[Dict[str, Any]]  # {"questionId": ..., "oneOf": [...]}
    options: Optional[List[str]]
    required: bool = False


LEVELS_BENEATH = [
    "Yes — our custody clients",
    "Yes — partial custodians who hold alongside us",
    "Yes — divisions of this company with their own limits",
    "Yes — more than one of these",
]
# The networks C9 and X1 offer beside Aeredium, exactly as AER 360 Spec 106 serves them (questioncatalog.ts OTHER_NETWORKS, 24 September
# 2026): Arbitrum One after Ethereum, and nothing else in the list moved. The book answers both with T.C9_NETWORK_CHOICE; a page still
# offering the three of 21 September is an estate before Spec 106, and S3 stops at C9 before anything is amended (Spec T18 §4).
# Spec T35: this is the offer of catalog versions 14 to 18, the literal questioncatalog.ts keeps at 096ae1c9 as OTHER_NETWORKS_V18. From
# version 19 (Spec AER360-NET-1) the two questions offer the display name of every chain the platform serves — "Solana included, Bitcoin
# struck" — a list the catalogue computes from the chain table, which is not among the reference files; so the book writes no list for
# version 19 and later, and the page's own offer judges the choice (answer_for). "Arbitrum One" and "Solana", the two the book chooses, are
# both of version 18's offer and both named by the reference files as networks of today's (Spec AER360-ONE-1a; questioncatalog.ts's header).
OTHER_NETWORKS = ["Ethereum", "Arbitrum One", "Solana", "Bitcoin"]
OTHER_NETWORKS_V18 = list(OTHER_NETWORKS)
ONE_TO_FIVE = ["1", "2", "3", "4", "5"]
PAYROLL = "Payroll — paying the people who work here"
TREASURY = "Treasury — holding and protecting the company’s digital assets"
OPERATIONS = "Operations — day-to-day business payments"
TRADING = "Trading — buying and selling on venues"
AGENT = "Agents — the wallet account holding your agents’ wallets"
OTHER = "Something else (describe it, and the general dialect is used)"
CUSTOMER = "A customer’s account — the customer initiates, the company approves above a figure"  # W1's option added by version 14
NON_AGENT_PURPOSES = [PAYROLL, TREASURY, OPERATIONS, TRADING, OTHER, CUSTOMER]  # the purposes that hold a wallet a person may hold
# Version 14's own words (questioncatalog.ts PAYEE_APPROVAL_OPTIONS, VENUE_CONTRACT_OPTIONS, HOLDER_OPTIONS), byte for byte.
PAYEE_APPROVAL_PAYMENT_APPROVERS = "The people who approve payments (the people you named just above), at the number you set for a payment"
PAYEE_APPROVAL_CHANGE_APPROVERS = "The people who may change these rules, at the number you set for a change"
PAYEE_APPROVAL_CFO = "The company’s CFO, or the person the CFO has delegated"
VENUE_YES = "Yes"
VENUE_NO = "No — only wallets held by people or companies"
HOLDER_PERSON = "One person, named here"
HOLDER_NO_ONE = "No one: this wallet is held by no person’s device and is visible and operated from AER 360 only"
WRITTEN_ONE_DOLLAR = {"cents": "100"}  # the figure WO3 and WO4 arrive written with (questioncatalog.ts WRITTEN_ONE_DOLLAR)
WA2_YES = "Yes — one person can both submit and release, where the quorum allows it"
WA2_NO = ("No — every release needs at least one approver who did not submit it; with a quorum of 1 "
          "this means someone other than the submitter must approve")
# Version 20's one question (Spec AER360-BTC-1 §1; Spec T32), in the specification's own words: its id, its prompt, its two options, and its note
# as the security reading of 12 November 2026 reworded it inside version 20 (Finding 8), before the version shipped.
HOLD_BITCOIN_QUESTION_ID = "C9B"
HOLD_BITCOIN_PROMPT = "Will this company hold bitcoin as a store of value?"
HOLD_BITCOIN_YES = "Yes"
HOLD_BITCOIN_NO = "No"
HOLD_BITCOIN_OPTIONS = [HOLD_BITCOIN_YES, HOLD_BITCOIN_NO]
# the question's own words beside its prompt, amended by version 21 and served as its `help` since version 23 (shared/bitcoinheld.ts HOLD_BITCOIN_NOTE)
HOLD_BITCOIN_NOTE = ("Some companies keep part of their value in bitcoin, as a store of value, and your charter records whether yours will. Bitcoin is "
                     "held here and may be sent from here to a payee on your whitelist; it is not a method of frequent payment, because a Bitcoin "
                     "payment takes about an hour to be final. This is bitcoin on the Bitcoin network; wrapped bitcoin is not offered.")
# what the read-back says beside a Yes (shared/bitcoinheld.ts HOLD_BITCOIN_READBACK_PROMPT, holdBitcoinReadbackSentence; server/services/onboarding.ts C9B_HELD)
HOLD_BITCOIN_READBACK_QUESTION_ID = "C9B_HELD"
HOLD_BITCOIN_READBACK_PROMPT = "What holding bitcoin means on this estate"
HOLD_BITCOIN_READBACK_SENTENCE = (
    "You answered Yes, and your answer is kept in your charter. What your company holds is bitcoin itself, on the Bitcoin network, and not a token on any "
    "other network. Each wallet of the Ethereum-family networks shows a Bitcoin address of its own, derived from that wallet’s key; a wallet with a Solana key "
    "cannot hold bitcoin and shows none. Bitcoin sent to such an address is read through two independent sources and shown in bitcoin and in your reporting "
    "currency, and what is unconfirmed is shown as arriving and not counted as held. Bitcoin is sent from here in a payment run, to a Bitcoin payee on your "
    "whitelist, within your charter’s limits and the fee scale you set at the next question; an imported file and a deposit take no bitcoin.")
# the client's own fee scale, asked behind a Yes (version 21, C9C): the harness's company, where it holds bitcoin, gives the scale the page itself puts forward
# (shared/bitcoinfee.ts RECOMMENDED_BITCOIN_FEE_SCALE), as the page commits it — each band as typed, the last with no limit — and the read-back speaks it band by band
BITCOIN_FEE_SCALE_QUESTION_ID = "C9C"
BITCOIN_FEE_SCALE_TYPED = [{"belowUsd": "10", "percent": "30"}, {"belowUsd": "250", "percent": "20"}, {"belowUsd": "5000", "percent": "5"},
                           {"belowUsd": "100000", "percent": "1"}, {"belowUsd": "", "percent": "0.1"}]
BITCOIN_FEE_SCALE_COMPILED = [{"below_usd": 10, "max_fee_bps": 3000}, {"below_usd": 250, "max_fee_bps": 2000}, {"below_usd": 5000, "max_fee_bps": 500},
                              {"below_usd": 100000, "max_fee_bps": 100}, {"max_fee_bps": 10}]
BITCOIN_FEE_SCALE_SPOKEN = (
    "Band 1, payments below 10 US dollars: at most 30 percent of the amount sent. Band 2, payments of 10 US dollars or more and below 250 US dollars: at most "
    "20 percent of the amount sent. Band 3, payments of 250 US dollars or more and below 5,000 US dollars: at most 5 percent of the amount sent. Band 4, payments "
    "of 5,000 US dollars or more and below 100,000 US dollars: at most 1 percent of the amount sent. Band 5, payments of 100,000 US dollars or more: at most 0.1 "
    "percent of the amount sent. An amount equal to a band’s limit belongs to the next band.")


# Version 25's one question (Spec AER360-FLOOR-1; Spec T38), in the words of its one home, packages/shared/src/incomingfloor.ts at f4201382, byte
# for byte: its id, its own sentence, the instruction beside its field, the page's refusal of a zero, and the two forms of its read-back. NO
# FIGURE IS HERE, as none is in the estate's file: "no default, no suggestion, no amount in any sentence".
INCOMING_FLOOR_QUESTION_ID = "C20"
INCOMING_FLOOR_PROMPT = "Should small arriving amounts of the digital assets your estate lists be set aside as spam and, if so, below what amount?"
INCOMING_FLOOR_FIGURE_INSTRUCTION = ("Left blank, no floor is set and no arriving transfer is set aside for its amount. A zero is not a floor: leave the field empty for none, "
                                     "or write an amount above zero.")
INCOMING_FLOOR_ZERO_REFUSED = "A floor of zero would set nothing aside, so it is not taken as a floor. Leave the field empty to set no floor, or write an amount above zero."
INCOMING_FLOOR_NONE_READ_BACK = "Left empty: no floor is set. Every arriving transfer of a digital asset this estate lists is recorded as a transfer in, however small."
INCOMING_FLOOR_CHARTER_FIELD = "incomingFloor"  # questioncatalog.ts, C20's compilesTo: "the charter records the answer (incomingFloor.usdCents): the amount in US cents, or null"


def incoming_floor_read_back(figure: str) -> str:
    """`incomingFloorReadBack` (incomingfloor.ts at f4201382): the read-back of an amount, `figure` being the amount as the read-back speaks every figure."""
    return ("%s. An arriving transfer of a digital asset this estate lists whose worth, when it is recorded, is below this amount "
            "stands in the Spam list of the Incoming transfers page and is not recorded as a transfer in; one at this amount or above it is recorded as a transfer in. "
            "Where no worth can be had for a transfer, it is not set aside." % figure)


def _gate(question_id: str, one_of: Sequence[str]) -> Dict[str, Any]:
    return {"questionId": question_id, "oneOf": list(one_of)}


POLICY_CATALOG: List[Question] = [
    Question("A1", "text", None, None, True),
    Question("A4", "text", None, None, True),
    Question("A5", "currency", None, None, True),  # options dressed at run time from the currency registry
    # version 17 (Spec AER360-DEPT-1; Spec T35): the chapter "Your departments", before the people are named —
    #   DP1 "How many departments does your company have?"  DP2 "Can you please list them?"  DP3 the departments that have to do with the
    #   moving of funds, its options the list DP2 answered, dressed onto the page on its way out (services/departmentchapter.ts)
    Question("DP1", "count", None, None, True),
    Question("DP2", "list", None, None, True),
    # Spec T36: the catalogue writes no list of its own for DP3 — "The options are DP2's list" (questioncatalog.ts at 096ae1c9, DP3's compilesTo),
    # dressed onto the page on its way out — so this row carries the list this book's own DP2 answers (DEPARTMENTS), which is what the page
    # offers this book; every other multi_choice row carries its options, and a row that carried none could not be held to "the answer is one
    # the catalogue offers" (tests/test_aer360_answers.py). The served page's own offer stays the judge at the run (answer_for).
    Question("DP3", "multi_choice", None, list(DEPARTMENTS), True),
    # version 18 (Spec AER360-PRINCIPAL-1; Spec T35): one row a wallet of the estate, dressed from the estate's database; not compulsory as a
    # kind, because an estate with no wallet yet answers it with an empty list (SUCCESSOR_QUESTION_ID; the specification names it PS1)
    Question("PS1", "list", None, None, False),
    Question("A8", "list", None, None, True),
    # version 17: "Which department is this person in?", after the census, the entries arriving filled with A8's people
    Question("A8D", "list", None, None, True),
    Question("A9", "single_choice", None, ["No — this company stands alone"] + LEVELS_BENEATH, True),
    Question("A11", "single_choice", None, ["No", "Yes"], True),
    Question("B1", "statement", None, None),
    Question("B2", "statement", None, None),
    Question("B3", "statement", None, None),
    Question("B4", "multi_choice", _gate("A9", LEVELS_BENEATH),
             ["Level 2 may see level 3", "Level 3 may see level 4 — the agents and their wallets"]),
    Question("C9S", "statement", None, None),
    Question("C9", "multi_choice", None, list(OTHER_NETWORKS)),
    # version 20 (Spec AER360-BTC-1 §1; Spec T32): the Bitcoin holding, in Part C straight after C9 and not inside it, compulsory —
    #   C9B "Will this company hold bitcoin as a store of value?"
    Question("C9B", "single_choice", None, list(HOLD_BITCOIN_OPTIONS), True),
    # version 21 (Spec AER360-BTC-2; Spec T35): the client's Bitcoin fee scale, its own kind, straight after C9B and asked only behind its
    # Yes; not compulsory, and nothing arrives written. The book answers C9B No, so no estate serves this one to it.
    Question("C9C", "fee_scale", _gate("C9B", [HOLD_BITCOIN_YES]), None, False),
    # version 15 (Spec AER360-115; Spec T27): the company's two ceilings, asked again after the networks and before the approvers —
    #   C2 "Is there an amount so large that no one in this company should ever make a payment of it — no approval, no exception?"
    #   C3 "How much is the maximum total of payments that can be made daily?"
    Question("C2", "money", None, None, True),
    Question("C3", "money", None, None, True),
    Question("C10", "single_choice", None, list(ONE_TO_FIVE), True),
    Question("C11", "roster_multi", None, None, True),
    # version 14 (Spec 92): who approves a new payee, and — behind the third answer only — the CFO or the CFO's delegate
    Question("C11A", "single_choice", None, [PAYEE_APPROVAL_PAYMENT_APPROVERS, PAYEE_APPROVAL_CHANGE_APPROVERS, PAYEE_APPROVAL_CFO], True),
    Question("C11C", "list", _gate("C11A", [PAYEE_APPROVAL_CFO]), None, True),
    Question("C15", "single_choice", None, ["No", "Yes"], True),
    # version 14 (Spec 92): may a payee address be a venue's contract; its id is C19, not the C16 the spec drafted (C16 is retired for ever)
    Question("C19", "single_choice", None, [VENUE_YES, VENUE_NO], True),
    Question("C18", "list", None, None, True),
    Question("C12", "single_choice", None, list(ONE_TO_FIVE), True),
    Question("C12A", "single_choice", None, ["No", "Yes"], True),
    Question("C12B", "single_choice", _gate("C12A", ["Yes"]), list(ONE_TO_FIVE)),
    Question("C12C", "single_choice", _gate("C12A", ["Yes"]), list(ONE_TO_FIVE)),
    Question("C12D", "single_choice", _gate("C12A", ["Yes"]), list(ONE_TO_FIVE)),
    # version 25 (Spec AER360-FLOOR-1; Spec T38): the estate's floor for arriving transfers, the last question of Part C, a blank money field —
    #   C20 "Should small arriving amounts of the digital assets your estate lists be set aside as spam and, if so, below what amount?"
    # not compulsory, nothing written, nothing recommended; empty is the answer none, and a zero is refused at the page
    Question("C20", "money", None, None, False),
    Question("D0", "statement", None, None),
    Question("D4", "single_choice", _gate("A11", ["Yes"]),
             ["Pause it — hold everything for a person to review",
              "Stop it cold — halt the agent’s account until a person restores it"]),
    Question("E0", "statement", _gate("A9", LEVELS_BENEATH), None),
    Question("R0", "statement", None, None),
    Question("R1", "single_choice", None, ["No", "Yes"], True),
    Question("R2", "multi_choice", _gate("R1", ["Yes"]), ["Self-recovery", "Recovery by your approvers acting together"]),
    Question("R3", "single_choice", _gate("R1", ["Yes"]), ["1", "2"]),
    Question("G1", "statement", None, None),
]

# Version 11 asked these two between C15 and C18; version 12 retired them (spec 73). Kept so the
# book covers the frozen v11 ids the tests read, with the options v11 offered (commit 5492703^).
RETIRED_POLICY_QUESTIONS: List[Question] = [
    Question("C16", "single_choice", None, ["4 hours", "24 hours", "3 days", "Custom"], True),
    Question("C16C", "text", _gate("C16", ["Custom"]), None),
]

ACCOUNT_CATALOG: List[Question] = [
    Question("W0", "statement", None, None),
    Question("WN", "text", None, None, True),
    Question("W1", "single_choice", None, [PAYROLL, TREASURY, OPERATIONS, TRADING, AGENT, OTHER, CUSTOMER], True),
    Question("P1", "list", _gate("W1", [PAYROLL]), None, True),
    Question("P2", "single_choice", _gate("W1", [PAYROLL]),
             ["Monthly, on a set day", "Fortnightly", "Weekly", "Custom — days, hours, and the timezone the run is anchored to"]),
    Question("P3", "money", _gate("W1", [PAYROLL]), None, True),
    Question("P4", "roster_single", _gate("W1", [PAYROLL]), None),
    Question("T1", "money", _gate("W1", [TREASURY]), None, True),
    Question("T3", "single_choice", _gate("W1", [TREASURY]), ["Yes — always", "Only above the usual approval band"]),
    Question("T4", "percent", _gate("W1", [TREASURY]), None),
    Question("O1", "money", _gate("W1", [OPERATIONS, OTHER]), None),
    Question("O2", "money", _gate("W1", [OPERATIONS, OTHER]), None, True),
    Question("O3", "single_choice", _gate("W1", [OPERATIONS, OTHER]), ["Yes", "List only", "Anyone, freely"]),
    Question("O4", "roster_single", _gate("W1", [OPERATIONS, OTHER]), None),
    Question("X1", "multi_choice", _gate("W1", [TRADING]), list(OTHER_NETWORKS)),
    Question("X1V", "list", _gate("W1", [TRADING]), None),
    Question("X2", "money", _gate("W1", [TRADING]), None),
    Question("X3", "single_choice", _gate("W1", [TRADING]), ["Pause for review at 1.5× the usual pace", "Pause at 2×", "Pause at 3×"]),
    Question("X4", "single_choice", _gate("W1", [TRADING]), ["No — the list only", "Pause anywhere new for approval"]),
    Question("X5", "percent", _gate("W1", [TRADING]), None),
    Question("X6", "percent", _gate("W1", [TRADING]), None),
    Question("X7", "single_choice", _gate("W1", [TRADING]), ["No", "Yes"]),
    Question("X8", "single_choice", _gate("W1", [TRADING]), ["No", "Yes"]),
    Question("AG0", "statement", _gate("W1", [AGENT]), None),
    Question("AG2", "money", _gate("W1", [AGENT]), None, True),
    Question("AG3", "money", _gate("W1", [AGENT]), None, True),
    Question("AG5", "single_choice", _gate("W1", [AGENT]),
             ["Pause it — hold everything for a person to review", "Stop it cold — halt the account until a person restores it"]),
    Question("AG6", "roster_single", _gate("W1", [AGENT]), None),
    Question("PN0", "statement", None, None),
    Question("PN1", "single_choice", None, ["No", "Yes"], True),
    Question("PN2", "list", _gate("PN1", ["Yes"]), None),
    Question("WQ", "single_choice", None, list(ONE_TO_FIVE), True),
    Question("WA1", "list", None, None, True),
    Question("WA2", "single_choice", None, [WA2_YES, WA2_NO], True),
    # version 14 (Spec 92): the wallet's people and tiers, for every purpose but the agents'; WO3 only where WO1 names a person
    Question("WO1", "person_or_none", _gate("W1", NON_AGENT_PURPOSES), [HOLDER_PERSON, HOLDER_NO_ONE], True),
    Question("WO2", "list", _gate("W1", NON_AGENT_PURPOSES), None, True),
    Question("WO3", "money", _gate("WO1", [HOLDER_PERSON]), None, True),
    Question("WO4", "money", _gate("W1", NON_AGENT_PURPOSES), None, True),
    Question("WCW", "statement", _gate("W1", [PAYROLL, TREASURY, OPERATIONS, TRADING, OTHER, CUSTOMER]), None),
    Question("WCA", "statement", _gate("W1", [AGENT]), None),
    Question("WG1", "statement", None, None),
]

CATALOGS: Dict[str, List[Question]] = {"policy": POLICY_CATALOG, "wallet_account": ACCOUNT_CATALOG}
INTERVIEW_TYPES = ("policy", "wallet_account")


def question(interview_type: str, question_id: str) -> Optional[Question]:
    for q in CATALOGS[interview_type] + (RETIRED_POLICY_QUESTIONS if interview_type == "policy" else []):
        if q.id == question_id:
            return q
    return None


# ---------------------------------------------------------------------------
# The answers, in the wire shape `POST /v1/onboarding/interviews/:id/answers` takes as `value`
# (`services/onboarding.ts`, AnswerValue): statement {acknowledged}, single_choice {choice},
# multi_choice {choices}, text and currency {text}, list {entries}, money {cents}, percent
# {percent}, count {count}, roster_single and roster_multi {people} (work emails, as the wizard
# collects them — `apps/web/src/screens/Onboarding.tsx`, "Email addresses, comma separated"),
# person_or_none {choice, person: {name, email}} or {choice} alone (Spec 92, WO1).
# ---------------------------------------------------------------------------
ACK: Dict[str, Any] = {"acknowledged": True}


def _payee_entries() -> List[Dict[str, str]]:
    return [{"label": p["name"], "address": T.address(p["key"])} for p in T.PAYEES]


POLICY_ANSWERS: Dict[str, Dict[str, Any]] = {
    "A1": {"text": ESTATE["company"]},
    "A4": {"text": ESTATE["country"]},
    "A5": {"text": ESTATE["display_currency"]},
    # Spec T35 (catalog version 17, Spec AER360-DEPT-1): one department, Operations, which moves funds
    "DP1": {"count": len(DEPARTMENTS)},
    "DP2": {"entries": [{"name": name} for name in DEPARTMENTS]},
    "DP3": {"choices": list(DEPARTMENTS_THAT_MOVE_FUNDS)},
    # Spec T35 (catalog version 18, Spec AER360-PRINCIPAL-1): the rows are the estate's own wallets, which only the served page knows, so the
    # answer sent is composed at the run from that page (principal_chapter_answer); what is written here is the answer of an estate that holds
    # no wallet yet, which the page serves as an empty list
    "PS1": {"entries": []},
    "A8": {"entries": census_entries()},
    # Spec T35 (catalog version 17): each person of the census in the one department
    "A8D": {"entries": department_entries()},
    "A9": {"choice": "No — this company stands alone"},
    "A11": {"choice": "No"},
    "B1": ACK,
    "B2": ACK,
    "B3": ACK,
    "B4": {"choices": []},  # sight granted to no level beneath; not served while A9 is No
    "C9S": ACK,
    # Spec T35 (Spec AER360-ONE-1a): the networks the harness pays on, named by the charter — Arbitrum One for the three payments, Solana for the
    # Solana payee and the SOL payment; an estate uses the networks its own charter names and is refused any other at its doors
    "C9": {"choices": list(T.C9_NETWORK_CHOICES)},
    # Spec T32 answered Yes. Spec T35 answered No, by the foreman's decision of 13 December 2026, because the Bitcoin stations were then taught to an estate
    # that no longer stood. Spec HRW-3 taught them the estate of today and leaves the answer No: whether the harness's company on production holds bitcoin is the
    # owner's to say. A company born by a run with --holds-bitcoin answers Yes, with the scale the page itself puts forward (bitcoin_answers)
    "C9B": {"choice": HOLD_BITCOIN_NO},
    # served only behind C9B's Yes; written here as no scale, which validateValue takes as an answer
    "C9C": {"scale": None},
    # Spec T27: the company ceiling and the daily total — the figures every signing entry of the harness estates already carries
    "C2": {"cents": MONEY["company_ceiling_cents"]},
    "C3": {"cents": MONEY["daily_total_cents"]},
    "C10": {"choice": "1"},
    "C11": {"people": [PEOPLE[PAYMENT_APPROVER].email]},
    # Spec T11: a new payee is approved by the change approvers — the census at C12's count of two, the roster T10 asserts in S6
    "C11A": {"choice": PAYEE_APPROVAL_CHANGE_APPROVERS},
    # asked only behind C11A's third answer, which the book does not choose; written so a walk that reaches it is answered, not stopped
    "C11C": {"entries": []},
    "C15": {"choice": "Yes"},
    # Spec T11: Harness Holdings pays people and companies; the stipulation is the tighter law and the one that proves the chain
    "C19": {"choice": VENUE_NO},
    "C16": {"choice": "24 hours"},  # version 11 only; never served by version 12
    "C16C": {"text": ""},           # asked only behind Custom, which the book does not choose
    "C18": {"entries": [{"name": PEOPLE[SECURITY_CONTACT].name, "email": PEOPLE[SECURITY_CONTACT].email}]},
    "C12": {"choice": "2"},
    "C12A": {"choice": "No"},
    "C12B": {"choice": "2"},
    "C12C": {"choice": "2"},
    "C12D": {"choice": "2"},
    # Spec T38 (catalog version 25, Spec AER360-FLOOR-1): left empty, which is no floor — none of the harness's own arrivals, which are of cents,
    # is set aside as spam; {cents: null} is the answer of a money field that is not compulsory (validateValue at f4201382)
    "C20": {"cents": None},
    "D0": ACK,
    "D4": {"choice": "Stop it cold — halt the agent’s account until a person restores it"},  # the catalog recommends Stop it cold
    "E0": ACK,
    "R0": ACK,
    "R1": {"choice": "No"},          # the least the catalog allows
    "R2": {"choices": ["Self-recovery"]},
    "R3": {"choice": "1"},
    "G1": ACK,
}

ACCOUNT_ANSWERS: Dict[str, Dict[str, Any]] = {
    "W0": ACK,
    "WN": {"text": WALLET_ACCOUNT_NAME},
    "W1": {"choice": WALLET_ACCOUNT_PURPOSE},
    "P1": {"entries": _payee_entries()},
    "P2": {"choice": "Monthly, on a set day"},
    "P3": {"cents": MONEY["per_payment_cents"]},
    "P4": {"people": [PEOPLE[RUNS_THE_ACCOUNT].email]},
    "T1": {"cents": MONEY["treasury_ceiling_cents"]},
    "T3": {"choice": "Yes — always"},  # the catalog recommends it
    "T4": {"percent": None},
    "O1": {"cents": MONEY["per_day_cents"]},
    "O2": {"cents": MONEY["per_payment_cents"]},
    "O3": {"choice": "Yes"},           # the catalog recommends it: pause the first payment to somewhere new
    "O4": {"people": [PEOPLE[RUNS_THE_ACCOUNT].email]},
    "X1": {"choices": [T.C9_NETWORK_CHOICE]},
    "X1V": {"entries": _payee_entries()},
    "X2": {"cents": MONEY["per_day_cents"]},
    "X3": {"choice": "Pause at 2×"},   # recommended
    "X4": {"choice": "No — the list only"},  # recommended
    "X5": {"percent": None},
    "X6": {"percent": None},
    "X7": {"choice": "No"},
    "X8": {"choice": "No"},
    "AG0": ACK,
    "AG2": {"cents": MONEY["per_payment_cents"]},
    "AG3": {"cents": MONEY["per_day_cents"]},
    "AG5": {"choice": "Stop it cold — halt the account until a person restores it"},  # recommended
    "AG6": {"people": []},
    "PN0": ACK,
    # Spec T35 group 5: Cora Clerk's limit on this account, one US dollar a payment (PERSON_LIMIT) — the answers of the book in force as this
    # module was imported; `answer_in_force` gives PN1 No where the book in force is one whose payments do not stay within it (T14's testnet book)
    "PN1": {"choice": PN1_YES},
    "PN2": {"entries": person_limit_entries()},
    "WQ": {"choice": "1"},
    # Spec T11: Ben beside Ada, so the tiers name three people with WO2's Harriet and the read-back is not refused (tiersNeedThreePeople)
    "WA1": {"entries": [{"name": PEOPLE[PAYMENT_APPROVER].name, "email": PEOPLE[PAYMENT_APPROVER].email},
                        {"name": PEOPLE[WALLET_HOLDER].name, "email": PEOPLE[WALLET_HOLDER].email}]},
    "WA2": {"choice": WA2_YES},
    # Spec 92's wallet people and tiers (Spec T11). WO1 in the person_or_none shape: the choice, and the person behind the first option.
    "WO1": {"choice": HOLDER_PERSON, "person": {"name": PEOPLE[WALLET_HOLDER].name, "email": PEOPLE[WALLET_HOLDER].email}},
    "WO2": {"entries": [{"name": "Harriet", "surname": "Founder", "email": PEOPLE[THIRD_PARTY].email, "title": THIRD_PARTY_TITLE}]},
    "WO3": {"cents": MONEY["holder_alone_cents"]},    # 2.00 — arrives written at one dollar; the book writes the real figure
    "WO4": {"cents": MONEY["two_signatures_cents"]},  # 10.00 — arrives written at one dollar; the book writes the real figure
    "WCW": ACK,
    "WCA": ACK,
    "WG1": ACK,
}

ANSWERS: Dict[str, Dict[str, Dict[str, Any]]] = {"policy": POLICY_ANSWERS, "wallet_account": ACCOUNT_ANSWERS}


# ---------------------------------------------------------------------------
# The write that waits (Spec T19, 25 September 2026): a second wallet account at a release quorum of two.
# ---------------------------------------------------------------------------
# S14 walks a second wallet-account interview answered as the book answers the first, except its name, WQ = 2 and WA1 naming
# Ada and Ben — the two seated approvers of Spec 105's seats. At WQ 2 the platform governs the creation of the account's
# approved-destinations list on that roster (AER 360 Spec 109: `whitelist_modify` at WQ's count on WA1's people, WO2's third
# party seated beside them), so the compile answers 202 and the write waits until two of them sign. The name is the harness's
# own, never a customer estate's.
APPROVALS_ACCOUNT_NAME = "Harness Holdings — approvals"
APPROVALS_QUORUM = "2"
APPROVALS_APPROVERS = (PAYMENT_APPROVER, WALLET_HOLDER)  # ada, ben


def approvals_account_overrides() -> Dict[str, Dict[str, Dict[str, Any]]]:
    """
    Spec T19 §1: S14's answers over the book's for the second wallet account — WN its name, WQ two, WA1 Ada and Ben — in the
    shape `Runner.answer_overrides` takes (the Treasury's own answers travel the same way, Spec T14). Every other answer is the
    book's, so the account is the Operating account's twin but for who releases and how many.
    """
    return {"wallet_account": {
        "WN": {"text": APPROVALS_ACCOUNT_NAME},
        "WQ": {"choice": APPROVALS_QUORUM},
        "WA1": {"entries": [{"name": PEOPLE[k].name, "email": PEOPLE[k].email} for k in APPROVALS_APPROVERS]},
    }}


def approvals_account_answers() -> Dict[str, Dict[str, Any]]:
    """The wallet-account answers S14 gives, question by question: the book's with the overrides laid over (the dry run prints them)."""
    answers = dict(ACCOUNT_ANSWERS)
    answers.update(approvals_account_overrides()["wallet_account"])
    return answers


# ---------------------------------------------------------------------------
# The Solana road (Spec T29 and HRW-2, written 24 October 2026, amended 30 October 2026): two Solana wallets, one payee, one SOL payment.
# ---------------------------------------------------------------------------
# S5s presses Create a new wallet twice with the network Solana (Wallets.tsx: `chain: 'solana'` on both steps of the press) and whose wallet
# This estate — beside the book's second wallet account (APPROVALS_ACCOUNT_NAME, Spec T19). The first is the wallet the SOL payment leaves,
# the second is its payee: the proof's destination is a wallet on the threshold cluster, never a seed-phrase wallet of the owner's (the owner's
# ruling of 29 October 2026, Spec T29 §0a.2), so the SOLANA_PAYEE key §3.2 drafted for payee.env is ignored where present and the report says
# so. The estate names a pressed wallet itself ("Wallet <n>", fundingwallet.ts pressedWalletNameFor); the names here are the harness's own
# words for the two, and the level and the beneficiary are what the press carries for This estate: level 1, no beneficiary.
SOLANA_WALLET = {"key": "SOLANA_WALLET", "name": "Solana wallet", "whose": "estate", "level": 1, "beneficiary": None, "chain": T.SOLANA_CHAIN}
SOLANA_WALLET_2 = {"key": "SOLANA_WALLET_2", "name": "Solana wallet 2", "whose": "estate", "level": 1, "beneficiary": None, "chain": T.SOLANA_CHAIN}
SOLANA_WALLETS = (SOLANA_WALLET, SOLANA_WALLET_2)
SOLANA_PAYEE_NAME = "Harness Holdings — Solana wallet 2"   # the payee S6s makes of the second wallet's address, on chain solana, whitelisted by the ceremony
SOLANA_PAYMENT_INVOICE = "HH-S001"                          # S7s-1's one payment
SOLANA_PROBE_INVOICE = "HH-S002"                            # S7s-2's probe: reviewed from the funding wallet and refused at the curve belt, never created
# THE SOL AMOUNT IS THE OWNER'S FIGURE (Spec T29 §0a.3): written here by him as a plain decimal of SOL (for example "0.001"); the brief writes
# none. While it is None, S7s-1 prints the wallet's address, stops before any review naming this field, and moves nothing; the dry run prints the
# placeholder. The one-dollar total (Spec T24) counts this payment with S7's three at the estate's own valuation (never a price of the harness's
# own), so a figure here needs room under the dollar that the book's USDC payments leave — on the book as T24 left it (0.50, 0.01 and 0.49) there
# is none, and the owner lowers those three where he writes this one.
SOLANA_PAYMENT_SOL: Optional[str] = None
SOLANA_AMOUNT_PLACEHOLDER = "<aer360_answers.SOLANA_PAYMENT_SOL, the owner's figure in SOL>"


class SolanaPayment(NamedTuple):
    key: str
    payee_key: str       # the wallet the payee is: SOLANA_WALLET_2
    payee_name: str
    amount: str          # a plain decimal of SOL
    invoice: str
    expect: str
    why: str

    @property
    def lamports(self) -> int:
        return T.lamports_of(self.amount)


def solana_payment(amount: Optional[str] = None) -> Optional[SolanaPayment]:
    """
    The one Solana payment of the book (Spec T29 §3.3): SOL from the first Solana wallet to the second, under the hold at the estate's valuation,
    signed through BIS 100 and broadcast by the estate. None while the owner has not written his figure (SOLANA_PAYMENT_SOL), read at call time.
    """
    figure = SOLANA_PAYMENT_SOL if amount is None else amount
    if figure is None:
        return None
    return SolanaPayment("PS1", SOLANA_WALLET_2["key"], SOLANA_PAYEE_NAME, str(figure), SOLANA_PAYMENT_INVOICE, "proceeds to approval",
                         "SOL from the first Solana wallet to the second, both the harness's own; under the hold at the estate's valuation; "
                         "the fee the wallet's own lamports, topped up by the platform's sponsor where short of the 0.01 SOL reserve")


# ---------------------------------------------------------------------------
# Bitcoin (Spec T32, 14 November 2026; taught again by Spec HRW-3, 26 December 2026): what the Bitcoin stations offer the estate's payment doors.
# ---------------------------------------------------------------------------
# A COMPANY THAT HOLDS NONE, which is what the book answers: each door is offered one Bitcoin row to hear its refusal — a payee (S6b), a set of one payment for
# its review (S7b-1), a row of an imported file (S7b-2), and a run at its creation (S7b-3). The address is BIP-173's own published example and the amount above
# the network's smallest output, so that the door's own reason is what is met; nothing is written and nothing moves. The names and the references are the
# harness's own, so a row the estate wrongly kept is found by them.
# A COMPANY THAT HOLDS BITCOIN (--holds-bitcoin at its birth): the payee is THE OWNER'S OWN BITCOIN ADDRESS, filed by hand in payee.env (OWNER_BITCOIN_ADDRESS)
# and never invented, never the repository's; and one payment of THE OWNER'S OWN FIGURE is entered, approved and followed. Until he writes a figure here nothing
# is created: the review alone is asked, which signs and sends nothing.
BITCOIN_PAYEE_PROBE_NAME = "Bitcoin payee probe"        # S6b: the payee offered where the door is to refuse it, never written
BITCOIN_PAYEE_NAME = "Harness bitcoin payee"            # S6b: the payee of a company that holds bitcoin, at the owner's own address
BITCOIN_ONE_OFF_NAME = "Bitcoin probe destination"      # S7b-1, S7b-3: the declared one-off's payee name
BITCOIN_SET_INVOICE = "HH-B001"                         # S7b-1: the set offered to the review, never created
BITCOIN_RUN_INVOICE = "HH-B002"                         # S7b-3: the run offered at its creation where it is to be refused, never submitted
BITCOIN_REVIEW_INVOICE = "HH-B003"                      # S7b-1: the payment to the whitelisted payee offered to the review, never created
BITCOIN_PAYMENT_INVOICE = "HH-B004"                     # S7b-3: the one payment of a company that holds bitcoin, of the owner's own figure
BITCOIN_RUN_KEY = "PB1"                                 # S7b-3: the run's key in its idempotency key and its reference, as S7's are P1 to P3
BITCOIN_IMPORT_FILENAME = "harness-bitcoin.csv"         # S7b-2: the file of one row
BITCOIN_PAYMENT_SATOSHIS: Optional[int] = None          # the owner's figure for one Bitcoin payment, in satoshi; None until he writes one


def bitcoin_answers(holds: bool) -> Dict[str, Dict[str, Any]]:
    """C9B and C9C as a company that holds bitcoin answers them, over the book's No; nothing where it holds none (Spec HRW-3)."""
    if not holds:
        return {}
    return {HOLD_BITCOIN_QUESTION_ID: {"choice": HOLD_BITCOIN_YES}, BITCOIN_FEE_SCALE_QUESTION_ID: {"scale": [dict(band) for band in BITCOIN_FEE_SCALE_TYPED]}}


# ---------------------------------------------------------------------------
# The limits, offered to the estate's review and to nothing else (Spec T35, 13 December 2026).
# ---------------------------------------------------------------------------
# THE BOOK WRITES NO PAYMENT HERE. Three reviews, each of one payment that is never created and never paid, each under a reference of the harness's
# own so that a run the estate wrongly made of one is found by it: a payment Cora Clerk enters one cent above her limit for one payment (S7p-1,
# expected refused PERSON_LIMIT_EXCEEDED); a payment of one cent entered under a sign-in that no invitation names, where the harness holds one
# (S7p-2, expected refused PERSON_LIMIT_SIGN_IN_UNNAMED — "one cent is refused as six dollars is": it is the sign-in that is refused); and a payment
# one cent above the estate's own limit for one transaction (S11, expected refused SANDBOX_PAYMENT_CEILING in the sentence that names the limit).
# The payee offered is the book's first listed payee — on a real chain the owner's own wallet, as for every payment of the book.
PERSON_LIMIT_PROBE_INVOICE = "HH-L001"                  # S7p-1: the payment offered to the review as Cora, above her limit, never created
UNNAMED_SIGN_IN_PROBE_INVOICE = "HH-L002"               # S7p-2: the payment offered to the review under a sign-in no invitation names, never created
ESTATE_LIMIT_PROBE_INVOICE = "HH-L003"                  # S11: the payment offered to the review above the estate's limit for one transaction, never created
PROBE_ONE_CENT = 1                                      # how far above a limit a probe stands, and the whole of S7p-2's payment: one US cent


# ---------------------------------------------------------------------------
# The shape an answer takes once the estate has stored it (Spec T8).
# ---------------------------------------------------------------------------
def _stored_key(key: str) -> tuple:
    encoded = key.encode("utf-8")
    return (len(encoded), encoded)


def as_the_estate_stores(value: Any) -> Any:
    """
    An answer as the estate holds it once written, which is the order the read-back speaks it in.

    `answers.value` is a jsonb column (`apps/server/src/db/onboardingschema.ts`, `value: jsonb('value')`),
    and PostgreSQL's jsonb does not keep the order an object's keys arrived in: it stores them shortest
    key first and, at equal length, in byte order (jsonb_util.c, lengthCompareJsonbStringValue), and a
    driver reading the column back hands the estate an object in that order. The read-back speaks a
    list entry's values in the order it finds them (`services/onboarding.ts`, the `spoken` switch:
    `Object.values(e).join(' — ')`), so the census the harness sends as name, email, role is spoken as
    `name — role — email` — which is what the estate said on 20 September 2026 and what the harness's
    own rendering, in the order it had sent, called a disagreement. Nested objects are reordered the
    same way; lists keep their order, as jsonb keeps it; scalars are returned as they are.
    """
    if isinstance(value, dict):
        return {key: as_the_estate_stores(value[key]) for key in sorted(value.keys(), key=_stored_key)}
    if isinstance(value, list):
        return [as_the_estate_stores(item) for item in value]
    return value


class UnknownQuestion(Exception):
    """The estate served a question the book does not know. The run stops at the station and prints it."""

    def __init__(self, interview_type: str, question_id: str, prompt: str, kind: str):
        super().__init__("the answer book has no answer for %s question %s (%s): %s" % (interview_type, question_id, kind, prompt))
        self.interview_type = interview_type
        self.question_id = question_id
        self.prompt = prompt
        self.kind = kind


class AnswerDoesNotFit(Exception):
    """The book's answer is not one the served page offers, or the served kind is not the book's."""

    def __init__(self, question_id: str, prompt: str, kind: str, cause: str, offered: Optional[List[str]] = None):
        super().__init__("%s (%s): %s" % (question_id, kind, cause))
        self.question_id = question_id
        self.prompt = prompt
        self.kind = kind
        self.cause = cause
        self.offered = offered


SHAPE_OF_KIND = {
    "statement": "acknowledged",
    "single_choice": "choice",
    "multi_choice": "choices",
    "text": "text",
    "currency": "text",
    "list": "entries",
    "money": "cents",
    "percent": "percent",
    "count": "count",
    "roster_single": "people",
    "roster_multi": "people",
    "person_or_none": "choice",  # Spec 92: {choice, person} behind the first option, {choice} alone behind "No one"
    "fee_scale": "scale",        # Spec AER360-BTC-2, C9C: {scale: [bands]} or {scale: null}, no scale set (onboarding.ts, AnswerValue; Spec T35)
}


def answer_in_force(interview_type: str, question_id: str) -> Optional[Dict[str, Any]]:
    """
    The book's answer to a question as the book in force gives it, or None where the book knows no such question. Every answer is the one
    written in ANSWERS but PN1's: the limit for a named person is recorded only by a book whose own payments stay within it
    (person_limit_in_force), so where T14's testnet figures are in force PN1 is answered No and PN2 is not served. Read at call time.
    """
    book = ANSWERS.get(interview_type, {})
    if question_id not in book:
        return None
    if interview_type == "wallet_account" and question_id == "PN1" and not person_limit_in_force():
        return {"choice": PN1_NO}
    return book[question_id]


def _served_rows(served: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    The rows a served page of the principals' chapter carries: the entries it arrives filled with (the page's prior value, as A8D's entries
    arrive), or, where the page carries them under another name, the first list of rows found on it that name a wallet. The estate dresses
    them in routes/onboarding.ts, which is not among the reference files, so they are found by the one field questioncatalog.ts names for
    every row (`wallet`) and nothing of their shape is assumed beyond it.
    """
    prior = served.get("priorValue")
    if isinstance(prior, dict) and isinstance(prior.get("entries"), list):
        return [dict(row) for row in prior["entries"] if isinstance(row, dict)]
    for key, inner in served.items():
        if key in ("listFields", "options") or not isinstance(inner, list):
            continue
        rows = [dict(row) for row in inner if isinstance(row, dict) and PRINCIPAL_ROW_FIELDS[0] in row]
        if rows:
            return rows
    return []


def _choice_options(served: Dict[str, Any], field_key: str) -> List[str]:
    """The options a list question's page offers for one field of an entry (listFields), or none where it offers none."""
    for field in served.get("listFields") or []:
        if isinstance(field, dict) and field.get("key") == field_key and isinstance(field.get("options"), list):
            return [str(option) for option in field["options"]]
    return []


OPTION_TOKEN_BRACKETS = "<>"  # beside the option's start, its end and white space, what may stand on either side of a work email held whole


def _holds_whole(option: str, email: str) -> bool:
    """
    Whether an option holds a work email as a whole token (Spec T37): somewhere in the option the email stands bounded on each side by the
    option's start or its end, white space, or an angle bracket — "Ben Signatory <harness+ben@aeredium.io>". Compared without case. An email
    that stands only inside a longer address (a character before it, after it, or both, that is none of those) is not held whole.
    """
    text, wanted = option.lower(), email.lower()
    if not wanted:
        return False
    at = text.find(wanted)
    while at != -1:
        end = at + len(wanted)
        before = text[at - 1] if at > 0 else ""
        after = text[end] if end < len(text) else ""
        if all(edge == "" or edge.isspace() or edge in OPTION_TOKEN_BRACKETS for edge in (before, after)):
            return True
        at = text.find(wanted, at + 1)
    return False


def _option_naming(options: Sequence[str], person: Person) -> Optional[str]:
    """
    The option that names a person WHOLE, compared without case; None where none does. First an option equal to their work email, then one
    equal to their name, as before; then, since Spec T37 (the security reading of pull request 36), an option that holds the work email as a
    whole token (`_holds_whole`). Until Spec T37 the last arm took the first option whose text merely contained the email, so an option for
    another person whose address held that email as a part would have been taken as theirs; such an option names nobody here.
    """
    for wanted in (person.email.lower(), person.name.lower()):
        for option in options:
            if option.strip().lower() == wanted:
                return option
    for option in options:
        if _holds_whole(option, person.email):
            return option
    return None


def principal_chapter_answer(served: Dict[str, Any]) -> Dict[str, Any]:
    """
    PS1's answer, composed from the page the estate served (Spec T35; Spec AER360-PRINCIPAL-1). One row a wallet, each as the estate served
    it — nothing of a row is changed but the two fields the question asks. THE PRINCIPAL: a row whose principal the estate already records is
    kept as served ("read-only where the birth recorded one"); a row that records none names Ben Signatory (WALLET_PRINCIPAL), by the option
    the page offers for him where it offers options, else by his work email, as every person is sent on this wire. THE SUCCESSOR: kept as
    served, which is the page's own "not yet decided" where no successor was ever named; a row served with no successor field at all is sent
    an empty one, which the read-back speaks as not yet decided (spokenAnswer). An estate that serves no row — no wallet yet — is answered
    with an empty list, as the page offers. The page's choice among options is checked: where the page offers principals and none names Ben,
    the book's answer does not fit and the station stops, as for any choice the page does not offer.
    """
    principal = PEOPLE[WALLET_PRINCIPAL]
    wallet_key, principal_key, successor_key = PRINCIPAL_ROW_FIELDS
    options = _choice_options(served, principal_key)
    entries: List[Dict[str, Any]] = []
    for row in _served_rows(served):
        recorded = row.get(principal_key)
        if not (isinstance(recorded, str) and recorded.strip()):
            named = _option_naming(options, principal) if options else principal.email
            if named is None:
                raise AnswerDoesNotFit(str(served.get("questionId", "")), str(served.get("prompt", "")), str(served.get("kind", "")),
                                       "the book names %s (%s) the principal of %r, whom the page does not offer" % (
                                           principal.name, principal.email, row.get(wallet_key)), list(options))
            row[principal_key] = named
        if not isinstance(row.get(successor_key), str):
            row[successor_key] = ""
        entries.append(row)
    return {"entries": entries}


def answer_for(interview_type: str, served: Dict[str, Any]) -> Dict[str, Any]:
    """
    The book's answer for the question a page served (`page.question`), after checking that the
    served kind is the book's kind and that a choice is among the options the page offers. Spec T35: the
    answer is the book in force's (answer_in_force); the principals' chapter is composed from the rows the
    page serves (principal_chapter_answer); and a department A8D places a person in is checked against the
    departments the page offers for that field.
    """
    question_id = str(served.get("questionId", ""))
    prompt = str(served.get("prompt", ""))
    kind = str(served.get("kind", ""))
    book = ANSWERS.get(interview_type, {})
    if question_id not in book:
        raise UnknownQuestion(interview_type, question_id, prompt, kind)
    known = question(interview_type, question_id)
    if known is not None and kind and kind != known.kind:
        raise AnswerDoesNotFit(question_id, prompt, kind, "the estate serves it as %s; the book knows it as %s" % (kind, known.kind))
    if interview_type == "policy" and question_id == PRINCIPAL_QUESTION_ID:
        return principal_chapter_answer(served)
    value = answer_in_force(interview_type, question_id) or book[question_id]
    if interview_type == "policy" and question_id == "A8D":
        offered_departments = _choice_options(served, "department")
        for entry in value.get("entries") or []:
            if offered_departments and entry.get("department") not in offered_departments:
                raise AnswerDoesNotFit(question_id, prompt, kind, "the book places %s in %r, which the page does not offer" % (
                    entry.get("name"), entry.get("department")), offered_departments)
    field = SHAPE_OF_KIND.get(kind)
    if field is not None and field not in value:
        raise AnswerDoesNotFit(question_id, prompt, kind, "the book's answer carries no %r for a %s question" % (field, kind))
    offered = served.get("options")
    if isinstance(offered, list) and offered:
        chosen = [value["choice"]] if "choice" in value else list(value.get("choices", []))
        if kind == "currency":
            chosen = [value.get("text")]
        for choice in chosen:
            if choice not in offered:
                raise AnswerDoesNotFit(question_id, prompt, kind,
                                       "the book answers %r, which the page does not offer" % (choice,), [str(o) for o in offered])
    return value


# ---------------------------------------------------------------------------
# The walk the book expects: which questions are visible given its own answers, in the catalog's
# order. The dry run prints one answer per visible question; the live run follows the server.
# ---------------------------------------------------------------------------
def _visible(q: Question, answers: Dict[str, Dict[str, Any]]) -> bool:
    if not q.depends_on:
        return True
    gate = answers.get(q.depends_on["questionId"])
    if not gate:
        return False
    chosen = gate.get("choice")
    if isinstance(chosen, str):
        return chosen in q.depends_on["oneOf"]
    choices = gate.get("choices")
    if isinstance(choices, list):
        return any(c in q.depends_on["oneOf"] for c in choices)
    return False


def expected_walk(interview_type: str) -> List[Question]:
    """
    The questions a version-25 estate serves for this book, in order (an estate at an earlier version serves the same less what the versions
    after it added: ADDED_BY_VERSION). The book is the one in force as this module was imported, so the walk carries PN2 behind PN1's Yes.
    """
    answers = ANSWERS[interview_type]
    return [q for q in CATALOGS[interview_type] if _visible(q, answers)]


def all_question_ids(interview_type: str) -> List[str]:
    """Every id the book answers for an interview type: the live catalog's and, for the policy, the two v11 retired."""
    ids = [q.id for q in CATALOGS[interview_type]]
    if interview_type == "policy":
        ids += [q.id for q in RETIRED_POLICY_QUESTIONS]
    return ids


def kind_of(interview_type: str, question_id: str) -> Optional[str]:
    q = question(interview_type, question_id)
    return q.kind if q else None


# ---------------------------------------------------------------------------
# THE READ-BACK BOOK (Spec T27, moved here and taught Spec AER360-CAT-16 by Spec T31, 1 November 2026).
# ---------------------------------------------------------------------------
# The lines the read-back says BESIDE an answer, that no question asks: what a ceiling becomes (Spec AER360-115), what a figure does while
# the estate is in the sandbox, and the week and the month derived from a daily figure (Spec AER360-CAT-16 and the owner's rulings of 29
# October 2026, amended 30 October). Read from aeredium/AERAccounts main at a80ac13 (PR #144), not from memory:
#
#   apps/server/src/services/onboarding.ts   readback(): for each answer, in this order, the answer's own line; SANDBOX_FIGURE ("What this
#                                            figure does while your estate is in the sandbox") beside a money or count answer the sandbox
#                                            replaces, where the figure is above the allowance (sandboxFigureRecorded); DERIVED_WEEK_MONTH ("The
#                                            weekly and monthly figures, derived from this one") beside every daily figure; then, for C2 and C3
#                                            above zero, C2_WRITTEN or C3_WRITTEN (ceilingReadBackSentence). Every one is synthetic.
#   apps/server/src/services/sandboxlaw.ts   SANDBOX_REPLACED_FIGURES: C2 and C3; O2, P3, T1, AG2, WO4, O1, X2 and AG3.
#   apps/server/src/services/questioncatalog.ts  DAILY_FIGURE_QUESTION_IDS: C3; O1, X2 and AG3.
#   apps/server/src/services/charterceilings.ts  ceilingReadBackSentence: in the sandbox, sandboxCeilingReadBackSentence — "Recorded as your
#                                            production figure: …" — before any promise of a write; elsewhere ceilingWrittenSentence, and, where an
#                                            earlier Policy Interview stands written, STANDING_CEILING_KEPT, or STANDING_CEILING_CHANGED_BY_QUORUM where
#                                            the change quorum stands behind the write (Spec AER360-118 rewrote the first and added the second).
#   packages/shared/src/realm.ts             SANDBOX_PAYMENT_CEILING_USD_CENTS = 10000 (ruling four, "Add a zero. Make it 100.") and
#                                            SANDBOX_FIGURE_RECORDED_SENTENCE.
#   packages/shared/src/derivedvolumes.ts    derivedVolumesSentence: seven and thirty-one times the day, in cents, and the one way to change them.
#   packages/shared/src/money.ts             usdCentsSaid: "US$" and the whole dollars grouped by threes, the cents only where there are any.
#
# The allowance is the realm's law, read from its one home in the estate, and no figure of the owner's; the book answers C2 and C3 as Spec T27
# set them, and this section writes no answer. A line here the estate does not speak, or a line the estate speaks in other words or in another
# place, is a finding of S10 (aer360_harness.audit_lines_beside); the comparison is strict, as Spec T27's was.
#
# SPEC T35 (13 December 2026): THE READ-BACK BOOK LEARNS THE LIMIT FOR ONE TRANSACTION AND THE TWO STATES' NAMES, read at 096ae1c9 in
# reference/estate-at-096ae1c9/ (services/onboarding.ts readback; packages/shared/src/realm.ts), with the estate's own records beside them
# (docs/specs: aer360-cat-16-amendment, aer360-one-1b, aer360-plain-2). What moved, and by which specification:
#
#   THE ALLOWANCE IS GONE AND THE BOUND IS THE ESTATE'S OWN LIMIT (Spec AER360-ONE-1b, items 1 and 5; Spec AER360-PLAIN-2, item 2). Until
#   Spec AER360-ONE-1b the line beside a figure stood where the figure was above a constant of the code, the sandbox's US$100. Since it, the
#   read-back says the line beside "a figure above the estate's limit", the limit being the figure on the estate's own row (two dollars
#   unless AEREDIUM set another), handed to the read-back by the route; where no figure was handed in, "nothing is said of a figure nobody
#   read". Its sentence is realm.ts's figureRecordedSentence and its heading "What this figure does while your estate is in limited mode".
#   THIS IS THE AUDITOR'S FINDING OF 13 DECEMBER, EXPLAINED: O1 is US$50 a day, which is not above US$100 and is above US$2, so the estate
#   now says that line directly after O1's own (line 6) and the derived week and month after it (line 7), exactly as its specifications have
#   it. The order of the three was Spec AER360-CAT-16's and has not moved; the line between them is Spec AER360-ONE-1b's. The estate is right
#   and the book was behind: `lines_beside` now takes the estate's limit, and expects the line wherever the figure is above it.
#
#   THE TWO STATES HAVE ONE NAME EACH (Spec AER360-PLAIN-2, item 1): "limited mode" and "production mode" in everything a person reads. The
#   stored value of the realm is unchanged (`sandbox`, `live`), and SANDBOX_REALM stays the stored value the read-back's `realm` carries.
#
#   WHAT A CEILING BECOMES IN LIMITED MODE IS PRINTED AND NOT MATCHED. The line's place and its heading are onboarding.ts's and are held as
#   before; its sentence is composed by services/charterceilings.ts, which is not among the reference files, and Spec AER360-PLAIN-2 (item 3)
#   changed what the entries of an estate in limited mode carry, so the sentence Spec T31 read at a80ac13 ("... While your estate is in the
#   sandbox ...") is no longer the estate's. The book gives no sentence for it there (`spoken` None), and the auditor prints the estate's.
#   The sentences of an estate in production mode stand as Spec T31 read them; no harness estate is in production mode.
READBACK_BOOK_SOURCE = ("aeredium/AERAccounts main at 096ae1c9 (12 December 2026), as copied to reference/estate-at-096ae1c9/: services/onboarding.ts "
                        "readback and packages/shared/src/realm.ts, with docs/specs aer360-cat-16-amendment, aer360-one-1b and aer360-plain-2; and, for "
                        "what those files do not carry (services/charterceilings.ts, derivedvolumes.ts, money.ts), main at a80ac13 as Spec T31 read it")
SANDBOX_REALM = "sandbox"                    # packages/shared/src/realm.ts SANDBOX_REALM: the STORED value the read-back's `realm` carries
LIVE_REALM = "live"                          # realm.ts LIVE_REALM: the other stored value
LIMITED_MODE = "limited mode"                # realm.ts LIMITED_MODE: what a person reads of an estate whose stored realm is `sandbox`
PRODUCTION_MODE = "production mode"          # realm.ts PRODUCTION_MODE: what a person reads of an estate whose stored realm is `live`
REALM_READBACK_QUESTION_ID = "REALM"         # services/onboarding.ts: the synthetic first line, said only in limited mode
REALM_READBACK_PROMPT = "Where this estate opens"  # services/onboarding.ts readback: the heading of that line
DEFAULT_MARK_LETTER = "S"                    # realm.ts DEFAULT_SANDBOX_MARK_LETTER: the letter a reference of an estate in limited mode is marked with
ESTATE_LIMIT_FIELD = "perTransactionLimitUsdCents"  # wire.ts WorkspaceView: the estate's own limit for one transaction, in US cents as a decimal string; null where it carries none
SANDBOX_REPLACED_FIGURES: Dict[str, Tuple[str, ...]] = {"policy": ("C2", "C3"), "wallet_account": ("O2", "P3", "T1", "AG2", "WO4", "O1", "X2", "AG3")}
DAILY_FIGURE_QUESTION_IDS: Dict[str, Tuple[str, ...]] = {"policy": ("C3",), "wallet_account": ("O1", "X2", "AG3")}
DAYS_IN_A_WEEK = 7                           # derivedvolumes.ts DAYS_IN_A_WEEK (ruling two)
DAYS_IN_A_MONTH = 31                         # derivedvolumes.ts DAYS_IN_A_MONTH (ruling two)


def usd_cents_said(cents: Any) -> str:
    """`usdCentsSaid` (money.ts): US$, the whole dollars grouped by threes with commas, and the cents only where there are any."""
    value = int(cents)
    whole, rest = divmod(abs(value), 100)
    return "%sUS$%s%s" % ("-" if value < 0 else "", "{:,}".format(whole), "" if rest == 0 else ".%02d" % rest)


def dollars_ceiling_of(cents: Any) -> int:
    """`dollarsCeilingOf` (aapclient.ts): a figure in cents as the whole dollars the platform holds, rounded UP, so the ceiling is never smaller than the figure."""
    return (int(cents) + 99) // 100


def whole_cents(value: Any) -> Optional[int]:
    """A figure as the answer store carries it — a whole number of cents in a string — or None for a blank or anything else."""
    cents = value.get("cents") if isinstance(value, dict) else value
    if isinstance(cents, str) and cents.isdigit() and cents.isascii():
        return int(cents)
    return None


def mode_said(realm: Any) -> str:
    """`modeSaid` (realm.ts): a stored realm, said to a person — `live` is production mode, and anything else, an absent value among them, limited mode."""
    return PRODUCTION_MODE if realm == LIVE_REALM else LIMITED_MODE


def realm_words(realm: Any) -> str:
    """The state as a person reads it, and the stored value named as the stored value: "limited mode (the stored value of the realm is sandbox)"."""
    return "%s (the stored value of the realm is %s)" % (mode_said(realm), realm if isinstance(realm, str) and realm else "not stated")


def estate_limit_said(limit_cents: Optional[int]) -> str:
    """`estateLimitSaid` (realm.ts): "your estate’s limit of US$2" where the row's figure is in hand, and "your estate’s limit" where none is."""
    return ("your estate’s limit of %s" % usd_cents_said(limit_cents)) if limit_cents is not None else "your estate’s limit"


SANDBOX_REAL_MONEY = ("Your estate is in limited mode: a payment you submit is real money and really leaves, and one transaction "
                      "may not exceed your estate’s limit. AEREDIUM moves your estate to production mode once your estate’s "
                      "identity is verified, and the limit is removed then; nothing about your charter changes when it does.")  # realm.ts SANDBOX_REAL_MONEY


def sandbox_read_back_sentence(limit_cents: Optional[int] = None, letter: str = DEFAULT_MARK_LETTER) -> str:
    """`sandboxReadBackSentence` (realm.ts at 096ae1c9), word for word: the read-back's first line for an estate in limited mode, naming its limit where the row's figure was handed in."""
    return ("%s Every payment of an estate in limited mode is marked with a leading \"%s-\" on its reference. "
            "Every figure you answer is recorded for production mode; until then, one transaction may not exceed "
            "%s, whatever figure you answer, and your figures take effect when your estate is in production mode, with nothing further from you." % (
                SANDBOX_REAL_MONEY, letter, estate_limit_said(limit_cents)))


def figure_recorded_sentence(limit_cents: Optional[int]) -> str:
    """`figureRecordedSentence` (realm.ts at 096ae1c9): the page's and the read-back's sentence beside a figure answered above the estate's limit (Spec AER360-ONE-1b, item 5)."""
    return "Recorded for production mode. Until then, one transaction may not exceed %s." % estate_limit_said(limit_cents)


def per_transaction_limit_sentence(limit_cents: int) -> str:
    """`perTransactionLimitSentence` (realm.ts at 096ae1c9): the review's one sentence for a payment priced above the estate's limit, under the code SANDBOX_PAYMENT_CEILING."""
    said = usd_cents_said(limit_cents)
    return "One transaction of your estate may not exceed %s while your estate is in limited mode. Make the payment %s or less." % (said, said)


ESTATE_LIMIT_IN_A_SENTENCE = "your estate’s limit of US$"  # how every sentence of realm.ts names the figure, for reading it out of the read-back's first line


def limit_named_in(sentence: Any) -> Optional[int]:
    """The estate's limit as a sentence of the estate names it ("your estate’s limit of US$2"), in US cents; None where the sentence names no figure."""
    text = str(sentence or "")
    at = text.find(ESTATE_LIMIT_IN_A_SENTENCE)
    if at < 0:
        return None
    figure = ""
    for ch in text[at + len(ESTATE_LIMIT_IN_A_SENTENCE):]:
        if ch.isdigit() or ch in ",.":
            figure += ch
        else:
            break
    figure = figure.rstrip(".,").replace(",", "")
    if not figure or figure.count(".") > 1:
        return None
    whole, _, cents = figure.partition(".")
    if not whole.isdigit() or (cents and not (cents.isdigit() and len(cents) == 2)):
        return None
    return int(whole) * 100 + (int(cents) if cents else 0)


SANDBOX_FIGURE_READBACK_QUESTION_ID = "SANDBOX_FIGURE"
SANDBOX_FIGURE_PROMPT = "What this figure does while your estate is in limited mode"  # services/onboarding.ts readback at 096ae1c9
DERIVED_VOLUMES_READBACK_QUESTION_ID = "DERIVED_WEEK_MONTH"
DERIVED_VOLUMES_PROMPT = "The weekly and monthly figures, derived from this one"
DERIVED_CHANGE_THE_DAILY_FIGURE = "To change the weekly or monthly figure, change the daily figure."
NO_DAILY_FIGURE_DERIVES_NOTHING = ("No daily figure is written, so no weekly or monthly figure is derived from it. Write a daily figure and the "
                                   "weekly and monthly figures follow, seven and thirty-one times it.")


def derived_volumes_sentence(daily_cents: Any) -> str:
    """`derivedVolumesSentence` (derivedvolumes.ts): "US$X per day, so US$7X per week and US$31X per month", then the one way to change them."""
    day = int(daily_cents)
    return "%s per day, so %s per week and %s per month. %s" % (
        usd_cents_said(day), usd_cents_said(day * DAYS_IN_A_WEEK), usd_cents_said(day * DAYS_IN_A_MONTH), DERIVED_CHANGE_THE_DAILY_FIGURE)


# The company's two ceilings (Spec AER360-115; Spec T27): the questions, the line said beside each, and the sentences of charterceilings.ts.
CEILING_QUESTION_IDS = {"perPayment": "C2", "perDay": "C3"}  # questioncatalog.ts CEILING_QUESTION_IDS
CEILING_READBACK_LINES = {"perPayment": ("C2_WRITTEN", "What the company ceiling becomes"), "perDay": ("C3_WRITTEN", "What the daily total becomes")}
CEILING_WRITTEN_SENTENCES = {  # charterceilings.ts ceilingWrittenSentence: the figure, then the rounding clause where the answer carried cents
    "perPayment": ("Written to the signing platform as the per-payment limit of every signing entry this estate draws up on its own account: %s.%s "
                   "No single payment above it is approved, on any network."),
    "perDay": "Written to the signing platform as the daily limit of the same entries: %s.%s No payment that takes a day’s total above it is approved.",
}
CEILING_ROUNDED_UP = (" That is your figure rounded up to the next whole dollar, because the platform holds whole dollars, so the ceiling is never "
                      "smaller than yours.")
# Spec AER360-118 rewrote the kept sentence ("…and this estate has no road for that change yet" until it built the road) and added the quorum's.
STANDING_CEILING_KEPT = ("Where such a limit already stands above zero, this write leaves it as it stands: changing a limit that stands is a change of "
                         "the company’s rules, which your change quorum (C12) must agree to, and this write carries no such agreement.")
STANDING_CEILING_CHANGED_BY_QUORUM = ("Where such a limit already stands above zero, this change replaces it: a limit that stands is changed only with the "
                                      "agreement of your change quorum (C12), and this change is written when that agreement is given.")
CEILING_PARTNER_UNANSWERED = ("Not written to the signing platform while %s is not answered above zero: the platform refuses every payment while "
                              "either limit of a signing entry stands at zero, so this estate writes the two together or not at all.")


ALLOWANCE_UNTIL_SPEC_ONE_1B_USD_CENTS = 10000  # realm.ts SANDBOX_PAYMENT_CEILING_USD_CENTS at a80ac13 (Spec AER360-CAT-16, ruling four): US$100; removed from the estate's code by Spec AER360-ONE-1b


def sandbox_ceiling_read_back_sentence(which: str, cents: Any) -> str:
    """
    `sandboxCeilingReadBackSentence` AS SPEC T31 READ IT AT a80ac13 (charterceilings.ts; Spec AER360-CAT-16, ruling five): recorded as the
    production figure, the allowance on the entries meanwhile. Kept as the record of what the estate said until Spec AER360-ONE-1b, for a
    double of that estate; today's estate says other words here, which are not among the reference files of Spec T35 and are printed and
    not matched (`lines_beside`).
    """
    per = "per payment" if which == "perPayment" else "per day"
    return ("Recorded as your production figure: US$%s %s. While your estate is in the sandbox, every signing entry this estate draws up on its own "
            "account carries %s %s instead; your figure is written to them when your estate goes live, with nothing further from you." % (
                "{:,}".format(dollars_ceiling_of(cents)), per, usd_cents_said(ALLOWANCE_UNTIL_SPEC_ONE_1B_USD_CENTS), per))


def ceiling_read_back_sentence(which: str, cents: Any, partner_cents: Any, amending: bool = False, by_quorum: bool = False, sandbox: bool = False) -> str:
    """
    `ceilingReadBackSentence` (charterceilings.ts at a80ac13), word for word. In the sandbox the sandbox's sentence, before any promise of a
    write (Spec AER360-CAT-16, ruling five) — the estate's words until Spec AER360-ONE-1b, see `sandbox_ceiling_read_back_sentence`. Elsewhere,
    beside a partner answered above zero, the figure the platform will hold — and, where an earlier Policy Interview of the estate stands
    written (`amending`), that a standing limit is replaced by the change quorum's agreement (`by_quorum`, Spec AER360-118) or kept; beside a
    partner not answered above zero, that nothing is written and why.
    """
    if sandbox:
        return sandbox_ceiling_read_back_sentence(which, cents)
    partner = whole_cents(partner_cents)
    if partner is not None and partner > 0:
        written = CEILING_WRITTEN_SENTENCES[which] % ("US${:,}".format(dollars_ceiling_of(cents)), "" if int(cents) % 100 == 0 else CEILING_ROUNDED_UP)
        if not amending:
            return written
        return "%s %s" % (written, STANDING_CEILING_CHANGED_BY_QUORUM if by_quorum else STANDING_CEILING_KEPT)
    named = ("the daily total (%s)" % CEILING_QUESTION_IDS["perDay"]) if which == "perPayment" else ("the company ceiling (%s)" % CEILING_QUESTION_IDS["perPayment"])
    return CEILING_PARTNER_UNANSWERED % named


def lines_beside(interview_type: str, question_id: str, value: Any, partner_value: Any = None, sandbox: bool = False,
                 amending: bool = False, by_quorum: bool = False, limit_cents: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    The lines the read-back says directly after an answer's own line, in the order it lays them (services/onboarding.ts readback at 096ae1c9),
    for the lines this book carries. `sandbox` is the stored realm's word for an estate in limited mode, and `limit_cents` the estate's own
    limit for one transaction as its row carries it (None where no figure is in hand).

      SANDBOX_FIGURE       beside a figure the realm's law bounds, where the estate is in limited mode and the figure is ABOVE THE ESTATE'S
                           LIMIT (Spec AER360-ONE-1b, item 5): realm.ts's figureRecordedSentence, naming the limit. Not said where no limit is
                           in hand ("nothing is said of a figure nobody read"). Until Spec T35 the book expected it above the sandbox's US$100,
                           which is why the run of 13 December found the next line one place further down than the book had it.
      DERIVED_WEEK_MONTH   beside every daily figure, after the line above where that one stands (Spec AER360-CAT-16, rulings two and three).
      C2_WRITTEN, C3_WRITTEN  for C2 and C3 above zero in a Policy Interview, the line saying what the ceiling becomes. In limited mode its
                           sentence is not in the reference files, so `spoken` is None: its place and its heading are held, its words printed.

    `partner_value` is the other ceiling's answer (C3 beside C2, C2 beside C3). Each line is {questionId, prompt, spoken}; none where the answer
    has none beside it.
    """
    out: List[Dict[str, Any]] = []
    kind = kind_of(interview_type, question_id)
    cents = whole_cents(value)
    if sandbox and kind in ("money", "count") and question_id in SANDBOX_REPLACED_FIGURES.get(interview_type, ()) and cents is not None \
            and limit_cents is not None and cents > limit_cents:
        out.append({"questionId": SANDBOX_FIGURE_READBACK_QUESTION_ID, "prompt": SANDBOX_FIGURE_PROMPT, "spoken": figure_recorded_sentence(limit_cents)})
    if question_id in DAILY_FIGURE_QUESTION_IDS.get(interview_type, ()):
        out.append({"questionId": DERIVED_VOLUMES_READBACK_QUESTION_ID, "prompt": DERIVED_VOLUMES_PROMPT,
                    "spoken": NO_DAILY_FIGURE_DERIVES_NOTHING if cents is None else derived_volumes_sentence(cents)})
    if interview_type == "policy" and question_id in CEILING_QUESTION_IDS.values() and cents is not None and cents > 0:
        which = "perPayment" if question_id == CEILING_QUESTION_IDS["perPayment"] else "perDay"
        line_id, prompt = CEILING_READBACK_LINES[which]
        out.append({"questionId": line_id, "prompt": prompt,
                    "spoken": None if sandbox else ceiling_read_back_sentence(which, str(cents), partner_value, amending, by_quorum, False)})
    return out


# ---------------------------------------------------------------------------
# THE REFUSALS OF TODAY'S ESTATE THE STATIONS EXPECT (Spec T35), each read at 096ae1c9 in reference/estate-at-096ae1c9/packages/shared/src/
# refusals.ts and realm.ts, word for word. The codes are the stored names; what a person is shown beside a refusal is another matter
# (refusalCodeShown) and is not matched.
# ---------------------------------------------------------------------------
SANDBOX_PAYMENT_CEILING = "SANDBOX_PAYMENT_CEILING"          # refusals.ts: one transaction above the estate's own limit, at the review, at creation and before anything is signed
SANDBOX_PAYMENT_CEILING_SHOWN = "LIMIT_FOR_ONE_TRANSACTION"  # refusals.ts refusalCodeShown: the name a person is shown beside that refusal
SANDBOX_ALLOWANCE_EXCEEDED = "SANDBOX_ALLOWANCE_EXCEEDED"    # refusals.ts RETIRED_REFUSAL_CODES: raised nowhere since Spec AER360-PLAIN-2, and still read on a stored row
SANDBOX_BOUND_GATE = "sandbox_bound"                         # wire.ts SetReviewPayload: the review's gate for the estate's limit, present for an estate in limited mode
PERSON_LIMIT_GATE = "person_limit"                           # wire.ts: the review's gate for a named person's limits, absent for every other review
PERSON_LIMIT_EXCEEDED = "PERSON_LIMIT_EXCEEDED"              # refusals.ts: a payment above a figure the charter set for the person who entered it; 422
PERSON_LIMIT_SIGN_IN_UNNAMED = "PERSON_LIMIT_SIGN_IN_UNNAMED"  # refusals.ts: a run entered under a sign-in the estate cannot tie to one person; 422
PERSON_LIMIT_SIGN_IN_UNNAMED_SENTENCE = (
    "This account’s charter sets limits for named people, and AER 360 cannot tell which one person the sign-in that entered this payment belongs to, so the payment is refused. "
    "Each person enrols a passkey under an invitation of their own; the payment can then be entered again under a passkey that is one person’s alone.")
WALLET_PRINCIPAL_REQUIRED = "WALLET_PRINCIPAL_REQUIRED"      # refusals.ts: a wallet was to be born with no principal, or with one not seated on Level 1; 422 (Spec AER360-PRINCIPAL-1)
WALLET_PRINCIPAL_REQUIRED_SENTENCE = "A wallet is born with its principal: name one seated Level 1 person."
PRINCIPAL_EMAIL_FIELD = "principalEmail"                     # Spec AER360-PRINCIPAL-1: the field both presses that bear a wallet carry, on each of their two steps
SUCCESSOR_EMAIL_FIELD = "successorEmail"                     # the optional field the harness never sends: no successor is named, "not yet decided" by default


def person_per_payment_limit_sentence(email: str, limit_cents: int, amount_cents: int) -> str:
    """`personPerPaymentLimitSentence` (refusals.ts at 096ae1c9): whose limit, its figure, the payment's figure, and that the company's charter set it."""
    limit = usd_cents_said(limit_cents)
    return ("This payment is %s, and %s may pay at most %s in one payment from this account: your company’s charter set that limit for them. "
            "Make the payment %s or less, or have it entered by a person whose limit allows it." % (usd_cents_said(amount_cents), email, limit, limit))


def person_per_payment_limit_said(message: Any, email: str, limit_cents: int) -> bool:
    """
    Whether a sentence is the estate's for a payment above a person's figure for one payment, with that person and that figure: the sentence of
    refusals.ts word for word, the payment's own figure being whatever the estate priced it at (a figure of US dollars, which the harness
    prints and does not match — the price is the estate's own valuation at the review).
    """
    text = str(message or "")
    head = "This payment is US$"
    limit = usd_cents_said(limit_cents)
    tail = (", and %s may pay at most %s in one payment from this account: your company’s charter set that limit for them. "
            "Make the payment %s or less, or have it entered by a person whose limit allows it." % (email, limit, limit))
    if not (text.startswith(head) and text.endswith(tail)):
        return False
    figure = text[len(head):len(text) - len(tail)]
    return bool(figure) and all(ch.isdigit() or ch in ",." for ch in figure) and figure[0].isdigit()
