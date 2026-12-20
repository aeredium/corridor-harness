# Spec AER360-INV-1 — The inventory wallet: only it pays a liquidity provider, it is filled only under a written sweep rule, and its books attribute every amount to the wallet it came from

**The record of the work.** Branch `feat/aer360-inv-1-the-inventory-wallet`, begun at main `5c1ff22a` (pull request 184, version 0.184). Written 18 December 2026 by the builder. The brief is the AER PRODUCTS session's of the same day.

The owner, 18 December 2026, shown what is left of the list of gaps of 10 December: "Next is Gap 13. Let's do it now." And his standing law: "You cannot hard-code any number. The question is in the policy, and if the policy says one person can do that, then that's what it is. ... The customer decides the policy, and we do what the policy says."

## Said first

1. **WHOSE RULE IT IS.** These rules and these books are held by this estate alone. The access platform knows nothing of them and does not hold them. Where a payment is refused under one of the four sentences, it is AER 360 that refuses it, before anything is signed. No sentence of this work says, or lets a person understand, that the platform refuses such a payment; `packages/shared/src/inventory.test.ts` and `apps/server/src/library/inv1.manual.test.ts` read the words.
2. **THIS IS A JUDGMENT CALL: the estate's funding wallet is never named as inventory.** It is the wallet every run that names none leaves from; naming it would put every such run under the inventory's rule.
3. **THIS IS A JUDGMENT CALL: naming a wallet as inventory and ending that name, writing a sweep rule and ending one, attributing an amount and correcting the books are changes to THE MONEY RULES** (family `policy_mutation`, the charter's question C12B), because each changes where a wallet's money may go or whose it is said to be. Putting the liquidity provider's mark on a payee and taking it off is a change to THE APPROVED LISTS (family `whitelist_mutation`, question C12D): it is a change to the book.
4. **THIS IS A JUDGMENT CALL on the words "only when they must be sent to the provider": nothing here moves money by itself.** There is no scheduled sweep and no automatic one. AER 360 cannot know why money is moved, so what it holds is where the money may go once it is in the inventory wallet.
5. **THE RUN'S DIGEST DOES NOT COVER THE WALLET A PAYMENT CARRIES.** The digest and everything a signature covers are outside this work's fence and are not changed. The carried wallet is fixed in the transaction that enters the run, on a row of `inventory_payment_carries` that the database refuses to update or delete, is shown at the run's review and to each person who approves it, and is read from that row at every door. No approver's signature covers it. `services/inventory.walk.test.ts` holds that no road changes it after entry (the test tries the update and the deletion).
6. **ONE ROAD CANNOT BE HELD: an agent's own payments.** They are made at the wallet server, under the agent's own corridor, and pass none of this estate's doors (`packages/shared/src/levelstanding.ts` and the callers of the signing functions). Nothing of this work judges them. An agent's wallet can never be named inventory; but an agent whose corridor allows it could pay an address a marked payee holds, and this estate would not refuse it. THE AGENTS' ROAD WAS READ FROM ITS CALLERS AND NOT WALKED END TO END BY A TEST OF THIS WORK.
7. **WHERE THE CODE WOULD NOT ALLOW THE BRIEF AS WRITTEN.**
   - *The books are entered lazily.* The brief says swept in, paid out and returned "are entered when the payment is confirmed on its network". The four places that write a payment `confirmed` are in `services/execution.ts`, where this work may add ONE call at the place a destination is judged and nothing else. So the books are brought to the payments' own `confirmed` rows (`bringBooksToConfirmedPayments`, `services/inventorybooks.ts`) before every judgment of the four sentences and before every read of the books. An entry is made once and only once however often that is learnt (a unique index of the database on the payment and the kind), never from a request, and never before the row says `confirmed`. Between the confirmation and the next judgment or read no entry stands yet; no judgment and no page ever sees that gap, because each brings the books up first.
   - *`routes/views.ts` is touched in one place*, so that a run's view carries the wallet a payment carries to each person who approves it. The brief names "the runs' routes"; this file is where a run's view is built.
   - *Three test files of main follow the manual's edition* from 0.34 to 0.39 (0.35 as built; this work's edition is 0.39 by Spec AER360-JOIN-2, after the editions of the floor, the external wallets, the connections and the groups) (`library/manual.test.ts`, `library/lookup1.manual.test.ts`, `services/specplain2.personlimit.test.ts`), each assertion marked `(INV-1)`; and `packages/shared/src/foundersentence.test.ts` gained one row for the one new refusal a founder may meet. No case's body is changed otherwise.
   - *The books' entry holds the watcher's row by its id and by no foreign key.* A foreign key was written first; main's own suites of the watcher empty `incoming_token_transfers` alone and the database refused them. `incoming_transfer_marks.transfer_id` is held the same way at main, for the same reason. The migration says so.
8. **WHAT DID NOT RUN.** Ten suites of the server that stand on built contracts (named below); the contracts' own phase; `./ci.sh` as one command. **`yarn lint` was refused by the doorway at the end of the work**, in these words: "aercode-hook: DENY —  (rule 199 of policy q1-8c23b8e86282, leaf [0]; receipt rcp_bc2aaeedec06199bd7fa02ff0869c906; what the verdict could not see: command_line, network). The owner's policy refuses this call and it did not run; change course rather than retrying it." It was not run another way after that. Before it, the linter had passed over the whole repository on the tree as it stood after all of group 3's code; the only code changed since is one column of `db/schema.ts` (a foreign key taken off) and the migration's text, and the type check passes on both. **The final tree's lint is therefore not proven by a run.**
9. **THE NEW TESTS WERE NOT RUN AT `5c1ff22a`.** That each is red there is said by reading: every new suite imports a file of this work that main does not hold, and the cases added to main's three road suites call this work's helpers.

## What the repository held (read at main)

- Three levels of wallet (`packages/shared/src/levelstanding.ts`): 1, the estate's own, held for nobody; 2, custody, held for a named client who does not sign; 3, lending, held for a named client who signs. Each a row of `wallets`, with a key where the estate gave it one (`wallet_keys`). No kind called inventory.
- A run names the wallet it leaves from (`payout_sets.wallet_id`); none is the estate's funding wallet (`services/fundingwallet.ts`). A payment names no wallet of its own.
- No mark on a payee, no rule of which wallet pays whom beyond the charter's rule for destinations (`services/destinationlaw.ts`), no books.
- The destination is judged at four places: a run's review (`services/setgates.ts`), its creation (`createSet`, which runs the review again), each payment before anything is signed (`drivePayment`, `services/execution.ts`, with the look-up of `services/listlookup.ts`), and a held payment's release (`resolveHold`).
- EVERY ROAD BY WHICH A PAYMENT IS SIGNED GOES THROUGH `drivePayment`: the gas roads, the recovery account's road, Solana's and bitcoin's. `recovery/cancel.ts` and `recovery/replace.ts` sign no payment.
- One of the estate's wallets pays another as any payment: the paying run names the destination's address; under the charter's mode "only the list" that address must be on the approved list, under the other modes the charter's own rule for a one-off applies.
- The watcher of incoming transfers (`services/incomingwatch.ts`, `services/incomingtransfers.ts`) records a transfer between two of the estate's wallets as the estate's own move, in neither list. It watches the networks for which a row of `incoming_transfer_cursors` stands.
- A change is agreed under `services/changequorum.ts`: `assertQuorumNotRequested`, `changeGovernanceFor`, the digest on the change's row, `requireChangeSigner`, `changeSignatureVerdict`, each agreement under a passkey's step-up for the ceremony's purpose.

## What is built

### Group 1 (commit `848fd55`): the inventory wallet, the liquidity provider, the sweep rule, and how each changes

- **Tables** (one migration): `inventory_wallets`, `liquidity_provider_marks`, `sweep_rules`, `inventory_changes`. A name, a mark and a rule that ended keep their dates and the change that made and ended them. The database refuses every DELETE of the four.
- **Four rows of `CHANGE_CEREMONIES`**, and no rule of that file changed: `payees.liquidity_provider_mark` (`whitelist_mutation`, C12D); `inventory.wallet_name`, `inventory.sweep_rule`, `inventory.books` (`policy_mutation`, C12B).
- **Eight kinds of change, one table** (`inventory_changes`): the mark on and off; the name given and ended; a sweep rule written and ended; an attribution; a correction. A one-press change is a row too.
- **The road** (`routes/inventory.ts`, `services/inventory.ts`): `POST /v1/inventory/changes` asks; `…/:id/agree/options` and `…/:id/agree` agree under a passkey's step-up; `…/:id/withdraw` withdraws. A count in the request is refused `CHANGE_QUORUM_NOT_YOURS_TO_SET`. A governance that cannot be read refuses `CHANGE_GOVERNANCE_UNREADABLE` and nothing is changed. A person who may not sign is refused in the approval law's sentence.
- **What a change undoes is named before it is agreed** (`inventoryChangeUndoes`): the mark names the approved runs, leaving from wallets that are not inventory, that it will undo, or says that they could not be read and so are not known; ending an inventory wallet's name names the sweep rules that end with it.
- **The refusals of a wallet as inventory, each in its own sentence**: a wallet held for a client; an agent's; a wallet without a key; the funding wallet; a wallet a standing sweep rule sweeps from. A sweep rule out of an inventory wallet is refused. A name is not ended while the books hold any amount, attributed or not, or while a payment into the wallet or out of it has not ended: the refusal says which.
- **A change is judged again when it is carried out**, under the estate's inventory lock. Where it is no longer possible it is refused in words, the last agreement is not recorded, and the change still waits.
- **The trail**: `inventory.change_asked`, `inventory.change_agreed`, `inventory.change_withdrawn`, `inventory.change_carried_out`, shown on the Actions page in the group of the wallets.

### Group 2 (commit `ff5b9a9`): the rule at each payment, and the books it reads

- **Tables** (one migration): `inventory_book_entries` (the inventory wallet; the asset and the network; the amount as a signed whole number of the smallest unit; the wallet it is attributed to, or NULL for NOBODY; the kind; the payment or the incoming transfer it rests on; when; who) and `inventory_payment_carries`. The database refuses every UPDATE and DELETE of both.
- **The four sentences** (`services/inventorylaw.ts`), each a narrowing, each judged from the estate's rows at that moment: the standing names (`standingInventoryWalletIds`), every address a marked payee holds on the network whatever its standing in the book (`liquidityProviderAddresses`), the standing sweep rules, the books (`bookLines`) and what payments entered and not ended already carry (`carriedNotEnded`). Amounts are `bigint` throughout.
- **The wallet a payment carries** is `carriesWalletId` beside the payment on the wire (`routes/sets.ts`), fixed by `enterInventoryCarries` in `createSet`'s transaction. A payment that names one and does not leave an inventory wallet is refused as malformed. The idempotency fingerprint includes it where one is named.
- **Two payments together**: `enterInventoryCarries` takes the estate's inventory lock inside the creation's transaction and judges sentence 4 again under it. The test enters two together and one is refused.
- **A payment a sentence no longer allows, before signing**, is written `failed` by `inventoryLetsPaymentGo` in the existing kind `instruction.failed` with its own true words, nothing is signed, and the rest of the run goes on.
- **A sweep, a payment to a provider and a return are ordinary runs.** No door of their own, no shorter road, nothing widened. A wallet held for a client who signs is swept only with that client's signature, as every run of that wallet is, because the sweep is a run of that wallet.

### Group 3 (this commit): arrivals, attributing, the pages, sight, the manual

- **Arrivals** (`bringBooksToArrivals`): the watcher's rows are read, never changed. A transfer it recorded at an inventory wallet's address that is not the estate's own move, in a token the estate lists, is entered once as `arrived`, attributed to nobody. An amount attributed to nobody is carried by no payment.
- **Attributing and correcting** are changes of the ceremony `inventory.books`. An attribution never exceeds what stands with nobody and never names an inventory wallet. A correction is a new entry naming the entry it corrects and why, in the asker's words; it may not leave a line below zero.
- **The books beside the network** (`inventoryBooksView`): for each asset on each network the sum of the books beside the balance read from the network, with the moment of each; where they differ, by how much, which way, and that AER 360 does not know why. A balance that could not be read is said as one of refused, unreachable, malformed or answered with an error, or as not read on this deployment; the error's own text is never shown. A network the watcher does not watch is said in words.
- **The reads**: `GET /v1/inventory`, `/v1/inventory/books`, `/v1/inventory/books/entries`, `/v1/inventory/held-for/:id`, `/v1/inventory/entry-form/:id`.
- **The pages**: Inventory (`/inventory`, reached from the Wallets page); on each wallet's card, how much the inventory holds for it; on a payee, its mark; the payment's entry form from an inventory wallet offers only the liquidity providers' addresses and a return, and asks whose money the payment carries, offering only the wallets the books hold something for; the run's review, the Runs page and the approver's inbox say whose money a payment carries.
- **No total is changed.** Where the Inventory page shows an inventory wallet's balance it says how much of it the books attribute to clients' wallets.
- **The Client Manual, edition 0.39** (0.35 as built; numbered by Spec AER360-JOIN-2, in the order of the merges): chapter 6 ("The inventory wallet", under Wallets), Reference B ("Inventory"), Reference E, the note of the edition.

## Every enforcement site touched

| Site | File | What was added |
| --- | --- | --- |
| The list of ceremonies | `services/changequorum.ts` | four rows; no rule changed |
| A run's review | `services/setgates.ts` | one import, one call: `judgeInventoryAtReview` |
| A run's creation | `services/payoutsets.ts` | one import; the carried wallet in the fingerprint; one call in the transaction: `enterInventoryCarries` |
| Each payment before anything is signed, every road | `services/execution.ts`, `drivePayment` | one import, one call: `inventoryLetsPaymentGo` |
| A held payment's release | `services/execution.ts`, `resolveHold` | one call: `assertInventoryLetsRelease` |
| The runs' routes | `routes/sets.ts`, `routes/views.ts` | `carriesWalletId` on the wire; `carries` at review and on the view |
| The register's read | `routes/payees.ts` | the mark on a payee's row |
| The changes' road and the books' reads | `routes/inventory.ts`, `routes/index.ts` | new |

`services/listlookup.ts`, `services/destinationlaw.ts`, `services/approvallaw.ts`, the watcher, the catalogue, the compiler, the states and the digest are not changed.

## The roads, by name

| Road | Held | By |
| --- | --- | --- |
| The estate's own runs, the gas roads | yes | `services/inventory.walk.test.ts` |
| A wallet account's runs (a client's wallet) | yes | `services/inventory.walk.test.ts` (the sweep and the return) |
| The recovery account's road | yes | the INV-1 case of `services/recovery/payment.test.ts` |
| Solana's | yes | the INV-1 case of `services/sol114.walk.test.ts` |
| Bitcoin's | yes | the INV-1 case of `routes/bitcoinsent.test.ts` |
| An agent's own payments | **NO** | made at the wallet server; they pass none of this estate's doors |

A wallet's bitcoin address is no row of the register: it is derived (`walletBitcoinAddresses`) only where a payment in bitcoin is judged and an inventory wallet stands.

## The network fee, as found for each road

- **The gas roads**: the platform's sponsor pays; nothing leaves the wallet's balance of an asset the books hold. No entry.
- **Solana**: the fee leaves the wallet's own SOL and is not read back (`gasFeeNativeMinor` is null on these payments). Not known, so not entered; where the books hold SOL the books beside the network will differ by it, and the page says that AER 360 does not know why.
- **Bitcoin**: the fee is known and is taken from the wallet's own coin. A `network_fee` entry is made against the wallet whose payment it was, when the payment is confirmed.

## Decisions taken without an answer (the owner's ruling of 30 November 2026)

1. The checkout stood on main; the branch was entered with `git switch feat/aer360-inv-1-the-inventory-wallet`, a command the brief's list does not name, because the brief orders all work onto this branch.
2. `node_modules` was absent; `yarn install --frozen-lockfile` was run first.
3. **Under a count of one, one press carries the change out only where the presser may sign the change** (the family's roster, or the approver's standing where no roster stands) and the approval law's verdict counts them. Any other person's press asks only, and the change waits on one agreement.
4. Ending an inventory wallet's name ends the sweep rules that name it, by the same change, named before agreement; otherwise a rule would stand again, unasked, if the wallet were named again.
5. A wallet a standing sweep rule sweeps from cannot be named inventory.
6. The inventory's refusals at review are laid on the payment's row and on the existing destination gate; no new gate was named. A payment the charter already refused is not judged again.
7. **Nothing was widened for a sweep or a return.** Under "only the list" the inventory wallet's own address (for a sweep) and a client's wallet's own address (for a return) must be on the approved list as any destination; under the other modes the charter's rule for a one-off, and its caps, bind them. The manual says so.
8. "Watched" is read as: a row of `incoming_transfer_cursors` stands for the network. Only tokens the estate lists are entered as arrivals.
9. Sight: a narrowed person or a seated client receives only their own wallets' attributed lines and entries. Every figure that sums several wallets (what stands with nobody, the books' sum, the network's balance, the difference) is withheld from them, as are the providers, the changes and the counts; a wallet out of sight is answered as `unseenWalletRefusal` answers it.
10. The Inventory page has no entry in the sidebar: it is reached from the Wallets page, so that main's tests of the sidebar and its emblems are not changed.
11. The ten suites that stand on built contracts were left out of the gate with `--exclude`, and were not run another way.
12. The migration of group 2 was amended in group 3's commit (the foreign key to the watcher's table taken off, said first, 7). It had been pushed and never merged or shipped; a new test database was taken after it, as the brief orders, and the whole of the server's gate was run again on it.

## What ran

All on the final tree unless said. The server's suites ran on a fresh database of this branch's own (`aeraccounts_test_inv1d`, taken new after the migration's last change), one file at a time, in parts that together name every test file:

- `apps/server`: **247 test files, 4,408 tests, all passed**; 257 test files stand under `apps/server/src`, and the ten not run are: `routes/dashboard`, `services/ceilingsroad`, `services/execution`, `services/gasroads.walk`, `services/runroad`, `services/spec110a.pay`, `services/spec110b.approve`, `services/spec117.sandbox`, `services/specone1b.limit`, `services/specplain2.limits`.
- `packages/shared`: 40 files, 712 tests, passed. `packages/solana`: 4 files, 39 tests, passed. `apps/web`: 57 files, 976 tests, passed.
- The type check: `packages/shared`, `packages/solana`, `apps/server`, `apps/web`, each passed.
- `yarn build`: passed.
- The linter: passed over the whole repository before the last change to `db/schema.ts`; `yarn lint` at the end was refused (said first, 8).

**Not run:** the ten suites above; the contracts' phase; `./ci.sh` as one command; the new tests at `5c1ff22a`.

**A flake of main's own, met twice:** `routes/actions.test.ts`, "says by whom, on what and when", orders two rows of the trail written in one millisecond by a random id. It failed twice on an earlier database and passed untouched on the next run and in the final gate. This work does not touch it.

**What the doorway refused during the work:** a command joined to another and carrying a shell variable; a script fed to an interpreter on the command; `yarn lint` at the end; and, after the pull request was opened (number 188), `yarn workspace @aeraccounts/server test:db:drop` for the first of this branch's test databases, under the same rule 199. None was run another way. **So the four test databases of this branch still stand on the builder's machine, with their stores: `aeraccounts_test_inv1a`, `aeraccounts_test_inv1b`, `aeraccounts_test_inv1c` and `aeraccounts_test_inv1d`.** They hold only the tests' own doubles; the session or the owner can remove them with that command. The pull request's text was written before this refusal and does not say it; the doorway refuses a builder the editing of that text, so it is said here and in the closing report.

## What waits on the owner

1. **The bitcoin fee against sentence 4.** Sentence 4 holds a payment's amount to what the books attribute to the wallet it carries; it does not reserve for the fee. A bitcoin payment for the whole of a wallet's line, once confirmed, leaves that line below zero by the fee. Whether the fee should be reserved at entry, charged to the estate, or left as it is, is the owner's.
2. **A run's view names the carried wallet to everyone who may read that run.** Reads of a run are not narrowed by sight at main, and this work did not narrow them. A person whose sight is narrowed to one wallet and who may read a run out of an inventory wallet would read whose money it carries.
3. **Solana's fee is not known**, so the books do not hold it.
4. **The Inventory page is not in the sidebar.**
5. **The rule of one press under a count of one** (decision 3).
6. **Sweeps and returns under "only the list" need the wallets' own addresses on the approved list** (decision 7). Whether the estate's own wallets should stand on the list by themselves is a widening this brief forbids and the owner may ask for.
7. **The agents' road** (said first, 6): whether an agent's corridor should be held away from a marked payee's addresses is a rule at the wallet server and is not built.
8. **The books are entered at the next judgment or read after the confirmation** (said first, 7): if the owner wants the entry in the same transaction as the confirmation, `execution.ts` must be opened at its four confirming writes.
9. **The join with the builder of groups**: this work adds one call at each door, into `services/inventorylaw.ts`; nothing else of the doors is changed.

## What is not built

A question of the charter about the inventory. A scheduled or automatic sweep. A connection of any kind to a liquidity provider, a quote, a trade or a settlement with one. A wallet of any other new kind. Any rule that widens what the charter allows. Anything at the access platform. Any figure, limit or default of this work's own: `INVENTORY_ENTRIES_SHOWN` (200) bounds how many entries one read of the page returns and is no rule of money.
