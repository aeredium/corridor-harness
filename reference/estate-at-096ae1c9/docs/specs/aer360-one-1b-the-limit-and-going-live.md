# Spec AER360-ONE-1b (AERAccounts) — The limit of two dollars is the owner's own figure for each client, and removing it is going live

Branch `feat/aer360-one-1b`, on top of 12c7887: main at 22519ce7 (Spec AER360-ONE-1a) and the three commits of Spec AER360-BTC-2 above it. One pull request's worth of work; committed and not pushed by the builder; the reviewer opens the pull request from `pr-body.md` and the owner merges and ships by the estate's road. This file records the ruling, what the repository held, what is built, what of the transit this road performs, what the standing entries carry, where each estate stands on the corrected road, the judgment calls, and what waits on the owner. The brief is the law and this file is the record of how it was carried out.

This is the second of two briefs under one ruling. Brief 1a built the networks. This one builds the money: the limit for each transaction on an estate that is not live, and going live as the removal of that limit after identity verification.

**Not verified by the builder.** The doorway refused the repository's test command (rule 199) and the working folder holds no installed dependencies, which the brief forbids installing. Nothing here was typechecked, linted, built or run by the builder. Every statement below about what a suite holds is a statement about what the suite was written to hold.

## The ruling

The owner, 15 November 2026 (R24 of the foreman's rulings), in his words:

"What makes it a sandbox is the limited amount of money that we are permitting to transfer while the client has not onboarded."

"$2 means a $2 limit per transaction. In other words, when they want to move money from this currency to the other, etc., or make a payment, $2 does more than enough to actually prove it. In Bitcoin, it means a few satoshis."

"we're starting everybody on a limit basis so that we can onboard them, and then going to live simply means that we remove the limit. We don't need to wait until we are on mainnet to go live. We can simply remove the limit. They are still limited on AER because they are on testnet, but for everything else, they can trade whatever amount they want."

"There is one more rule: for us to remove the limit, they need to perform a KYC."

"The $2 limit has to be a variable that is manual. And when I remove that variable for a particular client, he goes to no limit. Therefore, he's live."

"The harness should follow the same rules."

And on 16 November 2026: "Two conditions for a client to go live: 1. They do a KYC. 2. We remove the $2. Yes, from that moment, billing begins, unless stated otherwise. So you need to have some sort of a tick for billing to start. Of course, something more solid than a tick."

## What the repository held

- `services/sandboxlaw.ts`: no payment of a sandbox estate above a constant of the code, `SANDBOX_PAYMENT_CEILING_USD_CENTS` (US$100, `packages/shared/src/realm.ts`), refused `SANDBOX_PAYMENT_CEILING` at every run's review, at creation and again before anything is signed; and no more than the workspace's allowance in all, `workspaces.sandbox_allowance_usd_cents`, refused `SANDBOX_ALLOWANCE_EXCEEDED`.
- `services/sandboxallowanceroad.ts` and `set-sandbox-allowance.ts`: the owner's road for one workspace's allowance.
- `services/charterceilings.ts`: while an estate stood in the sandbox its signing entries carried the sandbox figure, US$100 per payment and US$100 per day; the charter's figures were recorded and written by the transit.
- `services/transit.ts`, `routes/transit.ts`: going live as a ceremony of five steps by an officer.
- `services/kyc/service.ts`, `routes/kyc.ts`: the estate's identity verification, and the gate the transit's step 3 and step 4 read.
- `packages/shared/src/journey.ts`: seven stages. The fourth, the acceptance rehearsal, and the sixth, the transit ceremony, were an officer's and stood between a client and live.
- From Spec AER360-BTC-2: the signing gate signs a Bitcoin payment only under an entry whose per-transaction and daily limits are both above zero.

## What is built

### 1. The limit for each transaction is a figure held for each client

`workspaces.per_transaction_limit_usd_cents` (migration 0052; `db/schema.ts`): US cents, null where the estate has no limit, never zero (a check refuses it: a zero is a wall, and the signing platform reads an entry at zero as one).

The migration is three statements in an order that matters. The column is added with no default, so every standing row reads null. Every row whose realm says `sandbox` is written 200, the harness's companies among them. Only then is the default set to 200, so that every estate born afterwards carries two dollars. A row that says `live` is left null. Run again it changes nothing: it writes only where the column is null, so a figure the owner has set since is left as he set it.

No figure of the limit is written in the application's code. The constant `SANDBOX_PAYMENT_CEILING_USD_CENTS` is removed. `schema.ts` declares the column with no default, so a row inserted by provisioning takes the database's. Every sentence that speaks of the limit is a function of the figure handed in by whoever read the row (`perTransactionLimitSentence`, `figureRecordedSentence`, `estateLimitSaid`, `limitEntriesReceiptSentence`, `sandboxReadBackSentence`), and says "your estate's limit" with no figure where the speaker read no row.

`services/sandboxlaw.ts` reads the estate's own row: `sandboxGate` (the review, and creation through it) and `assertRunWithinSandbox` (before anything is signed, where every run's execution is entered, and before a held payment is released). Each asks the realm first and then the column. For every asset alike the payment is held by its US dollar value as priced at creation; the law reads no asset. The refusal keeps its code, `SANDBOX_PAYMENT_CEILING`, and names the figure the estate carries: "One transaction of your estate may not exceed US$2 until your estate is live. Make the payment US$2 or less."

The rehearsal's courier and re-plan (`services/rehearsalroad.ts`, `rehearsalreplan.ts`) read their bound from the estate's row in place of the constant.

### 2. The owner's own road

`services/estatelimitroad.ts`, `set-estate-limit.ts`, `scripts/set-estate-limit.mjs`, in the manner of `set-sandbox-allowance`: one workspace, `--dry` first.

    node dist-deploy/set-estate-limit.mjs <workspace id> set <usd> --dry
    node dist-deploy/set-estate-limit.mjs <workspace id> set <usd>
    node dist-deploy/set-estate-limit.mjs <workspace id> remove <one statement on billing> --dry
    node dist-deploy/set-estate-limit.mjs <workspace id> remove <one statement on billing>

`set` writes the figure to the row and the trail line `workspace.per_transaction_limit_set` with the figure before and after, then brings the estate's signing entries to the figure (item 4). It refuses a zero and refuses a live estate, each in a sentence.

It is the one writer of the column besides the migration. No route of the application calls it, no screen names it and no job runs it; `specone1b.limit.test.ts` holds that as a fence over the shipped sources.

### 3. Removing the limit is going live, on two conditions and no other

`remove` asks two things. The estate's identity verification is on record; and the owner removes the limit, which is the run itself.

**What counts as an identity verification on record.** The code holds a rule, so none was invented and none was asked: a standing `verified` row, not lapsed, for every subject the deployment requires (`TRANSIT_KYC_SUBJECTS`, by default the responsible person and the company), read by `standingRowFor` in `services/kyc/service.ts`. It is the rule the transit's gate reads (`assertIdentityVerified`). `identityOnRecord` is added beside it so the road, which holds a store and no server, reads the same rows by the same function.

The road shows the owner what is on record before anything else, each subject in a line. Where a subject has no standing verified row the road refuses in one sentence: "The limit was not removed and nothing was written, because this estate has no identity verification on record for every subject required — … — and a limit is removed only for an estate whose identity verification is on record."

When the limit is removed the estate has no limit, its row says `live`, and the charter's own figures take effect on its signing entries.

### 3a. Billing begins when the limit is removed, as a stated and recorded act

`remove` will not run without exactly one of:

    --billing-begins-now
    --billing-begins-on <YYYY-MM-DD>
    --billing-does-not-begin "<the reason, in the owner's words>"

With none, or with a reason left empty, the road refuses and says what it needs; nothing is assumed. What the owner states is shown back to him in the dry run and at the head of the run, is written to the trail as `workspace.billing_stated` with who, when and the words, and is carried into the billing journal by `activateBilling`, the one call the transit's step 3 makes, in the same transaction that removes the limit. "Now" gives the journal the moment of removal as the start of the billing period; "on a date" gives it the first instant of that day in UTC; "does not begin" writes no journal row and the trail keeps the reason.

The estate's record shows an officer when billing began or why it did not: `GET /v1/going-live/:workspaceId` (`routes/goinglive.ts`, officer only), read from the estate's row, the trail and the journal. It reads and writes nothing.

This prices nothing. The journal records the configured plan and price reference, as it always has, and no amount.

### What of the transit this road performs, what it no longer asks, and what stands unused

| The transit, step by step | This road |
| --- | --- |
| 1. The acceptance interview: an officer walks the estate with the client; the record carries the reference of a rehearsal report that passed. | **Not asked.** No interview, no report, no rehearsal. `openTransit` and the rehearsal stand unused by this road. |
| 2. The agreement: the client's named person, the officer, the policy versions in force. | **Not asked.** `agreeTransit` stands unused by this road. |
| The identity gate, read inside step 3 and again at step 4. | **Performed, and it is condition one.** The same rule, from the same rows (`identityOnRecord`). The verification ids the removal stood on are written to the trail line `workspace.limit_removed`. |
| 3. Billing activates: one call into the billing journal, inside the ceremony's transaction, by the officer. | **Performed, as the owner states it.** The same call (`activateBilling`), in the removal's transaction, recorded as the owner's road, with the moment or the date he states; or not made, with his reason on the trail. |
| 4. The widening: every wallet account's entry re-issued with the networks of `LIVE_CHAIN_SET` added; the realm flips. | **The realm flips; nothing is re-issued and nothing is widened.** `LIVE_CHAIN_SET` is not read. Since Spec AER360-ONE-1a an estate that is not live already uses the networks its own charter names. `transit_policy_issues` is not written. |
| 4b. The charter's figures take effect: C2 and C3 onto the estate's own entries; each wallet account's own figures onto the entry re-issued for it. | **Performed.** C2 and C3 onto the estate's own entries by the function step 4b calls (`writeChartersFiguresAtTransit`). Each wallet account's own figures, as step 4b reads them (`entryCeilingsOf`), onto the entry that stands, since none is re-issued. |
| 5. The history stays. | Unchanged: the realm is stamped on every row a figure is summed from. |
| The record: `transit_records`, its ladder and its receipt. | **Not written.** The trail carries the removal and the statement on billing; the journal carries the activation under the reference `limit-removed:<workspace id>`. |

Nothing of the transit or the rehearsal is deleted. Their routes, registers and suites stand. What stands unused by going live: `routes/transit.ts` and every step of `services/transit.ts`; `services/rehearsal.ts`, `rehearsalroad.ts`, `rehearsalreplan.ts`, `routes/rehearsal.ts` and `scripts/rehearse.mjs`; the tables `transit_records`, `transit_policy_issues` and `acceptance_rehearsals`; and the setting `LIVE_CHAIN_SET` where going live is concerned.

The order of a removal: what is on record is shown; the refusals are made, in full and before any write; every wallet account's entry is read; the charter's figures are written to the entries; then one transaction writes the journal, the row and the two trail lines. A failure after the entries are written leaves the row saying `sandbox` with its limit, so the estate's own review goes on refusing above the limit and nothing was loosened; the run is made again and finds the entries already written.

### 4. The signing entries of an estate that is not live carry its limit

`services/charterceilings.ts` (`limitEntryFigures`, `bringEntryToFigures`, `writeLimitToEstateEntries`): an entry of an estate that is not live carries the estate's limit as its per-payment figure and the estate's allowance in all as its daily figure, each in the whole US dollars the platform holds, rounded up. The compile's write (`writeEstateCeilingsAtCompile`), a wallet account's write (`entryCeilingsFor`) and the older once-run road (`write-charter-ceilings`) all read the estate's row for it. A figure the row does not carry above zero is not written, and the limit the entry carries there stands: nothing becomes zero or absent by this hand.

**What the entries of the twenty-three estates carry today.** By the code that wrote them, and not by a reading of production, which this session cannot make:

- an estate whose Policy Interview was written since Spec AER360-CAT-16 (29 October 2026): its own signing entries, `aer-accounts` and each "(author)" entry, carry US$100 per payment and US$100 per day;
- a wallet account written since that spec: its entry carries US$100 per payment and US$100 per day;
- the harness's companies: 100 per payment and 1,000 per day, set by hand, as Spec AER360-115's road found them, unless a later write of their charter replaced them with 100 and 100;
- an estate that has written no charter since its birth: its own entries stand at zero, as provisioning drew them up;
- an estate written before Spec AER360-CAT-16 and not since: the charter's own C2 and C3, as Spec AER360-115's road wrote them.

So the platform would today admit a payment of up to US$100 that the estate's own review, from this spec on, refuses above US$2. The estate's review is the law either way; the once-run road closes the difference.

**The once-run road**, `bring-entries-to-limit` (`bring-entries-to-limit.ts`, `scripts/bring-entries-to-limit.mjs`), `--dry` first: for every estate that is not live, its own signing entries and each wallet account's entry are brought to its row's figures. The dry run prints, for each entry, what it carries today before anything is written, which is the reading of production the list above could not make. A live estate is not read at the platform and not written. An estate whose entries cannot be reached is left for the owner, in words.

### 5. The words

The page beside a figure above the estate's limit, and the read-back: "Recorded for when your estate is live. Until then, one transaction may not exceed your estate's limit of US$2." (`figureRecordedSentence`; `routes/onboarding.ts`, `services/onboarding.ts`, `apps/web/src/screens/Onboarding.tsx`). The read-back's sandbox sentence and the charter's B1 say the same and say what going live is.

The question catalog moves to version 22: B1's opening no longer names the allowance as the bound on a payment and names no figure. `questioncatalog.v21.ts` is the frozen twin. The Client Manual moves to version 23 and describes catalog version 22: chapters 1, 4, 14, 16 and 18, References A, B and E, and the authored articles on the journey, the sandbox, going live and what AER 360 is.

### 6. The road a founder is shown

`packages/shared/src/journey.ts`: five stages, and the count is spoken from the table.

| # | Stage | Whose | Proved by |
| --- | --- | --- | --- |
| 1 | Run the Policy Interview | the client's | a `policy` interview at `compiled` or `written` |
| 2 | Create the first wallet account | the client's | a `wallet_account` interview at `compiled` or `written`, or an active wallet |
| 3 | Work within your estate's limit | the client's | a payee and a payment run exist |
| 4 | Verify the estate's identity | the client's | every required subject stands verified |
| 5 | Live | AEREDIUM's | the row's realm is `live`, which the owner's road writes |

No stage waits on an acceptance rehearsal or on a ceremony by an officer. The second hand of the table is `aeredium`, carried by the last stage alone. Every surface that speaks the road reads it from the table: `GET /v1/journey` (`services/journey.ts`), the journey bar, the concierge's `journey`, `whats_next` and `explain`, the library's articles, and the manual. A person who asks about an "acceptance rehearsal", a "transit" or "going live" is answered by the last stage, which says that no stage waits on either.

**Where every estate that is not live stands the moment this ships**, by the rows `services/journey.ts` reads. This session cannot read production, so the estates are given by their rows and not by their names; the rule covers every estate whatever its rows.

| The estate's rows | Stood, on the road as it was | Stands, on the corrected road | What completes it |
| --- | --- | --- | --- |
| no charter | 1, the Policy Interview | 1, the Policy Interview | the client, in the Onboarding room |
| a charter, no wallet account | 2 | 2, the first wallet account | the client, in the Onboarding room |
| an account, and not both a payee and a run | 3 | 3, working within the limit | the client, on Payees and Enter payments |
| a payee and a run; no rehearsal that passed; identity not verified | 4, the acceptance rehearsal | **4, the identity verification, with its one sentence** | the client, in the Identity room |
| a payee and a run; a rehearsal that passed; identity not verified | 5, the identity verification | 4, the identity verification | the client, in the Identity room |
| a payee and a run; no rehearsal that passed; identity verified | 4, the acceptance rehearsal | 5, live: one step from live | the owner, by his road |
| identity verified; a rehearsal that passed | 6, the transit ceremony | 5, live: one step from live | the owner, by his road |

None can stand at a stage that nothing can complete. Stages 1 to 4 are each completed by a row the client's own act writes, on a screen the stage names. Stage 5 is completed by the owner's road, which asks of the estate the identity verification that stage 4 is and nothing an estate at stage 5 lacks, save that its charter state C2 and C3 (see the judgment calls).

The estate on production that stood at the acceptance rehearsal, whose rehearsal of 13 November 2026 failed, stands at the identity verification. Its journey bar says, in the place of the stage's meaning and beside the link to the Identity room: "Your estate stands at the identity verification: nothing waits on an acceptance rehearsal any more, and the two checks, of the responsible person and of the company, are yours to make in the Identity room." (`JOURNEY_STOOD_AT_REHEARSAL_SENTENCE`, carried as the stage's `yours`.)

### 7. Tests

- `apps/server/src/services/specone1b.limit.test.ts`: an estate born with two dollars; the migration's own statements against a scratch schema; two dollars admitted and two dollars and one cent refused at the review, at creation and before signing, for USDC and for ETH, with the figure named; the law's own door for any asset; another estate's figure; the owner's road dry and real; the allowance in all unchanged; the once-run road dry and real; a live estate untouched; and the fences that only the owner's road writes the column and that no route, screen or client session reaches it.
- `apps/server/src/routes/transit.test.ts`, a describe added at its end: removal refused with no identity verification; refused with no statement on billing; each of the three statements on the trail and in the journal; the estate live with no limit and its charter's figures on its entries; nothing re-issued and no transit record written; the officer's read, and a client refused.
- `apps/server/src/routes/specone1b.bitcoinlimit.test.ts`, a file of this spec's own: 3,125 satoshi admitted and 3,141 refused at US$64,000 a bitcoin; a Bitcoin run created under an older figure stopped before anything is built or signed; the entry of an estate that holds bitcoin carrying both limits above zero.
- The corrected road: `packages/shared/src/journey.test.ts`, `explain.test.ts`, `rehearsalyours.test.ts`; `apps/server/src/routes/journey.test.ts`, `concierge.test.ts`; `apps/server/src/library/library.test.ts`, `manual.test.ts`; `apps/web/src/journey.test.tsx`.

Asset families: a stablecoin and a network's own coin are walked over the gas road; bitcoin in its own file; a payment on Solana is held at the law's own door, which reads no asset, and by no walk of its own.

Every test of main that this spec reverses is named in `pr-body.md` with what it asserted before and after.

## The Bitcoin work beneath

Nothing of Spec AER360-BTC-2's own files is changed: not `services/execution.ts`, not `services/bitcoin/`, not `bitcoinsent.test.ts`, not its doubles, not its shared modules, not its specification. The limit is held before a Bitcoin payment is signed by the one call that holds it for every run, `assertRunWithinSandbox`, in `prepareExecution`, before any road is chosen; that call stood before this spec and reads the row now. Where this spec's law reaches what BTC-2 moved: the catalog takes the next number, 22, and the manual the next, 23; and the entries of an estate that holds bitcoin are written by this spec's roads, which write no zero and leave standing any figure they do not hold. `pr-body.md` names each place, under "For the joining".

## The judgment calls

1. **A migration.** The brief's last section says no migration unless one is proved needed; its first item asks for a column and a migration by name. Item 1 was followed. The migration is additive.
2. **The realm is asked first, then the column.** A row that says `live` is held to no limit whatever the column holds. A row that says `sandbox` with no figure has no bound on one transaction, and the allowance in all still holds. The road never leaves either state; the old ceremony's widening, if an officer ran it, would leave a figure on a live row, unread.
3. **The refusal's code is kept**, `SANDBOX_PAYMENT_CEILING`, with a new sentence. The detail key `sandboxCeilingUsdCents` became `perTransactionLimitUsdCents`, with `perTransactionLimit` beside it in words.
4. **The daily figure on the entries is the estate's allowance in all.** The brief names the per-payment figure alone. The platform walls an entry with a daily limit of zero, and the allowance is the estate's own bound on a day at most.
5. **Whole dollars, rounded up.** The platform holds whole dollars. An estate set at US$2.50 has entries at US$3; the estate's own review holds the cents.
6. **The catalog moved**, because B1's opening stated the old bound. The manual moved with it.
7. **The charter must state C2 and C3 for the limit to be removed.** Step 4b refuses to complete without them, "an estate is not taken live on a figure nobody chose", and this road writes exactly what step 4b writes. It is not a condition of the ruling and it is said in a sentence that names the two questions.
8. **A wallet account whose own charter states no per-payment or no daily figure keeps the figure its entry carried.** Step 4b gave such an account a re-issued entry born at zero there; this road re-issues nothing and writes no zero, so the figure stands and is named in the run's output. The estate's own runs are signed under its own entry, which carries C2 and C3.
9. **Billing.** "On a date" writes the journal row at removal with that date as the start of the period; a date already past is allowed and said to be past. Where an earlier ceremony already activated billing for the estate, "now" proceeds and the journal is not written again; the other two statements are refused, because they would contradict the journal. "Now" and "on a date" need the deployment's plan settings, as step 3 does.
10. **The officer's record is a read endpoint**, from the trail and the journal. No table and no screen were added.
11. **The stage's id `working_the_sandbox` is kept**; its name is "Work within your estate's limit".
12. **The sentence for an estate that stood at the rehearsal** is carried by any estate that stands at the identity verification and holds no rehearsal that passed, which is the old ladder's own judgment from the same rows. It therefore also reaches an estate that arrives there after this ships, of which it is true as well.
13. **The rehearsal's officer read no longer speaks a stage**: it says the rehearsal has or has not passed, and that it is no stage of the road.
14. **The suites written under the old bound** stand their sandbox estates at US$100 by a named fixture (`SCENARIO_SANDBOX_LIMIT_USD_CENTS`), so that they go on describing what they described; a suite that wants an estate as born asks for it.
15. **The sentence of the allowance** still ends "or ask AEREDIUM to go live". The allowance is not this brief's.
16. **The manual names two US dollars**, as the figure of the ruling and with the words "unless AEREDIUM set another". The code names none.
17. **The Bitcoin test stands in a file of its own**, by the owner's line of 18 November 2026, and stands its own estate from the Bitcoin suite's fixtures.

## What waits on the owner

1. Whether the daily figure on the entries of an estate that is not live should be its allowance in all, as built, or another figure.
2. Whether the old ceremony's writing endpoints (`/v1/transit/*`) should be closed now that going live is the owner's road. They stand as they stood; an officer who ran them would take an estate live with no statement on billing by the owner.
3. Whether an estate whose charter states no C2 or C3 should be refused at removal, as built.
4. Whether a wallet account with no per-payment figure of its own should take the company ceiling on its entry when the estate goes live, in place of the figure it carried.
5. The reading of production: what each entry carries today, which the dry run of `bring-entries-to-limit` prints, and at which stage each of the estates stands by name.
6. The harness's own assertions, in its repository, move from US$100 to US$2 for one transaction.

## What is not in this brief

The allowance in all since birth. Any change to the networks. Renaming the realm or the S-mark. Bitcoin's own work. The deletion of the transit's or the rehearsal's code. Any price, plan or amount of billing.
