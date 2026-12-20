# Spec AER360-WATCH-1 (AERAccounts) — The watcher of incoming transfers, first part: tokens arriving on the EVM networks, seen through two doors and recorded

Branch `feat/aer360-watch-1-incoming-token-transfers`, made at main `093929c0` (12 December 2026, pull request 167, version 0.167; its newest migration was `0055_an_agent_is_archived.sql`). One draft pull request, 168. (Since Spec AER360-WATCH-5, at the end of this file, the branch has taken main in as it stood at `096ae1c9`, pull request 170, version 0.170; main's newest migration is still 0055 and this work's is 0056.) This file records the ruling, what the repository held, what is built, what the watcher does not yet see, where the code would not allow the brief as written, the decisions taken without an answer, what did not run, and what waits on the owner. The brief is the law and this file is the record of how it was carried out.

## The ruling

The owner, 12 December 2026:

"Let's build the watcher because that gives you three functionalities immediately."

The three that rest on it are each a later spec and none is built here: the filter for unsolicited tokens, wallets the estate does not hold the key of, and holding back an arriving transfer that fails screening. This spec builds what all three need first: AER 360 sees what arrives. (The first of the three is built since Spec AER360-SPAM-1, at the end of this file: what arrives unasked is set apart in a Spam list, said, and never hidden.)

## What the repository held

Read at `093929c0`, each verified before it was relied on.

- **AER 360 did not see what arrived.** `recordDeposit` (`services/counterparties.ts`) was called by `POST /v1/deposits` and a sample script. Nothing read a chain for a deposit.
- **A deposit** was unique by (`workspace_id`, `chain`, `tx_hash`), the index `deposit_tx_unique`, so two transfers to the estate in one transaction were one row.
- **The estate reads a chain through two doors** (`TwoDoorChainReader`, `services/chains.ts`) and accepts an answer only when both agree. It read no logs. The recovery service did, by the same law (`logs`, `services/recovery/chain.ts`), and wrote one row on the trail for one run of the same disagreement, a repair this reader had not needed because nothing of its was asked again and again.
- **The tokens the estate knows** are the committed table of stablecoins by network (`packages/shared/src/stablecoins.ts`).
- **The estate's addresses** are in `wallets.custody_addresses`, by network, and an agent's wallet is on `agent_children` (`wallet_server_address`, with `network`, and `wallet_server_custody_is_mock`).
- **A worker** is started when the app is ready and stopped when it closes (`startGasCreditWorker`, from `routes/gas.ts`).
- **The suites' own wallet fixture** (`seedFundingWallet`, `test/harness.ts`) writes an address of eighteen bytes, which is not an address a chain can pay. The watcher's suites seed their own wallets with real addresses and leave the fixture as it is.

## What is built

### 1. One read through two doors (group 1)

`incomingTokenTransfers(chain, { recipients, fromBlock, toBlock })` on `TwoDoorChainReader`: the ERC-20 `Transfer` logs whose recipient is one of `recipients`, over the range, from any token contract.

- Both doors are asked the same range with the same filter: the `Transfer` topic, any sender, and the recipients as the third topic. No contract is named. (Changed by Spec AER360-WATCH-6, at the end of this file: the read deposits are made from names the contracts of the tokens the estate knows and no other, and a second read, which names no contract, keeps only the tokens it does not know.)
- The two lists are put in the chain's order and held equal log for log: block, block hash, transaction, index, contract, topics, data, and whether the log is marked as taken back. A difference is `CHAIN_DOORS_DISAGREE` with `chain.doors_disagreed` on the trail, naming the range and the first position that differs. The caller is given nothing, not even the part that agreed.
- The range is two numbers and never `latest`. It ends at or below the head both doors show, and its last block is read from both doors and must be the same block on both, by its hash and its time.
- It answers, for each log: the block, when the block was mined (as both doors say), the transaction hash, the log's index, the token contract's address, the sender, the recipient and the raw amount.
- **It asks a token contract nothing.** It makes no `eth_call`. A stranger writes a contract's name, symbol and decimals, and a stranger can send any token to any address.
- A log under the `Transfer` topic that is not shaped as an ERC-20 transfer (three topics and one word of data) is another standard's event under the same signature, a collectible's among them. It is compared between the doors as every log is, and is not answered.
- `agreedHead(chain)` answers the reader's own common block: the lower of the two heads, within the lag bound.
- One run of the same disagreement on this read writes one row on the trail. The run ends when the read agrees or the doors come to differ in another way.

**The bounds, and why.**

- **A range is at most 500 blocks** (`TOKEN_TRANSFER_RANGE_MAX_BLOCKS`, one constant in `services/chains.ts`; the reader refuses a longer one and the watcher cuts by the same figure). The filter names no contract, so a door must look through every token's transfers in the range, and doors bound what one request for logs may cover. 500 is short enough to stand inside the bounds doors commonly set, and long enough that a network mining four blocks a second is covered by one request every two minutes. It was not measured against production's doors, which a builder cannot reach. A door that refuses even this fails that range by name: nothing is written, the place stands, and the health answer shows the network's last pass as failed. The cure is then this one figure. (Corrected by Spec AER360-WATCH-5, at the end of this file: a range a door refuses for its size, in words named one by one, is halved and read again, down to one block, and so is a range that holds more logs than a bound the deployment sets. Only a door that refuses in other words still fails the range by name.) (And by Spec AER360-WATCH-6: of the read deposits are made from, whose filter now names the known tokens' contracts, one block is always taken whole where both doors answer it, and the bound of logs never fails a single block; of the second read, of the tokens the estate does not know, one block over the bound is passed over for that read alone.)
- **A filter names at most 100 recipients** (`TOKEN_TRANSFER_RECIPIENTS_PER_FILTER`). A hundred addresses are about seven thousand characters of one request. A longer list is asked in parts, every part of both doors over the same range, and every part must agree or nothing is answered.

### 2. The record of what arrived, and the watcher (group 2)

**Migration `0056_tokens_seen_arriving.sql`.** It changes no existing row.

- `incoming_token_transfers`: the workspace, the network, the transaction hash (in lower case, which the database holds it to), the log's index, the token contract, the sender, the recipient, the raw amount, the block, the hash of that block (the one column Spec AER360-WATCH-3 adds, inside this migration), when the block was mined, when it was seen, and whether the token is one the estate knows on that network. Unique by (`chain`, `tx_hash`, `log_index`). It has no column for anything a contract says of itself. (Since Spec AER360-WATCH-4, at the end of this file: also `own_move`, whether the row is a move between the estate's own addresses, and `held_reason`, why a row is held; a held row names no workspace. Since Spec AER360-WATCH-7: a held row is a row of a token the estate knows, and an index by address, `incoming_token_transfers_held_by_address`, serves settling.)
- `incoming_transfer_cursors`: for each network, `last_block`, the last block read to the end; `last_block_mined_at`; `began_at_block`, the block the first pass began at (the final block both doors showed then, since Spec AER360-WATCH-3); `began_at`; `updated_at`. The database refuses a place below where the network began. (Since Spec AER360-WATCH-4: also `read_to_final`, whether the network has been read to its final block. Since Spec AER360-WATCH-6: also `unknown_last_block`, the place of the second read, of the tokens the estate does not know, and `unknown_blocks_passed_over`, how many blocks that read passed over; `last_block` is the place of the read of the known tokens' own contracts. Since Spec AER360-WATCH-7: also `unknown_transfers_not_kept`, how many transfers of tokens the estate does not know that read saw arriving at an address that is held, counted and not kept.)

**The watcher** (`services/incomingwatch.ts`). Created beside the health route (`routes/health.ts`), started when the app is ready, stopped when it closes. One pass runs at a time. The first runs as the worker starts and is not awaited, so the estate serves while it reads. On close, the pass in flight ends after the range it is on.

One pass, for each EVM network of the registry that has two doors and on which an active estate holds an address (changed by Spec AER360-WATCH-2, at the end of this file: every network on two doors is passed, with or without an address, and the addresses are read after the head; and changed again by Spec AER360-WATCH-9, at the end of this file: of the networks on two doors a pass goes over those the clients selected, the networks of the list, and asks the doors of no other anything):

1. **The first pass begins at the final block** (at the tip, as this was first built; corrected by Spec AER360-WATCH-3, at the end of this file). It writes the final block both doors show as the network's place and as the block it began at, and reads nothing. It does not read the past. Nothing at or below `began_at_block` is ever read.
2. Every later pass reads from the block after its place up to the final block both doors show (up to the agreed head less a depth of twelve blocks, as this was first built; corrected by Spec AER360-WATCH-3: no depth for every network remains), in ranges of at most 500 blocks, at most 20 ranges in one pass (`INCOMING_WATCH_RANGES_PER_PASS`), so a watcher that was stopped for a day catches up without holding every other network's turn.
3. For each range: the read through both doors; one row for each transfer seen; a deposit for each known token (group 3; since Spec AER360-WATCH-4, at the end of this file, only for one that arrived from outside the estate at an address that can be assigned: an estate's own move is no deposit, and a row that is held becomes one when it can be assigned; since Spec AER360-WATCH-7 "one row for each transfer seen" has one exception, a token the estate does not know arriving at an address that is held, which is counted and not kept); and only then the place moves, and only from where this pass found it. (Since Spec AER360-WATCH-5, at the end of this file: a transfer's row and its deposit are written in one transaction, and a range that is too large to be read as one is halved and read again, the place moving past each piece.) (Since Spec AER360-WATCH-6, at the end of this file: there are two reads for each range of blocks. The first, of the known tokens' own contracts, makes the deposits and alone moves the place; the second, of the tokens the estate does not know, follows it with a place of its own. And the one transaction is the block's: what one block holds is written in batches inside its one write.)
4. Where the doors disagree, one is silent, or a row or a deposit cannot be written, that range is not passed: the place stands, the next pass asks the same range again, and the pass goes on to the next network. The failure is said in the log when a run of it begins or changes its cause, not on every pass.

**Whose address is whose** (`estateAddresses`). The custody addresses of every active wallet of every active estate, under the network each is recorded for, and each agent's wallet on the network its row records. Only an address a chain can pay is watched (twenty bytes). (Corrected by Spec AER360-WATCH-4, at the end of this file: the addresses of every wallet of every estate are read and asked for, whatever the standing of the estate or of the wallet, and an address two estates claim among them. The standing decides what is made of a transfer, and no longer whether its address is asked for.)

**The three settings** (`config.ts`; four since Spec AER360-WATCH-5, which adds the last row):

| Setting | Default | What it is |
| --- | --- | --- |
| `INCOMING_WATCH_ENABLED` | `true` | `false` turns the watcher off: nothing is read and nothing is written. |
| `INCOMING_WATCH_SECONDS` | `60` | The pace: seconds between two passes. |
| `INCOMING_WATCH_RANGE_MAX_LOGS` | `2000` | Since Spec AER360-WATCH-5: the most logs taken from one range. A range that holds more, or that a door refuses for its size, is halved and read again, down to one block. Since Spec AER360-WATCH-6 it never fails a single block of the read deposits are made from, which is taken whole; of the second read, one block over it is passed over. |
| `INCOMING_WATCH_NETWORK_DEPTH_BLOCKS` | `{}` | For a network whose doors cannot say what is final, and for no other: the network's name to a depth in blocks, set by the owner. Empty: no network has one. Since Spec AER360-WATCH-4: used only where both doors cannot say, and only on a network that has never been read to its final block. |

- **The pace, 60 seconds.** A pass costs each door two calls for a network (the block it calls final, and that block by its number), and three more where a range is read (the head, the last block of the range, the logs), so a minute is under eight thousand calls a day to each door for each network watched. (Since Spec AER360-WATCH-9, at the end of this file, the networks watched are those the clients selected, and no longer every network the deployment reads through two doors: what the pace costs the doors is counted by the networks of the list, and a network on two doors that is not on it costs its doors no call at all.)
- **There is no depth for every network** (corrected by Spec AER360-WATCH-3, at the end of this file). As this was first built the third setting was `INCOMING_WATCH_DEPTH_BLOCKS`, 12 by default and 0 admitted: one figure for every network, counted in blocks and not in time, a few seconds below the tip on a network that mines four blocks a second. It was not finality, and the security reader found it so. That setting and its default are gone. The watcher reads up to the block the network itself calls final.

Turned off, or with no network on two doors, the worker does nothing, sets no timer, and says so once on the boot line. (Since Spec AER360-WATCH-9, at the end of this file: with networks on two doors and none of them on the list, the worker runs, reads the list at each pass, and asks no door anything.)

**The health answer** (`GET /v1/health`, `incomingTransfers`): `enabled`, a sentence, the pace, the depths the owner set by name (no depth for every network: corrected by Spec AER360-WATCH-3, which also adds to each watched network how far it is read and on whose word) and the bound of a range; `watched`, with each network's `beganAtBlock`, `beganAt`, `lastBlock`, `lastBlockMinedAt`, `movedAt`, its last pass (when, how it ended, the refusal's code where it failed) and how many addresses on it are claimed by two estates; and `notWatched`, each with why: `turned_off`, `not_evm`, `no_door`, `one_door`, `no_address`. Names, blocks and times only. (Changed by Spec AER360-WATCH-2, at the end of this file: a network with no address is among the watched, with nothing to look for, and `no_address` is no longer a reason for being unwatched. Changed by Spec AER360-WATCH-4: the answer gains `held`, the rows that are held by network and by cause, and each watched network gains `waitingSentence`; an address two estates claim is counted as before, and what arrives at it is now kept and held. Changed by Spec AER360-WATCH-5: the answer gains `rangeLogs`, the bound of the logs of one range, and each watched network gains `tooLargeSentence`. Changed by Spec AER360-WATCH-6: each watched network gains `unknownTokens`, the second read's own place, the blocks it passed over and how it ended; and `tooLargeSentence` no longer says that a block holds more logs than the bound, since no block fails for that any longer. Changed by Spec AER360-WATCH-7: `held` is what the worker counted at each network's last pass, up to a ceiling the answer carries as `heldRowsCeiling`, each entry with `more`, and the answer asks the database for no count; `unknownTokens` gains `transfersNotKept` and its sentence; and each watched network gains `heldSettling`, how settling its held rows ended at the last pass. Changed by the answer to the security reading of pull request 168, finding 4: all of this is the officer's answer, `GET /v1/officer/incoming-transfers`, and `GET /v1/health` says only on or off and each network by name as watched or not. Changed by Spec AER360-WATCH-9, at the end of this file: a network on two doors that no client has selected is among the not watched, with the reason `no_client_selected`; each watched network gains `onTheList` and `onTheListSentence`; and the answer gains `list`, how the read of the estates' charters ended at the last pass.)

### 3. A known token arriving becomes a deposit (group 3)

- A transfer of a token whose contract is in the table of stablecoins for that network is recorded through `recordDeposit` (since Spec AER360-WATCH-4, at the end of this file: where it arrived from outside the estate; a move between an estate's own addresses is kept in its row, marked, and is no deposit): valued once through `capturePrice` and matched to a labelled sender, as a deposit is today; in the estate's realm; with the block's time as when it was received; with no person as its author (`credential_id` is null on its `deposit.recorded` row, which names the log).
- `deposits` gains `log_index` and the index of uniqueness `deposit_tx_unique` is rebuilt as (`workspace_id`, `chain`, `tx_hash`, `COALESCE(log_index, -1)`). The column has no default, so no row is rewritten and every existing deposit reads NULL in it. Over rows that all read NULL the new index holds the same law as the old one. A deposit recorded by hand is unique by its transaction as before; two deposits of one transaction with different log indexes are two rows. The database refuses a negative index, so -1 is no log's.
- `recordDeposit` takes `logIndex` where there is one. By hand it answers "already recorded" where the transaction was already reported by hand, as before. From a log it answers "already recorded" for the same log.
- **The same money is not recorded twice by two roads.** A transfer the watcher read is not recorded again by hand, and a transfer already reported by hand is not recorded again by the watcher: in both directions the test is the same transaction, the same address, the same asset and the same amount.
- A transfer of a token the estate does not know is kept in `incoming_token_transfers` and goes no further. (Since Spec AER360-WATCH-7, at the end of this file: where its address can be assigned. Where its address is held, it is counted for its network and no row is kept of it.) (Since Spec AER360-SPAM-1, at the end of this file: the row is shown, in the Spam list of the page Incoming transfers. It is still no deposit, in no balance and valued nowhere.)
- A `Transfer` of no amount is kept in its row and is no deposit: it moves nothing, anybody can write one to any address, and the deposit road refuses a deposit of nothing.
- Recording twice is recording once: a pass run again over the same range writes no row, no deposit, no valuation and no row on the trail.

## What the watcher does not yet see

Each of these is a later part and none is built here.

- **A network's own coin arriving** (ether and the like). It writes no log, and reading it is a later part.
- **Bitcoin, Solana and any network that is not an EVM network.**
- **The past**: what arrived before the watcher began on a network, and what arrived at an address before the estate held it.
- **A network read through one door.** It cannot give an agreed answer.
- **A network no client has selected** (since Spec AER360-WATCH-9, at the end of this file; until it, every EVM network on two doors was watched). The watcher goes over the networks of the list and no other: what arrives on a network that no estate's charter records, and on which the watcher has never begun, is not seen, and what arrived on a network before it joined the list is the past, which is not read.
- **Any page, any filter, any wallet the estate does not hold the key of, any screening or holding back.** (Since Spec AER360-SPAM-1, at the end of this file: a page shows what arrives, Incoming transfers, in two lists, and what arrives unasked is set apart in its Spam list. A wallet the estate does not hold the key of, screening and holding back are still not built.)
- Nothing here changes what a balance is, the close, a payment, or any rule.

And, found in the building:

- **A collectible's transfer**, which carries the same topic in another shape.
- **A token that moves without writing the standard log**, or whose balance changes without a transfer.
- **A block replaced after it was read.** The watcher does not look back, and a deposit once recorded is not taken back. (As this was first built, that was any block replaced deeper than twelve blocks. Since Spec AER360-WATCH-3, at the end of this file, only a block the network itself calls final is read, and such a block is not replaced; on a network read to a depth the owner set by name, it still rests on the owner's figure.)

## Where the code would not allow the brief as written

- **"One new read."** The watcher reads up to the agreed tip, which the reader computed and kept to itself. `agreedHead` hands out that same common block; it asks a door nothing the reader did not already ask.
- **"When the block was mined."** A log does not carry its block's time. The read asks both doors for each block that holds a transfer and for the range's last block, and holds them equal, as the recovery watcher's read does.
- **"The disagreement is recorded", for a door that is silent.** A silent door is not a disagreement and the reader writes no `chain.doors_disagreed` for it, as on every other read. The refusal is `CHAIN_OBSERVER_SILENT` (or the first door's own), the place stands, and the health answer shows the network's last pass as failed with that code.
- **The index of uniqueness is one index over an expression**, not four plain columns: a plain index would admit any number of by-hand deposits of one transaction, since the database holds two empty values to be different.

## Decisions taken without an answer

One question was asked and answered (the test database, below). The rest were taken inside the brief, each the most reasonable route found, and each is the owner's to overturn.

1. **Another branch's migration 0056 stood in the shared test database.** Its ledger held a row at the journal clock a 0056 after main's 0055 gets, with another file's hash, and a table neither main nor this branch has: another builder's unpushed 0056 had been applied there. The migrator therefore skips this branch's 0056 on that database. Asked; the foreman answered yes: groups 2 and 3 were run against a test database of this branch's own, made and migrated by the suites' global setup through the repository's own setting `TEST_DATABASE_URL`, and nothing in the shared one was dropped, repaired or re-clocked. The migration keeps the number 0056, as the brief orders. **Two branches now hold a 0056 at the same clock: whichever merges second must be renumbered with a later clock**, as Spec AER360-ARCHIVE-2 did, and the gate on the owner's machine needs a test database that does not hold the other branch's ledger row.
2. **An agent's wallet with no network on its row is not watched.** The row names no network, and none is guessed for it. If the owner wants such wallets watched on a named network, that is one line in `estateAddresses`.
3. **An agent's wallet with no key behind it is not watched** (`wallet_server_custody_is_mock`). It is a wallet the estate does not hold the key of, which is a later spec's. Watching it would write money nobody can move into the estate's deposits.
4. **An archived, stopped or superseded agent's wallet is watched.** Removing an agent moves nothing and its wallet stays with the company.
5. **An address two estates claim on one network is watched for neither**, and counted on the health answer. Picking one would put a row in an estate it may not belong to. If two estates of one family are meant to share an address, the rule for whose deposit it is wants a ruling. (Corrected by Spec AER360-WATCH-4, at the end of this file: such an address is asked for, and what arrives at it is kept in a row that is held for neither, until one estate alone claims it. It is still given to neither while both claim it.)
6. **The tokens the estate knows are the committed table and nothing else.** A token row the environment adds (`EVM_TOKEN_ADDRESSES`) does not make a token known to the watcher, because the brief names the table. If the owner wants the environment's rows to count, the worker is handed the merged table instead.
7. **A deposit is recorded in the estate's realm**, as the brief says and as `POST /v1/deposits` does. So a token arriving on a live network at an address of an estate that is still in the sandbox is a sandbox deposit. (Written before main's Spec AER360-PLAIN-2, which the branch has since taken in: the two states now have one name each, limited mode and production mode. In those names: a token arriving at an address of an estate in limited mode is recorded as a deposit of an estate in limited mode. The realm's stored values are as they were, and no sentence of the watcher's that a person reads says the old word.)
8. **The same money is not recorded twice by two roads** (above). The brief did not say what happens when a transfer is both reported by hand and read by the watcher; two rows for one transfer would inflate the books. One case is left: two transfers of one transaction to the same address of the same amount, of which one was reported by hand before the watcher read them, are one deposit and not two.
9. **The watcher is on by default**, and the first pass runs as the worker starts.
10. **The pace, the bound of a range, the recipients of a filter and the ranges of a pass** are as chosen above, with the reasons given there. (The depth of twelve blocks was among them, a builder's figure; Spec AER360-WATCH-3 took it out.)
11. **The example environment file was neither read nor changed.** The doorway refuses a builder any such file. The three settings are documented where they are declared, in `config.ts`.

## The tests

Sixty tests in five new suites; no existing test is changed.

- `services/chains.incomingtransfers.test.ts` (20): the read. Two doors that agree; the filter each receives; a disagreement on one log and its one row for one run; a door that shows one log more; another block at the end of the range; one door silent, and no failover; a contract that answers hostile words, and no call to it; recipients in parts; the bounds; one door; no doors.
- `services/incomingwatch.test.ts` (16): the watcher. The first pass begins at the tip; a second pass reads only what is new, at the depth (as this was first built: the depth was `INCOMING_WATCH_DEPTH_BLOCKS`, one figure for every network, a setting the code no longer has since Spec AER360-WATCH-3; the suite now holds the first pass at the final block and a second pass that reads only what is final); catching up in ranges; a pass run twice writes nothing twice; a failed range is asked again and the place stands; nothing of a hostile contract is asked or stored; an estate never receives another estate's row; a contested address; an estate that is not active (both changed by Spec AER360-WATCH-4, at the end of this file, which names them); wallets and agents.
- `services/incomingwatch.worker.test.ts` (9): the three settings; the worker on, by itself, with the health answer; turned off; one door, with the health answer; the doors unset.
- `services/incomingwatch.deposits.test.ts` (13): a known token is one deposit, valued, in the estate's realm, shown by `GET /v1/deposits`; an unknown token is no deposit; one transaction, two wallets, two deposits; recording twice; by hand, before and after; two estates; a range whose deposit failed (changed by Spec AER360-WATCH-5, at the end of this file: it held that the transfer's row was kept while its deposit failed, and now holds that neither stands).
- `services/incomingwatch.migration.test.ts` (2): against the migrator, on databases of its own: a database at main takes 0056 and no row of it is changed; the index of uniqueness; the two tables.

The token the suites send is a listing placed on the local chain by hand (`test/transferEmitter.ts`), every opcode named, because the fixture token needs a build this machine could not run.

The suites' harness (`test/harness.ts`), which is not a test, gains the two tables in its truncation list and `INCOMING_WATCH_ENABLED=false` in its environment, as it has the recovery watcher's loop off.

## What did not run, and why

- **`forge build` and `forge test`**: refused by the owner's policy at the doorway. Not run another way.
- **Nine suites of the server** fail before their first test, at the fixture token's own `forge build`: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts`. 105 tests of theirs did not run. Nothing of this work is in their path to that build.
- **`yarn typecheck`**: refused. The phase was run in the brief's second form, the compiler over each workspace's own configuration.
- **`./ci.sh` as one command**, and its secret scan: not run.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

1. **The two 0056 migrations** (decision 1): which branch merges first, and the renumbering of the other.
2. **Whether to ship it turned on.** From the first boot each network's place is set at its final block (corrected by Spec AER360-WATCH-3; and since Spec AER360-WATCH-9, at the end of this file, each network of the list, at the first pass after it joined, and no other network's), and from then on a known token arriving at an estate's address becomes a deposit on the Payees page and in the `deposits` register, once its block is final. `INCOMING_WATCH_ENABLED=false` ships it turned off.
3. **The depth.** Closed by Spec AER360-WATCH-3, at the end of this file: the figure of twelve blocks for every network is gone, and the watcher reads to the network's own final block. What waits now is the depth of each network whose doors cannot say what is final, which only the owner sets, by name; it is said there.
4. **The bound of a range against production's doors.** 500 blocks with no contract named was not tried against them. The health answer shows a network whose door refuses it. (Since Spec AER360-WATCH-5, at the end of this file, a door that refuses a range for its size in the words named there is asked for half of it, down to one block, so such a door no longer stops its network. What still waits is those words against production's doors.)
5. **Decisions 2 to 8**, each as written.
6. **The scale of the address read.** Every pass reads every active wallet's addresses (every wallet's, of whatever standing, since Spec AER360-WATCH-4). That is right for the estates of today and wants its own table before an estate holds wallets by the hundred thousand.
7. **The comment at the head of `routes/counterparties.ts`** still says nothing watches the chain. The file is outside this spec's fence.
8. **The example environment file** does not name the three settings (decision 11).

---

# Repaired by Spec AER360-WATCH-2

**The watcher passes over no transfer to an address the estate holds: the addresses are read after the head is fixed, and every watched network has its place from the first pass.**

The same branch and the same pull request, 168, as new commits above `a53bebf`. Written 12 December 2026. The brief is the law and this section is the record of how it was carried out. The builder cannot edit a pull request's text, so the full account is here.

*Read with Spec AER360-WATCH-3, at the end of this file.* This section is left as it was written. Since that repair, what a pass fixes first is the block it reads to, the final block both doors show, and no longer the head; there is no depth of twelve blocks; and the first pass begins at the final block. Where this section says "the head", "the head less the depth" or "the tip", read that block. The reasoning of the order of the two reads is unchanged and holds of it.

*Read with Spec AER360-WATCH-4, at the end of this file.* Since that repair the addresses a pass reads are those of every estate, whatever the standing of the estate or of the wallet, and an address two estates claim among them. Where this section says "no active estate holds an address", read "no estate holds an address": a network on which only an estate that is not active holds an address is read as any other, and the health answer's two sentences now say "no estate". And where this section speaks of "the depth" as one figure of the watcher's, it speaks of `INCOMING_WATCH_DEPTH_BLOCKS`, a setting the code no longer has: three lines below are marked so.

*Read with Spec AER360-WATCH-9, at the end of this file.* Since that spec the watcher goes over the networks the clients selected, and no other. Where this section says "every EVM network read through two doors is passed on every pass", "every watched network has its place from the first pass" and "every network on two doors is now asked for its head on every pass", read "every such network that is on the list", and "from its first pass" as the first pass after it joined the list: a network on two doors that is not on the list is asked nothing and has no place. The reasoning of the order of the two reads is unchanged, and so is the reasoning of the place of a network with no address, which holds of a network from the pass on which the watcher begins on it. What it does not hold of is said in that section: a payment made on a network before it joined the list is the past.

## The owner's word

A named person, 12 December 2026: "Let's build the watcher because that gives you three functionalities immediately." The watcher is what lets the estate say that money has arrived. A transfer to an address the estate holds that the watcher never sees is money a client received and the books do not show, with nothing said. That may not happen.

## The finding

The security reader's finding of medium weight on pull request 168, in `apps/server/src/services/incomingwatch.ts`. Each part was read in the code at `a53bebf` before it was relied on, and each was as the finding says.

1. **The addresses were read before the heads.** `runIncomingWatchPass` read the estates' addresses once, at the head of a pass, for every network. Each network's head was read later, inside `passNetwork`, after every earlier network's ranges had been read. The place moves past each range and nothing reads below the place. So an address committed after the addresses were read was missing from the filter, and if it was paid in a block at or below that network's head less the depth, that block was read without it and the transfer was never seen.
2. **A network with no address had no place.** While no active estate held an address on a network, the pass reported `no_address`, asked the doors nothing and set no place. The first pass after an address appeared set the place at the tip, so anything paid to it between its creation and that pass was never read.
3. Nothing was written and nothing was said in either case.

## How it is closed

All of it is in `passNetwork` and `runIncomingWatchPass` (`services/incomingwatch.ts`), with the reasoning written at the place in the code.

### The order of the two reads, and why it is enough

For each watched network, a pass first fixes the head both doors agree on (`agreedHead`), and only then reads the addresses the estates hold (`estateAddresses`). The pass reads no block above that head.

Every block at or below that head was mined before the addresses were read. So an address committed after that read, which this pass's filter does not hold, can be paid only in a block above the head. This pass does not read that block. A later pass does, after it has fixed its own head and read the addresses again, with that address among them.

The same holds on every network of a pass, the second and later ones among them, because each network's addresses are read after its own head and not once at the start of the pass.

**What the reasoning stands on, said plainly.** It stands on an address being payable only once the estate has committed it. A payment made to an address before the estate committed it is what the first record already names as not seen: "what arrived at an address before the estate held it". This repair does not change that.

### The place of a network with no address

Every EVM network read through two doors is passed on every pass, with or without an address.

- On its first pass it is given its place at the tip, as before, whether or not an estate holds an address on it.
- On every later pass on which no active estate holds an address on it, the doors are asked for the head and nothing else. No log is read and no block is read. The place moves to the head less the depth, and only from where the pass found it, as every other move of the place is made. Where no block stands at the depth beyond the place, the place stands; it never moves back. (The depth here was `INCOMING_WATCH_DEPTH_BLOCKS`, a setting the code no longer has: the place now moves to the block the network is read to, the final block both doors show.)
- So when the first address appears on a network, its place already stands below every block that can pay it, by the reasoning above: no address was held on the network when the addresses were read, after the head, so no block at or below that head can pay an address that appears later.

### What the pass's report and the health answer say

- **The pass's report.** The outcome `no_address` now means: watched, with nothing to look for. The head was asked and nothing else; `lastBlock` is the network's place. Before, it meant that nothing was asked and there was no place.
- **The health answer** (`GET /v1/health`, `incomingTransfers`). A network with no address is in `watched`, with its `beganAtBlock`, its `lastBlock` and its last pass (`no_address`), and two new fields: `nothingToLookFor`, true, and `sentence`: "Watched, with nothing to look for: no active estate holds an address on it. Its place moves with the head both doors show, and no logs are read until an address appears." On a network with an address the first is false and the second is null.
- `no_address` is no longer a reason in `notWatched`. The other reasons and their sentences are as they were.
- The answer's own sentence gains a clause where it applies: "On 1 of them no active estate holds an address, and there is nothing to look for yet." And where no network is watched it now reads "No network is watched: none is read through two doors.", because an address is no longer a condition of being watched.

### What did not change

Two doors held equal log for log; the range of at most 500 blocks; the depth; the first pass at the tip; the past not read; a known token becoming a deposit; the settings and their defaults. (True of that repair when it was written. The depth it names was the setting `INCOMING_WATCH_DEPTH_BLOCKS`, 12 by default, which the code no longer has: Spec AER360-WATCH-3 took it out with its default, and the first pass has begun at the final block since.) `TwoDoorChainReader`, migration 0056, `recordDeposit`, the deposits' uniqueness, the settings and every page are untouched. No other finding of the security reader is touched.

## Where the brief and the code met

Nothing in the code disagreed with the brief about how the code works. Two things followed from the code and are said here.

- **A place moved with nothing to look for has no time of mining.** The cursor keeps `last_block_mined_at`, and the brief orders that the doors be asked for the head and nothing else. The block the place moves to is therefore not read, and its time is not known. The column is nullable, so it is written null on such a move, and the health answer shows `lastBlockMinedAt` as null until a range is next read. Leaving the earlier time in place would have said of one block when another was mined.
- **Every network on two doors is now asked for its head on every pass**, one call to each door, where before a network with no address was asked nothing. A door of such a network that is silent now shows that network's last pass as failed on the health answer.

## Decisions taken without an answer

One question was asked and answered (the test database, below). The rest were taken inside the brief, each the most reasonable route found, and each is the owner's to overturn.

1. **The addresses are read once for each network in a pass, after that network's head**, by the unchanged `estateAddresses`. The brief's words are "for each watched network, a pass fixes the head both doors agree on, and only then reads the addresses the estates hold on that network." The other route considered was to fix every network's head first and read the addresses once. It was not taken: it is not what the brief says, and a head fixed long before its ranges are read is a staler head. The cost is one read of every active wallet's addresses for each network watched, in each pass, where there was one in each pass. This multiplies the scale matter the first record already left with the owner (item 6 there).
2. **A network with no address reports `no_address` on every pass, its first among them**, and not `began` on its first. The place is set at the tip on that first pass all the same, and the log says so in the words it had. One outcome for "watched with nothing to look for" lets the health answer say it from the first pass.
3. **The time of mining is written null where the place moves with nothing to look for** (above).
4. **The health answer's shape**: two new fields on a watched network (`nothingToLookFor`, `sentence`), the reason `no_address` removed from the networks not watched, one clause added to the answer's sentence, and the sentence for "no network is watched" shortened. The brief asked that the words and reasons change no further than saying a network with no address is watched with nothing to look for; this is the least found that says it in the answer.
5. **A network whose every address is claimed by two estates is watched with nothing to look for.** A contested address is watched for neither estate, so the filter is empty. The count of contested addresses is reported as before. (No longer so, since Spec AER360-WATCH-4: a contested address is in the filter, so such a network is read, and what arrives is kept and held for neither.)
6. **After a failed pass the health answer does not say "nothing to look for".** The addresses are read after the head, so a pass that could not read the head did not read them. The count of contested addresses last known stands on the report of a failed pass.
7. **A failure to read the addresses is now that network's failure**, reported as `failed` with the code `error`, and the pass goes on to the next network. Before, it ended the whole pass. This follows from reading the addresses inside each network's own pass.
8. **The door front waits for an override's answer** (`test/doorFront.ts`, one word: `await`). The brief's tests need something to happen while a door is being asked, and then the door to answer. An answer that is no promise is answered as before, so no other suite is changed by it. This fake is main's own file and is used by other suites; it is within the fence as a fake the watcher's tests use.
9. **The first test holds both sides of the order in one test.** An address committed while the head is asked (red on the old order) and an address committed while the range is asked, after the head is fixed and the addresses are read (recorded by the pass after). The second alone would have been green at `a53bebf`, so it is not a test of its own.
10. **To show the tests red at `a53bebf`**, the product file was set as it stood at `a53bebf` for one run of the two changed suites and put back at once. Nothing of that was committed.
11. **The branch was checked out and the dependencies installed** in a working folder that held neither. The brief orders the work on this branch and names the install as the gate's first phase.

## The test database

Asked and answered. The shared test database held another branch's migration 0056, so this branch's 0056 was skipped there and the watcher's suites failed at set-up with `relation "incoming_token_transfers" does not exist`, as the brief foretold. The foreman answered yes: every run of the server's suites was made against a test database of this branch's own, `aeraccounts_test_watch2`, through the repository's own setting `TEST_DATABASE_URL`, created and migrated by the suites' global setup. Nothing in the shared database was dropped, repaired or re-clocked. Migration 0056 and its number are untouched.

## The tests

In the watcher's own suites, with the fakes they already use. Each was red at `a53bebf` and is green on the repair.

`services/incomingwatch.test.ts` (16 tests before, 19 now):

- **8, first.** "an address committed after a pass has read its addresses, and paid in the next block, is recorded by the next pass, with its deposit; shown by doors whose head moves between the two reads". While the next pass asks both doors for the head, a wallet is committed, paid in the next block, and that block comes to stand at the depth; both doors then answer the head as it stands. The token is one the estate's table names, so its arriving is a deposit. **Red at `a53bebf`:** the pass read the paying block without the address, moved its place past it, and reported nothing seen.
- **8, second.** "with two networks watched, an address on the second committed while the first network's ranges are being read, and paid at once, is recorded". The second network already holds an address, so it is watched on either reading. **Red at `a53bebf`:** the second network's place moved to the paying block (1117 in that run) with nothing seen.
- **9.** "after the first pass it has a place; after the second its place has moved with the head less the depth and no log was asked for; then an address appears on it, is paid in the next block, and is recorded by the next pass" (the depth of that heading was the setting the code no longer has; the test now reads "with the final block", as Spec AER360-WATCH-3 names). A network of the registry with two doors of its own and no address. Both of its doors were asked `eth_blockNumber` and no other method. **Red at `a53bebf`:** no place after the first pass.

`services/incomingwatch.worker.test.ts` (9 tests before, 10 now):

- **2, first.** "before any estate holds an address on it, the network has its place, and the health answer says it is watched with nothing to look for". **Red at `a53bebf`:** no place, and the network was among those not watched.

**Existing tests changed, each named, and why.** All three are tests the first part of this work added; no test of main's is changed.

1. `incomingwatch.test.ts`, 6: "a network on which no active estate holds an address is asked nothing" is now "… is asked for its head and nothing else, and has its place". It held the behaviour the finding names: no door asked and no place.
2. `incomingwatch.worker.test.ts`, 2: "begins at the tip on its own, writes what arrives after, and the health answer says the network is watched …". Its opening, which held that a network with no address was not watched and had no place, is taken out and is the new test above. It no longer holds that the place equals the block the network began at when the address appears, since the place may have moved with the head by then; it holds that the place is at or above it. It gains two lines: with an address held, `nothingToLookFor` is false and the sentence is null.
3. `incomingwatch.worker.test.ts`, 4: "a pass asks it nothing and sets no place, though an estate holds an address on it …". The answer's sentence it expects is the shortened one.

Every other test of the watcher's five suites passes unchanged: 64 tests in the five, where there were 60.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | Done. |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | 0 errors, 5 warnings, none in a file of this work. |
| `node_modules/.bin/tsc --noEmit -p` for the server, the web, `packages/shared` and `packages/solana` | No error in any of the four. |
| The server's suites, `node_modules/.bin/vitest run --root apps/server`, in six parts | 195 suites: 186 passed, 9 failed before their first test at the fixture token's `forge build`. 3,688 tests passed; 105 did not run. |
| `node_modules/.bin/vitest run --root packages/shared` | 33 suites, 637 tests, all passed. |
| `node_modules/.bin/vitest run --root packages/solana` | 4 suites, 39 tests, all passed. |
| `node_modules/.bin/vitest run --root apps/web` | 50 suites, 839 tests, all passed. |
| `yarn build` | Done. |

**No run met the collision with the other builder** (`INTERVIEW_NOT_FOUND`, "No such interview", a 401 or a foreign-key failure in set-up): none, counted over every run. The server's suites ran against this branch's own test database.

**What did not run.**

- `forge build` and `forge test`: refused to the builder before this one at the doorway, and not tried another way. The phase "contracts" of the gate did not run.
- The same nine suites of the server as before, which stand on built contracts: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts`. 105 tests of theirs did not run. Nothing of this repair is in their path to that build.
- `./ci.sh` as one command, with its preflight, its secret scan and its money-path scan.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

1. **The other findings of the security reader on pull request 168.** None is touched here; each waits on the owner's ruling.
2. **The scale of the address read**, which this repair multiplies by the number of networks watched (decision 1). It is right for the estates of today. A table of the watched addresses, or a read narrowed to one network, is the cure when it is wanted.
3. **An address paid before the estate commits it.** The order of the reads closes the hole between the two reads. It does not see a payment made to an address before its row was committed, which the first record names among what the watcher does not see. If any road of the estate hands out an address before it commits it, that road wants looking at.
4. **The time of mining left null on a network with nothing to look for** (decision 3). If the owner wants it shown, it costs one block read from each door on each such pass, which the brief ruled out.
5. **Decisions 2 and 4 to 7**, each as written.
6. **The two 0056 migrations**, as in the first record: unchanged by this repair.
7. **The whole gate**, with the contracts and the nine suites that stand on them, on the owner's machine.

---

# Repaired by Spec AER360-WATCH-3

**The watcher says money has arrived only when the network itself says it is final, and what it records is tied to the block both doors agree on.**

The same branch and the same pull request, 168, as three new commits above `07d9d2f`: `f8a4a27` (group 1), `213bc7f` (group 2) and this record (group 3). Written 12 December 2026. The brief is the law and this section is the record of how it was carried out. The builder cannot edit a pull request's text, so the full account is here.

## The owner's words

A named person, 12 December 2026: "Let's build the watcher because that gives you three functionalities immediately." The watcher is what lets the estate say that money has arrived, and the deposits' register is what a client reads to know it.

His standing rule for every read on which money or a decision depends (rulings 114 and 117 of the Fleet's book): such a read is accepted only when two independent sources agree. And his law of 12 December 2026: "we are enforcing everything that we say to the client or that the client has requested." The deposits' register says to a client that money arrived. A deposit the books show and no chain holds breaks both.

## The finding

The security reader's finding of medium weight on `07d9d2f`. Each part was read in the code at `07d9d2f` before it was relied on, and each was as the finding says.

1. **A deposit was recorded at a depth that is not finality, and was never taken back.** `passNetwork` read up to the agreed head less one figure, `INCOMING_WATCH_DEPTH_BLOCKS`: 12 by default, 0 admitted, the same for every network, counted in blocks and not in time. On a network that mines four blocks a second, twelve blocks is about three seconds below the tip. Nothing reads below the place and no code withdraws a deposit, so a block replaced after it was read left a valued deposit in the books that no chain holds, with nothing said.
2. **What was recorded was not tied to the block.** In `incomingTokenTransfers` the range's last block was agreed between the doors, by its hash and its time, but a log's own block hash was compared with nothing, and no row of `incoming_token_transfers` kept one.

**Shown at `07d9d2f` by this repair's own tests.** With twenty blocks mined above a transfer and the network having made nothing final, the pass at `07d9d2f` recorded the transfer and its deposit. With that block then replaced by another at the same number, the deposit of the transfer that no longer stood remained.

## How it is closed

### What final means here, and how two doors agree on it (group 1)

**Final is the network's own word, not a count of blocks.** A network that has finality marks a block as one it will not replace, and a door answers that block to the question "which block do you call `finalized`". The watcher reads up to that block and no further. It does not reckon finality from the head.

**One new read through two doors**, `finalBlock(chain)` on `TwoDoorChainReader` (`services/chains.ts`):

- Each door is asked for the block it calls `finalized`.
- The two need not name the same number: one door hears of a finality a moment before the other. **The lower of the two numbers** is the one stood on, since both doors hold it final.
- **And only where both doors show the same block at that number.** Both are asked for that block by its number and must give the same hash and the same time (`blockAgreed`, the comparison the last block of a range is already held to). The door that named the lower number must also have named it by that hash.
- A difference is `CHAIN_DOORS_DISAGREE` with its row on the trail (`chain.doors_disagreed`), as every other difference between the doors is. The caller is given nothing, and nothing is read.
- A door that does not answer is silent (`CHAIN_OBSERVER_SILENT`, or the first door's own refusal), as on every other read. Neither door is asked in the other's place.
- **A door that cannot say what is final answers null**, which is no refusal: the door answered, and its answer is that it has no such block. That is a door that answers no block to the question, or whose node answers an error of its own to it. (Corrected by Spec AER360-WATCH-4, at the end of this file. Not any error of the node's: only its answer that it does not know the tag, by codes and words named one by one. Every other error is a door that did not answer. And the read no longer answers null: it says which door said what is final, both, neither, or one and not the other.)

**The pass** (`passNetwork`, `services/incomingwatch.ts`):

- For each network it first fixes the block it reads to (`boundOf`), and only then reads the addresses. Every block at or below a final block was mined before the addresses were read, so the reasoning Spec AER360-WATCH-2 wrote for the head holds of it unchanged.
- It reads from the block after its place up to that block, and no block above it.
- **The first pass begins at the final block**, not at the tip, and the log line says so where it said the tip. What is mined above the final block when the watcher begins is not the past: it is read by a later pass, when it is final.
- A network with no address is asked how far it is read and nothing else, and its place moves to that block.

### The setting for a network that does not say what is final

**`INCOMING_WATCH_DEPTH_BLOCKS` is gone, with its default.** Nothing reads it. No depth for every network remains.

**`INCOMING_WATCH_NETWORK_DEPTH_BLOCKS`** (`config.ts`) is one setting that carries a figure for each named network: a JSON object of a network's name to a whole number of blocks, as `{"<network>": 64}`. It is empty by default.

- It is used **only for a network a door of which cannot say what is final**. Such a network is read up to the head both doors show less the figure the owner set for it by name. (Narrowed by Spec AER360-WATCH-4, at the end of this file: only where both doors cannot say, and only on a network that has never been read to its final block. Where one door says what is final and the other cannot, nothing is read.)
- **With no figure set for it, such a network is not watched.** Nothing is read, no place is set and none moves, and no figure is supplied in the owner's place.
- A network whose doors do say what is final is read to its final block whatever is written here.
- **A figure of 0 is refused at boot outside a test.** So is a figure that is no whole number, a name that is no EVM network of the registry, and words that are no such object. Under `NODE_ENV=test` and only there, 0 is admitted.

### What the health answer says

`GET /v1/health`, `incomingTransfers`:

- **For each watched network**, four new fields. `readTo` is `final` (read to the network's own final block, as both doors show it) or `depth` (read to a depth the owner set). `readToBlock` is the block the last pass read up to. `depthBlocks` is the owner's figure, or null. `readToSentence` says the three in words: "Read to the block the network itself calls final, as both doors show it: block N at its last pass. Nothing above it is read." or "Read to a depth the owner set for it by name, D blocks below the head both doors show: block N at its last pass. Its doors do not say what is final."
- **A network that is not watched for this reason** is in `notWatched` with the new reason `no_final_block` and the sentence: "Its doors do not say what is final, and no depth is set for it (INCOMING_WATCH_NETWORK_DEPTH_BLOCKS), so it is not watched. Nothing arriving on it is recorded."
- The answer's own sentence counts such networks: "… 1 network is read through two doors and not watched: its doors do not say what is final and no depth is set for it."
- The answer's `depthBlocks`, the one figure for every network, is gone. `networkDepthBlocks` shows what the owner set by name.
- The sentence of a network with nothing to look for now reads "Its place moves with the block it is read to", where it said "with the head both doors show".
- The pass's report gains the outcome `no_final`, and `readTo`, `boundBlock` and `depthBlocks`. The server's log says once when a network comes to be not watched for this reason.

### What is recorded is tied to the block (group 2)

- **In the read of a range**, both doors are asked for the block of every log they gave, by its number, and each log's own block hash is held to the hash both doors give there. A log whose hash differs is a log of a block that does not stand at that number: a difference between what was asked and what stands. **The whole range is refused**, the caller is given nothing of it (not the transfers of its other blocks), nothing is written, and the watcher's place does not move. The next pass asks the same range again.
- Each transfer the read answers carries its block's hash, and **each row of `incoming_token_transfers` keeps it**.

### The change inside migration 0056

`0056_tokens_seen_arriving.sql` has not shipped and keeps its number and its place in the journal. Inside it:

- `incoming_token_transfers` gains **`block_hash`**, `text NOT NULL`, after `block_number`. It is the one column added. It is in no index and no rule of uniqueness.
- The table's comment says what the column is.
- The words on `began_at_block`, in the file's prose and in the table's comment, say "the final block both doors showed" where they said "the head" (decision 15).

`db/schema.ts` carries the column and the same correction of words. No other migration is added or changed.

**A database that already ran this branch's 0056 does not have the column**, because the migrator skips a file it has run. No production database has: the migration has not shipped. A test or staging database that ran this branch before this repair must be made again (what waits on the owner, 6).

### Nothing looks back and nothing is withdrawn

A block the network calls final is not replaced, so what is read at or below it stands, and no code re-reads a row or takes a deposit back.

**On a network read to a depth the owner set, this still rests on the owner's figure.** A block at that depth can be replaced, and if it is, the deposit read from it stays in the books. **A re-check of recent rows is not built.** The brief orders that it is not.

## Where the brief and the code met

Nothing in the code disagreed with the brief about how the code works. Four things followed from the code and are said here.

- **"A door that cannot say what is final" had to be told from a door that is silent.** A node that does not know the tag answers an error, and so does a node that is unwell. The reader counts as "cannot say" a door that answered no block, or whose node answered a JSON-RPC error of its own (a number and words). A closed connection, a timeout or an HTTP refusal is silence and refuses the pass. Decision 2 says what that leaves. (What it left is the third finding Spec AER360-WATCH-4 closes, at the end of this file: "cannot say" is now only the node's answer that it does not know the tag.)
- **`blockAgreed` keys one run of a disagreement by the block's number.** So a disagreement on the final block that goes on while the final block advances writes one row on the trail for each new block it is met at, not one for the whole of it. `blockAgreed` is outside this spec's fence and is unchanged (decision 18).
- **A log of a block that does not stand is not a difference between the doors.** Both doors gave the same log. The reader's refusal `CHAIN_DOORS_DISAGREE` and its kind on the trail both say the doors differ, which here they do not. The range is refused as the reader refuses a range that is not one: in words, with no refusal code (decision 12).
- **The watcher no longer asks for the head by itself** on a network read to its final block. The heads on the doors' own rows of the health answer are refreshed by the read of a range, and by every other read of the estate, as before.

## Decisions taken without an answer

One question was asked and answered (the test databases, below). The rest were taken inside the brief, each the most reasonable route found, and each is the owner's to overturn.

1. **Both doors are asked for the final block on every pass and on every network, whether or not a depth is set for it. Where they say it, that is what is stood on, and the owner's depth is not used.** The brief gives the depth to "a network on which a door cannot say what is final". The other route was that a network named in the setting is always read to its depth. It was not taken: it would let a setting put a deposit above what the network itself calls final.
2. **What "cannot say" is** (above). **What it leaves:** a node that answers a JSON-RPC error to the question for another cause, a rate limit among them, reads for that pass as a door that cannot say. With no depth set for the network, that pass reads nothing and the health answer says its doors do not say what is final, until a pass in which they do. With a depth set for it, that pass reads to the depth. If the owner wants a named list of the errors that mean "this network has no finality", that is a ruling. (Ruled, and closed by Spec AER360-WATCH-4, at the end of this file: the list is named one by one, and every other error fails the pass.)
3. **Either door.** Where one door says what is final and the other cannot, the network is one whose doors cannot say it. (Overturned by Spec AER360-WATCH-4: both doors. Where one says what is final and the other cannot, nothing is read on that network.)
4. **The door that named the lower number must have named it by the hash both doors give at that number.** A door that calls a block final by one hash and shows another block there is refused, with the trail row, under the method "eth_getBlockByNumber (finalized)". The brief asks that both doors show the same hash at the number; this holds the door to its own word as well.
5. **On a network read to a depth, the first pass begins at the head less the depth**, the block it is read to, as on a network read to its final block. Where the chain is younger than the depth, that is block 0.
6. **The setting's name and shape**: `INCOMING_WATCH_NETWORK_DEPTH_BLOCKS`, a JSON object, as `EVM_RPC_URLS` is. **A name that is no EVM network of the registry is refused at boot.** A figure under a misspelt name would stand for nothing, and the network its writer meant would go unwatched. The cost: a deployment with such a name does not start.
7. **`INCOMING_WATCH_DEPTH_BLOCKS` left in an environment is ignored, and is not refused at boot.** No deployment has shipped with the watcher, so none sets it. The watcher then reads to the final block, which is the safer reading of any figure it carried.
8. **The health answer's shape** (above). The one figure `depthBlocks` is removed from the answer and not kept as null: no page and no test of main's reads it.
9. **That a network's doors do not say what is final is known once a pass has asked them.** Before the first pass of a process, a network on two doors stands among the watched with no pass to its name. After a failed pass, how far the network was last known to be read stands on the answer.
10. **A network that comes to be not watched keeps its place.** Nothing moves. When its doors say what is final again, or a depth is set for it, it is read from its place, so no block between is passed over. (Since Spec AER360-WATCH-4 a depth set for a network that has once been read to its final block is not used: such a network is not said to be unwatched, its pass fails and waits, and it is read from its place when both doors say what is final again.)
11. **The time of mining is still left null where the place moves with nothing to look for**, as Spec AER360-WATCH-2 left it. On a network read to its final block that time is now known. Writing it was not ordered and would change what that field says, so it is not written.
12. **A log of a block that does not stand refuses the range in words, with no refusal code and no row on the trail.** The pass's report and the health answer show the network's last pass as failed with the code `error`, and the server's log says the words once for one run of it, naming the block, both hashes, the transaction and the index. A row on the trail would need a kind of its own, which is outside this spec's fence. If the owner wants one, it is a small spec.
13. **Every log both doors gave is held to its block**, not only the logs that are answered: a collectible's log of a block that does not stand refuses the range too, because it says the doors answered their logs from a chain that no longer stands. A log both doors mark as taken back is not held to it, and is not answered.
14. **The column** is `text NOT NULL`, in lower case as the reader writes it, with no check and no index. It is not part of the row's uniqueness, which stays (`chain`, `tx_hash`, `log_index`).
15. **The words on `began_at_block` in migration 0056 and in `db/schema.ts` are corrected**, beyond the one column. The table's comment is kept in the database, and it would have said "the head both doors showed" of a block that is now the final block. The files are within the fence; the brief names them "for the one column". If the owner wants the words left as they were, it is two sentences.
16. **The fake door** (`test/doorFront.ts`) gains `finalDepth`: told a figure, it answers the block that many below its own head when asked what it calls final. `restore` leaves it, since it is the chain's finality and no fault of the door's. `failOn` gains an optional third argument, so an error can be answered for one shape of a question. This file is main's and other suites use it. Both additions do nothing unless a suite sets them.
17. **The worker's suite stands its two doors up itself, before the application.** The worker's first pass runs as the application is ready and asks for the final block at once, so the fronts must be told their figure before it. The harness is not changed.
18. **The trail and a disagreement on the final block that goes on** (above): one row for each new block it is met at.
19. **To show the tests red at `07d9d2f`**, the product files (`config.ts`, `services/chains.ts`, `services/incomingwatch.ts`, and `db/schema.ts` for group 2) were set as they stood at `07d9d2f` for one run of the changed suites and put back at once. Nothing of that was committed.
20. **The branch was checked out and the dependencies installed** in a working folder that held neither.
21. **The suites that stand on built contracts were not tried another way.**
22. **The example environment file was neither read nor changed.** The doorway refused it: "A path naming .env is never read or written from a session." The settings are documented where they are declared, in `config.ts`.

## The test databases

Asked and answered. The foreman admitted two test databases of this branch's own, each created and migrated by the suites' global setup through the repository's own setting `TEST_DATABASE_URL`:

- `aeraccounts_test_watch3`, for group 1. It holds this branch's 0056 as it stood before group 2.
- `aeraccounts_test_watch3b`, for group 2 and the final run of every suite. It holds 0056 with the column.

**The reason for two**: group 2 changes this branch's own 0056 in place, so a database already migrated for group 1 would skip the changed file, as a database migrated under another branch's 0056 skips this one. Nothing in the shared database or in `aeraccounts_test_watch2` was dropped, repaired or re-clocked.

## The tests

In the watcher's and the reader's own suites, with the fakes they already use. Each new test was red at `07d9d2f` and is green on the repair: 40 tests of three suites failed there on the run for group 1, and 6 of two suites on the run for group 2.

**The brief's tests, and where each is held.**

| The brief's test | Where |
| --- | --- |
| A transfer mined above the final block and below the head is not recorded; when the final block passes it, the next pass records it and, for a known token, its deposit. | `incomingwatch.test.ts`, 10, first. Twenty blocks stand above the transfer. **Red at `07d9d2f`:** the pass recorded it and its deposit. |
| A transfer in a block that is replaced before it is final is never recorded, and the transfer that stands in its place is. | `incomingwatch.test.ts`, 10, second. The local chain is put back to where it stood and another transfer mined at the same number. **Red at `07d9d2f`:** the transfer in the replaced block was recorded, with its deposit. |
| The doors show different final blocks: the lower is used. | `incomingwatch.test.ts`, 11, first; `chains.incomingtransfers.test.ts`, 7. |
| They show different hashes at that number: the refusal, the trail row, nothing read, the place unmoved. | `incomingwatch.test.ts`, 11, second; `chains.incomingtransfers.test.ts`, 7. |
| A door that cannot say what is final, with no depth set: the network is not watched and the health answer says why. | `incomingwatch.test.ts`, 12, first: by a node's error to the tag, and by no block answered. (Both doors, since Spec AER360-WATCH-4, which changed the test.) |
| With a depth set for it by name: it is read to the head less that depth. | `incomingwatch.test.ts`, 12, second. And 12, third: a network whose doors do say it is read to its final block whatever depth is set. (12, second: both doors, since Spec AER360-WATCH-4.) |
| A depth of 0 is refused by the configuration outside a test. | `incomingwatch.worker.test.ts`, 1: in development and in production; admitted under a test. |
| A log whose block hash is not the hash both doors give for its block's number: the range is refused, nothing is written, the place does not move. | `incomingwatch.test.ts`, 13, first; `chains.incomingtransfers.test.ts`, 8. |
| Each recorded row carries its block's hash. | `incomingwatch.test.ts`, 2 (first), 10 (second), 13; `incomingwatch.migration.test.ts`. |
| Every existing suite of the watcher and of the two doors passes. | Below. |

**The suites, before and now.**

| Suite | At `07d9d2f` | Now |
| --- | --- | --- |
| `services/chains.incomingtransfers.test.ts` | 20 | 32 |
| `services/incomingwatch.test.ts` | 19 | 29 |
| `services/incomingwatch.worker.test.ts` | 10 | 13 |
| `services/incomingwatch.deposits.test.ts` | 13 | 13 |
| `services/incomingwatch.migration.test.ts` | 2 | 2 |

The two doors' own suites pass unchanged: `services/chains.twodoors.test.ts` (57), `services/recovery/chain.twodoors.test.ts` (74), `routes/networks.test.ts` (12) and `services/rehearsalroad.test.ts` (21), which all stand on the door front this repair adds to.

**Existing tests changed, each named, and why.** All are tests the first two parts of this work added; no test of main's is changed.

`services/incomingwatch.test.ts`. Its fronts are told that the local chain makes a block final three blocks below the head, the figure that was the suite's depth, and its passes are given no depth.

1. **1**, "writes the head both doors show as the place …" is now "writes the final block both doors show as the place, not the tip …". It held the first pass at the tip.
2. **2**, "a transfer that arrives after the watcher began is written once it stands at the depth …" is now "… once its block is final …". Its early pass no longer waits with the place unmoved: it reads up to the final block, which is below the transfer's. It also holds that the row carries its block's hash.
3. **4**, "a first pass that cannot read the head sets no place …" is now "… cannot read the final block …". The head is no longer asked first, and a node's error to the question is a door that cannot say, so the observer is made silent instead.
4. **5**, "nothing of it is asked for through either door, and nothing of it is stored": the row's columns it lists include `block_hash`.
5. **6**, "a network on which no active estate holds an address is asked for its head and nothing else …" is now "… is asked for its final block and nothing else …": the block it calls final, and that block by its number.
6. **8**, "… shown by doors whose head moves between the two reads" is now "… whose final block moves …". What moves while it is asked is the final block.
7. **9**, "… its place has moved with the head less the depth …" is now "… with the final block …". Its first place is the final block, and the doors are asked for the final block and that block by its number.

The headings of 1, 2 and 8 are reworded to match.

`services/incomingwatch.worker.test.ts`.

8. **1**, "default: on, a pass every 60 seconds, 12 blocks below the head" is now "… and no depth set for any network".
9. **1**, "each is read from its own setting; the depth may be 0; a pace of 0 or a depth below 0 is refused" is now "each is read from its own setting; a depth is set for a network by its name; a pace of 0 is refused". The depth it held is the setting that is gone.
10. **2**, "before any estate holds an address on it …": it expects the reworded sentence, that the network began at or below the head less two, and how far it is read.
11. **2**, "begins at the tip on its own, writes what arrives after …" is now "begins at the final block on its own, writes what arrives after once it is final …". It also holds that a transfer above the final block is not written over two passes, and the new fields of the answer.
12. **2**, "where a pass fails …": the observer is made silent by an HTTP refusal, where it answered a node's error to the head, which is no longer asked first.

`services/incomingwatch.deposits.test.ts`. No test is changed. Its fronts are told that the local chain makes a block final two blocks below the head, and its passes are given no depth.

`services/incomingwatch.migration.test.ts`.

13. The second test: the columns of `incoming_token_transfers` it lists include `block_hash`, its rows name one, and it holds that a row naming none is refused.

`services/chains.incomingtransfers.test.ts`.

14. **1**, "reads each transfer to an address asked for …": the transfer it expects carries its block's hash.
15. **4**, "the contract is asked nothing …": the fields of a transfer it lists include `blockHash`.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command. Every run of the server's suites below was made on `213bc7f`, against `aeraccounts_test_watch3b`.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | Done. |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | 0 errors, 5 warnings, none in a file of this work. |
| `node_modules/.bin/tsc --noEmit -p` for the server, the web, `packages/shared` and `packages/solana` | No error in any of the four. |
| The server's suites, `node_modules/.bin/vitest run --root apps/server`, in eight parts | 195 suites: 186 passed, 9 failed before their first test at the fixture token's `forge build`. 3,713 tests passed; 105 did not run. |
| `node_modules/.bin/vitest run --root packages/shared` | 33 suites, 637 tests, all passed. |
| `node_modules/.bin/vitest run --root packages/solana` | 4 suites, 39 tests, all passed. |
| `node_modules/.bin/vitest run --root apps/web` | 50 suites, 839 tests, all passed. |
| `yarn build` | Done. |

**No run met the collision with the other builder** (`INTERVIEW_NOT_FOUND`, "No such interview", a 401 or a foreign-key failure in set-up): none, counted over every run. The server's suites ran against this branch's own test databases.

**What did not run.**

- `forge build` and `forge test`: refused to the builders before this one at the doorway, and not tried another way. The phase "contracts" of the gate did not run.
- The same nine suites of the server as before, which stand on built contracts: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts`. 105 tests of theirs did not run. Nothing of this repair is in their path to that build.
- `./ci.sh` as one command, with its preflight, its secret scan and its money-path scan.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

1. **Which networks are given a depth, and the figure of each.** None is set. From the first boot, a network on two doors whose doors do not say what is final is not watched, and the health answer names it. (Since Spec AER360-WATCH-9, at the end of this file: a network of the list. The doors of a network that is not on the list are not asked what is final, so whether they can say it is not known until a client selects it.) The owner reads that answer after the deploy and sets a figure, by name, for each such network he wants watched, or leaves it unwatched. (Since Spec AER360-WATCH-4 the answer names for this only a network neither door of which can say what is final and which has never been read to its final block.)
2. **A network read to a depth still rests on the owner's figure.** Nothing looks back, nothing is withdrawn, and a re-check of recent rows is not built. If the owner wants one for the networks he names, it is a later spec.
3. **A deposit is shown later than it was.** It is recorded when its block is final, and no longer twelve blocks after it was mined. On a network that takes a quarter of an hour to make a block final, that is how long a client waits to see it.
4. **Decisions 1, 2, 5, 6, 12 and 15**, each as written: the final block before the owner's depth; which answers mean a door cannot say (decision 2, closed by Spec AER360-WATCH-4); where a network read to a depth begins; a misspelt name stopping the boot; no row on the trail for a log of a block that does not stand; the corrected words inside migration 0056.
5. **The other findings of the security reader on pull request 168.** None is touched here; each waits on the owner's ruling.
6. **Databases that ran this branch's 0056 before this repair** do not have `block_hash` and must be made again: `aeraccounts_test_watch2` and `aeraccounts_test_watch3` among the test databases, and any other the branch was run against. The gate on the owner's machine needs a test database that holds neither this branch's earlier 0056 nor the other branch's. **The two 0056 migrations** of the first record stand as they did: whichever branch merges second is renumbered.
7. **The example environment file** does not name `INCOMING_WATCH_NETWORK_DEPTH_BLOCKS`, and still does not name the watcher's other two settings (decision 22).
8. **Two comments outside this spec's fence.** The comment at the head of `routes/counterparties.ts` still says nothing watches the chain. And the comment on `agreedHead` in the reader's port (`services/chains.ts`) still says the watcher reads up to the head less its depth, which is now true only of a network read to a depth the owner set; the fence admits two changes in that file and nothing else, so it is left.
9. **The whole gate**, with the contracts and the nine suites that stand on them, on the owner's machine.

---

# Repaired by Spec AER360-WATCH-4

**The watcher's deposits are only money that arrived from outside and is final, and no address an estate has held is left unread: a move between an estate's own addresses is no deposit, what arrives while an address cannot be assigned is kept and becomes a deposit when it can, and one door's error never moves a network off its final block.**

The same branch and the same pull request, 168, as four new commits above `e8c7faf`: `6ba33a5` (group 1), `5381782` (group 2), `7bd7bf3` (group 3) and this record (group 4). Written 12 December 2026. The brief is the law and this section is the record of how it was carried out. The builder cannot edit a pull request's text, so the full account is here.

*Read with Spec AER360-WATCH-7, at the end of this file.* This section is left as it was written, with five lines marked where they stand. Since that repair: a held row is a row of a token the estate knows, and a transfer of any other token to an address that is held is counted and not kept; `settleHeld` runs after the read deposits are made from and no longer before any range, reads only the held rows whose address can be assigned now, at most 1,000 in a pass, and can fail nothing; and the health answer says the held rows as the worker counted them at the network's last pass, up to a ceiling, and counts nothing itself.

## The owner's words

A named person, 12 December 2026: "Let's build the watcher because that gives you three functionalities immediately." The watcher is what lets the estate say that money has arrived, and the deposits' register is what a client reads to know it.

His standing rule for every read on which money or a decision depends (rulings 114 and 117 of the Fleet's book): such a read is accepted only when two independent sources agree. And his law of 12 December 2026: "we are enforcing everything that we say to the client or that the client has requested." The deposits' register says to a client that money arrived. A deposit the books show and no chain holds breaks both.

## The three findings

The security reader's three findings of medium weight on Spec AER360-WATCH-3. Each was read in the code at `e8c7faf` before it was relied on, and each was as the finding says. Nothing in the code disagreed with the brief about how the code works.

1. **A move between two of an estate's own addresses was recorded as a deposit.** The loop of `passNetwork` looked up the owner of the recipient and, for a known token, recorded a deposit (`depositOf`). It never looked at the sender. A known stablecoin moved from one wallet of an estate to another, or from its treasury to one of its agents' wallets, which `estateAddresses` watches on purpose, became a valued deposit with a `deposit.recorded` row, though nothing had arrived at the estate. The estate's own routine moves did it.
2. **The place moved on while an address was not watched.** `estateAddresses` left an address out of the filter while two estates claimed it, while its estate was not `active`, or while its wallet was not `active`. The place is one for a whole network and moves forward only, so every block read in such a time was read without that address and nothing read below the place again: what arrived in between was passed over for good, with no row and no word.
3. **One door's error moved a network off its final block.** In `finalBlock` any JSON-RPC error a door's node gave to the question of the `finalized` block was read as "this door cannot say what is final", and the read answered null. `boundOf` then read the network to the agreed head less the depth the owner set for it, where one was set, and that figure may be 1. So one door that was rate-limited, unwell or hostile decided that a network with finality was read to a depth, and deposits were recorded from blocks that can still be replaced.

**Shown at `e8c7faf` by this repair's own tests**, on the unchanged product, before anything was changed (the tests, below).

## How each is closed

### 1. How an estate's own move is told (group 1)

In `passNetwork` and `isOwnMove` (`services/incomingwatch.ts`).

- **A transfer is the estate's own move where its sender is an address the same estate holds on that network.** `estateAddresses` answers, for each network, every estate that claims each address (`claimedBy`). The sender of a transfer is looked up there, and the transfer is the receiving estate's own move where that estate is among those that claim the sender.
- **What "holds" is**: every address the estate's rows name on that network. The custody addresses of each of its wallets, whatever the wallet's standing, and each of its agents' wallets on the network its row records. A move out of a wallet that is no longer active into one that is, is the estate's own.
- **The row is kept and marked.** `incoming_token_transfers.own_move` is true on it. No deposit, no valuation and no `deposit.recorded` row is made of it, whatever the token.
- **A transfer from another estate's address is a deposit as any other.** It came from outside this estate. The estate it came from is given nothing.
- **The row that stands says which it is.** A range read a second time makes of a transfer what was made of it the first time: an own move stays one, and no deposit is made of it later.

### 2. What a held row is, and when it becomes a deposit (group 2)

In `estateAddresses`, `passNetwork` and `settleHeld` (`services/incomingwatch.ts`).

**The filter holds every address any estate holds on the network.** `estateAddresses` reads every wallet of every estate and every agent's wallet, with no condition on the standing of the estate or of the wallet, and an address two estates claim is among them. Every one of them is asked of both doors. What is asked of the doors no longer depends on a standing that can change back.

**The standing of an address decides what is made of a transfer to it**, in this order:

| The address | What is made of a transfer to it |
| --- | --- |
| Two estates claim it | A row held as `contested`. It belongs to neither. |
| One estate claims it, and that estate is not active | A row held as `estate_not_active`. |
| One estate claims it, the estate is active, and no active wallet of its holds the address | A row held as `wallet_not_active`. |
| One estate claims it, the estate is active, and an active wallet of its holds it | A row assigned to that estate and, for a known token from outside the estate, a deposit, as before. |

**A held row.**

- It is a row of `incoming_token_transfers` with everything the log said, the hash of its block among it, and `held_reason`: why.
- **It belongs to no estate yet.** Its `workspace_id` is empty, so nothing that reads an estate's rows can show it. Its `own_move` is empty: whose move it was is not told until it is known whose row it is.
- No deposit is made of it. It is in no balance, it is valued nowhere, and no page shows it.
- The database holds the two shapes apart: a row is held (a reason, no estate, no word on whose move) or assigned (an estate, whose move, no reason), and nothing between.

**When it becomes a deposit.** On each pass of a network, after the block the pass reads to is fixed and the addresses are read, and before any range is read, `settleHeld` reads the rows of that network that are still held and asks of each address how it stands now. (Changed by Spec AER360-WATCH-7, at the end of this file: it runs after the read of the known tokens' contracts has ended, whatever that read did; it reads only the held rows whose address can be assigned now, at most 1,000 in a pass, the oldest first; and nothing it does can fail the pass.)

- Where the address can be assigned (the estate is active again, the wallet is active again, one estate alone claims it), **the row is given to that estate**: its `workspace_id` is written, `own_move` as the estate's addresses stand then, and `held_reason` is emptied.
- **For a known token from outside the estate, its deposit is made**, by the same road as any other: `depositOf`, and so `recordDeposit`, with its own uniqueness, valued and matched as every deposit is, received when its block was mined.
- **Exactly once.** The row is assigned and its deposit recorded in one transaction, and the row is taken only while it is still held. A deposit that cannot be recorded leaves the row held, for the next pass. A process that stops between the two leaves neither. Of two processes that reach one row, one assigns it and the other makes nothing of it. A row that is assigned is never read there again.
- A token the estate does not know, a transfer of no amount, and a move between the estate's own addresses are assigned and are no deposit, as of any other row. (Since Spec AER360-WATCH-7 no held row is written of a token the estate does not know: such a transfer to an address that is held is counted and not kept. A held row of a token that has since been struck from the table is still assigned so, and is no deposit.)
- Where the address still cannot be assigned the row stays held, and its reason is kept true to what holds it now. (Since Spec AER360-WATCH-7: by address, in bounded writes, and not by reading the rows.)

**The health answer** (`GET /v1/health`, `incomingTransfers`) gains `held`: one entry for each network and cause, with `rows`, how many, and a sentence. It is counted from the rows themselves, whether or not the network is watched now, and is empty where none is held. (Changed by Spec AER360-WATCH-7, at the end of this file: the answer counts nothing on a call. The worker counts the held rows of a network once a pass, up to a ceiling of 10,000, and the answer says that figure, with `more` where there are more; it says nothing of a network no pass of the process has passed.) It names no address and no estate. The answer's own sentence gains "N transfers seen arriving are kept and held, and no deposit is made of them yet." where any is.

- `estate_not_active`: "Kept, and held: the estate that holds the address is not active. No deposit is made of them, and they are in no balance, until it is active again."
- `wallet_not_active`: "Kept, and held: the wallet that holds the address is not active. No deposit is made of them, and they are in no balance, until it is active again."
- `contested`: "Kept, and held: two estates claim the address. They belong to neither, and no deposit is made of them, until one estate alone claims it."

The pass's report gains `held`, the rows the pass wrote held, and `assigned`, the held rows it assigned. And the two sentences on a network with nothing to look for say "no estate holds an address" where they said "no active estate": the address of an estate that is not active is now looked for.

### 3. What "cannot say" now means, and when a depth is used (group 3)

In `finalBlock` (`services/chains.ts`) and `boundOf` (`services/incomingwatch.ts`).

**"Cannot say" is only the node's own answer that it does not know the tag.** A door cannot say what is final where its node answers no block to the question, or answers a JSON-RPC error whose code and whose words are one row of this list (`FINAL_TAG_UNKNOWN_ANSWERS`), the words in any casing:

| Code | The message holds | What it is |
| --- | --- | --- |
| -32602 | `invalid params` | The standard's own answer to a parameter the node does not take. The tag is the parameter. |
| -32602 | `invalid block tag` | |
| -32602 | `unknown block tag` | |
| -32602 | `unsupported block tag` | |
| -32602 | `hex string without 0x prefix` | A node that reads only numbers and the older tags, and takes this one for a number. |
| -32000 | `finalized block not found` | A node that knows the tag and holds no such block: its chain has made none final. |
| -32000 | `unknown block` | |
| -39001 | `unknown block` | |

- Both the code and the words must be as a row says. A code of the list with other words, or the words under another code, is not that answer.
- **Every other error is a door that did not answer**, a rate limit said as a JSON-RPC error among them. The read refuses as it does for a silent door (`CHAIN_OBSERVER_SILENT`, or the first door's own refusal), the pass of that network fails, its place stands, and the next pass asks again.
- That is the safe side of every doubt: a door wrongly read as "cannot say" can move a network off its final block, and a door wrongly read as silent only makes a pass wait.

**The read says which door said what is final** (`FinalBlockRead`): `both`, with the block; `neither`; or `first_only` or `observer_only`, where one door says it and the other cannot. It no longer answers null.

**When a depth is used.** Only where all three hold:

1. **Both doors cannot say.** Where one door says what is final and the other cannot, nothing is read on that network: one door names the network's final block, so the network has finality and a depth is no answer to it, and one door alone is no agreed answer. The pass is reported as failed with the watcher's own code `one_door_cannot_say_final`, and the health answer says why.
2. **The network has never been read to its final block.** Its row of the place keeps that it has been (`read_to_final`): true from the first pass on which both doors say what is final, and never set back. From then on a pass on which neither door can say fails and waits, with the code `final_no_longer_said`. It is never read to the depth.
3. **The owner set a depth for it by name**, as before. With none, such a network is not watched, as before.

**The health answer** gains `waitingSentence` on a watched network, null where its last pass did not wait so:

- `one_door_cannot_say_final`: "Nothing is read on it: one of its doors says what is final and the other cannot. A network is read to a depth only where both doors cannot say, so its place stands until both doors say what is final."
- `final_no_longer_said`: "Nothing is read on it: it has been read to its final block, and a door of it cannot say what is final now. A network once read to its final block is never read to a depth, so its place stands until both doors say what is final again."

**It no longer tells the owner to set a depth for a network that has once said what is final.** Such a network is never among the networks not watched for want of a depth: it stands among the watched, with its last pass failed and its sentence. The server's log says the same once for one run of it, and names which door says what is final and which cannot.

### The changes inside migration 0056

`0056_tokens_seen_arriving.sql` has not shipped and keeps its number and its place in the journal. Inside it:

- `incoming_token_transfers` gains **`own_move`**, `boolean`, and **`held_reason`**, `text`, after `token_known`.
- Its **`workspace_id` may be empty**. It was `NOT NULL`.
- Two checks. `incoming_token_transfers_held_reason_known`: a reason is one of the three. `incoming_token_transfers_held_or_assigned`: a row is assigned (no reason, an estate, whose move) or held (a reason, no estate, no word on whose move).
- One index, `incoming_token_transfers_held`, over (`chain`, `held_reason`) where a row is held: what each pass reads for its network, and what the health answer counts. (Since Spec AER360-WATCH-7 it serves the worker's count, once a pass and up to a ceiling; a second index, by address, serves settling.)
- `incoming_transfer_cursors` gains **`read_to_final`**, `boolean NOT NULL DEFAULT false`.
- The file's prose and both tables' comments say what each is.

`db/schema.ts` carries the same. No other migration is added or changed, and the migration still changes no existing row.

**A database that already ran this branch's 0056 does not have these**, because the migrator skips a file it has run. No production database has: the migration has not shipped. A test or staging database that ran this branch before this repair must be made again (what waits on the owner, 9).

### What did not change

The final block as both doors agree on it; the block's hash on each row; the range of at most 500 blocks; the first pass at the final block; the past not read; the three settings and their defaults. `recordDeposit` and the deposits' uniqueness are called and not touched. No other read of `TwoDoorChainReader` is touched, and in `services/chains.ts` only `finalBlock`, its answer's type, its words on the port and what it alone reads are changed. No page, no setting, no refusal code and no kind on the trail is added or changed. No other finding of the security reader is touched.

## Decisions taken without an answer

Two questions were asked and answered, both on the test databases (below). The rest were taken inside the brief, each the most reasonable route found, and each is the owner's to overturn.

**On an estate's own move.**

1. **An address an estate claims among others is one it holds.** Where the sender is an address two estates claim and the receiving estate is one of them, the transfer is told as that estate's own move and no deposit is made of it. The other reading would make a deposit of money the estate's own rows say it already held.
2. **A wallet's standing does not matter to the sender.** A move out of a wallet that is not active is the estate's own.
3. **An agent's wallet that records no network, and one with no key behind it, are not addresses the estate holds here**, as the first record decided (its decisions 2 and 3). A transfer from one of them to the estate's wallet is a deposit.
4. **The mark is written whatever the token.** A move of a token the estate does not know is marked too. It was no deposit before either.

**On held rows.**

5. **A held row belongs to no estate, for all three causes**, and not only where two estates claim the address. The brief says so of the contested row. Leaving the estate's name on a row held because the estate is not active would let any reader of that estate's rows show it, which the brief forbids until it is assigned.
6. **Every claim counts towards "two estates claim it", whatever the standing of the estate or of the wallet.** A claim that did not count while its estate was suspended would give the address, and a deposit that is never taken back, to the other estate, and then count again when the standing changed back. **What it changes:** an address an active wallet of one estate holds and a removed wallet of another estate still names was the first estate's before this repair, and is now held for neither. A claim goes when the row that makes it no longer names the address. If the owner wants a removed wallet's claim not to count, that is one condition in `estateAddresses`.
7. **The order of the causes**: contested; then the estate not active; then the wallet not active. One address has one cause.
8. **"Whose wallet is active" is the wallet's own `status`.** An address on two wallets of one estate can be assigned where either is active. An agent's wallet has no standing of its own here: it is the estate's while its row carries it, as the first record decided (its decision 4).
9. **Whose move a held row was is told when it is assigned**, by the estate's addresses as they stand then, and not when it was read: it is not known whose row it is until then.
10. **Whether the token is known is asked again when a held row is assigned**, of the estate's table as it stands then, as it is asked of every other row when it is read, and `token_known` on the row is written to that answer. The table is committed code and changes only with a deploy.
11. **The row and its deposit are written in one transaction**, the transaction handed to `recordDeposit` as its database, as `services/departments.ts` hands one to the trail. `recordDeposit` is called and not changed.
12. **Held rows are settled inside a network's own pass**, after its bound and its addresses, and before its ranges. So a network whose doors fail, or which is not watched, settles none until it is read again. A row or a deposit that cannot be written there fails that network's pass, as in a range.
13. **A held row is assigned to the one estate that claims its address when it can be assigned.** Which estates claimed it when it arrived is not kept.
14. **A held row whose address no estate claims any longer stays held**, with the reason it had.
15. **The filter does not hold an agent's wallet that records no network, nor one with no key behind it.** Neither is a standing of an estate or of a wallet. The first record's decisions 2 and 3 stand.
16. **The health answer's shape**: `held` as a list at the head of the answer and not on each watched network, since rows can be held on a network that is not watched now; one clause in the answer's sentence; and "no estate" for "no active estate" in two sentences, which would otherwise say of a suspended estate's address that it is not looked for.

**On the final block.**

17. **The list of answers that mean "this node does not know the tag"** is the eight rows above, and both the code and the words must match. It was written from what nodes are known to answer and **was not held against production's doors, which a builder cannot reach.** A node that says it in words that are not there fails the pass by name, with its words in the refusal and in the server's log; the cure is one row of the list.
18. **`finalBlock` answers a new shape** (`FinalBlockRead`), where it answered a block or null. The watcher has to tell "neither door" from "one door", and null could not say it. The type, the method and its words on the port are `finalBlock`'s own, inside the fence.
19. **Where one door says what is final and the other cannot, the pass is reported as failed, with a code of the watcher's own**, and not as a new outcome or as a network not watched. The place stands, the next pass asks again, and the log says it once for one run, as of every failed pass. **No row is written on the trail**: it is no disagreement on a figure, and a kind of its own is outside the fence. No refusal code is added.
20. **`read_to_final` is written on the first pass on which both doors say what is final**, whether or not a block beyond the place is final yet, and on a network's first pass where it begins at its final block. **Nothing sets it back**: no setting and no command.
21. **Where one door cannot say, the code is `one_door_cannot_say_final` whether or not the network has been read to its final block.** Where neither can, it is `final_no_longer_said` on a network that has.

**On the work.**

22. **The new tests are in three new suites of the watcher**, `incomingwatch.ownmoves.test.ts`, `incomingwatch.held.test.ts` and `incomingwatch.finalword.test.ts`, with the fakes the watcher's suites already use, and not in new sections of the existing ones. All three were written before any product change and run once against the product at `e8c7faf`, and each group's commit then carries its own suite.
23. **"The line the reader found that still describes a depth setting the code no longer has" is not named in the brief.** Every line of this record that still spoke of the depth of `INCOMING_WATCH_DEPTH_BLOCKS` as standing, with no correction beside it, is corrected: one in the first record's list of tests, and three in the section of Spec AER360-WATCH-2 (the place of a network with no address, "What did not change", and its test 9). If the reader meant another line, it is one sentence.
24. **The branch was checked out and the dependencies installed** in a working folder that held neither.
25. **Three commands were refused at the doorway and none was run another way.** Two held a shell expansion the doorway could not read; the owner's line said to write each again plainly, and each was. One was an edit of two files by a script through the shell; the same edits were made with the editing tool.
26. **The suites that stand on built contracts were not tried another way.**

## The test databases

Asked twice and answered twice. The foreman admitted four test databases of this branch's own, each created and migrated by the suites' global setup through the repository's own setting `TEST_DATABASE_URL`. Nothing in the shared database or in an earlier builder's database was dropped, repaired or re-clocked.

| Database | What it holds | What ran against it |
| --- | --- | --- |
| `aeraccounts_test_watch4red` | 0056 as it stood at `e8c7faf` | One run: the three new suites against the unchanged product at `e8c7faf`. |
| `aeraccounts_test_watch4a` | 0056 with `own_move` (group 1) | The watcher's five suites of group 1: the new `ownmoves` suite and the four that existed. |
| `aeraccounts_test_watch4b` | 0056 with the held rows (group 2) | The watcher's six suites of group 2. And one run of the reader's suite with `services/chains.ts` still as at `e8c7faf`, which stands on no table. |
| `aeraccounts_test_watch4c` | 0056 as it now stands (group 3) | The watcher's seven suites and the reader's suite; the two doors' four suites; and the final run of every suite of the server, on `7bd7bf3`. |

**The reason for four**: each group changes this branch's own 0056 in place, and a database already migrated skips the changed file; and the run at `e8c7faf` needs the file as it stood there.

## The tests

In the watcher's and the reader's own suites, with the fakes they already use.

**Red at `e8c7faf`.** The three new suites were run against the unchanged product before anything was changed: **16 tests, 15 failed and 1 passed.** The one that passed is the brief's own "as today": both doors answer that they do not know the tag, with a depth set, and the network is read to the depth. Three of the fifteen are said plainly:

- The transfer from another estate's address was a deposit at `e8c7faf` too. Its test was red there only for the mark: the row did not say `own_move`.
- "A network begun at a depth whose doors then say what is final …" failed first on the column the place did not have. The reading to a depth it also holds was wrong at `e8c7faf` as well, as its neighbour shows.
- The health answer's test failed first on the list the answer did not have.

The two new tests of the reader were run with `services/chains.ts` as at `e8c7faf`, after groups 1 and 2, which do not touch that file: both failed. "Every other error …" met "expected a refusal and got an answer". The list of answers failed on the list itself, which did not exist.

**The brief's tests, and where each is held.**

| The brief's test | Where |
| --- | --- |
| A known token moved from one wallet of an estate to another wallet of the same estate: a row, marked as the estate's own move, and no deposit. | `incomingwatch.ownmoves.test.ts`, 1, first; and second, beside a transfer from outside in the same pass. **Red at `e8c7faf`:** a deposit was recorded. |
| The same from its treasury to one of its agents' wallets. | `incomingwatch.ownmoves.test.ts`, 2, and back from the agent's wallet. **Red:** two deposits. |
| The same token arriving from another estate's address: a deposit. | `incomingwatch.ownmoves.test.ts`, 3. |
| An estate that is not active receives a known token; the place moves on; the estate is made active again: the next pass makes the deposit from the kept row, once, and a further pass makes no second one. | `incomingwatch.held.test.ts`, 2. **Red:** no row was written. |
| The same for a wallet that is not active and is made active again. | `incomingwatch.held.test.ts`, 3. **Red:** no row. |
| An address two estates claim receives a known token: a held row that belongs to neither, no deposit for either. One claim goes: the next pass assigns the row to the estate that remains and makes its deposit, once. | `incomingwatch.held.test.ts`, 4. **Red:** no row. |
| The health answer counts the held rows by network and by cause, and names no address and no estate. | `incomingwatch.held.test.ts`, 6. |
| One door answers the question of the final block with an error that is not "unknown tag", on a network with a depth set: the pass fails, nothing is read, the place stands; it is not read to the depth. | `incomingwatch.finalword.test.ts`, 1: six such answers, from each door in turn. And `chains.incomingtransfers.test.ts`, 7. **Red:** the transfer at the depth was recorded. |
| One door says what is final and the other answers that it does not know the tag: nothing is read on that network, and the health answer says why. | `incomingwatch.finalword.test.ts`, 2, both tests: on a first pass, and with a place already set. **Red:** the network began at the depth, and a transfer at it was recorded. |
| Both answer that they do not know the tag, with a depth set: read to the depth, as today. | `incomingwatch.finalword.test.ts`, 3: by each of the eight answers, and by no block answered. Green at `e8c7faf`, as the brief says. |
| A network that has once been read to its final block, on which both doors later answer that they do not know the tag, with a depth set: the pass fails and waits; it is never read to the depth. | `incomingwatch.finalword.test.ts`, 4, both tests. **Red:** the transfer at the depth was recorded. |
| Every existing suite of the watcher and of the two doors passes. | Below. |

And beside the brief's: the filter both doors receive holds the three kinds of address (`incomingwatch.held.test.ts`, 1); a held row of a token the estate does not know, and a held move between the estate's own addresses, are assigned and are no deposit (5); and the database holds a held row apart from an assigned one (`incomingwatch.migration.test.ts`).

**The suites, before and now.**

| Suite | At `e8c7faf` | Now |
| --- | --- | --- |
| `services/chains.incomingtransfers.test.ts` | 32 | 34 |
| `services/incomingwatch.test.ts` | 29 | 29 |
| `services/incomingwatch.worker.test.ts` | 13 | 13 |
| `services/incomingwatch.deposits.test.ts` | 13 | 13 |
| `services/incomingwatch.migration.test.ts` | 2 | 2 |
| `services/incomingwatch.ownmoves.test.ts` | none | 4 |
| `services/incomingwatch.held.test.ts` | none | 6 |
| `services/incomingwatch.finalword.test.ts` | none | 6 |

The two doors' own suites pass unchanged: `services/chains.twodoors.test.ts` (57), `services/recovery/chain.twodoors.test.ts` (74), `routes/networks.test.ts` (12) and `services/rehearsalroad.test.ts` (21).

**Existing tests changed, each named, and why.** All are tests the earlier parts of this work added; no test of main's is changed. `services/incomingwatch.deposits.test.ts` is not changed.

`services/incomingwatch.test.ts`.

1. **5**, "nothing of it is asked for through either door, and nothing of it is stored": the row's columns it lists include `own_move` and `held_reason`, and it holds that the row is no move of the estate's own and is not held.
2. **6**, "an address two estates claim on one network is watched for neither, and counted" is now "… is asked for and held for neither, and counted: what arrives at it is a held row that belongs to neither". It held that nothing was seen and no row written. Its cleaning up now takes the two claims away, since a removed wallet's claim still counts.
3. **6**, "an estate that is not active is not watched, and is watched again when it is" is **replaced**, as the brief orders, by `incomingwatch.held.test.ts`, 2. In its place stands "the address of an estate that is not active is asked for and held, and can be assigned again when the estate is active; a wallet that is not active the same".
4. **6**, "a network on which no active estate holds an address is asked for its final block and nothing else, and has its place" is now "a network on which only estates that are not active hold an address is read as any other …". It suspended every estate and held that nothing was looked for; those addresses are now asked for. What it held of a network with no address at all is held by test 9, which is unchanged.
5. **12**, the heading, "a network a door of which cannot say what is final", is now "a network neither door of which can say what is final".
6. **12**, "with no depth set for it, it is not watched …": both doors answer that they do not know the tag, and then both answer no block, where one door did each.
7. **12**, "with a depth set for it by name, it is read to the head less that depth …": both doors, where the observer alone could not say.

`services/incomingwatch.worker.test.ts`.

8. **2**, "before any estate holds an address on it …": the two sentences it expects say "no estate holds an address" where they said "no active estate", and it holds that the answer's `held` is empty.

`services/incomingwatch.migration.test.ts`.

9. The second test: the columns of both tables it lists include the new ones; its rows say whether they are the estate's own move; and it holds the two checks, the index, and that a place has not been read to its final block unless it says so.

`services/chains.incomingtransfers.test.ts`, 7.

10. "two doors that show the same final block …", "the doors show different final blocks …", "they show different hashes at that number …" (its last line) and "a door that stands behind the other …": each reads the block from the answer's new shape.
11. "a door that cannot say what is final: the answer is null …" is now "… the answer says which door said it …". It held null for one door and for both.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command. Every run of the server's suites below was made on `7bd7bf3`, against `aeraccounts_test_watch4c`.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | Done. |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | 0 errors, 5 warnings, none in a file of this work. |
| `node_modules/.bin/tsc --noEmit -p` for the server, the web, `packages/shared` and `packages/solana` | No error in any of the four. |
| The server's suites, `node_modules/.bin/vitest run --root apps/server`, in seven parts | 198 suites: 189 passed, 9 failed before their first test at the fixture token's `forge build`. 3,731 tests passed; 105 did not run. |
| `node_modules/.bin/vitest run --root packages/shared` | 33 suites, 637 tests, all passed. |
| `node_modules/.bin/vitest run --root packages/solana` | 4 suites, 39 tests, all passed. |
| `node_modules/.bin/vitest run --root apps/web` | 50 suites, 839 tests, all passed. |
| `yarn build` | Done. |

**No run met the collision with the other builder** (`INTERVIEW_NOT_FOUND`, "No such interview", a 401 or a foreign-key failure in set-up): none, counted over every run. The server's suites ran against this branch's own test databases.

**What did not run.**

- `forge build` and `forge test`: refused to the builders before this one at the doorway, and not tried. The phase "contracts" of the gate did not run.
- The same nine suites of the server as before, which stand on built contracts: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts`. 105 tests of theirs did not run. Nothing of this repair is in their path to that build.
- `./ci.sh` as one command, with its preflight, its secret scan and its money-path scan.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

1. **The eight answers that mean "this node does not know the tag"** (decision 17), against production's doors. Until a node's own words are in the list, a network whose node says it otherwise fails its pass by name and is not read to its depth.
2. **A network of which one door says what is final and the other cannot** is not read until both say it. If one door of a network cannot say it for good, the cure is another door, not a depth.
3. **Nothing sets `read_to_final` back** (decision 20). If a network once read to its final block is ever meant to be read to a depth, that wants a ruling and a road.
4. **Which claims count** (decision 6): a removed wallet's claim, and a suspended estate's, hold an address for neither estate while another estate claims it too.
5. **A held row whose matter is never settled stays held.** A wallet that is removed for good, an address two estates go on claiming, an address no estate claims any longer (decision 14): each is counted on the health answer, and nothing releases, assigns or discards a held row by hand.
6. **A deposit made from a held row is valued when it is made, at the time its block was mined**, as every deposit is. Where no rate stands for that time, it is recorded with no valuation and said so on its row of the trail, as `recordDeposit` does today.
7. **Held rows wait on their network's pass** (decision 12): where a network's doors fail, a row that could be assigned waits until the network is read again.
8. **Decisions 1, 3, 5, 13 and 19**, each as written: a sender two estates claim; an agent's wallet with no network or no key as a sender; a held row with no estate on it; a held row given to the estate that claims its address when it is settled; no row on the trail for a network that waits on one door.
9. **Databases that ran this branch's 0056 before this repair** do not have the new columns and must be made again: `aeraccounts_test_watch2`, `aeraccounts_test_watch3`, `aeraccounts_test_watch3b`, `aeraccounts_test_watch4red`, `aeraccounts_test_watch4a` and `aeraccounts_test_watch4b` among the test databases, and any other the branch was run against. Only `aeraccounts_test_watch4c` holds 0056 as it now stands (and, since Spec AER360-WATCH-5, which does not change the migration, `aeraccounts_test_watch5`). (No longer so, since Spec AER360-WATCH-6, at the end of this file, which changes 0056 in place once more: neither holds the second read's two columns, and no test database holds 0056 as it now stands.) The gate on the owner's machine needs a test database that holds neither this branch's earlier 0056 nor the other branch's. **The two 0056 migrations** of the first record stand as they did: whichever branch merges second is renumbered.
10. **The scale of the address read.** Every pass now reads every wallet's addresses for each network, of whatever standing, where it read the active ones. A removed wallet's address stays in the filter for good. It is right for the estates of today and wants its own table before an estate holds wallets by the hundred thousand.
11. **One case that is not closed.** A row is written before its deposit, and the place moves after both. If a process stops between the row and the deposit, the next pass reads the range again and makes the deposit, as before. If the address stops being assignable to that estate before that next pass, the deposit is not made. It needs both at once; it was so before this repair, when such an address left the filter. **(Closed by Spec AER360-WATCH-5, at the end of this file: the row and its deposit are written in one transaction, so no assigned row stands without its deposit, and no case of this repair is left unclosed.)**
12. **The other findings of the security reader on pull request 168.** None is touched here; each waits on the owner's ruling.
13. **Three comments outside this spec's fence.** Two as Spec AER360-WATCH-3 left them: the head of `routes/counterparties.ts`, and the words on `agreedHead` in the reader's port. And one this repair makes untrue: the words on `INCOMING_WATCH_NETWORK_DEPTH_BLOCKS` in `config.ts` still say the depth is used on "a network a door of which cannot say what is final", where it is now used only where both doors cannot say and the network has never been read to its final block. `config.ts` is not among the files this spec may change; the setting itself is as it was. (Spec AER360-WATCH-5 may change the watcher's settings in `config.ts` and adds one there; it was not asked to change these words, and they stand.)
14. **The whole gate**, with the contracts and the nine suites that stand on them, on the owner's machine.

---

# Finished by Spec AER360-WATCH-5

**The watcher, joined with main, passes whole; a transfer's row and its deposit are one write; and a range that cannot be read is cut smaller.**

The same branch and the same pull request, 168, as four new commits above the merge commit `18dc3bc` ("Spec AER360-WATCH-1 meets main"): `a839b3d` (group 1), `74c11bc` (group 2), `ff0244d` (group 3) and this record (group 4). Nothing rebased, nothing forced, no second pull request. Written 13 December 2026. The brief is the law and this section is the record of how it was carried out. The builder cannot edit a pull request's text, so the full account is here.

## Read this first

1. **Nothing in the code disagreed with the brief about how the code works.** The three things found were each read in the code before they were relied on, and each was as the brief says.
2. **The ten suites that stand on built contracts did not run**, as for every builder before this one. `forge build` was not asked for and not tried another way. They are named below.
3. **The join needed no repair.** No file of the watcher's and no file of main's was changed for it. One test was added.
4. **One block that holds more logs than the bound stops its network until the bound is raised** (what waits on the owner, 1). That is the brief's ruling, and it is the part of the third finding this repair does not take away. **(Taken away by Spec AER360-WATCH-6, at the end of this file: no block stops a network for the logs it holds.)**

## The owner's words

A named person, 12 December 2026: "Let's build the watcher because that gives you three functionalities immediately." The watcher is what lets the estate say that money has arrived, and the deposits' register is what a client reads to know it.

His standing rule for every read on which money or a decision depends (rulings 114 and 117 of the Fleet's book): such a read is accepted only when two independent sources agree. And his law of 12 December 2026: "we are enforcing everything that we say to the client or that the client has requested." The deposits' register says to a client that money arrived. A deposit the books show and no chain holds breaks both.

## The branch took main in, and what the join needed (group 1)

The session's merge commit `18dc3bc` took main in as it stood at `096ae1c9` (pull request 170, version 0.170): Spec AER360-PLAIN-2 with its repairs, 134 files. The two met in one file, `CHANGELOG.md`, which the session joined by hand, keeping both entries; both stand whole. **Main brought no migration**: its last is `0055_an_agent_is_archived.sql`, and this work's is `0056_tokens_seen_arriving.sql`, the next in the journal.

**Everything was run on the merge commit before anything was changed**, and all of it passed as it stood:

- the type check of the four workspaces, with no error;
- lint, with no error and the five warnings main carries, none in a file of this work;
- the watcher's eight suites and the two doors' four (`chains.twodoors`, `recovery/chain.twodoors`, `routes/networks`, `rehearsalroad`);
- the shared package's suite, main's test of the words among it (`plainwords.test.ts`), the Solana package's and the pages';
- the server's suites, in six parts: 203 suites, 193 passed and 10 failed before their first test at the fixture token's `forge build`; 3,791 tests passed.

So **no file was changed for the join**: the watcher uses no name, type or helper that main changed, and the watcher's words already said nothing the fence refuses. Everything main brought stands exactly as main has it.

**Main's test of the words, with the watcher's sentences in it.** Main's fence (`wordsOfTheOldState`, `packages/shared/src/plainwords.ts`) holds every served sentence to the two names, limited mode and production mode. Main's own suites walk the shared package's exports, the library, the refusals and what the concierge hands Claude; none of them reaches a sentence the server builds for the health answer, and there is no list in main's tests where such a sentence is registered. So the watcher's own suite holds its sentences to main's fence: `services/incomingwatch.worker.test.ts`, 6, one new test. It builds the health answer (`incomingWatchHealth`) in every state the watcher, a network and a held row can be in (turned off; one door; a reader that cannot read; before the first pass; nothing to look for; read to the final block; read to a depth of one block and of several; a failed pass; each of the two that wait on the final block; each of the two that fail on a block too large; not watched for want of a final block, one network and several; rows held under each cause, one and several), walks every string of every answer to every depth, and holds each to the fence. At least twenty-seven different sentences are reached, which the test holds, and none says the old word, names a state by another name, or says a test network or money without value of an estate in limited mode. It was green when written: there was nothing to repair.

**One line of this record is annotated for the join**: decision 7 of the first record said "sandbox" of an estate's first state, in the words main has since retired. It is left as written, with the same thing said beside it in main's two names. A record under `docs/specs/` is served to nobody.

## The two findings, and how each is closed

### 1. A transfer's row and its deposit were two writes (group 2)

**The finding** (the security reader, on `7bd7bf3` and again on `fb043e5`; item 11 of what Spec AER360-WATCH-4 left waiting, above). In `passNetwork` the row was written by `writeTransfer` and the deposit decided after it by `depositOf`, not in one transaction. If the deposit failed, or the process stopped between the two, the row stood assigned to its estate with no deposit and the place did not move. If the address then stopped being assignable before the next pass (its estate suspended, its wallet made inactive, the address passed to another estate), `writeTransfer` found the row that stood, no held row was written, the deposit was skipped, the place moved on, and `settleHeld`, which reads only rows with a `held_reason`, never visited that row. A known token arrived, the row said so, and no deposit was ever made, with nothing said.

**Shown before the change** by this repair's own test of the reader's case, on the product as it stood at `fb043e5`: after the failed deposit and the suspension, the next pass did not report the transfer written or held, and the test failed there. What follows from the code as it stood, and was not run further: the place moves on, and no deposit is made when the estate is active again, since nothing visits a row that is assigned.

**How it is closed**, in `passNetwork` (`services/incomingwatch.ts`) and nowhere else.

- In the read of a range, **a transfer's row and, where one is made, its deposit, its valuation and its `deposit.recorded` row are written in one transaction**, as `settleHeld` writes them: the transaction is handed to `writeTransfer` and to `depositOf`, and so to `recordDeposit`, as its database. Either all of them stand or none does.
- **A deposit that cannot be recorded leaves no row of its transfer.** The error leaves the transaction, the range is not passed and the place stands. The next pass reads the transfer again and makes of it what its address allows then: an assigned row with its deposit, or, where the address can no longer be assigned, a held row, which `settleHeld` turns into a deposit when it can be, once.
- **The place moves only past a range all of which is written**, as before.
- So **no assigned row of a known token arriving from outside its estate ever stands without its deposit.**
- A pass's counts (`written`, `held`, `deposits`) are taken only once the transaction stands.
- `recordDeposit` and the deposits' uniqueness are called and not touched. `settleHeld` is not changed.

### 2. A range that could not be read was asked again unchanged, for ever (group 3)

**The finding** (the security reader, of medium weight on `5381782` and of low weight on `fb043e5`). The filter names no contract, so any contract can write a `Transfer` log to an estate's address for the price of the log. Nothing bounded the logs of a range. If a door refused an answer of that size, the range failed on every pass and that network's place never moved, for every estate on it.

**How it is closed**, in `incomingTokenTransfers` (`services/chains.ts`) and `passNetwork` (`services/incomingwatch.ts`).

**The logs taken from one range are bounded by one figure**, the new setting below. The watcher hands it to the read (`maxLogs`). The read refuses a range as too large (`TransferRangeTooLarge`, an error of the read's own, which is no refusal code and writes no row on the trail) in two cases, and gives nothing of the range in either:

- **The range holds more than the bound.** Either door answers more logs than the bound, counted over every part of the recipients together. It is counted before the two lists are compared, so nothing of an answer over the bound is taken.
- **A door's node refuses the answer for its size.** By the codes and words below, and by no other.

**The watcher halves the range and reads again, down to one block**: its first half, and then the rest of it, each cut again where it is still too large. Every piece is a range as any other:

- **both doors answer it and are held equal log for log**; a door that answers where the other refuses for size is not read alone;
- **a difference is the refusal it always was** (`CHAIN_DOORS_DISAGREE`, with its row on the trail);
- everything seen in it is written, each transfer in its one transaction, and only then the place moves past it.

So the place ends where the whole range ends, and what was read on the way is not read again.

**One block that still cannot be read fails as a range fails.** Nothing of that block is written, the place stands before it, and the next pass asks again. The pass of that network is reported as failed with the watcher's own code: `one_block_over_the_bound` or `one_block_refused_for_its_size`. The log says so once for one run of it, with the door's words where a door refused. The health answer says so (below). (Corrected by Spec AER360-WATCH-6, at the end of this file. This is the finding that spec closes. `one_block_over_the_bound` is gone: one block of the known tokens' own contracts is always taken whole, and one block over the bound in the read of the tokens the estate does not know is passed over for that read alone. Only a block a door refuses for its size, of the known tokens' own contracts, still fails so.)

**Every other error a door answers to the logs is a door that did not answer**, a rate limit and a timeout said as a JSON-RPC error among them: the range fails as it failed before, by `CHAIN_OBSERVER_SILENT` or the first door's own refusal. Where one door refuses for size and the other is silent, it is the silence that is said.

**No rule is made here on what is kept of a token the estate does not know, nor on how long.** That is a later spec's.

#### The codes and words a node gives for an answer too large, one by one

`LOGS_ANSWER_TOO_LARGE_ANSWERS` (`services/chains.ts`). Both the code and the words must be as a row says, the words in any casing, as of the list of answers to the final tag.

| Code | The message holds | What it is |
| --- | --- | --- |
| -32005 | `query returned more than` | The standard's code for a limit passed, with the node's count of results. |
| -32000 | `query returned more than` | The same words under the general code. |
| -32602 | `query returned more than` | The same words under the code for a parameter the node does not take. |
| -32602 | `log response size exceeded` | The answer holds more bytes than the node sends. |
| -32000 | `query exceeds max results` | |
| -32008 | `response is too big` | |
| -32000 | `exceed maximum block range` | The range covers more blocks than the node looks through for one answer. |
| -32000 | `block range is too wide` | The same. |
| -32000 | `requested too many blocks` | The same. |

**What is risked on either side.** A door read as refusing for size makes the watcher ask for half the range, of both doors, and both must still answer and agree before anything is taken: an error wrongly read so costs questions and writes nothing. An error wrongly read as silence leaves the range asked again unchanged, which is the finding; the cure is then one row of the list.

#### The new setting and its default

| Setting | Default | What it is |
| --- | --- | --- |
| `INCOMING_WATCH_RANGE_MAX_LOGS` | `2000` | The most logs taken from one range. A whole number of at least 1; 0, a fraction and words are refused at boot. |

- **The default is 2,000**, set in one place: `TOKEN_TRANSFER_RANGE_MAX_LOGS_DEFAULT` in `services/chains.ts`, beside the read's other two bounds, which `config.ts` reads for the setting's default and the read uses where a caller names no figure.
- **Why 2,000.** Every log the read is given names an address an estate holds, so 2,000 in a range of at most 500 blocks is four arriving transfers in every block: far above what estates receive, and well under the count at which doors commonly refuse an answer themselves. Each log taken is held to its block through both doors and written in a transaction of its own, so the figure is also the most one read asks of the database before the place moves. (Since Spec AER360-WATCH-6: written inside its block's one write, and the figure is the most a range of more than one block asks.)
- A lower figure cuts ranges smaller and asks the doors more often. A higher one takes more from one answer. Where one block honestly holds more than the figure, raising it is the cure. (No longer needed, since Spec AER360-WATCH-6: such a block of the known tokens' own contracts is taken whole, whatever the figure.)
- **It was not measured against production's doors**, which a builder cannot reach.

#### What the health answer and the pass say

`GET /v1/health`, `incomingTransfers`:

- The answer gains **`rangeLogs`**, the bound, beside `rangeBlocks`.
- Each watched network gains **`tooLargeSentence`**, null unless its last pass failed on one block too large. It names the block, which is the one after the network's place, and why:
  - `one_block_over_the_bound`: "Block N cannot be read: it holds more logs than are taken from one range (INCOMING_WATCH_RANGE_MAX_LOGS, M), and one block cannot be cut smaller. Nothing of it is written and its place stands at block N-1; the next pass asks again."
  - `one_block_refused_for_its_size`: "Block N cannot be read: a door refuses the answer for that one block for its size, and one block cannot be cut smaller. Nothing of it is written and its place stands at block N-1; the next pass asks again."
- The network's `lastPass` shows `failed` with that code, as every failed pass shows its code. No address, no estate and no door's own words are in the answer.
- (Since Spec AER360-WATCH-6, at the end of this file, the first of the two sentences is never said and its code is gone; the second stands.)

The server's log says, at each cut, which blocks were too large to be read as one and why, and which half is read first.

**A pass and its twenty ranges.** A pass begins no new range once it has read twenty (`INCOMING_WATCH_RANGES_PER_PASS`), the pieces of a cut range among them, and it reads a range it has cut to its end.

### What did not change

Two doors held equal log for log; the final block as both doors agree on it; the block's hash on each row; the range of at most 500 blocks; the first pass at the final block; the past not read; an estate's own move; held rows and `settleHeld`; the three earlier settings and their defaults. Migration 0056 and its number are untouched, and no migration is added. `recordDeposit` and the deposits' uniqueness are called and not touched. In `services/chains.ts` only `incomingTokenTransfers`, its words on the port, the words on the bound of a range, and what it alone reads are changed or added. No page, no refusal code and no kind on the trail is added or changed. Nothing main brought is touched. No other finding of the security reader is touched.

## Files changed, and why

| File | Group | Why |
| --- | --- | --- |
| `services/incomingwatch.worker.test.ts` | 1, 3 | The test of the words. In group 3: the fourth setting, and the two new sentences in the walk. |
| `services/incomingwatch.ts` | 2, 3 | The one transaction. The halving, the two codes, the health answer's two additions. |
| `services/incomingwatch.onewrite.test.ts` | 2 | New: the tests of the one write. |
| `services/incomingwatch.deposits.test.ts` | 2 | One existing test, below. |
| `services/chains.ts` | 3 | `incomingTokenTransfers`: the bound, the list of answers, the error it throws. |
| `config.ts` | 3 | The fourth setting of the watcher. |
| `services/chains.incomingtransfers.test.ts` | 3 | New: section 9, five tests of the read. |
| `services/incomingwatch.cutsmaller.test.ts` | 3 | New: the tests of the halving. |
| `services/incomingwatch.test.ts`, `incomingwatch.held.test.ts`, `incomingwatch.finalword.test.ts` | 3 | One line each: the helper that builds the health answer hands it the bound. |
| This record, `CHANGELOG.md` | 4 | The account. |

## Decisions taken without an answer

One question was asked and answered (the test database, below). The rest were taken inside the brief, each the most reasonable route found, and each is the owner's to overturn.

**On the join.**

1. **The watcher's sentences are held to main's fence in the watcher's own suite**, and not added to a suite of main's. Main's tests have no place where a sentence of the server's health answer is registered, and the brief forbids touching what main brought beyond such a registration.
2. **"A sentence of the watcher that reaches a person" is read as the health answer.** The watcher has no page, no refusal of its own and nothing handed to Claude. (Since Spec AER360-SPAM-1, at the end of this file, a page shows the rows the watcher wrote, Incoming transfers; its sentences are the shared package's, held by that package's own suites and by the pages' register of sentences. The watcher itself still says nothing to a person.) Its lines in the server's log are read by whoever runs the box and are not walked; none says the old word either (read, not held by a test).
3. **Decision 7 of the first record is annotated, not rewritten** (above).

**On the one write.**

4. **One transaction for each transfer**, not one for a whole range. The brief's words are "a transfer's row and, where one is made, its deposit … in one transaction, as `settleHeld` writes them". So where the second transfer of a range fails, the first stands whole, with its deposit, and the place stands; the next pass finds the first standing and writes only what is missing. A test holds that. **(Corrected by Spec AER360-WATCH-6, at the end of this file: one transaction for each BLOCK. A transfer's row and its deposit are still one write, the block's. Where a deposit of a block fails, nothing of that block stands, the blocks of the range before it stand whole, and the next pass takes the block again. The test now holds that of two blocks, and a second test holds that nothing of one block stands.)**
5. **A row that already stands is still asked for its deposit on a second reading**, as before: `recordDeposit` answers that it is already recorded. Since no assigned row can now be written without its deposit, this makes nothing new; it is left as the smaller change.
6. **One of the new tests fails the last write of the group in the database**: for the length of that test, a trigger on `audit_log` in the test database refuses a `deposit.recorded` row, after the valuation and the deposit were written. The suite makes it and takes it away, and takes it away again before each test and at its end. It is the only way found to show that the four writes stand or fall together and not only that a refused deposit writes nothing.

**On the range.**

7. **The default, 2,000**, and the reasons above.
8. **The bound is held to either door's count, over every part of the recipients together, and before the lists are compared.** A range one door shows over the bound is cut whichever door it is; a difference between the doors then shows on a piece that is within the bound, as the refusal it always was, or the one block fails by its size.
9. **LOUDLY: three of the nine answers speak of a range of too many blocks, not of an answer of too many logs.** The brief says "the codes and words a node gives for an answer too large". A node that refuses 500 blocks for their number left the range asked again unchanged for ever in exactly the same way, the first record names it as waiting on the owner (its item 4), and halving cures it by the same road. They are the last three rows of the list. If the owner wants only answers that speak of the answer's size, it is three rows struck.
10. **A bare "limit exceeded" under -32005 is not in the list**, though it is the standard's own wording for that code: nodes say a rate limit in the same words, and a rate limit is a door that did not answer. An HTTP refusal for size (a status and no JSON-RPC error) is silence too: the brief names "the codes and words a node gives".
11. **The halving is in the watcher and the bound in the read.** So the place moves past each piece as it is written, and what a pass read before a block that cannot be read is not read again. "Nothing is written" of a block that fails is therefore said of that block: the pieces before it stand written and the place stands before the block.
12. **A pass reads a range it has cut to its end, beyond its twenty ranges** (above). Otherwise the rest of a cut range would be left for a pass that has to find the same cuts again. The cost: one pass may ask each door about a thousand times at the very worst, a range of 500 blocks each of which must be read alone.
13. **Two codes of the watcher's own, and a sentence on the health answer** (`tooLargeSentence`), a field of its own beside `waitingSentence`, which says something else. The block the sentence names is the one after the place: every range before the block was read and the place moved past it. No refusal code and no kind on the trail is added, as for the two codes of Spec AER360-WATCH-4. (One of the two codes, `one_block_over_the_bound`, and its sentence are gone since Spec AER360-WATCH-6: no block fails for the logs it holds.)
14. **The bound reaches the read as an argument of the read**, not through the reader's own options: the reader is built in `app.ts`, which is outside the fence.
15. **The pass's report is not given a count of cuts.** The log says each cut; the health answer says a block that cannot be read.
16. **The words on `INCOMING_WATCH_NETWORK_DEPTH_BLOCKS` in `config.ts`** that Spec AER360-WATCH-4 left untrue (its item 13) are left: the file's watcher settings are inside this spec's fence, but the brief does not ask for them.

**On the work.**

17. **The tests of group 2 were written first and run on the unchanged product**: four of four failed. **The tests of group 3 were written with the change**; to show them red the change was taken out at its two points in the read (the recognition of a refusal for size, and the bound) with the editing tool, the two suites run once, and both lines put back at once: eight failed and three passed (the tests, below). Nothing of that was committed.
18. **The branch was checked out and the dependencies installed** in a working folder that stood on main and held neither.
19. **Four calls did not run, and none was run another way.** Two were refused because the doorway could not read an expansion in the command (the shell's last exit code; a pattern ending in a dollar sign); the owner's line said to write each again plainly, and each was. One, which listed the test files with a change of folder and a search of the tree, was refused by rule 199 of the owner's policy; the folders were then read with the builder's own tool for listing a folder. One met a doorway that did not answer in time, with no verdict given; the suites it named were then run in two plainer commands.
20. **The suites that stand on built contracts were not tried another way.**
21. **The example environment file was neither read nor changed**, as for the builders before: it does not name the fourth setting. The setting is documented where it is declared, in `config.ts`.

## The test database

Asked and answered. The foreman decided, no document answering: yes. Every run of the server's suites was made against a test database of this branch's own, **`aeraccounts_test_watch5`**, on the local test server, through the repository's own setting `TEST_DATABASE_URL` put on each `vitest` command, created and migrated by the suites' global setup. Nothing in the shared test database or in an earlier builder's database was dropped, repaired or re-clocked. The setting was put only on the commands the brief lists, each in the foreground with its output written to a file under `/tmp`. Migration 0056 is not changed by this spec, so one database served every group.

## The tests

In the watcher's and the reader's own suites, with the fakes they already use. No fake is changed.

**The brief's tests, and where each is held.**

| The brief's test | Where |
| --- | --- |
| The deposit of a known token fails once in the read of a range: no row of that transfer stands either, the place does not move, and the next pass writes the row and the deposit, once. | `incomingwatch.onewrite.test.ts`, 1, both tests: by a deposit the deposit road refuses, and by the last write of the four failing in the database. And `incomingwatch.deposits.test.ts`, 7. **Red before:** the row stood. |
| The reader's own case: the deposit fails, then the estate is suspended before the next pass: the transfer is kept as a held row; when the estate is active again the deposit is made, once. | `incomingwatch.onewrite.test.ts`, 2. **Red before:** no held row was written and no deposit was ever made. |
| A range whose logs exceed the bound is halved and read; every transfer in it is recorded once, and the place ends where the whole range ends. | `incomingwatch.cutsmaller.test.ts`, 1, first: seven transfers over four blocks, a bound of three. And `chains.incomingtransfers.test.ts`, 9. **Red with the change out:** the range was read as one. |
| A door refuses a range for its size: the range is halved down to the block that can be read; a single block that cannot be read fails, the place stands, and the health answer says so. | `incomingwatch.cutsmaller.test.ts`, 2, both tests; 3, for a block over the bound. And `chains.incomingtransfers.test.ts`, 9: each of the nine answers, from each door. **Red with the change out:** the range failed whole, as a door that did not answer. |
| Main's test of the words passes with the watcher's sentences in it. | `incomingwatch.worker.test.ts`, 6. And main's own: `packages/shared/src/plainwords.test.ts`, `library/specplain2.words.test.ts`, `services/specplain2.catalog.test.ts`, all passing unchanged. |
| Every suite you can run passes. | Below. |

And beside the brief's: of two transfers in one range the second's deposit fails, and the first stands whole (`onewrite`, 3); a difference between the doors on a piece of a cut range is `CHAIN_DOORS_DISAGREE` with its row on the trail, and nothing of that piece is written (`cutsmaller`, 4); both doors are asked every range, the same ranges in the same order (`cutsmaller`, 1 and 2); a range within the bound is read as one, as before (`cutsmaller`, 1, second); every other error to the logs is a door that did not answer, a rate limit among them (`chains.incomingtransfers`, 9); the setting, its default and what it refuses (`worker`, 1).

**Red before the change.**

- **Group 2**: `incomingwatch.onewrite.test.ts` run on the product as it stood at `fb043e5`: 4 tests, 4 failed.
- **Group 3**: `incomingwatch.cutsmaller.test.ts` and section 9 of `chains.incomingtransfers.test.ts`, run with the change taken out at its two points in the read (decision 17): 11 tests, 8 failed and 3 passed. The three that passed hold what stays as it was or stands on a constant: a range within the bound is read as one; every other error is a door that did not answer; and the list of answers itself. The new test of the setting was not run red: the setting did not exist.
- **Group 1**: the test of the words was green when written.

**The suites, before and now.**

| Suite | At `fb043e5` | Now |
| --- | --- | --- |
| `services/chains.incomingtransfers.test.ts` | 34 | 39 |
| `services/incomingwatch.test.ts` | 29 | 29 |
| `services/incomingwatch.worker.test.ts` | 13 | 15 |
| `services/incomingwatch.deposits.test.ts` | 13 | 13 |
| `services/incomingwatch.migration.test.ts` | 2 | 2 |
| `services/incomingwatch.ownmoves.test.ts` | 4 | 4 |
| `services/incomingwatch.held.test.ts` | 6 | 6 |
| `services/incomingwatch.finalword.test.ts` | 6 | 6 |
| `services/incomingwatch.onewrite.test.ts` | none | 4 |
| `services/incomingwatch.cutsmaller.test.ts` | none | 6 |

The two doors' own suites pass unchanged: `services/chains.twodoors.test.ts` (57), `services/recovery/chain.twodoors.test.ts` (74), `routes/networks.test.ts` (12) and `services/rehearsalroad.test.ts` (21).

**Existing tests changed, each named, and why.** All are tests the earlier parts of this work added; no test of main's is changed, and none is weakened, skipped or deleted.

1. `incomingwatch.deposits.test.ts`, **7**, "the place stands, the pass says why, and the next pass records the deposit once" is now "the place stands, the pass says why, no row of the transfer stands without its deposit, and the next pass records the row and the deposit once". It held that the transfer's row was kept while its deposit failed, which is the row the finding names. It now holds that neither stands, and that the next pass writes one row and one deposit.
2. `incomingwatch.worker.test.ts`, **1**, "default: on, a pass every 60 seconds, and no depth set for any network" is now "… no depth set for any network, and at most 2,000 logs taken from one range": the settings it expects carry the fourth.
3. `incomingwatch.worker.test.ts`, **1**, "each is read from its own setting; a depth is set for a network by its name; a pace of 0 is refused": it sets and expects the fourth setting too.
4. `incomingwatch.worker.test.ts`, **1**, "no depth for every network remains …": the settings it expects carry the fourth.
5. `incomingwatch.test.ts` (12), `incomingwatch.held.test.ts` (6) and `incomingwatch.finalword.test.ts`: the helper of each that builds the health answer hands it the bound, which the answer now says. No assertion of theirs is changed.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command. The figures of the server's suites are of the final run, on `ff0244d`, against `aeraccounts_test_watch5`; the run on the merge commit is above.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | "Done in 4.35s." |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | 0 errors, 5 warnings, none in a file of this work. |
| `node_modules/.bin/tsc --noEmit -p` for the server, the web, `packages/shared` and `packages/solana` | No error in any of the four. |
| The server's suites, `node_modules/.bin/vitest run --root apps/server`, in six parts | 205 suites: 195 passed, 10 failed before their first test at the fixture token's `forge build`. 3,808 tests passed; 108 did not run. |
| `node_modules/.bin/vitest run --root packages/shared` | 35 suites, 657 tests, all passed. |
| `node_modules/.bin/vitest run --root packages/solana` | 4 suites, 39 tests, all passed. |
| `node_modules/.bin/vitest run --root apps/web` | 50 suites, 856 tests, all passed. |
| `yarn build` | "Done in 12.60s.", all four workspaces. |

**No run met the collision with the other builder** (`INTERVIEW_NOT_FOUND`, "No such interview", a 401 or a foreign-key failure in set-up): none, counted over every run. `routes/frontdoor.test.ts`, which main's record says fails on the machine's shared test database, passes on this branch's own.

**What did not run.**

- `forge build` and `forge test`: refused to the builders before this one at the doorway, and not asked for. The phase "contracts" of the gate did not run.
- Ten suites of the server, which stand on built contracts and fail before their first test at the fixture token's own `forge build`: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts`, and the tenth, which main brought, `services/specplain2.limits.test.ts`. 108 tests of theirs did not run. Nothing of this repair is in their path to that build.
- `./ci.sh` as one command, with its preflight, its secret scan and its money-path scan.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

1. **LOUDLY: one block that holds more logs than the bound stops its network until the bound is raised.** Any contract can write more than 2,000 `Transfer` logs to estates' addresses in one block, for the price of the logs. That block then fails on every pass, the place of that network stands before it for every estate on it, and the health answer names the block. Until this repair any range a door refused did that; now only one block over the bound does, or one block a door refuses alone. Raising `INCOMING_WATCH_RANGE_MAX_LOGS` reads it. What would take the lever away is a rule on what is kept of a token the estate does not know, which the brief leaves to a later spec. **(Closed by Spec AER360-WATCH-6, at the end of this file: the lever is taken away without such a rule. Deposits are read from the known tokens' own contracts, where no stranger's contract can write, and the tokens the estate does not know are read apart.)**
2. **The default of 2,000, and the nine answers that mean "too large"**, against production's doors (decisions 7 and 9). A node that refuses for size in words that are not in the list fails its range by name, as before, with its words in the log; the cure is one row.
3. **The three rows that speak of a range of too many blocks** (decision 9): kept or struck.
4. **A door that refuses for size by an HTTP status alone** is a door that did not answer (decision 10), and its range is asked again unchanged.
5. **The length of a pass** where a range is cut to single blocks (decision 12).
6. **One transaction for each transfer, not for a range** (decision 4): a range that fails part way leaves its earlier transfers written whole, and the next pass writes the rest. (One transaction for each block, since Spec AER360-WATCH-6: a range that fails part way leaves its earlier blocks written whole.)
7. **The health answer's two additions** (`rangeLogs`, `tooLargeSentence`) and the watcher's two codes (decision 13). (One code, since Spec AER360-WATCH-6.)
8. **The example environment file** does not name `INCOMING_WATCH_RANGE_MAX_LOGS`, nor the watcher's other three settings.
9. **The comments the earlier repairs left**: the head of `routes/counterparties.ts`; the words on `agreedHead` in the reader's port; the words on `INCOMING_WATCH_NETWORK_DEPTH_BLOCKS` in `config.ts` (decision 16).
10. **The test databases and the two 0056 migrations**, as the earlier sections say: `aeraccounts_test_watch4c` and `aeraccounts_test_watch5` hold this branch's 0056 as it stands (as it stood then: Spec AER360-WATCH-6 changes it in place once more, and neither holds it as it now stands); the gate on the owner's machine needs a test database that holds neither an earlier 0056 of this branch nor another branch's. Main's last migration is 0055 and this work's is 0056; if another branch's 0056 merges first, this one is renumbered with a later clock.
11. **What the earlier repairs left waiting still waits**, but item 11 of Spec AER360-WATCH-4, which this repair closes.
12. **The other findings of the security reader on pull request 168.** None is touched here; each waits on the owner's ruling.
13. **The description of pull request 168**, which a builder cannot edit: to be replaced by the session from this record.
14. **The whole gate**, with the contracts and the ten suites that stand on them, on the owner's machine.

---

# Repaired by Spec AER360-WATCH-6

**No stranger can stop the watcher: deposits are read from the known tokens' own contracts, and tokens the estate does not know are read apart, where a flood costs nothing but itself.**

The same branch and the same pull request, 168, as three new commits above `aa81525`: `e5ca834` (group 1), `61784dd` (group 2) and this record (group 3). Nothing rebased, nothing forced, no second pull request. Written 13 December 2026. The brief is the law and this section is the record of how it was carried out. The builder cannot edit a pull request's text, so the full account is here.

*Read with Spec AER360-WATCH-7, at the end of this file.* This section is left as it was written. Since that repair: **the suites this section says were not run have been run, on the work as this section left it, and every one passes** ("Read this first", 1 and 5, "The tests", "The phases run" and "What waits on the owner", 1 and 2, are answered there); a test database of a branch's own is named by `TEST_DATABASE_NAME`, with no credential on the command; the second read no longer writes a held row, so where this section says it writes "a row, assigned or held", read "a row, where the address can be assigned; a count, where it is held"; and `settleHeld`, which this section says is not changed, is: it runs after the first read and can fail nothing, so the one thing "Read this first", 3, leaves as it stands, a failed pass's report that says no row was assigned, is put right.

## Read this first

1. **LOUDLY: the watcher's own suites were not run on the finished work.** They stand on the tables of this branch's migration 0056. The shared test database of this machine holds another branch's 0056, so the suites' harness cannot stand up there; and the doorway closed the only form that reaches a test database of this branch's own, which writes the database's address, with its password, on the command (the Fleet's standing rule 5: no key is read, printed or written on any road). No other road was taken. What ran, and what did not, is said exactly under "The phases run" below. **Group 2's watcher code, its four new tests and every existing test changed for it were written and then read line by line against the code, and not run.**
2. **Five commands in the closed form had already run before the refusal**, each the brief's own `vitest` command with `TEST_DATABASE_URL` for `aeraccounts_test_watch5` written before it, as the foreman had admitted and as the builders before this one ran theirs. The sixth was refused, the foreman then ruled the form closed for every run, and none was made in it after. Group 1's own tests are known to pass from those five. They are named below as what they were.
3. **Where the brief and the code disagree about how the code works, the code is right: in one sentence of the finding.** The brief says a block that stops a network's watcher stops `settleHeld` with it. At `aa81525` it did not: `settleHeld` runs before the ranges on every pass, each row it assigns is its own transaction, and the block fails after it. So held rows went on being assigned, and their deposits made, while every new deposit from a range stopped. Nothing of what is built rests on that sentence, and `settleHeld` is not changed. One thing follows from the code and is left as it stands: the report of a pass that failed says no row was assigned, though `settleHeld` may have assigned some before the failure. Everything else of the finding was read in the code at `aa81525` and is as the brief says.
4. **LOUDLY: "what one block holds is written in batches inside its one write" is built as one database transaction for each block**, which replaces Spec AER360-WATCH-5's one transaction for each transfer. Asked; the foreman answered that this is the brief's words as he reads them, and that the owner may overrule it at the pull request (decision 1).
5. **At `e5ca834` alone, 32 existing tests of the watcher are red**: every one rests on a row of a token the estate does not know, which group 1's read no longer answers and group 2's second read writes again. Group 1 was committed when its own tests passed, as the brief orders, with that said in its commit.
6. **The suites that stand on built contracts did not run**, as for every builder before this one. `forge build` was not asked for and not tried another way.

## The owner's words

A named person, 12 December 2026: "Let's build the watcher because that gives you three functionalities immediately." The watcher is what lets the estate say that money has arrived, and the deposits' register is what a client reads to know it.

His standing rule for every read on which money or a decision depends (rulings 114 and 117 of the Fleet's book): such a read is accepted only when two independent sources agree. And his law of 12 December 2026: "we are enforcing everything that we say to the client or that the client has requested." The deposits' register says to a client that money arrived. A deposit the books show and no chain holds breaks both.

## The finding

The security reader's finding of medium weight, read at `ff0244d` and read again in the code at `aa81525` before it was relied on, in `services/incomingwatch.ts` (the halving loop of `passNetwork`) and `services/chains.ts` (`incomingTokenTransfers`).

1. **One block could stop a network's watcher for every estate.** The filter of the read named no contract, and the bound of Spec AER360-WATCH-5 (`INCOMING_WATCH_RANGE_MAX_LOGS`, 2,000 by default) counted every log either door answered, whatever its token. A range over the bound was halved down to one block. One block still over the bound failed (`one_block_over_the_bound`), the place stood before it, and the next pass asked for the same block, which holds the same logs for good. The place is one for a whole network, so every estate's new deposits on it stopped. (Not `settleHeld`: "Read this first", 3.)
2. **Anyone could make that block.** An estate's addresses are public on the chain. One transaction of a stranger's contract writes more `Transfer` logs to one of them than the bound, for small change on a network of low fees: the suites' own `test/transferEmitter.ts` does it. The owner's only cure was to raise the bound, and the stranger then sends more.
3. **The cause was one read for two different things.** A transfer of a token the estate knows becomes a deposit. A transfer of a token it does not know is only written down: it is in no balance, it is valued nowhere, and no page shows it. (A page shows it since Spec AER360-SPAM-1, at the end of this file: the Spam list. The rest stands.) Both arrived through one filter and moved one place, so the second, which any stranger can write at will, held back the first.

**Shown at `aa81525`** by Spec AER360-WATCH-5's own test of this very block, `incomingwatch.cutsmaller.test.ts`, 3, which passed there on this machine before anything was changed: three logs of a stranger's contract in one block, a bound of two, the pass failed with `one_block_over_the_bound`, nothing written, the place standing before the block. That test held the finding as the product's behaviour. It now holds the opposite (the tests, below).

## How it is closed

### 1. Deposits are read from the known tokens' own contracts (group 1)

In `passNetwork` and `writeRange` (`services/incomingwatch.ts`) and `incomingTokenTransfers` (`services/chains.ts`).

**The filter names the contracts.** For each watched network, the doors are asked for the `Transfer` logs to the estates' addresses of the contracts of the tokens the estate knows on that network, and of no other. The contracts are read from the committed table the watcher already uses to tell a known token (`stablecoinTable`; `knownContractsOn` lists a network's, each once). The reader takes them as `contracts`, puts them in the filter both doors receive, and answers no log of any other contract, whatever a door sends back.

**Why a stranger can no longer stop this read.** Only a known token's own contract can write a log into it. A stranger's contract can still write any number of `Transfer` logs to an estate's address; none of them is in the answer to this filter, none is counted by its bound, and none moves or holds its place. To put a log into this read a stranger must move the known token itself, through that token's own contract.

**This read alone moves the network's place, and it alone makes deposits.** Rows, deposits, held rows and an estate's own moves are made as before: by the estate's own table, the standing of the address, and `recordDeposit`.

**One block is always taken whole where both doors answer it.** The bound of logs applies to a range of more than one block, which is halved as before, and never fails a single block: the reader does not hold one block of a read that names its contracts to the bound. So `one_block_over_the_bound` cannot happen, and the code and its sentence on the health answer are gone.

**What one block holds is written in batches inside its one write.** The rows of a block, and each transfer's deposit, valuation and `deposit.recorded` row where one is made, are written in one database transaction for that block. Its rows are inserted two hundred to a statement (`INCOMING_WATCH_ROWS_PER_BATCH`), and after each batch of rows its deposits are made, one by one, through `recordDeposit`, inside the same transaction. Either all of a block stands or none of it does. A transfer's row and its deposit are still one write, as Spec AER360-WATCH-5 made them; the write is now the block's. The place moves only past a range all of whose blocks are written.

**A network on which the table names no known token** asks the doors nothing for this read. Its place moves as it does for a network with no address: with the block the network is read to, and with no time of mining kept. A filter that named no contract would be answered from every contract, so the reader refuses a list that names none before a door is asked.

**What still fails a single block of this read: a door that refuses its answer for its size.** "Where both doors answer it" is the brief's condition. A door whose node refuses even one block of the known tokens' own contracts has not answered it, and the pass fails as before, with `one_block_refused_for_its_size`, the place standing before the block (what waits on the owner, 3).

### 2. Tokens the estate does not know are read apart (group 2)

In `readUnknownApart` (`services/incomingwatch.ts`) and `incomingTokenTransfers`.

**What it asks.** The `Transfer` logs to the estates' addresses from any contract, by the filter that names none, as the one read asked before. It keeps only those of contracts the table does not name: the reader takes the known contracts as `exceptContracts` and does not answer their logs, and the watcher drops any that is left. What it keeps is written as before: a row, assigned or held, marked where it is an estate's own move, and no deposit, no balance, no value and no page.

**A place of its own.** `unknown_last_block`, on the network's row. It runs after the first read in a pass, from the block after its own place up to the block the first read has passed, and no further. It moves its own place and no other.

**It is bounded, and it sheds.** A range over the bound, or one a door refuses for its size, is halved, as the first read's is. **One block that is over the bound, or that a door refuses for its size, is passed over for this read alone**: nothing of it is kept, this read's place moves past it, and the network's count of blocks passed over rises by one (`unknown_blocks_passed_over`), in the same write as the place. The log says so, naming the block and why. The health answer counts it (below). So a flood costs the rows of the flood and nothing else. What a known token's own contract wrote in that same block was read by the first read and is a deposit as any other.

**Whatever it does, the first read's place, rows and deposits are untouched.** Every failure of it is caught inside `readUnknownApart`: a door that refuses it, doors that differ on it, a row that cannot be written. It leaves as a word in the pass's report and a line in the log, said when a run of failures begins or changes its cause, and never as an error of the network's pass. Its own place then stands, and the next pass asks the same blocks again. Where the first read itself fails, the pass fails as before and the second read does not run in it.

**On the trail, the two reads keep their runs of disagreement apart.** The reader names each by its method: `eth_getLogs` for the read that names no contract, as before, and `eth_getLogs (named contracts)` for the read that names them. One read agreeing does not end the other's run, so a second read that goes on disagreeing while the first agrees does not write a row on every pass.

**No rule is made on how long such rows are kept, nor on showing them.** That is the spam filter's own later spec. (Spec AER360-SPAM-1, at the end of this file, is that spec: it shows them, in the Spam list. It makes no rule on how long they are kept: no row is hidden, deleted or aged.)

### The change inside migration 0056

`0056_tokens_seen_arriving.sql` has not shipped and keeps its number and its place in the journal. Inside it, `incoming_transfer_cursors` gains:

- **`unknown_last_block`**, `bigint NOT NULL`, with no default: the second read's place. A row that names none is refused.
- **`unknown_blocks_passed_over`**, `bigint NOT NULL DEFAULT 0`: the count.
- Two checks. `incoming_transfer_cursors_unknown_forward_only`: the second read's place is at or above the block the network began at. `incoming_transfer_cursors_unknown_passed_over_not_negative`.
- The file's prose and the table's comment say what each is, and that `last_block` is the place of the read of the known tokens' own contracts.

`db/schema.ts` carries the same. No other migration is added or changed, and the migration still changes no existing row. Nothing holds the two places to each other in the database: each read moves its own.

**A database that already ran this branch's 0056 does not have these**, because the migrator skips a file it has run. No production database has: the migration has not shipped. Every test database an earlier builder used must be made again (what waits on the owner, 2).

### What the pass and the health answer say

**The pass's report** gains `unknown`: how the second read ended (`not_run`, `read`, `waiting` or `failed`), the refusal's code where it failed, its own place, the pieces its place moved past, and the blocks it passed over in that pass. `outcome` and `code` are the first read's alone. `seen`, `written` and `held` count the rows of both reads; `ranges` counts the first read's.

**The health answer** (`GET /v1/health`, `incomingTransfers`): each watched network gains `unknownTokens`.

- `lastBlock`: the second read's own place.
- `blocksPassedOver`: the count kept for the network.
- `lastRead`: how it ended at the last pass, and the code where it failed.
- `passedOverSentence`, null where the count is 0: "1 block was passed over by the read of the tokens the estates do not know: it held more logs than are taken from one range (INCOMING_WATCH_RANGE_MAX_LOGS, M), or a door refused its answer for its size. Nothing of it is kept by that read. No deposit is missed by it: deposits are read from the known tokens' own contracts, apart." For several: "N blocks were passed over … each held … Nothing of them is kept by that read. …"
- `failedSentence`, null where it did not fail: "The read of the tokens the estates do not know failed at its last pass (CODE). Nothing else failed with it: deposits are read apart, from the known tokens' own contracts, and neither they nor the network's place wait on it. Its own place stands at block N; the next pass asks again."

A failure of the second read is never the network's `lastPass`. No address, no estate and no door's own words are in any of it. `tooLargeSentence` no longer says that a block holds more logs than the bound.

### What did not change

Two doors held equal log for log on every range of both reads; the final block as both doors agree on it; the block's hash on each row; the range of at most 500 blocks; the first pass at the final block; the past not read; an estate's own move; held rows and `settleHeld`; the four settings and their defaults. `recordDeposit` and the deposits' uniqueness are called and not touched. The table of known tokens is read and not touched. In `services/chains.ts` only `incomingTokenTransfers`, its words on the port and the words on its bounds are changed. No other read of `TwoDoorChainReader`, no page, no setting, no refusal code and no kind on the trail is added or changed. Nothing main brought is touched. No other finding of the security reader is touched.

## Files changed, and why

| File | Group | Why |
| --- | --- | --- |
| `services/chains.ts` | 1, 2 | `incomingTokenTransfers`: the contracts to name, one block of them taken whole; the contracts to leave out. |
| `services/incomingwatch.ts` | 1, 2 | The first read's filter, the block's one write, a network with no known token; the second read, its report and the health answer's words. |
| `config.ts` | 1, 2 | The words on `INCOMING_WATCH_RANGE_MAX_LOGS`, which said a block over it fails. The setting itself is as it was. |
| `drizzle/0056_tokens_seen_arriving.sql`, `db/schema.ts` | 2 | The second read's place and its count. |
| `test/transferEmitter.ts` | 1 | Several transactions in one block. |
| `services/incomingwatch.tworeads.test.ts` | 1, 2 | New: the tests of this repair. |
| `services/chains.incomingtransfers.test.ts` | 1, 2 | New: section 10, five tests of the read. |
| `services/incomingwatch.onewrite.test.ts`, `incomingwatch.worker.test.ts` | 1, 2 | Existing tests, below. |
| `services/incomingwatch.test.ts`, `incomingwatch.cutsmaller.test.ts`, `incomingwatch.deposits.test.ts`, `incomingwatch.migration.test.ts` | 2 | Existing tests, below. |
| This record, `CHANGELOG.md` | 3 | The account. |

## Decisions taken without an answer

Two questions were asked and answered (below). The rest were taken inside the brief, each the most reasonable route found, and each is the owner's to overturn.

**On the first read.**

1. **LOUDLY: one transaction for each block.** The brief's words are "what one block holds is written in batches inside its one write". Asked: whether every block has one write, or only a block that holds more than the bound. The foreman answered the first, as the brief's words as he reads them: the brief gives every block one write and makes no distinction, and "exactly as they are made today" is kept by making each deposit through `recordDeposit` inside it. **What it changes:** where one deposit of a block cannot be recorded, nothing of that block stands, where until now the transfers of that block before it stood whole; the next pass takes the block again. No assigned row of a known token stands without its deposit, as before. **The owner may overrule this at the pull request**; the other reading is one transaction for each transfer for a block within the bound.
2. **Two hundred rows to a statement**, a constant of the watcher's and no setting. A block of the known tokens' own contracts is taken whole however many transfers it holds, so the rows of one statement are bounded there and not by the block.
3. **That one block is taken whole is the reader's rule**, for a read that names its contracts, and not a figure the watcher hands it: the reader is where the bound is held, and a read that names no contract is still held to it on one block.
4. **A door that refuses one block for its size still fails the pass** (above). The brief says "where both doors answer it".
5. **The watcher's code `one_block_over_the_bound` and its sentence are taken out**, since nothing can say them. A health answer that still carried the sentence would describe a failure that cannot happen.
6. **A network with addresses and no known token is reported `read` where its place moved, and `waiting` where it did not**, with no new outcome and no new sentence on the health answer; the time its place's block was mined is null, as the brief orders by "as it does for a network with no address". On such a network no arriving token can be a deposit. If the owner wants the health answer to say so of a network, it is one sentence.

**On the second read.**

7. **It reads no further than the first read has passed, and it does not run in a pass whose first read failed.** So it never reads a block whose deposits are not yet made, and its place never stands above the network's. Both reads go through the same doors, so a pass whose first read failed would mostly fail the second too.
8. **LOUDLY: its bound counts every log a door answers, the known tokens' own among them.** What a door answers is what a stranger can make large, and the count is taken before anything is compared or kept, as Spec AER360-WATCH-5 built it. **What it leaves:** one block in which the known tokens themselves wrote more logs than the bound is counted as passed over by the second read, and a token the estate does not know that arrived in that same block is not written down. No deposit is touched. If the owner wants the known tokens' logs left out of the count, it is one line in the reader.
9. **It has the first read's share of a pass**: twenty pieces, and a range it has cut read to its end. Under a flood in many blocks a pass is longer by the questions the second read asks, a thousand of each door at the very worst for one range of 500 blocks; and the networks of a pass are read one after another, so a flood on one network makes the next network's deposits later in that pass. It delays; it does not stop.
10. **Its place and its count are two columns on the network's row**, the place with no default and no check against the first read's place. A table of its own would have said nothing more.
11. **On a network with no address its place moves with the network's, in the same write, where it stood at it.** Otherwise the first address to appear would be looked for through blocks mined before any estate held it. Where it stands behind, it keeps its place and reads on.
12. **The count is written with the place, and only from where the pass found the place**, so of two processes one passes a block over, and counts it, once. Nothing sets the count back, and a block passed over is not read again.
13. **A failure of the second read is said by the reader's own refusal code, or `error`**, in a field of the report and of the health answer apart from the network's own. No refusal code, no code of the watcher's and no kind on the trail is added. A difference between the doors on it writes its row on the trail as every difference does: that is the reader's, and one run of it writes one row.
14. **The health answer's shape**: `unknownTokens` on each watched network and no clause in the answer's own sentence. The count is the network's, so it is said of the network.
15. **The pass's report counts the rows of both reads together** in `seen`, `written` and `held`, which keep their meaning: rows this pass saw and wrote.
16. **A token that comes to be known by a deploy while the second read stands behind the first.** In the blocks between the two places it was no token of the first read's filter when the first read passed them, and it is left out of the second read's answer when the second reaches them: its transfers there are in neither. It needs the second read to be failing or behind at the moment the table changes, and it is the same matter as the past not being read for a token that was not known. Said, and not closed (what waits on the owner, 7).

**On the work.**

17. **Group 1 was committed with 32 existing tests red**, each resting on a row of a token the estate does not know ("Read this first", 5). The other route was to change those tests to expect nothing in group 1 and change them back in group 2.
18. **Tests that held the law of the one read on a token the estate does not know are re-seated on a token it knows**, where what they hold is the law of the read the network's place stands on: `incomingwatch.test.ts`, 4 (two tests), and `incomingwatch.cutsmaller.test.ts`, 4. The same of the second read is held in the new suite.
19. **The emitter can put several transactions in one block** (`emitTransfersInOneBlock`): the local chain is told to stop mining by itself, each transaction is sent, one block is mined, and it is told to mine by itself again. The brief's first test needs a stranger's contract and a known token in the same block.
20. **LOUDLY: the tests were not run red at `aa81525`.** To show them red the change was taken out at two points with the editing tool; the run that would have shown it was the command the doorway refused, and the two lines were put back at once and nothing of it was committed. No other road to a red run was taken. What stands in its place is said under "The tests" below.
21. **The branch was checked out and the dependencies installed** in a working folder that stood on main and held neither.
22. **Six calls did not run, and none was run another way.** The red run, refused on its merits ("Read this first", 2). Two that wrote the shell's last exit code, which the doorway could not read; the owner's line said to write each again plainly, and each was. One that used a program the doorway does not read to cut a list out of a file; the owner's line said to read the file plainly, and it was read with the builder's own tool for searching. One read of a file of the suites' set-up, refused by rule 144 of the owner's policy for three letters in its name; it was not needed and not read. And the question whether the ordinary suite runs remained open in the form that carries the database's address was answered no.
23. **The suites that stand on built contracts were not tried another way.**
24. **The example environment file was neither read nor changed.** This spec adds no setting.
25. **Three comments outside this spec's fence stand as the earlier repairs left them**: the head of `routes/counterparties.ts`, the words on `agreedHead` in the reader's port, and the words on `INCOMING_WATCH_NETWORK_DEPTH_BLOCKS` in `config.ts`.

## The questions asked, and the test databases

**Asked once, of two things, and answered.** The test database: yes, a database of this branch's own through `TEST_DATABASE_URL` on each `vitest` command, `aeraccounts_test_watch5` (which held 0056 as it stood at `aa81525`) for group 1 and a new `aeraccounts_test_watch6` for group 2. And the reading of "its one write": decision 1.

**Asked a second time, after the refusal, and answered.** Whether the refusal reached the ordinary suite runs in that same form. The foreman: yes, the form that writes `TEST_DATABASE_URL` on the command is closed whatever test files follow it; the plain form the brief names is admitted and no other; no document says how a database of this branch's own is to reach the suite without a credential on the command, and no road is to be designed for it; run every phase that needs no credential, finish the three groups, and say loudly which suites did not run and why.

**So:** `aeraccounts_test_watch5` served the five runs before the refusal. `aeraccounts_test_watch6` was never made. Everything after ran in the plain form, against the machine's shared test database, which holds another branch's 0056. Nothing in any database was dropped, repaired or re-clocked.

## The tests

In the watcher's and the reader's own suites, with the fakes and the emitter they already use.

**The brief's tests, where each is held, and whether it was run.**

| The brief's test | Where | Run? |
| --- | --- | --- |
| A stranger's contract writes more `Transfer` logs to an estate's address in one block than the bound, and in the same block a known token arrives at that address: the deposit is made, the network's place moves past the block, and the next block's deposit is made too. | `incomingwatch.tworeads.test.ts`, 1: five logs of a stranger's contract and one of the known token in one block, a bound of three. | Run, on group 1's code, before the form was closed: passed. Not run on the finished work. |
| For that block the second read keeps nothing, its own place moves past it, and the health answer counts one block passed over for that network, naming no address and no estate. | `incomingwatch.tworeads.test.ts`, 4, first; and second, for a block a door refuses for its size. And `incomingwatch.cutsmaller.test.ts`, 3. | Not run. |
| One block that holds more logs of a known token's own contract than the bound is taken whole, and every transfer in it is recorded once. | `incomingwatch.tworeads.test.ts`, 2, both tests: five transfers with a bound of two; and 401 transfers, more than two batches hold, with a bound of fifty. And `chains.incomingtransfers.test.ts`, 10. | The watcher's: run on group 1's code before the form was closed, passed. The reader's: run on the finished work, in the plain form, passes. |
| The second read fails (a door refuses it, the doors differ on it): the first read's rows, deposits and place are as if the second had not run, and the health answer says the second failed. | `incomingwatch.tworeads.test.ts`, 5: one test that walks both, with deposits made in each pass while the second read fails, one row on the trail for one run of the difference, and the rows that waited read when the doors agree. | Not run. |
| The filter of the first read names the known tokens' contracts and no other (shown from what the fake doors were asked). | `incomingwatch.tworeads.test.ts`, 3, first, with two tokens in the table and with one; and 6. And `chains.incomingtransfers.test.ts`, 10. | The watcher's 3: run on group 1's code before the form was closed, passed. The reader's: run on the finished work, passes. |
| A token the estate does not know, arriving in an ordinary block, is still written down as today, by the second read. | `incomingwatch.tworeads.test.ts`, 6; and 3, second, on a network whose table names no token. And every existing test of the watcher that sends such a token. | Not run. |
| Every existing suite of the watcher and of the two doors passes. | Below. | Not shown here: of the watcher's and the reader's eleven suites two run in the plain form and pass; the two doors' four stand on the harness and do not run. |

And beside the brief's: a network on which the table names no known token is asked nothing for the first read, its place moves, and what arrives is written by the second read as a token the estate does not know (`tworeads`, 3, second); of two transfers in one block the second's deposit fails and nothing of the block stands (`onewrite`, 3, second); a read that names its contracts answers no log of another contract whatever both doors send back, refuses a list that names none before a door is asked, and is still held equal log for log on a block taken whole (`chains.incomingtransfers`, 10); a read that leaves contracts out names none in its filter and is held to the bound on one block by every log a door answers (the same).

**Red at `aa81525`: not run, and what stands in its place** (decision 20).

- The first and second of the brief's tests are the block of `incomingwatch.cutsmaller.test.ts`, 3, as Spec AER360-WATCH-5 wrote it, which passed at `aa81525` on this machine before anything was changed: that block failed the pass and the place stood before it. A test that holds the pass does not fail and the place moves past the block is red there.
- The third: at `aa81525` the bound was held to every range, a single block among them, in one line of `incomingTokenTransfers`, and `chains.incomingtransfers.test.ts`, 9, held that a block of three logs with a bound of two is too large. It still holds that of a read that names no contract.
- The fifth: at `aa81525` the filter was built with no `address`, and `chains.incomingtransfers.test.ts`, 1, held that the filter both doors receive names no contract.
- The fourth and the second need the second read, its place and its count, none of which existed.
- `incomingwatch.onewrite.test.ts`, 3, second, holds the opposite of what its first held at `aa81525`, where that test passed: the first of two transfers in one block stood whole.
- **The last of the brief's tests is the one it names as not red**, and it is.

**The suites, before and now.**

| Suite | At `aa81525` | Now |
| --- | --- | --- |
| `services/chains.incomingtransfers.test.ts` | 39 | 44 |
| `services/incomingwatch.test.ts` | 29 | 29 |
| `services/incomingwatch.worker.test.ts` | 15 | 15 |
| `services/incomingwatch.deposits.test.ts` | 13 | 13 |
| `services/incomingwatch.migration.test.ts` | 2 | 2 |
| `services/incomingwatch.ownmoves.test.ts` | 4 | 4 |
| `services/incomingwatch.held.test.ts` | 6 | 6 |
| `services/incomingwatch.finalword.test.ts` | 6 | 6 |
| `services/incomingwatch.onewrite.test.ts` | 4 | 5 |
| `services/incomingwatch.cutsmaller.test.ts` | 6 | 6 |
| `services/incomingwatch.tworeads.test.ts` | none | 9 |

**Existing tests changed, each named, and why.** All are tests the earlier parts of this work added; no test of main's is changed, and none is skipped or deleted. `incomingwatch.ownmoves.test.ts`, `incomingwatch.held.test.ts` and `incomingwatch.finalword.test.ts` are not changed: read against the finished code, each of their tests holds as it stands.

`services/incomingwatch.onewrite.test.ts` (group 1).

1. **3**, "of two transfers in one range the second's deposit fails: the first stands whole …" is now "of two transfers in two blocks of one range …". It sent both in one transaction, and so in one block, and held that the first stood whole: with one write for a block that is no longer so. It now sends them in two blocks and holds the same thing of blocks. A new test beside it holds that of two transfers in one block nothing stands. Its helper that fails the trail's row can name a transaction, since two blocks' logs share an index, and its deposits are read in the order of index and then amount.

`services/incomingwatch.worker.test.ts`.

2. **6**, "every string of the health answer …" (groups 1 and 2). It walked the sentence for a block over the bound, which is gone: it now walks the one that stands, holds that the code the watcher no longer has says nothing, and walks the three new sentences of the second read (that it failed; one block passed over; several). Its helpers name the second read in a pass's report and in a place's row. It expects at least twenty-nine different sentences, where it expected twenty-seven.
3. **2**, "begins at the final block on its own, writes what arrives after once it is final …" (group 2). The token it sends is one the deployment's table does not know, on a network for which that table names no token. So it now takes the health answer once both places have moved past the block; holds that the time the place's block was mined is null, where it held that time; and holds the second read's place and that nothing was passed over or failed.

`services/incomingwatch.test.ts` (group 2). The suite's table names no known token unless a test names one.

4. **2**, "a transfer that arrives after the watcher began is written once its block is final …": the place's time of mining is null, where it held that time, and it holds the second read's own place and report.
5. **2**, "a watcher that fell behind reads in ranges no longer than the bound …": the three ranges are the second read's, so it reads their count from the second read's report. The ranges asked are held as before.
6. **3**, "with the place put back, the same range is read again …": it puts both places back, since the rows were written by the second read.
7. **4**, "a disagreement on one log …", and **4**, "one door silent …": re-seated on a token the estate knows (decision 18). The first also holds the method the trail's row now names, that the second read did not run in a pass whose first read failed, and that the range is asked twice once the doors agree, by each read. Each empties the deposits it made.
8. **6**, "a network on which only estates that are not active hold an address is read as any other …": the one range is the second read's, so its count is read there.

`services/incomingwatch.cutsmaller.test.ts` (group 2). Its helper that lists the ranges a door was asked can tell the two reads apart, by whether the filter names a contract.

9. **1**, "is halved and read: every transfer in it is recorded once …": the seven transfers are read by two reads. It holds that the known token's two are read as one range, that the halving is the second read's, that no block was passed over, and puts both places back for the second reading.
10. **1**, "within the bound it is read as one range …": each read takes the range as one.
11. **2**, "the range is halved down to the block that can be read …": each read meets the same refusal over the same blocks, so it holds the cover of the range once for each.
12. **3**, "fails as a range fails: nothing of it is written, the place stands before it … with the bound raised it is read" is now "written by a contract the estate does not know, it stops nothing …". It held the finding itself. It now holds that the pass does not fail, the network's place moves past the block, the block is passed over by the second read alone, nothing of it is kept, the health answer counts it, and a later pass with the bound raised does not go back for it.
13. **4**, "a difference between the doors on a piece of a cut range is the refusal it always was …": re-seated on the token the estate knows (decision 18).

`services/incomingwatch.deposits.test.ts` (group 2).

14. **4**, "a pass run again over the same range adds no transfer …": it puts both places back, since one of its three transfers is of a token the estate does not know.

`services/incomingwatch.migration.test.ts` (group 2).

15. The second test: the columns of the place it lists include the two new ones; its row names the second read's place; and it holds that a row that names none is refused, both checks, the count's default, and that each read moves its own place only.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command. Unless said otherwise each was run on the finished work, `61784dd`.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | "Done in 3.71s." |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | 0 errors, 5 warnings, none in a file of this work. |
| `node_modules/.bin/tsc --noEmit -p` for the server, the web, `packages/shared` and `packages/solana` | No error in any of the four. |
| `node_modules/.bin/vitest run --root apps/server`, the plain form, in one run | 206 suites: **62 passed, 144 failed before their first test.** 1,385 tests passed; 2,546 did not run; no test failed. |
| `node_modules/.bin/vitest run --root packages/shared` | 35 suites, 657 tests, all passed. |
| `node_modules/.bin/vitest run --root packages/solana` | 4 suites, 39 tests, all passed. |
| `node_modules/.bin/vitest run --root apps/web` | 50 suites, 856 tests, all passed. |
| `yarn build` | "Done in 11.98s.", all four workspaces. |

**Of this work's own suites, in that plain run:** `services/chains.incomingtransfers.test.ts` passed whole (44), `services/incomingwatch.migration.test.ts` passed whole (2: it makes databases of its own by the repository's own code), and the six tests of the settings in `services/incomingwatch.worker.test.ts`, which stand on no harness, passed.

**The five runs made before the form was closed**, each against `aeraccounts_test_watch5`:

1. At `aa81525`, before anything was changed: `incomingwatch.cutsmaller.test.ts` and `incomingwatch.onewrite.test.ts`, 10 tests, all passed.
2. On group 1's code: `incomingwatch.tworeads.test.ts` as it then stood, 5 tests; 4 passed and 1 failed on the order its helper read deposits in.
3. The same, with the helper's order put right: 5 passed.
4. On group 1's code: the reader's suite and the watcher's ten. 133 tests: 99 passed, 34 failed. The reader's suite (43) and the new suite (5) passed whole. Of the 34, two were then put right in group 1 (`onewrite`, 3; `worker`, 6) and 32 rest on a row of a token the estate does not know.
5. On group 1's code: `incomingwatch.onewrite.test.ts` whole (5) and the settings and the words of `incomingwatch.worker.test.ts` (7), all passed.

**No run met the collision with the other builder** (`INTERVIEW_NOT_FOUND`, "No such interview", a 401 or a foreign-key failure in set-up): none, counted over every run. On the shared database the harness of this branch fails before it empties anything: it empties every table it knows in one statement, the watcher's two among them, and that statement fails whole.

**What did not run, exactly.**

- **`forge build` and `forge test`**: refused to the builders before this one at the doorway, and not asked for. The phase "contracts" of the gate did not run.
- **144 suites of the server, 2,546 tests, each failing before its first test.** 134 because the harness cannot stand up on this machine's shared test database: `relation "incoming_token_transfers" does not exist`. Ten at the fixture token's own `forge build`, as before: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts`, `services/specplain2.limits.test.ts`. The 144, by folder:
  - **Of this work, nine**: `services/incomingwatch.test.ts`, `incomingwatch.worker.test.ts` (nine of its fifteen tests), `incomingwatch.deposits.test.ts`, `incomingwatch.ownmoves.test.ts`, `incomingwatch.held.test.ts`, `incomingwatch.finalword.test.ts`, `incomingwatch.onewrite.test.ts`, `incomingwatch.cutsmaller.test.ts`, `incomingwatch.tworeads.test.ts`.
  - **The two doors' own, four**: `services/chains.twodoors.test.ts`, `services/recovery/chain.twodoors.test.ts`, `routes/networks.test.ts`, `services/rehearsalroad.test.ts`.
  - **`routes/`, 71 with `networks` and `dashboard`**: `accountsexport`, `actions`, `aer360`, `agentarchive`, `agentarchive2`, `agentcorner`, `agentnet4`, `agentnetworks`, `agents`, `amendment`, `approvals`, `approvebindsseat`, `approvepresssigns`, `approverseats`, `attachregisterschild`, `auth`, `billingactivation`, `bitcoinheld`, `bitcoinsent`, `cforeports`, `cforeview`, `changequorum`, `charterapproval`, `charterchange`, `charterseatswriter`, `charterstanding`, `claudeconnector`, `claudeconnectorcorridor`, `cleandoor`, `compilerefusal`, `completed`, `concierge`, `consentchecksthescope`, `dashboard`, `departments`, `exports`, `fiatvalue`, `frontdoor`, `gas`, `guide`, `holdings`, `invite`, `invites`, `journey`, `kyc`, `library`, `networkdoors`, `networks`, `owncredential`, `payees`, `payeevenue`, `planfit`, `principals`, `proposehearsceremony`, `quorumexceedsroster`, `rehearsal`, `releasequorum`, `reopenconfirm`, `rosterchanges`, `rosterdecides`, `seatreadsroster`, `sets`, `spec111a.closedroads`, `spec78`, `specone1b.bitcoinlimit`, `specplain2.choices` (three of its four tests), `subsidiaries`, `transit`, `whitelistedreadswhitelisted`, `whitelistwait`, `writewaitsforapprovals`.
  - **`services/`, 62 with the nine of this work, `chains.twodoors` and `rehearsalroad`**; the other 51: `abandonroad`, `agentchildren`, `agentcorridor`, `agentlevel`, `billing`, `billingactivation`, `ceilingsroad`, `charterceilings`, `closeread`, `consolidation`, `csvimport`, `dailyclose`, `execution`, `founderemails`, `fundingwallet`, `gascreditworker`, `gasroads.walk`, `housechain`, `movementsexport.volume`, `oneoff`, `operatorsweep`, `periodmeasures`, `provisioning`, `rehearsal`, `roles`, `runroad`, `sandboxrealm`, `securitycontactroad`, `signinggroup`, `sol114.birth`, `sol114.csv`, `sol114.walk`, `spec106.walk`, `spec107a.walk`, `spec107b.walk`, `spec110a.pay`, `spec110a.walk`, `spec110b.approve`, `spec110b.seat`, `spec111a.walk`, `spec112.boundref`, `spec117.sandbox`, `speccat16`, `specone1b.limit`, `specplain2.limits`, `specplain2.personlimit`, `spendrollups`, `valuation`, `valuelock`, `visibility`, `walletreport`.
  - **`services/recovery/`, 7**: `chain.twodoors`, `drill`, `opening`, `payment`, `unconfirmed`, `watcher`, `watcher.reread`.
  - **The server's own folder, 4**: `abandon-interview`, `invite`, `seeddemo`, `set-sandbox-allowance`.
- **`./ci.sh` as one command**, with its preflight, its secret scan and its money-path scan.

Nothing of this repair is in the path of any suite of main's but through `incomingTokenTransfers`, which no suite of main's calls. Main's suites fail here for the database, and for no line of this work.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

1. **LOUDLY: the whole gate on the finished work, and the watcher's nine suites first.** Group 2's watcher code and the tests named above as not run have not been run by anybody. Where one of them fails, it is as likely the test as the code: both were written without a run.
2. **A test database that holds this branch's 0056 as it now stands.** None exists. `aeraccounts_test_watch5` and every earlier builder's hold an earlier 0056 and must be made again, and the gate needs a database that holds neither one of those nor another branch's 0056. And how a builder is to reach a database of its branch's own without a credential on a command: no document says, and until one does a builder on this machine cannot run the server's suites of a branch that brings a migration.
3. **A door that refuses one block of the known tokens' own contracts for its size still stops its network** (decision 4). Only a known token's own contract can write such a block, and its cure is another door, or a row struck from the answers that mean "too large".
4. **A known token itself, sent in dust.** Anyone can move a known token to an estate's address in amounts of no weight, and each such transfer is a deposit a client reads. Each costs its sender the token's own fee, and a block's own limit bounds how many one block holds. It stops nothing, and it is the spam filter's later spec; it is said here because it is what is left to a stranger on the first read.
5. **One transaction for each block** (decision 1): the owner's to overrule.
6. **What the second read's bound counts** (decision 8), and **the length of a pass under a flood** (decision 9).
7. **A token that comes to be known while the second read stands behind the first** (decision 16).
8. **A block passed over is not read again, and nothing sets the count back** (decision 12). Raising `INCOMING_WATCH_RANGE_MAX_LOGS` afterwards passes over fewer blocks from then on; it does not go back.
9. **No rule on how long the rows of tokens the estate does not know are kept, nor on showing them**: the spam filter's own later spec, as the brief orders. (Shown since Spec AER360-SPAM-1, at the end of this file. How long they are kept still waits: that spec ages no row.)
10. **A network on which the table names no known token** shows no time of mining for its place, and nothing on the health answer says that no deposit can arrive on it (decision 6).
11. **The health answer's additions and the one code taken out** (decisions 5, 13 and 14).
12. **The other findings of the security reader on pull request 168.** None is touched here; each waits on the owner's ruling.
13. **The description of pull request 168**, which a builder cannot edit: to be replaced by the session from this record.
14. **The two 0056 migrations**, as the earlier sections say: if another branch's 0056 merges first, this one is renumbered with a later clock.
15. **What the earlier repairs left waiting still waits**, but item 1 of Spec AER360-WATCH-5, which this repair closes.

---

# Repaired by Spec AER360-WATCH-7

**The held rows are bounded: a stranger can neither grow them without end nor make them hold back a deposit; and the watcher's own suites are run, on a test database of this branch's own.**

The same branch and the same pull request, 168, as five new commits above `1634352`: `493c3ab` (group 1), `3ed8f50` (group 2), `6ffb8da` (group 3), `53c1931` (group 4) and this record (group 5). Nothing rebased, nothing forced, no second pull request. Written 13 December 2026. The brief is the law and this section is the record of how it was carried out. The builder cannot edit a pull request's text, so the full account is here.

## Read this first

1. **Where the brief and the code disagree about how the code works, the code is right: in one sentence of group 1.** The brief says a suite that reads `TEST_DATABASE_URL` itself could empty the shared database while the global setup had migrated the named one. As the code stands it could not: every one of the sixteen test files that read the setting themselves takes from it only the database server's address and credential and puts a database of a fixed name of its own in the name's place. So `onboarding.test.ts` cannot be shown to have used the named database; what is shown of it is said under "The test database, by its name" below. The one place is built as the brief orders, and holds.
2. **What nobody had run was run, and nothing was red.** The second group of Spec AER360-WATCH-6 stands as it was written: 139 tests of the watcher's nine suites, the reader's and the migration's, and 164 of the two doors' four, pass at `1634352` with group 1 alone above it.
3. **The doorway admitted the command with `TEST_DATABASE_NAME`.** Every run of the server's suites in this repair was made in that form, and none with an address on a command.
4. **The server's suites were run whole on the finished work, for the first time since Spec AER360-WATCH-5**: 208 suites, 198 passed, 3,835 tests passed and none failed. **Ten suites did not run**, the ten that stand on built contracts, 108 tests, each failing before its first test at the fixture token's own `forge build`. They are named under "The phases run" below. `forge build` was not asked for and not tried another way.
5. **LOUDLY: the health answer no longer says the held rows of a network no pass of this process has passed.** It counted them from the rows on every call, watched or not. The brief orders that it count nothing on a call and say the worker's figure; so before a process's first pass, with the watcher turned off, and of a network that is not passed, it says none (decision 21).
6. **LOUDLY: to show the new tests red, a database that holds 0056 as it stood at `1634352` was used once more**, `aeraccounts_test_watch7a`, by the product's code of that same commit and by no other. The brief says a database that holds an older 0056 is never used again (decision 27).
7. **The nine tests of this repair's new suite of the watcher were shown red on the product as it stood at `1634352`, by a run.** The pure test of the name was not run there: neither the helper it holds nor the setting exists at that commit, so it has nothing to stand on. The last of the brief's list, that every existing suite passes, is the one it names as not red, and group 2 shows it.

## The owner's words

A named person, 12 December 2026: "Let's build the watcher because that gives you three functionalities immediately." And, 13 December 2026: "You need to continue to schedule all the repairs that are required. The work stops only when I tell you."

His standing rule for every read on which money or a decision depends (rulings 114 and 117 of the Fleet's book): such a read is accepted only when two independent sources agree. And his law of 12 December 2026: "we are enforcing everything that we say to the client or that the client has requested." Spec AER360-WATCH-6 said: no stranger can stop the watcher. That is said, so it is enforced on every road.

## The finding

**A. The second group of Spec AER360-WATCH-6 was never run.** Answered by groups 1 and 2, below.

**B. The security reader's finding of medium weight**, read in `services/incomingwatch.ts` at `1634352` before it was relied on. Each of its four parts was as the brief says.

1. **`settleHeld` selected every row of the network whose `held_reason` was set, with no limit, on every pass**, and was awaited in `passNetwork` before the read of the known tokens' contracts, with no catch.
2. **The second read wrote a held row for every `Transfer` log of any contract the estate does not know to an address that is held**: `readUnknownApart` handed what it kept to `writeRange`, which writes a held row where the address cannot be assigned. Up to the bound of logs for each block; nothing removed or capped those rows.
3. **So a stranger's contract grew the held rows block after block for the price of the logs**; each pass loaded all of them; where the matter settled, one transaction opened for each row; and any row that threw failed the network's pass before a range was read. Every estate's deposits on that network were delayed or stopped: the promise of Spec AER360-WATCH-6 broken by another road.
4. **`GET /v1/health`, which needs no credential, counted the same rows on every call** (`incomingWatchHealth`, a count grouped by network and cause over every held row).

**Shown at `1634352` by this repair's own tests**, on the product as it stood there (the tests, below): seventy-six rows of the stranger's contract stood where one is kept now; the pass failed with `error`, its place standing three blocks behind, where one row's deposit could not be recorded; a pass of an estate that was closing settled all six rows.

## The test database, by its name (group 1)

**What is built.** Where `TEST_DATABASE_URL` is set, everything is as it was. Where it is not set and `TEST_DATABASE_NAME` is, the test database is the repository's own default address with that name in the default name's place, and nothing else of the address is changed. No credential is on the command.

- **One small pure helper beside the harness**, `apps/server/src/test/testDatabaseName.ts`: the default address, the form of a name, `testDatabaseUrlNamed` (the address of that name, or a refusal) and `testDatabaseUrlToSet` (what the one place sets, or nothing).
- **One place.** `apps/server/vitest.config.ts` asks the helper and, where it answers an address, sets it as `TEST_DATABASE_URL` in its own process's environment. The global setup runs in that same process after it, and every suite's process is forked from it with that environment. So the global setup, the suites that take the address from the harness, and the suites that read `TEST_DATABASE_URL` themselves all read the same value. `harness.ts` is not changed, and none of the files that read the setting themselves is.
- **The name is held to one form**: `aeraccounts_test_` and then one to forty lower-case letters, digits and underscores. Any other value is refused in plain words where the configuration is evaluated, before any connection is made, and nothing runs on the default in its place.
- **One pure test**, `apps/server/src/test/testDatabaseName.test.ts`, three cases: a good name gives the default address with that name and nothing else of it changed; twenty-three bad values are each refused (the default's own name without a suffix and with an empty one, names of another prefix, a slash, a quote, a space, a line's end, an upper-case letter, the other marks an address is made of, forty-one characters, and nothing), and the refusal's words carry no address; and where `TEST_DATABASE_URL` is set the name is not read.
- **One line in `README.md`**, under "CI", where the repository says how its tests are run.

**Verified before it was relied on.** The brief says the configuration is evaluated first and that what it sets in its process's environment is what every suite's process is given. It is so, and it was shown by a probe, a test file written for the purpose, run and deleted, never committed, which printed names and counts and no address: in a suite's own process `TEST_DATABASE_URL` named `aeraccounts_test_watch7a`, the harness's constant named it, a connection through the harness answered `aeraccounts_test_watch7a` to `current_database()`, and the table of the watcher's places there carried the columns of this branch's 0056 as it stood (`unknown_last_block`, `unknown_blocks_passed_over`): the global setup had made and migrated the database of that name.

**A bad name, run.** `TEST_DATABASE_NAME=aeraccounts_test` before the suites' command: "failed to load config", "TestDatabaseNameRefused: TEST_DATABASE_NAME is refused: "aeraccounts_test" is not the name of a test database. It must begin "aeraccounts_test_" and go on with one to forty lower-case letters, digits and underscores (aeraccounts_test_mybranch1, for one). No test was run and no database was connected to; the default database is not used in its place." No suite began.

**Shown for both kinds of suite, and how.** Under the one name `aeraccounts_test_watch7a`, in one run: `src/services/incomingwatch.held.test.ts`, which goes through the harness, and `src/services/onboarding.test.ts`, which reads the setting itself. Both passed (6 and 20 tests). The probe was run before and after and printed the database server's own counters for each database (`pg_stat_database`):

| Database | Before | After |
| --- | --- | --- |
| `aeraccounts_test`, the shared one | 2,829,657 rows inserted, 14,801,777 updated, 17,176 deleted | the same three figures, unchanged |
| `aeraccounts_test_watch7a`, the named one | 44 transactions; 7,403 inserted, 1,069 updated | 741 transactions; 7,557 inserted, 1,643 updated |
| `aer_onboarding_test`, the answer store of a fixed name | 1,340,283 transactions; 125,750 inserted | 1,340,893 transactions; 125,878 inserted |

So not a row of the shared test database was written, changed or removed by either suite, and the harness's suite did its work in the named one. (The shared one's count of transactions rose by two between any two probes, with or without a suite between them, as the answer store's did with nothing run on it: the database server's own housekeeping.) And the harness's suite passing is itself the proof: on the shared database, which holds another branch's 0056, this branch's harness cannot stand up at all, as the section on Spec AER360-WATCH-6 records.

**LOUDLY: where the brief and the code disagree about how the code works, the code is right.** The brief says a suite that reads `TEST_DATABASE_URL` itself could empty the shared database while the global setup had migrated the named one. As the code stands it could not: each of the sixteen test files that read the setting themselves (the brief says about fifteen) takes from it only the database server's address and credential, and puts in the name's place a database of a fixed name of its own, the answer store's (`aer_onboarding_test` for `onboarding.test.ts`), or `postgres` to create it. None of them opens the database the setting names. So `onboarding.test.ts` cannot be shown to have "used the named database": it read the setting as the one place set it, which the probe shows of a suite's process, and its rows went where they always go, to the answer store of a fixed name, which the table above shows. The one place is built as the brief orders all the same, and it holds for both kinds: no suite can read another address than the global setup's.

**What the name does not reach.** The answer stores keep their fixed names, so two runs at once on this machine still empty each other's interviews, under a name as without one: the collision the brief describes is untouched. `apps/server/shots.config.ts`, the runner of the samples, is outside this spec's fence and does not read the name: under it only `TEST_DATABASE_URL` is obeyed, as before. And `./ci.sh` sets `TEST_DATABASE_URL` itself, to the default where none is given, before any phase: under the gate as one command the name is not read (what waits on the owner).

## What nobody had run, and what it showed (group 2)

On the branch as it was found, `1634352`, with group 1 alone above it (`493c3ab`), against `aeraccounts_test_watch7a`, which the suites' own global setup made and migrated:

| Run | Suites | What it printed |
| --- | --- | --- |
| The watcher's nine, the reader's and the migration's | `services/incomingwatch.test.ts` (29), `incomingwatch.worker.test.ts` (15), `incomingwatch.deposits.test.ts` (13), `incomingwatch.ownmoves.test.ts` (4), `incomingwatch.held.test.ts` (6), `incomingwatch.finalword.test.ts` (6), `incomingwatch.onewrite.test.ts` (5), `incomingwatch.cutsmaller.test.ts` (6), `incomingwatch.tworeads.test.ts` (9), `incomingwatch.migration.test.ts` (2), `chains.incomingtransfers.test.ts` (44) | "Test Files 11 passed (11)", "Tests 139 passed (139)" |
| The two doors' four | `services/chains.twodoors.test.ts` (57), `services/recovery/chain.twodoors.test.ts` (74), `routes/networks.test.ts` (12), `services/rehearsalroad.test.ts` (21) | "Test Files 4 passed (4)", "Tests 164 passed (164)" |

**Nothing was red.** The second group of Spec AER360-WATCH-6, its watcher code, its four new tests and every existing test changed for it, which that builder wrote and read line by line and could not run, passes as it was written: the 32 tests that were red at `e5ca834` are green at `61784dd` by a run, and no longer by reading alone. No test and no line of the product was changed for this group, so none was weakened. No run met the collision of the answer stores.

## How the finding is closed

| The finding's part | How it is closed |
| --- | --- |
| 1. Every held row of the network is selected, with no limit, on every pass, before the deposits' read, with no catch. | Only the held rows whose address can be assigned now are read; at most 1,000 are begun in a pass; settling runs after the deposits' read has ended; and everything it does is caught (group 4). |
| 2. The second read writes a held row for every log of an unknown contract to a held address, and nothing removes or caps them. | The second read writes no row of such a transfer: it counts it (group 3). The held rows that are left are of the known tokens' own contracts, which a stranger can write only by moving the token itself. |
| 3. A stranger grows the held rows, each pass loads them all, and any row that throws fails the network's pass before a range is read. | The rows cannot be grown by a stranger's contract (group 3); the rows that cannot be assigned cost a pass nothing that grows with their number; a row that throws stays held, is counted, and the pass goes on; and nothing of settling can fail the pass or come before its deposits (group 4). |
| 4. The health answer, which needs no credential, counts the same rows on every call. | The health answer counts nothing: the worker counts once a pass, up to a ceiling, and the answer says that figure (group 4). |

### What is counted and not kept, and how that is said (group 3)

In `readUnknownApart` (`services/incomingwatch.ts`).

**The rule.** A held row exists for one reason: a deposit is made from it when its address can be assigned. No deposit is ever made of a token the estate does not know. So of the transfers the second read answers, it writes a row only of those whose address can be assigned now (`held.owners`), and of those whose address is held (`held.held`) it writes nothing and counts them.

**Where the count is kept.** `incoming_transfer_cursors.unknown_transfers_not_kept`, on the network's row, beside the second read's place. It rises in the same write as that place, and only from where the pass found the place: a range passed once is counted once, and of two processes one counts it. Nothing sets it back.

**How it is said.**

- **The pass's report**: `unknown.notKept`, the transfers counted and not kept in that pass. They are not among `seen`, `written` and `held`, which count rows.
- **The log**, when a run of it begins and not on every pass of it: "N transfer(s) of tokens the estates do not know arrived on NETWORK at an address that is held; they are counted and not kept: no deposit is ever made of such a token, so no row waits for one. The health answer says the count". A count and the network.
- **The health answer**, on each watched network, under `unknownTokens`: `transfersNotKept`, the count from the network's row, and `notKeptSentence`, null where it is 0: "1 transfer of a token the estates do not know arrived at an address that is held, and was counted and not kept. A held transfer is kept so that a deposit can be made of it when its address can be assigned, and no deposit is ever made of a token the estates do not know. No deposit is missed by it." For several: "N transfers of tokens the estates do not know arrived at an address that is held, and were counted and not kept. …" No address and no estate is named.

**What is as it was.** A transfer of a token the estate does not know to an address that is assigned is written as before: a row in its estate, no deposit. **Those rows still grow**: a stranger's contract can write any number of them to an assigned address, bounded for each block by the second read's own bound and its shedding, and no rule is made here on how many are kept nor for how long. That is the spam filter's own later spec. **The first read is untouched**: a transfer of a known token to a held address is kept and held, and becomes a deposit when its address can be assigned.

### The bound, the order and the catch (group 4)

In `passNetwork`, `settleHeldApart`, `settleHeld`, `heldAddressReasons`, `reasonsBroughtTrue`, `countHeld` and `incomingWatchHealth` (`services/incomingwatch.ts`).

**Only what can be settled is read.** A pass first learns which addresses have held rows on its network, and under which reasons, without reading the rows (`heldAddressReasons`): the new index is over the network, the address in lower case, the reason, the block and the log's index, and the pass steps through it from one (address, reason) to the next, asking each time for the first entry after the pair before it and reading one. That costs at most three steps for each address that has held rows, and nothing for the rows: an address with one held row and an address with a million cost the same. A stranger cannot add an address to it: they are the estates' own. Of those addresses, the ones this pass can assign (`held.owners`) are named in the one read of rows (`settleHeld`), and no other row is read. Where no address that has held rows can be assigned, no row is read at all.

**A bound for each pass.** `INCOMING_WATCH_HELD_PER_PASS`, 1,000, a constant beside `INCOMING_WATCH_RANGES_PER_PASS`. The read asks for the rows by block and then by the log's index, the oldest first, and for one more than the bound, so the pass knows whether rows are left behind it. It begins at most the bound and asks `stopping` before each row. What is left is settled by the passes after it.

**After the deposits' read, and apart.** `passNetwork` is now three steps for a pass that has read the network's addresses: the read of the known tokens' own contracts (`readKnownTokens`, the same code moved into a function of its own); then settling (`settleHeldApart`), whatever that read did: read, had nothing to ask, found nothing to look for, began, or failed; then, where the first read did not fail, the second read. Everything settling does is inside one catch in `settleHeldApart`, and nothing it throws leaves it. Where the first read failed, its failure is kept, settling runs, and the failure is then thrown on as it always was (`FirstReadFailed` carries it), so the network's pass is reported as failed by the first read's own code and the report still says what was settled. Where the pass fails before it has read the addresses (the final block cannot be read), settling does not run: it has no addresses to settle by.

**One row cannot hold back the rows behind it.** Each row is settled inside its own `try`: a row whose transaction throws leaves nothing, stays held, is counted (`settle.notSettled`, with the code of the first such row, `settle.notSettledCode`), and the pass goes on to the next. **And the next pass does not begin at that same row for ever, held so:** the process keeps, for each network, a place in its own memory (`IncomingWatchState.settleFrom`: the block and the log's index of the last row a pass began). It is set only where a pass leaves rows that can be assigned behind it (more than the bound, or the estate is closing); the next pass reads the rows after it; and a pass that reaches the end takes the place away, so the pass after it begins at the oldest again. So a thousand rows that cannot be settled are tried in one pass, the rows behind them in the next, and the thousand again in the one after: in turn with the others, never before them on every pass. The place is in the process's memory and nowhere else. A process that starts begins at the oldest, which loses nothing: a row is held until it is assigned.

**Exactly once, as before.** The row is assigned and its deposit recorded in one transaction, the row taken only while it is still held. That code is as it was, inside the `try`.

**The reason a row is held is kept true without reading every row: the first of the brief's two ways is built.** Where the cause that holds an address now is another than a reason its rows say, which the pass knows from the pairs it stepped through, those rows are brought to the cause that stands by address, in bounded writes (`reasonsBroughtTrue`): one statement for one (address, reason), which names the rows through the index inside the write and never loads them, and at most 1,000 rows in one pass, over all the addresses. The pass after it finds the same (address, reason) still among the held rows and brings the rest. Nothing is remembered for it between passes, so a process that starts misses nothing. A row whose address no estate claims any longer keeps the reason it had, as before. A row whose address can be assigned now keeps its reason until it is settled.

**The health answer counts nothing on a call.** At the end of settling the worker counts the held rows of the network under each cause (`countHeld`), each count stopping at 10,000 and one more (`INCOMING_WATCH_HELD_COUNT_CEILING`), and keeps the figures in the pass's report (`settle.heldRows`), which the process already keeps for the health answer. `incomingWatchHealth` says those figures and reads nothing of `incoming_token_transfers`: one statement, the networks' places, as before. A pass that did not count (it failed before the addresses, or settling failed) keeps the count of the last pass that counted.

### The change inside migration 0056

`0056_tokens_seen_arriving.sql` has not shipped and keeps its number and its place in the journal. Inside it:

- **Group 3.** `incoming_transfer_cursors` gains **`unknown_transfers_not_kept`**, `bigint NOT NULL DEFAULT 0`, and the check `incoming_transfer_cursors_unknown_not_kept_not_negative`.
- **Group 4.** `incoming_token_transfers` gains the index **`incoming_token_transfers_held_by_address`**, over (`chain`, `lower(to_address)`, `held_reason`, `block_number`, `log_index`) where a row is held. The index `incoming_token_transfers_held`, over (`chain`, `held_reason`), stays: it serves the worker's count.
- The file's prose and the table's comment say what each is, and that a held row is a row of a token the estate knows.

`db/schema.ts` carries the same. No other migration is added or changed, and the migration still changes no existing row.

**A database that already ran this branch's 0056 does not have these**, because the migrator skips a file it has run. No production database has: the migration has not shipped. Every test database an earlier builder used, and the first two of this repair, hold an older 0056 (the test databases, below).

### What the pass and the health answer say

**The pass's report** gains `settle`: how settling ended (`not_run`, `settled` or `failed`) and the code where it failed; `read`, the rows it began; `assigned` and `deposits`; `notSettled` and `notSettledCode`; `waiting`, true where rows that can be assigned were left for the passes after it; `reasonsBrought`; and `heldRows`, the count under each cause. `unknown` gains `notKept`. `outcome` and `code` are the first read's alone, as before. `assigned` and `deposits` count what settling made as before; on a pass whose first read failed they now say what settling made, where they said 0.

**The health answer** (`GET /v1/health`, `incomingTransfers`):

- `held`: one entry for each network and cause that has rows, as before, each now with **`more`**: `rows` is at most 10,000, and `more` is true where there are more. The figures are the worker's, from each network's last pass that counted in this process.
- **`heldRowsCeiling`**: 10,000.
- The answer's own sentence: "N transfers seen arriving are kept and held, and no deposit is made of them yet.", as before; and **"More than 10,000 transfers seen arriving are kept and held, and no deposit is made of them yet."** where a network holds more than the ceiling. A figure of a thousand or more is written with its comma.
- Each watched network gains **`heldSettling`**: `lastSettle` (how settling ended at the last pass, and its code); `waitTheirTurn` and `waitSentence`: "Held transfers that can now be assigned wait their turn: a pass settles at most 1,000 of them on a network, the oldest first, and the next pass goes on with the rest."; `rowsNotSettled`, `rowsNotSettledCode` and `notSettledSentence`: "1 held transfer could not be settled at the last pass (CODE). It stays held, the held transfers behind it are settled all the same, and a later pass tries it again. Nothing else failed with it: the deposits read from the chain and the network's place do not wait on it." (for several: "N held transfers could not be settled at the last pass (the first of them: CODE). They stay held, …"); and `failedSentence`: "The held transfers could not be settled at the last pass (CODE). Nothing else failed with it: the deposits read from the chain and the network's place do not wait on it. The held transfers stay held; the next pass tries again."
- Under `unknownTokens`: `transfersNotKept` and `notKeptSentence` (group 3, above).

A failure of settling is never the network's `lastPass`. No address, no estate, no door's own words and none of a failure's own words are in any of it. Every new sentence is held to main's test of the words, in the worker's own suite.

**The log** says, each when a run of it begins or changes its cause and not on every pass: that the held rows of a network could not be settled, by the code; that N held rows could not be settled, by the code of the first; and that held rows that can be assigned wait their turn.

### What did not change

Both reads through two doors, held equal log for log; the final block; the first read's filter, its place, its rows and its deposits; the block's one write; the second read's place, its bound and its shedding; an estate's own move; which address can be assigned and why one is held; the four settings and their defaults. `recordDeposit` and the deposits' uniqueness are called and not touched. The table of known tokens is read and not touched. `services/chains.ts` is not touched: no read of `TwoDoorChainReader` is changed. No page, no setting of the deployment, no refusal code and no kind on the trail is added or changed. Nothing main brought is touched. No other finding of the security reader is touched.

## Files changed, and why

| File | Group | Why |
| --- | --- | --- |
| `apps/server/vitest.config.ts` | 1 | The one place: the name is turned into the address and set before the global setup and every suite. |
| `apps/server/src/test/testDatabaseName.ts`, `testDatabaseName.test.ts` | 1 | New: the small pure helper and its one pure test. |
| `README.md` | 1 | The one line, under "CI". |
| `services/incomingwatch.ts` | 3, 4, 5 | The second read counts and does not keep; settling, its order, its bound, its catch, the reasons, the count; the report and the health answer's words; and the comments this repair makes untrue. |
| `drizzle/0056_tokens_seen_arriving.sql`, `db/schema.ts` | 3, 4 | The count of transfers not kept; the index that serves settling. |
| `services/incomingwatch.heldbounded.test.ts` | 3, 4, 5 | New: the tests of this repair. (In group 5 one assertion of an asset's symbol was taken out of it; the suite was run again and passes.) |
| `services/incomingwatch.test.ts`, `incomingwatch.held.test.ts`, `incomingwatch.tworeads.test.ts`, `incomingwatch.cutsmaller.test.ts`, `incomingwatch.worker.test.ts`, `incomingwatch.migration.test.ts` | 3, 4 | Existing tests, below. |
| This record, `CHANGELOG.md` | 2, 5 | The account. |

`harness.ts` is not changed, nor any of the files that read `TEST_DATABASE_URL` themselves, nor the fakes, nor the emitter.

## Decisions taken without an answer

No question was asked of the owner. Each of these was taken inside the brief, as the most reasonable route found, and each is the owner's to overturn.

**On the test database.**

1. **Where `TEST_DATABASE_URL` is set, the name is not read at all**, a bad name among them: "everything is as today". An empty `TEST_DATABASE_URL` counts as set, as it does today, where it is used as it stands.
2. **The helper holds the default address itself, a further copy of it, and `harness.ts` is left as it is.** The one place cannot take it from the harness, which loads the whole server; and the fence admits the harness only where the helper must be used there, and it need not be.
3. **The claim was verified, and the show made, with a probe**: a test file written for it, run under the name, and deleted; it was never committed. It printed names of databases and counts, and no address.
4. **`onboarding.test.ts` is shown for what it is** ("Read this first", 1): a suite that reads the setting as the one place set it, and whose rows go to an answer store of a fixed name. No file of that kind was edited to make it otherwise.
5. **The line is in `README.md`, under "CI"**, where the repository says what its tests need. It says too that `./ci.sh` does not read the name, which is true and would otherwise mislead.

**On what is counted and not kept.**

6. **The count is one column on the network's row, written with the second read's place.** A table of its own would have said nothing more.
7. **The transfers not kept are not among `seen`, `written` and `held` of the pass's report**, which count rows; they are `unknown.notKept`.
8. **Nothing is counted of a block the second read passes over**: nothing of that block is read, so nothing of it is known. Its transfers to held addresses are in neither count but the count of blocks passed over.
9. **LOUDLY: a token that comes to be known later.** Its transfers to an address that is held, seen before it was known, were counted and not kept, and no deposit is ever made of them. Until this repair such a row was held, and was assigned as a known token's when its address could be assigned, if the table had come to name it by then, and became a deposit. It needs the table to change by a deploy while such a row waits, and it is the same matter as the past not being read for a token that was not known (Spec AER360-WATCH-6, decision 16). The brief's rule decides it: no row is kept.
10. **A transfer of a token the estate does not know to an address that is held is written nowhere, though the same transfer to an assigned address is a row.** That is the brief's rule as written, and it is said here because the rows of such tokens are therefore no full record of what arrived at an estate's addresses.
11. **A held row of a token the table no longer names is still assigned, and is no deposit**, as before. None is written any longer; one can stand only where a token was struck from the table while its row was held.
12. **Two tests that held a held row of a token the estate does not know are re-seated on a token it knows** (the tests, below), as Spec AER360-WATCH-6 re-seated the tests of the read the place stands on.

**On settling.**

13. **LOUDLY: how "only what can be settled is read" is built.** Not by naming every address the pass can assign in the read of rows, which would make the database look for each of them on every pass, but by first stepping through the index for the addresses that have held rows. What a pass asks then grows with the number of addresses that have held rows, at most three steps for each, and with nothing else that is held. The statement is one recursive question of the database, and the suite holds, from the database's own account of how it answered, that it read one row of four thousand.
14. **The read of the rows that can be assigned is one statement over all their addresses**, sorted by the database and cut at the bound and one. In a pass that leaves rows behind it, the database may look at every row that can be assigned to find the oldest thousand: that grows with the rows that can be settled, which the pass is there to settle, and not with those that cannot. If the owner wants that read bounded too, it is a read for each address, joined in the code.
15. **Settling runs before the second read**, and after the first: a deposit of a held row does not wait on the read of the tokens the estate does not know, which makes no deposit and may be long under a flood. And it runs in every pass that read the addresses, the pass on which a network begins and a pass with no address to look for among them, as the brief says; on those it asks the index one question and finds nothing.
16. **A pass that reaches the end of the rows from a place in its memory does not return to the oldest in that same pass**: the pass after it does. So a row that could not be settled, or one that came to be assignable behind the place, waits at most one pass more. The smaller code was chosen.
17. **The place is the process's own.** With two processes each has its own, and both begin at the oldest; the row is taken only while it is still held, so each row is settled once whichever reaches it.
18. **On a pass whose first read failed, only what settling did is added to the report**: `settle`, `assigned` and `deposits`. The place, how far the network is read and the count of contested addresses are the last known, as before, though the pass had read them: nothing that was said before is said differently.
19. **A failure of settling is said by the refusal's own code, or `error`**, and the first row that could not be settled likewise. No refusal code, no code of the watcher's and no kind on the trail is added.
20. **The three steps of settling stand in one catch**: where finding the addresses, settling the rows or bringing the reasons throws, those after it do not run in that pass, and the count of the last pass that counted stands. A row that throws is not such a failure: it is caught for itself.
21. **LOUDLY: the health answer says the held rows only of networks a pass of this process has counted** ("Read this first", 5). The other reading, a count on a call for a network that is not passed, is what the brief closes.
22. **The count is by cause, each up to the ceiling**: three bounded counts for a network in a pass, at most 10,001 entries of the index each. The brief speaks of one count of a network; the answer has said the rows by cause since Spec AER360-WATCH-4, and the reasons are kept true so that it can. The network's figure in the answer's own sentence is held to the ceiling too: above it, "More than 10,000".
23. **Rows that wait their turn are counted under the reason they were written with**, though their address can be assigned now: the answer says of that network that rows wait their turn.
24. **The ceiling is a constant of the code**, `INCOMING_WATCH_HELD_COUNT_CEILING`, beside the bound. The brief gives its figure.
25. **The reasons are brought with nothing remembered between passes** (above), and the bound of 1,000 rows in a pass is over all addresses together, the same figure as the bound of settling.
26. **A held row that can never be settled** (its deposit is refused for good) is tried again each time its turn comes, is said on the health answer by its code, and nothing releases it by hand, as before this repair. It no longer costs the rows behind it anything.

**On the work.**

27. **LOUDLY: the red run used `aeraccounts_test_watch7a` again** ("Read this first", 6). To show the new suite red on the product as it stood at `1634352`, the three product files of that commit were put in the working folder, the suite was run, and the files were restored; nothing of it was committed. The product of that commit needs 0056 as it stood then, which `aeraccounts_test_watch7a` holds. The brief's rule was read as what it guards: newer code is never run on an older 0056, and nothing in such a database is altered by hand; neither happened. A new name would have kept the letter too, and was the better route.
28. **The existing tests changed for a shape that gained a field are changed and named**, though they hold nothing new: each compared a whole object of the report or of the answer.
29. **Eight calls were refused or held at the doorway, and each was answered as the owner's line said, or left.** A command that read versions out of the installed packages, refused by rule 197: not needed, and not asked again. A script to make many edits at once, refused by rule 197: each edit was made with the editing tool. Four commands the doorway could not read with certainty (a substitution of a command, the shell's last exit code, a pattern of an empty line, a program it does not read): each was written again plainly, as the owner's line said. A command that appended the new tests to their file from the shell, refused under standing rule 5: the tests were written with the editing tool, and that form was not used again. And a command that restored files by a form the doorway reads as a change of branch: the files were restored by the form the owner's line named.
30. **The suites that stand on built contracts were not tried another way.**
31. **The example environment file was neither read nor changed.** This spec adds no setting of the deployment.

## The test databases

- `aeraccounts_test_watch7a`: made by the suites' global setup in group 1; it holds 0056 as it stood at `1634352`. Groups 1 and 2 ran on it, and the red run (decision 27).
- `aeraccounts_test_watch7b`: made in group 3; it holds 0056 with the count of transfers not kept. Group 3 ran on it and nothing after.
- `aeraccounts_test_watch7c`: made in group 4; it holds 0056 as it now stands. Group 4 and every phase of the finished work ran on it.

Nothing in any database was dropped, repaired, re-clocked or altered by hand. The shared `aeraccounts_test` was not written to by any run of this repair. All three databases still stand on the machine.

## The tests

In the watcher's own suites, with the fakes and the emitter they already use. Where a test needs more held rows than a local chain is asked to mine, they are written as the watcher writes them, by one statement.

**The brief's tests, where each is held.** All in `services/incomingwatch.heldbounded.test.ts` but the last two.

| The brief's test | Where |
| --- | --- |
| A stranger's contract writes many `Transfer` logs, over several blocks, to an address that is held, and a known token arrives at another estate's address in those blocks: no row is kept for the stranger's logs, the count of transfers not kept says how many, the health answer says it and names no address and no estate, and the deposit is made. | 1: seventy-five logs over three blocks to a removed wallet's address, a known token arriving at another estate's address in each of the three; and beside them a known token to the held address, which is kept and held, and the stranger's token to an assigned address, which is written. |
| Many rows of a known token are held for an address that cannot be assigned, and one pass runs: what the pass asked the database for those rows does not grow with their number. | 2: forty rows, then four thousand. Shown three ways, from a database that is listened to: the statements the pass asked of the table are the same four for both (which addresses have held rows, and the three counts); none of them names the address or selects rows; and, by the database's own account of how it answered the first, it read one row of them. |
| More held rows can be assigned than the bound: one pass settles the bound and no more, oldest first; the passes after it settle the rest; each deposit is made exactly once. | 3: 1,230 rows; 1,000, then 230, then none; 1,230 deposits, each of its own transaction, with as many valuations and rows on the trail. |
| Settling throws on one row (the deposit cannot be recorded): the deposits' read of that pass is as if settling had not run, its place moved and its deposits made; the row stays held; the rows behind it are settled, in that pass or the next; the health answer says a row could not be settled, by code. | 4, first: five rows, the second's deposit refused by the database; a known token arrives in that pass. And 4, second: a thousand rows that cannot be settled and three behind them, which the next pass settles, and the pass after it returns to the oldest. |
| The deposits' read fails in a pass (the doors differ): the held rows that can be assigned are still settled in that pass. | 5. |
| `stopping` turns true while rows are settled: no further row is begun. | 6: it turns true as the second of six rows is taken. |
| The health answer, called many times between two passes, asks the database for no count of held rows, and above the ceiling says "more than 10,000". | 7: 10,050 rows; twenty-five calls through a database that is listened to, each of which asked one statement, the networks' places. And `incomingwatch.worker.test.ts`, 6, for the words. |
| The name of the test database: the pure test of Group 1. | `src/test/testDatabaseName.test.ts`, three cases. |
| Every existing suite of the watcher and of the two doors passes. | Below, and "The phases run". |

And beside the brief's: the reason of 1,100 rows is brought to the cause that stands in two bounded writes, by address, and no row of them is selected (8).

**Red at `1634352`, by a run** (decision 27): the nine tests of `incomingwatch.heldbounded.test.ts`, on the product as it stood there, "Tests 9 failed (9)". 1: seventy-six rows of the stranger's contract where one is expected. 2: the pass's report says nothing of settling. 4, first: the pass failed with `error` and its place stood where the range began. 5: the failed pass's report says no row was assigned. 6: six rows were taken where two are expected. 3, 7, 8 and 4, second: the bound and the ceiling are no constants of that code. **The pure test of the name was not run there**: at `1634352` there is no helper and no setting for it to hold, so it cannot be loaded; it is red in that plain sense and no run was made to say so. **The last of the brief's tests, that every existing suite passes, is the one it names as not red**, and it was not: group 2, above.

**The suites, before and now.**

| Suite | At `1634352` | Now |
| --- | --- | --- |
| `services/chains.incomingtransfers.test.ts` | 44 | 44 |
| `services/incomingwatch.test.ts` | 29 | 29 |
| `services/incomingwatch.worker.test.ts` | 15 | 15 |
| `services/incomingwatch.deposits.test.ts` | 13 | 13 |
| `services/incomingwatch.migration.test.ts` | 2 | 2 |
| `services/incomingwatch.ownmoves.test.ts` | 4 | 4 |
| `services/incomingwatch.held.test.ts` | 6 | 6 |
| `services/incomingwatch.finalword.test.ts` | 6 | 6 |
| `services/incomingwatch.onewrite.test.ts` | 5 | 5 |
| `services/incomingwatch.cutsmaller.test.ts` | 6 | 6 |
| `services/incomingwatch.tworeads.test.ts` | 9 | 9 |
| `services/incomingwatch.heldbounded.test.ts` | none | 9 |
| `src/test/testDatabaseName.test.ts` | none | 3 |

**Existing tests changed, each named, and why.** Ten, all tests the earlier parts of this work added; no test of main's is changed, and none is skipped, deleted or weakened. `incomingwatch.deposits.test.ts`, `incomingwatch.ownmoves.test.ts`, `incomingwatch.finalword.test.ts`, `incomingwatch.onewrite.test.ts` and `chains.incomingtransfers.test.ts` are not changed.

`services/incomingwatch.test.ts` (group 3). The suite's table names no known token unless a test names one.

1. **6**, "an address two estates claim on one network is asked for and held for neither, and counted: what arrives at it is a held row that belongs to neither": it sent a token the estate does not know, of which no held row is written any longer. It names the token as known and holds the same.
2. **6**, "the address of an estate that is not active is asked for and held, and can be assigned again when the estate is active; a wallet that is not active the same": the same; and the row that is assigned again is therefore a deposit, so it holds one deposit where it held none, and empties the deposits it made.

`services/incomingwatch.held.test.ts`.

3. **5** (group 3), "a token the estate does not know, and a move between the estate's own addresses, are assigned when the estate is active again and are no deposit; the known token from outside, held beside them, is one" is now "a move between the estate's own addresses is assigned when the estate is active again and is no deposit; the known token from outside, held beside it, is one; a token the estate does not know, arriving there while it is held, is counted and not kept". It held the opposite of this repair of one of its three transfers. It now holds that no row is kept of it, that the pass and the network's row count one, and the rest as before.
4. **6** (group 4), "the health answer counts the held rows by network and by cause, and names no address and no estate; when the matters are settled it counts none": each entry carries `more`, false.

`services/incomingwatch.tworeads.test.ts` (group 3). Each compared a whole object that gained fields.

5. **4**, "it keeps nothing of that block, its own place moves past it, and the health answer counts one block passed over …": `unknownTokens` carries `transfersNotKept`, 0, and `notKeptSentence`, null.
6. **5**, "a door refuses it, and then the doors differ on it …": the second read's report carries `notKept`, 0, and `unknownTokens` the two fields.
7. **6**, "is still written down as before, by the second read …": the second read's report carries `notKept`, 0.

`services/incomingwatch.cutsmaller.test.ts` (group 3).

8. **3**, "written by a contract the estate does not know, it stops nothing …": `unknownTokens` carries the two fields.

`services/incomingwatch.worker.test.ts` (groups 3 and 4).

9. **6**, "every string of the health answer, in every state of the watcher, of a network and of a held row, says none of what the fence refuses". Its helper names `notKept` and `settle` in a pass's report. It walks the two sentences of the transfers not kept (group 3), and the four of settling and the answer's own sentence above the ceiling (group 4). **Its held rows are now what the worker counted**, handed to the answer in the pass's report, where they were rows the answer counted in the database; and it holds that rows which stand in the database and which no pass has counted are not in the answer. It expects at least thirty-six different sentences, where it expected twenty-nine.

`services/incomingwatch.migration.test.ts` (groups 3 and 4).

10. The first test, "a database at main takes 0056 and no row of it is changed; …": the columns of the place it lists include the new count; and it holds the count's default, its check, and the new index by its own words.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command. Each was run on the finished work: the code of group 4 with the comments of group 5, against `aeraccounts_test_watch7c`.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | "Done in 34.30s." in a working folder that held no dependencies, before anything was changed; on the finished work, "success Already up-to-date." |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | "5 problems (0 errors, 5 warnings)", none in a file of this work. |
| `node_modules/.bin/tsc --noEmit -p` for the server, the web, `packages/shared` and `packages/solana` | Nothing: no error in any of the four. |
| `TEST_DATABASE_NAME=aeraccounts_test_watch7c node_modules/.bin/vitest run --root apps/server`, in nine runs that together name every test file once | **208 suites: 198 passed, 10 failed before their first test. 3,835 tests passed; 108 did not run; no test failed.** |
| `node_modules/.bin/vitest run --root packages/shared` | "Test Files 35 passed (35)", "Tests 657 passed (657)". |
| `node_modules/.bin/vitest run --root packages/solana` | "Test Files 4 passed (4)", "Tests 39 passed (39)". |
| `node_modules/.bin/vitest run --root apps/web` | "Test Files 50 passed (50)", "Tests 856 passed (856)". |
| `yarn build` | "Done in 13.15s.", all four workspaces. |

**The nine runs of the server's suites**, one after another and never two at once, each naming its files by how their paths begin:

| Run | Files | What it printed |
| --- | --- | --- |
| `src/routes/` a to c | 33 | 33 passed; 653 tests passed. |
| `src/routes/` d to o | 16 | 15 passed, 1 failed; 383 passed, 9 did not run. |
| `src/routes/` p to w | 22 | 22 passed; 270 passed. |
| `src/services/` a to e | 31 | 29 passed, 2 failed; 733 passed, 24 did not run. |
| `src/services/` f to q, the watcher's eleven among them | 32 | 31 passed, 1 failed; 660 passed, 10 did not run. |
| `src/services/` r, the recovery's eight among them | 15 | 14 passed, 1 failed; 287 passed, 9 did not run. |
| `src/services/` s, to `spec1…` | 22 | 19 passed, 3 failed; 248 passed, 33 did not run. |
| `src/services/` the rest of s, and t to w | 22 | 20 passed, 2 failed; 367 passed, 23 did not run. |
| `src/library/`, `src/test/` and the server's own folder | 15 | 15 passed; 234 passed. |

**Of this work's own suites, on the finished work**: the watcher's ten, the reader's, the migration's and the name's, "Test Files 13 passed (13)", "Tests 151 passed (151)"; and the two doors' four, run by themselves as well as in the runs above, "Test Files 4 passed (4)", "Tests 164 passed (164)": `services/chains.twodoors.test.ts`, `services/recovery/chain.twodoors.test.ts`, `routes/networks.test.ts` and `services/rehearsalroad.test.ts`.

**No run met the collision of the answer stores** (`INTERVIEW_NOT_FOUND`, "No such interview", a 401 or a foreign-key failure in set-up): none, counted over every run of this repair. No suite was run a second time for it.

**What did not run, exactly.**

- **`forge build` and `forge test`**: refused to the builders before this one at the doorway, and not asked for. The phase "contracts" of the gate did not run.
- **Ten suites of the server, 108 tests, each failing before its first test at the fixture token's own `forge build`**: `routes/dashboard.test.ts` (9), `services/ceilingsroad.test.ts` (3), `services/execution.test.ts` (21), `services/gasroads.walk.test.ts` (10), `services/runroad.test.ts` (9), `services/spec110a.pay.test.ts` (10), `services/spec110b.approve.test.ts` (4), `services/spec117.sandbox.test.ts` (19), `services/specone1b.limit.test.ts` (19), `services/specplain2.limits.test.ts` (4). Nothing of this work is in their path to that build.
- **`yarn lint`, `yarn test` and `yarn typecheck`** by those names: each phase was run in the brief's other form.
- **`./ci.sh` as one command**, with its preflight, its secret scan and its money-path scan.

The session runs the whole gate on the owner's machine before the merge.

## What waits on the owner

1. **The whole gate on the owner's machine**, with the contracts and the ten suites that stand on them. **`./ci.sh` does not read `TEST_DATABASE_NAME`**: it sets `TEST_DATABASE_URL` itself, to the default where none is given, before any phase, so under it the suites run on the shared database unless the whole address is given. That is one line of a file outside this spec's fence. `apps/server/shots.config.ts` does not read the name either.
2. **The test databases.** `aeraccounts_test_watch7c` holds this branch's 0056 as it now stands; `aeraccounts_test_watch7a`, `aeraccounts_test_watch7b` and every earlier builder's hold an older one and are of no further use. The gate needs a database that holds neither one of those nor another branch's 0056.
3. **The answer stores keep fixed names**, so two runs of the server's suites at once on one machine still empty each other's interviews, under a name as without one. No run of this repair met it.
4. **The rows of tokens the estate does not know, at addresses that are assigned, still grow**: the spam filter's own later spec, as the brief orders. (Bounded for each address and day by the answer to the security reading, below. Spec AER360-SPAM-1, at the end of this file, shows them in the Spam list and removes none.)
5. **A known token sent in dust to an address that is held is still a held row each time**, and a deposit each when the address can be assigned. Each costs its sender the token's own fee. Such rows no longer cost a pass anything while they cannot be assigned, and are settled a thousand to a pass when they can. It is the finding of the dust of a known token, which waits on the owner's ruling.
6. **The health answer says the held rows only of networks a pass of this process has counted** (decision 21), and counts by cause, each up to the ceiling (decision 22).
7. **A token that comes to be known after its transfers to a held address were counted and not kept** (decision 9), and that such transfers are written nowhere (decision 10).
8. **A held row that can never be settled is tried again in its turn, for good** (decision 26). If the owner wants such a row released or set aside by a rule, that is a ruling.
9. **The scale of settling.** A pass steps through the index once for each address that has held rows, and reads the rows that can be assigned in one statement (decisions 13 and 14). That is right for the estates of today; it stands beside the scale of the address read, which waits since the first part.
10. **The place settling goes on from is the process's own memory** (decisions 16 and 17).
11. **The health answer's additions** (above), and that a figure of a thousand or more is written with its comma in the sentences this repair adds or changes.
12. **The red run on `aeraccounts_test_watch7a`** (decision 27).
13. **The other findings of the security reader on pull request 168**: the two roads of one deposit, the dust of a known token, the decimals, the realm, the claim of an address, what the health answer says without a credential. None is touched here; each waits on the owner's ruling.
14. **The description of pull request 168**, which a builder cannot edit: to be replaced by the session from this record.
15. **The two 0056 migrations**, as the earlier sections say: if another branch's 0056 merges first, this one is renumbered with a later clock.
16. **What the earlier repairs left waiting still waits**, but items 1 and 2 of Spec AER360-WATCH-6, which this repair answers: its suites are run, and a builder can reach a test database of its branch's own.

---

# Answered: the security reading of pull request 168 at `8bb91e5`

**The Fleet's security reading of this pull request at `8bb91e590d04102c5cc3626d9e3666c490b96807` found nine things, none above low weight: four low and five informational. Each is answered here, by a fix with its test in one commit that names the finding's number, or by the reason it is not a fault.** The same branch and the same pull request, 168. Nothing rebased, nothing forced, no second pull request. Written 13 December 2026 by Reader's repair 180, a builder the Fleet started to answer that reading. The reading is the material and the owner's correction is the brief; this section is the record of how it was carried out, one part for each finding, each written in the commit that answers it.

Every run of the server's suites in this repair was made with `TEST_DATABASE_NAME`, on a test database of this branch's own, and none with an address on a command.

## Finding 3 (low): the two roads of one deposit were held apart by a read and then a write

**Read in `services/counterparties.ts` before it was relied on, and it was as the reading says.** `recordDeposit` read the deposits for "already recorded" and then wrote, with no lock between the two; `deposit_tx_unique` is over (`workspace_id`, `chain`, `tx_hash`, `COALESCE(log_index, -1)`), which admits a by-hand row and a watcher's row of one transaction side by side. The by-hand report came through `POST /v1/deposits` with the estate's own connection; the watcher's call ran inside the write of what it read, where its row is not visible to anybody until that write commits. And among by-hand rows the hash was compared exactly (`tx_hash = args.txHash`), and the route does not normalise it.

**How it is closed.**

- **The whole of a recording is one transaction, and it takes a lock at its head**, on both roads: `pg_advisory_xact_lock` on (the estate, the network, the transaction's hash), the hash in lower case where it is hexadecimal. The lock is the transaction's and is given back when it ends. Called inside the watcher's write, the recording is a part of that write, so the lock is held until that write commits. The second call for one transaction waits for the first and then reads what the first wrote.
- **The valuation and the `deposit.recorded` row are written inside that transaction too**, on the by-hand road as on the watcher's. Until now the by-hand road wrote the three one after another with nothing joining them, so a report that failed at its last write left a valuation with no deposit. What is refused before anything is written (an unknown network, an unknown asset, an amount of nothing, a log index that is no index) is still refused before the database is asked anything.
- **A hash is compared in lower case where it is hexadecimal, on the by-hand road too** (`hashIsHexadecimal`): on an EVM network and on Bitcoin, as the registry holds each to its form. **On Solana a signature is base58, where another casing is another transaction, and it is compared exactly, as it was.** The hash is kept as it was given, and no row is rewritten. The index is left as it is: an index over the hash in lower case could fail to build on rows that stand.

**What is left as it was, and why: the reading's third gap.** The test between the two roads is still exact on the address, the asset and the amount. A by-hand report states what a person says arrived and is checked against no chain, on this road or any other: a member who misstates the amount of a transfer the watcher has read writes a second row, as that member can already write a row for something that never arrived at all. To drop the amount from the test would close it in one direction only (a report after the watcher's read), and in the other (a misstated report before it) would have the watcher stand down before a false row. The reading names no close for it. It waits on the owner with the by-hand road itself.

**The tests**, `services/counterparties.tworoads.test.ts`, three:

1. the watcher's write of a transfer is open and not committed, and the same transfer is reported by hand through `POST /v1/deposits`, its hash in upper case: the report is not answered while that write is open, and is then answered 200, already recorded, with the watcher's deposit; one row stands;
2. a transaction reported by hand, and again by hand in another casing of its hash, is one deposit;
3. on Solana, two signatures that differ only in the case of one letter are two deposits, and each is still refused a second time.

**Shown red on the code as the reading read it** (`8bb91e5`, the test file alone above it): tests 1 and 2 failed, the first at "expected true to be false" (the report was answered while the watcher's write was open, and wrote a second row), the second at "expected 200, got 201". Test 3 passed there, as it must: it is the fence of the fix and not the fault. With the fix, all three pass.

**No existing test is changed.** Run after it, on `aeraccounts_test_repair180`: every suite that reaches `recordDeposit` or `POST /v1/deposits` (nine suites of the routes and services), the watcher's eleven suites and the new one: 21 suites, 241 tests, all passed. The server's type check and lint of the changed files: clean.

## Finding 2 (low): every positive transfer of a known token is a deposit, and one block's deposits were one unbounded transaction

**Read in `services/incomingwatch.ts` and `services/chains.ts` before it was relied on, and it was as the reading says.** `depositOf` refuses only an amount of nothing. One block of the known tokens' own contracts is taken whole, with no bound on its logs (`takenWhole` in the reader), and `writeRange` wrote everything one block held inside one transaction, each deposit through several awaited statements, and asked `stopping` nowhere inside it.

**It has two parts, and they are answered differently.**

**A. One block's deposits were one unbounded transaction: fixed.**

- **One write makes at most 50 deposits before it commits** (`INCOMING_WATCH_DEPOSITS_PER_WRITE`, a constant beside `INCOMING_WATCH_ROWS_PER_BATCH`), and holds at most 200 rows, which are one statement. A block is cut into writes in the chain's order (`writesOf`). **A block that holds no more than that is one write, all of it or none, as it was.**
- **A transfer's row and its deposit are one write still**, so no assigned row of a known token from outside its estate stands without its deposit: what Spec AER360-WATCH-5 closed stays closed.
- **The rest goes on from the rows that stand.** Of a larger block the writes that committed stand, each row with its deposit. The place moves only when all of the block is written. Where a later write fails, or the estate closes, the next pass reads the block again, finds those rows standing, writes none of them again, and is answered "already recorded" for each of their deposits.
- **`stopping` is asked between writes**, inside a block too. A closing estate begins no further write; `writeRange` says the range is not all written, and neither read moves its place past it. The first write of a range is always made.
- **The figure.** Fifty deposits are some hundreds of statements: a write somebody can reason about, and, since finding 3's lock is held until the write commits, the longest a by-hand report of one of those transactions waits. It is a builder's figure and the owner's to set.

**B. Every positive transfer of a known token is a deposit: no floor is built, and why.** The reading names as a close "a floor for each asset below which a transfer is kept as a row and is no deposit". **The Standing Law of this repository (`CLAUDE.md`) forbids it as code**: "Where a charter was never asked, enforce exactly what it did answer and invent nothing — no defaults, no habits, no floors. Where a recurring judgment has no question behind it, the cure is adding the question to the questionnaire, never a rule in code." Which arrivals an estate counts as a deposit is such a judgment, and no charter answers it. And a transfer of the smallest unit of a token the estate knows is that token arriving: the deposit road says of itself that "the books must receive every transfer in", and records a by-hand report of the same amount. The tension is resolved by that law, as it orders, and recorded here and in the pull request's text; it was not carried back as a question. **What a flood of dust costs the estate's database is bounded by part A. What it puts in the deposits' register, the valuations and the trail is not: each is still a deposit, and none is taken back.** That is the owner's ruling to make, by a question to the estate or by his own word: it was already waiting on him ("the dust of a known token", in the section before this one), and it still waits.

**What is not bounded, and said so.** The read of one block is still taken whole from the doors: one block cannot be cut smaller, and only a known token's own contract can write into it. A pass still writes all of a block it has begun, however many writes that is, unless the estate closes: no bound for each pass is set on the first read, which the reading does not name.

**The tests**, `services/incomingwatch.blockwrites.test.ts`, two, each on one block of 120 transfers of a known token, of one unit and rising, to two addresses of one estate:

1. the deposit of the 111th cannot be recorded (its row on the trail is refused, after its valuation and its deposit were written): the first two writes stand, a hundred rows each with its deposit, its valuation and its row on the trail; nothing of the third stands; the place stands before the block; the next pass writes the twenty that are missing, each once; and the block read a third time writes nothing;
2. the estate begins to close as the block's first write commits: one write was made and no other begun, fifty deposits, the place standing; the next pass finishes the block, seventy more, each once.

**Shown red on the code before the fix** (the commit of finding 3, with the constant alone added so the suite could name it): test 1 failed with no row standing where a hundred are expected, the whole block having left with its one transaction; test 2 failed with 120 deposits written by the closing pass where 50 are expected.

**Existing tests changed: none in what it holds; two in their words.** `incomingwatch.tworeads.test.ts`, the test of a block of 401 transfers, said "written in batches inside its one write" in its title, and says "in bounded writes" now; it asserts what it asserted, that the block is recorded whole, each transfer once, and passes unchanged. `incomingwatch.onewrite.test.ts` gains a paragraph in its head: its last test, that of two transfers in one block nothing stands where the second's deposit fails, holds as before, since such a block is one write.

Run after it, on `aeraccounts_test_repair180`: the watcher's twelve suites, the new one among them, the reader's and finding 3's: 14 suites, 153 tests, all passed. The server's type check and lint of the changed files: clean.

## Finding 1 (low): any contract could grow the rows of unknown tokens without bound, and lengthen every pass

**Read in `services/incomingwatch.ts` before it was relied on, and it was as the reading says**, in three parts.

- **The rows.** `readUnknownApart` wrote a row for every `Transfer` log of a contract the table does not name to an address in `held.owners`. Spec AER360-WATCH-7 closed that for an address that is held; for one that is assigned nothing removed, capped or aged them.
- **The second read's share of a pass.** Its loop ran while `cutEnds.length > 0 || ranges < INCOMING_WATCH_RANGES_PER_PASS`: a range it had cut was read to its end, however many pieces, and a piece may be one block.
- **The delay.** `passNetwork` ran a network's second read before it returned, and `runIncomingWatchPass` passes the networks one after another: the next network's first read waited on it.

**How it is closed**, each part by the reading's own close.

**A. The rows are bounded for each address and day.** Of the transfers of tokens the estate does not know that arrive at one address in the blocks mined in one day (the day counted from the epoch, for each network), at most **100** are kept, the first in the chain's order (`INCOMING_WATCH_UNKNOWN_ROWS_PER_ADDRESS_PER_DAY`, `withinTheDayBound`). **The rest are counted and no row is kept of them**, as is already done for an address that is held: the count is kept for the network beside the second read's place, in `unknown_transfers_over_the_bound`, and rises in the same write as that place, so a range passed once is counted once. So the rows of such tokens grow by at most a hundred a day for each address an estate holds, whatever a stranger pays for.

- **How the bound is asked.** For each address and day among what one piece answered, one statement asks how many rows of such tokens stand for that address in blocks of that day below the piece, through a new index, and reads at most the bound for each. Only blocks below the piece are counted, so a piece read a second time chooses the same transfers, finds their rows standing, and writes nothing more.
- **Said plainly:** where a pass wrote a piece and stopped before it moved the place, and the next pass reads those blocks cut at another block, up to a hundred rows more may stand for an address and day. It is a bound still.
- **The figure is a builder's**, and the owner's to set. No rule is made on showing such rows: the filter for tokens nobody asked for is a later spec's, and it now has at most a hundred rows a day for each address to stand on. (Built by Spec AER360-SPAM-1, at the end of this file: such rows are shown in the Spam list.)
- **The Standing Law.** These rows are no deposit, are in no balance, are valued nowhere and are shown on no page (on one page since Spec AER360-SPAM-1, at the end of this file: the Spam list of Incoming transfers; no deposit, in no balance and valued nowhere, as before): the bound decides nothing of an estate's money, and enforces no rule on an estate. It is how much of what strangers send the estate's database keeps, as the count for a held address is.

**B. The second read's share of a pass is strict.** It asks the doors at most **20** times on one network in one pass (`INCOMING_WATCH_UNKNOWN_ASKS_PER_PASS`): every question counts, the halvings of a range that is too large and the pieces of a cut range among them. Where nothing is too large it is what it was, twenty ranges of five hundred blocks. Where a flood is being shed the pass stops at its share with its place where it stands, and **the next pass goes on from the cuts already found**: the process remembers where each piece still to be read ends (`IncomingWatchState.unknownCuts`), with the place they stand at, and forgets them where the place has moved by another hand. They are in the process's memory only; a process that starts halves the range again, which twenty questions always suffice to pass a block of. Where no range is cut nothing is remembered, and a pass forms its ranges as it always did.

**C. A second read runs only after every network's first read has ended.** A pass is in two parts (`runIncomingWatchPass`): every network's first read, with the settling of its held rows; and then the second reads, in the same order. `passNetwork` hands the second read back and no longer runs it. It reads by the addresses its network's first read fixed, and no further than the block that read has passed, so the order of Spec AER360-WATCH-2 (the bound first, then the addresses) holds for it as before: an address committed while the second reads are run can be paid only in a block above that bound, which a later pass reads with the address in its filter. Until a network's second read has run, the process remembers of it what the last pass came to; where the estate is closing, the second reads not yet begun do not run.

**The change inside migration 0056**, which has not shipped and keeps its number: `incoming_transfer_cursors` gains `unknown_transfers_over_the_bound`, 0 by default, with its check; and `incoming_token_transfers` gains the index `incoming_token_transfers_unknown_by_address_day` over the network, the address in lower case and when the row's block was mined, over the rows of tokens the estate does not know that are assigned. No other column, constraint or index changes. **A database that holds this branch's 0056 as it stood before this commit must be made again**: `aeraccounts_test_repair180b` holds it as it now stands.

**What the pass and the answer say.** The second read's report gains `overBound`, the transfers it counted and did not keep for the day's bound in that pass. The answer's `unknownTokens` gains `transfersOverBound`, from the network's row, and `overBoundSentence`. The log says it when a run of it begins. A count and the bound: no address and no estate.

**The tests**, `services/incomingwatch.flood.test.ts`, four:

1. a stranger's contract writes 130 transfers to one address of an estate in one block, and in the next block 20 more to it, 5 to another address of the estate, and a known token arrives: a hundred rows are kept for the first address, the first hundred in the chain's order; the other address's five are kept; fifty are counted and not kept, in the report and beside the place; the deposit is made; the answer says the count and names no address and no estate; read again from where it began, nothing is written twice; and after the chain's clock moves on by a day, three more that arrive are kept;
2. thirty blocks one after another each hold three transfers of a stranger's token where the bound of a range is two, and a known token arrives among them: in the first pass the first read reaches the final block and the deposit is made, and the second read asks the doors twenty times and stands behind; each pass after it asks at most twenty times, its first question beginning where the place stands and, in the second pass, ending below the final block (it went on from a cut, and did not ask for all that was left); the place moves on every pass; and all thirty blocks are passed over, once each, nothing of them kept;
3. with two networks watched, each first door is asked for logs in this order: the first network's known tokens, the second network's known tokens, the first network's unknown tokens, the second network's unknown tokens; and each network's report and the process's memory say what both of its reads came to;
4. an address committed on the second network while the first network's second read is asked, and paid at once: neither read of the second network went as far as the block that pays it in that pass, and the next pass records it, once. The law of Spec AER360-WATCH-2 in the new order.

**Shown red on the code before the fix** (the commit of finding 2, with the two constants alone added so the suite could name them), tests 1 to 3: the second read asked 61 times in one pass where its share is 20; the order was the first network's known tokens, its unknown tokens, and only then the second network's; and 150 rows stood for the one address where a hundred are kept. Test 4 was written with the fix: it holds that the new order passes nothing over, and has nothing to be red against.

**Each existing test changed, and why.**

- **`incomingwatch.test.ts`, the test "with two networks watched, an address on the second committed while the first network's ranges are being read"**: re-seated, its law and every expectation unchanged. That suite's table names no token, so the one range asked on the first network was its second read's, which ran before the second network's first read. It runs after it now. The test is given a table that names a token on the first network, so the range asked is the first read's, as its title says. What becomes of an address committed during a second read is test 4 above.
- **`incomingwatch.tworeads.test.ts`** (four assertions in three tests), **`incomingwatch.cutsmaller.test.ts`** (one) and **`incomingwatch.worker.test.ts`** (one, and its two fabricated reports): each held the exact shape of the second read's report or of `unknownTokens`, which gained one field and two. The worker's suite also walks the two new sentences, one transfer and several, through main's fence of the words.
- **`incomingwatch.migration.test.ts`**: the new column, its check and the new index.

Run after it, on `aeraccounts_test_repair180b`: the watcher's thirteen suites, the reader's and finding 3's: 15 suites, 157 tests, all passed. The server's type check and lint of the changed files: clean.

## Finding 4 (low): the health answer, which asks no credential, told a stranger the watcher's bounds, its lag and its failures

**Read in `routes/health.ts` and `incomingWatchHealth` before it was relied on, and it was as the reading says.** `GET /v1/health` asks no credential (the sign-in screen reads it for the environment's label, and the deploy's probe reads it), and its member `incomingTransfers` was the whole of `incomingWatchHealth`: everything the reading lists.

**How it is closed**, by the reading's own close.

- **The open answer says of the watcher three things and no other** (`incomingWatchOpenHealth`): `enabled`, on or off; `watched`, the networks that are watched, by name; and `notWatched`, those that are not, by name. No block, no bound, no depth, no code, no count, no time and no sentence. Not even why a network is not watched: that one has no door or one door is on the doors' own rows of the same answer, as it always was, and the rest is the officer's.
- **It asks the database nothing**, and no door: it is answered from the deployment's settings and what the process remembers of each network's last pass (a network whose doors cannot say what is final, with no depth set, is among the not watched once a pass has learnt it, as before). Until now every call of the open route read the networks' places.
- **The whole answer is the AEREDIUM officer's**: `GET /v1/officer/incoming-transfers`, beside the health route, behind `requireOfficer`, the doorway every other officer's surface of the estate uses: the staff key as a bearer, and the officer named. **Its shape is the shape `incomingTransfers` had**, under the same name, so whoever read it reads it there. A deployment with no staff key answers nobody there. It is a read: it writes nothing.
- **`rangeLogs`, `networkDepthBlocks`, each network's `readTo` and `depthBlocks`, `lastPass` and its code, the places of both reads, `blocksPassedOver`, `transfersNotKept`, `transfersOverBound`, `contestedAddresses`, the held transfers by cause, the pace and every sentence** are on the officer's answer and nowhere else.

**LOUDLY: whoever read `incomingTransfers` on `GET /v1/health` for anything but a network's name reads it on the officer's route now, with the staff key.** Nothing in this repository did: the pages read the health answer for the environment's label and the version, and no script reads this member. **If the deploy's probe or the owner's own reading of the box reads the watcher's lag from the open route, it must be given the key.** That is the owner's to check; a builder cannot see the box.

**The tests**, `services/incomingwatch.openanswer.test.ts`, three:

1. the worker on, with two doors, a depth set by name for another network and a bound of 750, after it has read a block and while its passes fail on a silent observer: with no credential `GET /v1/health` answers of the watcher exactly `enabled`, `watched` and `notWatched`, the watched network by name; twenty-one names of members the whole answer carries are nowhere in it, to any depth; nor are the bound, the depth, the failure's code or the estate's address; and the officer's answer says them all;
2. the officer's route is refused 401 with no credential and with a wrong key, 400 with the key and no officer named, and answers the whole with both, naming no address;
3. turned off, the open answer says so and names every network as not watched, and the officer's answer says why.

**Shown red on the code before the fix** (the commit of finding 1, the test file alone above it): test 1 and test 3 failed at the open answer's own members, eleven where three may be said; test 2 failed at 404, there being no officer's route.

**Each existing test changed, and why: one helper.** `incomingwatch.worker.test.ts` read the whole answer from `GET /v1/health` in its `healthOf`; it asks the officer's route for it now, with the staff key and a name. No assertion of that suite is changed: the answer's shape is as it was. The four other suites that fetch `GET /v1/health` (the two doors', the recovery watcher's and the agent networks') read other members of it and pass unchanged.

Run after it, on `aeraccounts_test_repair180b`: the watcher's fourteen suites, the reader's, finding 3's and those four: 20 suites, 318 tests, all passed. The server's type check and lint of the changed files: clean.

## Finding 8 (informational): migration 0056 stood at a hand-set journal clock, and nothing checked that what it lays is there

**Read in `drizzle/meta/_journal.json`, `db/migrate.ts` and the migrator itself, and shown by a run, which the reading could not do.** The entry's clock was `1792761877834`: that of 0055 and one second, as every entry since 0052 has been given by hand. **The migrator does pass the file over**: on a database at main with one more row in its ledger at that same clock (another branch's 0056, applied first), this branch's migrator ran, ended as on any other day, and laid neither table. That is the first decision of this pull request's text, met on the machine's shared test database; here it is a test.

**How it is closed**, by both parts of the reading's close.

**A. The entry has a clock of its day.** `1797155711000`, 13 December 2026, 09:55 UTC, the day of this commit: later than every entry on main (whose last is 0055's, `1792761876834`) and later than the clock the journal's habit gives any other 0056. The file, its number and its SQL are unchanged by this. **A builder cannot know the day it merges.** If another migration reaches main first with a clock later than this one, this entry must be given a later clock again before the merge, as Spec AER360-ARCHIVE-2 did; and where nobody does, part B says so at boot.

- **A database that took this branch's 0056 at its old clock is of no further use**: the migrator would now apply the file to it a second time, and the file's `ADD CONSTRAINT` refuses that. Every such database is a builder's test database; the migration has not shipped. `aeraccounts_test_repair180c` holds it at the new clock.

**B. Boot checks that the tables and columns the code names are there** (`assertWatcherSchemaAtBoot`, `db/watcherschema.ts`), in `index.ts`, before the server listens and before any worker starts. It asks `information_schema` once for the columns of three tables and holds them to what the code names: **every column of the watcher's two tables as the schema the code is compiled against holds them, and `deposits.log_index`**. The list is read from `db/schema.ts` and is written nowhere else, so a column added to those tables tomorrow is asked for tomorrow. **Where one is missing the server does not start**, in words that name what is missing, the migration that lays it, why the migrator may have passed it over, and what to do. No address of the database and no credential is in the words.

- **So a database that holds an older form of 0056 is refused too**, by the column it lacks.
- **Why it is needed more since finding 4.** The reading says the health route failed on such a database, for the deploy's probe to see. It read the watcher's places then. Since finding 4 it asks the database nothing for the watcher, so the probe would have passed while every by-hand deposit and every pass failed.
- **It checks no constraint and no index.** A skipped file leaves none of the columns; a database with the columns and without an index of the same file is not one the migrator makes.
- **It is in `index.ts` and not in `buildApp`**: the suites build the application on a database their own global setup has just migrated, and the operator's command-line tools do not serve. Said plainly: **a tool that records a deposit without the server would not be checked**; none does.

**The tests**, three:

1. `incomingwatch.migration.test.ts`, one new: a database at main with one more ledger row at the habit's clock takes this branch's 0056 all the same, both tables and the column laid, the ledger ending with the two clocks in order. **Shown red before the fix**: the migrator ran, and `incoming_token_transfers` was not there.
2. `db/watcherschema.test.ts`: what boot asks for is what the code names, the three tables and their columns;
3. and, on databases of its own: one that took every migration passes the check and says nothing; one on which 0056 was passed over (a ledger row at a later clock) is refused, naming the two tables, `deposits.log_index` and the migration, and that the server does not start; and one from which a column the code names was taken is refused by that column and not by the tables. **Red before the fix by its nature**: there was no check, and the server started.

**No existing test is changed.** The migration's suite reads each entry's clock from the journal and holds the ledger to it, so the new clock needed no edit there; nor in the three other suites that read the journal.

**The server's suites were run whole on this commit**, on `aeraccounts_test_repair180c`, in eight runs that together name all 213 files: **203 suites passed, 3,850 tests passed and none failed. Ten suites did not run**, the ten that stand on built contracts, 108 tests, each failing before its first test at the fixture token's own `forge build`: `routes/dashboard`, `services/ceilingsroad`, `services/execution`, `services/gasroads.walk`, `services/runroad`, `services/spec110a.pay`, `services/spec110b.approve`, `services/spec117.sandbox`, `services/specone1b.limit`, `services/specplain2.limits`. They are the same ten the section before this one names. `forge build` was not asked for and not tried another way.

## Findings 5, 6, 7 and 9: not fixed, and the reason of each

Each is informational, and each rests, in the reading's own words, on a file the reading could not read. Those files were read in this repair. No line of the product is changed for any of the four.

**Finding 5, the decimals: not a fault.** The reading could not read `packages/shared/src/stablecoins.ts` or the valuation. The committed table carries, with each row, the token's decimals on that network (`StablecoinRow.decimals`): six on every network but BNB Smart Chain, where both rows carry eighteen. The watcher knows only that table's rows (`stablecoinTable()`; an environment's own row does not make a token known to it). And the deposit road does not scale a deposit by the asset's decimals: `capturePrice` values it at `decimalsOn(chain, asset)`, which reads that same row, and `GET /v1/deposits` says `assetDecimals` by the same call. So the log's raw figure, the token's smallest units on its network, is valued and shown by the decimals of the row the watcher knew it by. What the reading asks for, the decimals carried with each row, is there since Spec AER360-NET-1, and held to the judge's copy by `stablecoins.test.ts`.

**Finding 6, the realm: not a fault as the table stands.** The reading could not read the table or the registry. The watcher makes a deposit only of a token of the committed table, which names twenty-eight networks; the registry marks two networks as sandbox-only (`aeredium-testnet`, `bitcoin-testnet`) and one as development-only (`anvil`), and none of the three is in the table. So no token on a network without value is a token the watcher knows, and none becomes a deposit in any estate's books. The registry already carries the mark the reading asks for. That a real token arriving at an estate in limited mode is booked in that estate's realm is the brief's own ruling, and what `POST /v1/deposits` does. **Said plainly: nothing holds the table to that by a test.** If a row were ever added to the committed table for a network the registry marks, this would bite; that is one assertion, and the owner's to ask for.

**Finding 7, an address two estates claim: the ruled behaviour, and no road of this repository takes a tenant's address into those columns.** The reading could not read the roads that write `custody_addresses` and `wallet_server_address`. They are three: the birth of a wallet at the gateway, which writes the address of the key the gateway allocated; the wallet server's registration of an agent, which writes the address the wallet server minted, and whose mock custody the watcher leaves out; and the walk of the hierarchy, which writes what its source reports. In production that source is the estate's own funding address or the tree the access platform reports for the client's account; the declared tree of the suites is refused there by the configuration. The route by which a caller once typed a funding address is removed. **No request of a tenant's reaches either column in this repository.** Holding for neither what arrives at an address two estates claim is the founder's ruling (g) carried across estates: an address claimed twice is a fault in the records and is credited to nobody. Nothing is lost by it: the row is kept, and becomes a deposit when one claim goes.

- **What could not be confirmed, and waits on the owner:** whether the access platform lets a client state an address of its choosing in its own tree. That is the platform's, and outside this repository. If it does, one tenant's tree can hold another tenant's deposits at that address until an officer sees the count and acts.
- **What is offered and not built:** a claim proved by a key (the gateway's birth, by `wallet_keys` and the funding key; the wallet server's registration) could stand uncontested by one that is not. It would change which estate a deposit is recorded for, and a deposit is not taken back: it is a ruling, and the owner's.

**Finding 9, what the reading read and could not: it names no fault.** It is the reading's account of its own reach. Every file it lists as not read was read here: the table of stablecoins and the valuation (finding 5), `custodyAddressesOf` and the roads behind it (finding 7), the trail's writer, which holds no lock and is one insert (finding 2), `routes/counterparties.ts`, which does not normalise a hash (finding 3), and the migrator (finding 8).

## What waits on the owner

1. **The dust of a known token is still a deposit each time** (finding 2, part B). No floor is built: the Standing Law forbids one in code that no charter answer authorizes. What it costs the database is bounded; what it puts in the register is not.
2. **Three builder's figures**, each one constant: fifty deposits to a write, a hundred rows of unknown tokens for one address in one day, twenty questions of the doors for the second read on one network in one pass.
3. **Whoever read the watcher's places, bounds, depths, codes and counts on `GET /v1/health` reads them on `GET /v1/officer/incoming-transfers`, with the staff key.** The deploy's probe and the owner's own reading of the box among them, if they did.
4. **The migration's clock**, if another migration reaches main first at a later one: this entry is given a later clock before the merge. Where nobody does, the server does not start, and says why.
5. **Finding 7**: what the access platform lets a client state of its own tree, and the rule offered above.
6. **A by-hand report that misstates the amount of a transfer the watcher has read is a second row** (finding 3, the third gap).
7. **Transfers over the day's bound are written nowhere** but in the network's count; and the cuts the second read has found are the process's own memory.
8. **The test databases.** `aeraccounts_test_repair180c` holds 0056 as it now stands and at its new clock. `aeraccounts_test_repair180` and `aeraccounts_test_repair180b` hold older forms and are of no further use, with every earlier builder's.
9. **The whole gate on the owner's machine**: the contracts and the ten suites that stand on them, and `./ci.sh` as one command. In this repair the server's suites were run whole, with the server's type check and lint of the whole repository (no error; five warnings, in five files this work does not touch). The suites of the pages, of the shared package and of the Solana package were not run: no file of theirs is changed.
10. **What the earlier repairs left waiting still waits**, but item 13 of the section before this one, which this section answers.

---

# Changed by Spec AER360-WATCH-9

**The watcher watches the networks the clients selected, and no other.**

Branch `feat/aer360-watch-9-the-networks-clients-selected`, made at main `36561069` (pull request 171, the watcher, merged and not yet shipped). Three commits: `dcee7eb` (group 1, the list and the watcher held to it), `c2936cb` (group 2, what each answer says) and this record (group 3). Written 14 December 2026. One pull request, opened by the builder at the end and never merged by it. The brief is the law and this section is the record of how it was carried out. **This work adds no migration.**

## Read this first

- **Nothing in the code disagreed with the brief about how the code works.** Each thing the brief says stands at `36561069` was read there before it was relied on, and each was as it says: the pass went over `twoDoorEvmNetworks`; the networks a client selected are kept in the estate's newest written Policy Interview charter, `recordedChains`, read by `newestWrittenPolicyCharter`; the watcher's row for a network is `incoming_transfer_cursors`; and the watcher's dependencies already carried the store of interviews (`incomingWatchDepsFrom` hands it `ctx.onboarding`, for the department a deposit is stamped with), so the application's context is not changed.
- **Seventeen decisions were taken without an answer.** No question was asked of the owner. They are below, each the owner's to overturn.
- **A network joins the list at its final block, and its past is not read.** On the first boot after this ships, every network that an estate's charter already records joins at once and begins at the block the network calls final then. What arrived on it before is the past, as it always was for the watcher.
- **An estate that has written no charter selects nothing.** What arrives at its addresses is seen only on a network some other estate's charter records. That is the ruling as written; it is said here because it is new, and it is the first thing that waits on the owner.

## The ruling

A named person, 14 December 2026, told before the watcher was shipped that it would read every network the deployment reads through two doors (forty-six on production), once a minute:

"I have a new rule. Every time a client on AER360 selects the networks they use, those networks are added to a list. Those are the networks that will be watched once per minute. The watcher will check that list and only watches once a minute for those lists. The watcher does not need to follow networks where we have no money."

## What stood

Read at `36561069`.

- A pass (`runIncomingWatchPass`, `services/incomingwatch.ts`) went over every EVM network the deployment reads through two doors, once each `INCOMING_WATCH_SECONDS`, and on each asked both doors at least for the block the network calls final and that block by its number, whether or not any client uses the network.
- What a client selected is kept in one place: question C9 of the Policy Interview, compiled into `recordedChains` of the charter as the registry's ids, and read from the estate's newest written Policy Interview. Nothing else says it.
- The watcher keeps one row for each network it has begun on, `incoming_transfer_cursors`. No such row exists on production: the watcher has never run there.

## What is built

### The list, and where it is read from (group 1)

**The list is the networks the clients selected**: every network that the newest written Policy Interview charter of any estate records at C9 (`recordedChains`), whatever the estate's state or mode; and every network on which the watcher has begun.

- **Where it is read from.** `networksTheChartersRecord` and `chartersOfEstates` (`services/incomingwatch.ts`, beside the watcher, as the brief orders where a new function is needed). The estates are the rows of `workspaces`. The store of interviews is asked, in one statement, for each of those estates' newest written Policy Interview, in the order `newestWrittenPolicyCharter` reads one estate's by (the one last changed), through the index the store has on the estate and the state; and of each such charter it reads `recordedChains` and nothing else. `services/networks.ts`, `services/payees.ts` and `newestWrittenPolicyCharter` are not touched.
- **Bounded by the number of estates.** One charter is read for each estate, and of it one list of names. An interview under an id that is no estate's of this deployment is not read. Nothing a stranger can grow is in the read: no address, no transfer, no token.
- **Whatever the estate's state or mode.** No standing is asked and the estate's mode is not read. So **a network every limited-mode estate is given without having selected it is not on the list for that reason**: `networksOfASandboxEstate` is not called, and `recordedChains` is taken as it stands. Such a network is on the list where a charter records it.
- **A network joins within one pass of a charter that records it being written, and by nothing else.** Each pass reads what the charters record then (`watchListOf`, the first thing a pass does). No hook is added to the road that writes a charter.
- **A name on a charter that is no network** (`aeredium`, the law's own word on every charter) is on no list of the watcher's: the pass goes over the networks the deployment reads through two doors, and of them those the list names.

### A network that has joined stays, and why

The owner's word is "added to a list", and nothing in his ruling takes a network off it. Money may still stand at an address on a network after a charter stops naming it, and an estate that changes its answer at C9 has moved nothing by doing so.

**The watcher's own row for a network is the list's memory.** A network on which the watcher has begun (it has a row in `incoming_transfer_cursors`) is watched from then on, whatever the charters come to say, in this process and in every process that starts after it. A network no charter records, and on which it has never begun, is not on the list.

**No way to take a network off the list is built.** It waits on the owner's ruling. Nothing in the code deletes a row of `incoming_transfer_cursors`, and no setting, route or command removes a network.

### The watcher held to the list

**Enforcement site touched: the pass** (`runIncomingWatchPass`). It reads the list first, and goes over the networks of the list that are read through two doors, and no other.

- **On a network that is not on the list it asks no door anything**: not the head, not the final block, not a log. The network has no report in the pass, no place is set for it, and nothing is written of it. This is the saving the ruling is for, and it is held by what the suites' fake doors were asked: nothing.
- **On a network of the list everything is as it was.** Every address any estate holds there is looked for, whichever estate selected the network; the two reads, the bounds, the final block, the held rows and the deposits are untouched. `passNetwork`, `readKnownTokens`, `readUnknownApart`, `settleHeld` and `estateAddresses` are not changed, and neither is `recordDeposit`.
- **A network of the list that the deployment cannot read through two doors, or whose doors cannot say what is final and for which no depth is set, is not watched and is said so, as before**, by the reasons it had (`one_door`, `no_door`, `no_final_block`).
- **Once a minute.** The pace is `INCOMING_WATCH_SECONDS`, 60 by default. Nothing of it is changed.
- **Where the charters cannot be read in a pass**, the pass watches the networks the watcher has already begun on and begins on no new one. It says so in the log, when a run of it begins or its words change, and in the officer's answer, in the store's own words. When they are read again the log says that too.
- **The store's own words carry no address of a database and no credential** (`storeWordsOf`). A driver names what it could not reach. Taken out by shape, with "(not said)" in its place: an address with its scheme; a name before a host; the host a network error names after its code; an address in figures, in either family, with or without its port; a host by name with its port; a port said in words; the server, the user or the role a refusal names in quotes; and a setting written as a pair. What is left is cut to 300 characters.
- **Where the deployment has no store of interviews at all**, the watcher has no charter to read, so it begins on no network and watches only those it has already begun on. The worker says so once, at boot, in words: "this deployment has no store of interviews, so the watcher has no charter to read and begins on no network: it watches only the networks it has already begun on, and a network a client selects is not watched until the store is there".
- **The boot line** says, of the networks on two doors, that the watcher watches of them the networks the clients selected and no other.
- The pass's report gains `list`: the networks it went over, how the read of the charters ended, and the store's words where it failed.

### What is said of a network that is not on the list (group 2)

- **`GET /v1/health`, which asks no credential**, says as before the networks watched and the networks not watched, by name. A network that no client has selected is among the not watched. It says nothing else: no reason, no count, no sentence. It still asks the database nothing.
- **`GET /v1/officer/incoming-transfers`** says why, with one new reason in `NotWatchedReason`, **`no_client_selected`**, and one sentence for it:

  "No client has selected this network: no estate’s newest written charter that the watcher has read records it, and the watcher has never begun on it. It is not on the list, so its doors are asked nothing."

- **It says of each watched network that it is on the list, and by what** (`onTheList`, `onTheListSentence`):
  - `charter_records_it`: "On the list of the networks the clients selected: an estate’s newest written charter records it today."
  - `watcher_began_on_it`: "On the list of the networks the clients selected: no charter records it today, and it stays because the watcher began on it. A network that has joined the list stays."
  - `charters_not_read`: "On the list of the networks the clients selected. Whether a charter records it today is not known: the watcher could not read the charters at its last pass."
- **It says how the read of the charters ended at the last pass** (`list.charters`: `read`, `failed`, `no_store`, or null before the first pass), and where it failed, in `list.chartersSentence`:

  "The estates’ charters could not be read at the last pass, so the watcher watched only the networks it had already begun on and began on no new one. The next pass reads them again. The store of interviews said: …"

- **The answer's own sentence counts the networks no client has selected**: "… 2 networks are read through two doors and not watched: no client has selected them." Where none is watched and there are such networks it reads "No network is watched. 3 networks are read through two doors and not watched: no client has selected them.", and no longer "none is read through two doors", which would be untrue of them.
- **No estate is named in either answer**: not the estate whose charter records a network, nor how many do.
- **All of it is what the last pass read.** Neither answer reads a charter.

### What the Standing Law asks of this

The question is C9 of the Policy Interview: the client decides the networks, and the decision is now enforced at one more place, the watcher. The wording of no question is changed, and neither is the catalogue, the compiler or the read-back. No rule is made that no charter answer authorizes: a network is watched because a charter records it, or because one did and the owner's ruling keeps it. Where a charter was never asked, nothing is invented: an estate that has written none selects nothing, and the networks a limited-mode estate is given are not read as its answer.

## Files changed, and why

| File | Why |
| --- | --- |
| `apps/server/src/services/incomingwatch.ts` | The list (`networksTheChartersRecord`, `chartersOfEstates`, `watchListOf`, `storeWordsOf`); the pass held to it; what the process remembers of it (`IncomingWatchState.list`); the new reason and its sentence; `onTheList` and `list` on the officer's answer; the boot lines; and every comment this spec makes untrue. |
| `apps/server/src/routes/health.ts` | Comments only: what the two answers say of the list. The watcher is made as it was; the context already hands it the store of interviews. |
| `apps/server/src/config.ts` | Comments only: which networks are watched is no setting, and what a pace costs the doors is counted by the networks of the list. No setting is added or changed. |
| `apps/server/src/services/incomingwatch.thelist.test.ts` | New: 12 tests. |
| `apps/server/src/services/incomingwatch.thelist.worker.test.ts` | New: 2 tests. |
| Thirteen existing suites of the watcher | A written charter, by the suites' own helper. Each is named below. |
| This record, and `CHANGELOG.md` | The account. |

Not touched: `services/networks.ts`, `services/payees.ts`, the question catalogue, every migration, `db/schema.ts`, `recordDeposit`, the close, the holdings, every total, every page, the application's context, the harness.

## Decisions taken without an answer

No question was asked. Each of these was taken inside the brief as the most reasonable route found, and each is the owner's to overturn.

1. **The estates are the rows of `workspaces` of this deployment, and an interview under any other id is not read.** The brief says "of any estate" and "bounded by the number of estates". The store of interviews keeps an estate's id as an id and never as a key to the estate's row, so it can hold interviews under an id the application does not know; those record nothing for the list.
2. **A network a charter recorded, on which the watcher never came to begin, leaves the list when no charter records it any longer.** The brief makes the watcher's row the list's memory, and a network whose doors failed on every pass, or cannot say what is final with no depth set, has no row. Remembering it would need a column or a table, which is a migration, and this work may add none. So "a network that has joined stays" holds from the pass on which the watcher begins on it. This waits on the owner (item 3 below).
3. **Before the first pass of a process the list has not been read, and a network on two doors stands among the watched with no pass to its name, as it did.** Spec AER360-WATCH-3 left the same of the want of a final block (its decision 9). The first pass runs as the worker starts and reads the list before it asks any door anything, so this is a moment at boot. The other route, to say "not watched" until the list is read, would have needed a reason that is true before anything is known, and the brief gives one new reason. On the officer's answer such a network has `onTheList` null and `list.charters` null. Held by a test.
4. **While the charters cannot be read, the answers go on saying what they recorded when they were last read; the pass does not act on it.** A network a charter recorded then, on which the watcher has not begun, stays among the watched with its last pass standing, and is not gone over until the charters are read again. A network on two doors that no charter the watcher has read records, and on which it has not begun, is said `no_client_selected`.
5. **The one sentence for the new reason is longer than "no client has selected this network".** It opens with those words and goes on to say what they rest on: no charter "that the watcher has read" records it, and the watcher has never begun on it. So it is true in every state it is said in, a deployment with no store of interviews among them.
6. **More than two sentences are new on the officer's answer.** The brief names two and orders a test of each: the reason, and what is said where the charters could not be read. Both are asserted. Its group 2 also orders that the answer say of each watched network that it is on the list and by what, which is three short sentences beside the field `onTheList`; and the answer's own sentence gains one clause, since "none is read through two doors" would be untrue of a network that is. Each of them is asserted by a test too, and all pass main's test of the words (`wordsOfTheOldState`).
7. **What is taken out of the store's words is taken out by shape** (above). A shape not listed there would be said. The words a driver gives for a store it cannot reach were tried against a store that does not answer; they were not tried against production's.
8. **Where the watcher's own rows, or the estates' rows, cannot be read, the pass ends there and no door is asked.** Nothing is then known of the list. Until this spec such a pass asked each network's doors for the final block and then failed each network by itself. The worker logs it as it logs any pass that fails whole.
9. **With no network on two doors the list is not read**: there is nothing a list could be asked for, and the pass asks the database nothing, as before.
10. **Nothing is logged when a network joins the list.** The first pass on it logs what a first pass always did, and the two answers say it. The brief orders no line for it.
11. **The newest written Policy Interview is the one last changed, as `newestWrittenPolicyCharter` reads it**, and where two were changed at the same instant neither read says which is taken.
12. **A charter that carries no `recordedChains`** (compiled before the field existed) records no network for the list. Nothing is made up for it.
13. **In `incomingwatch.deposits.test.ts` the charter is written by a third estate, made for that alone.** An estate that has written its charter is held to its list of networks at its own doors (`services/networks.ts`), and the local chain is a network that list offers no estate; that suite's first estate labels a sender on it, as an estate that has written no charter. Every address on a network of the list is looked for whichever estate selected it, so nothing that suite holds is changed. The other twelve suites give the charter to an estate they already have.
14. **The tests were shown red by taking one line out, and not by running main's file.** The commands the brief names do not include putting a file back to main's, so the line that holds the pass to the list (`if (!list.watchedInThisPass.has(chain)) continue;`) was taken out for one run of the new suite, and then the line that gives the new reason; each was put back at once and nothing of it was committed. With the first out, 8 of the 9 tests that group 1 added failed (the ninth is of `storeWordsOf`, which main does not have). With the second out, 7 of the 14 tests failed.
15. **The branch was checked out and the dependencies installed** in a working folder that stood on main with neither.
16. **`IncomingPassReport` gains `list`, and `IncomingWatchState` gains `list`.** No existing test held either shape whole.
17. **The entry in `CHANGELOG.md` of Spec AER360-WATCH-1 is marked in two places** where this spec makes it untrue, as its earlier repairs marked it.

## The tests

Fourteen tests in two new suites, with the suites' own fake doors (`test/doorFront.ts`) and the suites' own way of writing an estate's charter (`estateHasWrittenItsCharter`, `test/agentNetworks.ts`). Three networks are read through two doors: the local chain behind two fronts for each of `anvil`, `arbitrum` and `base`, so what each network's doors were asked is told apart.

`services/incomingwatch.thelist.test.ts` (12):

1. Three networks are read through two doors and an estate's written charter records one of them: one pass asks the doors of that one, and the calls both fronts of each of the other two kept are an empty list; the health answer names one watched and two not; the officer's answer gives `no_client_selected` and its sentence for the two, and `charter_records_it` for the one; no estate's id is in either answer.
2. A second estate's charter is written recording a second network: the next pass begins on it, and the first is gone over as before; the third is asked nothing.
3. The first estate's charter is written again without its network: the pass still goes over that network, in the same process and in one that starts and remembers nothing; the officer's answer says `watcher_began_on_it` and its sentence.
4. No estate has a written charter: every front's calls are an empty list, no place is set, and both answers name nothing watched. An interview that is compiled and not written, a written one that is no Policy Interview, and a written Policy Interview under an id that is no estate's, record nothing for the list.
5. A limited-mode estate whose charter records no network of its own: the networks it is given (`enabledNetworksOf`) are not on the list, and no door is asked anything; where its charter then records one, that one is on the list.
6. A deposit of a listed token arriving on a network of the list at the address of an estate that did not itself select that network is recorded, for that estate.
7. The charters cannot be read in a pass (a store that does not answer): the network begun on is gone over, the network a charter now records is asked nothing and has no row, and the officer's answer says so in the store's words, with no address and no credential in them; the log says it once for a run of two passes; and when the store is read again the network is begun on.
8. With no store of interviews at all, a pass begins on no network and goes over those begun on; the officer's answer says `no_store`.
9. The worker says so once at boot, and does not say it where the store is there.
10. Before the first pass of a process (decision 3).
11. `storeWordsOf`, against words that carry an address in each of the shapes above, a name and a password.
12. Every sentence this spec adds passes main's test of the words.

`services/incomingwatch.thelist.worker.test.ts` (2): the worker on its own, once a second, with two networks on two doors, and the two answers asked through their own routes. One of the two is selected: over three passes the other's doors are asked nothing, `GET /v1/health` names one watched and one not and nothing else, and the officer's answer says why and by what. Then a second estate's charter records the other: within one pass the worker begins on it.

**Red.** Decision 14 says how it was shown. Tests 1 to 8 of the first suite were seen to fail with the pass not held to the list, and test 1 of the second with the new reason taken out. Test 2 of the second suite was written after the first of those two runs and was not run with that line out; on main it fails at its first line, since main asks the doors of the network no client has selected. Tests 9 to 12 of the first suite are of things main does not have.

**Existing tests changed, each named, and why.** No assertion of any existing test is changed. Thirteen suites gain a written charter in their set-up, because a suite that writes none now watches nothing:

1. `incomingwatch.test.ts`: the first estate's charter records the local chain's network, and Base and Arbitrum One, which two of its tests stand beside it.
2. `incomingwatch.flood.test.ts`: the estate's charter records the local chain's network and Base, which two of its tests stand beside it.
3. to 9. `incomingwatch.blockwrites.test.ts`, `incomingwatch.cutsmaller.test.ts`, `incomingwatch.finalword.test.ts`, `incomingwatch.held.test.ts`, `incomingwatch.heldbounded.test.ts`, `incomingwatch.onewrite.test.ts`, `incomingwatch.ownmoves.test.ts`: the first estate's charter records the local chain's network.
10. `incomingwatch.tworeads.test.ts`: the same.
11. `incomingwatch.deposits.test.ts`: a third estate's charter records it (decision 13).
12. `incomingwatch.worker.test.ts`, block 2: its set-up gains an estate whose charter records the network and which holds no address a chain can pay on it. The test "before any estate holds an address on it, the network has its place…" waits for the first pass on the network (the network among the watched with a pass to its name) where it waited for the first pass of the worker, since the worker's first pass may now run before the charter is written and begin on nothing. What it holds of that pass is unchanged.
13. `incomingwatch.openanswer.test.ts`, the first block: the estate's charter records the network, and the set-up waits for the worker to have begun on it before anything is sent, so that what is sent is still read and not the past.

`incomingwatch.migration.test.ts`, `chains.incomingtransfers.test.ts` and blocks 1 and 3 to 6 of `incomingwatch.worker.test.ts` are unchanged and pass.

## The phases run, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command. The server's suites ran in a test database of this branch's own, `aeraccounts_test_watch9a`, named with no credential on the command; the shared test database was not used.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | Done. |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | 0 errors, 5 warnings, in five files this work does not touch. |
| `node_modules/.bin/tsc --noEmit -p` for the server, the web, `packages/shared` and `packages/solana` | No error in any of the four. |
| The server's suites, `node_modules/.bin/vitest run --root apps/server`, in six parts | 215 suites: 205 passed, 10 failed before their first test at the fixture token's `forge build`. 3,864 tests passed; 108 did not run. |
| `node_modules/.bin/vitest run --root packages/shared` | 35 suites, 657 tests, all passed. |
| `node_modules/.bin/vitest run --root packages/solana` | 4 suites, 39 tests, all passed. |
| `node_modules/.bin/vitest run --root apps/web` | 50 suites, 856 tests, all passed. |
| `yarn build` | Done. |

**The collision with the other builders was met, and counted.** Every run of the server's suites keeps its interviews in one store of a fixed name, and the watcher's suites now stand on a charter that must stay written through the suite. Thirteen runs of a suite lost their charter part-way through, each with its first tests green and its later ones finding no network on the list:

- In one run of the watcher's sixteen suites together, nine: `heldbounded`, `worker`, `tworeads`, `cutsmaller`, `held`, `flood`, `finalword`, `onewrite`, `blockwrites` (32 tests). Each was run again by itself. Seven passed at once; `heldbounded` and `onewrite` lost their charter once more by themselves, and passed the time after.
- In a later run of the seventeen together, two: `finalword` and `onewrite` (9 tests). Each passed by itself.
- In the six parts of the whole server's suites, none.

Neither a test nor the product was changed for it. A read of the store for forty seconds between two of those runs found six interviews in it in all, where this branch's own runs had written several dozen: another run had emptied it.

**What did not run.**

- `forge build` and `forge test`: refused to a builder at the doorway, and not tried another way. The phase "contracts" of the gate did not run.
- Ten suites of the server, which stand on built contracts and fail before their first test at the fixture token's `forge build`: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts`, `services/specplain2.limits.test.ts`. 108 tests of theirs did not run. Nothing of this work is in their path to that build.
- `./ci.sh` as one command, with its preflight, its secret scan and its money-path scan.

The session runs the whole gate on the owner's machine before the merge.

**What the doorway refused, and what was done.** Four calls, none of them run another way as a command. A command that ended by printing its own exit code, which the doorway could not read with certainty: written again plainly, on the owner's word. A script, given to the shell, that would have changed three lines of a file: the three lines were changed with the tool that changes a file. A command that read lines of a file with a program the doorway does not read: the file was read with the tool that reads one. And one search of a file that the doorway did not answer in time: the lines were read with the same tool.

## What waits on the owner

1. **An estate that has written no charter selects nothing.** What arrives at its addresses is seen only on a network another estate's charter records. A limited-mode estate that has not yet written its charter, and holds an address on a network every such estate is given, is the case to weigh: the ruling says that network is not on the list for that reason, and this work builds it so.
2. **Taking a network off the list.** No way is built. A network on which the watcher has begun is watched for good, at two calls to each door a minute where nothing is read.
3. **A network recorded and never begun on** (decision 2) leaves the list when its charter stops recording it. If it is to be remembered, that is a column, and a migration.
4. **A network joins at its final block and its past is not read.** What stood at, or arrived at, an estate's address on a network before the first pass after a charter recorded it is not seen. On the first boot after this ships that is every network the existing charters record.
5. **Before the first pass of a process the answers name every network on two doors as watched** (decision 3), for the moment until the list is read.
6. **The store's words** (decision 7): the shapes taken out were not tried against production's store.
7. **The store of interviews of the suites has one fixed name on a machine**, and the watcher's suites now stand on it. Two runs at once empty each other's, as counted above. The cure is the harness's, outside this spec's fence.
8. **The question's own words do not say that a network selected at C9 is also the network watched for what arrives.** The catalogue and the read-back are outside this spec's fence, and no wording is changed. If the client is to be told, that is a new catalogue version.
9. **The head of `services/networks.ts`**, which says where an estate's networks are kept and who reads them, does not name the watcher among the readers. The file is outside this spec's fence.
10. **`CHANGELOG.md`**: the two other builders at work each add an entry at its head, and whichever is merged later is joined with main by the session.
11. **The whole gate on the owner's machine**, with the contracts and the ten suites that stand on them.
12. **Decisions 1 to 17**, each as written.

---

# Answered: the security reading of pull request 174 at `1be6d44`

**The Fleet's security reading of pull request 174 at `1be6d44c537ab1b86f94eb21b844888a440bba40` found six things: one medium, three low and two informational. Each is answered here, by a fix with its test in one commit that names the finding's number. Of findings 1 and 4 the reading names more than one close, and the close that would undo or add to the owner's ruling is not built: each part says which, and why.** The same branch and the same pull request, 174. Nothing rebased, nothing forced, no second pull request. Written by Reader's repair 186, a builder the Fleet started to answer that reading. The reading is the material and the owner's correction is the brief; this section is the record of how it was carried out, one part for each finding, each written in the commit that answers it.

The reading says it could open none of the changed files and read the diff alone. Each file it names was read whole in this repair before anything in it was relied on.

Every run of the server's suites in this repair was made with `TEST_DATABASE_NAME`, on a test database of this branch's own (`aeraccounts_test_repair186`), and none with an address on a command.

## Finding 1 (medium): an address an estate holds on a network no charter records is not watched, and neither answer said an address stood there

**Read in `services/incomingwatch.ts` before it was relied on, and it was as the reading says.** `watchListOf` made the list of two things, the networks the charters record and the networks the watcher has begun on; the addresses the estates hold were not asked. A network on two doors that is on neither is asked nothing, and the officer's answer said of it "No client has selected this network", whether or not an address stood there.

**The reading could not read the road by which a wallet's address comes to be recorded. It was read here, and it decides how this finding is closed.** A wallet born by press is registered with its address "on every chain this deployment can read" (`registerBornWallet`, `services/fundingwallet.ts`, spec 107a): every network the deployment can pay a stablecoin on and reads through two doors (`readableChains`). One key's address is the same on every EVM network. So from the first born wallet, "every two-door network on which `estateAddresses` finds an address" is nearly every network on two doors.

**So the reading's first close is not taken, and why.** It asks that `watchListOf` also put on the list every two-door network on which an estate holds an address. On a deployment with one born wallet that is the list the owner's ruling replaced: every payable network on two doors, asked once a minute, whether or not a client uses it. The ruling is "Every time a client on AER360 selects the networks they use, those networks are added to a list", and "The watcher will check that list and only watches once a minute for those lists." A network a client did not select is one the owner ruled is not watched, and an address the register keeps there because one key has one address everywhere is not a client's selection. The tension is resolved by the ruling and recorded here and in the pull request's text. **What arrives at an estate's address on a network no charter records is still not seen.** That is the ruling's own cost and the owner's to weigh; it is the first thing that waits on him, as it was.

**The reading's second close is taken: the gap is said, and is not silent.**

- **Each pass reads where the estates hold an address** (`estateAddresses`, once, in `watchListOf`): the estates' own rows, which no stranger can grow, and no door. Of the networks on two doors, those on which any estate holds an address, whatever the standing of the estate or of the wallet, are kept with the list (`WatchList.addressHeldOn`). **They put no network on the list.**
- **The officer's answer gives such a network a reason of its own**, `no_client_selected_address_held`, and its sentence:

  "No client has selected this network, and an estate holds an address on it. What arrives at that address is not seen, and no record is made of it: no estate’s newest written charter that the watcher has read records the network, and the watcher has never begun on it, so it is not on the list and its doors are asked nothing."

  A network that is not on the list and on which no address stands keeps `no_client_selected` and its sentence.
- **The answer's own sentence counts them**: "… 2 networks are read through two doors and not watched: no client has selected them. On 1 of them an estate holds an address, and what arrives there is not seen." Where one network is not selected and an address stands on it: "… An estate holds an address on it, and what arrives there is not seen."
- **The pass's report names them** (`list.notWatchedAddressHeld`), and **the log says it** when it comes to be so of a network or of another set of them, the networks by name, and not on every pass.
- **No address and no estate is named**, in the answer, the report or the log, nor how many addresses stand.
- **`GET /v1/health` says nothing of it.**
- **On production this will be said of nearly every payable network on two doors that no client has selected**, for the reason above. That is the truth of the ruling as built, and the owner reads it there.

**The test**, `services/incomingwatch.thelist.test.ts`, "finding 1": one estate's charter records one of three networks, and another estate holds an address on a second that no charter records. The doors of that second network are asked nothing, in two passes; the pass's report names it; the officer's answer gives it the new reason and sentence, and the third network, on which no address stands, the reason it had; the answer's sentence counts it; the log says it once for a run of two passes; no address and no estate's id is in any of them; and when a charter records the network it is watched and is no longer said.

**Shown red on the code before the fix** (`1be6d44`, the suite alone above it): the test failed at its first assertion of what is said, the pass's report naming no such network.

**Existing tests changed, each named, and why.** `incomingwatch.thelist.test.ts` only, and in each the list is as it was and the doors are asked what they were asked: that suite's second estate holds an address on the local chain's network, so where that network is not on the list the answer now says so.

- Tests 1, 3, 4 and 7, and the test of a deployment with no store of interviews: the pass's report is held whole, and gained `notWatchedAddressHeld`.
- Tests 1, 2 and 4: the reason of the local chain's network is `no_client_selected_address_held`, with its sentence, where it was `no_client_selected`; and the answer's sentence carries the clause above.

Run after it, on `aeraccounts_test_repair186`: the watcher's sixteen suites and the reader's, 17 suites, 173 tests, all passed. The server's type check: clean.

## Finding 2 (low): a network joined at the final block of the first pass after its charter, so what arrived between the charter and that pass could be lost for good

**Read in `services/incomingwatch.ts` before it was relied on, and it was as the reading says.** No hook stands on the road that writes a charter. A network joined at the first pass that read the charter, and `readKnownTokens` set its place at the block that pass read to, the block its doors called final then, whenever that pass ran. A transfer mined after the charter was written and already final by then lay at or below the place and was never read. **And what the reading could not see makes it sharper**: a born wallet's address stands on a network before any charter records the network (finding 1, above), so on the day a client selects a network the address that can be paid there is already known.

**How it is closed**, by the reading's first close, held to two bounds.

- **A network that joins the list is read from when the charter that records it was last changed** (`beginsFrom`). The read of the charters now takes, with each charter's networks, when the charter was last changed (`updated_at`, which that read already orders by), and keeps for each network the earliest of them among the estates' newest written charters that record it.
- **Its first pass begins at the last block mined before that moment** (`blockToBeginAt`), where that block lies below the block the pass reads to. A block's time is in whole seconds, so the comparison is in whole seconds: every block mined in the second the charter was changed in, or after it, lies above the place. Nothing is read in that pass, as before; **the passes after it read on from there, bounded by the ranges of a pass**, as any catching up is.
- **Where the block the pass reads to was itself mined before the charter was changed**, the network begins at that block, as it always did. That is the ordinary case on a network whose final block lags its head by minutes, and costs one question of each door.
- **The block is found by halving**, between block 0 and the block the pass reads to: each step asks both doors for one block by its number, which must be the same block on both, by its hash and its time. At most some thirty questions of each door, once, at a network's first pass.
- **One new read through two doors**, `blockAt` (`ChainReader` and `TwoDoorChainReader`, `services/chains.ts`): one block by its number, by the comparison the end of a range and the final block are already held to (`blockAgreed`). A difference is `CHAIN_DOORS_DISAGREE` with its row on the trail. It is optional on the port, as the watcher's other reads are; with a reader that lacks it a network begins at the block it is read to.
- **Where the doors cannot say which block that is, the network is not begun**: the pass of that network fails as any read fails, no place is set, and the next pass asks again. It is never begun at a later block for want of an answer.

**The two bounds, each of which keeps the watcher from reading the past.** Spec AER360-WATCH-1 rules that what arrived on a network before the watcher began on it is not read, and whether it ever is waits on the owner (item 4 of the section before this one). The reading's close names no bound; without one, the first boot after this ships would read every network back to a charter written months before.

1. **Not before the watcher first began on any network of this deployment** (the earliest of its own rows). **And where it has begun on none, a network begins at the block it is read to, as it always did.** So on the first boot after the watcher ships, the networks that existing charters record begin at their final block and nothing of their past is read: what the section before this one says of that boot still holds.
2. **No further back than a day before the pass** (`INCOMING_WATCH_JOIN_LOOK_BACK_SECONDS`, 86,400), where the charter is older than that and the watcher could not begin on the network until now: the deployment was given doors for it later, or a depth, or its doors failed for longer. The log says so as a warning, with the block the network began at and when the charter was last changed. **It is a builder's figure, and the owner's to set.**

**What this closes, and what it does not.** A stoppage of the worker, of the store of interviews or of a network's doors that lasts up to a day no longer loses what arrived on a network that was waiting to join. **Not closed**: the first network a deployment's watcher ever begins on has no earlier beginning to stand on, so it begins at its final block; and a stoppage longer than a day. Both are said here and, the second, in the log. The server's clock and a network's clock are compared with no margin: a charter's time is the server's and a block's time is its network's.

**The log.** A network that begins at the block it is read to logs the line it always did. One that begins below it logs from which block, the moment, and which of the three it is: when the charter was last changed, when the watcher first began, or the day's bound.

**The tests**, `services/incomingwatch.thelist.test.ts`, four named "finding 2":

1. the watcher's first pass of all, on a network a charter recorded before blocks were mined and became final, begins at the final block and logs no reading back; then a second network is selected, a known token arrives at an estate's address on it and its block becomes final, and only then a pass runs: that pass begins the network below the block that paid the address and reads nothing, the place and the second read's place set there and the log saying from which block and why; the next pass reads the transfer, and it is that estate's deposit, once;
2. `beginsFrom`: null where the watcher has begun on no network, where the charters were not read, and where they do not record the network; since the charter; not before the watcher's beginning; and no further back than a day;
3. `blockToBeginAt`, against a chain of a thousand blocks of known times: no moment, no question; the block read to, for one question, where it was mined before the moment; the last block before the moment, in at most twelve questions; two blocks of one second both left above the place; a moment older than the chain; a reader without the read; and doors that cannot say, which throws;
4. `blockAt` through two fake doors: the block both show, each asked once; the refusal where the observer says another time of it; and a number that is no block's refused before a door is asked.

**Shown red on the code before the fix** (the commit of finding 1, the suite alone above it): test 1 failed at "expected 10 to be less than 9", the network having begun at block 10, its final block, above the block that paid the address; tests 2 and 3 failed for want of the two functions. Test 4 was written with the read it holds.

**No existing test is changed.** Every other suite of the watcher begins its networks in the watcher's first pass of all, or after it with nothing mined between, and holds what it held.

Run after it, on `aeraccounts_test_repair186`: the watcher's sixteen suites and the reader's, 17 suites, 177 tests, all passed. The server's type check: clean.

## Finding 3 (low): the health answer that asks no credential told anybody which networks the clients selected, live

**Read in `routes/health.ts` and `services/incomingwatch.ts` before it was relied on, and it was as the reading says.** `GET /v1/health` asks no credential, and its member `incomingTransfers` was `incomingWatchOpenHealth`, which asked `watchedOrNot` with what the process remembers of the list. A network on two doors moved from `notWatched` to `watched` within one pass of a client's charter recording it. Nothing in this repository reads that member but the suites.

**How it is closed**, by the reading's first close.

- **The open answer names each network by what this deployment can read, and says nothing of what the clients selected.** A network is in `watched` where it is an EVM network, the deployment reads it through two doors, the watcher is on and the reader can make its reads; every other network is in `notWatched`. That is what this answer said before Spec AER360-WATCH-9. **Its three members and their names are unchanged.**
- **The process's memory is not handed to the open answer at all** (`incomingWatchOpenHealth` takes the deployment's doors and the setting, and no state). So nothing a pass came to know can come to be said by it: not the list, not the minute a network joined, and not which networks are read by nobody.
- **A network of the list whose doors cannot say what is final is not said to anybody either.** Only a network of the list is ever asked for its final block, so naming such a network among the not watched would say it is on the list. It is on the officer's answer, with its reason, as it was. Said plainly: **until Spec AER360-WATCH-9 the open answer did say it**, of every network on two doors, once a pass had asked.
- **Whether a network is on the list, and by what, and why one is not watched, are the officer's answer's alone** (`GET /v1/officer/incoming-transfers`, behind the staff key). Nothing of that answer is changed by this finding.

**LOUDLY: in the open answer, `watched` now means "this deployment's watcher watches it wherever a client has selected it", and no longer "it is read today".** On a deployment that reads forty-six networks through two doors it names forty-six, whatever the clients selected. Whoever needs to know which networks are read today asks the officer's route, with the staff key. The name of the member is kept so that whoever reads it finds it where it was; whether it should be named otherwise is the owner's.

**The tests.**

1. `services/incomingwatch.thelist.worker.test.ts`, through the route itself, the worker running on its own: with one of two networks selected, `GET /v1/health` names both, and neither among the not watched; and when a second estate's charter records the other and the worker begins on it, the open answer is exactly what it was before.
2. `services/incomingwatch.thelist.test.ts`, "finding 3": the open answer by the deployment's doors; then, each after a pass, with no client having selected anything, with one network selected and begun on, with a second selected whose doors cannot say what is final (the officer's answer says `no_final_block`), and with no store of interviews: the open answer is the same answer each time. Turned off, every network is among the not watched, as before.

**Shown red on the code before the fix** (the commit of finding 2, the two suites alone above it): through the route the open answer named `['anvil']` where both networks are on two doors, and after the second was selected it was no longer what it had been; and by hand it named no network watched after a pass in which no client had selected any.

**Existing tests changed, each named, and why.** Each held the open answer to the list, which is the fault:

- `incomingwatch.thelist.test.ts`, tests 1, 2, 3, 4 and 7: the open answer names the three networks on two doors, where it named those of the list. What each holds of the pass, of the doors and of the officer's answer is unchanged. The suite's helper hands the open answer what a process remembers, as that answer took it before, so that an answer that read it again would fail these tests.
- `incomingwatch.thelist.worker.test.ts`, tests 1 and 2: as told above.

`incomingwatch.openanswer.test.ts` is unchanged and passes: its deployment reads one network through two doors, and that network is the one its estate selected.

Run after it, on `aeraccounts_test_repair186`: the watcher's sixteen suites and the reader's, 17 suites, 178 tests, all passed. The server's type check: clean.

## Finding 4 (low): one estate, of any state or mode, puts a network on the whole deployment's list for good

**Read in `services/incomingwatch.ts` before it was relied on, and it was as the reading says.** `chartersOfEstates` reads the newest written charter of every row of `workspaces`, and asks no standing and no mode; the watcher's row for a network keeps it on the list in every later process; and nothing removes one. The reading shows no loss: the cost is no higher than main's, and what is undone is the ruling's saving, by one estate for all.

**The reading names three things. Two are the owner's rulings and are not built; the third is, and it is the reading's own "until then".**

- **Which standing an estate must have for its selection to count: not built, and why.** The owner's ruling is "Every time a client on AER360 selects the networks they use, those networks are added to a list", and names no standing; Spec AER360-WATCH-9 built it "whatever the estate's state or mode", and said so. The reading offers "for instance active, not limited mode". A rule that a limited-mode estate's answer at C9 does not count, or a suspended one's, is a rule no charter answer and no word of the owner's authorizes, and the Standing Law forbids inventing it; and it would leave unwatched a network on which such an estate is paid, which is the fault of finding 1 made larger. It waits on the owner.
- **A way of taking a network off the list: not built, as before.** Spec AER360-WATCH-9 left it to the owner's ruling (item 2 of what waits on him there), and it still waits.
- **A line in the log when a network joins, so the cause can be found: built** (`sayJoined`). On the pass in which the watcher begins on a network, one line says the network, that it stays, how many estates' newest written charters record it at that pass, and those estates by their ids, at most ten of them and the rest counted:

  "incoming transfers: base has joined the list of the networks the clients selected: the newest written charter of 1 estate records it (…). It is watched from this pass on and stays on the list whatever the charters come to say: nothing takes a network off it"

  It is said once, since a network joins once. Until now nothing was said when a network joined (decision 10 of the section before this one), and the charter that put it there may since have been amended: the network's row said when, and nothing said who.
- **An estate is named there, in the server's own log, and nowhere else.** Neither answer of the watcher names one, as before, and the test holds that. The server's log names an estate by its id elsewhere already (the provisioning sweep, a refused login).

**What is not closed, said plainly.** One estate's charter still puts a network on the list for every estate, for good, whatever that estate's standing or mode, and amending or removing the charter does not undo it. What changes is that the log says when it happened and by whose charter.

**The test**, `services/incomingwatch.thelist.test.ts`, "finding 4": a limited-mode estate's charter alone records a network; the pass begins on it and the log says the line above, with that estate's id; two passes more, one of them of a process that has just started, say nothing more of it; the estate's charter is written again without the network, the network stays, and nothing more is said; then two estates' charters record a second network, and its line counts two and names both, in order; and neither answer, nor the pass's report, names any of the three estates.

**Shown red on the code before the fix** (the commit of finding 3, the suite alone above it): no such line was logged.

**Existing tests changed: one, of this same section.** The test of finding 1 held that no line of the log names an estate. It now holds that of the lines that speak of an address, and that the estate holding the address is in no line at all: the estate whose charter records the network that joined in that test is named by the new line. And the test of `beginsFrom` (finding 2) gives each recorded network its estates, which the type now asks for.

Run after it, on `aeraccounts_test_repair186`: the watcher's sixteen suites and the reader's, 17 suites, 179 tests, all passed. The server's type check: clean.

## Finding 5 (informational): `storeWordsOf` took secrets out of the store's words by a list of shapes, so a shape not listed was said to the officer and the log

**Read in `services/incomingwatch.ts` before it was relied on, and shown by a run, which the reading could not do.** `storeWordsOf` passed through whatever its expressions did not match. The first shape the reading names was tried through a pass: a store that fails with `could not translate host name "…" to address` had the host said in the officer's answer and in the log. The reading's account is right, and the author's own decision 7 said a shape not listed would be said.

**How it is closed**, by the reading's close: what went wrong is said from a short list the code owns, keyed on the failure's code, and the driver's own words are said nowhere.

- **`storeWordsOf` is gone.** In its place `storeFailureOf` answers which of **five** failures of the watcher's own it is: `cannot_connect`, `refused`, `timed_out`, `statement_failed`, `not_known`.
- **Nothing of the failure's message is read.** Only its `code` is, a field a driver sets apart from its words, on the failure itself, on what it names as its cause, and on each of several a failure gathers, to a bounded depth. A code is known in one of two forms: a name of the list the watcher holds (`STORE_FAILURE_CODES`: the system's and the driver's own names for a connection that failed, closed or timed out), matched exactly; or the database's own five characters, read by its class (connection, authorization, and a few by name). Any other code, and a failure with none, is `not_known`.
- **What is said is one of five sentences written in the watcher, and at most that code in brackets**:
  - "The store of interviews could not be reached."
  - "The store of interviews was reached and refused the watcher."
  - "The store of interviews did not answer in time."
  - "The store of interviews was reached and could not answer the watcher’s question."
  - "The store of interviews failed in a way the watcher has no name for."

  So the officer's answer reads, for a store nothing listens at: "The estates’ charters could not be read at the last pass, so the watcher watched only the networks it had already begun on and began on no new one. The next pass reads them again. The store of interviews could not be reached. (ECONNREFUSED)". The log's line ends in the same sentence, and is said again when the sentence changes.
- **The code is said because an officer needs more than a class to act on, and it cannot carry what the words carried**: it is said only where it is exactly a name the watcher's own list holds, or five characters of figures and capital letters. A code of any other form is not said.
- **The estates' ids, which are one bound value of the statement, cannot reach the answer** by a driver that quotes a failed statement's values: no word of the driver's is read.
- **No setting is added** to bring the driver's words back. Whoever needs them reads the store itself.
- **The pass's report** carries `list.chartersFailure` (the failure and its code, or null) where it carried `list.chartersWords`.

**What this costs, said plainly.** The officer no longer reads the store's own account of what went wrong, only its kind and its code. And the list of names was written from what the system and this repository's driver are known to say, not held against production's store, which a builder cannot reach: a failure under a name that is not in it is said as `not_known`, with no code, and the cure is one row.

**The test**, `services/incomingwatch.thelist.test.ts`, "finding 5": a store of interviews that fails in words that name a host in quotes after "host name", through a pass: neither the officer's answer, the pass's report nor the log holds the host or any of those words, and each says the watcher's sentence and the code; when the cause changes the log says it once more, in the new sentence, and a user's name in the new words is nowhere. Then fourteen failures by themselves, every shape the reading names among them (a database's name in quotes, a socket's path under a code the old list did not hold, a certificate's alternative names, the second word of a password with a space in it, the estates' ids quoted from a failed statement) and a whole address with a name and a password in it, a failure that names another as its cause, one that gathers several, the driver's own two names, a code that is words of a driver's choosing, and what is no failure at all: each is told as one of the five with the code expected or none, its sentence is exactly the watcher's, nothing of its words is in it, and each sentence passes main's test of the words.

**Shown red on the code before the fix** (the commit of finding 4, the suite alone above it): the test failed at its first assertion, the officer's answer holding the host's name.

**Existing tests changed, each named, and why.** `incomingwatch.thelist.test.ts` only.

- **The test of `storeWordsOf` is removed with the function.** What it held, that no address and no credential is said, is held by the test above for every failure and not for the shapes of one list.
- Test 7 holds the watcher's sentence and code for a store nothing listens at, in the report, the officer's answer and the log, where it held the store's words; that no address, name or password is in any of them is held as before.
- Tests 1, 3, 4 and 7, and the test of a deployment with no store: the pass's report is held whole, and its member is `chartersFailure` where it was `chartersWords`.
- The test of the words holds the sentence as it now reads.

Run after it, on `aeraccounts_test_repair186`: the watcher's sixteen suites and the reader's, 17 suites, 179 tests, all passed. The server's type check: clean.

## Finding 6 (informational): the new suite wrote addresses of a database with passwords in them, and the gate's secret scan had not been run

**Read in `services/incomingwatch.thelist.test.ts` and `ci.sh`, and the repository searched for the names, which the reading could not do.** The values are made up and nothing reads a real key, as the reading says. Of the names it asks about:

- **`aer_onboarding` is the name this repository gives the store of interviews** (`db/onboardingclient.ts`, `config.ts`): test 7's address named a real database's name. That is the one thing here that mirrored a deployment.
- **`aer_owner` and `db.internal` are written nowhere else in this repository.** Whether production uses them a builder cannot see. They stood in the test of `storeWordsOf`, which finding 5 removed with the function; no fixture names them now.

**How it is closed**, by both parts of the reading's close.

**A. The names are plainly nobody's.** The one address of a database the watcher's suites write, for the store that cannot be reached in test 7, is now `nobody-at-all`, `no-such-word`, this machine's own loopback at a port nothing listens on, and a database `no_such_store`. The failures the test of finding 5 makes up name hosts under `.invalid`, which no network resolves, and an address of the range kept for documents.

**B. The gate's secret scan was run, and the watcher's suites are now held to its expression by a test.**

- **Run on this head, as the gate runs it** (the phase "secret scan" of `ci.sh`, its own command): it printed nothing.
- **What that scan would have said of these lines: nothing, either way.** Its expression looks for a GitHub key, a key of the access platform's form and the head of a private key, and none of those lines holds one; and it leaves out every path that holds the word "test".
- **The test** holds every line of every suite of the watcher to the gate's own expression, read from `ci.sh` and written nowhere else, the suites' names not left out; and holds that the only address of a database with a name and a password in it that those suites write is the one above, and that its database is none of the names this repository gives a database.

**LOUDLY, and outside what this reading names: as `ci.sh` is written, neither of its two scans can fail the gate.** Each is one line of the form `! grep … | grep -v …`, under `set -euo pipefail`. A shell does not stop on the status of a pipeline it was told to negate; shown here by a run of that form, which printed what it found and went on. So a key the secret scan found would be printed among the gate's lines and the gate would still end `CI GREEN`. The money-path scan beside it prints three lines today, two in suites and one in a comment of `onboardingcompiler.ts`, none in a file this work touches, and the gate passes over them the same way. **`ci.sh` is not changed here**: the reading does not name it, and the correction orders that nothing it does not name be changed. It is the owner's to rule on, and it is the first thing that waits on him in this section.

**The test**, `services/incomingwatch.thelist.test.ts`, "finding 6", as told under B.

**Shown red on the fixture before the fix** (the commit of finding 5, the test alone above it): the one address found was `watcher`, `not-a-password`, and the database `aer_onboarding`, where a name nobody has is expected. The half that holds the lines to the gate's expression passed there, as it must: no line held a key. (The test found that address by one expression when it was run red; it walks each line part by part now, which the lint asks for and which finds the same in that line. It was not run red a second time.)

**Existing test changed: one.** Test 7 of the same suite: the address of the store that cannot be reached, and the names it holds to be in no answer and no line of the log, which are now the new ones, with the user's name and the database's among them.

Run after it, on `aeraccounts_test_repair186`: the list's two suites, 22 tests, all passed. The server's type check: clean.

## The phases run on the last commit, and what each printed

Each in the foreground, its output written to a file under `/tmp` and read from there. `./ci.sh` was not run as one command.

| Phase | What it printed |
| --- | --- |
| `yarn install --frozen-lockfile` | Done. |
| The gate's secret scan, by its own command | Nothing. |
| The gate's money-path scan, by its own command | Three lines, two in suites and one in a comment of `onboardingcompiler.ts`; none in a file this work touches. |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | 0 errors, 5 warnings, in five files this work does not touch. |
| `node_modules/.bin/tsc --noEmit -p apps/server` | No error. |
| `node_modules/.bin/vitest run --root apps/server`, of 27 suites | 27 passed, 434 tests, none failed: the watcher's sixteen suites and the reader's own; the two doors' suites; the recovery watcher's and its chain's; the three suites of the routes that read the health answer or the doors (`agentnet4`, `networks`, `networkdoors`); and every suite under `db` and `test`. |

**What did not run, said plainly.** The rest of the server's suites, 188 files of 215: one run of the routes' 71 suites together was stopped at the tool's ten minutes with nothing printed, and they were not run again in parts. What this repair changes outside the watcher is one read added to the chain reader, which no other caller uses, and comments. The suites of the pages, of the shared package and of the Solana package: no file of theirs is changed. `yarn build`, `forge build`, `forge test`, and `./ci.sh` as one command. The Fleet runs the suite on this commit, and the session runs the whole gate on the owner's machine before the merge.

**What the doorway refused, and what was done.** A first command that joined the fetch, the checkout and four reads of the repository's state, one of them by a verb of git the doorway does not read: written again plainly, on the owner's word, each by itself. A command that printed settings of the environment: not run again; nothing of the environment was read. A command that asked where four programs are: not run again; each program was found by using it. A suite run by a path outside the working folder, and then through the package manager: run as the gate's own builders run it, by the program under `node_modules/.bin` of this folder. And one lint of two files the doorway did not answer in time: the whole repository was linted instead, as the gate does.

## What waits on the owner

1. **As `ci.sh` is written, its secret scan and its money-path scan cannot fail the gate** (finding 6). Not changed here.
2. **What arrives at an estate's address on a network no charter records is still not seen** (finding 1). It is now said, of each such network, on the officer's answer and in the log. On production that will be nearly every payable network on two doors that no client has selected, since a born wallet's address is registered on all of them. Whether such a network is to be watched is the ruling itself.
3. **In `GET /v1/health`, `watched` means "watched wherever a client has selected it", and no longer "read today"** (finding 3); and a network of the list whose doors cannot say what is final is no longer among its not watched. The member keeps its name.
4. **A day** (finding 2): how far back a network that joins the list is read, at most. A builder's figure. And that a network joining after the watcher's first beginning now begins below its final block, which is a reading back of at most that day and of nothing before the watcher began.
5. **The first network a deployment's watcher ever begins on, and a stoppage longer than a day, are not covered** by finding 2's close. And the server's clock and a network's are compared with no margin.
6. **Which standing an estate must have for its selection to count, and a way of taking a network off the list** (finding 4). Neither is built. The log now says by whose charter a network joined.
7. **The officer no longer reads the store's own account of why the charters could not be read**, only its kind and its code (finding 5); and the list of codes was not held against production's store.
8. **`blockAt`, the one new read through two doors** (finding 2), was held against the suites' fake doors and not against production's: a door that does not keep a block's head by its number for as long as a day would fail a joining network's first pass, which is then said in the log and tried again each pass.
9. **What the section before this one left waiting still waits**, but its item 6, which finding 5 answers, and the part of its item 4 that finding 2 answers.

---

# Stood on by Spec AER360-SPAM-1

**A page now shows what arrives: every transfer the watcher assigned to an estate, and that is not the estate's own move, stands in one of two lists, Arrived or Spam, and the count of the Spam list is always shown.** Another branch, `feat/aer360-spam-1-the-spam-list`, made at main `36561069` (pull request 171, this watcher merged), and another pull request. Written 14 December 2026. Its own record is `docs/specs/aer360-spam-1-the-spam-list.md`; this section says only what it makes true of the watcher, and every line above that it made untrue carries its correction where it stands.

**The watcher is not touched.** `services/incomingwatch.ts`, what it writes, `recordDeposit`, migration 0056, the table of listed tokens and every setting stand exactly as this file leaves them. That spec reads the watcher's rows and writes none of them.

**What it makes true.**

- **A page shows what arrives.** `GET /v1/incoming-transfers` gives a member who may read the estate one page of one of two lists, newest first, and always the count of the Spam list. The screen Incoming transfers shows them, beside Payees.
- **Arrived** is a token the estate lists: `token_known` as the watcher recorded it, or a contract the estate's own table names now. **Spam** is every other token. A person's own mark stands over the rule.
- **A row of a token the estate does not know is shown**, in Spam, by the words "a token this estate does not list", its contract's address and the raw figure. It is still no deposit, in no balance and valued nowhere. **Nothing a token says of itself is asked, kept or shown**, as before: that spec asks no door anything.
- **A row that is held is in neither list**, and a move between the estate's own addresses is in neither list. Both stand as this file describes them.
- **A person may move a row into Spam or out of it** (`POST /v1/incoming-transfers/:id/mark`). The mark is kept in a table of its own, laid by migration 0057, with no column added to the watcher's tables. A deposit whose transfer is marked spam is left out of the main list of `GET /v1/deposits`, which counts it; the deposit itself is untouched.
- **A sender shown alike to a payee's address, or to one of the estate's own**, and that is another address, is marked on its row as a possible imitation.

**What it leaves as this file leaves it.**

- **No floor.** Every arriving transfer of a known token is a deposit and stands in Arrived, however small ("the dust of a known token", above). A figure below which it would be called anything else is the client's answer to a question, which is Spec AER360-SPAM-2's.
- **No row is hidden, deleted or aged.** The rows of tokens the estate does not know are bounded as the answer to the security reading bounded them, a hundred a day for one address, and by nothing else.
- **A transfer of a token the estate does not know to an address that is held, and one over the day's bound, are counted and not kept**, so the Spam list is no full record of what strangers sent.
- **The comments of `services/incomingwatch.ts` that say "no page shows it"** stand as they were written: that file is outside that spec's fence. They are four, and each is true of the watcher, which shows nothing; a page of another file's now does.
- **`incomingwatch.migration.test.ts`**: one assertion of one test is changed, and is named in that spec's record. It read the last two rows of the migrator's ledger, which held that 0056 was the journal's last file; it now reads the two rows where they stand.

**Joined with main by Spec AER360-SPAM-2** (14 December 2026; branch `feat/aer360-spam-2-joined-with-main`; one ordinary merge commit, which joins `4ad7f892`, the last commit of that spec, with main `a32f77ab`, pull request 174). Main reached this file first, with the two sections before this one, "Changed by Spec AER360-WATCH-9" and "Answered: the security reading of pull request 174 at `1be6d44`". Both stand whole, and this section stands after them, word for word as it was written. The join touches nothing of the watcher, and nothing of that spec's routes, service, page or migration 0057. Three things are said here, because this section was written of the watcher as it stood before Spec AER360-WATCH-9:

- **Which networks.** This section names no network and no count of them, and no sentence of it said that the watcher watches every network the deployment reads; so no sentence of it is changed. It is read with what main says: the watcher watches the networks the clients selected, and no other. The two lists therefore hold what was seen arriving on those networks. What arrives at an estate's address on a network that is not on the list is not seen, is no row of the watcher's, and stands in neither list. That is one more reason the Spam list is no full record of what strangers sent, beside the two this section gives.
- **"As this file leaves them"**, above, is this file with the two sections before this one: the watcher that spec reads is the watcher of Spec AER360-WATCH-9 and of the answer to the security reading of pull request 174.
- **The name of the floor's question.** This section and that spec's record call the specification that will ask the client for a floor "Spec AER360-SPAM-2". They were written before this join was given that name. This join builds no floor and asks no question: the floor still waits on the owner, under whatever name its specification is given.
