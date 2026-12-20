# Spec AER360-EXT-4 (AERAccounts, AER 360) — On pull request 185: the three findings of low weight its last reading left, closed

Brief written 18 December 2026, Melbourne, by the AER PRODUCTS session. Branch `feat/aer360-ext-3-external-wallets-finished`, the branch of pull request 185, begun for this spec at `feba7e9dd51ae8863a724fba7b5c5f3c4337afe5`. Three commits of code, one for each finding, each with its tests and each pushed when its tests passed (`0318ce0`, finding 1; `5d87496`, finding 2; `b49a536`, finding 3); one that changes two made-up names in finding 3's test and nothing else (`14216ac`); one for this record, the closing section of the record of Spec AER360-EXT-3 and the changelog's entry (`b1a8bb4`); and one that adds to this record what the doorway refused after it. Nothing rebased, nothing forced, nothing squashed, no pull request opened, nothing merged, nothing committed to main. The brief is the law and this file is the record of how it was carried out.

The owner's ruling, 18 December 2026, shown what the readings left on the pull requests of the day: "repair it". His word of the day before: "We are repairing all the lows". His standing law: "we are enforcing everything that we say to the client or that the client has requested", and "You cannot hard-code any number. The question is in the policy ... The customer decides the policy, and we do what the policy says."

## Said first

1. **ALL THREE FAULTS WERE THERE, AND ALL THREE ARE CLOSED.** Each was found by the code, in the files the finding names read whole and in the files the reader said it could not open. None was contested. Each has a test that was red at `feba7e9d` by a run and is green now.
2. **FINDING 1 IS HEAVIER THAN LOW, AS THE READER SUSPECTED.** `db/client.ts` holds what the record of this branch said of it: one pool for every estate, ten connections by default, and no bound on the wait for one. Shown by a run at `feba7e9d`: twelve requests at one moment for one wallet, on either road of the proof, were never answered, and the server answered nothing after them. One author or approver of one estate could leave every estate unanswered. It is closed.
3. **NO MIGRATION.** No finding needed one. The journal is as it stood.
4. **NO TECHNICAL CONSTANT WAS MADE.** No finding needed a bound of time, of number or of length. The heading "Technical constants, for the owner's review" stands below and says so.
5. **NO CLIENT'S FIGURE, FLOOR OR DEFAULT IS MADE A RULE.** Nothing of the question catalogue, the compiler or any law's home is touched.
6. **ONE FILE OF MAIN'S OWN WORK IS TOUCHED, WHICH FINDING 3 NAMES**: `services/incomingtransfers.ts`, in `knownAddressesOf` and beside `KnownAddress`. The change adds to what that read answers and takes nothing from it; the Incoming transfers page reads what it read and says what it said. Its three suites pass unchanged.
7. **THE READER'S "BETTER" WAY FOR FINDING 2 IS NOT BUILT.** It is a page that renders the status from its own field, apart from any name. The page is `apps/web/src/screens/ExternalWallets.tsx`, which no finding names, and the brief fences this work to the files the findings name so that six branches still join. The reader's first way is built, and it closes the fault. The row already carries the status and the name each in its own field. It waits on the owner.
8. **THE SAME SHAPES SEEN OUTSIDE WHAT THE FINDINGS NAME, AND LEFT AS THEY STAND**, each said under "What remains": one sentence of the first part's (a wallet's name between marks in the refusal of an address that already stands); two sentences of the wallet's page and one of the Incoming transfers page that set a name inside a sentence with no marks round it; and the Incoming transfers page's own mark of a possible imitation, which is silenced by an address known on any network.
9. **THE DOORWAY REFUSED THE REMOVAL OF THE TEST DATABASE**, so `aeraccounts_test_ext4a` and its answer stores stand on the builder's machine (under "What the doorway refused"). **AND TEN SUITES OF THE SERVER DID NOT START**: the ten that stand on built contracts, which the brief says the doorway does not let a builder build. Every other test file of `apps/server` ran, 251 of 261, all green. The contracts phase did not run. The gate's two scans were not run as that script runs them. They are named under "What ran and what did not".
10. **THE WORKING FOLDER STOOD ON `main`**, with no `node_modules`. The builder switched it to the branch with `git checkout`, a command the brief's list does not name, since the brief says to work on this branch and no other; and ran `yarn install --frozen-lockfile`. Nothing was committed to main.
11. **TWO MADE-UP NAMES OF FINDING 3'S TEST WERE CHANGED AFTER ITS COMMIT WAS PUSHED, AND THE FIRST ONES STAND IN HISTORY.** The brief says to name no other company. The case as first written, in `b49a536`, named its second payee and an agent with two invented names that could each be read as a company's. The builder saw it while writing this record and replaced both in `14216ac`: the payee with a name this repository's own suites already use, the agent with a word for what it does. History is not rewritten, so `b49a536` holds the first two; the head holds neither, and no commit's message, this record, the changelog or the pull request's text names them.

## What was read first

`CLAUDE.md`; the record of Spec AER360-EXT-3, whole, with its section on the reading of `e579cf4`; the twelve commits of this branch since main, by `git log`. Then, for each finding, the files it names, whole, and what it could not open:

- `apps/server/src/db/client.ts` (finding 1, "I could not open `db/client.ts`");
- `apps/server/src/services/externalwalletproof.ts`, `apps/server/src/routes/externalwallets.ts` and `apps/server/src/services/externalwallets.ts`, whole; `services/bitcoin/keypoint.ts` and `appendAudit` of `services/audit.ts`, which the roads of the proof call inside their transaction;
- `packages/shared/src/wire.ts`, the words of external wallets, whole;
- `apps/server/src/services/externalwalletmovements.ts`, whole; `apps/server/src/services/incomingtransfers.ts`, `ownAddressesOf`, `knownAddressesOf` and `imitationOf` with the where-clause the reader could not open; `shownAlike` of `packages/shared/src/incomingtransfers.ts`; the columns of `payee_addresses` and of an agent's row in `db/schema.ts`.

The reader said of its whole reading that the tool it was given refused every path of the clone, so the changed files were read only as the diff shows them and its line numbers are approximate. Here each file was read whole, and the lines below are the files' own at the head of this work.

## Finding 1 (low; found to be heavier). The two roads of the proof held a transaction and the wallet's lock while they waited for a second connection of the pool

**What it said.** `askForProofMessage` and `bringProof` open `ctx.db.transaction`, take `pg_advisory_xact_lock` on the wallet inside it, and then await `args.nowOwn(row)`; the route builds that callback as `nowTheEstatesOwn(ctx.db, …)`, which queries through the pool. So the request that holds the lock also holds one connection and waits for another, while every other request for the same wallet holds a connection waiting for the lock. The reader could not open `db/client.ts` and rated what it was given.

**What was so in the code.** Exactly that.

- `db/client.ts`, whole, eighteen lines: `createDb(url, max = 10)` is `postgres(url, { max })` and nothing else. One pool for the process, so for every estate; ten connections by default (`app.ts` hands it no number); no setting bounds how long a query waits for a connection.
- `services/externalwalletproof.ts` at `feba7e9d`: both roads called `standingUnderLock(db, …)` on the transaction and then `await args.nowOwn(row)`, a callback that took the row alone.
- `routes/externalwallets.ts` at `feba7e9d`: `nowOwnOf` answered `nowTheEstatesOwn(ctx.db, caller.workspace.id, [row])`, on the pool.
- Every other read and write of the two roads was already the transaction's own: the row, the estate's name, the messages, and the row of the trail (`appendAudit(db, …)`, which reads the actor's department through the handle it is given).

**Shown by a run at `feba7e9d`.** The harness's pool holds five connections. Twelve askings at one moment for one wallet were never answered; the case ended at its bound of sixty seconds, and the hooks of the cases after it ended at theirs, the server answering nothing. Twelve signatures brought at one moment, run alone, the same; twelve signatures that prove nothing, run alone, the same.

**What is so now.** The reader's first way: the callback is handed the transaction.

- `NowOwnWithin` (`services/externalwalletproof.ts`, line 677) is `(within: Db, row) => Promise<boolean>`. Both roads call `args.nowOwn(db, row)` with their own transaction (lines 704 and 760).
- `nowOwnOf` (`routes/externalwallets.ts`, lines 395 and 396) answers `nowTheEstatesOwn(within, …)`.
- So a road of the proof works on ONE connection from its lock to its last write, and waits for no other while it holds the lock. A request that waits for the lock holds its one connection and nothing else; the holder needs none of theirs.
- **Nothing leaves the database under the lock.** What `nowTheEstatesOwn` reads was followed to its end: `estateOwnAddresses` reads the estate's wallets, keys, agents and recovery right, and for a Bitcoin address `walletBitcoinAddresses` (`services/bitcoin/keypoint.ts`), which reads the register and the estate's births on the trail and derives addresses in the process; every read is through the handle it is given, and none asks a network, a provider or the access platform.
- No sentence, no refusal, no status and no order of judgment is changed.

**Tests.** `routes/externalwalletproof.atonce.test.ts`, new, three cases, each red at `feba7e9d` by a run and green now, in the manner of the press's twelve-at-once case:

- twelve askings at one moment for one wallet are each answered; twelve messages were given, each with its own word, one waits and eleven were replaced; twelve rows of the trail; and the server answers on, the row saying the message that waits;
- twelve signatures brought at one moment, by the two people who may, turn about: one proves the wallet, eleven are told the message was used (`EXTERNAL_WALLET_PROOF_MESSAGE_USED`); one proof and one row of the trail; and the server answers on;
- twelve signatures that prove nothing, at one moment: each refused `EXTERNAL_WALLET_PROOF_OTHER_ADDRESS`, nothing of the wallet changed, and the server answers on.

The twenty-one cases of `routes/externalwalletproof.test.ts` and the two of `routes/externalwalletproof.bound.test.ts` pass unchanged.

## Finding 2 (low). A payee's name was set raw between the quotation marks of the sentence that says how an address stands

**What it said.** The pull request closed this vector for a wallet's name in two sentences (`namedInASentence`) and left it open in `externalWalletIsPayeeSaid`, `externalWalletAlreadyPayeeSaid`, `externalWalletPutForwardDoneSaid` and `otherMessageSentence`, each of which writes the name between the marks as given. A wallet named `X”, where it stands approved. “Y` and put forward makes its row say that the address stands approved, before the true standing; the same is reached by a hand-typed `displayName` on `POST /v1/payees` for the wallet's address. The External wallets page shows only this sentence of the standing.

**What was so in the code.** Exactly that. `packages/shared/src/wire.ts` at `feba7e9d`, lines 1774 to 1796: the three sentences each wrote `“${args.payeeName}”`. `services/externalwalletproof.ts`: `otherMessageSentence` wrote `“${otherName}”`. `payeeStandings` (`services/externalwallets.ts`) hands the first the payee's `displayName` as the payees' register holds it. The press hands the other two the wallet's own name, and the standing payee's.

**Shown by a run at `feba7e9d`.** The press answered: `The address was proposed as a payee’s address, under the payee “X”, where it stands approved. “Y”. Nothing is approved by that: …`. The row of a payee typed by hand said: `This address is in the payees’ register, under the payee “Z”, where it stands approved. “Q”, where it stands proposed, and not yet sent for approval. …`. And the refusal of another wallet's message said: `… for the external wallet “B”. This wallet is proven. “C”, not the one asked for this wallet. …`.

**What is so now.** The reader's first way: each of the four sets the name through `namedInASentence` (`wire.ts`, lines 1792, 1800 and 1808; `externalwalletproof.ts`, line 601). The name stands between the sentence's own marks; every double quotation mark inside it, straight, curled, angled, primed or wide, is written as a single one, and single marks side by side as one. What follows the closing mark is AER 360's, and is the register's own status. A name that holds no such mark is said to the letter as it was, so no existing assertion moved. The name is still kept, and answered in its own field, as it was given (`ExternalWalletPayeeView.payeeName`, the wallet's `name`, the payee's `displayName`), and the status in its own (`whitelistStatus`).

**Not done, and why.** The reader's better way, "have the row carry the status as its own field that the page renders, apart from any name". The row carries it already; rendering it is the page's, and the page is outside the files this finding names (said first, 7).

**Tests.** `routes/externalwalletnames.test.ts`, new, three cases, each red at `feba7e9d` by a run and green now, through real sessions and the real roads:

- a wallet named `X”, where it stands approved. “Y`, put forward: the press's sentence, the row's sentence and a second press's sentence, each to the letter, each with one opening and one closing mark; what follows the closing mark of the row's sentence is the true standing; the wallet's name and the payee's are answered as given;
- a payee typed by hand under such a name, in curled, straight and angled marks and in two single marks side by side, for an address that stands as an external wallet: the row's sentence and the press's, the same;
- a wallet named `B”. This wallet is proven. “C`, and another wallet's key signing its message: the refusal to the letter, with one pair of marks; nothing proven of either.

The ten cases of `routes/externalwalletpayee.test.ts` pass unchanged, the sentences they hold to the letter among them.

## Finding 3 (low). The wallet's page said "This is an approved address of your payee" without holding the network

**What it said.** `knownAddressesOf(db, workspaceId, own)` takes no network, `KnownAddress` carries none, and the page compares the lower-cased address alone. A sender on Base is said to be an approved address of a payee when that address was approved on Ethereum only. A payee's approved address that is a contract's on one network can be another party's on another; whoever controls it there sends one unit of a listed token, and the page affirms the stranger's sender in AER 360's own sentence, with no imitation mark because the address is "known". The reader could not open the where-clause of `knownAddressesOf`.

**What was so in the code.** Exactly that.

- `services/incomingtransfers.ts` at `feba7e9d`, `knownAddressesOf`: the read selected a payee's name, the address and its standing, of every address of the estate's payees that is not rejected. It selected no network, and its where-clause names none: the estate, and the standing. So the missing network the reader showed by the signature and the type is so in the query.
- `services/externalwalletmovements.ts` at `feba7e9d`, `knownAs`: an address in the estate's own map was said as its own wallet, whatever network its rows record it on (`OwnAddress.chains` was not asked); otherwise an address in `known` was said as the payee's whose entry stood first under what it is shown as. And `imitationOf` was handed `known`, the addresses of any network.
- The payees' register approves by network: `payee_addresses.chain`, unique with the payee and the address. The suite of the press on this branch holds that "on another network the same address is another address".

**Shown by a run at `feba7e9d`.** A sender on Base whose address is approved on Ethereum only was answered `This is an approved address of your payee Southbank Consulting.`

**What is so now.**

- **`knownAddressesOf` answers the network too** (`services/incomingtransfers.ts`, line 507), in a third thing beside its two sets: `approvedOn`, every approved address, by the address in lower case, with each network the register approves it on and the payee it is approved for there (`ApprovedOn`, line 458). From the same one read; the select gains the one column. **Nothing of `known` and `shownAs` is changed**, and the Incoming transfers page reads them as it did.
- **The page holds each on the movement's own network** (`knownAs`, `services/externalwalletmovements.ts`, line 624), which is the wallet's, since every movement of a wallet is on its network. In this order: the estate's own wallet, where its rows record the address on this network; a payee's approved address, where the register approves it on this network; then, **on another network only, exactly that**: recorded as the estate's own on which networks, or approved on which networks and for which payee on each.
- **The two new sentences** (`externalWalletCounterpartySaid`, `packages/shared/src/wire.ts`, line 1960):
  - "This is not an approved address of a payee on Base. The same address is approved on another network only: on Ethereum, as an address of your payee “Southbank Consulting”. The payees’ register approves an address network by network, and on another network the same address can be another party’s, so nothing here says that your payee sent this."
  - "This estate’s records do not hold this address as one of its own wallets on Base. They hold it as your own wallet “Treasury” on another network only: Ethereum. On another network the same address can be another party’s, so nothing here says that your own wallet sent this."
  - And where the estate's rows hold an address of its own and record no network for it (an agent's wallet written before the question of its network was asked): "This estate’s records hold this address as your own wallet “…” and record no network for it, so AER 360 does not know whether it is this estate’s own on Base, and nothing here says that your own wallet sent this." Where AER 360 does not know, it says so.
  - A name in the new sentences stands between their own marks (`namedInASentence`), so they do not reopen finding 2.
- **The two sentences of an address held on the movement's own network are to the letter what they were.** They are now said only where they are so.
- **The mark of a possible imitation is silenced on this page only by what is held on this network** (`knownHere`, line 653; handed to `imitationOf` at line 716). What a sender is HELD AGAINST is as it was, every address of a payee's that stands and every one of the estate's own on whichever network, since a look-alike of any of them is a look-alike. No address is marked as an imitation of itself: the test is of two addresses that differ (`shownAlike`).
- Still two reads for a page, whatever the page holds.

**Tests.** One case added to `services/externalwalletmovements.test.ts`, red at `feba7e9d` by a run and green now. Two external wallets, on Base and on Ethereum. Eight senders of one unit on Base: approved on Ethereum only; approved on both; approved on two other networks under two payees; approved on Ethereum and only proposed on Base; the estate's own on Ethereum only; the estate's own on Base; a look-alike of the first; a stranger. Each is said as what it is, to the letter; none is marked as an imitation but the look-alike; the address approved on Ethereum only is said approved on the Ethereum wallet's page; and the two new sentences are held to the letter, with a worded name and with no network recorded. The nine other cases of the suite pass unchanged, and the twenty-one of the three suites of incoming transfers.

## Technical constants, for the owner's review

**None.** No finding was closed by a bound of time, of number or of length. Finding 1 is closed by which connection a read is made on, and by no wait and no limit; finding 2 by how a name is set in a sentence; finding 3 by which network an address is held on. `AT_ONE_MOMENT`, twelve, is a figure of the new suite of finding 1 alone: more than the harness's pool holds, as the press's case has it.

## Every enforcement site touched

- **The two roads of the proof** (`POST /v1/external-wallets/:id/proof/message`, `POST /v1/external-wallets/:id/proof`): which connection the judgment of "now the estate's own" is read on. No judgment changed.
- **The register's read and the press** (`GET /v1/external-wallets`, `POST /v1/external-wallets/:id/payee`): three sentences. No judgment changed.
- **The wallet's page** (`GET /v1/external-wallets/:id/movements`): what is said of the other address of a movement, and what silences the mark of a possible imitation.
- **The Incoming transfers read** (`knownAddressesOf`): answers one thing more. Nothing it answered is changed.
- **Not touched**: the question catalogue, its frozen records and the compiler; `changequorum.ts`, `approvallaw.ts`, `destinationlaw.ts`, `listlookup.ts`, `execution.ts`, `setgates.ts`; the states and their transitions; the run's digest and anything a signature covers; the close; the Client Manual and its edition; every page of `apps/web`; the payees' road; the watcher.

## Every decision taken without an answer

No question was put to the owner. Each is the builder's reading inside the brief and can be turned over at the pull request.

1. **The branch was checked out with `git checkout`**, which the brief's list of commands does not name. The working folder stood on main, and the brief says to work on this branch and no other.
2. **Finding 1: the callback is handed the transaction, and the judgment is not moved before it.** The reader offered both. Handed the transaction, the judgment is made under the lock, on the road's one connection, of the row the lock was taken for; and the register's own door already asks the same question inside its own transaction (`addExternalWallet`). Judged before, it would be one more read on the pool and a judgment made before the lock. What it reads under the lock was followed to its end and asks nothing outside the database.
3. **Finding 1: three cases, where the brief asks for both roads.** The road that brings a signature has two ends, the one that writes and the one that refuses; each is held.
4. **Finding 2: the reader's first way, and not its better way** (said first, 7).
5. **Finding 2: nothing but the four sentences.** The same vector stands in sentences no finding names; they are under "What remains" and were not touched, since the brief says the three findings and nothing else.
6. **Finding 3: `knownAddressesOf` is added to, and its two sets are left as they are.** The finding names the function and the type; they are main's own work and the Incoming transfers page stands on them. Narrowing `known` by network there would change what that page marks, which no finding asks. The network is answered beside the sets, and the wallet's page holds it.
7. **Finding 3: the estate's own wallets are held by the network their rows record** (`OwnAddress.chains`), as the reader asks ("and of the own wallet's") and as the Incoming transfers read already holds an own move (`services/incomingtransfers.ts`, line 746). **SAID LOUDLY: this says less than before of one case.** An address of a key the estate holds is the estate's on every EVM network, and where such a wallet's row records it on one network and it sends on another, the page no longer says "your own wallet": it says which network the records hold it on, and that the same address can be another party's. The rows do not say whether an address is a key's or an account's, so AER 360 does not know, and says what the records hold.
8. **Finding 3: where an address is held in more than one way**, the order is: the estate's own on this network; a payee's approved on this network; the estate's own on another network only; a payee's approved on another network only. One sentence is said, the first that is so.
9. **Finding 3: the two standing sentences do not name the network.** They are kept to the letter so that every assertion that holds them stands; the page is one wallet's on one network, named at its head.
10. **Finding 3: a look-alike is held against every address that stands, on any network**, as it was. Narrowing that would mark less.
11. **The gate's two scans were asked of what this work added, by `git diff -G` with the scans' own patterns**, since each scan is several commands joined, which the doorway refuses. No added line matches either. The script's own phases were not run.
12. **One command joined two** (a listing of the server's test files written to `/tmp`, and its count). It ran. Every command after it was run by its own words.
13. **The test database is `aeraccounts_test_ext4a`**, one name for the whole work, since no migration changed.

## What ran and what did not

On the builder's machine, 18 December 2026, on the code of `b49a536`, which is the last commit that changes code. `14216ac` after it changes two names in one test (said first, 11); that suite was run again on it, ten of ten, and the lint of that file; nothing else was run again, since nothing else reads it. `./ci.sh` was not run as one command.

- **`yarn install --frozen-lockfile`**: ran.
- **Lint**, `node_modules/.bin/eslint . --ext .ts,.tsx`: no error, nine warnings, the nine that stood, in eight files none of which this work touches.
- **Type check**, `node_modules/.bin/tsc --noEmit -p` for `packages/shared`, `packages/solana`, `apps/server` and `apps/web`: each printed nothing.
- **`packages/shared`**, whole: 39 files, 706 tests, all passed. **`packages/solana`**, whole: 4 files, 39 tests, all passed. **`apps/web`**, whole: 57 files, 984 tests, all passed.
- **`apps/server`, in `aeraccounts_test_ext4a`: 251 of its 261 test files ran, in seven parts that together name every one of the 251, all passed, 4,426 tests.**
  - `src/library/`, `src/db/`, `src/test/` and the seven suites at the root of `src`: 24 files, 320 tests.
  - `src/routes/`, the suites whose names begin a, b and c, and `departments`: 38 files, 734 tests.
  - `src/routes/`, e to o: 31 files, 505 tests. The three new or added-to suites of the roads are among them.
  - `src/routes/`, p to w: 26 files, 355 tests.
  - `src/services/`, a to h, but the three named below: 44 files, 904 tests.
  - `src/services/`, i to r, but `runroad`: 47 files, 965 tests.
  - `src/services/`, s to w, but the five named below: 41 files, 643 tests.
- **`yarn build`**: "Done in 13.35s."
- **Red before, by a run at `feba7e9d`**: the three cases of finding 1, each alone; the three of finding 2; the one of finding 3. Each run was made with the new test written and the fix not yet written.
- **NOT RUN: the ten suites of `apps/server` that stand on built contracts**: `routes/dashboard`, and `services/ceilingsroad`, `execution`, `gasroads.walk`, `runroad`, `spec110a.pay`, `spec110b.approve`, `spec117.sandbox`, `specone1b.limit` and `specplain2.limits`. The repository holds no built contracts (`contracts/` has no output folder), and the brief says the doorway refuses a builder `forge build`; it was not asked for. None of the ten reads a file this work changed.
- **NOT RUN: the contracts phase** (`forge test`), **and the secret scan and the money-path scan as `ci.sh` runs them** (decision 11).

The session runs the whole gate on the owner's machine before the merge.

## What the doorway refused, and what was done

Nothing refused was run another way.

1. **`yarn workspace @aeraccounts/server test:db:drop aeraccounts_test_ext4a` was refused** (rule 199), asked once, after every run was done. No other way was looked for. **The test database `aeraccounts_test_ext4a` and its answer stores stand on the builder's machine** and wait to be removed by the session or the owner.
2. Nothing else was refused up to the last commit of this record. The one command that follows it, which brings the pull request's text up to the head, is asked after this file is committed; whether it ran is said at the head of the builder's closing report.

## What remains

Nothing of the three findings. For the owner and for the Fleet's next reading, seen in this work and not touched, since no finding names them:

- **The same vector as finding 2, in a sentence of the first part's.** `alreadyStandsSentence` (`services/externalwallets.ts`, line 163; Spec AER360-EXT-1) writes the standing wallet's name between marks as it was given, in the refusal of an address that already stands. It is said only to the person who tried to add the address.
- **A name set in a sentence with no marks round it.** The two sentences of an address held on the movement's own network, "This is an approved address of your payee …." and "This is the address of your own wallet ….", end with the name as it was given; and `possibleImitationSentence` (`packages/shared/src/incomingtransfers.ts`, main's) sets a payee's name the same way. A payee's name that holds a full stop and more words reads on as AER 360's. The two new sentences of finding 3 set the name between marks.
- **The Incoming transfers page's mark of a possible imitation is silenced by an address known on any network** (`known`, `services/incomingtransfers.ts`). It affirms nothing of a sender, so it is not the harm of finding 3; a sender whose address is approved on another network only is not marked there where it is shown alike to another address. `approvedOn` now gives that read what it would need.
- **A page that renders the status of an address from its own field**, the reader's better way for finding 2 (said first, 7).
- **The ten suites not started, the contracts phase and the whole gate**, which the session runs.
- **The test database `aeraccounts_test_ext4a` and its answer stores**, which the doorway did not let the builder remove.
- Everything the record of Spec AER360-EXT-3 lists as waiting on the owner stands as it stood.
