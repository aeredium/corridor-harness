# Spec AER360-DEPT-1 (AERAccounts) — Departments on Level 1: a container of people, born in the Policy Interview; the wallet follows its principal; movements by department

Branch `feat/aer360-dept-1-departments-on-level-1` from origin/main. One pull request; never merged by the builder; the owner merges and ships by the estate's road. Ruled by the owner on 2 November 2026 (the paper "Spec AER360-DEPT-1, version 2", Architecture Papers drawer). This file is the builder's record of what the paper asks, what the repository held when the build began, and where the two differ; the paper is the law and nothing here changes it.

## 0. The paper, in the owner's words (abridged; the paper stands in full in the drawer)

- A department is a container of people, not of money. No rule reads a department and no evaluation changes.
- A person belongs to exactly one department, the one whose wallet he carries. A committee is not a department.
- The wallet follows its principal: a wallet belongs to the department of its principal signer and to no other. It is read from its principal, never stored a second time.
- Movements by department: a movement carries the department of its wallet as it was at the moment the movement happened. A later move never rewrites last quarter's figures. The reports that total movements gain the same column.
- Born in the Policy Interview, in an early chapter before the people are named, three questions in this order: how many departments; can you please list them; can you point to those that will be onboarded on AER 360 that have to do with the moving of funds and approving clients' fund movement or companies' fund movement. The people chapter then asks, for each person, which department he is in.
- After onboarding, every department act is the choice of the boss: a founder's administrative act, live at once, audited, no quorum, no charter change. Moves are always allowed. No department is ever deleted. Nothing is created in silence.
- Estates interviewed before the chapter existed are shown it once, by the amend road. Until answered, nobody shows a department. No default department.
- Departments are Level 1's eyes only. The audit records the department as it was at the moment of each act.
- On the Claude road, a Level 1 seat may list departments and move people exactly as the page does; anyone else asking is refused, "this is an internal affair of the organisation and is not shared", and a red flag is written in the audit.

## 1. What the repository held on origin/main (the Auditor's read)

Read in this order, each named:

1. **The Policy Interview.** `services/questioncatalog.ts` (catalog version 16; the frozen twins `questioncatalog.v5.ts` … `v15.ts`; `seedCatalog`), `services/onboarding.ts` (`startInterview`, `carriable`, `answersToCarry`, `charterQuestionsOwed`, `servePage`, `validateValue`, `recordAnswer`, the read-back), `services/onboardingcompiler.ts` (the compiled charter, which is the policy document), `routes/onboarding.ts` (the write, `state: 'written'`), `services/charterchanges.ts` (Spec 118: an amendment whose C12 quorum asks for more than its confirmer waits, and the quorum writes). The amend road decides "new" as Spec 116 says: a question is carried when the same id and kind (and, for a choice, the same options) stood in the written charter; everything else is asked.
2. **The seats.** `services/approverseats.ts` (a seat is a person, by folded email, `foldEmail`; `enrolledCredentialsByEmail`, `emailOfCredential`), `services/roles.ts` (author, approver, viewer; a seated client of a lending wallet is narrowed to `client`), `routes/guards.ts` (`requireCaller`, `requireScopedCaller` and the caller's sight). **The founder's seat role is `author`** — the Level 1 Executive of `packages/shared/src/standings.ts`, "Full powers at your level — creates, submits, changes. They hold the pen." — the role under which the Policy Interview is begun and confirmed. **Finding: on origin/main a seat has no row of its own.** A person is a folded email named by the charter's census (A8) and by the invitation register (`enrollment_invites`); no table carries one row per person.
3. **The audit.** `services/audit.ts` (`AUDIT_ACTIONS`, `appendAudit`, the only writer; `audit_log` append-only by migration 0001).
4. **The wallets and their principal.** `db/schema.ts` `wallets` (number, name, level, beneficiary), `services/fundingwallet.ts` (births: the Account Creation Interview's write and the press), `services/onboardingcompiler.ts` (`WalletHolder`, WO1). **Finding: no wallet row records a principal signer.** The one charter answer that names a wallet's responsible person is the Account Creation Interview's WO1 ("who holds this wallet": the Officer, or the Principal of a customer's account, whose own passkey is the first signature), and the interview's write receipt records the address of the wallet that interview bore (`writeReceipt.fundingWallet`, `born: true`). The second and third signatures (WO4's third party, the approvers) are other people.
5. **The movement search engine and the reports.** `services/movementlegs.ts` (every movement, read once), `services/periodmeasures.ts` (the five measures, a tally over the legs), `services/movementsexport.ts` and `movementsexportcsv.ts` (the accountant's export, `GET /v1/exports/movements` and `.csv`), PR #101 (Spec 80, the concierge reads the reports). A movement row is a `payout_instructions` row (money that left) or a `deposits` row (money that arrived).
6. **The Claude road.** `routes/mcp.ts` and `services/concierge.ts`: an estate-bound connection reads as the person who granted it, their roles and their sight evaluated live on every call; a lending wallet's client is refused the concierge altogether. **Finding: the concierge's law on main is "nothing here acts"; there is no movement tool on the Claude road** (the concierge carries no figure of value).
7. **The people import.** **Finding: there is no people import on origin/main.** The one import road is the payment run's (`services/csvimport.ts`, `POST /v1/imports/csv`), and JEV-2's meaning-mapping (`columnmeaning.ts`, `jevclient.ts`) was never built. The people of an estate are entered in the census (A8) and in the Invitation Center.
8. **Every page and picker that lists a Level 1 person.** `screens/People.tsx` (the invitation register and the approver seats panel), `screens/Runs.tsx` (run authors), `screens/Wallets.tsx` (the register), `screens/AgentCorner.tsx` (the owner line), the audit export (`routes/exports.ts`).

Assumed and named: the platform (AAP) knows nothing of departments and needs nothing.

## 2. What is built (bounded by the brief)

1. **Migration 0046** (`apps/server/drizzle/0046_departments_on_level_1.sql`): `departments` (id, workspace id, name, moves_funds, position, created_at, created_by; unique on workspace and lower(name)); the seat's row, `department_seats` (workspace id, folded email, `department_id` nullable), because a seat has no row on main and the one nullable column needs a home; `audit_log.department_name_at_act`; `payout_instructions` and `deposits` gain `department_id_at_movement` and `department_name_at_movement`.
2. **Catalog version 17**: the chapter "Your departments" (DP1 count, DP2 list, DP3 the pointing) before the people (A8), and A8D "Which department is this person in?" after them; `questioncatalog.v16.ts` freezes version 16; the law test holds the live catalog against it through an addition list of four.
3. **The founder's acts** (`author` at Level 1): create, rename, set moves funds, move a person; each audited with who, before, after and when; no quorum, live at once; no delete.
4. **`departmentOfWallet`**: the wallet's principal is read from the WO1 holder of the written Account Creation Interview whose write bore that wallet; no principal recorded, no department. Never stored.
5. **The movement stamp**: every payment instruction and every deposit, when written, carries its wallet's department as it was that moment; the accountant's export filters by one department and totals by department; the CSV gains a department column. Rows written before carry null and are totalled under "no department".
6. **The name follows the person on Level 1 only**: the people register, the approver seats, the run register's author, the wallet register's principal department, the audit export (the snapshot), the Agent Corner's owner line.
7. **The Claude road**: `departments` and `move_to_department`, admitted to a Level 1 seat; any other caller refused in the paper's words with `internal_affairs_red_flag`.
8. **The import**: the department column's resolver, by name ignoring case, refusing an unknown name by name; it serves the census's own entry of people until a people file road exists.

## 3. Refusals

- "a department named <Name> already exists on this estate" (`DEPARTMENT_NAME_TAKEN`, 409).
- "a name is one to sixty characters" (`DEPARTMENT_NAME_INVALID`, 422).
- "there is no department named <Name> on this estate; a founder adds it on the Departments page first" (`DEPARTMENT_UNKNOWN`, 422), the import's and the move's.
- "this is an internal affair of the organisation and is not shared" (`INTERNAL_AFFAIRS_NOT_SHARED`, 403), with the audit row `internal_affairs_red_flag`.
- The chapter's own: the count that does not match the list, a name listed twice, a department pointed at that is not listed, a person placed in no department or in one not listed — each says which.

## 4. CHANGELOG line

"Departments on Level 1 (the owner's ruling of 2 November 2026): a department is a container of people, born in the Policy Interview's chapter 'Your departments' and placed per person in the people chapter; a founder adds, renames, marks and moves, audited and live at once, never deleting; a wallet belongs to its principal's department, read and never stored; every movement is stamped with its wallet's department when it is written, and the accountant's export filters and totals by it; the department follows a person on Level 1's pages and nowhere else; on the Claude road a Level 1 seat lists and moves, and anyone else is refused as an internal affair, with a red flag in the audit."
