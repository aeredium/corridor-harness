# Spec AER360-EXT-1 (AERAccounts) — External wallets, first part: a wallet the estate does not hold the key of is registered, read at the nightly close, and shown under its own heading; AER 360 can never pay from it

Branch `feat/aer360-ext-1-external-wallets`, made at main `a32f77ab` (pull request 174, version 0.174). One pull request, opened by the builder at the end. Written 16 December 2026. This file records the owner's words, what the repository held, what was built group by group, what was not built and why, which networks are offered and how that was verified, what a night's reading costs, where the code would not allow the brief as written, each decision the builder took without an answer, the tests, what ran and what did not, and what waits on the owner. The brief is the law and this file is the record of how it was carried out.

**Joined with main by Spec AER360-EXT-2 (16 December 2026): read the section of that name, at the foot of this file, before the rest.** Since the join this spec's migration is `0059_external_wallets.sql` where it was built as 0057, and its edition of the Client Manual is 0.28 where it was built as 0.27; main's 0057, 0058 and edition 0.27 are the Spam list's. Every line above that section that named either number now says the new one, and says what it was built as.

## Said first: where the brief and the repository differ

None of these changed what was built. Each is said again, in full, in its own place below.

1. **Files changed that the brief's list of files does not name.** The brief orders each refusal "in its own code and sentence", and the two kinds of the trail "by the repository's own way of adding a kind". In this repository a refusal's code exists only in the closed vocabulary of `packages/shared/src/refusals.ts`, with its status in `apps/server/src/http.ts` (a code with no status is a type error); and a kind of the trail exists only in `AUDIT_ACTIONS` of `apps/server/src/services/audit.ts`, which a suite holds against the table of words key for key. Those three files gained nine codes, their sentences and statuses, and two kinds, and nothing else of them changed. The new route file is registered in `apps/server/src/routes/index.ts`. `packages/shared/src/wire.ts` carries the register's answer and three of the page's sentences beside the heading, the statement and the address's field.
2. **"One unique index over the wallet and the close's run."** One reading is several rows, one for each balance, so an index over the wallet and the run alone would admit one row. The index is over the wallet, the run and the asset, and a reading is written whole in one transaction under a lock taken for the wallet and the run.
3. **A reading names its close's run and is held to it by no foreign key.** A table that referenced `close_runs` makes the database refuse the demonstration seeder's reset of the close record (`truncate table daily_closes, close_runs`), which this spec may not touch. Found by the seeder's own suite.
4. **Neither `ownAddressOwners` nor `ownCustodyAddresses` covers every wallet the estate holds the key of.** Both gather the active wallets of active holders, and no agent's wallet. The register gathers the estate's own addresses itself.
5. **"In `closeschedule.ts` only the call that starts it."** The one call stands in two places: after each close the schedule completes, and once at each wake.
6. **The working folder stood on `main`.** The builder switched it to the branch before anything was changed. Nothing was committed to main.
7. **The new tests were not run on `a32f77ab`.** They are red there by what main lacks: no table, no route, no module they import. The builder did not put the branch's tests onto main to watch them fail.

## The owner's words

A named person, 12 December 2026: "Let's build the watcher because that gives you three functionalities immediately." And on 16 December 2026, the watcher on production: "Now that the watcher is built, you can continue down the list and continue with the features that we call the gap."

His definition, 10 December 2026: "a wallet issued by the system is internal; any other wallet is external." And the paper of that day: "A register of external wallets: an address, its network and a name. AER 360 reads its balance and its movements and can never sign for it. The client may prove it owns the address by signing a short message. External wallets are shown apart from internal ones, are counted in the holdings view under their own heading, and can be promoted as payees for transfers between the client's own wallets."

His ruling on Holdings, 10 December 2026: "Insofar as the networks, they need to display the currency of the networks overall for the general view, but also they can be broken down by wallets and amounts."

His Standing Law: "The questionnaire asks. The client decides. The decisions become the policy. Enforce the policy." And: no figure is made a rule in code.

## What the repository held

Each of the brief's findings was read at `a32f77ab`.

- **Nothing knew a wallet the estate does not hold the key of.** True: no table, no route, no page, no question, no line of the manual.
- **A row of `wallets` is one of the estate's own; a row of `daily_closes` requires a holder and a wallet of that table.** True. So an external wallet has a table of its own, and no road that pays, signs, offers a source or judges a charter can find it.
- **The nightly close reads a wallet through `HoldingsSource.balances` and prices through `capturePrice`; bitcoin is read by the estate's own wallet.** True (`closeWalletChains` and `closeOneWallet`, `dailyclose.ts`).
- **The close runs from `closeschedule.ts`, one run for each estate for each UTC day.** True. The schedule is started by the server's entry (`index.ts`), not by the application the suites build, so no suite ran it before this work.
- **`readHoldingsByNetwork` answers `groups`, and the page draws one card for each.** True.
- **A test holds the migrations' journal to be without a gap.** True (`routes/frontdoor.test.ts`). A second test, of the watcher's migration, held that 0056 was the ledger's last entry; see the existing tests that were changed.

## What is built

### Group 1. The register

`apps/server/src/services/externalwallets.ts`, `apps/server/src/routes/externalwallets.ts`, migration `0059_external_wallets.sql` (built as `0057_external_wallets.sql`; renumbered where this branch was joined with main, which holds a 0057 and a 0058 of its own, with not one word of its statements changed; see "Joined with main by Spec AER360-EXT-2", below).

- **One table, `external_wallets`**: the estate, the network, the address, the name, who added it and when, who removed it and when. A row is written once and never deleted; its one change is its removal, stamped once, and the database refuses every other change (a trigger). One standing row for each estate, network and address (a partial index of uniqueness over the rows that stand), so a removed address can be added again as a new row.
- **Who**: `POST /v1/external-wallets` and `POST /v1/external-wallets/:id/remove` take the author's or the approver's role and the CSRF check; a viewer and a client's seat meet `ROLE_NOT_GRANTED`, and no session `NOT_AUTHENTICATED`, as on every write. Every road then asks that the caller may see the whole estate (`seesEverything`); a person of narrowed sight is refused `EXTERNAL_WALLETS_WHOLE_ESTATE`, in one sentence that is the same whether or not any external wallet exists, and the withheld read is recorded as every withheld read is.
- **What**: two acts. One person's act is enough for each. No approval is asked, because the charter was never asked how many people must approve an act of this kind, and nothing is invented in that blank.
- **How many**: the setting `AER360_EXTERNAL_WALLETS_PER_ESTATE` (`config.ts`), a whole number of one or more, with no default. Where it is not set, or is written empty, the register is closed on that deployment: adding is refused `EXTERNAL_WALLETS_REGISTER_CLOSED` (503), a fault of the deployment that names the setting, and the read says the same. The count is taken under a lock of the estate's own, inside the transaction that writes the row, and is of the rows that stand.
- **Which networks**: see "Which networks are offered" below.
- **The address** is held to its network's form by the estate's own table of shapes (`ADDRESS_SHAPES`, which the payee door reads) and kept as the estate keeps one of that form: an EVM address with its capitals (its checksum), a Solana address exactly as given.
- **Not twice, and not the estate's own**: refused `EXTERNAL_WALLET_ALREADY_STANDS`, naming the one that stands, and `EXTERNAL_WALLET_IS_OWN`. Another estate's register is never read.
- **The name**: trimmed, one to sixty characters, readable, and not beginning with `=`, `+`, `-` or `@`.
- **It is recorded**: two kinds, `external_wallet.added` and `external_wallet.removed`, each with who and when, and in its detail the network (its id and its name), the address and the name. Their words are in `packages/shared/src/actions.ts`; the Actions page shows the two acts of one wallet as one request, with the network, the address in full and the name as fields.
- **One read**, `GET /v1/external-wallets`, for a member who may see the whole estate, a viewer among them: the wallets standing, each with who added it and when and its last reading; the networks offered; the figure of the setting and how many more can be added; and, where nothing can be added, why, in the refusal's own sentence.

### Group 2. The reading at the nightly close

`apps/server/src/services/externalwalletreading.ts`; two calls in `apps/server/src/services/closeschedule.ts`; the second table of the same migration, `external_wallet_readings`.

- **When**: `readExternalWalletsAtLatestClose` reads, for the estate's latest completed close, each external wallet that stood when that run finished, stands now, and has no reading for it. The schedule calls it straight after each close it completes, and once at each wake, so that a reading the server stopped before is taken at the next wake. No older close is ever read for. A wallet added after a run finished is read at the next close; a removed wallet is read no more.
- **How**: through `HoldingsSource.balances`, built as the close builds its own (`createHoldingsSource`), asked by the wallet's one address on its one network; and priced through `capturePrice`, as of the end of the close's day, an asset the estate does not know and an asset with no current rate written by amount with the reason, as the close writes them. No more wallets are read at once than the close reads at once (`READ_CONCURRENCY`, exported from `dailyclose.ts` and otherwise unchanged).
- **What is written**: one row for each balance read (the external wallet, the run and its date, the network, the asset, the amount, its worth and valuation or the reason it carries none, the realm the run records, and when it was taken); or one row that says NOT READ, with the reason and no asset, no amount and no worth. The database holds the two shapes apart, and refuses every update and delete of the table.
- **The reason of a network not read** is the close's own for a wallet of which no network was read (`noNetworkReadReason`, Spec AER360-CLOSE-1): "no network of this wallet was read: `<network>` (`<CODE>`: `<cause>`)". An external wallet stands on one network, so where that network was not read, no network of it was. Where the source cannot answer for the wallet at all, the reason is `sourceRefusedReason`'s; where it answers and says nothing of the network, "the holdings source reported no balances for this wallet", the refresh's own words. A cause is the refusal's own and is never a door's address.
- **It never touches the estate's own close.** It reads `close_runs` and writes nothing to it, nothing to `daily_closes` and nothing to the run's ledger. It runs after the run is complete, and it never throws. A reading that cannot be written is written not read, at once, with the failure's code, and is not read again for that close; only where not even that row can be written is nothing written for the wallet, and then the next wake reads it. (Corrected after the security reading of `ff76058`, finding 5, below. It said: "a failure is logged, nothing is written for that wallet, and the next wake reads it.")

### Group 3. Holdings: the second heading

`readHoldingsByNetwork` in `apps/server/src/services/closeread.ts`; `apps/server/src/services/holdingscsv.ts`; `apps/web/src/screens/Holdings.tsx`; `packages/shared/src/wire.ts`.

- The read answers a second group, `external`, "External wallets" (`HOLDINGS_EXTERNAL_WALLETS`), after the first, where the caller may see the whole estate and a standing external wallet has a row for the close the page is read from, or was due for that close and has none. A person of narrowed sight is answered the first group alone. (Corrected by Spec AER360-EXT-2, which closed the security reading of `81b27fc9`, below. It said: "… and a standing external wallet has a row for the close the page is read from.")
- Its lines are made by the same `linesOf` as the first group's, from the readings of that close. A wallet not read stands, not read, under the lines of its network with the reading's reason, and takes the number from them; where no other holds anything on that network, the network has one line that names no asset. A wallet that was due for that close and has no row for it stands in the same way, with the reason "not read yet for this close" (added by Spec AER360-EXT-2, below).
- A wallet under a line carries its address in a field of its own (`address`), and an empty number and holder.
- The group carries `statement`: "AER 360 does not hold the keys of these wallets. It reads them and can never pay from them. Nobody has proven to AER 360 who controls them. They are counted in no total of this estate." The page shows it under the heading, before the lines.
- No figure adds the two headings. Nothing of the second group is read from `daily_closes`, and nothing that sums the estate's own wallets reads `external_wallet_readings`.
- The file carries the second heading's rows after the first's, told apart by `heading`, with one new column at the end, `wallet_address`.
- On the page an external wallet is its name and its address in full, as plain text; a wallet of the estate's own still links to the Wallets page.

### Group 4. The page

`apps/web/src/screens/ExternalWallets.tsx`, at `/external-wallets`, in the navigation as "External wallets", directly beside Holdings (`SCREENS` and `SIDEBAR`, `packages/shared/src/explain.ts`).

- It says in one sentence what an external wallet is: "An external wallet is a wallet this estate does not hold the key of, which AER 360 reads and can never pay from."
- The list: each standing external wallet with its name, its network, its address in full, who added it and when, "Nobody has proven to AER 360 who controls it.", and its last reading in one of three states: "Read at the close of `<date>`"; "Not read at the close of `<date>`: `<reason>`"; or "Not read yet. It is read at the next close." A row whose address has since become one of the estate's own says that in place of the words about who controls it (the security reading of `ff76058`, finding 2, below).
- A row carries no link at all. The address is the whole content of its cell, as text.
- Adding and removing are offered where the server says the reader may change the register (`mayChange`), each with one sentence saying what it changes and what it does not. A network is chosen from the server's list. Where the register is closed or full, the page says which in the refusal's own sentence and offers no form.
- A person of narrowed sight is shown the server's refusal and nothing of the register.
- The explanations are behind the page's one help; every sentence outside it is registered in `apps/web/src/test/onthepage.register.ts` under what it is, and the one that is none of the six kinds, what an external wallet is, is named in `onthepage.test.tsx` with its reason.
- **Nowhere a payment's source or a payee is chosen**: nothing was built. `routes/externalwalletsnotoffered.test.ts` holds that the register the payment page chooses a source from, the payees' register and the counterparties' are what they were with an external wallet standing and read, and that a run naming an external wallet's id as its source is refused exactly as an id of no wallet is.

### Group 5. The record and the manual

This file; `docs/specs/aer360-hold-1-holdings-by-network.md`, which gains the lines this makes true and has each line this makes untrue corrected; `CHANGELOG.md`; and the Client Manual, edition 0.28: chapter 6 gains a section for the room, Reference B the room's nine refusals, and chapter 18 the note of the edition (`MANUAL_VERSION` 28, `library/corpus.ts`). (Built as edition 0.27. Edition 0.27 is Spec AER360-SPAM-1's, which reached main first; joined with main, this one is the edition after it.)

## The three things not built, and why

Each is a later specification's, by the brief.

- **Its movements.** The watcher of incoming transfers reads what arrives at the estate's own addresses and records a deposit. An external wallet is not watched, and nothing here touches the watcher. A transfer arriving at one is nothing to AER 360.
- **The proof by a signed message.** Until it is built, nobody has proven to AER 360 who controls an external wallet, and every place that shows one says so: every row of the page, the statement under the heading on Holdings, the sentence of the act of adding one on the Actions page, the room's explanation and the manual. The file of Holdings has no place for a sentence: an external wallet's rows are told apart there by the `heading` column, "External wallets", and by nothing else.
- **Anything for payees.** An address becomes a payee by the payees' own road. Being registered here makes an address nothing there, and nothing here reads or writes the payees' register.

Also not built, by the brief: renaming an external wallet; Bitcoin and any network the close does not read from an address alone; a reading on demand; any total across the two headings; any place for an external wallet under a holder, a department or a narrowed sight; any read for an agent, a connection or an interface; a notice or a message to anybody; any default for the setting.

## Which networks are offered, and how it was verified

**Offered: every network of the registry's EVM family that the deployment reads through two doors, and Solana where the deployment's Solana road is open. Bitcoin is never offered.**

Verified by reading what the close's own source does, `ChainHoldingsSource.readNetwork` (`services/holdings.ts`), which the close asks with a wallet's addresses by network:

- for a network of the Solana family it reads the network's own asset and USDC through the Solana road's two endpoints, and refuses where the road is closed;
- for every other network it asks the chain reader whether the network is configured (`isConfigured`, true only for two doors that are not one address written twice), and reads the network's own asset and, by `balanceOf`, each token the estate's table names there. Both are asked of an address and need nothing else;
- bitcoin is not read by it at all. The close reads bitcoin through `deps.bitcoin(wallet.id)`, by the estate's own wallet and the key the estate holds.

`offeredNetworks` (`services/externalwallets.ts`) asks the same two questions of the same reader and the same road, and offers nothing else. Held by `routes/externalwallets.test.ts`: on a deployment that reads two networks through two doors and names one door for a third, exactly the two are offered; the third, Bitcoin, and Solana with its road closed are refused by name; and with the road open, Solana is offered.

A deployment whose holdings are declared (a fixture, for development and CI, which production refuses) reads no network from an address at all, and offers none.

## What a night's reading costs for one external wallet

Read in the code, not measured.

- **On an EVM network**: one read of the network's own asset and one `balanceOf` for each token the estate's table of stablecoins names on that network. Each read is asked of both doors at one block, which the two-door reader makes as four calls: the head of each door, and the read at each. So a wallet on a network with two known tokens costs three reads, twelve calls to doors, once a night.
- **On Solana**: the balance and the token accounts of the configured USDC mint, each from the road's two endpoints.
- **In the database, for each wallet**: one transaction that takes a lock, asks twice (the wallet still stands; no row stands for this close), captures one valuation for each balance of a known asset that has a rate, and writes the reading's rows.
- **For each estate at each wake of the schedule** (every fifteen minutes by default): two reads of the database, the latest completed run and the wallets with no reading for it. Where every wallet has its reading, no chain is asked anything.
- **At most** the figure of the setting, for each estate, each night; and never more than eight wallets at once.

A valuation captured for an external wallet's balance is a row of `valuations` of the estate, of kind `snapshot`, as the close's own are. Nothing sums `valuations` by estate or by kind; every read reaches a valuation through the row that names it.

## Where the code would not allow the brief as written

1. **Refusal codes and kinds live in files the brief's list does not name.** Said at the top. The smallest thing that keeps "its own code and sentence" and "the repository's own way of adding a kind": nine codes appended to the closed vocabulary with their sentences and their statuses, and two kinds appended to the trail's vocabulary.
2. **The index of uniqueness of the readings is over the wallet, the run and the asset.** Said at the top. What the brief asks of it is kept another way: the writer takes a lock for the wallet and the run, asks that no row stands for them, captures each valuation and writes every row inside that one transaction. A second pass writes nothing, not a row and not a valuation; `externalwalletreading.test.ts` holds it.
3. **No foreign key from a reading to its run.** Said at the top. The writer reads the run before it writes. In a demonstration store whose close record the seeder has reset, a reading names a run that is gone: Holdings shows nothing of it, and it stays the wallet's last reading on the External wallets page until a close of the new record reads the wallet. (Since Spec AER360-EXT-2: where the new record's latest close finished after the wallet was added, Holdings says of the wallet that it is not read yet for that close, until the reading writes its row.)
4. **The estate's own addresses are gathered by the register.** `ownAddressOwners` (`movementlegs.ts`) gathers the custody addresses of the active wallets of active holders, and `ownCustodyAddresses` (`periodmeasures.ts`) is that map's key set. Neither holds a wallet that is no longer active, and neither holds an agent's wallet, which is no row of `wallets`. `estateOwnAddresses` reads one estate's rows: every wallet of its register whatever its standing, the key behind every pressed wallet, the funding wallet's key and its smart account, every agent's wallet (but one the wallet server said came from its mock custody, as the watcher reads them), and the recovery right's account and the key that owns it.
5. **The one call of the schedule stands in two places.** After each completed close, so that each close is read for straight after its run; and once at each wake, so that a reading the server stopped before is taken. One place alone could not do both: after the loop alone, the earlier nights of a catch-up would never be read for; inside the loop alone, a wake with no night to close would read nothing.
6. **The reading is awaited.** It runs after its own close is complete, so it cannot delay that close. A night or an estate closed later in the same wake waits for it, as it waits for the close before it. Not awaiting it would read external wallets beside the next close's own eight, which the brief forbids. Since the security reading of `ff76058`, finding 5, that wait has a bound, the schedule's own interval (below).
7. **A wallet's shape has no place for "no holder" or "no number".** `HoldingsWalletView.walletNumber` and `holderName` are answered empty for an external wallet. The address is in the new field of its own and in no other.
8. **A source that answers and says nothing of the network.** The chain source always answers the network's own asset for a network it read, so this cannot happen there. A declared source can do it. It is written not read, since a source that names nothing read nothing, and that is not a balance of zero.
9. **`taken_at` is the end of the close's day**, as it is on a row of `daily_closes`, and `created_at` is when the row was written.
10. **The page is not in the table of routes held to saying "AER 360" twice.** `app.test.tsx` holds a list of routes to the product's name standing twice on the page, as the mark and in the footer. The page's one sentence says the name, as the brief words it. The list was never every route (Actions and the Agent Corner are not in it), and this page was not added to it. The page's mark and heading are held by `emblems.test.tsx`.

## Every decision the builder took without an answer

No question was put to the owner. Each of these is the builder's reading and can be turned over at the pull request.

1. **The name's bound is a department's: sixty characters** (`DEPARTMENT_NAME_MAX`). As a department's name is, it is also refused where it holds a character that cannot be shown (a control or a format character), in a sentence of its own. The brief names three refusals of a name; this is a fourth.
2. **A name that begins with a formula's character after spaces is refused too**: the name is trimmed first.
3. **An EVM address whose capitals do not agree with its own checksum is refused**, under the code of an address not of its network's form, in a sentence that says it was mistyped or altered. An address in one case throughout is admitted and kept with its capitals.
4. **A Solana address need not be a key on Solana's curve.** It must be base58 that stands for thirty-two bytes. The payee door also asks the curve, because a payee is paid. An account no key produces, as a program's own account is, holds funds and can be read, and nothing is ever paid to an address of this register. **The other road** was the payee door's whole judgment, which would refuse such an account as not of Solana's form.
5. **An agent's wallet that came from the wallet server's mock custody is not the estate's own**, as the watcher of incoming transfers holds it: no key stands behind it. Such an address can be registered as external.
6. **The recovery right's account and its owning key are the estate's own**, and are refused.
7. **The order of the judgments of an addition**: a malformed body; the register closed on the deployment; the network; the address; the name; one of the estate's own; already standing; and last, full. So a person at the figure who adds an address that already stands is told that it stands, and by which name.
8. **An id that is no id of a row is the one refusal** of a row that is not this estate's.
9. **Removing asks no second press.** It moves nothing, it is recorded, and the address can be added again.
10. **A viewer may read the register.** The brief's read is "for a member who may see the whole estate, a viewer among them". The navigation shows the room to anyone.
11. **A wallet's last reading is answered from the estate's present realm's record**, as every read of the nightly record is.
12. **On the Actions page** the two kinds stand in the group "Wallets", and the two acts of one external wallet are one request, since they share the register's row as their subject. The page reads a subject's name from registers it already knows; an external wallet's is shown as a field.
13. **The room wears the Wallets mark**, as Holdings does: none was drawn for it.
14. **"It moves nothing"**, where the brief says "it moves no money": the estate's vocabulary does not call digital assets money on a page (spec 57).
15. **The sentence of a refused formula says the four characters in words** ("an equals sign, a plus sign, a minus sign or an at sign"), since a hyphen standing alone between spaces is read by the estate's own fence as a list's mark.
16. **The statement under the heading** is the brief's four clauses as four sentences.
17. **The second heading stands where a standing external wallet has a row for the page's close, or was due for it and has none.** One added since that close is on its own page as not read yet, and under no heading of Holdings. (Corrected by Spec AER360-EXT-2, which closed the security reading of `81b27fc9`, below. It said: "The second heading stands only where a standing external wallet has a row for the page's close." A wallet that stood when the run finished and has no row for it was left out by that, and the totals of its network were given without it.)
18. **What the estate's own close could not read says nothing of the second heading's lines**, and what the reading could not read says nothing of the first's: `unreadNotPlaced` is the estate's own close's, as before.
19. **A source is asked under one name**, `external-wallets`, which is no holder of any estate's tree, with the network and the address as the wallet's number. The chain source reads the addresses and nothing else of the request.
20. **The setting written as nought, a fraction, a negative or a word is refused where the deployment starts**, as every setting written wrongly is. Written empty, it is not set.
21. **The manual moved to edition 0.28** (built as 0.27; 0.28 since the join with main), by the repository's rule, and the room has a section in chapter 6. The Holdings room still has no section of its own; what it shows under the second heading is said in the new section.
22. **The test databases** were `aeraccounts_test_ext1a`, `ext1b` and `ext1c`, one for each form of the migration.

## The tests

**Red on `a32f77ab` by what main lacks; not run there.**

- **The register** (`routes/externalwallets.test.ts`, 22): the walk of adding, removing, removing again and adding again, with the trail; an approver's act; an address kept with its capitals; the networks offered; each refusal by its sentence (a network not read from an address alone; a word that is no network; an address not of form, and one that fails its checksum; one of the estate's own, by four roads; already standing; a name, in four sentences; a malformed body by its field; a row that is another estate's or no row); the figure, and room after a removal; another estate; a viewer, a client's seat and no session; narrowed sight; the Actions page; the database's own guards; that the register of the estate's own wallets is untouched; the setting not set, written empty and written wrongly; and Solana, with its road open.
- **The reading** (`services/externalwalletreading.test.ts`, 11): rows for the close, priced or with the reason, and nothing twice; a refusal of the reader and a door that did not answer, each in its own words and neither with a door's address; a source that throws and one that says nothing; added after the run, and removed; a close that did not complete; a reading that fails; never more at once than the close; **the estate's own close unchanged**, between two estates of one shape and before and after the reading, every column of the run's row and of every row; the close record still reset whole; and the schedule, after each close and at a wake.
- **Holdings** (`routes/externalholdings.test.ts`, 6): the second group, its statement and its sums; a wallet not read; two on one network, one read and one not; narrowed sight and the three cases of one group (two since Spec AER360-EXT-2: no external wallet, and the one that was read removed; the third, a wallet standing with no row for the close, is now answered under the second heading as not read yet, below); **no figure adds the two headings** (the first heading, the overview's one number and chart, the Wallets page, the reconciliation and the close's run, with and without, read and not read); and the file.
- **Not offered** (`routes/externalwalletsnotoffered.test.ts`, 2).
- **The pages** (`apps/web/src/screens/externalwallets.test.tsx`, 11; `holdings.test.tsx`, 3 added).
- **The table of screens** (`packages/shared/src/explain.test.ts`, 1 added) and **the manual** (`library/manual.test.ts`, 1 added).

## Each existing test that was changed, and why

No assertion of an existing test was loosened.

1. **`services/incomingwatch.migration.test.ts`**, one assertion of "its journal clock is not the one the journal's habit gives a 0056 …". It held that the ledger's last two entries were another branch's 0056 and this journal's 0056. A migration now follows 0056, so the same two entries are held from the other branch's row onwards, and not at the ledger's end. The watcher itself is not touched. (Since the join with main this change is not this branch's: main's Spec AER360-SPAM-1 changed the same assertion to the same effect, the join stopped there, and main's stands as main wrote it. This branch now changes nothing of that test.)
2. **`apps/web/src/emblems.test.tsx`**: the three tables of rooms gain External wallets (the sidebar's entries, the rooms that share a mark, the screens by route), the count of screens is 15 where it was 14, and two test names say fifteen. (Since the join with main: 16 and sixteen. Main's Incoming transfers was a fifteenth of its own.)
3. **`apps/web/src/app.test.tsx`**: the list of the sidebar's rooms gains `external_wallets`, beside `holdings`.
4. **`apps/web/src/room.test.tsx`**, "is NOT RE-ANNOUNCED on later navigations …": it pressed the one link whose name held "wallets". Two do now, so it presses the link named "Wallets".
5. **`apps/web/src/onthepage.test.tsx`**: the list of sentences left on a page that are none of the six kinds gains one, with its reason: what an external wallet is.
6. **`library/manual.test.ts`**, six, because the manual's edition moved from 0.26 to 0.27, each with a line saying what it held before: "version 0.26 describes catalog version 22, …" (now 0.27, and 27); "the manual states "version 0.26" …" (now 0.27, of 16 December 2026); "chapter 10 says what the forms now ask and show: …"; "Reference B carries the refusals of the security reading of 10 November 2026 verbatim: …"; "Reference B and the edition's note carry what the readings of 12 November 2026 changed for a reader: …"; "the edition's note says what the security reading of 12 November 2026 changed for a reader". (Since the join with main these six hold 28 and "0.28": main had moved each from 0.26 to 0.27 for the Spam list's edition, and this branch's edition is the one after it.)
7. **`services/specplain2.personlimit.test.ts`**, one: "THE WORDS FOLLOW THE TRUTH, behind the help: …" held the written edition "0.26"; it holds "0.27", and its name says so. (Since the join with main: "0.28", and its name says both.)

**The register of what stands on a page** (`apps/web/src/test/onthepage.register.ts`) gains the new page's sentences and the Holdings page's one new sentence, the statement.

## Found, and left as it stands

- **One existing test of the Actions page can fail by the order of two rows written in one millisecond.** `routes/actions.test.ts`, "says by whom, on what and when, and who signed, from the record", writes four acts of one run one after another and holds the order the page gives them. The page orders a request's acts by when each was written and then by the row's id, which is random; the trail keeps time to the millisecond. Where two of the four are written within one millisecond, the page may give them in the other order. It failed once here, in a run of five suites made after the whole run, with "Run approved" before the second "Run signed"; it passed in both whole runs and twice when run again alone. It is not the collision the brief names, and it is not of this work: the test and the read it holds are as main has them. Neither was changed. It waits on the owner.
- **The file of Holdings writes a cell as it is given.** The file's own writer (`toCsv`) quotes every cell and doubles a quotation mark; it does not mark a cell that begins as a formula begins. That is why the name of an external wallet is refused such a beginning at the door. The names of the estate's own wallets and holders reach the same file by other doors, which this spec does not touch.

## After the security reading of `ff76058`

The Fleet's security reading of pull request 176 at `ff76058` gave six findings, one low and five informational. Three were repaired on this branch, each in a commit of its own that names its number, with a test that was red before the repair. Three were contested, each with its reason in the pull request's body. What each repair changed is said here; where a line above no longer says what the code does, it is corrected in place and named here.

### Finding 2. An address is held against the estate's own wherever the standing rows are gathered

**The fault.** `EXTERNAL_WALLET_IS_OWN` was judged once, in the transaction that adds a row. An address registered as external that later became the estate's own (a wallet walked from the hierarchy at that custody address, a wallet born by press, an agent's wallet, the recovery right's account) kept standing as it stood: read at each close as an external wallet, shown on Holdings under both headings, and said on Holdings and on its own page to be a wallet the estate does not hold the keys of and can never pay from.

**The repair.** The same question is asked again wherever the standing rows are gathered, of the same one read of the estate's own rows and by the same judgment (`nowTheEstatesOwn`, `services/externalwallets.ts`, over `estateOwnAddresses` and `isOwnAddress`):

- **The reading** (`readExternalWalletsAtLatestClose`) reads such a row no more: it is not among those due, the chain is not asked of it under an external wallet's name, and no row is written for it.
- **Holdings** (`externalLinesAtClose`, `services/closeread.ts`) leaves it out of the second heading, in the answer and so in the file. Its balance stands under one heading, the estate's own, where the close reads it; the statement under "External wallets" is said of no wallet the estate can pay from. Where it was the only one, there is no second heading.
- **The register's own read** (`readExternalWallets`) marks it and does not leave it out. Each wallet of the answer carries `nowOwn`: the server's one sentence where its address is now the estate's own, and null on every other row. The page says that sentence in the row's "Who controls it" cell, in place of "Nobody has proven to AER 360 who controls it.": "This address is now one of this estate’s own wallets, so AER 360 no longer reads it as an external wallet or shows it as one on Holdings. It stays in this register until it is removed." (`EXTERNAL_WALLET_NOW_OWN`, `packages/shared/src/wire.ts`). The page's help and the manual's section for the room say the same.

**Decisions taken without an answer.**

1. **Marked on its own page, left out everywhere else.** The reader offered either. A row of the register is removed by a person's act and by nothing else, and takes a place of the deployment's figure while it stands. Left out of its own page it could be neither seen nor removed, and would hold its place for good. So it is shown there, with what it now is, and its Remove is offered as every row's is. On Holdings and in the reading there is nothing for a person to do with it, and it is left out.
2. **Nothing is written, and no road that gives the estate an address is changed.** The row is not removed for the person, and no row of the trail is made: nothing adds or removes an external wallet but a person's own act. What was read of it before is kept as it was written, is still its last reading on its own page, and is shown under no heading of Holdings.
3. **An agent's wallet of mock custody is as it was** (decision 5 above, which waits on the owner): no key stands behind it, so it is not the estate's own, at the door or afterwards. Where the wallet server later says such a wallet is of real custody, the row is the estate's own from then on by the repair above.
4. **The question costs five reads of the estate's own rows**, at each read of the register, at each read of Holdings by a person who sees the whole estate, and at each pass of the reading, and only where an external wallet stands to be asked of.

**The tests, red at `ff76058`.** `routes/externalwalletsnowown.test.ts`, 2: an address registered as external and then walked from the hierarchy as a wallet of the estate's own is marked on the register's read, still stands, still takes its place and can be removed; is under the second heading of Holdings no more, in the answer and in the file, at the close that read it as external and at the next; is asked of the chain no more under an external wallet's name and written no row; and where it was the only one, Holdings has one heading. `apps/web/src/screens/externalwallets.test.tsx`, 1 added: the row says the server's sentence in place of the words of an external wallet, and can still be removed. `library/manual.test.ts`, 1 added.

**An existing test changed.** `apps/web/src/screens/externalwallets.test.tsx`: its three fixtures of a wallet gain `nowOwn: null`, the field the answer gained. No assertion was changed.

**A line above corrected**: Group 4's line of what each row of the list says gains the one row that says otherwise. "Not twice, and not the estate's own" is still what the door does.

### Finding 4. The second heading of Holdings is answered where the caller says so, and not for want of an argument

**The fault.** `readHoldingsByNetwork` gave the external group, its statement, and every name and address to any caller that passed no `visibleHolderIds`. The register's roads ask `seesEverything(caller.sight)`; this read asked nothing, and took the absence of an argument for the answer. It failed open: a caller added later, or one that left the argument out for any other reason, would have been answered the external wallets. The road's own helper (`scope`) leaves the argument out where the caller's sight is not narrowed by holder, which is not the same question as `seesEverything`: that one also asks that it is not narrowed by wallet, as a client's seat is. No road of today reaches the read with such a caller (the Holdings roads refuse a client's seat before it), so nothing was shown to anybody who should not have seen it.

**The repair.** The read takes a required argument, `wholeEstate: boolean`, and answers the second heading only where it is exactly true and no holder is named. The one road that calls it (`readHoldings`, `routes/aer360.ts`, for the page and its file) sets it from `seesEverything(caller.sight)`, the register's own gate. Leaving it out is a type error. A caller that says it reads for the whole estate and also names the holders it may see has said two things that cannot both be so, and is answered the first group alone.

**The tests, red at `ff76058`.** Two added to `routes/externalholdings.test.ts`: a caller that says it does not read for the whole estate is answered one group though it names no holder, and nothing of an external wallet; one that says nothing is a type error, held by the compiler in the suite, and is answered one group where the compiler is not asked; one that says both is answered one group; and by the road, the person who is answered the register is answered the second heading and the person who is refused the register is not.

**No existing test was changed.**

### Finding 5. A reading that cannot be written is written not read, once; and the reading of one estate has a bound of time

**The fault, in its two parts.** The schedule awaits the reading inside its loop over estates and nights, so the time one estate's external wallets take is time every later night and estate waits, and nothing bounded it but the deployment's figure of how many may stand. And where the transaction that writes a reading threw (anything the pricing rethrows, any refusal of the database, a worth too large for its column among them), nothing was written: the wallet had no row for the close, was due again at the next wake, and was read from the chain again, at every wake until another close completed, with no count of attempts and no row saying it failed.

**The repair.**

- **A reading that cannot be written is written not read, at once** (`readExternalWalletsAtLatestClose`, `services/externalwalletreading.ts`). The wallet has its one row for the close, which says NOT READ with the reason "the reading of this wallet could not be recorded (`<code>`)", and no asset, amount or worth; it is not read again for that close. The code is the refusal's stored name, or the database's own five characters, on the failure or on what caused it; where the failure carries neither, the reason has no code. **Nothing of the failure's message is read, written or logged**: it is a driver's or a database's and can hold an address. The row is written by the reading's one writer (`writeReading`), under the same lock and the same two questions as a reading. Where not even that row can be written, the database is refusing the plainest row the table holds: nothing is written, it is logged, and the next wake reads the wallet, as it does after a stop.
- **The reading of one estate has a bound of time**, handed to it by the schedule (`within`): **the time between two wakes of the schedule**, `AER360_CLOSE_CHECK_MINUTES`. Once that much has passed since the reading began, no further wallet is begun. Those not begun have no row for the close and are read at the next wake, exactly as one the server stopped before is; one line of the log says how many. (Since Spec AER360-EXT-2, Holdings says of each of them "not read yet for this close" and gives no total over it, until its row is written; before, it left them out. Below.) A wallet that was begun is finished: how long one read may take is the chain reader's own bound on each call. The first wallet of a pass is always begun, so a pass with anything due always reads something.

**Decisions taken without an answer.**

1. **The stated number of attempts is one.** The reader offered a not-read row after a stated number of attempts, or a count of attempts. A count needs somewhere to be kept: a column or a table of this spec's migration, or the server's memory, which a restart empties; and either needs a figure nobody gave. One attempt needs neither. **What it costs**: where the database fails for a moment and answers the next, a wallet that would have been read at the next wake is written not read for that night, with the code, and is read at the next close. **The other road** was to try again a number of times first.
2. **The bound of time is the schedule's own interval, and no new figure.** So one estate's external wallets hold the other estates and nights back by no more than one wake at each call of the reading, and the wallets not begun wait exactly one wake. A deployment that changes how often the schedule wakes changes this bound with it.
3. **The bound stops wallets being begun; it does not abandon one that was.** Abandoning a read in flight would leave it reading the chain, and writing, beside the next close's own, which the brief forbids. So the whole reading can run past the bound by what the wallets already begun take, at most eight of them, each bounded by the chain reader.
4. **`walletsFailed` still counts a reading that could not be written**, whether or not the row that says so was. `walletsNotRead` is still of a network that could not be read.
5. **The Client Manual's sentence of the second state of a last reading** gains "or its reading could not be recorded", in this branch's own edition, 0.28 (built as 0.27; 0.28 since the join with main).

**The tests, red at `ff76058`.** In `services/externalwalletreading.test.ts`: one changed (next paragraph); and three added. A reading the database refuses every time, by a trigger that refuses every row that carries a balance as the database refuses a number out of range, is asked of the chain once: the first wake writes it not read with `22003`, and four later wakes find nothing due, ask the chain nothing of it and write nothing. Past a bound of one minute, by a clock handed to the reading, no further wallet is begun; those left are said in the log by their number and are read by later passes, each once. And by the schedule itself, where each read of an external wallet takes longer than the schedule's interval by the clock the reading reads, one wake reads some and not all, and the next reads the rest.

**An existing test changed, and why.** `services/externalwalletreading.test.ts`, "a reading that fails writes nothing, fails nothing, and is read at the next wake; the reading never throws". It held the behaviour this finding names as the fault: with the write refused once, no row, and the next wake read the wallet. It is now "a reading that cannot be written fails nothing and never throws: it is written not read for that close, with the failure’s code and nothing of its words; and only where not even that row can be written is nothing written, and the next wake reads it". It still holds that the reading never throws and that the estate's own close is as it was, to every column; it holds the old outcome (nothing written, read at the next wake) where both writes are refused; and it holds the new one where the first is. A comment above it says what it held before.

**Lines above corrected**, each saying what it said: Group 2's "It never touches the estate's own close", and item 6 of "Where the code would not allow the brief as written".

## What ran, what each printed, and what did not run

On the builder's machine, 16 December 2026, on the branch's last code. `./ci.sh` was not run as one command: it runs longer than the builder's bound. Its phases were run one at a time.

- **`yarn install --frozen-lockfile`**: "Done in 3.26s."
- **Lint**, `node_modules/.bin/eslint . --ext .ts,.tsx`: no error, five warnings, in `services/bitcoin/esplora.ts`, `services/chains.twodoors.test.ts`, `test/aapDouble.ts`, `packages/shared/src/bitcoinfee.ts` and `packages/solana/src/money.ts`, none of which this work touches.
- **Typecheck**, `node_modules/.bin/tsc --noEmit -p` for `apps/server`, `apps/web`, `packages/shared` and `packages/solana`: each printed nothing.
- **Tests, `packages/shared`**: 35 files, 658 tests, all passed.
- **Tests, `packages/solana`**: 4 files, 39 tests, all passed.
- **Tests, `apps/web`**: 51 files, 872 tests, all passed.
- **Tests, `apps/server`**, in the test database `aeraccounts_test_ext1c`, named with `TEST_DATABASE_NAME` and with no address on any command, in seven parts that together name every one of the 221 test files:
  - **211 suites ran and passed: 3,947 tests.**
  - **Four of them failed in their first run and passed when run again alone**, with the collision the brief names, a charter read back empty from the store of interviews another run on the machine was using: `routes/frontdoor.test.ts` (2 of 31, an agent not added with no charter written) and three suites of the watcher, which watches nothing where no charter is read, `services/incomingwatch.tworeads.test.ts` (6 of 9), `services/incomingwatch.cutsmaller.test.ts` (2 of 6) and `services/incomingwatch.held.test.ts` (6 of 6). Each was run again by itself, once, and passed whole. Neither a test nor the product was changed for it.
  - **Ten suites did not run.** Each builds the contracts for itself with `forge build` as it starts, and that did not succeed here ("Command failed: forge build"); the builder ran `forge` itself nowhere. They are `routes/dashboard.test.ts`, and `services/ceilingsroad.test.ts`, `execution.test.ts`, `gasroads.walk.test.ts`, `runroad.test.ts`, `spec110a.pay.test.ts`, `spec110b.approve.test.ts`, `spec117.sandbox.test.ts`, `specone1b.limit.test.ts` and `specplain2.limits.test.ts`: 108 tests, counted as skipped. Read by their imports, not run: none of them imports the register, the reading or the Holdings read.
  - **Found by the whole run, and repaired**: the demonstration seeder's suite, `seeddemo.test.ts`, five tests red on the migration's second form, where a reading was held to its run by a foreign key. See "Where the code would not allow the brief as written", 3.
- **The contracts phase** (`forge test`) was not run.
- **`yarn build`**: "Done in 11.51s."
- **The secret scan and the money-path scan** of `ci.sh` were not run as commands. Read against what was added: no key and no credential is written (the doors' addresses in the suites end in `.example` and `.invalid`), and no `parseFloat` or `toFixed` is added to the server.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

- **The figure of `AER360_EXTERNAL_WALLETS_PER_ESTATE`.** It has no default. Until it is set on production, the register is closed there: nothing can be added, and the page says so.
- **How many people must approve the adding or the removing of an external wallet.** The charter was never asked. One person's act is enough today, the author's or the approver's.
- **The three later parts**: watching what arrives at an external wallet; the proof by a signed message; and anything for payees.
- **Whether a Solana account that no key produces may be registered** (decision 4), and whether an agent's wallet of mock custody may (decision 5).
- **Whether removing should ask a second press** (decision 9).
- **A reading on demand**, outside the close: not built.
- **The joining with main**: the Spam list's branch holds a migration 0057 and an edition 0.27 of its own and is merged first. This branch's migration is renumbered then, and its edition with it. Nothing here depends on the number beyond the journal and its tests; `incomingwatch.migration.test.ts` no longer holds 0056 to be the ledger's last. **Done, by Spec AER360-EXT-2** (the section "Joined with main by Spec AER360-EXT-2", below): the migration is 0059 and the edition 0.28. This no longer waits.
- **A demonstration store's readings after the seeder resets its close record** (the third item above): kept, and shown as a wallet's last reading until a new close reads it.
- **A section for the Holdings room in the Client Manual**, which has waited since Spec AER360-HOLD-1.
- **The one test of the Actions page that can fail by the order of two rows written in one millisecond**, and **the file's writer, which does not mark a cell that begins as a formula begins**: both found, neither of this work, neither changed.
- **The ten suites that stand on built contracts**, which the session runs on the owner's machine.

# Joined with main by Spec AER360-EXT-2

**External wallets, joined with main, and one finding of the security reading closed. One merge commit, one commit for the finding after it, and one of this record alone. The join builds nothing, repairs nothing either side left, and changes no behaviour of either side.** Branch `feat/aer360-ext-2-joined-with-main`, which the session made at `81b27fc9`, the last commit of this spec (pull request 176, with the Fleet's own repair of its first reading), with no commit of its own. Written 16 December 2026. One pull request, opened by the builder at the end and never merged by it; it carries every commit of pull request 176 unchanged, and pull request 176 is closed by its merge. The brief is the law and this section is the record of how it was carried out.

## The owner's words

A named person, 16 December 2026, asked to merge external wallets: "Let's merge it." Told that the two pull requests were built side by side and meet, and that a short builder joins them; and asked whether that builder also closes the one finding of low weight the reading left: "Yes, agreed."

## Why

Main moved after this spec was built. It stands at `9b808956` (pull request 175, the Spam list: Spec AER360-SPAM-1, joined with main and repaired) and holds what this spec was built without: the Incoming transfers page, a person's mark, two migrations (0057 and 0058), edition 0.27 of the Client Manual, and kinds of the trail, refusals and a screen of its own. This spec was built on the main before it, `a32f77ab` (pull request 174), where the two sides last agreed.

## The merge

`git fetch origin`, then `git merge origin/main`, once. One ordinary merge commit, `c596eba5`, whose parents are `81b27fc9` and `9b808956`. It settles the thirteen files the join stopped on, renames the one migration, and changes with them the three comments of `db/schema.ts` that name the migration by its number, this file and this spec's entry of `CHANGELOG.md`. No history is rewritten: no rebase, no forced push, no squash. Nothing was committed to main.

## What the session found by a trial join, each verified

- **The join stopped on thirteen files, and on nothing else.** True, exactly those thirteen, with the places the session counted: `CHANGELOG.md` (one); `apps/server/drizzle/meta/_journal.json` (one); `apps/server/src/library/articles/manual/18-where-to-get-help.md` (two); `apps/server/src/library/corpus.ts` (one); `apps/server/src/library/manual.test.ts` (seven); `apps/server/src/services/specplain2.personlimit.test.ts` (two); `apps/server/src/services/incomingwatch.migration.test.ts` (one); `apps/server/src/services/audit.ts` (one); `packages/shared/src/actions.ts` (one); `packages/shared/src/refusals.ts` (two); `packages/shared/src/explain.test.ts` (one); `apps/web/src/emblems.test.tsx` (three); `apps/web/src/test/onthepage.register.ts` (one).
- **The cause of the three files of the manual is one.** True. Each side made the Client Manual's next edition and called it version 27, written 0.27: main's is the Spam list's, this branch's was external wallets'.
- **Both sides held a migration numbered 0057, and git did not stop on it.** True: after the merge the folder held `0057_a_persons_mark_on_an_incoming_transfer.sql`, `0057_external_wallets.sql` and `0058_incoming_transfers_are_read_newest_first.sql`, and git stopped only on the journal.
- **Seven files were changed by both and joined without a stop.** True, and each was read after the join:
  - `apps/server/src/db/schema.ts` holds main's index `incoming_token_transfers_ws_newest_first`, its table `incomingTransferMarks` and its amended comment on a deposit, and this spec's two tables, each whole; they stand in different places and do not meet.
  - `apps/server/src/http.ts` holds this spec's nine statuses, after the departments', and main's three, before `REQUEST_MALFORMED`, each whole with its comment; they do not meet, and neither was moved.
  - `apps/server/src/routes/index.ts` registers main's `registerIncomingTransferRoutes` beside the deposits' register and this spec's `registerExternalWalletRoutes` after the AER 360 rooms, each where its side put it.
  - `apps/web/src/App.tsx` holds both routes, `/incoming-transfers` and `/external-wallets`, and both marks of the sidebar (`incoming_transfers: 'payees'`, `external_wallets: 'wallets'`).
  - `apps/web/src/app.test.tsx` holds both rooms in its list of the sidebar, `incoming_transfers` beside `payees` and `external_wallets` beside `holdings`, and main's route in its table of routes. It passes as joined and was not changed.
  - `packages/shared/src/explain.ts` holds both screens in `SCREENS` and both rooms in `SIDEBAR`: Incoming transfers directly beside Payees, External wallets directly beside Holdings, as each spec's own test of the table holds.
  - Chapter 6 of the manual holds main's section Incoming transfers, after Payees, and this spec's section External wallets, after Wallets, each whole, main's first. Reference B (`17-references.md`) holds both sides' refusals, each under its own heading.

## Each file the join stopped on, and how it was settled

| File | How | Rule |
| --- | --- | --- |
| `CHANGELOG.md` | Every entry stands whole: this spec's entry at the head, then main's (Spec AER360-SPAM-1), as main has it. In this spec's entry: the migration is 0059 and the edition 0.28, each with a sentence saying what it was built as; the line of the existing tests changed says that the watcher's migration test is no longer this entry's; and one line is added at its foot, which records the join. | 4, 2, 3 |
| `drizzle/meta/_journal.json` | Main's entries 57 and 58 stand as main has them. This spec's entry is the last: `idx` 59, tag `0059_external_wallets`, and the time it already carried, 1797400000000, which is later than 0058's (1797328511000), so it was not changed. | 1, 2 |
| Chapter 18 | "This is version 0.28 of the Client Manual, of 16 December 2026." This spec's note is "What changed in version 0.28." and not one other word of it is changed. The note "What changed in version 0.27." under it is main's, the Spam list's, word for word as main has it. Both stand whole. | 1, 3, 4 |
| `library/corpus.ts` | The comment that tells the editions: "Version 27, written 0.27, of 14 December 2026 (Spec AER360-SPAM-1 …)" is main's, as main wrote it, and after it "Version 28, written 0.28, of 16 December 2026 (Spec AER360-EXT-1: external wallets, first part; built as version 27 while version 26 stood on main, and brought to main's version 27 by Spec AER360-EXT-2, a merge, where it takes the next figure), describes catalog version 22 still, exactly as edition 0.27 does", in the words the comment already uses of an earlier edition that met main the same way. `MANUAL_VERSION` is 28, and the comment on `MANUAL_VERSION_WRITTEN` says "0.28". | 1, 3 |
| `library/manual.test.ts` | Seven places. One is the list of what the suite imports from the shared package: both sides' names stand, main's first. Five are a comment that tells what a test held before, over an assertion both sides had changed alike: main's comment stands first, as main wrote it, and this spec's follows, saying what is now true. The seventh is the foot of the file, where this spec's three tests of its own chapter stand after the test both sides changed. The assertions are below. | 1, 3, 4, 5 |
| `services/specplain2.personlimit.test.ts` | Two places, the test's name and the comment over its one assertion of the edition. Main's words stand first in each and this spec's follow; the assertion is below. | 1, 3, 5 |
| `services/incomingwatch.migration.test.ts` | One place. Each side had changed the same assertion to the same effect, because each had laid a migration after 0056: where it read the ledger's last two rows, it reads the two from the other branch's row onwards. **Main's stands, as main wrote it, comment and assertion; this branch's own wording of it is gone.** The two assertions held the same thing, so nothing that was held is lost. | 1 |
| `services/audit.ts` | Both sides' kinds of the trail stand whole with their comments: main's `incoming_transfer.marked_spam` and `incoming_transfer.marked_not_spam` first, then this spec's `external_wallet.added` and `external_wallet.removed`. | 4 |
| `packages/shared/src/actions.ts` | One place, the names the table of words is written with: main's `AN_INCOMING_TRANSFER` first, then this spec's `AN_EXTERNAL_WALLET` and `EXTERNAL_WALLET_FIELDS`. The words of each side's kinds joined without a stop, each in its own group of the table. | 4 |
| `packages/shared/src/refusals.ts` | Two places, the codes and their sentences. In each, main's three of Incoming transfers stand first, whole with their comments, then this spec's nine of External wallets, whole with theirs. | 4 |
| `packages/shared/src/explain.test.ts` | Each side added one test of its own screen at the same place. Both stand whole: main's, "names Incoming transfers directly beside Payees, …", first; this spec's, "names External wallets directly beside Holdings, …", after it. No assertion of either is changed. | 4 |
| `apps/web/src/emblems.test.tsx` | Three places. The rooms that share a mark hold both, main's `'Incoming transfers': 'payees'` first, then `'External wallets': 'wallets'`. The two counts are below. | 4, 5 |
| `apps/web/src/test/onthepage.register.ts` | Each side registered the sentences of its own page at the same place. Both stand whole: main's `screens/IncomingTransfers.tsx` first, then this spec's `screens/ExternalWallets.tsx`. | 4 |

## The migration's new number, and every place that followed it

`apps/server/drizzle/0057_external_wallets.sql` is `apps/server/drizzle/0059_external_wallets.sql`, moved with `git mv` and with nothing in it changed: git records it as a rename of a file that is the same to the byte, and the file does not name its own number. No database anywhere has run it, so nothing is carried over. The places that named it by its number, each of which now says 0059:

- the journal's entry (above);
- three comments of `apps/server/src/db/schema.ts`, over `externalWallets`, over `externalWalletReadings` and on `runId`. The file joined without a stop; these three words are changed by rule 2 and nothing else of the file is;
- this file: Group 1's line of the register's files, and the paragraph at its head;
- this spec's entry of `CHANGELOG.md`.

No test names this spec's migration by its number, and no file of the pages or the packages does. The journal's own test (`routes/frontdoor.test.ts`: without a gap, in order, each entry matching a file of its own number) passes as joined and was not changed. The test databases of the join were of this branch's own: `aeraccounts_test_ext2a`.

## The manual's edition

- **Edition 0.27 is main's**: Spec AER360-SPAM-1's, of 14 December 2026. Its sentences in chapters 6 and 18 and in Reference B, its line in the corpus's comment and its own tests are as main has them, to the letter. One sentence of chapter 18 is not as main has it, because it is of the edition that stands and not of 0.27: "This is version 0.27 of the Client Manual, of 14 December 2026." is "This is version 0.28 of the Client Manual, of 16 December 2026."
- **Edition 0.28 is this spec's**, of 16 December 2026. It says everything this spec's edition said of external wallets and nothing more. It describes the same catalog version edition 0.27 does, version 22, with the same two questions given as version 24 words them: the questions have not moved.
- **The manual's own account names both in order**: in the corpus's comment, which runs from the oldest edition to the newest, 0.27 the Spam list and then 0.28 external wallets; in chapter 18, which runs from the newest to the oldest, the note of 0.28 and under it the note of 0.27.
- Chapter 6 and Reference B name no edition, so nothing of them followed the number.

## Each test that followed the join, and why

**None is removed, none is skipped, and no assertion is changed but those that hold the edition's number or the count of a list both sides added to.** They were found by running the suites as joined, and then by searching the server, the pages and the packages for `MANUAL_VERSION`, `MANUAL_VERSION_WRITTEN`, "0.27", "This is version" and "What changed in".

`apps/server/src/library/manual.test.ts`:

| Test | Before, on both sides | After |
| --- | --- | --- |
| "version 0.27 describes catalog version 22, with two questions given as version 24 words them; …" | `expect(MANUAL_VERSION).toBe(27);` and `expect(MANUAL_VERSION_WRITTEN).toBe('0.27');` | The name says "version 0.28 …"; `expect(MANUAL_VERSION).toBe(28);` and `expect(MANUAL_VERSION_WRITTEN).toBe('0.28');` |
| "the manual states "version 0.27" and every earlier edition in the same form, …" | On main `expect(edition).toContain('This is version 0.27 of the Client Manual, of 14 December 2026.');`; on this branch the same sentence with "of 16 December 2026." | The name says "version 0.28"; `expect(edition).toContain('This is version 0.28 of the Client Manual, of 16 December 2026.');` |
| "chapter 10 says what the forms now ask and show: …" | `expect(MANUAL_VERSION_WRITTEN).toBe('0.27');` | `expect(MANUAL_VERSION_WRITTEN).toBe('0.28');` |
| "Reference B carries the refusals of the security reading of 10 November 2026 verbatim: …" | `expect(MANUAL_VERSION).toBe(27);` | `expect(MANUAL_VERSION).toBe(28);` |
| "Reference B and the edition’s note carry what the readings of 12 November 2026 changed for a reader: …" | `expect(MANUAL_VERSION).toBe(27);` | `expect(MANUAL_VERSION).toBe(28);` |
| "the edition’s note says what the security reading of 12 November 2026 changed for a reader" | `expect(MANUAL_VERSION).toBe(27);` | `expect(MANUAL_VERSION).toBe(28);` |
| This spec's own, "chapter 6 has a section for External wallets …, and the note of version 0.27 records it (Spec AER360-EXT-1)" (this branch's side only) | The note read from "What changed in version 0.27." to "What changed in version 0.26.", and held to begin "What changed in version 0.27. External wallets:" | The name says "version 0.28"; the note is read from "What changed in version 0.28." to "What changed in version 0.27.", and held to begin "What changed in version 0.28. External wallets:". The three sentences held of the note are as they were. |

Main's own sentences of the note of 0.27, held in "the last chapter says the edition and the catalog version it describes, …", are not changed and pass. The test that walks every edition the chapter names, from 0.14 to `MANUAL_VERSION`, now asks for the notes of 0.27 and of 0.28, and both are there.

`apps/server/src/services/specplain2.personlimit.test.ts`:

| Test | Before, on both sides | After |
| --- | --- | --- |
| "THE WORDS FOLLOW THE TRUTH, behind the help: … and the manual at its edition (…)" | `expect(MANUAL_VERSION_WRITTEN).toBe('0.27');` | The name ends "(0.25 then; 0.26 since Spec AER360-CLOSE-1; 0.27 since Spec AER360-SPAM-1, joined with main by Spec AER360-SPAM-2; 0.28 since Spec AER360-EXT-1, joined with main by Spec AER360-EXT-2)"; `expect(MANUAL_VERSION_WRITTEN).toBe('0.28');` |

`apps/web/src/emblems.test.tsx`, where each side had added one room and counted fifteen:

| Test | Before, on both sides | After |
| --- | --- | --- |
| "renders one emblem per entry, and fifteen in the whole sidebar" | The name. Its assertion counts the table and is not changed. | The name says sixteen. |
| "covers all fifteen screens and wears every sidebar mark — …" | `expect(SCREENS).toHaveLength(15);` | The name says sixteen and names both rooms' marks; `expect(SCREENS).toHaveLength(16);` |

**No test of the journal followed the join.** `routes/frontdoor.test.ts` reads the journal and the folder and holds no number. `services/incomingwatch.migration.test.ts` holds what follows 0056 from the other branch's row onwards, in main's words, and passes with three migrations after 0056.

## What of one side breaks something of the other beyond what the rules name

**Nothing was found.** Every suite of both sides that could run passed as joined, with no change but those above; the account of the phases is below.

## Decisions taken without an answer in the join

No question was put to the owner. Each of these is the builder's reading and can be turned over at the pull request.

1. **The working folder stood on `main`, and the builder switched it to this branch** (`git checkout feat/aer360-ext-2-joined-with-main`) before anything was changed. The brief's list of commands does not name that one; the brief says to work on this branch and no other, and there is no other way to be on it. Nothing was committed to main.
2. **The journal entry keeps the time it had**, 1797400000000. The rule asks a time later than 0058's, and it already was.
3. **Where both sides changed one assertion to the same effect** (`incomingwatch.migration.test.ts`), main's wording stands alone and this branch's is dropped, by rule 1. Keeping both would have held one thing twice.
4. **The import list of `manual.test.ts` and the names at the head of `actions.ts`** are not entries of a list a person reads, but the join stopped on them; they are settled as the lists are, main's first.
5. **In `http.ts` the two sides' statuses do not meet** and each stays where its side put it; this spec's stand above main's there, as git joined them. Moving either would have been a change the join did not need.
6. **Chapter 18's first sentence is the edition that stands**, 0.28 of 16 December 2026. Main's sentence there said 0.27 of 14 December 2026; it cannot stand beside it, and the note of 0.27 keeps main's every word.
7. **Lines of this file that named 0057 or 0.27 of this spec's own** say the new figure and, in the same line, what it was built as, so the record still says what was built. The lines that tell what ran on 16 December 2026 before the join are left as they were written.

## The finding closed: a wallet due for the close that has no row for it stands as not read

In a commit of its own after the join. The Fleet's security reading of pull request 176 at `81b27fc9` (16 December 2026) left one finding, of low weight, and the owner ruled it closed here.

**The fault, as the reader wrote it.** Holdings gives whole totals under "External wallets" while a wallet due for that close has no row. `externalLinesAtClose` (`apps/server/src/services/closeread.ts`) built the second heading only from the rows of `external_wallet_readings` for the close's run. Since the repair of the first reading (finding 5, above), a wallet that stood when the run finished can have no row for it in two cases: it was not begun because the bound of time passed, or both its reading and the row that says so were refused by the database. Such a wallet was absent from the answer, and the lines of its network gave a total and a worth summed from the other external wallets as if they were whole. That broke the rule this page keeps for itself: not read is never zero, and a part that was not read is never left out of a figure shown as whole. A third case is the same and is closed with them: the moments between a close's finish and the reading coming to a wallet.

**The cure, and nothing beside it.** In `externalLinesAtClose`, and in its one call, which hands it when the run finished:

- The estate's external wallets that stand are read too (`standingExternalWallets`, the register's own read, which was there and is not changed). Each that was added at or before the run's finish, is not now one of the estate's own (`nowTheEstatesOwn`, asked in the one read of the estate's own rows the function already made) and has NO row for the run is placed as NOT READ under its network, with the reason **"not read yet for this close"** (`EXTERNAL_WALLET_NOT_READ_YET_FOR_CLOSE`), by the same `linesOf` and in the same shape as a wallet the reading wrote not read. So the lines of that network give no total and no worth, and the wallet stands under them with its name, its address in full, no amount and the reason; where no other holds anything on that network, the network has one line that names no asset.
- **The file carries the same**, with no change to `services/holdingscsv.ts`: it is written from the same read, so the lines of that network carry no figure and the number not read, and the wallet's row carries no figure and the note "could not be read: not read yet for this close".
- **The shared shape is not changed**: the reason stands where a wallet's reason already stands (`unread`).
- **These are exactly the wallets the reading holds due for the close** (`readExternalWalletsAtLatestClose`: stands, added at or before the run's finish, not now the estate's own, no row for the run). So what Holdings says of such a wallet stops being said when the reading writes its row, at the next wake.
- **WHEN**: on every read of Holdings, the page and its file, by a person who may see the whole estate, for the close the page is read from. **HOW MUCH**: one read of the estate's standing external wallets, which the register holds to the deployment's setting. Where such a wallet has no row and none had before, the read of the estate's own rows that asks whether an address is now the estate's own is made too, as it already was wherever a wallet had a row. **It writes nothing, reads no chain, and changes no row of any table.**
- **Unchanged**: the first heading; every total of the estate; the reading at the close; the register and its doors; what a wallet that HAS a row says; and what a person of narrowed sight is answered, which is the first group alone.

**Enforcement site touched: the Holdings read** (`readHoldingsByNetwork`, through `externalLinesAtClose`). No other.

**Decisions taken without an answer, loudly.** Each is the builder's reading and can be turned over at the pull request.

1. **A wallet due and not read is placed even where NO external wallet has a row for the close, so the second heading then stands with nothing but wallets not read yet.** The cure's words are "place each", on every read; and a heading that appeared only once some other wallet had been read would say of the same wallet two different things by what happened to another. **What it costs**: between a close's finish and the reading, which follows it at once, Holdings shows the second heading with every external wallet as not read yet for this close and no figure, where it showed one heading; and a line of this record (decision 17 of the first part) and one assertion of an existing test, which held one group there, are corrected. **The other road** was to place a wallet with no row only where another wallet has one: no existing assertion would change, and a close of which nothing has been read yet would show one heading, saying nothing of the wallets that wait.
2. **A wallet that is removed is not placed, whenever it was removed**, though the finding's words are "not removed before" the run's finish. A removed external wallet is shown nowhere but on the trail and is read no more, with a row or without one; the page's own sentence says that removing one takes it off Holdings; "not read yet" would be false of a wallet that will never be read; and only the wallets that stand are held to the deployment's setting, so only that read is bounded. So where a wallet due and not read is removed, the lines of its network are of the wallets that stand, as they are where a wallet that had a row is removed. **The other road** was to keep placing a wallet removed after the run's finish, for that close, by a read that no figure bounds.
3. **A run that records no finish places nothing.** The reading reads nothing for such a run, so nothing was due for it. The close writes the finish with the word "complete".
4. **The reason is the brief's own words, in lower case, as the reading's reasons are**: the page puts "Could not be read:" before it, and the file "could not be read:".
5. **Whether a wallet stood at the run's finish is asked of the standing rows after they are read, and not in the statement that reads them**, so that the register's own read serves and nothing of the register is changed. The two clocks are kept to the millisecond, as the reading compares them.
6. **The one line of `docs/specs/aer360-hold-1-holdings-by-network.md` that this makes untrue is not corrected**: that file is outside what this brief lets the builder change. Its paragraph "Since Spec AER360-EXT-1 (16 December 2026) there are two." says the second group is answered where "a standing external wallet has a row for the close the page is read from"; since this cure it is also answered where one was due for that close and has none. It waits on the owner.
7. **The Client Manual is not changed and its edition does not move.** No sentence of it says what Holdings shows of a wallet with no row, so none is made untrue; and its chapters are outside what this brief lets the builder change for the finding.

**The tests**, in `apps/server/src/routes/externalholdings.test.ts`, five added, each run on the code before the cure and then after it. Every wallet with no row in them is left so by the reading itself, stopped by its own bound of time after the oldest wallet.

| Test | Before the cure | After |
| --- | --- | --- |
| "with one external wallet read and a second on the same network that has no row for the run, that network's lines give no total and no worth and name the second as not read, with the reason; the file says the same; and the read writes nothing" | Red: the second wallet was absent, and Base's two lines gave the first wallet's figures as their totals. | Green. It also holds that every row of the readings is what it was after the page and the file were read, and that the next wake reads the wallet and the lines then give their totals. |
| "a wallet added after the run finished is not placed, …; and where the only wallets standing were added since, there is no second heading" | Red, in what it holds of the wallet that is due. What it holds of the wallets added since was so before. | Green. |
| "a wallet removed before the run finished is not placed; and one that is due and is then removed is off Holdings as every removed wallet is, …" | Red, in what it holds of the wallet that is due. What it holds of the removed wallets was so before. | Green. |
| "a person of narrowed sight is answered one group, as before, with a wallet due and not read behind the second: …" | Red in its one line that holds the person who sees the whole estate to be answered the wallet that is due. Everything it holds of the person of narrowed sight was so before, as the brief says. | Green. |
| "with every due wallet holding a row, the answer is to the last figure what it was: …" | **Green, and meant to be**: it holds the whole second group, every line, figure, wallet and word, as the code before the cure answered it. | Green, unchanged. |

**The brief says "each red before the cure". Said plainly: four were, and the fifth cannot be, since what it holds is that nothing changed.** The parts of the second, third and fourth that hold what must NOT be placed were true before the cure as well.

**An existing test changed, and why.** One, in the same file: "a person of narrowed sight is answered the first group alone, and nothing says a second exists; with no external wallet, with none read for this close, and with the one that was read removed, there is one group, as before". With a wallet standing and no row for the close, it held `groups` to be `['estate']`: one group, and nothing said of the wallet. That is the leaving out the finding names. It now holds two groups there, the second with one line of the wallet's network that names no asset and gives no figure, and the wallet under it not read, with the reason; its name says so, and a comment above it says what it held. Every other assertion of that test is as it was. Changed by the cure (decision 1); read, and not run, to be false after the cure as it stood.

**Lines above corrected**, each saying what it said: Group 3's first two lines; decision 17 of "Every decision the builder took without an answer"; the line of the Holdings tests; item 3 of "Where the code would not allow the brief as written"; and the line of finding 5 on the wallets not begun.

## The commits of Spec AER360-EXT-2

| Commit | What |
| --- | --- |
| `c596eba5` | The merge. Its parents are `81b27fc9` and `9b808956`. |
| `3a07320d` | The finding closed: `externalLinesAtClose`, its five tests and the one existing assertion, this record and the changelog's line. |
| The commit after it | This record alone: the phases run on `3a07320d` and what each printed, what did not run, what the doorway refused or held, and what waits. It names the two commits before it, so it could not be in either. No code and no test is in it. |

The brief counts one merge commit, one commit for the finding, and at most one more if a test must follow the join. No test needed a commit of its own: each that followed the join is in the merge. The third commit is of the record, which the brief asks to carry the phases run, and they were run on the finished code.

## The phases run, and what each printed

On the builder's machine, 16 December 2026. `./ci.sh` was not run as one command: it runs longer than the builder's bound. Its phases were run one at a time, each in the foreground with its output written to a file under `/tmp` and read from there. The tests were run on `3a07320d`, the last code.

- **`yarn install --frozen-lockfile`**: "Done in 3.78s."
- **Lint**, `node_modules/.bin/eslint . --ext .ts,.tsx`, after the join and again after the cure: "5 problems (0 errors, 5 warnings)", in `services/bitcoin/esplora.ts`, `services/chains.twodoors.test.ts`, `test/aapDouble.ts`, `packages/shared/src/bitcoinfee.ts` and `packages/solana/src/money.ts`, none of which this work touches; the five the first part's account names.
- **Type check**, `node_modules/.bin/tsc --noEmit -p` for `packages/shared`, `packages/solana`, `apps/server` and `apps/web` after the join, and for `apps/server` again after the cure, which touched no other workspace: each printed nothing.
- **Tests, `packages/shared`**: 36 files, 666 tests, all passed.
- **Tests, `packages/solana`**: 4 files, 39 tests, all passed.
- **Tests, `apps/web`**: 53 files, 891 tests, all passed.
- **Tests, `apps/server`**, in the test database `aeraccounts_test_ext2a`, named with `TEST_DATABASE_NAME` and with no address on any command. The database answered. **Of the 225 test files, 215 were run, in six parts that together name every one of them, and all 215 pass: 3,983 tests.**
  - **The part run together, to show none disturbs another, 38 files, 497 tests, all passed in one run**: the close (`dailyclose`, `routes/holdings`, `holdings.networks`, `sol114.holdings`, `consolidation`, `closeread`); the watcher (`incomingwatch` and its fifteen parts, `chains.incomingtransfers`, `db/watcherschema`); the Spam list (`routes/incomingtransfers` and its two parts) and the deposits' register (`routes/payees`, `counterparties.tworoads`, and `incomingwatch.deposits`, which is one of the watcher's fifteen); external wallets (`routes/externalwallets`, `externalwalletsnotoffered`, `externalwalletsnowown`, `routes/externalholdings`, `externalwalletreading`); and with them the journal's test (`routes/frontdoor`), the manual's (`library/manual`), the edition's (`specplain2.personlimit`) and the demonstration seeder's (`seeddemo`). The same 38 were run together once on the merge before the cure: 492 tests, all passed.
  - The other five parts: 34 files, 670 tests; 33 files, 558 tests; 49 files, 1,011 tests; 31 files, 772 tests; 30 files, 475 tests.
  - **One test failed in its part and when run again alone, and passed the third time: `routes/actions.test.ts`, "says by whom, on what and when, and who signed, from the record".** It is the test the first part's account names under "Found, and left as it stands": it writes four acts of one run one after another and holds the order the page gives them, and the page orders a request's acts by when each was written, to the millisecond, and then by the row's id, which is random. Here the two signatures were written within one millisecond and were given in the other order ("Cara Approver" before "Ben Approver"), twice running; the third run by itself passed, 8 of 8. It is not the collision the brief names, and it is not of the join: neither side changed that test, the Actions route or its service. Neither the test nor the product was changed for it. It waits on the owner, as it did.
  - **No test failed with the collision the brief names** (`INTERVIEW_NOT_FOUND`, "No such interview", a 401, a foreign-key failure in its set-up, a charter or an interview read back empty): none, in any part.
- **`yarn build`**: "Done in 13.80s."

## What did not run, exactly

- **Ten suites of the server, which stand on built contracts, were not started**: `routes/dashboard.test.ts`, and `services/ceilingsroad.test.ts`, `execution.test.ts`, `gasroads.walk.test.ts`, `runroad.test.ts`, `spec110a.pay.test.ts`, `spec110b.approve.test.ts`, `spec117.sandbox.test.ts`, `specone1b.limit.test.ts` and `specplain2.limits.test.ts`. Each reads the built contracts through `test/fixtureToken.ts` or `test/gasRoad.ts`, which run `forge build` themselves where the contracts are not built. The doorway refuses a builder `forge build`, and starting such a suite would have had the suite run it; so they were left off every command, where the first part's builder started them and they failed at that step. Read by their imports, not run: none of them imports the Holdings read, the register, the reading or anything of the Spam list.
- **The contracts phase** (`forge test`) was not run.
- **The secret scan and the money-path scan** of `ci.sh` were not run as commands. Read against what was added: no key and no credential is written, and no `parseFloat` or `toFixed` is added to the server.
- **`./ci.sh` as one command** was not run.

The session runs the whole gate on the owner's machine before the merge.

## What the doorway refused or held, and what was done

Nothing that was refused was run another way.

1. **Refused**: one command that held a script to rewrite the journal, with `git mv` and three listings after it ("DENY", rule 197). The journal was settled with the edit tool, and `git mv` was run by itself, as the brief words it.
2. **Refused**: one command that asked git whether the brief's own file is tracked and, after it, changed three comments ("These paths are never changed: .github/workflows, .git/info, SPEC.md", rule 207). The command named the brief's file only to ask of it; nothing was to change it. The three comments were changed with the edit tool, and the brief's file was named on no command again.
3. **Refused by the owner, with his line**: one command that counted the marks left in each file, "since it holds a substitution of a command". The same was asked with the search tool.
4. **Refused by the owner, with his line**: the four type checks as one command that printed each one's result, "since it holds an expansion that is no variable written whole". Each was run by itself.
5. **Held, and no answer came**: the merge commit, written with its output sent to a file, waited fifteen minutes and twenty-five seconds on a hold ("the hold … is still waiting after 15m25s, the hook's budget; the call did not run … ask again once it is answered"). By the owner's ruling of 30 November 2026 the builder did not wait on it: a hold is not a refusal, and the hook says to ask again, so the commit was asked again, written plainly, with a shorter message and nothing sent to a file. It ran. That is why the merge commit's message is shorter than this repository's habit.

## What waits on the owner, of Spec AER360-EXT-2

- **Whether the second heading should stand where no external wallet has yet been read for the close** (decision 1 of the finding): it does, saying of each wallet due that it is not read yet. The other road is named there.
- **Whether a wallet removed after the run finished should still be said to be not read for that close** (decision 2 of the finding): it is not, as no removed wallet is shown.
- **One line of `docs/specs/aer360-hold-1-holdings-by-network.md`** that the cure makes untrue and the builder could not correct (decision 6 of the finding).
- **The one test of the Actions page that fails by the order of two rows written in one millisecond.** It failed twice running here. It has waited since the first part.
- **The ten suites that stand on built contracts, the contracts phase and the whole gate**, which the session runs on the owner's machine before the merge.
- **Every other finding of either pull request's security reading**: none is repaired here, by the brief.
- Everything the first part's own list names above, but the joining with main, which is done.

# Finished by Spec AER360-EXT-3

**18 December 2026. The three things this record names as not built, and Bitcoin, are built by Spec AER360-EXT-3; its record is `docs/specs/aer360-ext-3-external-wallets-finished.md`.** Read it before relying on any line above that says otherwise. What it makes untrue here, each said once:

- **"The three things not built, and why."** Its movements are read, as far as the repository's doors read them, and shown on the wallet's own page; what those doors do not read is said there as not read. The proof by a signed message is built. A wallet can be put forward as a payee by one press on the payees' own road, which approves nothing.
- **"Bitcoin is never offered."** It is offered where the deployment's Bitcoin road is built, and read from the wallet's address through the estate's own Bitcoin sources.
- **"Nobody has proven to AER 360 who controls it", said of every external wallet.** It is said of every one that has no proof. One that has is said to be proven, on its date, by a signed message, and by whom the proof was brought.
- **The sentence of the act of adding one on the Actions page** says what was so when it was added.
- **"Nowhere a payment's source or a payee is chosen: nothing was built."** Nothing offers an external wallet as a payment's source, as before. The one press that proposes its address as a payee's is on its own page, and `routes/externalwalletsnotoffered.test.ts` passes unchanged.
- **Still not built**: renaming an external wallet; a reading on demand; any total across the two headings; paying from one, ever.
