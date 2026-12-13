# Spec AER360-HOLD-1 (AERAccounts) — Holdings by network and asset, opening into the wallets that hold them

Branch `feat/aer360-hold-1-holdings-by-network`, made at main `46a71f82` (10 December 2026, pull request 163, version 0.163). One draft pull request. This file records the ruling, what the repository held, what is built, where the code would not allow the brief as written, each decision the builder took, what did not run, and what waits on the owner. The brief is the law and this file is the record of how it was carried out.

## The ruling

A named person, 10 December 2026: "Insofar as the networks, they need to display the currency of the networks overall for the general view, but also they can be broken down by wallets and amounts. Example on Bitcoin: you can have 500 Bitcoins, and those 500 Bitcoins are, let's say, in 10 wallets. You can drill down and see which wallets have what."

## What the repository held

Each of the brief's three findings was read at `46a71f82`.

1. **The Wallets page gives one total and a list.** True. `GET /v1/aer360/wallets` answers the close's total, the count, and the wallets, which can be asked by holder, by asset and by amount. Nothing gave one line for each asset on each network, and no line opened into wallets.
2. **Whose figures they are.** True: the count is the register's and the total is the close's. Bitcoin has its own two roads, which read the chain now. It is also a position in the nightly close, on its own network, written by the close after the wallet's other positions.
3. **How sight is held.** True of the rows, the counts and the sums made from them: `closeRows` and `activeHoldersWithWallets` are narrowed before anything is added. **One figure is not as the brief says**, and is named under "Found, and left as it stands" below.

Two more things the page stands on, found while reading:

- **The close writes a position for every balance it reads, a zero among them.** The chain's reader answers every asset it knows on every network a wallet has an address on, so a close holds many positions of nothing. That is what "lines with nothing held" are.
- **The close does not record what it could not read by asset.** A wallet it could not read at all is named on its run (`close_runs.unread`) by its holder's name, its own name and a reason in words, the first two hundred of them, with the true count beside (`wallets_unread`). A wallet whose bitcoin alone was not recorded is named in the same list, and only the wording of its reason says that it is the bitcoin. Nothing there carries a wallet's id, an asset or a network.

## What is built

### 1. The Holdings page

`apps/web/src/screens/Holdings.tsx`, at `/holdings`, in the navigation as "Holdings", directly beside Wallets.

- Under the heading "Wallets of this estate", one line for each asset on each network: the network, the asset, the total in the asset's own unit, and its worth in the estate's display currency. Largest worth first. Bitcoin is a line like any other.
- Each line is a real button that says whether it is open. Pressed, it opens in place, in the row beneath, into the wallets that hold that asset on that network: each wallet's name and number, its holder, its amount and its worth, largest first. Several lines may be open at once.
- The page says when its figures were read, in one sentence: "These figures were read at the close of 10 December 2026, the end of that day in UTC." The date is written in the reader's own way of writing a date.
- Lines with nothing held are not shown. One control, "Show lines with nothing held", shows them, and with them the wallets read to hold nothing under an open line.
- One button, "Download every line and wallet as a file", gives the file.
- How a line is summed, why a line may give no total, what worth is, that a wallet created after the close is counted at the next one, and what the file holds are behind the page's one help. Every sentence the page puts outside it is registered in `apps/web/src/test/onthepage.register.ts` under what it is; none is of the seventh kind.

### 2. The read, and how each line is summed

`readHoldingsByNetwork` in `apps/server/src/services/closeread.ts`, beside the reads the Wallets page and the Overview are made from.

- It reads the latest complete close's positions through `closeRows`, which is narrowed to the holders the caller may see before it returns a row.
- A line is every position of one asset on one network among those rows. Its total is the sum of their amounts, as whole numbers of the asset's smallest unit. Its worth is the sum of their worth in the book's currency, each as the close priced it. Nothing is priced again.
- The wallets under a line are those same positions, one each, so their amounts sum to the line to the last unit. `holdings.test.ts` holds it over every line.
- The page shows worth through the display currency's one stated rate, as the Overview does (`lib/display.ts`).

### 3. How sight is held

The narrowing is in the ledger read and nowhere else. The road resolves what the caller may see with the helper every read of `routes/aer360.ts` uses, hands it to the read, and returns what the read gives; it removes no row and adds no figure. A wallet outside a person's sight is in no line, under no line and in no total, on the page's answer and in its file, and a line only such a wallet stands behind is no line for that person. The wallets the close could not read are placed the same way: one outside a person's sight is said to them nowhere and takes no total from them.

### 4. What the page shows where a balance could not be read

The line says so, in words, and gives no number.

- **A wallet the close could not read at all** stands, not read, under every line of each network it has an address on, with the close's own reason. Those lines give no total and no worth: "Could not be read in 1 wallet", "Not known". The wallets that were read keep their amounts beneath. Where no other wallet holds anything on that network, the network has one line that names no asset.
- **A wallet whose bitcoin alone was not recorded** stands, not read, under the Bitcoin line, which gives no number. Its other lines keep their totals.
- **Where the close counts more wallets unread than it names**, or names one the register holds under no such name, the page says "This close could not read some wallets and does not say which, so no line gives a total."
- **An amount with no rate** has its amount and no worth: "Not priced: no current rate for MATIC". A line's worth is given only where every amount behind it was priced.
- **With no completed close** the page says so in one sentence and shows no line, no control and no figure.

### 5. Room for what comes later

The read answers `groups`, a list of headings each with its lines. There is one today: `estate`, "Wallets of this estate" (`HOLDINGS_OF_THIS_ESTATE` in `packages/shared/src/wire.ts`). The page draws one card for each group it is given, and keeps which lines are open by the group and the line together. A later heading is one more group in the read's answer; this one and the page do not change. `holdings.test.tsx` gives the page a second group and holds that it is drawn beside the first.

### 6. The file

`GET /v1/aer360/holdings.csv`, from the same read as the page (`services/holdingscsv.ts`, which adds nothing up). One row for each line and one for each wallet under it, the lines with nothing held among them. A `row` column says which a row is; a wallet's row repeats its line's network and asset. A figure the page does not have is an empty cell with the reason in `note`, never a zero. The columns: `row`, `heading`, `network`, `network_name`, `asset`, `asset_decimals`, `amount_minor`, `worth_base_minor`, `base_currency`, `realm`, `close_date`, `as_of`, `wallet_number`, `wallet_name`, `holder_name`, `wallets_not_read`, `note`.

### 7. No record changes

No migration, and nothing is stored differently. The rows written are the audit rows the estate already writes: one where a read was narrowed, and one for a download.

## Where the code would not allow the brief as written

1. **"Where a balance could not be read, the line says so and gives no number."** The close keeps no record of an unread balance by asset or by network. It names the wallet. So the smallest thing that keeps the ruling is built: an unread wallet takes the number from every line of each network it has an address on, because what it holds there is not known and a total without it is not the total. Bitcoin's is placed on the Bitcoin line by how the close words its reason ("this wallet's bitcoin…"), which is the only thing the record keeps of it; the suite runs the close itself and holds the read against the words it wrote. The run does not keep which Bitcoin network either: the line is the one a read wallet's bitcoin stands on in that close, and otherwise the main network, where the record already files a bitcoin gap it has no network for.
2. **"Each wallet links to its own page."** There is no page of one wallet. A wallet is opened on the Wallets page, in place, and that page has no address for one wallet; the brief closes the Wallets page to this spec beyond one link. Each wallet under a line links to the Wallets page.
3. **"In the navigation."** The navigation is one table in the shared package (`SCREENS` and `SIDEBAR` in `explain.ts`), which the sidebar, the explanations and the guided tour all read. Adding the room there is what puts it in the sidebar; it is therefore also explained by name, has an article compiled from that explanation, and is a stop on the tour, as every room in that table is. No article was written or edited by hand.

## Decisions taken by the builder, each for review

No question was put to the owner: `CLAUDE.md` has a builder resolve a tension by the standing law and record it. Each of these is the builder's reading and can be turned over at the pull request.

- **A line with one unread wallet gives no number at all**, where it could have given the sum of the wallets that were read with a count of those that were not. The brief's words are "gives no number", and the law is that what is not known is never quietly read as zero. If the owner wants the sum of what was read, the read already carries each wallet's amount and the change is in one place.
- **A wallet read to hold nothing is not shown under an open line** until the one control is ticked. The brief says a line opens into "the wallets that hold that asset". The sum is the same either way.
- **A line's worth is all or nothing**: one unpriced amount behind a line and the line gives its total and no worth.
- **A wallet that has an address on no network** (the close names it as stating no address) stands under no line: there is no network to put it on. It is on the Wallets page.
- **Two wallets with the same holder's name and the same name** cannot be told apart in the run's list. Each of them in the reader's sight is said not read. No figure is involved either way.
- **The file's worth is the book's**, in `base_currency`, not translated to the display currency: the file carries the record, and no rate.
- **The download is audited** (`export.generated`, register `holdings_by_network`), as the wallet's movement report is.
- **The room wears the Wallets mark**, as Runs wears Enter payments': none was drawn for it.
- **The heading stands above a refusal and above the wait**, so the page names itself whatever its read came to.

## Found, and left as it stands

- **The Wallets page's first fact is not narrowed.** "Total held across every wallet" is the close's own total (`answerWalletsQuery`, `totalBaseMinor`, read from the run's row). It is the same figure for a person who may see part of the estate as for one who sees all of it, while the count and the rows beneath are theirs alone. Found by reading; not run against a narrowed reader here. The brief closes the Wallets page to this spec.
- **The Client Manual** does not describe the Holdings room. The brief closes the manual.

## What did not run, and why

Said in full at the top of the pull request, with what each phase printed.

- `./ci.sh` was not run as one command: it runs longer than the builder's bound. Its phases were run one at a time.
- `yarn typecheck` was refused by the builder's doorway. The typecheck was run for each of the three workspaces by `tsc --noEmit -p`, which the brief names; each printed nothing.
- `forge build --root contracts` was refused. `forge test` was not tried, since it builds the same. The contracts phase did not run. Nine suites of the server build the contracts for themselves and could not: `routes/dashboard`, and `services/execution`, `ceilingsroad`, `gasroads.walk`, `runroad`, `specone1b.limit`, `spec110a.pay`, `spec110b.approve` and `spec117.sandbox`.
- The server's suites share one test database of a fixed name with any other builder at work on the machine, and one was. Fifty suites failed in their first runs with sessions and rows gone from under them (401, 500, 503, a foreign key with no workspace behind it, a deadlock), differently on each run. Each was run again by itself, as the brief orders, and each then passed whole; some took several runs. The foreman was asked whether a database of the builder's own name might be used, and ruled that the brief's words stand.
- One test of `routes/frontdoor.test.ts` counts the migrations applied to that shared database against this branch's journal, and found 55 where this branch has 54: another branch's. This branch adds no migration. It failed on both of its runs and is the one test that got no clean run; the suite's other thirty passed.

## What waits on the owner

- Whether a line with a wallet behind it that could not be read should give the sum of the wallets that were read, with the count of those that were not, in place of no number.
- A page of one wallet, or an address on the Wallets page that opens one, so that a wallet under a line links to itself.
- A record of what the close could not read that names the wallet by its id, and the asset and network where it knows them. With it the page places each exactly and reads no wording. It is a change to the close and to what is stored, so it is a later spec.
- The Wallets page's first fact for a person who may see part of the estate.
- The Client Manual's account of the rooms, which does not have this one.
- The later headings: wallets the estate does not hold the key of, balances at an exchange, positions in a protocol. Each is a later spec; none is built.
