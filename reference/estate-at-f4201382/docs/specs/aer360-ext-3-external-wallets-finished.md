# Spec AER360-EXT-3 (AERAccounts) — External wallets finished: their movements read, ownership proven by a signed message, put forward as a payee, and Bitcoin

Branch `feat/aer360-ext-3-external-wallets-finished`, made by the session at main `5c1ff22a` (pull request 184, version 0.184). One pull request, opened by the builder at the end and never merged by it. Written 18 December 2026. The brief is the law and this file is the record of how it was carried out. All four groups are built, each in a commit of its own, in the brief's order; a fifth commit carries the Client Manual, the changelog and this record.

## Said first: where the brief and the code differ, and what was not run

Each is said again in its own place below.

1. **The movements (group 3): the doors this repository has read less than the brief asks.** The brief asks for what arrives and what leaves, in the listed tokens and the network's own coin, "by the doors and within the bounds the repository already has". On an EVM network the one read of an address's transfers is the watcher's (`ChainReader.incomingTokenTransfers`): the `Transfer` logs whose RECIPIENT is the address. It has no read of what an address sends, and none of a network's own coin, which writes no log. The Solana road reads balances and accounts and no transfers. No new way of reading a chain was made. So on an EVM network what ARRIVES in the listed tokens is read; what leaves, and the coin, are not read, and the wallet's page says so of each. On Solana nothing is read, and the page says so. On Bitcoin the estate's sources give both directions of the coin, and both are read.
2. **A contract's address (group 1): the repository has no read of an address's code.** `ChainReader` has no such read and `services/chains.ts` is outside the fences. An EVM address is known to be a contract's only where the estate's own table of tokens names it. No signature can prove any other contract's address either, since the check is the key's own signature and nothing weaker; but AER 360 does not know such an address is a contract's and does not say so of it.
3. **The payees' road (group 2) is not a function: its proposal is written inside its route.** The one place it is asked is `app.inject` of `POST /v1/payees`, with the presser's own session. As first built the mark and the state of the proof were in the payee's NAME (and its label and references), since the Payees page and the payees' read were outside the fences. **That is so no longer**: the security reading of this pull request found that anybody who may propose a payee can type a name, and the mark is now a record only the press writes, said by the payees' read beside the address (the last section of this record, finding 1).
4. **A signature alone does not tell "another address" from "another message".** Where another key signed the message asked, and where this wallet's key signed other words, the check sees the same thing. One refusal says what is so in both; the other four are told apart where the check itself shows them.
5. **Files touched that the fences do not name**: `apps/server/src/http.ts` (a refusal's code is a type error without its status: nine statuses); `apps/web/src/App.tsx` (one route, read as "the routes' list"); `apps/server/src/services/closeread.ts` (Holdings' second heading lives there); the manual's own tests and `services/specplain2.personlimit.test.ts`, which hold the edition's number.
6. **The whole of `apps/server` was not run.** Its suites take from one to three minutes each on this machine, and a command is stopped at ten minutes. 72 of its test files were run, all green; the rest were not started. They are named under "What ran".
7. **The new tests were not run at `5c1ff22a`.** They are red there by what main lacks (no table, no road, no module they import). Said by reading.
8. **The working folder stood on `main`**, and had no `node_modules`. The builder switched it to the branch (`git switch`) and ran `yarn install --frozen-lockfile`. Nothing was committed to main.
9. **One file was changed through the shell and not the edit tool**: the Holdings test of group 1 was appended to `routes/externalholdings.test.ts` with a here-document. The doorway refused a later script that rewrote a file, and every change after it was made with the edit tool.

## The owner's words

18 December 2026, shown the list of gaps of 10 December with what is done, started and not: "I want to do, first, all those where you've started but haven't finished the gap. Example: gap 1. Give me a builder that will complete all of them. Where you have not started yet, do not start yet." And: "You cannot hard-code any number. The question is in the policy, and if the policy says one person can do that, then that's what it is. ... The customer decides the policy, and we do what the policy says."

The list's third item: "A register of external wallets: an address, its network and a name. AER 360 reads its balance and its movements and can never sign for it. The client may prove it owns the address by signing a short message. External wallets are shown apart from internal ones, are counted in the holdings view under their own heading, and can be promoted as payees for transfers between the client's own wallets."

## What the repository held

Read at `5c1ff22a`, each verified.

- The register, the nightly reading and the second heading of Holdings stood as the first part's record says. The register's row takes one change, its removal, by a trigger: a proof could be no column of it.
- Every place that shows an external wallet said nobody has proven who controls it: each row of the page, the statement under the heading on Holdings, the sentence of the act of adding one on the Actions page, the page's help, the manual and the register's own comment.
- Signatures: `ethers` is a runtime dependency of the server and recovers keys on every EVM road. No production code checked an Ed25519 signature; `@noble/curves` is a dependency of the tests alone. `packages/shared/src/bitcoin.ts` derives a key's native SegWit address and its hash from a COMPRESSED point alone, and reads four forms of address.
- The payees' roads: `POST /v1/payees` writes a payee and its addresses as `proposed`, by an author; `promote` sends one for approval; `approve` asks whether the charter's count is met.
- Reading an address's transfers: `incomingTokenTransfers`, `finalBlock` and `blockAt` of the two-door reader; `TwoSourceBitcoinReader.address` for Bitcoin; nothing for Solana.
- The schedule of the close calls `readExternalWalletsAtLatestClose` after each close and at each wake.

## What is built

### Group 1. Ownership proven by a signed message

`apps/server/src/services/externalwalletproof.ts` (new); two roads in `routes/externalwallets.ts`; one table, `external_wallet_proofs`, by the migration named for the proof; the page's card.

- **The message** is one line, made for one asking: "AER 360 asks the holder of the key of the address `<address>` on `<network>` to sign this message, to prove that the estate `<estate>` controls that address. Asked on `<day>` (UTC). Word used once: `<word>`. Signing this message moves nothing and approves nothing." The word is sixteen random bytes.
- **Who**: the roles that add and remove (author, approver), of the whole estate. One person's act is enough: the charter was never asked.
- **The check, by network**: an EVM network, `ethers` (`hashMessage`, `recoverAddress`); Solana, the address as the Ed25519 key and the Ed25519 of Node's `node:crypto`, over the message's own bytes; Bitcoin, group 4.
- **Proven**: the row moves once, to `proven`, with the signature brought, by whom and when. The register's read says `control`, `proof`, `proofAsking` and `cannotBeProven` of each wallet. Where it said nobody has proven who controls it, it says: "Control of it was proven on `<day>` (UTC), by a signed message, and the proof was brought by `<who>`. That says the holder of its key signed on that date, and nothing about any later day." The statement under the heading on Holdings names each proven wallet and says of the rest what it said; with none proven it is to the letter what it was.
- **A new proof at any time, each kept.** A message is used once, waits without a time limit (none is made), and a newer asking replaces it; the database moves a row once and deletes none.
- **Refused truthfully, and nothing of the wallet changes**: `EXTERNAL_WALLET_PROOF_NOT_A_SIGNATURE`; `_OTHER_ADDRESS` (not this address's signature of the message asked; names the address it is of where the rule names one; says that if this wallet's key did sign, it signed other words); `_OTHER_MESSAGE` (this address's signature of the message given for another wallet of the estate, which is named); `_MESSAGE_USED`; `_MESSAGE_REPLACED`; `_NOT_ASKED`.
- **Cannot be proven by this road** (`EXTERNAL_WALLET_PROOF_NOT_BY_THIS_ROAD`, and on the row before any press): a contract's address the estate's table names; a Solana account no key produces; a point of small order of Ed25519, the network's own all-zero address among them, against which a "signature" can be made with no key; a script's address of Bitcoin; a row now the estate's own. Never a weaker sign: no contract is asked whether it agrees.
- **Never a key** (`EXTERNAL_WALLET_KEY_NOT_ACCEPTED`): every field of the register's forms is judged first for the shape of a private key or of a recovery phrase (`keyShapeOf`): thirty-two bytes in hexadecimal; a Bitcoin key in its import format; an extended private key; a Solana key pair in base58, in hexadecimal or as a list of numbers, told from a signature by its second half being the public key of its first; twelve words or more all of the list recovery phrases are drawn from. The refusal carries the field's name and the shape's, never the content; the routes' bound on a field was widened so that such a thing reaches this judgment and is not answered as a string too long.
- **The trail**: `external_wallet.proof_asked`, `external_wallet.control_proven`. A signature that proves nothing writes no row.
- **The sentence of the act of adding one** now says "When it was added, nobody had proven to AER 360 who controls it.", which stays true of a wallet proven since.

### Group 2. Put forward as a payee, by the payees' own road

`POST /v1/external-wallets/:id/payee` in `routes/externalwallets.ts`; reads in `services/externalwallets.ts`.

- **One press** asks `POST /v1/payees` as the presser, through the application's own router, so that road's own door judges it to the last judgment: who may propose (an author), the address's form, the charter's word on the network and on a venue's contract, the Bitcoin door. **This is the one place that road is asked. Nothing of it is changed, and no rule of it is restated.**
- **Nothing is approved and nothing shortened**: the address is written `proposed`. Sending it for approval and approving it are the Payees page's own presses, under the charter's count.
- **What it carries**: the wallet's own name as the payee's name, and nothing else of the payee. What the address is stands in `external_wallet_put_forwards`, which only the press writes: which address, from which wallet, which proof stood, who pressed and when; the payees' read says it beside the address (`putForward`). (As first built: the payee's name, "`<name>` (this estate's own external wallet; control proven on `<day>` (UTC) by a signed message)", the label "Own external wallet" and references. The security reading, finding 1, below.)
- **Already a payee's**: read first, plainly, in the spelling the payees' roads compare an address in, in any standing; and read again under a lock of the estate's own at the head of the transaction that writes the proposal (the security reading, finding 2, below: as first built the lock and a transaction were held across the whole inner request). The press says so and adds nothing.
- **Refusals**: the payees' road's own, as it said them. One of this register's own, `EXTERNAL_WALLET_NOT_PUT_FORWARD`: the row is now the estate's own, or the road's answer could not be read.
- The register's read says `payee` of each wallet and `mayPropose` of the reader. One kind of the trail, `external_wallet.put_forward_as_payee`.

### Group 3. Its movements

`apps/server/src/services/externalwalletmovements.ts` (new); `GET /v1/external-wallets/:id/movements`; two tables by the migration named for the movements; `apps/web/src/screens/ExternalWalletPage.tsx` at `/external-wallets/:id`.

- **The round** is started by the schedule's one call (`readExternalWalletsAtLatestClose`), after the balances, and is handed what is left of that call's bound of time.
- **On an EVM network**: the block both doors call final is asked once for the network. A wallet no round has read begins there and nothing before is read. Later rounds read from its place to the final block: ranges of at most `TOKEN_TRANSFER_RANGE_MAX_BLOCKS`, a range too large halved down to one block, at most `INCOMING_WATCH_RANGES_PER_PASS` ranges of a network in a round. The filter names the wallet's address and the contracts of the tokens the estate lists there, and no other. Wallets read to the same block are asked for together. What was read and the place past it are one write.
- **Not read is said**: a stretch that failed keeps its place, with the reason in the close's manner (`sourceRefusedReason`: a code and a cause, never a door's address) and since when; it is asked again at the next round. Where the doors do not both say what is final, nothing is read and that is the reason.
- **The page**: "AER 360 reads this wallet and does not hold it. A movement shown here is no deposit of this estate: it is in none of this estate's books or totals, it is in neither Arrived nor Spam, and nothing can be done with it from here."; which movements are shown; twenty-five to a page (the page size of Incoming transfers, `INCOMING_TRANSFERS_PAGE_DEFAULT`), newest first, older ones page by page, each with its date, its amount, the other address with what the estate's registers say of it, and the transaction (the security reading, finding 4, below: as first built there was one page, and an address was shown bare); from when to when it was read; and everything not read, each in a sentence. No control but the two that walk its pages, and no link that leaves AER 360.
- **Never a deposit**: tables of their own, referencing nothing the estate's books, totals, Arrived or Spam are read from. No deposit, no valuation, no row of the trail.

**How it meets the owner's rule for the watcher (14 December 2026).** The watcher follows the networks the clients selected and no other. An external wallet on a network is that estate's selection of that network for that wallet: a person of the estate chose it when they added the wallet. This reader asks a door only of a network on which an external wallet of the estate stands, only of that wallet's address, and asks nothing where none stands. The watcher's list, places, filter and judgment are untouched; no external wallet's address is in its filter.

**What one external wallet adds to a round, in requests.** Read in the code, not measured.

- *EVM*: the final block, once for each network of the estate with an external wallet: four requests (the tag of each door, and the block at the lower number from each). Where nothing new is final, nothing more. Otherwise, for each range of up to 500 blocks: six requests (each door's head, the range's last block from each, the logs from each) and two for each further block that holds a transfer. A wallet alone on its network adds all of that; a second wallet read to the same block adds nothing but its address in the filter.
- *Bitcoin*: one read of the address by the estate's reader: every source's tip, the block at the agreed tip, and the address's history page by page from every source.
- *Solana*: nothing.
- A round runs wherever the schedule calls the reading: at each wake (fifteen minutes by default) and after each close it completes.

### Group 4. Bitcoin

In `services/externalwallets.ts`, `externalwalletreading.ts`, `externalwalletmovements.ts` and `externalwalletproof.ts`.

- **Offered** where the deployment's Bitcoin road is built for the Bitcoin network. The test network is offered to nobody.
- **The address** is read by `readBitcoinDestination`: a key's SegWit address, a key's older address, and the two addresses of a script; a Taproot address, a test network's and a failed checksum are refused in that code's sentence.
- **Not the estate's own**: a wallet's Bitcoin address is derived (`walletBitcoinAddresses`, called and not changed), only where an address of Bitcoin is judged.
- **Read at the close** by `TwoSourceBitcoinReader.addressOutsideTheEstate` (the security reading, finding 5, below; as first built by `address`, the read of the estate's own bitcoin): the balance in blocks at the agreed tip, priced as the close prices. Silent sources, sources that differ on the address, and a road closed or stopped, are written not read with the reason.
- **Movements**: in and out, the difference where one transaction did both; none in no block; no other address, which the sources do not name.
- **Proof**: Bitcoin's signed message, for a key's own address in both forms, the key recovered with `ethers` and the address derived by the repository's own code. A signature made with an uncompressed key is not read. A script's address cannot be proven and says so.

### The manual, the changelog and this record

The Client Manual, edition 0.36 (built as 0.35; numbered by Spec AER360-JOIN-2, after the floor's): chapter 6 under External wallets, Reference B (nine refusals, eighteen for the room), chapter 18's note, `MANUAL_VERSION` 36. `CHANGELOG.md`, one entry at the head. One closing section in the first part's record.

## Every enforcement site touched

- **The register's door** (`addExternalWallet`): a key is refused first; Bitcoin's network and forms are admitted.
- **The register's read** (`readExternalWallets`): four fields of the proof, one of the payees' register, one of the reader.
- **The roads of the proof, of the press and of the wallet's page** (new).
- **The Holdings read** (`externalLinesAtClose`): the statement only. No line and no figure.
- **The nightly reading** (`readExternalWalletsAtLatestClose`): Bitcoin's draft, and the round that follows it. What it writes of any other wallet is as it was.
- **The payees' road**: asked once, changed nowhere.
- **Not touched**: the question catalogue and the compiler; the watcher and the Spam list; the connections; the payees' roads and rules; how the estate's own Bitcoin is held, read or paid; `destinationlaw.ts`, `execution.ts`, `setgates.ts`, `changequorum.ts`, `approvallaw.ts`; the close's rows, file and digest.

## Every decision taken without an answer

No question was put to the owner. Each is the builder's reading and can be turned over at the pull request.

1. **Ed25519 is checked with Node's own standard library.** The repository had no production check of a Solana signature; `node:crypto` is the library the server already hashes with, and no dependency was added. **The other road** was to say that Solana cannot be proven.
2. **A Solana message is signed as its own bytes**, as a wallet's "sign message" does. The envelope some command-line tools put around a message is not read.
3. **A point of small order is no key.** Such an address is told it cannot be proven.
4. **An EVM address that holds code under a delegation by its own key** is not told apart: no code is read at all (said first, 2).
5. **One refusal for "another address" and for other words signed** (said first, 4).
6. **A signature that fails is checked against the message that last proved the wallet and the one the newest asking replaced**, so that each is said as that, and against no older one. (As first decided: against every older message of the wallet, with no bound. The security reading, finding 3, turned that over; no figure was made for it.)
7. **A refused signature writes no row of the trail**, as a refused addition writes none.
8. **The press writes a `proposed` address and does not send it for approval.** "One press that makes an ordinary proposal": sending it on is the Payees page's own press, where the charter's count is said.
9. **Already a payee's in any standing**, rejected and removed among them: the press says where it stands and adds nothing.
10. **Who may press is the standing the payees' road asks of a person who proposes an address.** As first decided, reaching the press asked only a signed-in person of the whole estate, and an approver was refused by the payees' road, inside. The security reading, finding 2, turned that over: the standing is asked at the press's own door, in the same refusal, and the payees' road judges it again.
11. **The mark is a fact of its day.** A proof brought later is said on the External wallets page and not on the Payees page. (The decision as first taken put the mark in the payee's name; the security reading, finding 1, turned that over: the mark is the press's own record.)
12. **The round is started by the reading's call**, since the schedule's file is outside the fences. It can run more than once in a wake that closes several nights; a round with nothing new final asks the final block and nothing else.
13. **A network whose doors do not both say what is final is not read.** The watcher's setting of a depth by network is the owner's for the watcher, and was not borrowed.
14. **The past is not read**, as the watcher does not read it.
15. **A page shows twenty-five movements**, the page size of Incoming transfers, newest first, and older ones are reached page by page. (As first decided no second page was built; the security reading, finding 4, turned that over.)
16. **Bitcoin is offered by the deployment's road, not by a charter's answer.** Whether the company holds bitcoin is asked of the estate's own wallets; an external wallet is read, never paid.
17. **A difference between the Bitcoin sources on an external wallet's address stops nothing**: that wallet is written not read. (As first decided the stop of the road, the reader's own rule for the estate's own bitcoin, was kept for these addresses too. The road is the deployment's, so one person's entry could stop bitcoin for every estate; the security reading, finding 5, turned that over.)
18. **The migrations are 0064 and 0065, and the edition 0.36** (0063, 0064 and 0.35 as built). The join gives the three branches their final numbers: Spec AER360-JOIN-2 gave these, after the floor's migration 0063 and its edition 0.35.
19. **The test databases** were `aeraccounts_test_ext3a` and `aeraccounts_test_ext3b`.

## The tests

Red at `5c1ff22a` by what main lacks; not run there.

- **The proof** (`routes/externalwalletproof.test.ts`, 20): a good signature on an EVM network and on Solana, recorded with who, when and the message; a wallet without a proof beside one with; each refusal by its sentence; a message used twice; a newer asking replaces the older; no time limit; a new proof kept; a contract's address, an account no key produces and a point of small order; a key or a phrase in any field, kept and said back nowhere; who may; the database's guards.
- **The payee** (`routes/externalwalletpayee.test.ts`, 7): one press, proposed, nothing approved; the charter's count then governs; the mark and the proof on the proposal and on the approved payee; already a payee's; who; the payees' door's own refusal; a row now the estate's own.
- **The movements** (`services/externalwalletmovements.test.ts`, 9): begins at the final block; arrivals newest first; a token not listed; never a deposit and no figure moved; a stretch not read, said and then read; the bounds; the watcher's rule; every listed token; Solana; the page's sight and the schedule's call.
- **Bitcoin** (`routes/externalwalletbitcoin.test.ts`, 6): registered and its forms; read at the close by two sources and shown; one source silent; movements in and out; the proof in both forms; a form that cannot be proven.
- **Holdings** (`routes/externalholdings.test.ts`, 1 added). **The pages** (`externalwallets.test.tsx`, 8 added; `externalwalletpage.test.tsx`, 3). **The manual** (`library/manual.test.ts`, 1 added).

## Each existing test that was changed, and why

No assertion was loosened.

1. `routes/externalwallets.test.ts`: the sentence of the act of adding one, which now says what was so when it was added.
2. `apps/web/src/screens/externalwallets.test.tsx`: the fixtures gain the fields the answer gained; the help's sentence "It is not a payee, …" is the sentence that is now so.
3. `library/manual.test.ts`: ten assertions that hold the standing edition follow it to 0.36 (0.35 as built); the count of the room's refusals is eighteen; "An external wallet is not a payee …" and "What arrives at one is not watched" are turned, each with a line saying what it held.
4. `library/lookup1.manual.test.ts` (three) and `services/specplain2.personlimit.test.ts` (one) follow the edition.

## What ran, and what did not

On the builder's machine, 18 December 2026, on the last code. `./ci.sh` was not run as one command.

- **`yarn install --frozen-lockfile`**: ran.
- **Lint**, `node_modules/.bin/eslint . --ext .ts,.tsx`: no error, nine warnings, in eight files none of which this work touches.
- **Type check**, `tsc --noEmit -p` for `packages/shared`, `packages/solana`, `apps/server` and `apps/web`: each printed nothing.
- **`packages/shared`**: 39 files, 706 tests, all passed. **`packages/solana`**: 4 files, 39 tests, all passed. **`apps/web`**: 57 files, 982 tests, all passed.
- **`yarn build`**: "Done in 37.40s."
- **`apps/server`, in `aeraccounts_test_ext3b`: 72 test files ran, all passed, 1,431 tests.** They are: the nine suites of external wallets (95); the library's seven with `specplain2.personlimit` (173); `routes/actions`, `aer360`, `frontdoor`, `completed`, `holdings` (96); `routes/holdingsatconnections` (three), `incomingtransfers` (three), `payeeremoval` (two), `payeevenue`, `exports`, `networks`, `networkdoors`, `wallets.closegaps`, `overview.railgaps` (198); `services/closeread`, `dailyclose`, `consolidation`, `holdings.networks`, `sol114.holdings`, `actionwords`, `wordinglaw`, `incomingwatch.migration`, `seeddemo`, `http`, `config` and the suites of `db` (149); `services/incomingwatch`, `incomingwatch.deposits`, `incomingwatch.thelist` (two), `incomingwatch.ownmoves`, `chains.incomingtransfers` and the two of `services/bitcoin` (234); `routes/payees`, `connections` (four), `departments`, `guide`, `library`, and `services/counterparties.tworoads`, `whitelistentry`, `mirrorstatus`, `listlookup` (231); and `routes/bitcoinsent`, `bitcoinheld`, `agentnetworks`, `approverseats` (255), which finished green inside a run that was stopped at ten minutes.
- **Every other suite of `apps/server` was not started**, about a hundred and fifty files: two runs by folder were stopped at the ten-minute bound with four and eighteen files done, single suites taking one to three minutes each here. Among them are the ten that stand on built contracts (`routes/dashboard`, and `services/ceilingsroad`, `execution`, `gasroads.walk`, `runroad`, `spec110a.pay`, `spec110b.approve`, `spec117.sandbox`, `specone1b.limit`, `specplain2.limits`), which were left off every command.
- **The contracts phase, the secret scan and the money-path scan** were not run. Read against what was added: no credential is written, and no `parseFloat` or `toFixed` is added to the server. (As first written this said that no key is written either, the suites making their own. One was: a Bitcoin key in its import format, in two suites. The security reading, finding 8, below; it is gone and a suite holds that none stands.)

The session runs the whole gate on the owner's machine before the merge.

## What the doorway refused, and what was done

Nothing refused was run another way.

1. Two type checks written with an expansion after them were refused; the owner's line said to write them plainly, and each was run by itself.
2. One reading of a file with a program the doorway does not read was refused; the file was read with the read tool.
3. One script that rewrote a test file was refused (rule 197); the three changes were made with the edit tool.

## What waits on the owner

- **A read of what leaves an address and of a network's own coin on an EVM network, and any read of transfers on Solana.** Until there is one, those movements of an external wallet are said as not read.
- **A read of an address's code through the two doors**, so that every contract's address is told it cannot be proven.
- **A live mark on the Payees page** of an external wallet's proof. The Payees page now says the mark from the press's record, as a fact of the day the wallet was put forward; whether it should follow a proof brought afterwards is the owner's.
- **How many people must ask for a message, bring a proof or put a wallet forward.** The charter was never asked. One person's act is enough.
- **Whether the press should also send the address for approval** (decision 8).
- **Whether a network without finality should be read to a depth** (decision 13), and whether the past should be read (decision 14).
- **Whether a movement below some amount should be shown apart, and whether the rows written for one wallet in one round should be bounded.** Each is a figure, and no question asks for one (the security reading, finding 4, below). The further pages are built.
- **Whether Bitcoin for an external wallet should follow the charter's answer** (decision 16).
- **The suites of the server that were not started here**, the contracts phase and the whole gate.
- **The final numbers of the two migrations and of the manual's edition**, at the join.
- Everything the first part's list names that is not built here: renaming, a reading on demand, a total across the two headings.

## The security reading of this pull request at `e579cf4`, and what was done

The Fleet's security reading of pull request 185 found eight things: one of medium weight, three low, four informational. It was answered on this branch by a builder started for that alone (Reader's repair 238), one commit for each finding fixed, each with its test. The reader could not open the files the changed code calls; where a finding rested on one of them, it was opened here and what it holds is said.

### Finding 1 (medium). The mark of an external wallet put forward as a payee was text any author could type

**What was so.** The press said that the address was "this estate's own external wallet", and how its proof stood, in the payee's name, its label and its references. All three are ordinary fields of `POST /v1/payees`. Shown at `e579cf4` by a run: a proposal typed by hand with the genuine one's name, label and references, for another address, was answered by `GET /v1/payees` equal to the genuine one in every field but its ids and its address. The Payees page shows a payee by its name, and the manual told the people who approve to read it there.

**What is so now.**

- **The mark is a row only the press writes**: `external_wallet_put_forwards` (migration `0066_an_address_put_forward_from_an_external_wallet_is_marked_by_the_press`; `0065` as built): the address of the payees' register, its payee, the external wallet, the proof that stood (null where none did), who pressed and when. Never updated, never deleted. No road takes any of it from a request.
- **It is written inside the transaction in which the payees' road writes the proposal.** That road must know the request in its hands as the press, and what the press sends is what anybody may send. So the press opens a ticket in the server's memory for its one proposal (`services/externalwalletpress.ts`): thirty-two random bytes, sent with the inner request and to nobody, redeemed once, and good only for the same estate, the same person and the one address of the wallet's row. A request without one, or naming one nobody holds, is the ordinary proposal it always was, with no mark. **This changes the payees' road** (`routes/payees.ts`), which the first builder's fences kept untouched and the reading names: it redeems the ticket after every judgment it makes, and calls the press once inside its transaction. No judgment of it is changed, and no rule of the register is restated in it.
- **The payee is proposed under the wallet's own name**, with no label and no reference. `externalWalletPayeeName` and `EXTERNAL_WALLET_PAYEE_LABEL` are gone.
- **The payees' read says the mark beside the address** (`PayeeAddressView.putForward`, `putForwardMarksOf`), in the server's sentence (`payeeAddressPutForwardSaid`), and the Payees page shows that line in the address's cell and reads nothing from a name. Its help, the External wallets page's help and the manual say that only that line says it, and that a payee's name is its proposer's own words.
- **The first lesser vector: "this estate's own" rested on one member's word.** The sentence no longer says it. It says the address was put forward from the estate's register of external wallets, under which name and BY WHOM it was added there, who put it forward and when, and how the proof stood, with WHO BROUGHT it; that a proof says the holder of the key signed on that date and does not say who holds the key; and that adding, proving and putting forward are each one person's act and none approves the address. How many people must add, prove or put forward is still the owner's (the charter was never asked).
- **The second lesser vector: quotation marks in a wallet's name.** Where a name is set inside a sentence that attests (the mark, and the statement under Holdings' second heading), it stands between the sentence's own marks and every double quotation mark inside it is written as a single one (`namedInASentence`). The name is kept and shown as given wherever it stands alone. No name is refused for it: names that stand in a deployment's register were admitted with any marks.

**Not done, and why.** `POST /v1/payees` does not refuse a name that says "this estate's own external wallet". The reading offered that as what to do "until" the mark is out of text a person can write; it is out. A refusal of a phrase is a filter by shape, which a different apostrophe passes, and a payee's name could always say anything. What a name says is believed for nothing, and the pages say so.

**Tests.** `routes/externalwalletpayee.test.ts`: one case added (a payee typed by hand in the press's first words, with and without a ticket's name on the request, and an address added by hand to the press's own payee, carry no mark; the database refuses to change or delete a mark; a wallet since removed is said so) and one for the quotation marks; three cases follow the name, each with a line saying what it held. `routes/externalholdings.test.ts`: the statement with a worded name. `apps/web/src/screens/payeeregistry.test.tsx`: the line beside the genuine address and none beside the hand-written one. `library/manual.test.ts`: one case. The page's register carries the line.

### Finding 2 (low). A transaction and an estate-wide lock were held across a nested request, and a viewer could reach the lock

**What was so.** The press opened a transaction, took `pg_advisory_xact_lock` on the estate's key in it, and then awaited the whole of `POST /v1/payees`, which works on other connections, as did the row of the trail. The reader could not open the pool: it is `postgres(url, { max })` with ten connections by default (`db/client.ts`), one pool for every estate, and no timeout is set on waiting for one. So each press at one moment held a connection while it waited for the lock, and the press that held the lock waited for a connection. Shown by a run on the commit before the fix: twelve presses at once for one wallet were never answered, and the server answered nothing after them (the harness's pool holds five). And the door asked only `viewer`: a viewer's press for a wallet that does not exist was answered 404, from beyond the door.

**What is so now.**

- **The standing is asked at the press's own door**, before anything is looked up: `author`, which is what the payees' road asks. The refusal is that road's, to the letter (the suite holds the two equal). The payees' road judges it again.
- **No transaction and no lock is held across the inner request.** The standing of the address is read plainly; where it is already a payee's, the payees' road is not asked.
- **The lock is taken where the write is.** The payees' road has no rule of its own against the same address under two payees (`payee_addresses` is unique within one payee), so the reading's "rely on the payees' road's own duplicate rule" had nothing to rely on. The press redeemed by that road (finding 1) is called at the head of its transaction (`before`): it takes the estate's lock there and reads the standing again. The lock is held for that one short transaction, on one connection that waits for no other. The press that came second is told the address is already a payee's and adds nothing.

**Tests.** `routes/externalwalletpayee.test.ts`: one case added (twelve presses at one moment are each answered, one proposal, one mark and one row of the trail are written, and the server answers on; a viewer is refused at the door for a wallet that stands and for one that does not). The case of who may press follows the door: its title, and the narrowed sight is held of a person who may propose, each with a line saying what it held.

### Finding 3 (low). A refused signature was checked against every message ever given, and nothing bounded them

**What was so.** Each asking writes a row the database never deletes, and nothing limits how often a message is asked for. A signature that did not prove the wallet was then checked against every message ever given for it, each check a key recovery (`ethers`' `recoverAddress`, which is synchronous in the server's process, as the reader expected) or an Ed25519 verification, inside a transaction holding the wallet's lock. Shown by a run on the commit before the fix, with the recoveries counted: a refused signature cost four recoveries after two askings and fourteen after twelve.

**What is so now.** A signature is held against three messages of its wallet, whatever was ever given for it: the one that waits (the database holds at most one), the one that last proved the wallet, and the one the newest asking replaced; each read by itself, one row. And against the message that waits for each other wallet standing in the estate: one for a wallet at a time, by the database's own index, so as many as the estate's other standing wallets, which the deployment's figure bounds. **No figure was made**: it is the newest of each kind, which are the messages a person who signed in good faith has signed. The signature of an older message is refused under `EXTERNAL_WALLET_PROOF_OTHER_ADDRESS`, whose sentence is so of it: it is not this address's signature of the message asked, and if this wallet's key did sign, it signed other words. Nothing untrue is said, and no sentence changed.

**Not done, and why.** How often a message may be asked for is not limited. A limit is a figure, and the charter was never asked for one (the Standing Law: no floor, no habit, no default). With the check bounded, an asking costs what it writes: one row of the proofs and one row of the trail, by a signed-in author or approver of the estate, named on the trail, as adding and removing a wallet does. Whether askings should be limited, and to what, waits on the owner.

**Tests.** `routes/externalwalletproof.bound.test.ts` (new, two cases), which counts the recoveries the server makes by standing in front of `recoverAddress` and passing every call through: the cost after twelve askings is the cost after two; the message the newest asking replaced and the one that last proved are still said as that; a message replaced long ago is refused in the general sentence and costs no more; and the messages waiting for other wallets are one for each, however often each was asked for. The twenty cases of `routes/externalwalletproof.test.ts` pass unchanged.

### Finding 4 (low). Anyone who can send a listed token could push every real movement off a wallet's page and put addresses of their choosing on it

**What was so.** Every arriving transfer of a listed token above nothing is written and shown, with the sender's address in full. The page showed the newest twenty-five and there was no other page. Shown by a run on the commit before the fix: after one real arrival and thirty transfers of one unit, the real arrival was on no page, and the answer said older movements "are not shown on this page".

**What is so now.**

- **The further pages.** `GET /v1/external-wallets/:id/movements?cursor=…`: the answer carries `nextCursor`, in the manner of the Incoming transfers page's (the block's time, the block, the place in the transaction, the row's id; each figure bounded to what a row can hold; a cursor that is none refused as malformed). The page walks newer and older. The page's size is still the Incoming transfers page's own.
- **Each other address is said as what the estate's own registers hold of it** (`counterpartySaid`): an approved address of a payee, by the payee's name; one of the estate's own wallets, by its name; or in neither register. An address entered under a payee and approved by nobody is not known. **A look-alike is marked as a possible imitation** (`imitation`), by the one test the Incoming transfers page marks a sender by (`knownAddressesOf`, `imitationOf`, of `services/incomingtransfers.ts`, which are exported for it and not changed): no second home was made for that law. Two reads for a page, whatever the page holds.
- **The page says above the addresses** that anybody can send from an address of their choosing, that an address is no payee's for being shown there, and never to take one from the page to pay it.

**Not done, and why.** Movements below a threshold are not marked or set apart, and the rows written for a wallet in a round are not capped. Each is a figure; the repository's own account of arriving transfers says of exactly this, "NO FLOOR … a figure below which it would be called something else is the client's answer to a question" (`services/incomingtransfers.ts`), and the Standing Law forbids a floor no charter answer authorizes. A cap would also leave real arrivals unwritten behind a stranger's. What a stranger can still do is make the table grow, one row for each transfer they pay the network for; the rows are read through the index of the wallet's newest, so a page costs the same however many there are. Both wait on the owner, and on a question.

**Tests.** `services/externalwalletmovements.test.ts`: one case added (thirty transfers of dust do not take a real arrival off the wallet's pages; the page behind by its cursor, nothing twice and nothing lost; an approved payee's address, a stranger's, one approved by nobody and a look-alike each said as what it is; malformed cursors refused; another estate's request refused). `apps/web/src/screens/externalwalletpage.test.tsx`: one case added, and the fixtures and two assertions follow the answer, each with a line saying what it held. `library/manual.test.ts`: one case. The page's register carries the three sentences.

### Finding 5 (informational). An address chosen by one member was asked of the deployment's shared Bitcoin road at every wake

**What the reader could not open, and what it holds.** `services/bitcoin/road.ts` and `sources.ts`. The road is one object for the deployment (`ctx.bitcoin`), and its own account says "THE ROAD IS THE DEPLOYMENT'S AND NOT ONE ESTATE'S". `TwoSourceBitcoinReader.address` stops it where the sources still differ on a second round (`stopRoad`): every later read of every estate, and every payment's read, is refused `BITCOIN_SOURCES_DISAGREE` until a run of probes agrees ON THE READ THAT STOPPED IT, which is that address. So what the reader could only suspect is so, and it is more than informational: one author or approver of one estate, by entering an address on which the sources differ, stopped bitcoin for every estate for as long as they differed on it. Shown by a run on the commit before the fix: after one reading of an external wallet whose address the two sources differed on, the road stood `stopped`.

**What is so now.**

- **A read of an address that is not the estate's own stops nothing.** `TwoSourceBitcoinReader.addressOutsideTheEstate` (new; `sources.ts`): the same read by the same rule (every source asked, a figure stated only where all agree, at the lower tip, silence as silence), but where the sources differ the asker is answered `differed`, in a sentence, and nothing is latched, no probe begins and the desk is not told. It counts nothing towards the road's own judgment of competing blocks. Its readings are kept and shared apart from the estate's own, since one address can be one estate's own and another's external wallet. A road that is already stopped refuses it as it refuses every read. **`address`, the stop, the probes and every read of the estate's own bitcoin are as they were**; the suite of the road (114 cases) passes unchanged.
- **Both readers of an external wallet's bitcoin use it**: the balance at the close (`bitcoinDraftsOf`) and the round of the movements (`roundOnBitcoin`). The wallet is written not read, with the reader's sentence, on its row and on its page.
- **The round's bound of time is honoured between one Bitcoin wallet and the next.** Once it has passed no further wallet is begun and nothing is written of the ones not come to; the next round reads them.

**Not done.** A very busy address is read as far as the road's own bound of pages (`maxHistoryPages`) and one read's deadline allow, as an address of the estate's own is; that bound was the road's before this work and is not changed.

**Tests.** `routes/externalwalletbitcoin.test.ts`: two cases added (a difference on an external wallet's address leaves the road open and the wallet not read, at the close and on its page, while the estate's own read still stops the road, a stopped road refuses the external read too, and the wallet is read once the sources agree; and the bound of time between two wallets, with the round's own clock). `library/manual.test.ts`: one case.

### Finding 6 (informational). The small-order filter for Solana compares only canonical encodings

**Contested: it is not a fault.** The reader could not open `@aerkey/solana`. `judgeSolanaAddress` judges the thirty-two bytes by `isOnCurve` (`packages/solana/src/address.ts`), which masks the sign bit and answers false for every y at or above p ("`if (y >= P) return false`"). So an encoding whose y is p or p + 1 is not admitted as a key's address by that judgment: `cannotBeProvenBy` tells such a wallet that no key produces its address and that it cannot be proven, before `isSmallOrderPoint` is ever asked; and the check of a signature (`readSolanaSignature`) answers false for an address that judgment does not pass, before Node's Ed25519 is asked anything. Verified by a run that was not kept: all nineteen values of y from p to 2^255 − 1, with either sign bit, are judged `off_curve` and are told they cannot be proven. Nothing was changed.

### Finding 7 (informational). The refusal of a key is a filter by shape, and the fields it guards were widened to a thousand characters

**What the reader could not open, and what it holds.** The refusals and the logging. `registerErrorHandler` (`http.ts`) logs a refusal's code and the road and nothing of the request, and answers a schema's rejection with the field and the schema's own message, never the value. Of the three fields' later judgments one said a value back: a word that is no network was refused `CHAIN_NOT_SUPPORTED` with the word in `detail.chain`. Shown by a run on the commit before the fix: a recovery phrase of the French list, in the field of the network, came back whole in the answer.

**What is so now.**

- **No judgment of the three fields says back what it was handed.** The network's refusal names the field and no word. The address's names the network and the form; the name's says its length, or the one character it may not begin with; a body past the bound is the schema's refusal.
- **The filter knows more shapes**: a phrase of twelve words or more of ANY of the ten lists `ethers` carries, set apart by spaces, lines or commas, numbered or not; and each shape of a key written in groups, with spaces, colons or dashes between (a Bitcoin key in its import format only where its own check holds, so a name of ordinary words run together is not taken for one).
- **The promise is worded as what is so**: "refuses one wherever it recognises it" beside the field for the signature, in the page's help and in the manual, which also says that a key and a phrase are known by their shape, that not every way of writing one down can be known, and to enter none.

**Not done, and why.** The network's bound was not narrowed again. The first builder widened the one bound so that a phrase pasted into the wrong box is told that it is a phrase, and not that a string is too long; that still serves a person. What the reading feared from the width, a secret reaching a judgment that says it back, is closed where it was. And an unrecognised secret of sixty characters or fewer entered as a NAME is kept as the name: no filter can know it, and the manual now says so in substance ("what it does not recognise it judges as what the field asks for").

**Tests.** `routes/externalwalletproof.test.ts`: one case added (nine ways a key or a phrase is written down, each in each of the four fields, refused as a key with nothing said back and nothing kept; and what is no key to the filter said back by no later refusal of any field). `routes/externalwallets.test.ts`: the case of a word that is no network follows the detail, with a line saying what it held. The page's suite: one assertion follows the sentence. `library/manual.test.ts`: one case.

### Finding 8 (informational). A Bitcoin private key in its import format was written as a literal in two test files

**What was so.** The suites of the proof and of Bitcoin handed the register one such key to see it refused, and wrote it out: the published example of the smallest key there is, which controls nothing of value, and a key of the main network in the repository all the same. This record said of what was added that "no key and no credential is written (the suites make their own keys and throw them away)", which was not so of that one.

**What is so now.** Both suites make the key they hand over from a key made there and thrown away, in the format a wallet imports one in, as every other key of theirs is made. And one suite holds it for the whole repository: `services/externalwalletnokeywritten.test.ts` reads every source file of the applications, the packages, the documents and the scripts and finds no string that has that format's shape and whose own check holds. It names a file and a line where it finds one, and never the string. Red before the fix by a run: the two files.

**Tests.** `services/externalwalletnokeywritten.test.ts` (new, two cases). The two cases that handed the key over pass with one made there.

### What ran for this reading, and what did not

On the builder's machine, on the last code. `./ci.sh` was not run as one command, and the whole of `apps/server` was not run: its suites take minutes each, as the first builder found.

- **Shown red before each fix, by a run**: findings 1 (a throwaway case at `e579cf4`, not kept), 2, 3, 4, 5, 7 and 8 (each finding's own new case on the commit before its fix). Finding 6 was verified by a run that was not kept, and contested.
- **Type check**: `tsc --noEmit` for `packages/shared`, `apps/server` and `apps/web`, each clean.
- **Lint**: `eslint . --ext .ts,.tsx`, no error; nine warnings, the nine that stood, none in a file of this work.
- **`apps/server`: 68 test files ran, all passed, 1,071 tests**, in three runs: every suite of external wallets (ten files, the two new ones among them), `routes/externalholdings`, the library's six and the three of `db` (252 tests); the payees' four suites, `routes/incomingtransfers` (three), `actions`, `aer360`, `holdings`, `holdingsatconnections` (three), `completed`, `frontdoor`, `bitcoinsent`, `bitcoinheld`, `networks`, the two of `services/bitcoin`, `services/closeread`, `wordinglaw`, `actionwords` and `http` (560 tests); and the suites of `services/incomingwatch` (sixteen), `chains.incomingtransfers`, `dailyclose`, `holdings.networks`, `listlookup`, `whitelistentry`, `mirrorstatus`, `counterparties.tworoads` and `routes/exports` (259 tests).
- **`apps/web`**, whole: 57 files, 984 tests, all passed. **`packages/shared`**, whole: 39 files, 706 tests, all passed.
- **Not run**: every other suite of `apps/server` (about a hundred and fifty files, the ten that stand on built contracts among them), `packages/solana`, the contracts phase, the secret scan and the money-path scan of `ci.sh` as that script runs them, and `yarn build`. The suite and the security reading run again on the new commits.

### What the doorway refused, and what was done

Nothing refused was run another way.

1. The first command, which joined the fetch, the checkout and a listing of the remote, was refused as not readable with certainty; each was run by itself, the remote by `git remote -v`, as the owner's line said.
2. Commands naming a program by a path outside the working folder, or joining two programs, were refused; each program was run by itself from its own folder.
3. A reading of a settings example file, a one-line program handed to `node`, a stream edit of a file, and `yarn workspace` were refused; the files were read and changed with the read and edit tools, and the type checks run by the compiler's own name.
4. One commit joined to a lint in one command was refused; the lint and the commit were run apart.

## The reading of `feba7e9d`, and where it is answered

The Fleet read this pull request again at `feba7e9d`, with no finding of critical, high or medium weight and three of low weight. The owner, 18 December 2026: "repair it". They are closed on this branch by Spec AER360-EXT-4, and the record is `docs/specs/aer360-ext-4-the-lows-of-pull-request-185-closed.md`: the two roads of the proof no longer hold the wallet's lock and one connection while they wait for another (found to be heavier than low: every estate could be left unanswered); a person's name can no longer close the quotation marks of the four sentences that still set one as it was given; and the wallet's page says an address is a payee's approved address, or the estate's own wallet, only where it is that on the movement's own network. Three things that record turns over of what is said above: the callback of the roads of the proof is handed the road's transaction (group 1); the three sentences of the press and of the row set the payee's name between their own marks (group 2); and `knownAddressesOf` of `services/incomingtransfers.ts`, said above to be exported and not changed, now answers the network of each approved address beside its two sets, which are as they were (the reading of `e579cf4`, finding 4).
