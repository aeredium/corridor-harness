# Spec AER360-SPAM-1 (AERAccounts, AER 360) — The Spam list: what arrives unasked is set apart, said, and never hidden

Branch `feat/aer360-spam-1-the-spam-list`, made by the session at main `36561069` (14 December 2026, pull request 171, the watcher of incoming transfers; its newest migration was `0056_tokens_seen_arriving.sql`). Five commits, one for each group, and one pull request, opened by the builder at the end. Written 14 December 2026. The brief is the law and this file is the record of how it was carried out: what was built, group by group; the floor that is not built and why; what the imitation's test costs; where the code would not allow the brief as written; every decision taken without an answer; the tests; what ran and what did not; and what waits on the owner.

## Joined with main by Spec AER360-SPAM-2: read this before the rest

This work was joined with main on 14 December 2026, on the branch `feat/aer360-spam-2-joined-with-main`, by one ordinary merge commit, `f7c0a05f`, which joins `4ad7f892` (the last commit of this spec) with main `a32f77ab` (pull request 174: Spec AER360-CLOSE-1 and Spec AER360-WATCH-9). The full account is the section "Joined with main by Spec AER360-SPAM-2" of this file. Four things of it are said here, loudly.

**Since the join: the Fleet's security reading of pull request 175 is answered on the same branch, and the server's suites have run.** The last section of this file, "Answered: the security reading of pull request 175", is its record. Items 1 and 2 below say what was true of the join when it was made; that section says what ran since, and that the three suites whose set-up was changed without a run now pass.

1. **NO SUITE OF `apps/server` RAN FOR THE JOIN: not one of its 220 test files.** The suites' global setup was refused at the database, in these words: "connect ECONNREFUSED 127.0.0.1:55432", twice, with `TEST_DATABASE_NAME=aeraccounts_test_spam2a` and no address on the command. No database listens at that address on the builder's machine, and the brief names no command that starts one, so none was tried. The owner was asked whether he would start it or the work should go on without those suites. The answer: nobody will start it; go on without the server's suites, by the brief's own words; say so at the head of the report, of the pull request's text and of this file; name every test file that did not run. **So nothing here shows that the server's suites pass after the join. The session runs the whole gate on the owner's machine before the merge.** What did run, and passed: the type check of the four workspaces, lint, the suites of `packages/shared`, `packages/solana` and `apps/web`, and the build.
2. **SOMETHING OF MAIN BREAKS SOMETHING OF THIS SPEC BEYOND THE MANUAL'S EDITION, and it was found by reading, not by a run.** This spec's three suites of the server send their transfers through the watcher itself and write no charter. Since Spec AER360-WATCH-9 the watcher goes over the networks the clients selected and no other, so a suite that writes no charter watches nothing, and every test of the three that waits for a row would fail. The smallest route was taken, which is main's own for its thirteen suites of the watcher: the set-up of each of the three gains an estate whose written charter records the local chain's network, by the suites' own helper. **No assertion is changed, and nothing of the product is.** It is in the commit after the merge. **It has not been run.**
3. **The tests that hold the manual's edition were found by reading**, since the brief's way, running the suites, was closed. They are in two files, `library/manual.test.ts` and `services/specplain2.personlimit.test.ts`; each changed line is in the join's section, before and after.
4. **The Client Manual: edition 0.26 is main's, Spec AER360-CLOSE-1's, word for word. This spec's edition is 0.27.** Wherever this file said 0.26 or 26 of its own edition it now says 0.27 or 27.

## Read this first

1. **Where the brief and the code disagree about how the code works, the code is right: in five places, each a file the brief's fence does not name and the repository's own way requires.** None changes the ruling. They are said under "Where the code would not allow the brief as written": a kind of the trail is added in `services/audit.ts` as well as in the shared table; a refusal's code is added in the shared vocabulary and given its status in `http.ts`; the navigation lives in the shared package; a route is registered in `routes/index.ts`; and the manual's edition is a figure in `library/corpus.ts` held by `library/manual.test.ts`.
2. **No floor is built.** Every arriving transfer of a token the estate lists stands in Arrived and is a deposit, as before this spec. A person sets a small one aside by hand.
3. **Ten suites of the server did not run**, the ten that stand on built contracts, 108 tests, each failing before its first test at the fixture token's own `forge build`. `forge build` was not asked for and not tried another way. They are named under "The phases run".
4. **One existing test of the watcher's is changed in one assertion, and tests of the manual's suite and of the pages' own are changed for a figure or a list that moved.** Each is named under "Existing tests changed" with why. None is skipped, deleted or weakened.
5. **The new tests were not run at `36561069`.** Each names a road, a table, a kind, an export or a screen that does not exist there, so none can be loaded there: red in that plain sense, and no run was made to say so.
6. **Two suites met the collision of the answer stores and passed when run again by themselves**, unchanged: `routes/principals.test.ts` and `routes/concierge.test.ts`. Counted under "The phases run".

## The owner's words

A named person, 12 December 2026: "Let's build the watcher because that gives you three functionalities immediately." The first of the three is this one. And on 14 December 2026, the watcher merged: "now that the merge has occurred for the watchers, you can put the builder on the road" for the spam filter.

The list he and a colleague dictated on 10 December 2026, its first item, as the paper of that day wrote it: "one rule for each incoming transfer: a token the estate lists, above a small floor, is shown as a deposit; anything else goes to a Spam list. Spam is not counted in a balance, is never offered for sending and carries no link to press. An incoming transfer from an address that looks like one of the client's payees (same first and last characters) is marked as a possible imitation. A person may move an item in or out of Spam, and that act is recorded. The Spam list is always visible with its count, so a real deposit is never hidden silently."

His Standing Law: "The questionnaire asks. The client decides. The decisions become the policy. Enforce the policy." And: no figure is made a rule in code.

## What the repository held

Read at `36561069`, each verified before it was relied on, and each as the brief says.

- The watcher writes a row in `incoming_token_transfers` for every ERC-20 transfer it reads arriving at an estate's address, with `token_known`, `own_move`, and the estate where the address can be assigned; a held row names no estate. A row of a token the estate lists, from outside the estate, is also a deposit. A row of a token it does not list is kept, at most a hundred a day for one address, and was shown on no page.
- A token's contract is asked nothing. Whether a token is listed is read from the estate's own committed table by the contract's address (`knownAssetAt`, `services/incomingwatch.ts`; `stablecoinTable`, `packages/shared/src/stablecoins.ts`).
- No page showed what arrived unasked. The pages shortened an address in one way, `shortAddress` in `apps/web/src/lib/format.ts`: the first eight characters, an ellipsis and the last six, and a text of sixteen characters or fewer left whole.
- `GET /v1/deposits` admits a caller by `requireCaller(ctx, request, 'viewer')`: a session, a provisioned estate, and the viewer's standing.

## What is built

### Group 1. The two lists, read from what the watcher recorded (commit `bc72605`)

`services/incomingtransfers.ts` and `routes/incomingtransfers.ts`, registered in `routes/index.ts`; the words and the shapes in `packages/shared/src/incomingtransfers.ts`.

- **`GET /v1/incoming-transfers?list=arrived|spam`**, for a member who may read the estate, exactly as `GET /v1/deposits` admits one. It answers the list asked for; one page of it, newest first, of 25 rows unless `limit` asks for another figure up to 100; the cursor of the next, older page; and **always, whichever list is asked, the count of the Spam list**.
- **The rule.** For one estate, every row the watcher assigned to it that is not the estate's own move stands in one of two lists. **Arrived:** a token the estate lists. **Spam:** a token the estate does not list. A token is listed where the watcher recorded it as known when the transfer was seen (`token_known`, which is what made a deposit of it), or where the estate's own committed table names its contract on that network now (decision 1).
- **Rows of another estate are never read**: every statement names the caller's estate. **A held row is in neither list**: it names no estate, so no read reaches it. **The estate's own move is in neither list.**
- **The count of the Spam list** is counted no further than a ceiling of 1,000 and one (`SPAM_COUNT_CEILING`), and above it the answer says `more: true` and "more than 1,000".
- **Each row says**: when its block was mined; the network; the token; the amount; the sender; the address it arrived at, with the estate's name for the wallet that holds it; the transaction; the deposit it became, where it did; the mark, with who set it and when (group 2); the possible imitation (group 3); and what the row is counted in and what it is not, in one sentence of the shared package's.
  - **The token**: for a listed token, the asset's name from the estate's own table, and the amount in the asset's units, with the decimals the table gives. For any other, the words "a token this estate does not list", the contract's address, and the raw figure, said to be raw: "raw figure: the decimals of this token are not known and are not asked".
- **Nothing the token says of itself is shown or kept.** The read asks no door anything, and no contract is asked anything. The shapes have no field such a word could travel in.
- **The newest first** is by when the row's block was mined, then the block, then the log's index, then the row's own id, so the order is total and a cursor repeats and loses nothing.

### Group 2. A person's mark, bounded (commit `2ac23ff`)

- **Who.** A member of the estate holding the author's or the approver's standing, signed in: `requireCaller(ctx, request, ['author', 'approver'], { mutating: true })`. A viewer and a lending wallet's client are refused by that guard, in the refusal those standings already meet on a write (`ROLE_NOT_GRANTED`, the one sentence of `roleNotGrantedSentence`); no session is `NOT_AUTHENTICATED`.
- **What.** `POST /v1/incoming-transfers/:id/mark`, with `{ "mark": "spam" }` or `{ "mark": "not_spam" }`. One person's act is enough.
- **What it changes, and nothing else**: which of the two lists the row stands in. `markIncomingTransfer` writes one row of `incoming_transfer_marks` and one row on the trail, in one transaction, and nothing else. No statement of this spec writes to `deposits`, to a valuation, to the watcher's rows, or to anything a balance or a total is read from.
  - **A row of an unlisted token marked not spam** stands in Arrived, still in no balance and still valued nowhere, and says so: "A person marked it not spam, so it stands in Arrived. It is still in no balance and still valued nowhere, and it is never offered for sending: this estate does not list its token."
  - **A deposit marked spam** stands in Spam and is left out of the main list of the deposits' register (`GET /v1/deposits`), whose answer gains `inSpam`: how many deposits stand in Spam, and a sentence. The Payees screen puts that sentence above its list of transfers in. **The deposit itself is untouched**, and the row says so: "A person marked it spam, so it stands in Spam and its transfer in is left out of the list on the Payees page. The transfer in itself is untouched: its record, its valuation and every balance and total that counts it stand as they were, because the chain holds those digital assets whatever the transfer is called."
- **When it repeats: never by itself.** A row that already stands in the list asked for is answered as it stands: `changed: false`, nothing written, no row on the trail (decision 7). Nothing marks a row but a person's own act.
- **It is recorded.** Two new kinds on the estate's trail, `incoming_transfer.marked_spam` and `incoming_transfer.marked_not_spam`, each with who (the credential), when, which row (`subject_id` is the transfer's id; the detail carries its network, its transaction and its log's index), and from which list to which, in the lists' own names. Each has its words in the table the Actions page reads (`packages/shared/src/actions.ts`): "Incoming transfer marked spam", "A person moved an incoming transfer to the Spam list. No balance and no figure was changed.", and the like, in the group "Payees and addresses", showing the network, the transaction, and the list it was moved from and to. The row keeps who set its standing mark and when.
- **Migration `0057_a_persons_mark_on_an_incoming_transfer.sql`.** One table, born empty, and no existing row or table altered: `incoming_transfer_marks`, one row for one transfer: `transfer_id` (the key), `workspace_id`, `mark` (`spam` or `not_spam`, held by a check), `marked_by_credential_id`, `marked_at`; and one index, by estate and mark, which the deposits' register reads. `db/schema.ts` carries the same.
- **The refusals**, each before anything is written, each with its own code and sentence:

| What | Code, status | Sentence |
| --- | --- | --- |
| A row that is not this estate's, or is no row: one refusal for both | `INCOMING_TRANSFER_NOT_FOUND`, 404 | "This estate holds no incoming transfer under that reference. Nothing was changed." |
| A row that is held and not assigned | `INCOMING_TRANSFER_HELD`, 409 | "That transfer is held and is not this estate’s to mark yet: the wallet that holds the address it arrived at is not active. It stands in neither list until it can be assigned to this estate, and it can be marked then. Nothing was changed." The reason is the row's own: the estate not active, the wallet not active, or two estates claim the address. |
| The estate's own move | `INCOMING_TRANSFER_OWN_MOVE`, 409 | "That transfer is a move between this estate’s own addresses, so nothing arrived. It stands in neither list, Arrived or Spam, and cannot be marked. Nothing was changed." |
| A viewer, a lending wallet's client | `ROLE_NOT_GRANTED`, 403 | The guard's own sentence, unchanged. |
| No session | `NOT_AUTHENTICATED`, 401 | Unchanged. |
| A body that names no mark, or a word that is neither | `REQUEST_MALFORMED`, 400 | "That request could not be read.", with the field named in the detail: "mark: Required", or "mark: Invalid enum value", with the two words it expects and the word it was given. |

### Group 3. The possible imitation (commit `cbd7eee`)

- **The test, whole.** A row is marked a possible imitation where its sender is NOT an address of one of the estate's payees nor one of the estate's own addresses, and IS shown alike to one of them by the pages' own shortening: the two addresses differ and `shortAddress` gives the same words for both (`shownAlike`, `packages/shared/src/incomingtransfers.ts`). No figure is chosen: how much of each end is shown is `shortAddress`'s.
- **`shortAddress` is moved to the shared package** (`packages/shared/src/shortaddress.ts`), and `apps/web/src/lib/format.ts` re-exports it. One implementation, read by the server and by the pages, and it gives exactly what it gave; a test holds that.
- **The row then says**, in a sentence, which payee or which of the estate's own wallets the sender is shown alike to, and that the two addresses are different: "Possible imitation: the sender’s address is shown alike to the address of your payee Riverside Holdings. Both are shown as 0x344364…25b2a7, and the two addresses are different: the sender’s is … and the other is …. Compare the whole address before you pay or name anybody from this row."
- **It applies in both lists. It refuses nothing and changes no list.**
- **It is computed when the list is read**, from the payees and the addresses as they stand then.

**What it costs for a page of rows, and how it is held to that.** Two reads of the estate's own register for one page, whatever the page holds: one of its payees' addresses, and the one of its own wallets the page already makes for the name of the wallet a row arrived at (with one of its agents' wallets). Then, for each row, one look in an index keyed by what an address is shown as. Nothing is asked of the database for a row. The cost grows with the estate's own register of payees and wallets, which no stranger can add to, and not with the rows. **A test holds it**: through a database that is listened to, the statements a page of one row asks and the statements a page of forty rows asks are the same, one for one; one of them names the payees' addresses; and a page is five statements in all (its rows, the estate's wallets, its agents' wallets, its payees' addresses, and the count of Spam).

### Group 4. The page (commit `c6244a7`)

- **One new screen, "Incoming transfers"** (`apps/web/src/screens/IncomingTransfers.tsx`, at `/incoming-transfers`), reached from where the deposits are reached: beside Payees in the navigation, and by a link in the Payees screen's list of transfers in.
- **Two lists by name, Arrived and Spam**, as two buttons that say which is open, and **the count of the Spam list beside its name at all times**, whichever list is open: "Spam (12)", "Spam (more than 1,000)". The page keeps the last count the server gave while another list or page is read.
- **A row carries no link.** The transaction, the contract and the sender are plain text, in full. Nothing on a row is an anchor, and nothing on a row leaves AER 360. The one control a row may carry is a person's own act.
- **The two acts** are offered to an author or an approver and to nobody else: "Mark as spam" on a row of Arrived, "Mark as not spam" on a row of Spam, each with its one sentence beside the list it is offered on, saying what it changes and what it does not. The server judges the standing again at the press.
- **An unlisted token is offered nowhere a payment is entered.** Nothing is built for it. A test holds it where the payment's assets are offered (`networksOffered`, which `GET /v1/workspace/networks` answers and Enter payments reads): the assets are the same before such a token arrives, after it arrives and after a person marks it not spam, and each network offers its own coin and the stablecoins the estate's table lists there and nothing else.
- **The words** follow the repository's rules: every sentence the page puts outside its help is in the register of sentences (`test/onthepage.register.ts`); what the lists are, why nothing a token says is shown, what a possible imitation is and who may move a transfer are behind "Help with this"; no sentence says "funds", "spent" or a builder's word; and what moves is called digital assets, never money.

### Group 5. The record and the manual (this commit)

- This file. `docs/specs/aer360-watch-1-incoming-token-transfers.md` gains a last section, "Stood on by Spec AER360-SPAM-1", and ten of its lines that said no page shows what arrives, or that the filter was a later spec's, carry their correction where they stand. `CHANGELOG.md` has a new entry at its head.
- **The Client Manual is edition 0.27**, of 14 December 2026, by the repository's own rule: the figure moves by one when a chapter changes, and chapter 18 says what changed. Chapter 6 gains "Incoming transfers", directly after Payees, in the page's own words. Reference B gains the three refusals of the act, verbatim, under "Incoming transfers". Chapter 18 states the edition and its note. The questions did not move: the edition describes catalog version 22, as 0.26 does and 0.25 did. (Built as edition 0.26, while main stood at 0.25. Main's edition 0.26 is Spec AER360-CLOSE-1's; joined with main, this one is the edition after it. See "Joined with main by Spec AER360-SPAM-2", at the end of this file.)

## The floor that is not built, and why

The owner's list says "a token the estate lists, above a small floor, is shown as a deposit". A floor is a figure that decides what a client's own money is called. By the Standing Law it is the client's answer to a question and never a figure in code: "no defaults, no habits, no floors. Where a recurring judgment has no question behind it, the cure is adding the question to the questionnaire, never a rule in code." The question is a later specification's, AER360-SPAM-2. Until it is asked, every arriving transfer of a token the estate lists is a deposit, as before, stands in Arrived, and a person sets a small one aside by hand (group 2). No figure below which a transfer is called anything exists in this work, and the manual says so in a sentence.

## Where the code would not allow the brief as written

Nothing in the code disagreed with the brief's ruling. Five things the repository's own way requires are in files the fence does not name, and one existing suite had to move with the new migration. Each is the smallest thing found.

1. **"Each with its words in the table the Actions page reads, by the repository's own way of adding a kind."** The repository's way is two files: the closed vocabulary of the trail, `AUDIT_ACTIONS` in `apps/server/src/services/audit.ts`, and the table of words, which the server's suite holds against it key for key. A kind in the table alone fails that suite, and a kind the vocabulary lacks cannot be written. Both gained the two kinds.
2. **"Each says what happened, in its own code and sentence."** The refusals' vocabulary is closed in `packages/shared/src/refusals.ts` ("Adding a case means adding it here, in the open"), and a code's status is decided in `apps/server/src/http.ts`. Three codes are added there.
3. **"Its place in the navigation."** The navigation is the shared package's (`SCREENS` and `SIDEBAR`, `packages/shared/src/explain.ts`), which the shell renders and the concierge explains from; `App.tsx` holds the route and the emblem. The screen is added in both, and to the suites that hold the sidebar (`explain.test.ts`, `app.test.tsx`, `emblems.test.tsx`).
4. **"One new route file."** A route is registered in `apps/server/src/routes/index.ts`: two lines.
5. **"The Client Manual says what the page says, by the repository's own rule for its edition."** The edition is `MANUAL_VERSION` in `apps/server/src/library/corpus.ts`, and `library/manual.test.ts` holds chapter 18 to it. Both moved to 0.27 (to 0.26 as built; see the end of this file).
6. **Migration 0057 follows 0056, and one test of the watcher's held that 0056 was the journal's last file.** `services/incomingwatch.migration.test.ts`, in the test of the journal's clock, read the last two rows of the migrator's ledger. It now reads the two rows where they stand. The watcher is not touched.
7. **The suites' harness** (`test/harness.ts`, which is not a test) gains the new table in its truncation list, as the watcher's builder added its two.

And one thing of the brief's own words. **"A row that is held … refused as not this estate's to mark yet"** and **"a row that is not this estate's, or is no row: one refusal for both, so that nothing says another estate's row exists."** A held row names no estate. To say "held" to any caller who names its id would say that a row exists which may come to be another estate's. So the held refusal is said to an estate that itself holds the address the row arrived at, on that network, and to no other; to any other estate a held row is the one refusal for a row that is not theirs (decision 10).

## Decisions taken without an answer

No question was asked of the owner. Each of these was taken inside the brief, as the most reasonable route found, and each is the owner's to overturn.

**On the two lists.**

1. **LOUDLY: a token is listed where the watcher recorded it as known, OR where the estate's table names its contract now.** The brief's group is "the two lists, read from what the watcher recorded", and its rule is "a token the estate lists". `token_known` is what made a deposit of a row, so a row with a deposit is always in Arrived by it. The table as it stands is added so that a token the estate comes to list by a deploy is not said to be "a token this estate does not list": its earlier rows stand in Arrived, named by the table, with no deposit ("No transfer in is recorded from it."). No deposit is made of them by this: the past is not read, as the watcher's record says.
2. **A listed token whose contract the table no longer names** (struck by a deploy) is named by the asset its deposit was recorded under, which is the estate's own word. Where it has no deposit either, it is shown as "a token this estate listed when it arrived and does not list now", with its contract and the raw figure.
3. **The ceiling of the count is 1,000; a page is 25 rows, and at most 100.** Constants of the shared package. The ceiling bounds a read and decides nothing of any transfer.
4. **`list` must be named.** A read that names no list, or another word, is `REQUEST_MALFORMED`, naming the field. No list is the default.
5. **The deposit a row became** is the one the watcher recorded from that log (the same estate, network, transaction and log index), read through the deposits' index. And where the same transfer was reported by hand before the watcher read it, so that the watcher recorded no second deposit, the by-hand deposit is named: by the watcher's own test (the same transaction, to the same address, of the same amount; the asset is not compared). One more read, and only for a page that holds a row of a listed token with no deposit of its own log.
6. **The wallet a row arrived at is named** by the estate's own name for it, or "the wallet of the agent …" for an agent's wallet. The brief asks for "the wallet it arrived at"; the address alone names no wallet to a person.

**On the mark.**

7. **LOUDLY: a press that would move nothing writes nothing, whether the row stands where it stands by a mark or by the rule.** The brief says "a mark that already stands is answered as it stands, with no new row on the trail". An unlisted token marked spam, which already stands in Spam by the rule, is answered the same way: no mark is written and nothing is added to the trail, since "what it changes" is "which of the two lists the row stands in", and it changed nothing. If the owner wants a person to be able to confirm a row where the rule put it, with a row on the trail, that is one condition.
8. **LOUDLY: the marks' table names the transfer by its id and is held to the watcher's table by no foreign key.** A foreign key would make every `TRUNCATE incoming_token_transfers` in the watcher's fourteen suites fail unless each named this table too, and the watcher's suites are not this spec's to change. A mark is written only by the one act, in the transaction that has just read the row, and no road deletes a row of the watcher's.
9. **The table carries `workspace_id` and one index**, beyond the four things the brief names. An assigned row never changes its estate. It is there so that the deposits' register finds an estate's deposits in Spam through that estate's own marks, and never by reading every estate's.
10. **The held refusal is said only to an estate that itself holds the row's address** (above). An estate that is not active cannot ask, so of the three reasons two can be said: the wallet is not active, and two estates claim the address.
11. **An id that is no id of a row names no row**: the one refusal, `INCOMING_TRANSFER_NOT_FOUND`, and not a malformed request.
12. **The two kinds** are in the group "Payees and addresses", where the sender of a deposit is named, as acts that end. They show the network, the transaction, and the list the row was moved from and to. They name no subject the Actions page reads a name from: the row's own id is the row's subject.
13. **One act at a time on one row**: the transaction takes a lock on the row's id (`pg_advisory_xact_lock`), as `recordDeposit` does for a transaction's hash. It touches no row of the watcher's.
14. **Only the register's read leaves a deposit out.** `GET /v1/deposits` leaves out the deposits that stand in Spam and counts them. The accountant's register of deposits (`/v1/export/deposits`), the month's received figure and every report count them as before: "every balance and total that counts it stand as they were". So a deposit in Spam is in the accountant's file and not in the Payees list. If the owner wants the file to say which stand in Spam, that is a column.
15. **`GET /v1/deposits` gains `inSpam`** beside `deposits`: `{ count, sentence }`. The sentence is the shared package's: "1 transfer in stands in the Spam list and is not shown here. It is still counted in every balance and total that counted it." Where every transfer in stands in Spam, the Payees screen shows that sentence and no longer says "No transfers in recorded yet."

**On the imitation.**

16. **LOUDLY: the two addresses are compared in one casing.** The watcher keeps a sender as the chain's log gives it, with its checksum's capitals, and a payee's address is kept as it was entered. An address of the networks the watcher reads is the same address in any casing, so the same address in another casing is not "another address", and two different addresses whose shown ends differ only in the casing of a letter are shown alike. Both are put in lower case before `shortAddress` is asked. No figure is added by it.
17. **LOUDLY: a payee's address is every address the register holds for a payee that was not rejected.** A rejected address is one the estate's people refused for that payee. It is no address of the payee's: a sender that is such an address is held against the addresses that stand, as any other sender is, and is marked where it is shown alike to one.
18. **The estate's own addresses** are the custody addresses of every wallet of the estate, whatever its standing and on whatever network, and each of its agents' wallets, one with no network on its row and one the wallet server said has no key behind it among them. Wider than the watcher's own filter, on purpose: a sender that is any address the estate's rows name is the estate's own and is not an imitation of it.
19. **Networks are not compared.** A sender on one network shown alike to a payee's address on another is marked: an address of these networks is the same on each.
20. **Where a sender is shown alike to several**, the row names one: a payee before a wallet of the estate's own, in the order the register gives them.

**On the page.**

21. **The page opens on Arrived**, and Spam's count is beside its name from the first answer. Before the first answer it reads "Spam (reading the count…)".
22. **The sentence of an act stands once, beside the list the act is offered on**, and not on every row: "Mark as spam …" over Arrived, "Mark as not spam …" over Spam.
23. **The page takes the standing from the session**, as the People page does, to decide whether to offer the acts. The server judges it again.
24. **Addresses and the transaction are shown in full.** "Plain text that can be read and copied": a shortened address cannot be compared, and comparing is what a possible imitation asks of a person.
25. **The network is shown by the name the register stores**, as the Payees screen shows it.
26. **The screen wears the Payees' emblem.** The founder's twelve drawings are final and none was drawn for it, as for Runs, Holdings and Actions.
27. **It is shown in the navigation to anyone who may read the estate**, directly beside Payees.

**On the manual and the work.**

28. **The manual is edition 0.27** (0.26 as built; see the end of this file), and its note says the questions did not move. Two phrases of the note of 0.25 that said "this edition" of that edition say "that edition" now, as the builder of 0.25 reworded the note of 0.24.
29. **The words and the shapes are one new file of the shared package**, `incomingtransfers.ts`, beside `shortaddress.ts`: the fence names the shared package for `shortAddress` and for the kinds, and the page and the server must say one row one way.
30. **What moves is called digital assets, never money**, in every sentence of this work, by the Payees screen's own rule. The brief's sentence "the chain holds that money whatever it is called" is said as "the chain holds those digital assets whatever the transfer is called".
31. **The comments of `services/incomingwatch.ts` that say "no page shows it" are left**: the file is outside the fence. The one in `db/schema.ts`, which is inside it, is corrected.
32. **No suite of the migration's own.** 0057 is applied by the suites' global setup on this branch's test database, after 0056, and every suite of group 2 stands on it. It was not changed after it was written, so one test database served every group.
33. **The branch was checked out and the dependencies installed** in a working folder that stood on main.
34. **Three calls were refused at the doorway and none was run another way.** One held a group in brackets; one held a pattern the doorway read as an expansion; one used a program the doorway does not read to print lines of a file. The owner's line said to write each again plainly, and each was: the commands one to a line, the pattern without the sign, and the file read with the builder's own tool.
35. **The suites that stand on built contracts were not tried another way.**

## The tests

**The brief's tests, and where each is held.**

| The brief's test | Where |
| --- | --- |
| The two lists by the rule: a listed token from outside stands in Arrived with its deposit named; an unlisted token stands in Spam; the estate's own move stands in neither; a held row stands in neither; another estate's rows are never read. | `routes/incomingtransfers.test.ts`, 1, first: six transfers through the watcher itself, two estates. And 1, second: the name from the estate's table, a transfer of no amount, and a token the table names now. |
| The count of Spam is in the answer of both lists, and above the ceiling says "more than". | `routes/incomingtransfers.test.ts`, 2: three rows, then 1,007. And `packages/shared/src/incomingtransfers.test.ts`. |
| Nothing a token says of itself is in any answer: a token whose contract would give a name is shown by the words above (the suites' own emitter). | `routes/incomingtransfers.test.ts`, 3: the emitter answers "USDC Reward: claim your prize at prize.example" to anybody who asks; no answer holds a word of it, no door is asked on the read, and a row's keys are listed. |
| A mark: an author marks a deposit spam … Marked again … Marked not spam … | `routes/incomingtransfers.mark.test.ts`, 1, first. The deposit's row, its valuation, the month's received figure and the accountant's register of deposits are read before and after and are equal. And 1, second: a deposit reported by hand before the watcher read it. |
| A mark: an unlisted token marked not spam stands in Arrived and is in no balance. | `routes/incomingtransfers.mark.test.ts`, 2. |
| Each refusal above, by its sentence. | `routes/incomingtransfers.mark.test.ts`, 3, both tests; and `routes/incomingtransfers.test.ts`, 4 and 5, for the read. |
| The imitation: a sender that differs from a payee's address and is shortened to the same words is marked, naming the payee; the payee's own address is not; an address that shares one end only is not. | `routes/incomingtransfers.imitation.test.ts`, 1. And 2: one of the estate's own wallets, a rejected address, another estate's payees. 3: it refuses nothing and changes no list. 4: what it costs. And `packages/shared/src/incomingtransfers.test.ts`. |
| The page: the two lists, the count always shown, no anchor and no button that leaves AER 360 on any row, the acts offered by role. | `apps/web/src/screens/incomingtransfers.test.tsx`, 1 to 6. And `screens/transfersinspam.test.tsx`, for the Payees screen. |
| An unlisted token is offered nowhere a payment is entered. | `routes/incomingtransfers.mark.test.ts`, 4. |
| Every existing suite passes. | "The phases run", below. |

**The new suites.**

| Suite | Tests |
| --- | --- |
| `apps/server/src/routes/incomingtransfers.test.ts` | 6 |
| `apps/server/src/routes/incomingtransfers.mark.test.ts` | 6 |
| `apps/server/src/routes/incomingtransfers.imitation.test.ts` | 4 |
| `packages/shared/src/incomingtransfers.test.ts` | 7 |
| `apps/web/src/screens/incomingtransfers.test.tsx` | 12 |
| `apps/web/src/screens/transfersinspam.test.tsx` | 3 |

And one test added to each of `packages/shared/src/explain.test.ts` (the room in the navigation) and `apps/server/src/library/manual.test.ts` (chapter 6 and Reference B).

**Red at `36561069`: not run, and what stands in its place** ("Read this first", 5). At that commit there is no `GET /v1/incoming-transfers` and no `POST …/mark`; no table `incoming_transfer_marks`; no kind of the trail and no refusal code of these names; no `shortAddress`, `shownAlike` or any word of the lists in the shared package; and no screen. Every new suite imports one of them, so none loads there. **Found red in the building, by a run**: the first run of group 1's suite failed where a row of an unlisted token named a deposit, a fault of the read's own first writing (a column written bare inside an inner question was read as the deposit's own), which the test of the rule caught and which is repaired; and the first run of group 2's suite failed where an unmarked row of an unlisted token fell out of both lists, a comparison with an absent mark that answered "unknown", caught by group 1's tests and repaired.

**Existing tests changed, each named, and why.** None is skipped, deleted or weakened.

`apps/server/src/services/incomingwatch.migration.test.ts`.

1. "its journal clock is not the one the journal’s habit gives a 0056, so a database on which another branch’s 0056 was applied first, at that clock, still takes this one": one assertion. It read the last two rows of the migrator's ledger and held them to the other branch's clock and 0056's, which held that 0056 was the journal's last file. Migration 0057 follows it, so the two rows are read where they stand in the ledger. What it holds is unchanged.

`apps/server/src/library/manual.test.ts`. The manual's edition moved from 0.25 to 0.27: to 0.26 as this spec was built, and to 0.27 when it was joined with main, whose own edition 0.26 is Spec AER360-CLOSE-1's. Each test below is said as it stands since the join; on main, before the join, each of 2, 3, 4 and 6 held 26 and "0.26" by Spec AER360-CLOSE-1 (the end of this file).

2. "version 0.25 describes catalog version 22, …" is now "version 0.27 describes catalog version 22, …": it asserts 27 and "0.27". The catalog figures it holds are unchanged.
3. "the manual states "version 0.25" and every earlier edition in the same form, …" is now "… "version 0.27" …": the sentence it holds is "This is version 0.27 of the Client Manual, of 14 December 2026."
4. "chapter 10 says what the forms now ask and show: …": it held `MANUAL_VERSION_WRITTEN` to "0.25", and holds it to "0.27".
5. "the last chapter says the edition and the catalog version it describes, …": one sentence of the note of 0.25 it holds says "until that edition" where it said "until this edition", and it holds eleven sentences of the note of 0.27.
6. Three tests that end by holding `MANUAL_VERSION` to 25 hold it to 27: "Reference B carries the refusals of the security reading of 10 November 2026 verbatim: …", "Reference B and the edition’s note carry what the readings of 12 November 2026 changed for a reader: …", and "the edition’s note says what the security reading of 12 November 2026 changed for a reader".

`apps/web/src/app.test.tsx`.

7. "carries the banner on …", by its list of routes, and "renders each entry’s label and path out of the table, never its own copy", by its list of the sidebar: each list gains Incoming transfers, beside Payees.

`apps/web/src/emblems.test.tsx`.

8. Its lists of the sidebar's entries, of the rooms that share a mark, and of the screens gain Incoming transfers, wearing the Payees' mark. "renders one emblem per entry, and fourteen in the whole sidebar" is now "… fifteen …", and "covers all fourteen screens …" is now "covers all fifteen screens …" and holds 15. The test of the mapping holds that Incoming transfers wears the Payees' mark.

And two files that are no tests: `apps/web/src/test/onthepage.register.ts` gains the new screen and its sentences, and two sentences of the Payees screen; `apps/server/src/test/harness.ts` gains the new table in its truncation list.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command. The server's suites were run whole on `c6244a7`, the code of group 4, against `aeraccounts_test_spam1a`, a test database of this branch's own, named by `TEST_DATABASE_NAME` with no credential on the command, made and migrated by the suites' global setup; the shared test database was not used. After group 5, which changes the manual's chapters, its figure, one suite of the library and one comment of the schema, the library's suites, this work's own suites, the type check, lint and the build were run again.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | "Done in 3.37s." |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | "0 errors", 5 warnings, none in a file of this work. |
| `node_modules/.bin/tsc --noEmit -p` for the server, the web, `packages/shared` and `packages/solana` | Nothing: no error in any of the four. |
| `TEST_DATABASE_NAME=aeraccounts_test_spam1a node_modules/.bin/vitest run --root apps/server`, in nine runs that together name every test file once | **216 suites: 206 passed, 10 failed before their first test. 3,866 tests passed; 108 did not run; no test failed that did not pass when its suite was run again by itself.** |
| `node_modules/.bin/vitest run --root packages/shared` | "Test Files 36 passed (36)", "Tests 665 passed (665)". |
| `node_modules/.bin/vitest run --root packages/solana` | "Test Files 4 passed (4)", "Tests 39 passed (39)". |
| `node_modules/.bin/vitest run --root apps/web` | "Test Files 52 passed (52)", "Tests 874 passed (874)". |
| `yarn build` | "Done in 11.71s.", all four workspaces. |
| On the finished work, after group 5: this work's three suites of the server, the library's five with `routes/library.test.ts`, the watcher's migration suite, the boot check's and the table of words' | "Test Files 12 passed (12)", "Tests 158 passed (158)". |

**The nine runs of the server's suites**, one after another and never two at once, each naming its files by how their paths begin:

| Run | Files | What it printed |
| --- | --- | --- |
| `src/routes/` a to c | 33 | 33 passed; 653 tests passed. |
| `src/routes/` d to o, this work's three among them | 19 | 18 passed, 1 failed; 399 passed, 9 did not run. |
| `src/routes/` p to w | 22 | 21 passed, 1 failed; 266 passed, 4 failed: the collision, below. Run again by itself, `routes/principals.test.ts`: 13 passed. |
| `src/services/` a to e | 32 | 30 passed, 2 failed; 736 passed, 24 did not run. |
| `src/services/` f to q, the watcher's fourteen among them | 35 | 34 passed, 1 failed; 670 passed, 10 did not run. |
| `src/services/` r, the recovery's own among them | 15 | 14 passed, 1 failed; 287 passed, 9 did not run. |
| `src/services/` s, to `spec1…` | 22 | 19 passed, 3 failed; 248 passed, 33 did not run. |
| `src/services/` the rest of s, and t to w | 22 | 20 passed, 2 failed; 367 passed, 23 did not run. |
| `src/library/`, `src/test/`, `src/db/` and the server's own folder | 16 | 16 passed; 236 passed. |

**The collision of the answer stores, counted: two suites, each once.**

- `routes/principals.test.ts`, in the run of `src/routes/` p to w: four tests failed, three with "INTERVIEW_NOT_FOUND: No such interview." and one on a read that came back without its interview. Run again by itself, unchanged: 13 passed.
- `routes/concierge.test.ts`, in a run of group 4 beside the guide's and the library's suites: one test failed at its set-up, a 400 where an agent's change is applied. Run again by itself, unchanged: 48 passed. It passed in the whole run above too.

Neither test and no line of the product was changed for either.

**And one of the pages' suites, once.** `apps/web/src/screens/holdings.test.tsx` failed one test in one whole run of the pages' suites, at a heading it looks for directly after the page's first; it passed in the run before and in every run after, unchanged. No file of the Holdings page is touched by this work.

**What did not run, exactly.**

- **`forge build` and `forge test`**: refused to a builder at the doorway, and not asked for. The phase "contracts" of the gate did not run.
- **Ten suites of the server, 108 tests, each failing before its first test at the fixture token's own `forge build`**: `routes/dashboard.test.ts` (9), `services/ceilingsroad.test.ts` (3), `services/execution.test.ts` (21), `services/gasroads.walk.test.ts` (10), `services/runroad.test.ts` (9), `services/spec110a.pay.test.ts` (10), `services/spec110b.approve.test.ts` (4), `services/spec117.sandbox.test.ts` (19), `services/specone1b.limit.test.ts` (19), `services/specplain2.limits.test.ts` (4). Nothing of this work is in their path to that build. The route `GET /v1/dashboard` itself is read by this work's own suite, for the month's received figure.
- **`yarn lint` and `yarn test`** by those names: each phase was run in the brief's other form.
- **`./ci.sh` as one command**, with its preflight, its secret scan and its money-path scan.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

1. **The floor.** The question to the client, and what a transfer below the client's figure is called: Spec AER360-SPAM-2. Until then the dust of a listed token is a deposit each time and stands in Arrived, and a person moves it to Spam one row at a time.
2. **Migration 0057's number and clock.** Its journal clock is of 14 December 2026, later than 0056's. The other builder's branch (the nightly close) may bring a migration of its own; whichever merges second is renumbered with a later clock, as the watcher's record says of 0056. **The boot check of the watcher's tables does not ask for this one**: on a database where the migrator passed 0057 over, the server starts and the two roads of this spec fail at their first use. Adding the table to that check is `db/watcherschema.ts`, outside this spec's fence.
3. **Decisions 1, 7, 8, 14, 16 and 17**, each as written: what "listed" is; a press that moves nothing; no foreign key; the accountant's file still lists a deposit that stands in Spam; the one casing; a rejected address.
4. **The builder's figures**: the ceiling of the count, 1,000; a page of 25, and at most 100.
5. **The Spam list is no full record of what strangers sent.** The watcher keeps at most a hundred rows a day of unlisted tokens for one address, and none for an address that is held; the rest are counted for the network and are on the officer's answer, not on this page.
6. **The scale of the two reads.** A page sorts the estate's own rows by when their blocks were mined; the watcher's table has no index in that order, and none is added, since the table is the watcher's. It is right for the estates of today. So is the read of the estate's payees' addresses for each page.
7. **A mark does not age.** A row marked not spam stays in Arrived, and a row marked spam in Spam, until a person marks it again. A deposit marked not spam after being marked spam keeps a mark that says "not spam", with who and when.
8. **No rule marks a row but the one rule and a person.** A possible imitation is said and moves nothing: the owner's list says "is marked as a possible imitation", and the brief rules that it changes no list.
9. **Seen while building, and outside the fence: `GET /v1/counterparties` very likely answers `matchedDeposits` as 0 for every sender.** Its count is an inner question that names the outer row's `id` bare, in the same construction that failed in this work's own first run (a bare column inside the inner question is read as the inner table's own). Read in the code, not run. `routes/counterparties.ts` is inside the fence only for the register's read.
10. **Two comments outside the fence**: the four of `services/incomingwatch.ts` that say "no page shows it", and the head of `routes/counterparties.ts`, which still says nothing watches the chain.
11. **The manual describes catalog version 22 still**, two behind the live catalog, as edition 0.25 left it. This spec moved no question.
12. **The description of the pull request**, which a builder cannot edit once it is open: it is opened once, from `pr-body.md`, when every group is pushed.
13. **The whole gate on the owner's machine**, with the contracts and the ten suites that stand on them.

---

# Joined with main by Spec AER360-SPAM-2

**The Spam list, joined with main. One merge commit, and one commit after it. Nothing is built, nothing either side left is repaired, and no behaviour of either side is changed.** Branch `feat/aer360-spam-2-joined-with-main`, which the session made at `4ad7f892`, the last commit of this spec (pull request 172), with no commit of its own. Written 14 December 2026. One pull request, opened by the builder at the end and never merged by it; it carries every commit of pull request 172 unchanged, and pull request 172 is closed by its merge. The brief is the law and this section is the record of how it was carried out.

## Why

Main moved after this spec was built. It stands at `a32f77ab` (pull request 174, shipped on 14 December 2026 as version 0.174) and holds two things this spec was built without: Spec AER360-CLOSE-1 (the nightly close reads a wallet network by network) and Spec AER360-WATCH-9 (the watcher of incoming transfers watches the networks the clients selected, and no other, where before it watched every network the deployment reads through two doors). The two sides last agreed at `36561069` (pull request 171).

## The two commits

| Commit | What |
| --- | --- |
| `f7c0a05f` | The merge: `git fetch origin`, then `git merge origin/main`, once. Its parents are `4ad7f892` and `a32f77ab`. It settles the five files the join stopped on, and changes with them the one other test that holds the edition's number and this file's own figures of its edition. |
| The commit after it | The set-up of this spec's three suites of the server, which must follow the join (below, "What of main breaks something of this spec"), and this record. The record names the merge commit, so it could not be in it. |

No history is rewritten: no rebase, no forced push, no squash. Nothing was committed to main.

## What the session found by a trial join, each verified

- **The join stopped on five files, and on nothing else.** True, exactly those five: `CHANGELOG.md` (one place), `apps/server/src/library/articles/manual/18-where-to-get-help.md` (one place), `apps/server/src/library/corpus.ts` (one place), `apps/server/src/library/manual.test.ts` (six places), `docs/specs/aer360-watch-1-incoming-token-transfers.md` (two places).
- **The cause of the three files of the manual is one.** True. Each side made the Client Manual's next edition and called it version 26, written 0.26: main's is the close's, this branch's was the Spam list's.
- **Chapter 6 and `db/schema.ts` were changed by both and joined without a stop.** True, and each was read after the join. Chapter 6 holds main's two paragraphs under Consolidation and this spec's section Incoming transfers, each whole, main's first: they stand in two sections and do not meet. `db/schema.ts` holds main's four lines on `beganAtBlock` and this spec's table `incomingTransferMarks` with its corrected comment, each whole.
- **Main brought no migration beyond 0056.** True: main's folder of migrations ends at `0056_tokens_seen_arriving.sql`, and its journal at entry 56. **Migration 0057 is this spec's, untouched**, and the journal's entry 57 is as it was.
- **Reference B** (`17-references.md`) was not changed by main, so this spec's three refusals stand there as they stood.

## Each file the join stopped on, and how it was settled

| File | How | Rule |
| --- | --- | --- |
| `CHANGELOG.md` | Every entry stands whole: this spec's entry at the head, then main's two (Spec AER360-WATCH-9, with its answer to the security reading, and Spec AER360-CLOSE-1). In this spec's entry three things are changed: the edition is 0.27, with a sentence saying it was built as 0.26; the pointer to the watcher's entry (below, "What this spec says of the watcher"); and one line is added at its foot, which records the join. | 3, 2, 5 |
| Chapter 18 | "This is version 0.27 of the Client Manual, of 14 December 2026." The note "What changed in version 0.26." is main's, the close's, word for word as main has it. This spec's note is "What changed in version 0.27." and not one other word of it is changed. Both stand whole. | 1, 2, 3 |
| `library/corpus.ts` | The comment that tells the editions: "Version 26, written 0.26 … (Spec AER360-CLOSE-1 …)" is main's, as main wrote it, and after it "Version 27, written 0.27, of 14 December 2026 (Spec AER360-SPAM-1 …; built as version 26 while version 25 stood on main, and brought to main's version 26 by Spec AER360-SPAM-2, a merge, where it takes the next figure), describes catalog version 22 still, exactly as edition 0.26 does", in the words the comment already uses of an earlier edition that met main the same way. `MANUAL_VERSION` is 27, and the comment on `MANUAL_VERSION_WRITTEN` says "0.27". | 1, 2 |
| `library/manual.test.ts` | Six places, each a comment that tells what a test held before, over an assertion both sides had changed alike. In each, main's comment stands first, as main wrote it, and this spec's follows, saying what is now true. The assertions are below. | 1, 2, 4 |
| The watcher's record | Two places. Under "What is not built": main's new line, "A network no client has selected", stands first, and the line "Any page, any filter …" follows with this spec's correction where it stood. At the end: main's two sections, "Changed by Spec AER360-WATCH-9" and "Answered: the security reading of pull request 174 at `1be6d44`", stand first, whole; this spec's section, "Stood on by Spec AER360-SPAM-1", stands after them, word for word, with one paragraph added at its foot, which records the join. | 3, 5 |

## The manual's edition

- **Edition 0.26 is main's**: Spec AER360-CLOSE-1's, of 14 December 2026. Its sentences in chapters 6 and 18, its line in the corpus's comment and its own test at the foot of `manual.test.ts` are as main has them, to the letter.
- **Edition 0.27 is this spec's**, of 14 December 2026. It says everything this spec's edition said of the Spam list and nothing more. It describes the same catalog version edition 0.26 does, version 22, with the same two questions given as version 24 words them: the questions have not moved.
- **The manual's own account names both in order**: in the corpus's comment, which runs from the oldest edition to the newest, 0.26 the close and then 0.27 the Spam list; in chapter 18, which runs from the newest to the oldest, the note of 0.27 and under it the note of 0.26 (decision 3, below).
- **Two phrases of the note of 0.25** say "that edition" where main's chapter says "this edition". That is this spec's own rewording, of its decision 28. Main did not touch those lines, so the join took it without a stop. It is true of edition 0.27 as it was of this spec's 0.26.

## Each test changed, and why

**None is removed, none is skipped, and no assertion is changed but those that hold the edition's number.** They were found by reading, because no suite of the server could run (decision 2): the server, the pages and the packages were searched for `MANUAL_VERSION`, `MANUAL_VERSION_WRITTEN`, `manualVersionWritten`, "0.26", "This is version", "What changed in" and the chapter's own file name, and every test that reads chapter 18 was read whole. Only `library/manual.test.ts` reads chapter 18, and only it and `services/specplain2.personlimit.test.ts` hold the edition's number.

`apps/server/src/library/manual.test.ts`:

| Test | Before, on both sides | After |
| --- | --- | --- |
| "version 0.26 describes catalog version 22, with two questions given as version 24 words them; …" | `expect(MANUAL_VERSION).toBe(26);` and `expect(MANUAL_VERSION_WRITTEN).toBe('0.26');` | The name says "version 0.27 …"; `expect(MANUAL_VERSION).toBe(27);` and `expect(MANUAL_VERSION_WRITTEN).toBe('0.27');` |
| "the manual states "version 0.26" and every earlier edition in the same form, …" | `expect(edition).toContain('This is version 0.26 of the Client Manual, of 14 December 2026.');` | The name says "version 0.27"; `expect(edition).toContain('This is version 0.27 of the Client Manual, of 14 December 2026.');` |
| "chapter 10 says what the forms now ask and show: …" | `expect(MANUAL_VERSION_WRITTEN).toBe('0.26');` | `expect(MANUAL_VERSION_WRITTEN).toBe('0.27');` |
| "the last chapter says the edition and the catalog version it describes, …", in the eleven sentences this spec added of its own note, the first of them (this branch's side only) | `'What changed in version 0.26',` | `'What changed in version 0.27',` The ten other sentences are as they were. |
| "Reference B carries the refusals of the security reading of 10 November 2026 verbatim: …" | `expect(MANUAL_VERSION).toBe(26);` | `expect(MANUAL_VERSION).toBe(27);` |
| "Reference B and the edition’s note carry what the readings of 12 November 2026 changed for a reader: …" | `expect(MANUAL_VERSION).toBe(26);` | `expect(MANUAL_VERSION).toBe(27);` |
| "the edition’s note says what the security reading of 12 November 2026 changed for a reader" | `expect(MANUAL_VERSION).toBe(26);` | `expect(MANUAL_VERSION).toBe(27);` |

Main's own test, "Spec AER360-CLOSE-1 — chapter 6 says when Consolidation gives its total, …", which holds the note of 0.26 and that it stands above the note of 0.25, is not changed and is still true by reading. The test that walks every edition the chapter names, from 0.14 to `MANUAL_VERSION`, now asks for the notes of 0.26 and of 0.27, and both are there.

`apps/server/src/services/specplain2.personlimit.test.ts`, which main changed to hold "0.26":

| Test | Before, on main | After |
| --- | --- | --- |
| "THE WORDS FOLLOW THE TRUTH, behind the help: … and the manual at its edition (0.25 then; 0.26 since Spec AER360-CLOSE-1)" | `expect(MANUAL_VERSION_WRITTEN).toBe('0.26');` | The name ends "(0.25 then; 0.26 since Spec AER360-CLOSE-1; 0.27 since Spec AER360-SPAM-1, joined with main by Spec AER360-SPAM-2)"; `expect(MANUAL_VERSION_WRITTEN).toBe('0.27');` |

**Seen in that file, and said: on this branch at `4ad7f892` that assertion held "0.25" while the edition was 26.** Read, not run: by what it holds, that test was false on this branch from group 5 on. This spec's record does not name it; its whole run of the server's suites was made on the commit of group 4, before the edition moved. Main's side of the join brought "0.26", and after the join it holds what is true.

## What this spec says of the watcher, and whether it is true of the watcher main now has

Every word this spec put on a page, in the manual, in its record and in its changelog entry was read for a sentence that says or implies which networks the watcher watches: every network the deployment reads, or a count of them.

**One sentence was changed.**

- `CHANGELOG.md`, this spec's entry. Before: "It stands on the watcher of incoming transfers (the entry below) and touches nothing of it." After: "It stands on the watcher of incoming transfers (the entry of Spec AER360-WATCH-1, below, as the entry of Spec AER360-WATCH-9, directly below this one, changed it: the watcher watches the networks the clients selected, and no other) and touches nothing of it." When it was written the entry below was the watcher's own, which said every network on two doors; after the join the entry below is Spec AER360-WATCH-9's.

**No other such sentence was found: none names a network the watcher watches, and none counts them.** What the page, the manual and the navigation say is "every token transfer seen arriving at one of the estate's addresses" (the help of the page; chapter 6; the note of 0.27; the room's explanation), and what the record says is "every row the watcher assigned" to the estate. Each is as true of the watcher main has as of the watcher this spec was built on: it speaks of what was seen, and says nothing of where the watcher looks.

**Three sentences were read closely and left as written**, each of which gives the reasons the Spam list is no full record of what strangers sent, and none of which names the reason Spec AER360-WATCH-9 adds: item 5 of "What waits on the owner", above; the line "A transfer of a token the estate does not know to an address that is held, and one over the day's bound, are counted and not kept" of this spec's section of the watcher's record; and the last line but one of this spec's changelog entry. They say nothing of which networks are watched, so rule 5 does not change them. What they leave unsaid is said in the paragraph added at the foot of this spec's section of the watcher's record: **what arrives at an estate's address on a network no client has selected is not seen, is no row, and stands in neither list.**

## What of main breaks something of this spec beyond the manual's edition

**Found by reading, and not run. Said at the head of this file, of the pull request's text and of the closing report, as the brief orders.**

- **What.** This spec's three suites of the server, `routes/incomingtransfers.test.ts`, `routes/incomingtransfers.mark.test.ts` and `routes/incomingtransfers.imitation.test.ts`, send their transfers through the watcher itself (`runIncomingWatchPass`), in the set-up the watcher's own suites had at `36561069`: no estate has a written charter. Since Spec AER360-WATCH-9 a pass goes over the networks of the list and no other (`if (!list.watchedInThisPass.has(chain)) continue;`, `services/incomingwatch.ts`), and the list is the networks the estates' written charters record and those the watcher has begun on. Each of the three empties the watcher's rows before each test. So in every test of theirs the list would be empty, the pass would ask no door anything and write no row, and each test that waits for a row would fail at its first read. Main's record says the same of its own: "a suite that writes none now watches nothing".
- **The route taken, the smallest found that keeps both as their own specifications say.** It is main's own route for its thirteen suites of the watcher. The set-up of each of the three gains, as its last two lines, an estate made for that alone, whose written charter records the local chain's network, by the suites' own helper (`estateHasWrittenItsCharter`, `test/agentNetworks.ts`). It is a third estate, as in main's `services/incomingwatch.deposits.test.ts`, and for that suite's reason: an estate that has written its charter is held to its list of networks at its own doors, and these suites' two estates report a transfer in by hand, keep payees and wallets on the local chain and are asked what they are offered, as estates that have written none. So nothing of the two estates the assertions speak of is changed. Every address any estate holds on a network of the list is looked for, whichever estate selected it.
- **What is not changed.** No assertion, in any of the three. No line of the watcher, of the Spam list's service or routes, of the page, or of migration 0057. No test is removed or skipped.
- **What it rests on, since it was not run.** The type check of the server passes with it, and lint. The three set-ups are, line for line, the set-up the watcher's suites `incomingwatch.held.test.ts` and `incomingwatch.deposits.test.ts` had before Spec AER360-WATCH-9, and the lines added are the lines that spec added to the second of them. The watcher's rows are emptied before each test, so in each test the watcher has begun on no network and a network begins at the block it is read to, as it did before the answer to finding 2 of the security reading of pull request 174. The tables these suites read whole (`incoming_token_transfers`, `deposits`, `valuations`, `incoming_transfer_marks`) are written by nothing the third estate does. **Whether the three pass is shown only by the session's run of the gate.**
- **What it brings with it.** These three suites now stand on a charter that must stay written through the suite, as the watcher's do. So they can meet the collision of the answer stores that main's record counts for the watcher's suites: two runs at once on one machine empty each other's interviews.

## Decisions taken without an answer

One question was asked of the owner, and it was answered (decision 2). Each of the others was taken inside the brief, as the most reasonable route found, and each is the owner's to overturn.

1. **LOUDLY: the set-up of this spec's three suites of the server is changed, by reading and without a run** (above). The brief's rule 4 lets a test follow the join only where it holds the edition's number, and bounds it: "Change no other assertion." No assertion is changed. Its rule 6 orders the smallest route where one side breaks the other beyond the manual's edition, and orders that it be said loudly. The other route was to change nothing and to say that the three would fail; it would have left the join failing by what the code plainly does, for the want of two lines main itself wrote for the same cause.
2. **LOUDLY: no suite of the server ran, and the tests that hold the edition's number were found by reading.** The owner was asked, once: the database the suites need is not there, and the brief names no command that starts one. The answer: nobody will start it; go on without the server's suites; say so at the head of the closing report, of the pull request's text and of this file, with the refusal's own words; name every test file that did not run; and, since rule 4 says to find the tests "by running the suites, not by guessing" and they cannot be run, find them by reading and not by guessing, change only the assertions the join itself makes false, and list each with the line before and after.
3. **LOUDLY: in chapter 18 the note of 0.27 stands above the note of 0.26**, though the brief's rule 3 says "main's first where they meet". The chapter runs from the newest edition to the oldest, directly under "This is version 0.27", and main's own test says why: "The note of 0.26 stands above the note of 0.25, as each edition's stands above the one before." Putting main's note first there would have put the note of the older edition above the newer one's, against the chapter's own order. Main's note is word for word what it was. Everywhere else main's words are first: in the corpus's comment, in the comments of the tests, in the watcher's record. If the owner wants main's note first in chapter 18 too, it is two paragraphs exchanged.
4. **Two commits: the merge, and one after it.** The brief allows "at most one further commit if a test must follow the join". The set-up of the three suites is such a test's. This record is in the same commit, since it names the merge commit and so could not be in it.
5. **The pointer in this spec's changelog entry** is reworded under rule 5 (above). It named no network; it pointed at "the entry below", which is no longer the entry it meant.
6. **Words are added in three places to record the join, and nothing is taken away for them**: one line at the foot of this spec's changelog entry; one paragraph at the foot of this spec's section of the watcher's record; and, in `manual.test.ts` and `specplain2.personlimit.test.ts`, the comment that says what a test held before, which is that suite's habit and which an earlier join of two editions kept the same way.
7. **This file's own list of the tests this spec changed for the manual says 27 and "0.27"**, by rule 2 ("the record of this branch"), with a line saying that it is told as the tests stand since the join and what main held.
8. **The name "Spec AER360-SPAM-2".** This file, this spec's section of the watcher's record and its changelog entry call the specification that will ask the client for a floor "Spec AER360-SPAM-2". The join was given that name. Those sentences are left as written, since rule 6 closes them; each of the three files now says, where it records the join, that the join asks no question and builds no floor. The name of the floor's specification is the owner's.
9. **The working folder stood on `main`, not on the branch.** The builder fetched and switched it to the branch (`git checkout`), which stood at `4ad7f892`, before anything was changed. The brief names no command for it and says to work on that branch and no other.
10. **The merge commit's message was given on the command, in six paragraphs.** It was first written to a file under `/tmp`; that call was held at the doorway and nobody answered it in fifteen minutes, so it did not run. The owner's ruling of 30 November 2026 says not to wait on a hold nobody answers.
11. **`yarn lint` and `yarn test` were run in the brief's other form**, by the program under `node_modules/.bin`.
12. **The suites of the close, of the watcher and of the Spam list were not run together in one part**, which the brief orders at least once. They are server's suites, and none could start.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command. Lint, the type check, the pages' suites and the build were run on the tree of the commit after the merge, before this record was written into it; the record is words in two files no program reads. The suites of the shared package and of the Solana package were run on the merge's tree, and no file of theirs is changed after it.

| Phase | What it printed |
| --- | --- |
| `git fetch origin`, then `git merge origin/main`, once | "Automatic merge failed; fix conflicts and then commit the result.", with "CONFLICT (content)" for the five files and for no other. |
| `yarn install --frozen-lockfile` | "Done in 3.47s." |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | "✖ 5 problems (0 errors, 5 warnings)": `services/bitcoin/esplora.ts`, `services/chains.twodoors.test.ts`, `test/aapDouble.ts`, `packages/shared/src/bitcoinfee.ts` and `packages/solana/src/money.ts`, the five both sides' records name, none in a file of this work. |
| `node_modules/.bin/tsc --noEmit -p` for `apps/server`, `apps/web`, `packages/shared` and `packages/solana` | Nothing: no error in any of the four. The server's includes its test files. |
| `TEST_DATABASE_NAME=aeraccounts_test_spam2a node_modules/.bin/vitest run --root apps/server`, with the five suites of the library, `services/specplain2.personlimit.test.ts` and `routes/library.test.ts`; and again with `library/manual.test.ts` alone | **Neither ran.** Both times: "Test Files no tests", "Tests no tests", and "Error: connect ECONNREFUSED 127.0.0.1:55432", raised in the suites' global setup (`src/test/globalSetup.ts`) at its first question of the database. |
| `node_modules/.bin/vitest run --root packages/shared` | "Test Files 36 passed (36)", "Tests 665 passed (665)". |
| `node_modules/.bin/vitest run --root packages/solana` | "Test Files 4 passed (4)", "Tests 39 passed (39)". |
| `node_modules/.bin/vitest run --root apps/web` | "Test Files 52 passed (52)", "Tests 874 passed (874)". |
| `yarn build` | "Done in 11.62s.", all four workspaces. |

The three counts are those of this spec's own record: main's 35 suites and 657 tests of the shared package with this spec's one suite and eight tests, and main's 50 suites and 856 tests of the pages with this spec's two suites and eighteen tests. **The collision of the answer stores was not met**: no suite that could meet it ran.

## What did not run, exactly

- **Every suite of `apps/server`: 220 test files, none of which started.** The cause is one, and is above. Among them are the suites the brief orders run together: the close's (`services/dailyclose.test.ts`, `routes/holdings.test.ts`, `services/consolidation.test.ts`, `services/closeread.test.ts`, `services/stablecointable.test.ts`, `services/holdings.networks.test.ts`), the watcher's (`services/incomingwatch.test.ts` and each of its parts, `services/chains.incomingtransfers.test.ts`), and this spec's (`routes/incomingtransfers.test.ts` and its two parts, and the deposits' register's). The ten suites that stand on built contracts are among the 220; they did not reach their `forge build`.
- **`forge build` and `forge test`**: not asked for, and not tried. The phase "contracts" of the gate did not run.
- **`./ci.sh` as one command**, with its preflight, its secret scan and its money-path scan.

**The 220 test files, each by its name under `apps/server/src`.**

In the server's own folder (7): `abandon-interview.test.ts`, `config.test.ts`, `http.test.ts`, `invite.test.ts`, `seeddemo.test.ts`, `set-sandbox-allowance.test.ts`, `write-charter-ceilings.test.ts`.

In `db/` (1): `watcherschema.test.ts`.

In `library/` (5): `library.test.ts`, `manual.test.ts`, `movementandreports.test.ts`, `secondedition.test.ts`, `specplain2.words.test.ts`.

In `test/` (3): `aapDouble.ceremony.test.ts`, `aapDouble.strict.test.ts`, `testDatabaseName.test.ts`.

In `routes/` (74): `accountsexport.test.ts`, `actions.test.ts`, `aer360.test.ts`, `agentarchive.test.ts`, `agentarchive2.test.ts`, `agentcorner.test.ts`, `agentnet4.test.ts`, `agentnetworks.test.ts`, `agents.test.ts`, `amendment.test.ts`, `approvals.test.ts`, `approvebindsseat.test.ts`, `approvepresssigns.test.ts`, `approverseats.test.ts`, `attachregisterschild.test.ts`, `auth.test.ts`, `billingactivation.test.ts`, `bitcoinheld.test.ts`, `bitcoinsent.test.ts`, `cforeports.test.ts`, `cforeview.test.ts`, `changequorum.test.ts`, `charterapproval.test.ts`, `charterchange.test.ts`, `charterseatswriter.test.ts`, `charterstanding.test.ts`, `claudeconnector.test.ts`, `claudeconnectorcorridor.test.ts`, `cleandoor.test.ts`, `compilerefusal.test.ts`, `completed.test.ts`, `concierge.test.ts`, `consentchecksthescope.test.ts`, `dashboard.test.ts`, `departments.test.ts`, `exports.test.ts`, `fiatvalue.test.ts`, `frontdoor.test.ts`, `gas.test.ts`, `guide.test.ts`, `holdings.test.ts`, `incomingtransfers.imitation.test.ts`, `incomingtransfers.mark.test.ts`, `incomingtransfers.test.ts`, `invite.test.ts`, `invites.test.ts`, `journey.test.ts`, `kyc.test.ts`, `library.test.ts`, `networkdoors.test.ts`, `networks.test.ts`, `owncredential.test.ts`, `payees.test.ts`, `payeevenue.test.ts`, `planfit.test.ts`, `principals.test.ts`, `proposehearsceremony.test.ts`, `quorumexceedsroster.test.ts`, `rehearsal.test.ts`, `releasequorum.test.ts`, `reopenconfirm.test.ts`, `rosterchanges.test.ts`, `rosterdecides.test.ts`, `seatreadsroster.test.ts`, `sets.test.ts`, `spec111a.closedroads.test.ts`, `spec78.test.ts`, `specone1b.bitcoinlimit.test.ts`, `specplain2.choices.test.ts`, `subsidiaries.test.ts`, `transit.test.ts`, `whitelistedreadswhitelisted.test.ts`, `whitelistwait.test.ts`, `writewaitsforapprovals.test.ts`.

In `services/` (130), with its folders `bitcoin/`, `kyc/` and `recovery/`: `aapdoors.test.ts`, `abandonroad.test.ts`, `accountabstraction.test.ts`, `actionwords.test.ts`, `agentchildren.test.ts`, `agentcorridor.test.ts`, `agentlevel.test.ts`, `approvallaw.test.ts`, `approvalwaiting.test.ts`, `billing.test.ts`, `billingactivation.test.ts`, `bitcoin/road.test.ts`, `bitcoin/stoprecord.test.ts`, `browsersetup.test.ts`, `ceilingsroad.test.ts`, `chains.incomingtransfers.test.ts`, `chains.twodoors.test.ts`, `charterceilings.test.ts`, `charterchanges.test.ts`, `closeread.test.ts`, `consolidation.test.ts`, `counterparties.tworoads.test.ts`, `credcrypto.test.ts`, `csvimport.test.ts`, `dailyclose.test.ts`, `derivedreadback.test.ts`, `doorrefusal.test.ts`, `enginedialect.test.ts`, `enginevocabulary.test.ts`, `estatecapacity.test.ts`, `execution.test.ts`, `founderemails.test.ts`, `fundingwallet.test.ts`, `gascreditwording.test.ts`, `gascreditworker.test.ts`, `gasroads.walk.test.ts`, `gateway.test.ts`, `holdings.networks.test.ts`, `housechain.test.ts`, `incomingwatch.blockwrites.test.ts`, `incomingwatch.cutsmaller.test.ts`, `incomingwatch.deposits.test.ts`, `incomingwatch.finalword.test.ts`, `incomingwatch.flood.test.ts`, `incomingwatch.held.test.ts`, `incomingwatch.heldbounded.test.ts`, `incomingwatch.migration.test.ts`, `incomingwatch.onewrite.test.ts`, `incomingwatch.openanswer.test.ts`, `incomingwatch.ownmoves.test.ts`, `incomingwatch.test.ts`, `incomingwatch.thelist.test.ts`, `incomingwatch.thelist.worker.test.ts`, `incomingwatch.tworeads.test.ts`, `incomingwatch.worker.test.ts`, `interviewcrosschecks.test.ts`, `kyc/verifier.test.ts`, `mailer.test.ts`, `mirrorstatus.test.ts`, `movementsexport.volume.test.ts`, `onboarding.test.ts`, `onboardingcompiler.test.ts`, `onboardingwrite.test.ts`, `oneoff.test.ts`, `operatorsweep.test.ts`, `pendingapproval.test.ts`, `periodmeasures.test.ts`, `provisioning.test.ts`, `quorumexceedsroster.test.ts`, `readonlymarks.test.ts`, `recovery/chain.twodoors.test.ts`, `recovery/drill.test.ts`, `recovery/law.test.ts`, `recovery/opening.test.ts`, `recovery/payment.test.ts`, `recovery/unconfirmed.test.ts`, `recovery/watcher.reread.test.ts`, `recovery/watcher.test.ts`, `rehearsal.test.ts`, `rehearsalprobes.test.ts`, `rehearsalreplan.test.ts`, `rehearsalroad.test.ts`, `roles.test.ts`, `runroad.test.ts`, `sandboxrealm.test.ts`, `screenopen.test.ts`, `securitycontactroad.test.ts`, `securitymail.test.ts`, `signinggroup.test.ts`, `sol114.birth.test.ts`, `sol114.csv.test.ts`, `sol114.holdings.test.ts`, `sol114.walk.test.ts`, `spec106.walk.test.ts`, `spec107a.walk.test.ts`, `spec107b.walk.test.ts`, `spec110a.pay.test.ts`, `spec110a.walk.test.ts`, `spec110b.approve.test.ts`, `spec110b.seat.test.ts`, `spec111a.walk.test.ts`, `spec112.boundref.test.ts`, `spec116.amend.test.ts`, `spec117.figures.test.ts`, `spec117.foundersentence.test.ts`, `spec117.sandbox.test.ts`, `spec67.walk.test.ts`, `spec73.walk.test.ts`, `spec90.walk.test.ts`, `spec92.test.ts`, `spec92.walk.test.ts`, `speccat16.test.ts`, `specone1b.limit.test.ts`, `specplain2.catalog.test.ts`, `specplain2.limits.test.ts`, `specplain2.personlimit.test.ts`, `specshort1.catalog.test.ts`, `spendrollups.test.ts`, `stablecointable.test.ts`, `timewindow.test.ts`, `valuation.test.ts`, `valuelock.test.ts`, `venues.test.ts`, `visibility.test.ts`, `walletreport.test.ts`, `walletserver.test.ts`, `walletwing.test.ts`, `whitelistentry.test.ts`, `wordinglaw.test.ts`. That is 129 names. The hundred and thirtieth is a suite of `services/` whose file is named for another company; by the brief's rule that no other company is named, it is not named here. It stands in the folder's order between `closeread.test.ts` and `consolidation.test.ts`, and it did not run either.

## What the doorway refused or held, and what was done

Four calls. None was run another way as a command.

1. **The merge, as first written**, in one command that also wrote its output to a file and printed its own exit code: refused, since the doorway could not read with certainty a command that holds such an expansion. The owner's line said to write it again plainly, and it was: `git merge origin/main`, by itself, once.
2. **The file of the merge commit's message**, under `/tmp`: held, and not answered in fifteen minutes (decision 10). The message was given on the command.
3. **A command that counted the server's test files by folder**, through two programs that rewrite lines: refused by the owner's policy. Not run again. The files were listed by the one command the doorway had already allowed, and counted by reading.
4. **A read of the first lines of one test file of `services/`, whose name is another company's**: refused by the owner's policy, which reads and writes no path of that name. Not run again. It was asked only to learn what the name meant, before the list of the suites that did not run was written; that file is the one the list does not name.

## What waits on the owner

1. **The whole gate on the owner's machine, which is the only run of the server's suites this join has**: the 220 files above, and of them first this spec's three, whose set-up was changed without a run; the two that hold the edition's number; the close's and the watcher's; and all of them together in one part, as the brief orders.
2. **The set-up of the three suites** (decision 1), to be confirmed or overturned.
3. **Chapter 18's order** (decision 3): the note of 0.27 above the note of 0.26.
4. **What a client is told of which networks are watched.** The page and the manual say "every token transfer seen arriving at one of your estate's addresses". Since Spec AER360-WATCH-9 what arrives on a network no client has selected is not seen and stands in neither list, and nothing a client reads on the page or in chapter 6 says so. No sentence there is untrue, so rule 5 changes none; whether one should be added is a new sentence a client reads, which is a new edition of the manual and not this join's. Main's own record leaves the like waiting (item 8 of what waits on the owner under Spec AER360-WATCH-9).
5. **The name of the floor's specification** (decision 8), and the floor itself, which still waits on its question: item 1 of "What waits on the owner", above.
6. **Item 2 of "What waits on the owner", above, is answered by what main brought**: no migration. 0057 keeps its number and its clock. That the boot check of the watcher's tables does not ask for its table still waits.
7. **No finding of either pull request's security reading is repaired here.** Each waits on the owner's ruling.
8. **Pull request 172** is closed by the merge of this one, which carries its every commit unchanged.
9. **The test of `specplain2.personlimit.test.ts` stood false on this spec's branch at `4ad7f892`** (read, not run), unnamed by this spec's record. It is true after the join.

## Answered: the security reading of pull request 175

**The Fleet's security reading of pull request 175 at `75a38ac3ca1daa14c87b9903cd2da90a52dbfeac` found six things: two low and four informational.** Each is answered on the same branch and the same pull request: by a fix with its test, in one commit that names the finding's number, or by the reason it is not a fault. Nothing rebased, nothing forced, no second pull request. Written by Reader's repair 198, a builder the Fleet started to answer that reading. The reading is the material and the owner's correction is the brief; this section is the record of how it was carried out, one part for each finding, each written in the commit that answers it.

The reading says it could open none of the changed files and read the diff alone. Each file it names was read whole in this repair before anything in it was relied on.

**A database answered on this builder's machine**, so the server's suites ran here, which they had not for the join. Every run was made with `TEST_DATABASE_NAME`, on a test database of this repair's own (`aeraccounts_test_repair198`), and none with an address on a command.

### Finding 1 (low): a payee's address that nobody has approved silenced the possible-imitation mark

**Read in `services/incomingtransfers.ts`, and it was as the reading says.** `knownAddressesOf` made one set of every payee's address that was not rejected, with the estate's own, and that one set did two things: a sender was held against it, and a sender that was in it was never marked. The register's standings are four (`WhitelistStatus`: `proposed`, `pending_promotion`, `whitelisted`, `rejected`), which the reading had not read; two of them are an address entered and approved by nobody. So a sender shown alike to a real payee's address was marked until somebody entered that sender's address under a payee, and from then on was not, for every reader, the approver about to decide on that address among them.

**The fix: two sets.** A sender is held against every payee's address that stands, approved or not, and the estate's own, as before. A sender is never marked only where it is an approved payee's address (`whitelisted`) or one of the estate's own. Entering an address is one person's act and approves nothing. Where a sender is shown alike to an approved address and to one that is not approved, the approved one is named, whichever was entered first. It is still one read of the payees' addresses for a page, and the test of the cost holds as it was.

**This changes decision 17, above, in one half.** "A payee's address is every address the register holds for a payee that was not rejected" still says what a sender is held against. It no longer says which senders are never marked: those are the approved, and the estate's own.

**The test**, `routes/incomingtransfers.imitation.test.ts`, 5: two senders, each shown alike to an approved payee's address, are marked; their own addresses are then entered under a payee, one `proposed` and one `pending_promotion`, and both stay marked, for the author and for the approver; a sender shown alike to an address that is not yet approved is marked, as before; a stranger shown alike to both an approved address and an unapproved one is told of the approved one; and once the first sender's address is approved it is a payee's own and is not marked.

**Shown red on the code before the fix** (`75a38ac`, the test alone above it): "expected null to deeply equal { like: 'payee', … }" at the first read after the address was entered. Run after it: the suite's five tests passed, and the server's type check is clean. No existing assertion is changed.

### Finding 2 (low): marking one transfer spam could leave out of the register a transfer in that belongs to another row

**Read in `services/incomingtransfers.ts` and in `recordDeposit` (`services/counterparties.ts`), and it was as the reading says, in two shapes.** The watcher's own test between a deposit reported by hand and a log is the same transaction, address, ASSET and amount. This spec's two reads of that test, `depositsInSpamOf` for the register and `reportedByHand` for the row, left the asset out, and neither asked whether the row had a transfer in of its own log.

- **Two tokens.** One transaction carries two listed tokens of the same raw amount to one address, and one was reported by hand. The watcher records the other from its own log. Marking that other row spam left both deposits out of the register, while the first row stood in Arrived and said it was recorded as a transfer in.
- **Two equal logs.** One transaction carries two logs of one token, of one amount, to one address, and a deposit of it was reported by hand. `recordDeposit` then answers both logs as already recorded, so there is one deposit and two rows, and both rows named it. Marking either row spam left it out of the register, while the other stood in Arrived and said it was its own. The close the reading names (the asset, and no transfer in of the row's own log) does not reach this shape, since the asset is the same and neither row has a transfer in of its own log; it is closed all the same, since the reading names it as a way the fault is reached.

**The fix: one test, in one place, read by both** (`reportedByHandSql`). A deposit that names no log is a row's own transfer, reported by hand, where it is of the row's estate, network, transaction, address and amount, and:

- **of the row's asset**: the estate's own name for the row's contract, from the estate's table, by the contract's address;
- **the row has no transfer in of its own log**;
- **and no earlier row of the same transaction could be it**: among equal rows (the same token, address and amount, none with a transfer in of its own log), it is the transfer in of the row with the lowest log index and of no other. One deposit is one row's.

The register leaves out a deposit by that same test, so it leaves out exactly the transfer in the marked row itself names. `depositsInSpamOf` now takes the estate's table as the other reads do. A page still makes one read for the rows that name no transfer in of their log, where it has any.

**What a person now reads, where it differs.** Of two equal rows, the second says "No transfer in is recorded from it." where it said it was recorded. That is true: the books hold one deposit for two transfers. Marked spam, it leaves nothing out of the register.

**What is not closed, and why.** Where the table as it stands names no asset for a row's contract (a token listed when the transfer was seen and not named now), there is no name of the estate's to compare, and the rest of the test stands alone, as it did. A deployment's reads and its watcher run from the one committed table, which loses no row. And `recordDeposit` itself is not touched: that the watcher records no transfer in for either of two equal logs once one was reported by hand is the deposit road's own, and the reading does not name it.

**The tests**, `routes/incomingtransfers.mark.test.ts`, 1, the third and fourth. The third: two transactions on a network of the committed table, each with USDC at log 0 reported by hand and USDT at log 1 of the same amount to the same address, one with the USDT transfer in recorded from its log and one without; written as the two roads leave them, since the suites' emitter is one contract and cannot put two tokens in one transaction. Marking the USDT row spam leaves only its own transfer in out; the USDC row still names the one the register shows; a USDT row with no transfer in names none and, marked spam, leaves nothing out; and the USDC row, marked spam, leaves its own out. The fourth: two equal logs sent on the local chain, a deposit reported by hand through `POST /v1/deposits`, and the watcher's pass; marking the second row spam leaves the deposit in the register, the first row names it, the second names none; marking the first leaves it out and counts it.

**Shown red on the code before the fix** (finding 1's commit, the two tests alone above it): the third at the register, which showed one deposit where two stand; the fourth at the register, which showed none and counted one in Spam. Run after it: the three suites of this spec, 19 tests, all passed, the existing test of a transfer in reported by hand among them, unchanged; the server's type check is clean. No existing assertion is changed.

### Finding 3 (informational): the page cursor's numbers had no upper bound and reached a database cast

**The reading expected an internal error and could not see one. It was run here, and it is one.** `GET /v1/incoming-transfers?list=spam&cursor=…` with a cursor in good form whose `logIndex` is 2,147,483,648 was answered 500 at `75a38ac`: the schema admitted any whole number that was not negative, and the read hands the block and the log's index to the database as the columns' own kinds (`::bigint`, `::integer`), where the cast failed. The values are bound parameters, nothing is injected, and the caller harms only their own request, as the reading says.

**The fix**, in `pageCursor`: `logIndex` is at most 2,147,483,647, the largest the column holds, and `block` at most `Number.MAX_SAFE_INTEGER`, the largest block's number this server reads exactly. No row holds a larger figure and no page gives such a cursor, so it is no cursor: it is refused as `REQUEST_MALFORMED`, naming the field `cursor`, as a cursor that is none is, before the database is asked.

**The test**, `routes/incomingtransfers.test.ts`, 4, the second: five cursors in the read's own form, each with one figure beyond the bound (a log index of 2,147,483,648 and of 2^53 - 1; a block of 2^53, of 2^63 and of 1e30), are each answered 400, `REQUEST_MALFORMED`, with the field named; and a cursor at each bound itself is read as any other, and gives the rows that stand before it.

**Shown red on the code before the fix** (finding 2's commit, the test alone above it): "expected 500 to be 400" at the first of the five. Run after it: the suite's seven tests passed. No existing assertion is changed.

### Finding 5 (informational): what strangers send grew the cost of every read and every mark

**The reading had not read the table's indexes. They were read here (`db/schema.ts`, migration 0056), and none is in the read's order**, as item 6 of "What waits on the owner", above, says of itself: a page sorted every row the estate holds, and so did each mark through its read of the row. This spec left the index out because the table is the watcher's and was outside its fence. The correction's fence is the reading, and the reading names the index.

**The fix: migration `0058_incoming_transfers_are_read_newest_first.sql`**, a migration of its own, and the same index in `db/schema.ts`: `incoming_token_transfers_ws_newest_first` on (`workspace_id`, `block_mined_at` desc, `block_number` desc, `log_index` desc, `id` desc) where `own_move = false`. It changes no row, no column and no constraint, and the watcher writes what it wrote. A page walks it from the newest row, or from its cursor, and stops at its bound. Its journal clock is 0057's and one day.

**Where the watcher's table is not there, the migration lays nothing and says so in a notice.** As first written it was the plain statement, and the watcher's own suite of the check at boot (`db/watcherschema.test.ts`) failed on it: on a database where the migrator passed 0056 over, the table was never laid, and 0058 failed there with the database's own words, where until now the migrator ended as on any other day and the check at boot refused the server, naming 0056. That stands as it stood: the index is laid only where the table is. A database on which 0056 is then laid by hand has no such index until the statement is run, and reads the same rows, sorted; the check at boot asks for no index, and it is the watcher's.

**What the index does not change, said plainly.** The count of the Spam list reads no more than 1,001 rows that stand in Spam and stops, so where strangers have sent many it stops early; where an estate holds many rows of which few stand in Spam it reads the estate's rows through, without a sort. A page of Arrived in an estate with many rows in Spam walks the index past them until it has its page. And the read of the estate's payees' addresses and wallets for each page grows with the estate's own register, which no stranger adds to. None of these sorts, and none is changed here.

**The test**, `routes/incomingtransfers.test.ts`, 6: with 400 rows of an unlisted token, the two statements a first page and a later page ask are heard and each is explained by the database, which is told not to sort where it has another way, so that what is held is what the index can serve at any size and not what a planner chooses for 400 rows. Neither plan holds a sort; both read through the index by its name; the later page's cursor is a condition of the index, so it begins at its cursor; and the index is in the database in the form above. And one assertion is added to the watcher's `services/incomingwatch.migration.test.ts`: a fresh database, and one that was at main, hold the index after the migrator.

**Shown red on the code before the fix** (finding 3's commit, the test alone above it): the first page's plan held a sort. Run after it: this spec's three suites, the watcher's migration suite and the suite of the check at boot, 5 suites, 26 tests, all passed; the server's type check is clean. No existing assertion is changed.

### Findings 4 and 6: not fixed, and the reason of each

**Finding 4 (informational): the held refusal's "contested" reason tells one estate that another estate claims its address.** Not a fault, and not changed. The refusal is said only to an estate that itself holds the address the row arrived at, on that network (decision 10, above, read again in `markIncomingTransfer`); it names no estate; what it tells is why that estate's own arriving transfer waits; and no read gives any estate a held row's id, as the reading itself says in showing no road to it. The reading offers two closes "if the owner wants it closed". Keeping `contested` for the operator alone would close nothing: an estate that can ask is active, so of the three reasons only two can reach it, and a held row that is not said to be the wallet's is then known to be the other. The close that would hide it is one sentence for every held row, which takes from a client the reason that is its own to act on, that its wallet is not active, and changes what the Client Manual's Reference B says the screen says. That is a ruling on what a client is told, and it is the owner's.

**Finding 6 (informational): the reading covered the diff alone; the clone could not be opened, no static tool ran, and no server suite ran at this head.** It is an account of the reading's own reach and names no fault of the code. What it relied on unread was read here, and what had not run was run here:

- `requireCaller` with `{ mutating: true }` passes through `requireMutatingSession`, which calls `assertCsrf` on the header `x-csrf-token` against the session's own token and refuses a press that lacks it or carries another as `NOT_AUTHENTICATED` (`routes/guards.ts`, `services/session.ts`). The guard admits a lending wallet's client at the session door and refuses it at the standing the route names, and this spec's suites hold that refusal on both roads.
- The error handler in `http.ts` answers a `ZodError` as `REQUEST_MALFORMED`; finding 3's test holds the cursor to it.
- **The server's suites ran on this head**, below: all 220 files were started.
- Slither and semgrep were not run in this repair.

### The phases run on the last commit that changes code, and what each printed

The commit is finding 5's, `fca1026`; the one after it changes this file and the changelog only, and no test reads either. Every run of the server's suites was made with `TEST_DATABASE_NAME=aeraccounts_test_repair198`.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | "Done in 3.32s." |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | "✖ 5 problems (0 errors, 5 warnings)", the five the records before this one name, none in a file of this repair. |
| `node_modules/.bin/tsc --noEmit -p` for `apps/server`, `apps/web`, `packages/shared`, `packages/solana` | Nothing: no error in any of the four. |
| `node_modules/.bin/vitest run --root apps/server`, in nine parts by folder and first letter, each file once | **220 test files started.** 209 passed as run. One, `routes/principals.test.ts`, failed one test in its part and passed whole, 13 tests, when run again by itself, unchanged: one of the two suites this record already names as meeting the collision of the answer stores. **Ten did not reach their first test**, each failing at the fixture token's own `forge build`: the ten this record names under "The phases run", 108 tests. In all: 3,927 tests passed in 210 files, and 108 tests in ten files did not run. |
| `node_modules/.bin/vitest run --root packages/shared` | "Test Files 36 passed (36)", "Tests 665 passed (665)". |
| `node_modules/.bin/vitest run --root packages/solana` | "Test Files 4 passed (4)", "Tests 39 passed (39)". |
| `node_modules/.bin/vitest run --root apps/web` | "Test Files 52 passed (52)", "Tests 874 passed (874)". |
| `yarn build` | "Done in 11.95s." |

**So the three suites of this spec whose set-up the join changed without a run have now run, and pass**: `routes/incomingtransfers.test.ts` (8 tests with this repair's), `routes/incomingtransfers.mark.test.ts` (8) and `routes/incomingtransfers.imitation.test.ts` (5). So have the two that hold the manual's edition, the close's and the watcher's.

**What did not run.** The ten suites that stand on built contracts, as above; `forge build` and `forge test`, which were not asked for and not tried; and `./ci.sh` as one command, with its preflight and its two scans. The whole gate on the owner's machine still stands before the merge.

**What the doorway refused or held in this repair, and what was done.** Two commands were refused as not read with certainty, and the owner's line said to write each again plainly; each was, and ran: one that asked the remote for its branches, written again as `git remote -v`; and one that held an expansion that is no variable written whole. One read of the suites' global setup file was refused by policy for a name its path holds, and was not tried another way; nothing here rests on it. One command that asked the machine which programs it has was refused by policy and not run again.

### What waits on the owner, of this reading

1. **Finding 4**, as above: whether a client is told that two estates claim an address it holds.
2. **Decision 17 is changed in one half by finding 1**: an address entered and not approved no longer silences the mark. A sender is still held against it.
3. **Of two equal logs with one deposit reported by hand, the second row now says no transfer in is recorded from it** (finding 2). That the watcher records none for either log is the deposit road's own and is not touched.
4. **Migration 0058 follows 0057**, with a clock one day later. Whichever branch merges a migration after it takes the next number and a later clock, as before. Where 0056 was passed over, 0058 lays nothing.
5. **The count of the Spam list and a page of Arrived in an estate that holds many rows in Spam** still read through those rows, without a sort (finding 5).
6. **The whole gate on the owner's machine**, with the contracts and the ten suites that stand on them.

## Closed by Spec AER360-FLOOR-1: the floor is built, and it is the client's own answer

**The floor this record says is not built is built, by Spec AER360-FLOOR-1, of 18 December 2026**, on the branch `feat/aer360-floor-1-the-floor-is-the-clients-answer`; its own record is `docs/specs/aer360-floor-1-the-floor-is-the-clients-answer.md`. Everything above that says no floor is built, that every arriving transfer of a token the estate lists is a deposit however small, or that the question is a later specification's, was true when it was written and is true no longer; each is left as it was written, and this section says what stands now.

- **It is the client's answer, and no figure is in the code**, as "The floor that is not built, and why" said it must be. The owner, 18 December 2026: "You cannot hard-code any number. The question is in the policy ... The customer decides the policy, and we do what the policy says." Catalog version 25 adds one question to the Policy Interview, C20: "Should small arriving amounts of the digital assets your estate lists be set aside as spam and, if so, below what amount?" The answer is none, by an empty field, or one amount in US dollars. Nothing is offered: no default, no suggestion.
- **An estate that has not been asked, or answered none, has no floor.** For it everything above stands as written: every arriving transfer of a token it lists stands in Arrived and is a deposit, and a person sets a small one aside by hand.
- **Where the charter in force holds a floor**, a transfer of a token the estate lists, from outside the estate, whose worth when it is recorded is below the floor stands in Spam and no deposit is recorded from it; at the floor or above it, it is a deposit, as before. Where no worth can be had, or the charter cannot be read, it is not set aside, and its row says which thing happened.
- **So the rule of the two lists, as "What is built", group 1, gives it, gains one clause.** Arrived: a token the estate lists, that the estate's floor did not set aside. Spam: a token the estate does not list, or a transfer of a listed token that the floor set aside. A person's mark stands over both, as before.
- **What a row of Spam says of itself now depends on why it stands there.** A token the estate does not list is in no balance, valued nowhere and never offered for sending, as before. A transfer the floor set aside is of a token the estate lists: its amount is in the wallet's balance, which is what the chain says, and the row says so and says why it stands in Spam, with the floor and the worth.
- **Each transfer is judged once, when it is recorded, and what it was judged by is kept**, in a table of its own beside the watcher's rows. Nothing this spec recorded is called anew: a row with no call was recorded before the floor could be asked, and stands where it stood.
- **The name "Spec AER360-SPAM-2"**, which this record gives the floor's specification in three places and which the join with main was given instead (decision 8 of that join), is settled by the owner's brief: the floor's specification is Spec AER360-FLOOR-1.
- **Item 1 of "What waits on the owner"** (the floor), and item 5 of what waits on the owner of the join (the name of the floor's specification, and the floor itself), are answered by it.
