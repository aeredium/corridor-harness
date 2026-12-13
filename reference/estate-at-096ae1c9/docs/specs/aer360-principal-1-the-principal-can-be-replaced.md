# Spec AER360-PRINCIPAL-1 (AERAccounts) — A wallet's principal can be replaced, by charter change, and the Policy Interview asks who

Branch `feat/aer360-principal-1-the-principal-can-be-replaced` from origin/main (PR 146, Spec AER360-DEPT-1, merged and shipped 3 November 2026). One pull request; never merged by the builder; the owner merges and ships by the estate's road. Ruled by the owner on 3 November 2026 and amended by his rulings of 5 November 2026. This file records what the brief asks, what the repository held when the build began, and what is built. The brief is the law and nothing here changes it. Where the brief's section 6 (5 November) and its sections 0 to 5 (3 November) differ, section 6 governs, and this file follows section 6.

## 0. The rulings, in the owner's words

3 November 2026:

- "The principal can definitely be changed in case of a takeover, or an illness or death, so you need to provide for it."
- "It is definitely a charter change." A replacement is proposed and confirmed by the charter's quorum, like a change of figures. It is never a founder's administrative act.
- "It needs to be in the policy questionnaire as to who would replace the principal in case of something happening to the principal. Whether the sale of a business, the replacement by the force of the law, or an event that is beyond anybody's control or expectation." There are three cases, and only three.
- The successor is named per wallet. The interview offers "the same person for every wallet" as a one-press answer.

5 November 2026:

- "The principal will be nominated at the creation of the wallet. If no creation of the wallet is required immediately, then no principal for the wallet is required. However, if we create one wallet, then the principal of that wallet will need to be known. If we create two, then we need to have two principals, etc., and it can be the same principal on multiple wallets."
- "A principal at the creation may not know who his successor will be. Therefore, you need to provide for a time in the future when that decision is made."

## 1. What the repository held on origin/main (the Auditor's read)

1. **The Account Creation Interview.** WO1 (`person_or_none`, "who holds this wallet") compiles to `charter.holder`: either `{ held: 'by_person', name, email, title }` or `{ held: 'by_no_one' }` (`services/onboardingcompiler.ts`, `WalletHolder`). The write births the estate's funding wallet once per estate, at the end of the first Account Creation Interview's write (`fundingWalletBirthReceipt` → `birthFundingWallet` → `registerBornWallet`, `via: 'account_creation_interview'`). The receipt records `fundingWallet.born` and its address. A later Account Creation Interview bears no wallet, because the estate already holds its funding wallet.
2. **The other roads that bear a wallet.** There are two. `POST /v1/workspace/funding-wallet` is the founder's press for the funding wallet, and it calls the same `birthFundingWallet`. `POST /v1/workspace/wallets` is the one-press birth of spec 107b/110, through `birthPressedWallet` → `registerBornWallet`, `via: 'press'`. Both are two-step passkey presses. The wallet press's digest commits to its answers (`walletPressDigest`).
3. **The principal, read on main.** `principalOfWallet` in `services/departments.ts` walks back to the written Account Creation Interview whose receipt bore the wallet, and reads WO1's holder. `departmentOfWallet` reads the department of that person now. `movementStampOf` stamps each payment instruction (`services/payoutsets.ts`) and each deposit (`services/counterparties.ts`) with it at the moment the row is written. The wallet register on Level 1's page (`routes/aer360.ts`) shows the department. No wallet row records a principal.
4. **The charter change road** (Spec AER360-118, `services/charterchanges.ts`, `routes/charterchanges.ts`, migration 0042). Only an amending Policy Interview opens a change. Its confirm under passkey opens a `charter_changes` row carrying the interview's confirm digest and C12's count (`changeRosterOf`: C12's count and the census A8, else C11's roster). `confirmerCountsForOne` decides whether the confirmer's own agreement counts (the approval law with C15). Approvals are recorded under passkey (`charter.change`, `passkeySignPair`) in `charter_change_approvals`, unique per change and credential. The approval that meets the count runs the write in the same request. Only one change may be pending per estate, enforced by a partial unique index. Withdrawal abandons the interview. On main, nobody's seat is ever the subject of a change, so nothing sets a confirmer aside.
5. **The amend road** (Spec AER360-116, `startInterview`, `carriable`, `answersToCarry`). Answers are carried by the same id and kind (and options). The road carries the Policy Interview alone: a wallet account's new interview is a new account and amends nothing. `charterQuestionsOwed` says "before payments can be made". `departmentChapterOwed` is the departments chapter's own notice beside it.
6. **The Policy Interview's dressing.** DP3 and A8D are dressed with DP2's list (`services/departmentchapter.ts`) from the answer store. A5's currencies are dressed in the route from the application database (`dressCurrencyOptions`), and the route judges deployment facts the answer store cannot reach (`deploymentRefusal`), at the page and on every carried answer.
7. **The seats.** The founder's seat is `author`. Approvers are named by the charter. Level 1's people are `levelOnePeople` (the written charter's census, then the estate's own invitations, each once by folded email; a lending wallet's client is never there).
8. **The audit.** `services/audit.ts` (`AUDIT_ACTIONS`, `appendAudit`, append-only).
9. **The platform.** The key request carries `client_request_id`, `group_id` and `account_ref` alone (`allocateKeyFor`). The platform keeps no record of a responsible person for a key. Nothing in this spec touches the platform or the wire.
10. **Other principal-shaped things.** PN0 to PN2 of the Account Creation Interview ("a named principal below level one") are recorded and not enforced. They are a different thing from this principal and are left exactly as they are.

## 2. What is built

1. **Migration 0047** (`apps/server/drizzle/0047_the_principal_can_be_replaced.sql`):
   - `wallets.principal_email` and `wallets.successor_email`, both nullable, folded.
   - `charter_changes.interview_id` becomes nullable.
   - `charter_changes` gains `kind` (`amendment` | `principal_replacement`, default `amendment`), `wallet_id`, `old_principal_email`, `new_principal_email`, `replacement_case` (`sale_of_business` | `force_of_law` | `event_beyond_control`), `cause` (1 to 500 characters) and `charter_quorum` (C12's own count, kept beside the required count).
   - Checks hold each kind to its own columns. Nothing changes for an amendment.
2. **The back-fill, a data step in code** (`services/walletprincipals.ts`, `backfillWalletPrincipals`; CLI `src/backfill-wallet-principals.ts`, bundled as `dist-deploy/backfill-wallet-principals.mjs`, and also run by `db/onboardingmigrate.ts` on the ship road after the answer store's migrations, when the application store is reachable). It reads each estate's written Account Creation Interviews from the answer store. For each funding wallet one of them bore, it writes WO1's holder into `principal_email` where the column is still null, and records `wallet.charter_facts_recorded` with `via: 'backfill'`. It prints one line per wallet and a tally. It is idempotent. A wallet with no birth interview, or whose WO1 answered "No one", is left null and counted.
3. **The birth asks for the principal.**
   - **The Account Creation Interview's write:** WO1's holder becomes `principal_email`. Where WO1 answered "No one", no wallet is born: the receipt records the refusal "a wallet is born with its principal: name one seated Level 1 person". The founder then bears the wallet by the press, which asks for the principal.
   - **The funding-wallet press and the Wallets screen press:** both take a required `principalEmail`, one person from `levelOnePeople`, never a name typed free, and an optional `successorEmail` ("not yet decided" by default). The successor is a seated Level 1 person other than the principal.
   - The wallet press's digest commits to both, so step two cannot name another principal than step one.
   - `wallet.born` carries the principal and the successor.
4. **`departmentOfWallet` reads `wallets.principal_email`.** It no longer walks back to the birth interview. A null principal shows no department.
5. **Catalog version 18** adds one chapter after "Your departments": **PS1**, "Who would replace the principal in case of something happening to the principal, whether the sale of the business, the replacement by the force of the law, or an event that is beyond anybody's control or expectation?"
   - It is a list over the estate's wallets, dressed on its way out from the application database, the way DP3 is dressed with DP2's list.
   - Each row has the wallet's name and number (read-only) and its principal: read-only where the birth recorded one, and a required choice among the seated Level 1 people where it did not.
   - Each row also has its successor: a choice among the seated Level 1 people other than the principal, or "not yet decided".
   - The page offers "the same successor for every wallet" as a one-press fill.
   - An estate with no wallet is served the chapter with an empty list and one line saying so.
   - The chapter compiles into no rule ("No policy rule").
   - The charter's write records `successor_email`, and `principal_email` where it was null, for the rows answered in this interview (a carried answer writes nothing, as DP2's does). Each wallet written is audited as `wallet.charter_facts_recorded`.
   - `questioncatalog.v17.ts` freezes version 17. The law test holds the live catalog against it through an addition list of one.
   - **The amend road offers it once** (`successorChapterOwed`, its own notice, never counted in `charterQuestionsOwed`). It is owed where the charter in force never answered PS1, or answered it with no wallet and the estate now holds one.
6. **A charter change of kind `principal_replacement`** (`services/principalreplacement.ts`; `POST /v1/wallets/:walletId/principal-replacement/options` and `POST /v1/wallets/:walletId/principal-replacement` under passkey, purpose `charter.change.principal`, by an author seat).
   - The change carries the wallet, the old principal, the new principal (a seated Level 1 person other than the old one), the case (exactly one of the three) and the cause (1 to 500 characters).
   - Its digest is computed over those, and the approvals are judged against it. The digest is checked again before the change goes live.
   - It is held in the Approver inbox like any charter change, under the same one-in-flight law, and approved under passkey at `POST /v1/charter-changes/:id/approve`.
7. **The quorum is counted without the replaced principal**, in all three cases. The roster is C12's roster with the replaced principal's seat taken out.
   - Where C12 asks more than the seats that remain, the required count is lowered to the seats remaining, never below one. The proposal says so in one sentence: "The charter asks three; two remain once the principal's seat is set aside; two are required."
   - The replaced principal's press is refused: "the seat of the principal being replaced does not count among the confirmers".
   - Where nobody remains, the proposal is refused before anything is held.
8. **Live when confirmed.** `principal_email` is rewritten. The audit row `wallet_principal_replaced` carries the wallet, old, new, case, cause, confirmers and time. The change is `written`. From that moment the wallet's department is the new principal's. Every earlier movement keeps its stamp, because the stamp is written once and never rewritten. The replaced principal keeps his seat and his department.
9. **The proposal form** (the Wallets screen's card, Level 1 only) offers the successor named by the charter first. The proposer may name another seated person. The proposal says in one sentence whom the charter named and whom it proposes.
10. **The register** on Level 1's page says each wallet's principal and its successor ("successor: not yet decided" where none is named). Nothing new reaches a Level 2 or Level 3 page.

## 3. Refusals (the founder's words)

- "a wallet's principal is replaced by a charter change confirmed by the quorum, never by an administrative act" (`PRINCIPAL_REPLACED_BY_CHARTER_CHANGE`, 409)
- "the successor must be a person already seated on Level 1" (`PRINCIPAL_NOT_SEATED`, 422)
- "the principal cannot be his own successor" (`PRINCIPAL_OWN_SUCCESSOR`, 422)
- "the case must be one of: the sale of the business, the replacement by the force of the law, an event beyond anybody's control or expectation" (`PRINCIPAL_CASE_UNKNOWN`, 422)
- "a cause is one to five hundred characters" (`PRINCIPAL_CAUSE_INVALID`, 422)
- "the seat of the principal being replaced does not count among the confirmers" (`PRINCIPAL_SEAT_SET_ASIDE`, 403)
- "a wallet is born with its principal: name one seated Level 1 person" (`WALLET_PRINCIPAL_REQUIRED`, 422)
- "a successor is a seated Level 1 person other than the principal, or not yet decided" (`WALLET_SUCCESSOR_INVALID`, 422)

## 4. CHANGELOG line

"A wallet's principal can be replaced (the owner's rulings of 3 and 5 November 2026): every wallet is born with its principal, one seated Level 1 person; the Policy Interview's chapter 'If something happens to a principal' names each wallet's successor, or 'not yet decided', and the amend road offers it once; a principal is replaced only by a charter change of kind principal_replacement naming one of three cases (the sale of the business, the replacement by the force of the law, an event beyond anybody's control or expectation) and its cause, confirmed by the quorum counted without the replaced principal's seat; the wallet's department follows the new principal from that moment and every earlier movement keeps its stamp."
