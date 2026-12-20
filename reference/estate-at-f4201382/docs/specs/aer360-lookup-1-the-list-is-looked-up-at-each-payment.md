# Spec AER360-LOOKUP-1 — The approved list is looked up at each payment, and never taken from memory

*The record of what was built. Written 17 December 2026 on branch
`feat/aer360-lookup-1-the-list-is-looked-up-at-each-payment`, begun from main
`49c9a8c8`. Three commits, one for each group, and no other.*

## The owner's words

13 November 2026: "The agent is not allowed to keep any wallet in memory. It
needs to look up the whitelists every time because whitelists are the
prerogative of the clients. It can change them. A wallet that was real
yesterday may no longer be authorized today." And, told that a current copy is
held: "It needs to be a lookup every time. It needs to be mechanical, no
memory."

30 November 2026, of a change judged when it is drafted and applied later:
check again when it is applied; if it is no longer allowed by then, it is
refused in words and nothing is created.

12 December 2026: "we are enforcing everything that we say to the client or
that the client has requested."

## Where the code would not allow the brief as written

Read first. Each of these is a place where the brief's words and the code did
not meet, and what was built there.

1. **One look-up is two requests of the platform, not one read.** The brief
   counts "one for each payment". The estate keeps the id of its approved list
   nowhere, and the look-up is forbidden to keep anything between two calls,
   so each look-up first asks the platform for the estate's lists, to find the
   one it pays by, and then for that list's entries. That is the mirror's own
   road (`requireWhitelistId`, then `listWhitelistEntries`), and no route of
   the platform's client reads one address. Measured below.
2. **The creation's write is in `services/payoutsets.ts`, which the fence does
   not name.** The brief asks that a creation bring the estate's copy to the
   platform, and that `reviewSet` still write nothing. The creation lives in
   `createSet`, in `payoutsets.ts`. That file gained one import and two calls
   of the mirror's own write, one after each of its two calls of `reviewSet`.
   Nothing else of it changed: not the digest, not the transaction, not the
   idempotency. **This is an edit outside the files the brief names, taken
   without an answer.**
3. **`services/setgates.ts` changed in two places beside "where a row's
   standing is read".** `isDestinationNew` took a database and four facts in
   place of the review's own three arguments, gained `exceptSetId`, and is
   exported, so that the judgment before signing asks "is this destination
   new" by the one reading and not by a second. `standingOfListStatus` is the
   three lines that turned the list's word into a standing, named and
   exported for the same reason.
4. **The look-up reads one word from the estate's own row.** "The mirror's own
   reading and no second one" includes the mirror's one exception: an address
   whose addition is still gathering the approvals that would create it has
   no entry on the platform's list, and the mirror keeps the estate's own
   `pending_promotion` for it. The look-up keeps that word too, read from the
   estate's row. It is never "on the list": under every rule a pending
   address is refused or made to wait exactly as an unlisted one is, in the
   sentence for a pending address.
5. **Under "anyone, freely" a look-up is still made for a payment in
   bitcoin.** The brief says no look-up is made where the charter's rule
   needs no list, and also that bitcoin's own record check is fed by the same
   look-up. That check holds a Bitcoin payment to an approved payee whatever
   the charter says of other destinations, so it is judged by the list under
   every rule, and its standing is looked up always.
6. **Bitcoin's count of approved payees still reads the estate's rows**
   (`whitelistedBitcoinPayees`, `services/bitcoin/payroad.ts`, outside the
   fence). The record check is handed that count beside the payee's own
   standing. Where the look-up finds this payment's own payee approved, the
   count it is handed is at least one, whatever a row that stands behind
   says, in the review and in the walk. What is left: a Bitcoin payment to a
   payee that is not approved is refused either as "this payee is not
   approved" or as "the estate has no approved Bitcoin payee", and which of
   the two sentences is said is still chosen by the estate's rows.
7. **A run "entered and approved while the address stood approved, then
   deactivated, then executed" cannot be arranged by a clock.** The approval
   that completes a run starts its execution and does not wait for it. So the
   suites move the platform at the look-up's own door: at the estate's next
   request for its lists, which is after the approval and before the
   payment's look-up reads the list (`atTheLookupsDoor`, `test/lookup1.ts`).
8. **The Runs page's source did not change.** It already shows a payment's
   reason as the server keeps it and the server's one line beside it. A suite
   of the page holds that it does so for this judgment.
9. **Two files beside the Client Manual's chapters carry its edition and the
   line of ours beside a refusal**: `library/corpus.ts` (the edition's number)
   and `packages/shared/src/explain.ts` (the table the run's page and
   Reference E read). Both changed, by the repository's own rule for each.
10. **The commit of group 1 fails the type check on one line** of the tests'
    helper (`test/lookup1.ts`, a return type that could not be named). The
    suites do not check types and the type check was not run again after the
    helper was written. The commit of group 2 puts it right.

## What stood before

- The charter's rule for a destination has one reading, `destinationOutcome`
  (`services/destinationlaw.ts`). It is not changed.
- That rule was applied at a run's review and at its creation, and at no later
  door. `services/approvals.ts` reads nothing of an address.
  `services/execution.ts` read an address's standing before signing for a
  payment in bitcoin alone.
- The standing the gate read was the estate's own row,
  `payee_addresses.whitelist_status`: a copy. The copy was brought to the
  platform's list by `refreshWhitelistMirror`, whose comment said it was
  "called before the payment gate reads whitelist status". Its one caller was,
  and is, `GET /v1/payees`.

## What was built

### Group 1. One look-up, and the two gates a run meets when it is entered

- **The one function**: `lookUpApprovedList` (`services/listlookup.ts`). It
  asks the platform for the estate's list and its entries, reads each entry by
  the mirror's own reading (`mirrorReading` and `mirrorStatus`,
  `services/payees.ts`), and answers each address's standing, or why it could
  not be told. It keeps nothing between two calls and writes nothing. One call
  may ask about several addresses: a review judges all of a run's destinations
  at one moment, and one answer of the platform is that moment.
- **Four causes, each its own code, sentence and status**
  (`approvedListNotReadRefusal`, `packages/shared/src/refusals.ts`):

  | Cause | Code | Status |
  | --- | --- | --- |
  | The platform refused the read (401, 403; and 429) | `APPROVED_LIST_READ_REFUSED` | 502 |
  | It could not be reached, or did not answer in time (and 408) | `APPROVED_LIST_UNREACHABLE` | 503 |
  | Our question was found wrong (any other 4xx) | `APPROVED_LIST_QUESTION_WRONG` | 502 |
  | An answer with an error (5xx, or no JSON), no active list of the estate's, or a word the mirror cannot read | `APPROVED_LIST_ANSWER_UNREADABLE` | 502 |

  A list that could not be read is answered `told: false`. It is never a
  standing: not on the list and not off it.
- **The review and the creation** (`reviewSet`, `services/setgates.ts`) ask
  one look-up for every listed destination of the run and judge by its
  answer. A destination that could not be told carries the refusal on its row
  and on the gate, the gate does not pass, and the row is not judged.
  `reviewSet` writes nothing: it hands back the rows of the copy the look-up
  found behind, and `createSet` brings them to the platform.
- **The mirror's reading and its write are named** (`services/payees.ts`):
  `mirrorKey`, `mirrorEntriesByKey`, `mirrorReading`, `mirrorRowIsBehind` and
  `bringMirrorToPlatform` are what stood inside `refreshWhitelistMirror`'s
  loop, unchanged, so that the look-up reads by that reading and the copy is
  brought by that write. The trail's row for a copy moved to approved says
  which road moved it: `register_read`, `run_creation`, `payment_lookup` or
  `held_release`.
- **The comment at the head of `refreshWhitelistMirror` is put right**, and so
  is the line of the file's own head that said a payment gate reads the copy
  "only after a refresh". Neither was ever true.
- **The platform's double** gained two points at which a suite fails the read
  of a list's entries once: `whitelistEntries` (a status and words of the
  suite's choosing) and `whitelistEntriesUnanswered` (the socket closed with
  nothing written). Both stand after the read is authenticated; nothing is
  answered that the platform could not answer. A suite deactivates or approves
  an entry by writing the platform's own word and flag on the double's entry,
  as the suites before this one did.
- **The rehearsal's road is not changed.** It chooses where a payment that
  breaks no rule goes by reading the estate's own rows (`compliantDestination`,
  `services/rehearsalroad.ts`: the newest row marked approved), as before.
  The run it then enters is reviewed, created and executed by the same road
  as every run, so that run is judged by the look-up.

### Group 2. Each payment, before anything is signed for it

- **The judgment**: `judgeDestinationNow` (`services/execution.ts`). The
  charter as it stands, read as the run road reads it (`newestWrittenCharter`);
  the list as it stands, by the one look-up, for this payment's address alone;
  and the destination judged by `destinationOutcome`.
- **Where**: in `drivePayment`, after the curve belt, which writes and asks
  nothing, and before the roads part. So the gas roads, the recovery
  account's road, Solana's and bitcoin's all meet it. **Only a payment found
  `queued` is judged.** One found in any other state was built, asked of the
  gate or sent by an earlier walk, and is read by its own road as before.
- **A payment the charter no longer allows** ends `failed`, with its sentence
  on it and on the trail, nothing built and nothing asked of the gate, and
  the walk goes on. Code `PAYMENT_DESTINATION_NO_LONGER_ALLOWED`, 422. Its
  sentence says what stood when the run was entered, what stands now, what
  was not done and what to do.
- **A list or a charter that could not be read** leaves the payment `queued`
  with the words on it, and Retry attempts it again. The list's four codes
  above; a charter that could not be read is `POLICY_UNREACHABLE`, as it is on
  bitcoin's road today.
- **"Pause the first payment to somewhere new"**: where the outcome is that
  the destination waits, the payment goes on only where the run carries an
  approval by somebody who is not its author; else it ends `failed` under
  `PAYMENT_DESTINATION_WAITS_UNAPPROVED`, 422.
  **How a run's approvals are kept and read**: as rows of `set_approvals`, one
  for each credential that signed, each with the digest it signed and whether
  it counts as one of the charter's eyes (`quorum`) or as a lending wallet's
  client's press (`client`). Read here: the rows over the run's current
  digest that count as `quorum` and whose credential is not the run's author.
  A client's press is not read as the approval the pause waits for.
- **A held payment, at its release** (`resolveHold`, the approve press): the
  same judgment, after the limits' belt and before the gate is asked to
  complete the signature. **What becomes of the hold** is what becomes of it
  at every refused release today: the press is refused with the sentence, the
  payment stays `held`, nothing of it is written and the gate is not asked.
  The address is approved again and the press made again, or the hold is
  rejected. A rejection is never judged.
- **A declared one-off** is judged by the charter as it stands: under "only
  the list" it is refused. **Its caps are not judged again.** What it consumed
  of its period when the run was entered stays consumed, because that is what
  a failed payment's does today: nothing in `execution.ts` gives anything back
  to the one-off ledger.
- **Bitcoin's own record check** is handed the look-up's answer for the
  payment, where it read the estate's row.
- **The trail**: the payment's own existing kinds, `instruction.failed` and
  `instruction.queued`, with the sentence and what the judgment read. **No
  kind is added.** The run's own page reads both. The Actions page shows
  neither, as it shows no failed or queued payment today.
- **Not changed**: the run's digest and what the approvers signed;
  `approvals.ts`; the order of a run's payments; a run's states and a
  payment's states; the limits' belt, which still answers first; anything
  after a signature.

### Group 3. The words, the pages, the record and the manual

- **Six refusals**, each in its own code and sentence with its status, and a
  suite that asserts each sentence. The line of ours beside each
  (`FOUNDER_SENTENCE_FOR_PLATFORM_REFUSAL`), because the line said where none
  is written speaks of the signing platform refusing, which is not true of
  these.
- **The Runs page** shows a payment ended by this judgment in its sentence
  and the line beside it, and a payment whose list could not be read as not
  sent, with Retry. The page gained no sentence of its own, so nothing was
  added to the pages' register.
- **The Client Manual, edition 0.30**, of 17 December 2026: chapter 7 under
  Execution, chapter 9, Reference B under "Approved list, looked up at each
  payment", Reference E, and the note in chapter 18. Each place says the
  check is made before signing and is not the last one, and that no message
  is sent to anybody for a payment refused by it. (Built as edition 0.29,
  while 0.28 stood on main. Joined with main by Spec AER360-JOIN-1 after Spec
  AER360-PAYEE-1, whose edition is 0.29, this one is the edition after it,
  0.30.)
- **`CHANGELOG.md`**: a new entry at the head.

## Every door of the estate that judges a destination

| Door | Where | Its callers | Before | Now |
| --- | --- | --- | --- | --- |
| A run's review | `reviewSet`, gate 1 (`setgates.ts`) | `POST /v1/sets/review` and `POST /v1/imports/:importId/review` (`routes/sets.ts`) | The estate's row | One look-up at that review. Writes nothing |
| A run's creation | `createSet` → `reviewSet` (`payoutsets.ts`) | `POST /v1/sets` (`routes/sets.ts`); the rehearsal's courier (`rehearsalroad.ts`) | The estate's row | One look-up at that creation; the copy brought to the platform |
| The same run posted again | `createSet` → `reviewSet` | The same two | The estate's row | The same |
| The rehearsal's review | `rehearsalroad.ts` → `reviewSet` | The acceptance rehearsal | The estate's row | One look-up. The file is not changed |
| Bitcoin's record check at a review | `bitcoinChainPreflight` (`execution.ts`), handed to `reviewSet` | A review and a creation | The row's standing as resolved from the estate's row; the count of approved payees from the estate's rows | The row's standing from the review's look-up; the count as before, and at least one where the look-up finds this payee approved |
| Each payment, before signing | `drivePayment` → `judgeDestinationNow` (`execution.ts`) | `walkRun` ← `executeSet` ← `executeRun` ← `POST /v1/sets/:setId/execute`; and `executeOnApproval` ← `submitForApproval` and `recordApproval` (`approvals.ts`), and the boot's `resumeInterruptedRuns` | No judgment, on any road but bitcoin's | The charter now, one look-up now, `destinationOutcome` |
| Bitcoin's record check at the walk | `driveBitcoinPayment` → `bitcoinPaymentRecordRefusal` | `drivePayment` | The estate's row | The look-up the judgment just made |
| A held payment's release | `resolveHold` → `judgeDestinationNow` | `POST /v1/approvals/held/:id/approve` (`routes/approvals.ts`) | No judgment | The charter now, one look-up now, `destinationOutcome` |
| A run's approval | `approvals.ts` | — | Reads nothing of an address | Not changed. Not built |

**Readers of the estate's row that judge no payment**, each as before: the
Payees page and its refresh; the roads that propose, approve and reject an
address, which read the row to find the platform's entry again; the
rehearsal's choice of a destination; the Completed page
(`completedrequests.ts`); the name of a payee in a movements export
(`movementlegs.ts`, `whitelistNames`); the mark of a possible imitation on an
incoming transfer (`incomingtransfers.ts`). And one that counts:
`whitelistedBitcoinPayees`, item 6 above.

Under "anyone, freely", for a destination on a network other than bitcoin, no
look-up is made and the gate's evidence line ("1 on the approved list, 0
one-off") still counts by the estate's row. Nothing is judged by it.

## What a run costs

Measured by `services/lookup1.walk.test.ts`, on a run of fifty payments to one
approved payee, against the platform's double on this machine:

| | Look-ups | Requests of the platform | Time in look-ups | The whole walk |
| --- | --- | --- | --- | --- |
| "Only the list" | 50 | 100 | 133 ms in all, 2.7 ms each | 24,503 ms |
| "Anyone, freely" | 0 | 0 | — | 24,480 ms |

One look-up for each payment, which is two requests. Against the double the
look-ups are one two-hundredth of the walk. The double answers on this
machine's own loopback, so this figure says nothing of the platform in
service: there each look-up is two round trips to it, and each request has the
client's bound of fifteen seconds. A review and a creation cost one look-up
each, whatever the number of payments. The run is created by one review, so
entering and paying a run of fifty costs fifty-two look-ups where the author
reviews it once first.

## Every decision taken without an answer

1. **`services/payoutsets.ts` was edited**, which the fence does not name
   (item 2 of the first section).
2. **Approvals are read as the ceremony counts them**: `quorum` rows over the
   current digest, by a credential that is not the author's. A lending
   wallet's client's press is not counted.
3. **THIS TIGHTENS ONE ROAD THAT PAYS TODAY.** A charter may let the person who
   prepared a run be one of its approvers. Under "pause the first payment to
   somewhere new", a run to a new unlisted address then needs one approval,
   and today the author's own approval meets it. By the brief's words the
   judgment before signing asks for an approval "by somebody who is not its
   author". So such a run, whose only approval is its author's, is entered
   and approved as before and its payment to the new address is now not
   signed. The review and the creation are not changed and still count the
   author's approval.
4. **"New", at a payment**, is asked by the review's own function with the
   run's own payments left out: the estate has no payment of another run, not
   rejected, to that chain and address.
5. **The trail uses the two existing kinds and adds none.** So the Actions
   page shows nothing of a payment refused by this judgment; the run's page
   does.
6. **A refused release leaves no row on the trail**, as a refused release
   leaves none today. The copy is brought to the platform at it.
7. **No message is sent to anybody**, the security contact included. The brief
   rules a notice out. Chapters 7 and 9 of the manual say, of every refusal,
   that the security contact is emailed; the passages added beside them say
   that for this one no message is sent.
8. **408 is told as not reached in time and 429 as a refusal of the read.** An
   answer that names no active list of the estate's is told as an answer the
   estate cannot read.
9. **A charter that could not be read at a payment** leaves it queued under
   `POLICY_UNREACHABLE`, the code bitcoin's road uses for the same fault.
10. **The review and the creation say one sentence for a list not read**:
    "So this run was not judged, and nothing was created. Review it again in a
    few minutes." It is true at both, and `reviewSet` is not told which of the
    two called it.
11. **The sentence says what the estate knows of the day the run was
    entered**: that the charter allowed the destination then. The estate keeps
    no record of where an address stood at that moment, so the sentence does
    not claim one.
12. **A listed payment whose row the estate no longer holds** is looked up by
    the payment's own chain and address.
13. **The copy is brought to the platform** at the same run posted again and
    at a held payment's release too, beside the creation and the payment the
    brief names.
14. **The branch was entered by switching the working folder to it**, a
    command the brief's list does not name. The folder stood on main, and the
    brief orders all work onto this branch and none onto main.
15. **The suites keep their charters in an answer store of their own**,
    `aer_onboarding_lookup1_test`, beside the test database
    `aeraccounts_test_lookup1a`.

## The tests

**Red on `49c9a8c8`. I did not check that commit out to watch them fail.** Each
file imports a function or a code that does not exist there, so none of them
loads. What each would show there by behaviour, read from the code: the gates
read the estate's row, so every run below was judged by a copy nobody had
refreshed, and no payment was judged before signing on any road but
bitcoin's.

New suites:

- `services/lookup1.review.test.ts`, 18 tests: two look-ups ask the platform
  twice; nothing asked, nothing read; the four causes at each of three doors;
  the six sentences and statuses; a word the mirror cannot read; each of the
  four destination rules at a review and a creation after a deactivation
  nobody opened the Payees page for; an address approved at the platform
  while the copy says proposed; the list not read at a review and a creation.
- `services/lookup1.walk.test.ts`, 17 tests, on the gas roads with no chain
  and no built contracts: one payment failed in its sentence and the other
  signed; the removal between two payments of one walk; one look-up for each
  payment and none under "anyone, freely"; the closed reading; the pause, with
  and without an approval by another; a one-off under a charter changed to
  "only the list", and its ledger unchanged; the four causes and an unread
  word, queued and then paid by Retry; a payment found `broadcasting`; a held
  payment's release refused, then not read, then released; no state added;
  the limits' belt first; the digest byte for byte; and the fifty payments.
- `library/lookup1.manual.test.ts`, 6 tests.

Tests added to existing suites: one in `services/sol114.walk.test.ts`
(Solana), one in `services/recovery/payment.test.ts` (the recovery account),
two in `routes/bitcoinsent.test.ts` (bitcoin at the walk, with a payment
already sent not judged again; and at the review), two in
`apps/web/src/screens/runs.test.tsx`.

### Existing tests changed, and why

- `routes/whitelistedreadswhitelisted.test.ts`, "status "pending", active
  true: the same refusal naming the contradiction, and the row is not paid".
  Its last assertion held that a review refuses the address as
  `ADDRESS_PROMOTION_PENDING`. **It passed only because the copy was never
  looked up**: the platform's entry for the address is the very flag and word
  the mirror refuses to read. The review now answers
  `APPROVED_LIST_ANSWER_UNREADABLE` with the platform's word. The address is
  still not paid.
- `library/manual.test.ts`, six tests that hold the edition's figure, each
  moved from 28 and "0.28" to 29 and "0.29" (as built; 30 and "0.30" since
  the join by Spec AER360-JOIN-1): "version 0.28 describes catalog
  version 22, …" (renamed); "the manual states "version 0.28" and every
  earlier edition …" (renamed, with the edition's sentence and date);
  "chapter 10 says what the forms now ask and show …"; "Reference B carries
  the refusals of the security reading of 10 November 2026 verbatim …";
  "Reference B and the edition's note carry what the readings of 12 November
  2026 changed …"; "the edition's note says what the security reading of 12
  November 2026 changed for a reader".
- `services/specplain2.personlimit.test.ts`, "THE WORDS FOLLOW THE TRUTH,
  behind the help …": its name and one assertion, the edition's figure.
- `packages/shared/src/foundersentence.test.ts`: its table of the words a
  run can carry gained six rows. No assertion changed.

No test was removed or skipped.

## The phases run on this branch, and what each printed

Each in the foreground, its output written to a file and read from there.

| Phase | Result |
| --- | --- |
| Install, with the lockfile frozen | "Done in 2.83s." |
| Lint, the whole repository | No output, exit 0. Run after each group |
| Type check: the shared package, the server, the web | No output, exit 0, each |
| The shared package's suites | 36 files, 672 tests, all passed |
| The web's suites | 53 files, 893 tests, all passed |
| The server's suites, 218 of its 228 files, in seven parts | 4,027 tests, all passed: 702, 582, 341, 847, 629, 446 and 480 |
| The three Bitcoin suites again, after the last change | 3 files, 148 tests, all passed |
| Build | "Done in 13.92s." |

**Not run: the ten suites that stand on built contracts**, because the
doorway refuses a builder the building of them, and each of these suites
builds them itself where they are missing: `routes/dashboard.test.ts`,
`services/ceilingsroad.test.ts`, `services/execution.test.ts`,
`services/gasroads.walk.test.ts`, `services/runroad.test.ts`,
`services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`,
`services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts` and
`services/specplain2.limits.test.ts`. **Several walk the road this
specification changes.** None of the tests written for this specification is
among them: every one of mine ran. Also not run: the contracts' own phase, and
the two scans of `ci.sh`, which are not among the commands the brief gives; a
search found no line added that the money scan reads.

**One collision of the answer stores.** `services/specplain2.personlimit.test.ts`
failed five tests in one part, each reading a charter back empty; run again
by itself it passed, 39 of 39. Neither the test nor the product was changed
for it.

## What the doorway refused

- A command of several joined into one, at the first look at the folder: "The
  owner's policy refuses this call and it did not run; change course rather
  than retrying it." (rule 199). Each was then asked by its own words.
- The reading of the server's first global setup file: "A path naming lse is
  never read or written from a session: no market, exchange or security of
  any kind is touched, and the host rule reaches none of them." (rule 144).
  It was not read by another road and not searched. What it does was not
  needed: the test database is named on the command, as the brief gives it.

## What waits on the owner

1. **The platform's own engine holds a copy of the lists and is not a
   look-up**, against his ruling of 13 November. It judges the signature
   after this judgment. That is the platform's to build, and this repository
   neither reads nor proves it.
2. **Whether an approver should be told at the approval that a destination no
   longer stands approved.** Nothing is judged at the approval.
3. **The run whose only approval is its author's own, under the pause**
   (decision 3): whether the judgment before signing should count it, as the
   creation does.
4. **Whether a payment refused by this judgment should be a kind the Actions
   page shows**, and whether a refused release should leave a row.
5. **Whether the security contact should be told**, as the manual says of
   every other refusal.
6. **The cost**: two requests of the platform for each payment. A read of one
   address, or the list's id kept by the estate, would halve it; the first is
   the platform's, the second is a thing kept.
7. **Bitcoin's count of approved payees** still reads the estate's rows (item
   6 of the first section).
8. **The ten suites and the contracts' phase** were not run here. The session
   runs the whole gate before the merge.
9. **The other builder's test** of a run entered before an address was removed
   still passing the estate's doors: this closes that, and the session turns
   that test at the joining.
