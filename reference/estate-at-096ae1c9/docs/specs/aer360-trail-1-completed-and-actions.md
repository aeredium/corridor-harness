# Spec AER360-TRAIL-1 (AERAccounts) — Completed requests in the inbox, and the Actions page: every administrative request and what became of it

Branch `feat/aer360-trail-1-completed-and-actions`, made at main `46a71f82` (10 December 2026, pull request 163, version 0.163). One draft pull request. This file records the rulings, what the repository held, what is built, where the code would not allow the brief as written, what is left, and what waits on the owner. The brief is the law and this file is the record of how it was carried out.

**What the builder ran.** The install, the lint, the typecheck of each workspace, the build, and every suite of the shared package, the web application and the server, except the contracts and the nine suites of the server that build the contracts for themselves (`forge build` was refused at the builder's doorway, as it was for the spec before this one). The server's suites were run in parts. Another run was emptying the shared test database throughout, so a suite that failed inside the scenario's own setup, or with a session or a workspace row gone between two requests, was run again by itself, as the brief orders; nothing of a test or of the product was changed for it. The pull request names each phase and what it printed.

## The rulings

The owner, 10 December 2026: "For signature requests, we need the completed and the pending. At the moment, we only have the requests coming. We need to also have the completed ones."

And: "Vault action in this one, you need to have all the specific requests kept as a historical trail."

By "vault action" he means an administrative request on the estate: adding or removing a person, a device, a payee's address, a rule, an agent, a wallet, and the like. In AER 360's words these are the estate's actions.

## What the repository held

Each of the brief's four findings was read at `46a71f82` and stands, with these differences:

- **The inbox shows only what waits.** As found.
- **The records of what ended are kept, except one.** `payout_sets`, `set_approvals`, `charter_changes` and `charter_change_approvals` keep what the brief says. `payee_addresses` keeps who proposed an address, who approved it and when it was promoted. A change to an agent keeps its own row (`agent_children`). **A change of who the approvers are keeps no row of its own in the estate**: it is held at the signing platform, and the estate keeps two acts of the trail (`roster.change_proposed`, `roster.seat_rebound`). **A run returned for editing leaves no record of its return**: the road (`POST /v1/approvals/:setId/return`) puts the run back to a draft, clears `submitted_at`, and writes no act. A held payment has no row of its own either: what released or rejected it is an act of the trail on the payment's row.
- **Every act is recorded** by `appendAudit` under one of the kinds in `AUDIT_ACTIONS`. There are 198 kinds, not some 180.
- **No page read it.** The `audit` register's roads take a cursor and a limit, read oldest first, and take no narrowing.

## What is built

### 1. The inbox gains "Completed"

Two real buttons, "Waiting" and "Completed", each saying whether its list is the one shown; Waiting is the inbox as it stood, and is shown first. Completed is read from `GET /v1/approvals/completed` only when it is asked for.

**The kinds shown**, and where each is read:

| Kind | Ends as | Read from |
| --- | --- | --- |
| Payment run | Approved; Returned for editing; Cancelled | `payout_sets`, `payout_instructions`, `set_approvals`, and the trail's acts on the run |
| Held payment | Released; Rejected | the trail's acts on the payment (`instruction.hold_approved`, `instruction.hold_rejected`), `payout_instructions`, `payout_sets` |
| Change to the charter | Applied; Withdrawn | `charter_changes`, `charter_change_approvals`, and the act of a withdrawal |
| Payee's address | Promoted to the approved list; Rejected | `payee_addresses`, `payees`, and the trail's acts on the address |

A run stands at the time it was approved (`approved_at`), and its row says what has become of it since: settled, settled in part, being sent, not yet sent, or cancelled after approval. So a run approved and then settled is one row, and it does not move when it settles.

Each row says what was asked, who asked, who signed or refused and when, how it ended, and when; it opens in place to its detail, with a button that says whether it is open. Narrowed by the kind and the person, each a pull-down, and two dates, each a whole day on the reader's own clock. Newest first, twenty to a page, by a cursor: "Newer" and "Older".

**The kinds left, and why.**

- **A change of who the approvers are.** It keeps no row of its own in the estate. Its two acts are on the Actions page, as one request.
- **A change to an agent.** Its record would do: who drafted it, who signed, its state. It is left because of its sight. The agents register is narrowed by `narrowAgentRegister`, which reads the whole register and takes rows out, and records each narrowing. A paged read cannot use it without filtering rows after the read, which the brief forbids, or stating the rule a second time, which `routes/agents.ts` warns against in its own words. Its acts are on the Actions page.

### 2. The Actions page

`/actions`, in the navigation as "Actions", after Agents. Every administrative act of the estate, read from `audit_log` by `GET /v1/actions`, newest first.

- **One table of words**, `packages/shared/src/actions.ts`: each of the 198 kinds is either shown (a label, a sentence, a group, what its subject is, where it stands in a request, and the fields of its `detail` the page may show) or marked the machinery's own. 139 kinds are shown and 59 are the machinery's own. The whole table is in the pull request.
- **A request and what became of it.** Acts that share a subject are one request, standing in the list once, at its newest act; its acts are shown whole, oldest first, with who asked, who signed and how it ended read from them. An act whose subject is the estate itself, or that names none, is a request of one.
- **By whom** is the name the estate holds for the credential: the labels its passkeys were enrolled under, by the rule the Runs page reads a run's author by. A credential with no name on record is said as "the sign-in beginning" and the first eight characters of its id.
- **On what** is the kind's own noun, and the name the estate holds for the subject where it keeps a row for it: a run's reference, a payment's payee, a payee, an agent, a wallet.
- **What of `detail` is shown** is named field by field in the table, and only for kinds whose writer was read. A field whose name or value has the shape of a key, a token, a secret, a credential or a machine's address is withheld even where it is named.
- **Narrowed** by group, by person and by two dates; twenty-five requests to a page, by a cursor. Narrowing chooses the requests that hold a matching act; a request chosen is shown whole.
- **Who may open it**: exactly who may draw the `audit` register, by that register's own guard. A person below the root is refused in one sentence and shown nothing.
- **The file.** The button "Download the rows shown (CSV)" asks the `audit` register's CSV road for exactly the rows the page shows.

### 3. No record changes

Nothing is recorded differently, no kind of action is added, and no rule of approval changes. One migration, `0054_the_trail_is_read_by_its_subject`, adds one index to `audit_log` (`workspace_id`, `subject_id`, `at`) and nothing else.

## How sight is held

- **Completed.** The guard is the waiting list's: `requireScopedCaller` with the same standings. The waiting list narrows by one thing, `Sight.walletIds`: a lending wallet's client sees the runs of the wallets whose seat they hold, no held payment and no change to the charter, and is shown none of the estate's people. Completed does the same, and the narrowing is in the read's own query (`services/completedrequests.ts`), never in the handler: a client is asked for runs alone, the wallets are part of the WHERE, their rows name nobody of the estate, and they are offered no pull-down of people and may narrow by none. Everybody the waiting list does not narrow is not narrowed here.
- **Actions.** The trail is withheld whole from a caller below the root, for the reason `routes/exports.ts` gives: no row of it records which node of the tree it belongs to. The page uses that guard, exported as `mayDrawRegister`.

## Where the code would not allow the brief as written

1. **A returned run.** The record keeps neither who returned a run nor when. The row says "Returned for editing", says in words that the record keeps no row of the return, and is placed by the last act the record does keep of the request.
2. **A change to the charter "refused".** `charter_changes` has four states: pending, approved, written, withdrawn. There is no refused state. Completed shows applied and withdrawn.
3. **The `audit` register's CSV road could not give the rows shown.** It gained one optional parameter, `shown`, on the `audit` register alone. The road then reads the same page by the page's own function, as of the moment the page was first read, and gives those rows through the register's one row builder, in its columns as they are. Without `shown` it reads as it did.
4. **The register's guard answers a person below the root with an empty page and no words.** The brief asks for one sentence. The page's read uses the same guard, and where the guard says no it refuses, with the existing code `INTERNAL_AFFAIRS_NOT_SHARED` and the sentence "The estate’s record of actions is read at the root of the estate." The withheld read is recorded as that guard records every one, under the surface `actions`.
5. **The navigation is one shared list.** `SIDEBAR` and `SCREENS` (`packages/shared/src/explain.ts`) are read by the shell, by the guided tour and by the concierge's explanations, so that the three cannot disagree. Adding Actions to the navigation therefore adds one stop to the guided tour and one screen the concierge can explain. The brief puts what Claude is given outside this spec; no tool, no scope and no order is changed.
6. **No mark was drawn for Actions.** The founder's twelve drawings are final. Actions wears the Approver inbox's mark, as Runs wears Enter payments'.

## What waits on the owner

- **The words and the group of each kind.** The table is the builder's reading of each kind's own account in `services/audit.ts`. Any label, sentence, group or mark the owner would have otherwise is one line of the table.
- **Which kinds are the machinery's own.** Sign-ins, role evaluations, prices, the steps of a payment between its run's acts, the acceptance rehearsal, the roads to the chains and Claude's reads are marked the machinery's own. A run's execution starting is among them.
- **The fields of `detail`.** Named only for the kinds whose writer was read. Every other shown kind shows its sentence, its person, its subject and its time, and no field.
- **A run's return.** Whether the return road should record its act is a change to what is recorded, which this spec closes.
- **A change to an agent, and a change of the approvers, under Completed.** Each needs a decision first: for the agent, where its sight rule should live so a paged read can use it; for the approvers, whether the estate should keep a row of its own.
- **A change to the charter's own lines under Completed.** The row says who confirmed it, who approved it, how many had to agree and how it ended. The answers the change made are in the answer store, and are not repeated on the row.
- **The guided tour's new stop**, and whether Actions should be left out of the tour.
- **A mark for Actions**, if one is to be drawn.
- **Where Actions stands in the navigation.** It is after Agents and before Identity.
