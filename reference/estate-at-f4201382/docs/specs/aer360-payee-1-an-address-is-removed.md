# Spec AER360-PAYEE-1 (AERAccounts, AER 360) — An approved address of a payee can be removed, by one person, at once

Branch `feat/aer360-payee-1-an-address-is-removed`, made at main `9b808956` (16 December 2026, pull request 175, the Spam list). One commit for each of the brief's four groups, then commits that change words of this record and of three suites' headings and nothing else, and one pull request, opened by the builder at the end and merged by nobody but the owner. Written 17 December 2026. This file records the rulings, what the repository held, the platform's contract as it was read and where, what is built group by group, where the code would not allow the brief as written, every decision taken without an answer, the tests, what ran and what did not, and what waits on the owner. The brief is the law and this file is the record of how it was carried out.

**Since then: the Fleet's security reading of pull request 178 is answered on the same branch.** The last section of this file, "Answered: the security reading of pull request 178", is its record, one part for each finding. Where that section says otherwise than what stands above it, that section is what stands.

**And since then: the gap this record holds first is closed by Spec AER360-LOOKUP-1, joined with this spec by Spec AER360-JOIN-1 (17 December 2026).** This file records, as the first place where the code would not allow the brief, in the first of what waits on the owner and under finding 1 of the security reading, that a run created while an address stood approved was judged again by no door of the estate after the address was removed, on any network but Bitcoin. That is so no longer. Spec AER360-LOOKUP-1 judges each payment again before anything is signed for it, and each held payment before it is released: the charter as it stands is read, the address is looked up at the access platform, and a removed address is never on the list to that look-up. So under a charter that pays only its list, and where no rule was authored, the payment of such a run to the removed address is not signed while the address stands removed; it ends failed in that spec's sentence and the rest of the run goes on. Under a charter that pays addresses that are not on its list, the look-up refuses nothing of it and the run may still be paid unless it is cancelled, which the removal's words now say too. The submit and the approval still read nothing of an address. What followed here, by Spec AER360-JOIN-1's part B: the case that held the gap in view (`routes/payeeremoval.test.ts`) is turned and asserts that the payment is not signed; the page's one sentence, the sentence that names the runs still waiting, chapter 6 of the Client Manual and the note of this spec's edition say what now happens and still name the runs; and the comment above `removeAddress` says which door judges such a run. Everything below this paragraph is the record as it was written, of the day before the two met; where it says such a run is not judged again, or is to be cancelled by hand, this paragraph is what stands. The account of the join is `docs/specs/aer360-join-1-the-wave-joined.md`.

## The rulings

The owner and a colleague, 10 December 2026, of the administrative acts an estate needs: "Remove address or addresses." The paper of that day, reading this repository: "No record of a removal was found." The owner, 16 December 2026, of the plan that names this spec: "That's a good plan. Let's do it."

His Standing Law: "The questionnaire asks. The client decides. The decisions become the policy. Enforce the policy." And: no figure is made a rule in code.

## Where the code would not allow the brief as written

Three places. The first is the one that matters to a client's money, and it waits on the owner.

### 1. A run created while the address stood approved is not judged again by the estate

**What the brief says.** "A payment to it, entered before or after, is judged at its next door exactly as the charter says of any address that is not on the list, the mirror having been refreshed as it is today." And of what stands today: "the mirror is refreshed from the platform before the payment's gate reads it (`refreshWhitelistMirror`)." And among the tests: a payment "entered before the removal and not yet signed" is "judged at [its] next door as the charter says of an address not on the list".

**What the code does, read at `9b808956`.**

- The charter's destination law (`services/destinationlaw.ts`, `destinationOutcome`) has one caller, `reviewSet` (`services/setgates.ts`), and `reviewSet` runs at a run's **review** (`POST /v1/sets/review`, and the review of an import) and at its **creation** (`createSet`, `services/payoutsets.ts`). Its one other caller is the acceptance rehearsal's own road. No door after a run's creation calls it.
- The doors after a run's creation do not read an address's standing again: `services/approvals.ts`, which submits and approves a run, reads nothing of a payee's address; `services/execution.ts` reads the standing of a payee's address at signing **for a Bitcoin payment only** (`driveBitcoinPayment`, through `bitcoinPaymentRecordRefusal`).
- `refreshWhitelistMirror` has one caller, `GET /v1/payees` (`routes/payees.ts`). No payment's gate calls it. (The comment at its head says it is "called before the payment gate reads whitelist status"; it is not.)

**So:** a payment to a removed address that is entered afresh is judged as the brief rules, at the review and at the creation, because both read the row and the removal writes the row. A run that was **created while the address stood approved** is not judged again by any door of the estate after the removal, on any network but Bitcoin. What stands between such a run and a signature is the access platform's own engine at signing, which reads the platform's own list, where the entry is by then deactivated; for an estate whose charter compiled no destination rule to the platform, nothing of the estate's stands in the way.

**What was asked.** The builder asked the owner, by the one question the brief allows: whether to (A) leave the payment road untouched, build the removal and the judgment of payments entered afresh, prove in a test what the estate does today with a run entered before the removal, and record the gap; or (B) add a re-judgment at the execute door, the last door before anything is signed, outside the fence as written.

**The answer was the foreman's decision, no document answering: (A).** The grounds given: the brief's fences (`services/approvals.ts` and `services/execution.ts` are not on its "You may modify" list) and its words "Build exactly what is written here ... and add nothing beside it"; the owner's ruling R98 of 30 November 2026 ("the most reasonable route that is already described in the script. It cannot depart from what's in the script"); Part 3 of The Owner's Rulings for the Foreman ("A builder changes nothing its brief does not name"); and that the brief's Group 4 already expects a section of this name.

**What was assumed.** That the owner would rather have the removal built whole and the gap said plainly than have a new enforcement site laid on the payment road by a builder outside its brief; and that a client is better served by a manual that says the gap than by one that is silent about it.

**What was done.**

- The payment road is untouched: nothing of `services/approvals.ts`, `services/execution.ts`, `services/setgates.ts`, `services/payoutsets.ts` or `services/destinationlaw.ts` is changed.
- A payment entered afresh is proven judged as the charter says, under each answer a charter can give, in the sentence the law gives today (`routes/payeeremoval.test.ts`, four cases).
- One case of the same suite holds the gap in view: a run is created under a charter that pays only its list, while the address stands approved; the address is removed; the same payment entered afresh is refused; the run entered before stands exactly as it was written; its submit door admits it; and the platform's list no longer holds the destination active. The case asserts what is, and it fails on the day a later door reads the standing again.
- **What that case cannot prove, and says so:** the gateway's double reads no list, so the engine's judgment at signing is not proven by any suite here, and the case signs nothing (the run is left waiting for the approval its charter asks).
- The Client Manual says it to a client: "A payment run that was already created while the address stood approved is not read again by AER 360 when the address is removed. Where such a run should not be paid, its author cancels it on the Runs page."

**What changes if the owner rules otherwise.** A re-judgment at a later door is a new enforcement site on the payment road: it decides at which door (submit, approve or execute), what becomes of a run already approved, and what a charter that pauses a new destination means for a run whose approvals were counted before the address was removed. The owner's rulings point toward it: **R21** ("the lists a payment is judged by are looked up at that payment", of which he said it is "an architectural one ... no brief for it is written yet") and **R105** ("check again when it is applied", chosen for the Agent Corner). It may want a brief of its own. On the day it is built, the case named above is the one to turn: it then asserts the refusal, in the law's own sentence, where today it asserts the admission.

### 2. The brief says the charter was never asked; the catalogue asks how many must agree to change the approved lists

**What the brief says.** "ONE PERSON'S ACT IS ENOUGH, and that is the platform's own law for this act ... The charter was never asked how many must agree to close a destination, and nothing is invented in its place."

**What the code holds.** The Policy Interview asks C12: "If these rules themselves ever need to change — limits raised, a person removed, the list edited — how many of these people must agree to the change?", and, where the client says some kinds of change need more agreement than others, C12D: "How many must agree to change the approved lists?" (`services/questioncatalog.ts`). C12D compiles to "a mutation-governance policy scoped [whitelist_add, whitelist_remove, whitelist_modify] at this count" (`MUTATION_FAMILIES`, `services/onboardingcompiler.ts`), which the write ships to the access platform. So a charter does carry a count for changes of the approved lists, and its scope names `whitelist_remove`.

**How it was resolved, by the Standing Law and the brief, and not asked.** One person, as the brief rules, and for these reasons:

- The brief rules it in terms and fences out "any number of people beyond one for this act, and any question of the catalogue".
- The estate enforces no rule of its own here and overrides none. The removal is carried out by the platform's own road, and the count the charter compiled is the platform's to apply: the estate ships that record to the platform and has never counted it itself. The platform's road for this act is, in its own words as the brief quotes them, "DELIBERATELY UNGATED".
- **If the platform in service did ask for agreement on this road**, it would answer with its own refusal, and the estate would say so as a refusal, in the platform's words, with the address still approved (`ADDRESS_REMOVAL_REFUSED`). Nothing would be removed on one person's word against the platform's.

**What waits on the owner** is under that heading below: whether "change the approved lists" was meant to cover closing an address.

### 3. The double's addition, beyond the one route the brief names

**What the brief says.** "`test/aapDouble.ts` for the one route." And among the tests: "Proposing the removed address again starts the charter's approvals from the beginning."

**What the code did.** The double answered an addition of any address it already held, in whatever word, with the record unchanged. So an address deactivated on the double could never be proposed again there, and the brief's test could not be walked.

**What was done, the smallest thing that keeps the ruling.** One condition of the double's addition: an entry that is `deactivated` is not the addition's answer, so the addition runs whole and makes a new `pending` entry beside the old one. That is the platform's contract as the brief quotes it: "'Deactivate-then-re-add cannot launder a new destination past the threshold': adding again makes a NEW entry that is pending until the wallet's threshold approves it." An entry in any other word is answered as before, and a test holds that.

## The platform's contract, as it was read and where

**The platform's source was not read.** The brief names its copy on the builder's machine. The builder's first step toward it, listing the folder above the repository, was refused by the doorway (rule 44 of its policy: a path outside the builder's own folder "is never read or written from a session: wallets, secrets, the password manager, the engine's own files and other folders are never touched"), and no other way was looked for. So the double is held to the contract **as the brief quotes it**, sentence by sentence, and nothing here is claimed line by line against the source:

| The brief's quotation of the platform | How the double and the client hold it |
| --- | --- |
| Served at `POST /v1/whitelists-v2/{id}/entries/{entryId}/deactivate`; the estate's own list of the platform's routes names that route (`test/aapRoutes.ts`) | One route of the double; one method of the client, `deactivateWhitelistEntry`; the suite that holds every path the client speaks against the platform's router passes with it |
| "DELIBERATELY UNGATED ... it can only ever narrow what a wallet may pay" | No roster is read, no ceremony is opened and none is consulted, where the same wallet's roster asks two of two to open a destination |
| "it deactivates ONE ACTIVE entry by its id" | The entry becomes `deactivated` and inactive; no other entry is touched; it is kept, not deleted |
| "an entry that is not there, or is not active, is answered not found" | `404 whitelist entry not found` for an entry that is not there, that is another account's or another whitelist's, and for one that is pending, rejected or deactivated already |
| "It answers the whole whitelist record, as the approve route does" | The answer is the record; the client finds its entry in it by the function the approve road uses, and answers nothing where the record does not carry it |
| "adding again makes a NEW entry that is pending until the wallet's threshold approves it" | See 3 above |

Two things the double answers that the quotation does not settle, each taken from what the double already does on the roads beside it: the words of the not-found (`whitelist entry not found`, the approve road's own), and that a whitelist that is not the account's is `404 whitelist not found`. A suite may plant three things on the one road, once each (`failOnce('whitelistDeactivate', …)`): the platform's own status and words; a status of 0, where nothing answers on that road alone; and a status of 200, an answer that carries the record and does not show the deactivation.

## What the repository held

Read at `9b808956`, each verified before it was relied on.

- **Nothing removed an approved address.** `proposeAddress`, `approveAddress` and `rejectAddress` (`services/payees.ts`) were the three roads; none closed an address that stood `whitelisted`.
- **The mirror read `deactivated` as `proposed`** (`mirrorStatus`), and the four standings were `proposed`, `pending_promotion`, `whitelisted`, `rejected` (`WhitelistStatus`, `packages/shared/src/wire.ts`).
- **The client had no method for the platform's deactivate route and the double did not serve it**; the route stood in the estate's list of the platform's routes.
- **A rejected address is proposed again by the promote road and by nothing on the page.** `proposeAddress` asks nothing of the row's standing; the Payees page offers a rejected row no control. Adding the same address to the same payee again is answered with nothing written (the row is unique by payee, network and address).
- **The payment road reads the standing at the review and at the creation**, as 1 above says.
- **The Payees page was told nobody's standing.** It offered "Approve" and "Reject" to everybody and left the judgment to the server.
- **The newest migration was `0058_incoming_transfers_are_read_newest_first.sql`.**

## What is built

### Group 1. The platform's road, in the client and in the double (commit `102ff56`)

- `AapClient.deactivateWhitelistEntry(cred, whitelistId, entryId, actor)` (`services/aapclient.ts`), beside the reject method: one `POST`, the acting credential named to the platform, and the entry found in the record by `whitelistEntryFromApproval`. It reads for no ceremony, because the road asks none; anything that is not the record is thrown as it came.
- The double's route, and the one condition of its addition, as the table above says.

### Group 2. The removal (commit `54d6cfa`)

**The road.** `POST /v1/payees/addresses/:addressId/remove` (`routes/payees.ts`), in this order: the guard (`requireCaller`, the author's or the approver's standing, a write); the id; the address looked up inside the estate (`assertAddressInWorkspace`, the register's own refusal for one it does not hold); then `removeAddress` (`services/payees.ts`).

**`removeAddress`, in this order.**

1. The address inside this estate, or `ADDRESS_NOT_WHITELISTED`, "no such address".
2. Already removed: answered as it stands. No call to the platform, nothing written.
3. Not approved: `ADDRESS_NOT_REMOVABLE`, one sentence for each standing. No call to the platform.
4. Approved and naming no entry of the platform's: `ADDRESS_NOT_REMOVABLE`, in a sentence of its own. No road of the estate's writes such a row.
5. The platform is asked: its payee whitelist is found, and the entry is deactivated. Where the platform did not carry it out, the catch classifies (below), one row is written on the trail, and the refusal is thrown. The row keeps its standing.
6. The answer is read by the mirror's own reader. Only an entry the platform holds `deactivated` reads `removed`. An answer that does not carry the entry, or carries it otherwise, is not acted on.
7. In one transaction: the row is written `removed`, with `removed_at` and `removed_by_credential_id`, its time of approval cleared as the mirror clears it; and one row is written on the trail.

**The catch, by what happened.**

| What happened | Code and status | The sentence |
| --- | --- | --- |
| The platform refused (a 4xx that is not 400 or 422) | `ADDRESS_REMOVAL_REFUSED`, 502 | "The access platform refused to remove this address from the approved list (HTTP 403): “…”. Nothing was changed: the address still stands on the approved list. The same press will be refused again until what the access platform names has changed." |
| The platform could not be reached | `AAP_UNREACHABLE`, 503 | "The access platform could not be reached, so this address was not removed. Nothing was changed: the address still stands on the approved list." |
| A question of ours it found malformed (400, 422) | `PLATFORM_REFUSED`, 502 | The house's own sentence for it, then "The address still stands on the approved list." |
| An answer that came with an error (5xx) | `PLATFORM_REFUSED`, 502 | The house's own sentence for it, then the same |
| It answered, and its record does not hold the entry as deactivated | `PLATFORM_REFUSED`, 502 | "The access platform answered the removal, and the record it answered with does not hold this address as deactivated, so this estate will not act on the answer. Nothing was changed: the address keeps its standing and still stands on the approved list." |

Anything that is not the platform answering is rethrown and never dressed as one of these.

**The standing.** `removed` is the fifth member of `WhitelistStatus`, and `WHITELIST_STATUSES` is the list a suite holds the vocabulary against. Where a standing is read:

- `mirrorStatus`: `deactivated` reads `removed`. Every other word reads as it did, the inactive entry with an approval on record among them (`proposed`).
- `refreshWhitelistMirror`: where it moves a row, it clears the two columns.
- `listPayees`: a removed row carries `removed: { at, by }`, each null where the row holds neither; every other row carries null. The name is read from the sign-in by the reading the Actions page uses (`trailPeopleOf`), and only where a removed row holds a credential.
- `services/completedrequests.ts`: see the decisions below.
- `services/setgates.ts` (untouched): a standing that is neither `whitelisted` nor `pending_promotion` is `registered_unlisted`, which is what a removed address is.
- `services/incomingtransfers.ts` (untouched, and fenced): see what waits on the owner.
- `apps/web/src/lib/format.ts` and the two pages: group 3.

**The migration.** `0060_an_address_is_removed.sql`: `removed_at` and `removed_by_credential_id` on `payee_addresses`, with their comments. No row is changed and no constraint is added; `whitelist_status` is text held by no constraint. Its journal entry is the next after 0059's. Nothing else depends on its number. (Built as `0059_an_address_is_removed.sql`, the next after 0058's, before main held a migration of that number. Joined with main by Spec AER360-JOIN-1, where 0059 is the external wallets', it is 0060, with not one word of its statements changed; no database of a deployment ran it under either number.)

**The trail.** One kind, `payee.address.removal`, in `AUDIT_ACTIONS` and in `ACTION_WORDS` (group `payees`, subject `payee_address`). One row for each press that asked the platform anything. Its `detail`: `said`, which begins with the outcome's word; `outcome`; `payee`, `payeeId`, `chain`, `address`; `standing`, how the row stands after the press; `platformEntryId`; and, where the platform answered, its status and its words. The Actions page shows four of them: "What became of it", "Payee", "Network", "Address".

**The words.** `packages/shared/src/payeeremoval.ts` holds every word of the act a person reads, and the two codes are in `packages/shared/src/refusals.ts` with their default sentences and in `http.ts` with their statuses.

### Group 3. The page (commit `f94d5c5`)

- `PayeeRegistry` takes the person's standings (`roles`), which `App.tsx` gives it as it gives them to the other pages that offer an act by standing. Told none, it offers the act to nobody.
- An address that stands `whitelisted` carries "Remove this address" for an author or an approver, with the one sentence beside it. On no other standing, and for nobody else.
- The press puts the question where the button stood, with "Remove" and "Keep". The question names the payee, the network by its name on the estate's own list, and the address whole. Focus goes to "Keep"; "Keep" sends nothing and returns focus to the button. "Remove" closes the question and sends one request, by the page's own press (`act`), so the server's sentence is said on the row and a refusal where the page says every refusal.
- A removed row: the pill says "Removed", with the weight of a standing withdrawn; beneath it, who removed it and when, or "Removed at the access platform. This estate holds no record of who removed it or when."; no time of approval; the badge that says "Approved payee" of an approved address says "One-off"; and "Send for approval", with "To pay it again it must be proposed and approved again." beside it.
- Where a payment is entered (`PaymentEntry.tsx`, untouched), an address is offered with its standing in words, so a removed one reads "removed" and never "approved". A test holds that.

### Group 4. The record and the manual (this commit)

- This file, and the entry at the head of `CHANGELOG.md`.
- **The Client Manual, edition 0.29**, of 17 December 2026, by the repository's own rule for its edition (`MANUAL_VERSION`, `library/corpus.ts`): chapter 6 says under Payees what the page says, and the gap of 1 above; Reference B gains `ADDRESS_NOT_REMOVABLE` and `ADDRESS_REMOVAL_REFUSED` under Address, each with the default sentence word for word; chapter 18 carries the edition and its note above the note of 0.28. The questions did not move: it describes catalog version 22 exactly as edition 0.28 does. (Built as edition 0.28, above the note of 0.27. Edition 0.28 is Spec AER360-EXT-1's, which reached main first; joined with main by Spec AER360-JOIN-1, this one is the edition after it, 0.29, and wherever this record names its own edition it now says 0.29.)

## Decisions taken without an answer

Each is the most reasonable route inside the brief, said here so that it can be overruled in a word.

1. **One kind on the trail for every outcome**, named for the act and not for its success (`payee.address.removal`), because the brief asks for one kind and for a row where the platform refused or could not be reached. Its label and sentence therefore say what a person asked ("Removal of an address asked"), and the first field says what became of it. Its place in a request is `ended`, so that an address's request on the Actions page ends at the removal and not at the promotion before it; where the removal was refused the request's line says that a removal was asked, and its first field says it was refused.
2. **"The row begins with the outcome" is held by `said`**, whose text opens with the outcome's word, as the house's own row of a refused run does. The column is `jsonb`, which keeps no order of its keys, so no order of fields can be the meaning.
3. **A row is written for every press that asked the platform anything**, not only where it refused or could not be reached: malformed, failed and answered-and-not-acted-on too. None is written for a press refused before the platform was asked, nor for one answered as it stands.
4. **Two new codes, and the house's own for the rest.** `ADDRESS_NOT_REMOVABLE` (409, a state of the estate's own record; named as `INVITE_NOT_REVOCABLE` is) carries the sentence of each standing; `ADDRESS_REMOVAL_REFUSED` (502, as `ROSTER_SEAT_NOT_REBOUND` is) is the platform's refusal. A platform not reached is `AAP_UNREACHABLE` with a sentence of this act's own, since its default speaks of permissions and limits. The other three are `PLATFORM_REFUSED`, whose sentences already tell them apart.
5. **An answer whose record does not carry the entry at all, and one that carries it in another standing, are one refusal**, since both are "its record does not hold the entry as deactivated". A word the mirror cannot read at all is the mirror's own refusal (`PLATFORM_WORD_UNKNOWN`), as it is on every road.
6. **The time of approval is cleared on a removal**, as the mirror clears it for every standing but approved.
7. **The mirror clears the two columns where it moves a row.** It is two fields in the mirror's write, beyond "the mirror's one word", and it is what keeps the brief's ruling that a row the platform holds deactivated and nobody here pressed for stands removed with no name and no date: without it, an address removed here, approved again and then closed at the platform would show the first removal's name and date. A test walks exactly that.
8. **No read of the platform before the removal.** The brief rules that an address already removed is answered with no call to the platform, so the road reads the estate's row and asks the platform only to deactivate. Where the platform closed the entry by another road and the register has not been read since, the platform answers not found; that is told as its refusal, in its words, and the register's next read follows the platform. A test walks it.
9. **The Completed list keeps a promoted address that was since removed.** Its read chose its rows by the standing, so a removal would have taken a completed approval out of the list. It is still listed as "Promoted to the approved list", at the time of the promotion the trail keeps, and says under what has become of it since: "It has since been removed from the approved list." and who and when. Where the trail keeps no act of the promotion, the record holds no time for the ending and the request is not listed, by that read's own rule.
10. **"Send for approval" is offered on a removed row.** The brief says adding it again is proposing it again "by the road an address is proposed today", and that a removed address is held to the road a rejected one is proposed by. That road is the promote road, and the page's control for it is "Send for approval". A rejected row is offered nothing on the page today, and that is left as it is. Without the control a person told "to pay it again it must be proposed and approved again" would have nowhere to do it.
11. **The page's way of confirming is the agents pages' way**: one question, asked once, in place, with two answers, never the browser's own dialog. The Payees page had no confirming of its own.
12. **The one sentence beside the control is on the page and not behind the help**, named in the register of what stands on a page as an instruction, as the Spam list's two sentences of the same kind are; the question is named as a warning, as the agents' is.
13. **The page's prop is optional and defaults to no standing**, so the act is offered to nobody where the page is told nothing, and no existing suite of the page had to change.
14. **A refusal before the platform is asked names the standing in its detail**, with the payee, the network and the address, all of them the estate's own.
15. **The manual says the gap of 1 above to a client**, in two sentences, with what to do about it. A manual silent about it would let a client believe a removal stops a run already waiting.
16. **`yarn lint` was refused by the doorway at the end** and was not run another way; see what ran.

## The tests

**The new tests were not run at `9b808956`; what follows of that commit is said by reading, not by a run.** The road, the client's method, the double's route, the standing, the two codes, the kind of the trail and the page's control did not exist there, so every case that presses, calls or reads one of them fails at that commit. A few cases assert an absence and hold there too, as they should: that a viewer, a lending wallet's client and a person of no standing are offered nothing on the page, and that an addition of an address whose entry is not deactivated is answered as before.

- `apps/server/src/test/aapDouble.deactivate.test.ts`, 9: ungated, of one active entry, the whole record; the client's method; an answer without the entry is an absence; not found for an entry not active, not there, or another account's; no credential; re-adding makes a new pending entry collected from nought; an entry in any other word is answered as before; what a suite may plant.
- `apps/server/src/routes/payeeremoval.test.ts`, 21: the removal and the press again; an approver's press alone; the Actions page and the Completed list; who may; another estate's address; one sentence for each standing; the platform's refusal; the platform's own not-found; not reached; malformed and failed; an answer not acted on; another address and another payee untouched; a payment entered afresh under each of the four charters; the run created before the removal; an approval asked of a removed address; proposing it again; governed additions; and a name and a date never describe a standing they did not make.
- `packages/shared/src/payeeremoval.test.ts`, 9: the five standings, the page's words, the refusals' sentences, the trail's words, and that every sentence of it reads plainly, cites no ruling and says no old word.
- `apps/web/src/screens/payeeremoval.test.tsx`, 13: offered by role on an approved address alone; the confirming; the removed standing shown; a refusal said; nothing that leaves AER 360.
- One test added to each of `services/mirrorstatus.test.ts`, `apps/web/src/lib/format.test.ts` and `library/manual.test.ts`.

**Two of them assert what is, and not what a ruling asks**, each named as such where it stands: the run created before the removal (1 above), and the mirror on an estate whose additions are themselves governed (what waits on the owner, below).

**Every existing test that was changed, and why.**

| The test | What changed, and why |
| --- | --- |
| `services/mirrorstatus.test.ts`, "deactivated is proposed: not payable, and not pretended to be" | Renamed, and asserts `removed`: the mirror's one word |
| `routes/payees.test.ts`, "follows the platform when an entry is deactivated there" | Asserts `removed`, and that the row holds no name and no date: the mirror's one word |
| `routes/whitelistedreadswhitelisted.test.ts`, "pending reads pending_promotion, rejected reads rejected, deactivated reads proposed" | Renamed, and asserts `removed` with no name and no date: the mirror's one word |
| `apps/web/src/screens/valuelock.test.tsx`, the fixture `OLD_PAYEE` | Gains `removed: null`: the register's answer has the field |
| `apps/web/src/lib/format.test.ts`, "gives every status a word, not only a colour" | Reads the five standings from the one list beside the statuses it named: the standings' list |
| `apps/web/src/test/onthepage.register.ts` | Five entries for the Payees page's five new sentences |
| `library/manual.test.ts`, seven tests | The edition is 29 and "0.29", and the last chapter's test holds the note of 0.29: the manual's edition (28, "0.28" and the note of 0.28 as built; 29 since the join with main by Spec AER360-JOIN-1) |
| `services/specplain2.personlimit.test.ts`, one assertion and its test's name | The edition is "0.29": the manual's edition ("0.28" as built; "0.29" since the join) |

## What ran, and what each printed

On this head, each in the foreground with its output in a file, by the commands the brief names.

- `yarn install --frozen-lockfile`: "Done in 3.64s."
- **The lint.** `node_modules/.bin/eslint . --ext .ts,.tsx`, at the end of group 3: "5 problems (0 errors, 5 warnings)", the five that main has, none on a line this work wrote. **At the end of group 4 `yarn lint` was refused by the doorway** ("rule 199 of policy q1-8c23b8e86282 ... The owner's policy refuses this call and it did not run") and the lint was not run another way. So four files changed after the last lint that ran and were not linted: `library/corpus.ts`, `library/manual.test.ts`, `services/specplain2.personlimit.test.ts` and `routes/payeeremoval.test.ts` (one test added).
- **The type checks**, `node_modules/.bin/tsc --noEmit -p` with each of the four workspaces' `tsconfig.json`: each printed nothing and ended 0.
- **The suites**, `node_modules/.bin/vitest run --root`:
  - `packages/shared`: 37 files, 674 tests, passed.
  - `packages/solana`: 4 files, 39 tests, passed.
  - `apps/web`: 53 files, 888 tests, passed.
  - `apps/server`, with `TEST_DATABASE_NAME=aeraccounts_test_payee1b` (`payee1a` before the migration): 212 files in six parts, 3,959 tests. 211 files passed in their part. **One failed once**: `routes/actions.test.ts`, "says by whom, on what and when, and who signed, from the record", which read the two signers in the other order. Run again by itself it passed, 8 of 8. It is not one of the collisions the brief names: that test writes two acts of one run back to back, the trail's time is kept to the millisecond, and the read orders two acts of one millisecond by their ids, which are random. Neither the test nor the product was changed for it. No suite failed for the collision of the interview stores.
- `yarn build`: "Done in 12.16s."

**What did not run.** The doorway refuses a builder `forge build`, so the ten suites of the server that stand on built contracts were not started: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts` and `services/specplain2.limits.test.ts`. Nor did the gate's contracts phase, its secret scan or its money-path scan. `./ci.sh` as one command was not run. The session runs the whole gate before the merge.

## What waits on the owner

1. **Whether a run created before a removal should be judged again at a later door.** 1 of "Where the code would not allow the brief as written", with R21 and R105.
2. **Whether closing a destination should ever take more than one person.** The brief names it a question for the charter that is not asked today. The catalogue's C12 and C12D do ask how many must agree "to change the approved lists", and compile to a record whose scope names `whitelist_remove` (2 above). If those words were meant to cover closing an address, the cure is at the platform's road or in the question's words, and never a count in the estate's code.
3. **The mirror, on an estate whose additions are themselves governed.** Where a charter's governance names `whitelist_add` (an estate written before spec 79's cure), a removed address that is proposed again is a change to be agreed, and the platform holds no entry for it until it is. The mirror finds an address by its network and address, and the platform still holds the old, deactivated entry, so a read of the register between the proposal and its agreement moves the row back to removed, and the press that would agree is then asked of the old entry and refused. Sending it for approval again finds the same change waiting with what it had gathered. The mirror did the same before this spec to any address with an older entry; the road is this spec's, the mirror's reading is not, and the brief gives the mirror one word. A test holds it in view.
4. **A rejected row is offered nothing on the Payees page**, and a removed row is offered "Send for approval" (decision 10). Whether a rejected address should be offered the same is not this spec's.
5. **A sender is still held against a removed address on the Incoming transfers page.** That page holds a sender against every address of a payee that was not rejected, and marks one shown alike as a possible imitation. A removed address is among them, as an address the platform had deactivated was before. The incoming transfers are fenced.
6. **The platform's source.** The double is held to the brief's quotations (the contract, above). A reading of the source against the double waits on a session that may read it.
7. **Two acts of one millisecond on the Actions page** are ordered by their ids (what ran, above). It is main's, and is said because it was seen.
8. **The comment at the head of `refreshWhitelistMirror`** says the mirror is refreshed before the payment gate reads it. It is not (1 above). The comment is main's and was left as it stands.

## Answered: the security reading of pull request 178

**The Fleet's security reading of pull request 178 at `cf633f56e9112abc956876acae224680441ca837` found six things: one medium, three low and two informational.** Each is answered on the same branch and the same pull request: by a fix with its test, in one commit that names the finding's number, or by the reason it is not a fault. Nothing rebased, nothing forced, no second pull request. Written by Reader's repair 203, a builder the Fleet started to answer that reading. The reading is the material and the owner's correction is the brief; this section is the record of how it was carried out, one part for each finding, each written in the commit that answers it. **Where a part of this section says otherwise than the record above it, this section is what stands.**

The reading says it could open none of the changed files and read the diff alone. Each file it names was read whole in this repair before anything in it was relied on.

Every run of the server's suites was made with `TEST_DATABASE_NAME`, on a test database of this repair's own (`aeraccounts_test_repair203`), and none with an address on a command.

### Finding 1 (medium): a run created while the address stood approved is still admitted after the removal, and the code and the page said otherwise

**Read in `services/payees.ts`, `packages/shared/src/payeeremoval.ts`, `services/setgates.ts`, `services/approvals.ts` and `services/execution.ts`, and it was as the reading says.** The comment above `removeAddress` said that a payment to a removed address, "entered before or after, meets that law at its next door". It does not: the destination law runs at a run's review and at its creation and at no later door, as 1 of "Where the code would not allow the brief as written" already recorded. The page's one sentence and its question said "payments already made are untouched" and nothing of a run created and not yet paid; only the manual said it.

**What is fixed: every word a person and a maintainer reads is now true, and the person is told which runs.**

- **The comment** above `removeAddress` says which doors read the standing (the review and the creation), that a run created while the address stood approved is not judged again by any door of the estate's but a Bitcoin payment's own read at signing, and that the removal cancels no run.
- **The removal's answer names the runs still waiting to the address** (`runsWaitingTo`, `services/payees.ts`): the runs of this estate that stand `draft`, `pending_approval`, `approved` or `executing` with a payment to that address's row that is `queued`, `building`, `signing` or `held`, oldest first. Those are the payment states a cancelled run's payments are taken from (`cancelSet`), so what is named is what a cancel would stop. The answer carries them as `runsWaiting` (id, reference, status), and its sentence names each by its reference and how it stands: "2 payment runs to it are already created and not yet paid: “RENT-DECEMBER” (waiting for approval) and “RENT-JANUARY” (a draft). Removing the address did not cancel them; cancel on the Runs page any that should not be paid." Where none waits the sentence is what it was. A press on an address that already stands removed names the runs that still wait. The trail's row of a removal keeps their references (`runsWaiting`).
- **The register carries them on an approved row** (`PayeeAddressView.runsWaiting`, one read for the register), so **the page's question names them before the press**; where the register gave none it says "When this page was read, no payment run to it was waiting to be paid."
- **The page's one sentence** says it: "The address leaves the approved list at once; payments already made are untouched; a payment run already created to it and not yet paid is not cancelled by this, and is cancelled on the Runs page where it should not be paid; to pay it again it must be proposed and approved again."
- **A run being paid now is said to be past cancelling** ("being paid now, so it can no longer be cancelled"), which is what the cancel road answers of it, so nobody is sent to press what will be refused.
- **The Client Manual**, still edition 0.29 (0.28 as built; see group 4 above), which is this pull request's own and has reached nobody: chapter 6 carries the page's one sentence word for word, as its test holds it, and says that the page names the runs; the note of 0.29 in chapter 18 says the same.

**What is not fixed, and why: the admission itself.** A run created before the removal is still admitted by the submit door afterwards, and the case that holds that in view (`routes/payeeremoval.test.ts`, "a run created while the address stood approved, and not yet signed: what the estate does today") still asserts the admission. Closing it is a new enforcement site on the payment road, at a door the owner has to choose, with what becomes of a run already approved; the reading itself names it "the owner's ruling", it is the first of "What waits on the owner" above, and the correction that started this repair rules that nothing is changed which the reading does not name. No door of `services/approvals.ts`, `services/execution.ts`, `services/setgates.ts`, `services/payoutsets.ts` or `services/destinationlaw.ts` is touched. On the day a later door judges such a run again, that case is the one to turn, and it now also asserts that the removal's answer named the run.

**One thing said because it was seen.** The manual's sentence "A payment run that was already created while the address stood approved is not read again by AER 360 when the address is removed" is true of every network but Bitcoin, where the signing reads the address's standing; the record says so at 1 above and the manual does not. The words added here say only that the removal cancels no run, which is true on every network.

**The tests.** Red before the fix, by a run: the two cases of the new block of `routes/payeeremoval.test.ts`, "the runs still waiting to the address are named: in the register, before the press, and in the removal’s answer", failed with "expected undefined to deeply equal" on the register's row and on the answer. After it they pass. One case added to `packages/shared/src/payeeremoval.test.ts` (the runs' words) and one to `apps/web/src/screens/payeeremoval.test.tsx` (the question names the runs, and the answer names them again); neither could be red by a run before the fix otherwise than by the words not existing. **Existing tests changed, and why:** the literal of the page's one sentence in the shared suite and in the page's suite, and the literal of the question in the shared suite, for the new words; the question's argument in three calls, which now carries the runs; two assertions of `routes/payeeremoval.test.ts` that held the whole answer of a press on a removed address, which now carries `runsWaiting: []`; the case that holds the gap in view, which gains two assertions and loses none; two fixtures of the page's suites (`anAddress`, and `OLD_PAYEE` in `valuelock.test.tsx`), which gain the register's new field; and the manual's test of chapter 6 and of the note of 0.29 (0.28 as built), which gain the new sentences.

### Finding 3 (low): the refusals said "Nothing was changed: the address still stands on the approved list" where the estate did not know that, and in one case where it was false

*(Written after finding 4's part, below, on which it stands: the asking that finding 4 writes is what this fix names a removal by.)*

**Read in `services/payees.ts` and `packages/shared/src/payeeremoval.ts`, and it was as the reading says.** Every failure of the deactivation was classified by `removalNotCarriedOut` and told that the address still stood on the approved list; an answer whose record did not carry the entry was told the same; in each the row stayed `whitelisted`, the trail recorded `standing: 'whitelisted'`, and the estate's own destination gate went on reading the address as approved until somebody opened `GET /v1/payees`. Of a not-found for an entry the platform had deactivated already, which the pull request's own test walked, the sentence was false. The double plants a status of 0 by dropping the answer after the request arrived, so a lost answer is a 0 as well.

**The fix is the reading's first road: the estate reads the platform's list before it answers, and writes and says what the platform holds.** Four answers of the platform do not say whether it carried the removal out (`ADDRESS_REMOVAL_UNSETTLED_ANSWERS`): no answer reached the estate; a not-found; an error; and a record that does not carry the entry. After any of them `removeAddress` reads the entry from the platform's list, by the read the mirror makes and with the mirror's own reader (`platformHoldsEntry`), and then one of three things (`removalAfterUnsettledAnswer`):

| What the list holds | What the estate writes | What the person is told |
| --- | --- | --- |
| The entry deactivated | The row `removed`, at once, with its row of the trail, in one transaction. Under the name of the oldest asking no answer settles, which is finding 4's one rule: this press's own where its answer was lost; nobody's where the platform's word is that this press did not do it (a not-found) and nobody else here had asked. | 200, as the address stands. After a lost answer: "No answer of the access platform’s to this press reached this estate. Its list was read again and holds the address as removed, so it stands removed, under the name of this press. …". After a not-found: "The access platform answered that it holds no active entry for this address (HTTP 404): “…”. Its list was read again and holds the address as removed already, so this estate’s record now says so. This press removed nothing. …". Each names the runs still waiting, as every answer of a removal does. |
| The entry active | Nothing of the row. One row of the trail: the outcome, `platformEntry: 'untouched'`, `platformHolds: 'active'`. | The refusal, saying that it was read: "… Its list was read again and still holds the address as approved, so the address stands approved and nothing was changed. Press Remove this address again." After a not-found the road is "Open the Payees page, which reads the platform’s list, before pressing again", since the same press would meet the same answer. After an error it is the house's own sentence, as before, which the read has now borne out. |
| Neither could be read (the list did not answer, does not carry the entry, or carries it in another word) | Nothing of the row. One row of the trail: `platformHolds: 'unread'`, and `platformEntry: 'unknown'` (`untouched` after a not-found). The asking stays unanswered, and the register's next read settles it. | The reading's second road: "… Its list could not be read afterwards, so this estate cannot say whether the address was removed there. This estate’s record was not changed and still shows the address as approved. Open the Payees page, which reads the platform’s list, to see how it stands." Nothing of the platform's state is asserted. |

The codes and statuses are what they were for each answer: `AAP_UNREACHABLE` (503) where nothing answered, `ADDRESS_REMOVAL_REFUSED` (502) for a not-found, `PLATFORM_REFUSED` (502) for an error and for a record without the entry. **No sentence of these four says "the same press will be refused again"**, which sent a person nowhere.

**What else of the words changed, each because it asserted what the estate did not know.**

- `ADDRESS_REMOVAL_PLATFORM_UNREACHABLE` is now said of one thing only, which is known: the platform could not be reached **before anything was asked of the address**. `removeAddress` finds the platform's list first and writes its asking after; where the list cannot be found, the deactivation was never asked for. "The access platform could not be reached, so it was not asked to remove this address. Nothing was changed by this press." No asking is written for such a press, and its one row of the trail says `platformEntry: 'untouched'`.
- `ADDRESS_REMOVAL_ANSWER_NOT_ACTED_ON`, said of an answer that carries the entry otherwise than as deactivated, ends "This estate’s record was not changed: it still shows the address as approved." where it ended "… and still stands on the approved list".
- `REMOVE_AN_ADDRESS.noAnswer`, which no page says today, ended "Nothing was changed." of a press that was answered by nothing. It says that the page does not know.
- `addressRemovalRefusedSentence` is **not** changed. It is said now only of a refusal that is no not-found (a 401, a 403, a 409), which is the platform's own word that it did not act.
- The Client Manual, still edition 0.29 (0.28 as built): Reference B, under Address, no longer says of a platform that could not be reached "that nothing was changed; … and the address still stands on the approved list". It says that AER 360 reads the platform's list before it answers, and what the screen says in each of the three cases.

**Decision 8 of this record ("No read of the platform before the removal") stands as it was written**: nothing is read before the platform is asked, and an address that already stands removed is still answered with no call. What changed is what follows an answer that does not say what the platform did.

**One answer beyond the reading's three, and why it is here.** The reading names a not-found, a lost answer and an answer without the entry. An answer with an error (a 5xx) is read the same way: it is classified by the same function the reading names, it was told by the same words ("The address still stands on the approved list"), and a platform that fails after it has deactivated the entry answers exactly so. Where the list is then read as active, the person reads the sentence they read before.

**What this does not do.** A refusal that is no not-found, and a question the platform found malformed, are not followed by a read: they are the platform's own word that it did not act. The estate reads the list once, after the answer; where that read fails, it is the register's read that settles the asking.

**The tests.** Red before the fix, by a run, eight cases of `routes/payeeremoval.test.ts`: the five of the new block "an answer that does not say whether the removal was carried out: the platform’s list is read before the estate answers (security reading, finding 3)"; one added to finding 4's block, where the answer is lost and the list cannot be read either, and the register's read then completes the removal under the presser's name; and the two existing cases below, as rewritten. After the fix all pass. Where the double cannot plant an answer lost after the platform acted, the suite lets the platform's own client carry the deactivation out against the double and then answer as a dropped connection, an error or a record without the entry would; **nothing of the double is changed**. One case added to `packages/shared/src/payeeremoval.test.ts`. **Existing tests changed, and why**, each with a note where it stands:

| The test | What changed |
| --- | --- |
| `routes/payeeremoval.test.ts`, "the platform’s own not-found, for an entry it no longer holds active, is carried as its refusal in its words" | Renamed and rewritten. It asserted the false sentence the reading names, and the row left `whitelisted`. It asserts now that the press is answered 200 as the address stands, the row removed at once with no name, the estate's gate refusing a payment to it, and the trail's row. |
| `routes/payeeremoval.test.ts`, "the platform cannot be reached: said as that, and that nothing was changed; …" | Renamed. The double drops that answer before it acts, so the list is read as active; the sentence asserted is the one that says it was read. |
| `routes/payeeremoval.test.ts`, "the platform answers, and its record does not hold the entry as deactivated: …" | The literal of the sentence's last clause. |
| `packages/shared/src/payeeremoval.test.ts`, "a refusal is never told as an outage, …" | It held five sentences to the words "still stands on the approved list"; it holds the three that are said on the platform's own word or after a read, and holds the other two to what they now say. |
| `library/manual.test.ts`, the test of chapter 6 and Reference B | Gains the sentences Reference B now carries, and that the old clause is gone. |

### Finding 4 (low): a removal the platform carried out could leave no row on the trail and no name on the address

**Read in `services/payees.ts`, and it was as the reading says.** `removeAddress` asked the platform first and wrote the row and its record afterwards, in one transaction. Where that transaction failed, the entry was deactivated at the platform, the row still read approved, and nothing in the estate said who had asked; the register's next read moved the row to removed with no name and no date, and the page said "Removed at the access platform. This estate holds no record of who removed it or when" of an address a member of this estate had removed here. Separately, `recordRemovalNotCarriedOut` caught a failure to write its row and dropped it, so a refused press whose record could not be written left no trace.

**The fix, in the reading's own two parts.**

- **The estate writes that it is asking before it asks.** One row of a new kind on the trail, `payee.address.removal_asked` (`AUDIT_ACTIONS`, `services/audit.ts`), written by itself, outside any transaction, before the platform is asked: who pressed, which address, and in its detail the payee, the network, the address, the platform's entry and an id of the asking (`askId`). Where it cannot be written the platform is asked nothing. The row of `payee.address.removal` that says what became of the press carries the same `askId`, and `platformEntry`: what the estate then knew of the platform's entry, `deactivated`, `untouched` (the platform answered that it did not carry the removal out: a refusal, a question it found malformed, an answer that carries the entry in another standing), or `unknown` (nothing answered, an answer came with an error, or the answer did not carry the entry).
- **The register's read completes an asking that has no settling answer** (`refreshWhitelistMirror`; **enforcement site touched: the mirror**). Where the read is about to move a row to removed, it looks for an asking of this estate's for that very entry which no row answers as `deactivated` or `untouched` (`unansweredRemovalAsk`). Where there is one, the row is written removed under that person's name and the time of their press, and, in the same transaction, one row of `payee.address.removal` says how it came to be written: "removed: The access platform holds its entry deactivated, and this estate had asked for that and held no answer of the platform’s that settled its asking. The platform’s list was read, and the address now stands removed under the name and the time of the press that asked." (The sentence as finding 3's commit leaves it; as this finding's commit wrote it, it said "The payees were read".) Where nobody here asked about that entry, or the platform refused whoever did, the row stands removed with no name and no date, as before. An asking and its answer are matched by the id they share and never by the order of their rows, so two rows of one millisecond cannot be read the wrong way round.
- **And it settles an asking the platform is found not to have carried out.** Where the read finds the entry still active and an asking for it with no settling answer, that press removed nothing, and the trail says so, once, under that person's name, in a seventh outcome word, `unanswered` (`ADDRESS_REMOVAL_OUTCOMES`): "unanswered: This estate asked the access platform to remove this address and held no answer of the platform’s to its asking. When the payees were read, the platform still held the address approved, and it stands approved. If it should be removed, press Remove this address again." The row is not changed. Without it an asking could stand open for as long as the entry stood, and a hand that closed the entry at the platform long afterwards would be read as that person's. The read makes one more query for a register: the askings and their answers for the estate's addresses, through the index of one subject's acts.
- **A record that cannot be written is said in the server's log.** The route hands the removal its request's log. A press that removed nothing and whose row could not be written logs which address, which entry, which asking, which outcome and code, and the fault's own words; a removal the platform carried out and the estate could not write logs the same and that the next read of the payees completes it. No credential is in a line: a fault's words pass the redactor the platform's words pass. The fault itself still travels as it came, and a refusal still reaches whoever pressed.

**The asking is the estate's own working, and is not an act on the Actions page** (`ACTION_WORDS`: the machinery's own, as a payment's steps are). It is kept, and it is in the audit register's file. The page shows what became of a press, once, as it did. So an asking that was never answered and whose entry the platform still holds active is seen in the register's file and not on the page; the press it belongs to removed nothing, and the person who pressed was answered with the fault.

**What this rests on, said plainly.** A name written by the register's read is an inference from two facts the estate holds: a person here asked the platform to deactivate this entry, and the platform holds it deactivated, with no answer on record between them and no read of the payees in between that found it still active. The estate does not hold the platform's own word that this press did it; where another hand at the platform closed the entry between that press and the next read of the payees, the row would name the person who asked here. The trail's row says exactly what the name stands on. **And one thing a reader of the Actions page may meet:** a read of the payees that lands while a press is still waiting for the platform's answer finds that asking unanswered and the entry active, and writes the `unanswered` row; the press then completes and writes `removed`. Both rows are true of their moment, the address stands removed under the right name, and the first is a line more than the act needed.

**No migration.** The new kind is a word of the trail's vocabulary; `audit_log` and `payee_addresses` are as they were.

**The tests.** Red before the fix, by a run, five of the first six cases of the new block of `routes/payeeremoval.test.ts`, "a removal the platform carried out always leaves who asked for it (security reading, finding 4)": no row of the asking existed, the removal went through where the asking could not be written, and the log was given nothing. The sixth asserts what held before and must go on holding: an entry nobody here asked about stands removed with no name, and an asking the platform refused is never read as a removal. A seventh, written with the fix, holds that an asking found unanswered and not carried out is settled once and is never read as a later removal. After the fix all seven pass. They call the service with the estate's own database made to fail where each case says (every transaction, or every row of one kind on the trail), which no request over HTTP can bring about. Two cases added to `packages/shared/src/payeeremoval.test.ts`. **One existing assertion is changed**: the shared suite's list of the outcome words, which gains `unanswered`. The rows of `payee.address.removal` a press writes are as many as they were, one for each press that asked the platform anything.

### Finding 2 (low): one author or approver alone closes any approved address, though a charter may carry a count for removing from the approved lists. Not fixed, and why

**Read in `routes/payees.ts`, `services/payees.ts`, `services/questioncatalog.ts` and `services/onboardingcompiler.ts`, and the facts are as the reading says.** The road admits the author's or the approver's standing and asks no count; C12D compiles to a governance record whose scope names `whitelist_remove`; the estate does not count it for this act, and the double does not either.

**It is not a fault of this pull request, because it is what the owner's brief rules in terms.** The brief of Spec AER360-PAYEE-1, as this record quotes it at 2 of "Where the code would not allow the brief as written": "ONE PERSON'S ACT IS ENOUGH, and that is the platform's own law for this act", for "a member holding the author's or the approver's standing", with "any number of people beyond one for this act, and any question of the catalogue" fenced out. Closing a destination can only narrow what an estate pays, and a count on it would leave an estate whose signatories are away unable to stop paying an address it no longer trusts, which is the reason the platform gives for leaving its own road ungated. The Standing Law forbids a count in the estate's code that no ruling authorises; refusing the removal wherever a charter answered C12D would take the act away from exactly those estates, with no road by which several people could agree to it.

**What the reading adds, and where it stands.** The loss it names is of availability and not of funds: under a charter that pays only its list, one signed-in author can close every approved address, and each must then be proposed and approved again. Whether "change the approved lists" was meant to cover closing an address, and whether the author's standing should be among those who may, are the owner's rulings to give. They are the second of "What waits on the owner" above, and the reading's weighing of them is now beside it. Nothing is built.

### Finding 5 (informational): the act's safety properties are proven only against a double written from quotations. Not fixed, and why

**It names no fault of the code; it names what the suites cannot prove, and it is right.** Three properties rest on the double alone: that adding a removed address again makes a new pending entry whose approvals start from nought; that the road is ungated; and that an entry that is not active is answered not found. The double is held to the platform's contract as the spec's brief quotes it, and one condition of its addition was changed in this pull request so that the walk of proposing again could be made (3 of "Where the code would not allow the brief as written").

**What would close it cannot be done from a builder's session.** A reading of the platform's source against the double, or one walk of remove, propose again and approve against the platform itself. The platform's source is outside this repository's folder, which a builder's session does not read, and no session of a builder's reaches the platform in service. It is the sixth of "What waits on the owner" above. Nothing of the double is changed by this repair.

**What this repair leans on the double for, said so that it is weighed with the rest.** Finding 3's fix reads the platform's list after an answer that does not say what the platform did, and trusts the list's word for the entry: `deactivated` reads removed and an active entry reads approved, by the mirror's own reader. That the platform answers not found of an entry it has deactivated already is the brief's quotation ("an entry that is not there, or is not active, is answered not found"), and is as unproven against the platform as the three properties above.

### Finding 6 (informational): the reading covered the diff alone. Not fixed, and what was read

**It is an account of the reading's own reach, and names no fault.** What it says it could not open was opened and read in this repair, each before anything in it was relied on:

- **`requireCaller` and what `mutating: true` checks** (`routes/guards.ts`, `services/session.ts`). A write passes `requireMutatingSession`: the session, and then `assertCsrf`, which refuses `NOT_AUTHENTICATED` unless the `x-csrf-token` header equals the token the session holds. Then the estate (provisioned, not suspended), then the standings evaluated live against the estate's policy, then `requireRole` for the standings the road names. The removal's road names the author's and the approver's.
- **`assertAddressInWorkspace` and `findWorkspaceAddress`**: each reads the address joined to its payee and filtered by the caller's estate, so an address of another estate is answered as one that is not there. The road runs the first and the service the second.
- **`refreshWhitelistMirror`**, whole; findings 3 and 4 change it and say how.
- **`platformOutcome`** (`packages/shared/src/refusals.ts`), **`platformRoad`** and **`redactCredentials`** (`services/aapclient.ts`): a status of 500 or above reads `failed`, 400 and 422 `malformed`, any other 4xx `refused`; the road is the method and the path with every id reduced to `{id}`; the redactor takes anything of a credential's shape out of the platform's words. Every word of the platform's that the removal says or writes passes the redactor, and so now do a fault's own words on their way to the log.
- **`trailPeopleOf`**: a credential's name is read from the labels its passkeys were enrolled under in this estate, and a credential with none is said as the start of its id in words.
- **How each of the four reads the standing `removed`.** `services/setgates.ts`: a standing that is neither `whitelisted` nor `pending_promotion` is `registered_unlisted`, so a removed address is judged as any registered address not on the list. `services/approvals.ts`: reads nothing of a payee's address. `services/execution.ts`: reads an address's standing at signing for a Bitcoin payment only, where a removed address is not `whitelisted`. `services/incomingtransfers.ts`: a sender is held against every payee's address that is not `rejected`, a removed one among them, and is never marked only where the address is `whitelisted`, so a removed address does not silence the possible-imitation mark.

**Seen in that reading, main's, and not changed:** `assertCsrf` compares the two tokens with an ordinary comparison and not one of constant time.

**The static tools.** Slither and Semgrep were skipped by the reader as not on its path. Neither was run in this repair. No Solidity file is changed.

### What ran in this repair, and what each printed

On the head that carries the three fixes, each in the foreground with its output in a file.

- `yarn install --frozen-lockfile`: "Done in 3.84s."
- **The type checks**, `node_modules/.bin/tsc --noEmit -p` with each of the four workspaces' `tsconfig.json`: each printed nothing and ended 0.
- **The lint**, `node_modules/.bin/eslint . --ext .ts,.tsx`: "5 problems (0 errors, 5 warnings)", the five that main has, none on a line this repair wrote.
- **The suites**, `node_modules/.bin/vitest run --root`:
  - `packages/shared`: 37 files, 678 tests, passed.
  - `packages/solana`: 4 files, 39 tests, passed.
  - `apps/web`: 53 files, 889 tests, passed.
  - `apps/server`, with `TEST_DATABASE_NAME=aeraccounts_test_repair203`, in six parts: 222 files; 212 passed, 3,974 tests passed and 108 skipped. **Ten files did not start**, each stopped where its set-up runs `forge build`, which failed in this session ("Command failed: forge build") and was not tried another way: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts` and `services/specplain2.limits.test.ts`. They are the ten the record names above as not started, for the same reason. No file failed for any other.
- `yarn build`: "Done in 11.86s."

**What did not run.** The ten suites above; the gate's contracts phase; its secret scan; `./ci.sh` as one command. The gate's money-path search was run by its own expression and printed three lines, each in a file this repair did not touch. The session runs the whole gate, and the security reading runs again on the new head.

### What waits on the owner, after this repair

The eight above stand. The reading and this repair add to them, or sharpen them:

1. **Whether a later door should judge again a run created before a removal** (the first above; finding 1). The removal now names such runs to the person; the estate still admits them.
2. **Whether closing an address should ever take more than one person, and whether the author's standing should be among those who may** (the second above; finding 2).
3. **A reading of the platform's source against the double**, or one walk against the platform (the sixth above; finding 5), which finding 3's fix now leans on too.
4. **A name the register's read writes is an inference** (finding 4): a person here asked, the platform holds the entry deactivated, and no answer on record and no read of the payees came between. Whether a name so written should be marked apart on the page from one written on the platform's own answer is not built.
5. **An asking is not an act on the Actions page** (finding 4). It is in the audit register's file. Whether an asking that was never answered should be shown to a person before the register is next read is not built.
6. **A refusal that is no not-found is not followed by a read of the platform's list** (finding 3), and still says that the address stands on the approved list, on the platform's own word that it did not act.
