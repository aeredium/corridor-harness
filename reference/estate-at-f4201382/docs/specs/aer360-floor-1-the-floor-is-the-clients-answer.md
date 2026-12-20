# Spec AER360-FLOOR-1 (AERAccounts, AER 360) — The Spam list finished: the floor below which an arriving transfer is set aside is the client's own answer

Branch `feat/aer360-floor-1-the-floor-is-the-clients-answer`, made by the session at main `5c1ff22a` (pull request 184, shipped as version 0.184) with no commit of its own. Three commits, one for each group, two after them that touch this record alone (what was refused after the third was pushed; and a count of the suites run again, put right), and one pull request, opened by the builder at the end. Written 18 December 2026. The brief is the law and this file is the record of how it was carried out: what the repository held; what is built, group by group; every enforcement site touched; where the code would not allow the brief as written; every decision taken without an answer; the tests; what ran and what did not; and what waits on the owner.

## Read this first

1. **Where the brief and the code disagree about how the code works, the code is right, in four places.** None changes the ruling. Each is said under "Where the code would not allow the brief as written".
   - **"One amount in the estate's unit of account."** The repository holds every estate's unit of account to US dollars ("USD, ENFORCED for every company", `db/schema.ts`), and every figure of the questionnaire is recorded in US dollars. So the floor is asked, compiled and compared in US cents.
   - **"Its row keeps what it was judged by."** The watcher's row is held column by column by the watcher's own suite and by the check at boot, and no assertion of the watcher's may change. What a transfer was judged by is kept beside the row, in a table of its own, keyed by the row's id.
   - **"The worth is taken by the estate's own valuation, the one its books already use."** That valuation is a write: it records a valuation row each time it is asked. A transfer that is set aside is no deposit and has no valuation on the books, so the call asks the same valuation its question without the write (`resolvePrice`, which `capturePrice` itself stands on).
   - **The fence.** Six files the fence does not name are touched because the repository's own way requires them, each for the smallest thing.
2. **LOUDLY: marking a transfer the floor set aside "not spam" moves it to Arrived and records NO deposit.** The brief says such a transfer is moved "exactly as any row of Spam, with everything that follows from it today". What follows today is that a mark writes a mark and a row on the trail, and nothing else: no statement of the mark's writes to `deposits` (the Spam list's own record, group 2). So nothing else is written here either, and the row says so. If the owner wants a mark of "not spam" on such a row to record the deposit the floor withheld, that is a new road, and it is his ruling (what waits on the owner, 2).
3. **LOUDLY: a transfer the floor set aside is in the wallet's balance and is not in the deposits' register.** It is of a token the estate lists, so the balance, which is what the chain says, includes it, and the token is offered for sending as before. No deposit, no valuation and no `deposit.recorded` row is made of it, so it is in no figure that is read from deposits: the list on the Payees page, the accountant's register of deposits, the month's received figure. Every sentence written says exactly that and no more: the row, the page, the question's help and the manual each say the digital assets are in the wallet, and none says they are in no balance.
4. **Ten suites of the server did not run**, the ten that stand on built contracts, 108 tests, each failing before its first test at the fixture token's own `forge build`. `forge build` was not asked for and not tried another way. They are named under "The phases run".
5. **The new tests were not run at `5c1ff22a`.** Each new suite imports something that does not exist there (the version 24 twin, the floor's words, the table of calls), so none can be loaded there; and the cases added to existing suites hold a figure or a sentence that is not there (the manual's edition 0.35, the page's line). Red in that plain sense, and no run was made to say so: the commands the brief allows a builder do not include putting the working folder at another commit.
6. **One existing test of the server failed once in a whole part and passed when run again by itself, unchanged**: `routes/actions.test.ts`, on the order of two acts written in the same moment. Nothing of this work is in its path. Counted under "The phases run".
7. **Existing tests are changed where a figure or a list moved with the one question or with the manual's edition.** Each is named under "Existing tests changed", with what it held before. None is skipped, deleted or weakened, and **no assertion of the watcher's suites is changed**.

## The owner's words

A named person, 18 December 2026, shown the list of gaps he and a colleague dictated on 10 December with what is done, what is started and what is not: "I want to do, first, all those where you've started but haven't finished the gap. Example: gap 1. Give me a builder that will complete all of them. Where you have not started yet, do not start yet." And his standing law, said again that day: "You cannot hard-code any number. The question is in the policy, and if the policy says one person can do that, then that's what it is. ... The customer decides the policy, and we do what the policy says."

The list of 10 December 2026, its first item: "one rule for each incoming transfer: a token the estate lists, above a small floor, is shown as a deposit; anything else goes to a Spam list."

## What the repository held

Read at `5c1ff22a`, each verified in the code before it was relied on.

- **The watcher and the Spam list are built** (Spec AER360-WATCH-1 to 9; Spec AER360-SPAM-1). A transfer of a token the estate does not list stands in Spam; a person's mark moves a row between the lists and is recorded; a sender shown alike to a payee is marked a possible imitation; the count of Spam is always shown. As the brief says.
- **The floor is not built**, and the code says why in three places: the head of `services/incomingtransfers.ts` ("NO FLOOR"), the shared words (`packages/shared/src/incomingtransfers.ts`), and the watcher's `depositOf` ("NO FLOOR IS SET HERE ... the cure is adding the question to the questionnaire, never a rule in code"). As the brief says.
- **The one place a recorded transfer is called a deposit is `depositOf`** (`services/incomingwatch.ts`), read with its two callers: `writeRange`, which records a block's transfers in bounded writes, each one transaction, and `settleHeld`, which assigns a held row and makes its deposit in one transaction. Both hand `depositOf` the transaction's own handle. `depositOf` records through `recordDeposit` (`services/counterparties.ts`), which values the deposit once by `capturePrice` and records it without a valuation where the rate source holds no rate or one too old ("the books must receive every transfer in").
- **The catalogue stood at version 24**, with twins `questioncatalog.v5.ts` to `.v23.ts`. The last question added was C9C (version 21); the last version made (24) reworded two helps. A question's words live in `questioncatalog.words.ts` since version 23, and a question read from "its one home in the shared package" keeps that home's sentence. A question that is not compulsory is not counted by `charterQuestionsOwed`, and an estate whose charter was written before a question meets it on the amend road, which asks only what is new (`startInterview`, `carriable`).
- **A charter in force is the newest written Policy Interview of the estate, by when it was written** (`standingPolicyCharter`). The watcher already reads the store of interviews for the networks the charters record, and says a failure of that store in one of five words of its own, by the failure's code and never its message (`storeFailureOf`).
- **The watcher's row is held column by column**: `services/incomingwatch.test.ts` asserts the exact list of its columns, and `db/watcherschema.ts` asks at boot for every column the schema names of the watcher's two tables.
- **The unit of account is US dollars for every estate**, and every money question says "It is recorded in US dollars".
- **The Client Manual stood at edition 0.34**, describing catalog version 22 with two questions given as version 24 words them.

## What is built

### Group 1. The question (commit `fb6eff5`)

**The exact wording.** Catalog version 25 adds ONE question to the Policy Interview and changes no word of version 24.

- **Id:** `C20`, the next number Part C has never used. No id is reused.
- **Where:** the last question of "Part C — The company's rules", after C12D. Part C is where the estate's own rules are asked; this is the one of them that is about what arrives.
- **Its own sentence:** "Should small arriving amounts of the digital assets your estate lists be set aside as spam and, if so, below what amount?"
- **Its kind:** `money`, a blank field. Not compulsory. Behind no gate. No `recommended`, no `written` figure, no options.
- **Beside its field, outside its help:** "Left blank, no floor is set and no arriving transfer is set aside for its amount. A zero is not a floor: leave the field empty for none, or write an amount above zero."
- **Its help**, a paragraph each:
  1. "Anybody can send a very small amount of a digital asset to any address. Your answer decides what your estate calls such an arrival: a transfer in, or spam."
  2. "Leave the field empty and no floor is set: every arriving transfer of a digital asset your estate lists is recorded as a transfer in, however small. That is also what stands for an estate that was never asked this."
  3. "Write an amount and it is your estate's floor. An arriving transfer of a digital asset your estate lists whose worth, when it is recorded, is below your floor stands in the Spam list of the Incoming transfers page and is not recorded as a transfer in. One whose worth is at your floor, or above it, is recorded as a transfer in."
  4. "The worth is taken by the valuation your books use. Where no worth can be had for a transfer when it is recorded, it is not set aside: it is recorded as a transfer in, and its row says that the floor was not applied to it."
  5. "Setting a transfer aside changes no balance. The digital assets are in your wallet whatever the transfer is called, and a balance shows what the network shows. A person who enters or approves payments can move a transfer out of Spam, or into it, on the Incoming transfers page, and that is recorded."
  6. "A transfer is judged once, when it is recorded, by the charter in force then. Changing this answer later judges what arrives later, and nothing already recorded is called anew."
  7. The paragraph behind every figure a person types: "You enter the amount yourself; no amount is suggested. It is recorded in US dollars, and your display currency is shown beside it as you type."
- **The answer:** NONE, by the field left empty, or ONE amount above zero. **A zero is refused at the page**: "A floor of zero would set nothing aside, so it is not taken as a floor. Leave the field empty to set no floor, or write an amount above zero."
- **The catalogue offers no figure.** No amount is named in the question's sentence, its help, what stands beside its field, its refusal or its read-back; a test holds that none of them carries a digit, a currency sign, a share or a number of dollars or cents in words.

**The compiler and the read-back.**

- `incomingFloorOf` (`services/onboardingcompiler.ts`) is the one reading: never asked; asked and none (null); or asked and an amount in US cents. A zero on the record, or what is no amount, does not compile: `CHARTER_INCOMPLETE`, walked back to C20, with the page's own sentence for a zero.
- The charter gains `incomingFloor: { usdCents: string | null }`, **present only where the question was answered**. A charter never asked carries no such key and compiles byte for byte as it did; a test holds that the charter of the same answers under version 24 and under version 25 is the same, key for key. No rule joins the rule list, nothing is sent to the access platform, and `COMPILER_VERSION` stays 4.
- The read-back (`spokenAnswer`, `services/onboarding.ts`) says the answer as what it is. Left empty: "Left empty: no floor is set. Every arriving transfer of a digital asset this estate lists is recorded as a transfer in, however small." An amount: "US$2 and 50 cents. An arriving transfer of a digital asset this estate lists whose worth, when it is recorded, is below this amount stands in the Spam list of the Incoming transfers page and is not recorded as a transfer in; one at this amount or above it is recorded as a transfer in. Where no worth can be had for a transfer, it is not set aside." Never "no limit; the loosest possible answer", which is what a blank money field is read back as elsewhere and would be untrue of this one.
- **It is changed only as a charter is changed**: it is an answer of the Policy Interview and nothing else writes it.

**An estate written before the question.** It is never asked C20 by its own interview (the rows of version 24 are not rewritten, and `questioncatalog.v24.ts` records them); it is not told it owes the question, since the question is not compulsory and no payment waits on it; and it meets the question when it next changes its charter, where the amend road asks only what is new and carries nothing into it. Until then it has no floor.

**The words have one home**, `packages/shared/src/incomingfloor.ts`: the question, its help and its refusal, the read-back's two sentences, and everything groups 2 and 3 say of a floor.

**Enforcement sites touched in group 1:** the answer door (`validateValue`), which refuses a zero at C20; and the compiler's reading, which refuses the same on the record. No rule is enforced on any transfer by this group.

### Group 2. The rule (commit `f78bed6`, and two things of it in the third commit, said below)

**The enforcement sites touched, and what became of each.**

| Site | Before | Now |
| --- | --- | --- |
| `depositOf`, `services/incomingwatch.ts`: the one place the watcher calls a recorded transfer a deposit | Every transfer of a known token, from outside the estate, of an amount above zero, on the estate's own row, was recorded as a deposit. | It first asks `callArrivalByFloor`. Where the answer is that the transfer is set aside, no deposit is recorded and the row stands. In every other case what follows is what followed. Nothing else of the watcher is changed: which networks it follows, how it reads, its writes and their bounds. |
| `inList` and `listOfRow`, `services/incomingtransfers.ts`: the rule of the two lists | Arrived: a listed token not marked spam, or any token marked not spam. | Arrived: a listed token that no person marked and the floor did not set aside, or any token marked not spam. Spam: every other row. A person's mark stands over the call, as over the rule. |
| `spamCountOf` | Counted the rows in Spam by the rule above. | The same, by the rule as it now stands: it counts what the floor set aside. |
| `markIncomingTransfer` | Read where the row stood by the rule and the mark. | The same, with the call: a row the floor set aside stands in Spam, so "not spam" moves it and "spam" is answered as it stands. It still writes a mark and a row on the trail, and nothing else. |
| `GET /v1/incoming-transfers` | Answered the list, the cursor and the count of Spam. | Answers also `floor`: the estate's floor, or that it set none, or that it is not known and why; and each row answers what it was judged by. |

**`callArrivalByFloor`** (`services/incomingtransfers.ts`) is the one call of an arriving transfer. By the charter in force when the transfer is recorded:

| What is so | The call kept | What is made of the transfer |
| --- | --- | --- |
| The charter holds no floor: never asked, answered none, or the estate has written no charter | `none_set` | A deposit, as before. Its row says of itself what it said before the question existed, word for word. |
| A floor, and the worth is below it | `below`, with the floor, the worth and the valuation's date | **Spam. No deposit, no valuation, no `deposit.recorded` row.** |
| A floor, and the worth is at it or above it | `at_or_above`, with the same three | A deposit, as before. Its row says what it was judged by. |
| A floor, and no worth to be had | `not_applied`, with the floor and why | A deposit, as before. Its row says the floor was not applied, and why. |
| The charter cannot be read | `not_applied`, with why | A deposit, as before. Its row says so, and why. |

- **Worth is known or it is not.** The worth is the estate's own valuation's, asked what the deposit road asks when it values a deposit: the asset by the estate's own name for it, the network, the log's raw figure, the estate's currency, at the moment the block was mined. It is read in US cents. **Not known is never spam.**
- **A refusal tells the truth: which of the things happened.** The valuation refuses a worth by one of its two refusals, and the call says which: it held no rate for the token (`worth_no_rate`), or only one too old to value with (`worth_rate_too_old`). Any other failure of the valuation is no refusal to price and is thrown, as the deposit road throws it. The charter is not read for one of four reasons, and the call says which: the store that keeps it was unreachable (`charter_unreachable`), refused the read (`charter_refused`), answered with an error (`charter_answered_with_an_error`), or what it holds for its floor is malformed (`charter_malformed`); and a fifth word, `charter_not_known`, for a failure the watcher's own reading has no name for, which says that AER 360 does not know. Each has its own sentence, and a test holds every one. Nothing of a failure's own words is read or kept: only its code, by the watcher's `storeFailureOf`. No credential and no address can reach a row or a page by this road, and a test holds it against a store nothing listens at.
- **A malformed floor is never read as none and never as a floor.** A charter whose `incomingFloor.usdCents` is anything but null or a whole number of cents above zero is said to be unreadable.
- **Judged once, and the judgment is kept.** One migration, named for what it does ("what an arriving transfer was judged by"), lays one table, `incoming_transfer_floor_calls`, born empty; no row and no column of another table is altered. One row for one transfer: the call, the estate's own name for the token as it was judged, the floor, the worth, the valuation's date, why a floor was not applied, the written interview whose charter judged it, and when. The database holds each call to its own shape and holds `below` and `at_or_above` to what the two figures say. It is written in the write that records the row, so a write that does not stand leaves no call; and a row that carries one is answered by it and never judged again, though its block is read a second time and the floor has changed. A test changes the charter three times over the same blocks.
- **A row recorded before any call was kept is not called anew** (third commit). A row that carries no call and already has its deposit is one an earlier write recorded before this work; if its block is read again under a charter that now holds a floor, it is not judged, no call is written for it, and its deposit stands.
- **A held row is judged when it is assigned**, by the charter in force then: it belonged to no estate when it was read, so no estate's charter judged it.
- **The charter is read once for an estate in one write of the watcher's** (third commit), however many of the estate's transfers that write records: the read is kept against the write's own transaction and is gone with it. A test holds that a block of twelve small transfers asks the store of interviews what a block of one asks.
- **A person's mark still rules.** A transfer the floor set aside is moved to Arrived by "Mark as not spam" and back by "Mark as spam", each on the trail with the list it was moved from and to, by an author or an approver, as any row of Spam. One in Arrived is set aside by hand as before, and its deposit is untouched as before.
- **What the page and the books say is what is so**, held one by one:

| What Spam meant | For a token the estate does not list | For a transfer the floor set aside |
| --- | --- | --- |
| A balance | In no balance: nothing reads the token. Said so. | **In the wallet's balance**, which is what the chain says, dust included. Said so: "Its digital assets are in the wallet all the same, and the wallet's balance shows what the network shows." No sentence of such a row says "in no balance", "valued nowhere" or "never offered for sending", and a test holds that. |
| The count of Spam | Counted. | Counted. |
| What is offered for sending | Never offered. | The token is the estate's own and is offered as before; nothing is changed where payments are entered. The manual says so. |
| The possible imitation | Said, in either list. | Said, in either list: it reads the sender and no list. A test holds it. |
| The Completed page | Says nothing of incoming transfers. | The same: nothing is added to it. |
| The Actions page | Shows a person's two marks, "No balance and no figure was changed." | The same two kinds, and the sentence is still so. The floor's call is no person's act and is no row of the trail: it is kept on the transfer's own row. `deposit.recorded`, which is the machinery's own and is not shown, is not written for a transfer that is set aside. |
| The deposits' register | No deposit. | No deposit recorded by the watcher. One a person reports by hand of the same transfer is recorded as a report always was, stands, and the row names it. |

- **The row says why.** In Spam by the floor alone: "It stands in Spam because its worth when it was recorded, US$2.49, by this estate's valuation of 18 December 2026, 03:04 UTC, was below the floor this estate had set, US$2.50. No transfer in was recorded from it, and marking it not spam moves it to Arrived and records none. Its digital assets are in the wallet all the same, and the wallet's balance shows what the network shows." Marked not spam: "A person marked it not spam, so it stands in Arrived. No transfer in is recorded from it, because …". Not set aside: "It was not set aside: its worth when it was recorded, US$2.50, by this estate's valuation of …, was not below the floor this estate had set, US$2.50." Not applied: "Its worth could not be had when it was recorded, so the floor this estate had set of US$2.50 was not applied and it was not set aside: this estate's valuation refused to say its worth: it held no rate for this digital asset. Not known is never spam." (The figures in these four are the tests' own; every figure a sentence says is the one handed to it.)

### Group 3. The page, the manual, the record (the third commit)

- **The page** (`apps/web/src/screens/IncomingTransfers.tsx`) shows one line above the two lists, the server's, whichever list is open: the estate's floor and since when its charter is in force; or "This estate set no floor: every arriving transfer of a digital asset it lists is recorded as a transfer in, however small."; or, where the charter cannot be read, "AER 360 does not know just now whether this estate set a floor: …", with which thing happened. Each row the floor set aside says so in the server's sentences; the count of Spam beside the list's name counts them. The page holds no amount of its own, and a test reads its source for one.
- **Behind the page's help**: what a floor is, that what it sets aside is in the wallet all the same, that not known is not set aside, and "Each transfer is judged once, when it is recorded, by the charter in force then. A floor changed later judges what arrives later; nothing already recorded is called anew." (decision 14).
- **The Client Manual is edition 0.35**, of 18 December 2026, by the manual's own rule: the figure moves by one when a chapter changes. Chapter 4 gives C20 in the catalogue's own sentence, why it is asked, what its answer does, and what stands for an estate whose charter was written before it. Chapter 6, under Incoming transfers, says what a floor does; that the sentence "No figure sets a transfer aside by itself" is so no longer and is gone; what is said where no worth can be had; that what is set aside is in the wallet's balance and its token is offered for sending as before; that the count counts it; that a person's mark still rules and records no deposit; and that a transfer is judged once. Chapter 18 carries the edition and its note above the note of 0.34. It names no amount. The manual still describes the other questions as catalog version 22 asked them, with two given as version 24 words them, and gives C20 as version 25 asks it; chapter 18 says so.
- **The Spam list's record** (`docs/specs/aer360-spam-1-the-spam-list.md`) gains one closing section, "Closed by Spec AER360-FLOOR-1: the floor is built, and it is the client's own answer". Nothing above it is rewritten.
- **`CHANGELOG.md`** has one entry at its head.
- **And two things of the rule, and one of a test, are in this commit**, found after the second was pushed: a row recorded before any call was kept is not called anew; the charter is read once for an estate in one write; and one case of the shared words' new suite, which the type check refused and the suite's run did not, is written otherwise and holds what it held.

## The client's walk, retold

**Before.** An estate lists a stablecoin. A stranger sends its address a hundredth of a cent of it, every hour. Each is a deposit: a row in the list on the Payees page, a valuation, a line in the accountant's register. A person sets each aside by hand, one row at a time, or lives with them.

**Now.** The estate's founder changes the charter. The amend road asks the one new question and carries the rest. He writes an amount, reads back what it does in plain words, and confirms it under his passkey with the quorum his charter asks for a change. From the moment that charter is in force, each such arrival is judged as it is recorded: its worth is below his floor, so it stands in Spam, with the floor and the worth on its row, and is no deposit. The page says his floor in one line. A larger arrival is a deposit as before. One whose worth cannot be had is a deposit, and says so. If a real payment was set aside, a person marks it not spam and it stands in Arrived. If he never answers, nothing changes for him, and every place that speaks of the floor says he set none.

## Where the code would not allow the brief as written

1. **"ONE amount in the estate's unit of account."** `workspaces.base_currency` is "the book's unit of account: USD, ENFORCED for every company", and no money question of the catalogue is asked in any other currency. So the question asks an amount in US dollars as every figure is asked, the charter keeps US cents, and the worth compared is the valuation's US dollar figure (`amountUsdMinor`), which is the estate's own for every estate. Should an estate ever be given another unit of account, the floor is still what was asked: US dollars.
2. **"Its row keeps what it was judged by: the floor, the worth and the valuation's date."** `services/incomingwatch.test.ts` asserts the exact list of the columns of the watcher's row, and the brief rules "No test changes an assertion of the watcher"; `db/watcherschema.ts` asks at boot for every column of that table the schema names. A column added to the row would change the one and trip the other on a database where the migrator passed the migration over. So the judgment is a row of its own beside the watcher's, by the transfer's id, held to it by no foreign key for the reason the marks' table gives. Every read of a row reads its call beside it, by the call's own key.
3. **"The worth is taken by the estate's own valuation, the one its books already use."** The books' valuation is `capturePrice`, which writes a row of `valuations` whenever it is asked. A transfer that is set aside has no deposit, and a valuation row for it would be a figure on the books of something the books do not hold. So the call asks `resolvePrice`, the resolution `capturePrice` itself makes before it writes, with exactly the deposit road's question. A transfer that is not set aside is then valued by its deposit, as before, by the same question (decision 6 says what that leaves).
4. **The fence.** Files touched that the fence does not name, each because the repository's own way requires it:
   - `apps/server/src/services/onboarding.ts`: the answer door's refusal of a zero (`validateValue`) is here, beside the read-back, which the fence does name.
   - `apps/server/src/services/questioncatalog.words.ts` and `questioncatalog.v24.ts`: since version 23 a question's words are written in the first, and a new version freezes the one before it as a twin. Both are "the catalogue's own rules for a new version".
   - `apps/server/src/routes/incomingtransfers.ts`: one line, handing the read the store of interviews for the page's one line.
   - `apps/server/src/library/corpus.ts`: `MANUAL_VERSION`, the manual's edition, and its account of the editions.
   - `apps/server/src/test/harness.ts` and `apps/server/src/test/chaksucharter.ts`, which are no tests: the new table in the suites' truncation list, and the amend road's fixture, which must answer the one new question to reach its read-back.
   - `packages/shared/src/index.ts`: one line, exporting the new file of words.
5. **"The row of such a transfer says why."** The row is named by the estate's own name for its token. Until now a row of a token the table no longer names took that name from its deposit; a transfer that is set aside has none. So the call keeps the name the transfer was judged under, and the row is named by it.
6. **The working folder stood on `main`.** The builder switched it to the branch (`git checkout`), which stood at `5c1ff22a`, before anything was changed. The brief names no command for it and says to work on that branch and no other.

## Decisions taken without an answer

No question was asked of the owner. Each of these was taken inside the brief, as the most reasonable route found, and each is the owner's to overturn.

**On the question.**

1. **The id is C20, the place is the end of Part C, the kind is `money`.** The brief leaves the wording "to be settled by the repository's rules for a question's wording": one question and nothing else as its sentence, its explanation behind its help, nothing beside it but what a person needs to answer. One question with one field, as asked: none is the field left empty, which is how every blank money field of the catalogue says "none".
2. **LOUDLY: a zero is refused, and is not read as none.** "The answer is either NONE ... or ONE amount." A floor of zero would set nothing aside and would read back as a floor. Reading it silently as none would be reading an answer as another answer. So the page refuses it in a sentence that says how to answer none, and the compiler refuses the same on the record.
3. **It is not compulsory.** A compulsory question would stop a charter from being written for want of an answer whose absence already has a plain meaning, and would be counted as owed "before payments can be made" by every standing estate, which is untrue of it.
4. **The floor is in US dollars** (above, 1 of where the code would not allow the brief).
5. **The instruction beside the field is the question's own.** A blank money field says "Left blank, there is no limit", which is untrue of a floor. The catalogue's own function for that sentence gains the one case.

**On the rule.**

6. **LOUDLY: the worth is in whole US cents, as the valuation gives it, and less than one cent is said as that.** The valuation rounds a figure down to the cent. A worth of two dollars forty-nine and nine tenths of a cent is 249 cents and is below a floor of 250. A transfer worth less than a cent is "less than one US cent", never "nothing". And where a transfer is not set aside, the worth the call keeps and the valuation its deposit records are two askings of the same valuation, a moment apart in the same write; were a new rate recorded between them, the two could differ by that rate. The call's worth is the one the floor was judged by, and is the one the row says.
7. **LOUDLY: a transfer of no amount is judged like any other.** Anybody can write a transfer of zero to any address. Its worth is zero, which is below any floor, so under a floor it stands in Spam; with no floor it stands in Arrived with no deposit, as before.
8. **LOUDLY: a charter that cannot be read is "not known", and not known is never spam.** The brief says so of the worth. Where the store of interviews cannot be read when a transfer is recorded, whether a floor is set is not known either; the only other routes were to fail the watcher's write, which stops every estate's deposits on that network while one store is down, or to guess. So the transfer is a deposit, and its row says which thing happened.
9. **A store that does not answer in time is said as unreachable**; the watcher's own fifth word, a failure with no name, is said as that and claims nothing.
10. **The judgment is kept in a table of its own** (above, 2).
11. **A held row is judged when it is assigned**, and **a row recorded before any call was kept is not called anew**. The second is "nothing already recorded is called anew" held for the rows this work found standing.
12. **The charter is read once for an estate in one write.** "The charter in force when it is recorded" is the charter in force when its write is made. Without it a block of many small transfers of a listed token, which anybody can send, would ask the store of interviews once for each.
13. **LOUDLY: a mark of "not spam" on a transfer the floor set aside records no deposit** ("Read this first", 2).

**On the page, the manual and the work.**

14. **LOUDLY: "nothing already recorded is called anew, and the page says so" is said behind the page's help.** The brief asks the page for "one plain line", and the owner's rule of 10 December 2026 keeps an explanation behind the help ("The moment it's an explanation, it needs to be behind"). So the line is the floor, or that none is set, and the sentence that a transfer is judged once is in the help, word for word from the shared package. If the owner wants it on the page beside the line, it is one line of the page and one of the register.
15. **Where the charter cannot be read when the page is opened, the page is shown all the same**, with the line saying that AER 360 does not know and why. The rows do not depend on the charter: each says what it was judged by when it was recorded.
16. **A row no floor judged says nothing of a floor.** For an estate with no floor the page's one line says none is set, and each row says of itself what it said before, word for word; a call of `none_set` is kept and is not said on the row.
17. **The manual is edition 0.35**, and still describes catalog version 22 for the questions it quoted before; it gives C20 as version 25 asks it and says so in chapter 18. Bringing every quoted question to the live catalogue waits on the owner, as it did.
18. **The migration is numbered next after main's last and its journal clock is one day after that one's.** Its number is said nowhere but in its filename and the journal, as the brief orders: this record, the changelog, the code's comments and the pull request name it by what it does.
19. **No refusal's code, no kind of the trail and no route is added.** The floor's call is no person's act; the refusal of a zero is the answer door's own code with its own sentence.
20. **The comments of `services/incomingwatch.ts` that say every known token arriving is a deposit are left**, but for the one place: the file is outside the fence beyond it. The comment above `depositOf` that says no floor is set there is left as written, and the lines added inside the function say what is so now.
21. **Three calls were refused at the doorway and none was run another way.** One held a substitution of a process; one used a program the doorway does not read to print lines of a file. The owner's line said to write each again plainly, and each was: the inner command by itself, and the file read with the builder's own tool. The third, the removal of this work's test databases, was refused by the owner's policy and was left (under "What did not run").
22. **One part of the server's suites ran past the ten-minute bound and was stopped.** Its files were run again in two parts, each to its end.

## The tests

**The brief's tests, and where each is held.**

| The brief's test | Where |
| --- | --- |
| An estate with no floor: a tiny arrival of a listed token is a deposit, as today, and every sentence about the floor says none is set. | `routes/incomingtransfers.floor.test.ts`, 1: never asked, answered none, and an estate that has written no charter. |
| An estate whose charter holds a floor: an arrival below it stands in Spam, is no deposit, and its row says why with the floor and the worth; one at the floor and one above are deposits. | The same, 2. The books are counted before and after; the other estate, which set none, takes the same amount as its deposit. |
| Worth not to be had: the arrival stands in Arrived and says the floor was not applied. | The same, 3, first. And 3, second: the charter's store unreachable, and a floor that is malformed. |
| A floor changed by a charter change: what arrived before keeps its call; what arrives after is judged by the new one. | The same, 4: none, then a floor, then a lower floor, then none, over the same blocks read again each time. And a row recorded before any call was kept; and a held row. |
| A person's mark moves a floor-set row to Arrived and back. | The same, 5. |
| The catalogue offers no figure: a test reads the question and holds that it carries no default and no suggested amount. | `services/specfloor1.catalog.test.ts`, "the catalogue offers no figure", three tests. And `packages/shared/src/incomingfloor.test.ts`. |
| An estate written before the question compiles and stands as before. | `services/specfloor1.catalog.test.ts`, the last three tests. |
| No test changes an assertion of the watcher. | None does. Every suite of the watcher's passes, unchanged. |

**The new suites.**

| Suite | Tests |
| --- | --- |
| `apps/server/src/services/specfloor1.catalog.test.ts` | 13 |
| `apps/server/src/routes/incomingtransfers.floor.test.ts` | 10 |
| `packages/shared/src/incomingfloor.test.ts` | 8 |

And four tests added to `apps/web/src/screens/incomingtransfers.test.tsx` (7, the estate's floor) and one to `apps/server/src/library/manual.test.ts` (edition 0.35).

**Found red in the building, by a run.** The first run of the rule's suite failed where a row the floor set aside was named "a token this estate listed when it arrived and does not list now": the row took its token's name from its deposit, and it has none. The call keeps the name now. And the first run of the question's suite failed in two cases of its own writing, which were corrected.

**Existing tests changed, each named, and why.** None is skipped, deleted or weakened.

*For the one question added (group 1).*

1. `services/onboardingcompiler.test.ts`, two tests of Spec AER360-SHORT-1's law. They held that the live catalogue's questions are exactly version 22's, and a digest of every question's shape taken at `77ce6466`. They hold the same of the live catalogue less the one question added since, named; and the first holds C20 to the same law of words.
2. `services/specplain2.catalog.test.ts`, three tests. They held the live catalogue, at version 24, against the version 23 twin. Version 24's law is held twin against twin now, `questioncatalog.v24.ts` against `.v23.ts`, with the same amendment list, and the live catalogue is held to ask every one of version 24's questions in version 24's words; `CATALOG_VERSION` is held at 24 or later; the stored rows are held less C20.
3. `services/specshort1.catalog.test.ts`, one test: the rows stored at the current version are held less C20.
4. `services/spec116.amend.test.ts`, four tests. An amendment of a version-14 charter asks one question more: each count of what is left to answer rises by one (5, 4, 3 and 2 where it held 4, 3, 2 and 1), the walk passes through C20's page before its read-back, the read-back's group of answers given now ends with C20, and the counts of answers read back and of pages served are 41 where they were 40.
5. `routes/charterchange.test.ts`: its helper answers C20; one test holds one line more among the answers given now and reads the two figures from where they stand.
6. `routes/principals.test.ts`: one test answers C20 before its read-back.
7. `services/rehearsal.test.ts`: the report's catalogue versions are `[25]` where they were `[24]`.
8. `services/specplain2.personlimit.test.ts`: `CATALOG_VERSION` is 25 where it was 24, and the manual's edition 0.35 where it was 0.34.

*For the manual's edition (group 3).*

9. `library/manual.test.ts`. The test of the edition and the catalogue: 35, "0.35", the catalogue at 25 and three ahead, and the sentence of chapter 18 that names the one question given as version 25 asks it. The test of the written form: the sentence of edition 0.35, and three whole numbers after the word "version" (22, 24 and 25) where there were two. Seven assertions that held 34 or "0.34" hold 35 or "0.35". And the test of chapter 6 of Spec AER360-SPAM-1, which held the sentence "No figure sets a transfer aside by itself": that sentence is so no longer and is gone from the chapter, and the test holds "AER 360 holds no figure of its own for this" and that the old sentence is not there.
10. `library/lookup1.manual.test.ts`: three assertions follow the edition to 0.35.

*For the row's one new field (group 2).*

11. `routes/incomingtransfers.test.ts`, two assertions: the exact shape of a row gains `floor: null`, and the list of a row's keys gains `floor`.
12. `apps/web/src/screens/incomingtransfers.test.tsx`: its two fixture rows gain `floor: null` and its double of the server answers the estate's floor, as the server now does.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command. The server's suites ran on test databases of this branch's own, named by `TEST_DATABASE_NAME` with no credential on a command, a new name whenever the migrations changed (`aeraccounts_test_floor1a` to `floor1d`); the shared test database was not used.

**The whole of the server's suites was run on the tree of the third commit as it stood before two last changes** (the row recorded before any call was kept, and the charter read once in a write, both in `services/incomingtransfers.ts`, with their two tests). After those changes the suites that stand on that file were run again: every suite of the watcher's, the Spam list's four, and the three of `db/` (24 test files, 219 tests, all passed); the other suites of the server were not run again after those two changes. The two changes are in `callArrivalByFloor` alone, which only the watcher's pass reaches, and the suites run again include every suite of the server that makes a pass of the watcher or calls this service. The type check, lint, the pages' and the shared package's suites and the build were run after them too.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | "Done in 4.70s." |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | "✖ 9 problems (0 errors, 9 warnings)", none in a file of this work: the nine are in eight files that stood at main. |
| `node_modules/.bin/tsc --noEmit -p` for `apps/server`, `apps/web`, `packages/shared`, `packages/solana` | Nothing: no error in any of the four. |
| `node_modules/.bin/vitest run --root apps/server`, in ten parts that together name every test file once | **255 test files started. 245 passed; 10 did not reach their first test. 4,383 tests passed; 108 did not run.** One test of the 4,383 failed in its part and passed when its suite was run again by itself (below). With the two tests added after, the rule's suite holds 10 tests and passes. |
| `node_modules/.bin/vitest run --root packages/shared` | "Test Files 40 passed (40)", "Tests 714 passed (714)". |
| `node_modules/.bin/vitest run --root packages/solana` | "Test Files 4 passed (4)", "Tests 39 passed (39)". |
| `node_modules/.bin/vitest run --root apps/web` | "Test Files 56 passed (56)", "Tests 974 passed (974)". |
| `yarn build` | "Done in 32.52s.", all four workspaces. |
| After the last changes: every suite of the watcher's (`services/incomingwatch*.test.ts`, `services/chains.incomingtransfers.test.ts`), the Spam list's four (`routes/incomingtransfers*.test.ts`), and `db/` | In two runs: "Test Files 10 passed (10)", "Tests 95 passed (95)"; and "Test Files 14 passed (14)", "Tests 124 passed (124)". |

**The ten parts of the server's suites**, one after another and never two at once, each naming its files by how their paths begin:

| Part | Files | What it printed |
| --- | --- | --- |
| `src/routes/` a to c | 37 | 36 passed, 1 failed; 716 passed, 1 failed: `routes/actions.test.ts`, below. |
| `src/routes/` d to o, the Spam list's four among them | 28 | 27 passed, 1 failed; 482 passed, 9 did not run. |
| `src/routes/` p to w | 26 | 26 passed; 355 passed. |
| `src/services/` a to e | 37 | 35 passed, 2 failed; 801 passed, 24 did not run. |
| `src/services/` f to i, the watcher's among them | 25 | 24 passed, 1 failed; 258 passed, 10 did not run. |
| `src/services/` j to q | 16 | 16 passed; 509 passed. |
| `src/services/` r, the recovery's own among them | 15 | 14 passed, 1 failed; 289 passed, 9 did not run. |
| `src/services/` s, to `spec1…` | 22 | 19 passed, 3 failed; 250 passed, 33 did not run. |
| `src/services/` the rest of s | 15 | 13 passed, 2 failed; 193 passed, 23 did not run. |
| `src/services/` t to w, `src/library/`, `src/test/`, `src/db/` and the server's own folder | 34 | 34 passed; 529 passed. |

**The one test that failed in its part and passed alone.** `routes/actions.test.ts`, "says by whom, on what and when, and who signed, from the record": in the part of `src/routes/` a to c it found two acts of one run, written in the same moment, in the other order. Run again by itself, unchanged: "Test Files 1 passed (1)", "Tests 8 passed (8)". No file of the Actions page or of the trail is touched by this work. The test and the product are as they were.

**The collision of the answer stores was not met.**

**What did not run, exactly.**

- **`forge build` and `forge test`**: refused to a builder at the doorway, by the brief, and not asked for. The phase "contracts" of the gate did not run.
- **Ten suites of the server, 108 tests, each failing before its first test at the fixture token's own `forge build`**: `routes/dashboard.test.ts` (9), `services/ceilingsroad.test.ts` (3), `services/execution.test.ts` (21), `services/gasroads.walk.test.ts` (10), `services/runroad.test.ts` (9), `services/spec110a.pay.test.ts` (10), `services/spec110b.approve.test.ts` (4), `services/spec117.sandbox.test.ts` (19), `services/specone1b.limit.test.ts` (19), `services/specplain2.limits.test.ts` (4). They are the ten the Spam list's record names. Nothing of this work is in their path to that build.
- **`yarn lint` and `yarn test`** by those names: each phase was run in the brief's other form.
- **`./ci.sh` as one command**, with its preflight, its secret scan and its money-path scan.
- **The new tests at `5c1ff22a`** ("Read this first", 5).
- **`yarn workspace @aeraccounts/server test:db:drop`**: refused to the builder by the owner's policy at its first asking, for `aeraccounts_test_floor1a`, and not run another way nor asked again for the others. **So the four test databases of this work, `aeraccounts_test_floor1a`, `floor1b`, `floor1c` and `floor1d`, and the answer stores named from them, still stand on the builder's machine**, and are the session's to remove.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

1. **The whole gate on the owner's machine**, with the contracts and the ten suites that stand on them.
2. **LOUDLY: whether a mark of "not spam" on a transfer the floor set aside should record the deposit the floor withheld** (decision 13). Today it moves the row and records none, and the row says so. A person who wants it on the books reports it by hand on the Payees page, as a deposit was always reported.
3. **LOUDLY: the migration's number and clock, and what happens where it is passed over.** Two other branches make a migration of the same number today, and the join gives the three their final numbers and clocks. **The check at boot does not ask for this table.** On a database where the migrator passed the migration over, the server starts; the Incoming transfers page then fails at its read, and **every write of the watcher's that records a transfer of a listed token fails at the call**, so the place of that network stands and no deposit of a listed token is recorded there until the table is laid. Nothing is lost by it, since the place does not move past what was not written; but it is a stop, and the join should lay the migration with a clock later than every one before it. Adding the table to the check at boot is `db/watcherschema.ts`, outside this spec's fence.
4. **What is set aside is in the balance and not in the deposits' register** ("Read this first", 3). The month's received figure and the accountant's register of deposits do not count it; a balance does. That is what "not recorded as a deposit" means, and it is said wherever a person reads of it. If the owner wants the accountant's file to list what the floor set aside, that is a file or a column.
5. **A standing estate is told nothing of the new question.** It meets C20 when it next changes its charter. No notice says that a question about small arriving amounts is there to be answered: the question is not compulsory, and the notice that counts what a charter owes is for what must be answered before payments. Whether a standing estate should be told is the owner's.
6. **Decisions 2, 6, 7, 8 and 14**, each as written: a zero is refused; the worth is in whole cents; a transfer of no amount is judged; a charter that cannot be read is "not known"; and the sentence that a transfer is judged once is behind the page's help.
7. **The cost of a call.** Each transfer of a listed token from outside the estate costs one read of its row and one write of its call, in the write that records it; and, where the charter holds a floor, the valuation's reads of its rates. The store of interviews is asked once for an estate in one write. A store that does not answer holds a write of the watcher's for as long as that store's own connection waits, once for each estate in the write.
8. **One answer, as asked.** No floor for a token, for a network, or for a wallet is built, and none for a token the estate does not list, which stands in Spam already.
9. **The manual describes catalog version 22 still** for the questions it quoted before, three versions behind the live catalogue, with two questions given as version 24 words them and one as version 25 asks it.
10. **Comments outside the fence** that say every known token arriving is a deposit: the head of `services/incomingwatch.ts` and the comment above `depositOf` (decision 20), and `routes/counterparties.ts`.
11. **`routes/actions.test.ts`** orders two acts written in the same moment by their time alone, and failed once on it here. It is not this work's.
12. **The four test databases of this work and their answer stores**, which the builder was refused the removal of: `aeraccounts_test_floor1a` to `floor1d`.
13. **The description of the pull request**, which a builder cannot edit once it is open: it is opened once, from `pr-body.md`, when every group is pushed.
