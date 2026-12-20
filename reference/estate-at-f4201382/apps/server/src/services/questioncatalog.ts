/**
 * The QUESTION CATALOG (architecture §5c, §5d) — the questionnaire as data.
 *
 * The wizard renders FROM this catalog, one question per page, Next at the end
 * of every page. The catalog is versioned: an interview records the version it
 * was asked under, and can always be replayed against exactly that version.
 *
 * The questions here are the companion documents verbatim — "AER 360 — The
 * Policy Interview" and "AER 360 — The Account Creation Interview" (3 August)
 * — carrying the founder's rulings:
 *   13t — money is NEVER multiple choice: blank fields, no suggested amounts;
 *   13u — a gate answered "No" compiles to nothing and SKIPS its child (C12A,
 *         R1, PN1; it was C7/C8's law too, until spec 67 retired them);
 *   13v — Aeredium is enabled by default and cannot be switched off;
 *   13w — wallet-account vocabulary; child wallets have no questions by design.
 */
import { and, eq } from 'drizzle-orm';
import {
  CEILING_FIGURE_INSTRUCTION,
  FIGURE_STARTS_AT_ONE_DOLLAR,
  BITCOIN_FEE_SCALE_NOTE,
  BITCOIN_FEE_SCALE_PROMPT,
  BITCOIN_FEE_SCALE_QUESTION_ID,
  BITCOIN_QUESTION_ID,
  RECOMMENDED_BITCOIN_FEE_SCALE_SAID,
  CHARTER_CEILINGS_REQUIRED,
  DEPARTMENTS_PART,
  HOLD_BITCOIN_NOTE,
  HOLD_BITCOIN_OPTIONS,
  HOLD_BITCOIN_PROMPT,
  INCOMING_FLOOR_FIGURE_INSTRUCTION,
  INCOMING_FLOOR_PROMPT,
  INCOMING_FLOOR_QUESTION_ID,
  SUCCESSORS_PART,
  SUCCESSOR_QUESTION_ID,
  SUCCESSOR_QUESTION_PROMPT,
  LOWER_LIMIT_IS_A_WALL,
  NOTHING_ALONE_IS_APPROVAL_NOT_ZERO,
  PRINCIPAL_LIMITS_ARE_ENFORCED,
  ZERO_IS_A_WALL,
  ZERO_IS_NOT_BLANK,
  platformChains,
  type InterviewQuestionKind,
} from '@aeraccounts/shared';
import type { OnboardingDb } from '../db/onboardingclient.js';
import { questionCatalog } from '../db/onboardingschema.js';
import { ACCOUNT_WORDS, POLICY_WORDS, type QuestionWords } from './questioncatalog.words.js';

/**
 * Version 2 (3 August): T4 rephrased — the balance-share halt counts money
 * PAID OUT, never deposits; 'moves' was ambiguous (founder's ruling). A
 * shipped catalog version never changes wording, so the fix is a new version;
 * interviews begun under version 1 keep replaying against version 1.
 */
/**
 * Version 3 (3 August): every list question declares its own entry fields —
 * the agents census is one line per agent (an agent has no email); the people
 * roster asks name, email, and role; payee lists ask plain name and address.
 */
/**
 * Version 4 (3 August): AGENT ROLE ALLOCATION (founder's ruling). One child
 * wallet per agent, one role per agent, one policy per role — so choosing a
 * role IS choosing the policy. The census names each agent and allocates its
 * role in the same entry; the agent dialect declares the role of the account
 * being opened. The role vocabulary is the platform's twelve compiled
 * templates (aerkey-policy-engine pkg/policy/agentroles).
 */
/**
 * Version 5 (3 August): THE AGENT EXCEPTION (§2b — founder's ruling). The
 * agent purpose no longer opens one account per agent: it creates THE AGENTS
 * WALLET ACCOUNT, whose account-level answers are the OUTER CEILING. Policies
 * live at the CHILD WALLET — one child per agent, one role per child, one
 * policy per role, the same policy reusable across children; every child is
 * born FROZEN until its role is attached in AER 360. The census allocation
 * (A12) stays as the declaration of intent.
 */
/**
 * Version 6 (22 August): THE COMPLETENESS LAW, second half. The 22 August
 * review held catalog v5 against the completed policy engine and AAP and found
 * NINE enforceable protections with no question behind them. The founder ruled
 * they become questions: no enforcement without a question, exactly as T4 was
 * the reverse case — no question without enforcement.
 *
 * This version ADDS ONLY. Every v5 question keeps its id, its part, and its
 * wording byte for byte; `questioncatalog.v5.ts` freezes that set and a law
 * test compares it against this file on every run. An interview begun under
 * v5 replays against the v5 rows already seeded in the answer store, which
 * `seedCatalog` never rewrites.
 *
 * What v6 adds:
 *   C3W          the weekly volume, between the day (C3) and the month (C4);
 *   C13, C13L    which kinds of money the company may hold and pay;
 *   C14, C14N    a limit on the NUMBER of payments in a day, not their size;
 *   C15          whether the preparer of a payment may also release it;
 *   C16, C16C    how long a held payment may wait before it is refused;
 *   C17, C17D    the cooldown after a refusal;
 *   C18          the security contact, told the moment something is refused;
 *   C12A–C12D    per-purpose change quorums, extending C12;
 *   Part R       recovery: whether it exists, by which methods, at what count;
 *   X5–X8        the trading protections — slippage, price deviation, the dry
 *                run, the oracle check.
 *
 * The wording below is DRAFT. The founder settles final wording at PR review;
 * no builder invents a number, a default, or an extra option.
 */
/**
 * Version 7 (23 August): THE VISIBILITY CHARTER — the founder's laws of 23
 * August 2026, law 1. "Level 1 sees all levels, always. Whether level 2 sees
 * level 3, and level 3 sees level 4, is level 1's authored choice — POLICY
 * CONTENT, THEREFORE QUESTIONNAIRE CONTENT, never a platform default silently
 * applied."
 *
 * That last clause is why this is a catalog version and not a config flag. Sight
 * below the root is a thing the client decides in their own words, at the
 * ceremony, under their own passkey — so it is asked, in Part B, where the
 * estate's standing has been stated since version 1.
 *
 * This version ADDS ONLY. Every v5 and v6 question keeps its id, its part, and
 * its wording byte for byte; `questioncatalog.v5.ts` and `questioncatalog.v6.ts`
 * freeze both sets and a law test compares them against this file on every run.
 * An interview begun under v6 replays against the v6 rows already seeded in the
 * answer store, which `seedCatalog` never rewrites.
 *
 * What v7 adds — two pages in Part B, and nothing else anywhere:
 *   B3   the STATEMENT of the law: level 1 sees all; below, sight is granted
 *        and never assumed;
 *   B4   the GRANT question: for each relationship the census creates, may a
 *        level see the level beneath it? Nothing ticked is the fail-closed
 *        grant — which is also what an estate that never reaches this page
 *        compiles to.
 *
 * The wording below is DRAFT. The founder settles final wording at PR review;
 * no builder invents a number, a default, or an extra option.
 */
/**
 * Version 8 (29 August): THE CFO READS THE ESTATE — the first version that
 * REWORDS rather than adds.
 *
 * AEREDIUM's Chief Financial Officer walked AER 360 on 29 August 2026 and wrote
 * his review question by question. The founder adopted it, with one amendment
 * (the AERX rate, which is not a catalog matter and lives in
 * `@aeraccounts/shared/aerx.ts`). Spec 57 is that review.
 *
 * Every earlier version ADDED ONLY, and the law test could therefore hold the
 * live catalog against every frozen set: a comma moved anywhere failed the
 * build. Version 8 cannot be held that way, because changing wording is its
 * whole purpose. So the law is restated in the shape the shipped versions
 * actually relate to each other, and `questioncatalog.v7.ts` — new with this
 * version — is the record of exactly what v7 asked before a word of it moved:
 *
 *   THE CHAIN IS HELD FROZEN-TO-FROZEN: v5 ⊆ v6 ⊆ v7, byte for byte, without
 *   reference to the live catalog at all. Those versions still exist in the
 *   answer store and interviews still replay against them.
 *
 *   THE LIVE CATALOG IS HELD AGAINST v7 THROUGH A NAMED AMENDMENT LIST. Every
 *   question this version rewords is named in `onboardingcompiler.test.ts` with
 *   its v7 wording and its v8 wording; a question NOT on that list must still
 *   match v7 byte for byte. So the review changed what it ordered and not one
 *   comma more, and the test is where a reader checks that claim.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). `seedCatalog` writes rows
 * keyed by version and never rewrites one, so an interview begun under v7 goes
 * on reading v7 rows: it keeps the prompt-as-asked it recorded, and it still
 * compiles. The compiler reads ANSWERS, not prompts, and every mapping this
 * version changes keeps the question id its answers are filed under.
 *
 * What v8 changes, by the CFO's own count numbers (spec 57):
 *   2   money words become payment words: spend/spent → pay/paid, "funds" →
 *       "digital assets", and digital assets are never called "money";
 *   4   Q3 spells out PSP and its "Other" gains the describe box it promised;
 *       Q5 becomes a dropdown of offered currencies (kind `currency`);
 *   5   Q8's roles become a dropdown of what a person PRIMARILY does; Q9 and
 *       Q10 speak of ENTITIES, and Q10 names each entity's principal in split
 *       name and email boxes;
 *   6   the vocabulary a client can read: Q11's perp venue explained, "child"
 *       and "half" deleted, the policy boundaries named, the level count
 *       stated, the timezone note made honest without steering;
 *   7   the DUPLICATE CEILING: C1 is removed and C2 survives as the company
 *       ceiling, carrying "on the Aeredium network";
 *   8   Q23's payee entries gain a description-or-type field and a chain.
 *
 * One question is ADDED (A3D, the describe box), one is REMOVED (C1), and no
 * question id is reused for a different question — ever.
 */
/**
 * Version 9 (30 August): LEVELS ARE STANDING, NOT OWNERSHIP — the founder's
 * ruling of 29 August 2026, correcting a reading in the CFO's review.
 *
 * In the founder's own terms: LEVELS ARE STANDING WITHIN ONE COMPANY, never
 * ownership. Level 2 can be the company's custody clients, level 3 its partial
 * custodians, all one company on one bill under one charter. A SUBSIDIARY exists
 * only by DESIGNATION: it is a separate company, it walks its own onboarding from
 * the beginning, it receives its own billing, and it is billed at the same rate as
 * a completely different organisation.
 *
 * Version 8 asked a client whether "companies you OWN (subsidiaries)" would
 * operate beneath them, and told them at Part B that "every subsidiary" would
 * live inside their answers. Both sentences said that a level below the root is a
 * company the client owns. Neither is true, and a client answering them was being
 * asked to describe their group structure when the question is about STANDING —
 * who holds what, inside this one company, under this one charter.
 *
 * So this version rewords, and rewords ONLY. No question is added by the wording
 * count, none is removed, and no id is reused. What moves, and the count of spec
 * 60 that ordered it:
 *
 *   1  A3's aggregator option, A9's whole question and its options, A10's prompt
 *      and its relation field, B1, B2, and Part E's heading and both its
 *      questions — every place the interview said a lower level was a company
 *      owned by the client now says what a lower level actually is: a standing.
 *
 * AND ONE PART IS ADDED, by count 2 — PN0, PN1 and PN2 in the Account Creation
 * Interview: the CFO's real ask, a named principal below level one holding an
 * AREA OF RESPONSIBILITY with its own caps, inside the same company and the same
 * charter. See the block above `PRINCIPAL_AREA` for what compiles and what is
 * recorded-and-not-enforced, and why.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d), by exactly the machinery
 * version 8 relied on: `seedCatalog` writes rows keyed by version and never
 * rewrites one, so an interview begun under v8 goes on reading v8 rows — it keeps
 * the prompt-as-asked it recorded, and it still compiles. `questioncatalog.v8.ts`
 * — new with this version — is the record of what v8 asked before a word of it
 * moved, and the law test holds this catalog against it through a named
 * amendment list, exactly as spec 57's list held v8 against v7.
 */
/**
 * Version 10 (31 August 2026): THE EYES THE CHARTER ASKED FOR — the founder's
 * rulings of 30 August 2026, from a live refusal in a real client's estate.
 *
 * "It is the questionnaire that decides the policy, and it is our job to follow
 * what the questionnaire said — he never asked for a second pair of eyes."
 *
 * A client whose wallet-account charter names EXACTLY ONE approver, at a release
 * quorum of ONE, was refused when he approved his own payee-address promotion.
 * The estate told him a second approver was required. His charter had never
 * asked for one, and the only person it permits to approve is the only person
 * who submits — so the refusal was not a protection, it was a deadlock.
 *
 * The Policy Interview has asked this question since version 6: C15, "May the
 * person who prepares a payment also count among those who release it?" The
 * ACCOUNT interview never asked it, so a wallet-account charter could not answer
 * it, and the estate answered for the client — always "No", never asked, and
 * enforced as though it had been.
 *
 * This version ADDS ONE QUESTION and rewords nothing:
 *
 *   WA2   beside WQ and WA1, where the approvers are already being shaped: "May
 *         the person who submits a payment also be one of those who approve it?"
 *         Each choice states its own consequence, because the consequence is the
 *         whole of what the client is choosing between. It compiles into the
 *         same `requesterCountsAsSigner` field C15 compiles into — one fact, one
 *         field, one law (`approvallaw.ts`).
 *
 * NO SECOND ESTATE QUESTION IS INVENTED. C15 already asks it for the Policy
 * Interview and is unchanged, byte for byte.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d), by the machinery every
 * version since 8 has relied on: `seedCatalog` writes rows keyed by version and
 * never rewrites one, so an interview begun under v9 goes on reading v9 rows —
 * it keeps the prompt-as-asked it recorded, and it still compiles, with no
 * answer to WA2 and therefore governed by its charter's own arithmetic.
 * `questioncatalog.v9.ts` — new with this version — is the record of what v9
 * asked, and the law test holds this catalog against it through an amendment
 * list that is EMPTY: nothing was reworded, and one question was added.
 */
/**
 * Version 11 (31 August 2026): THE GREAT RETIREMENT — the interview asks only
 * what it keeps.
 *
 * The founder's ten decisions of 30 August 2026 on the Dead Questions paper,
 * filed beside the Charter Fidelity Audit, under his standing law: "It is the
 * questionnaire that decides the policy" — and its corollary, which is what this
 * version is: A QUESTION WHOSE ANSWER DECIDES NOTHING MUST NOT BE ASKED.
 *
 * It is the first version that REMOVES in bulk. Twenty-eight questions leave the
 * live catalogs and three lose their REQUIRED flag. Every id is retired for ever
 * and none is ever reused — an answer already filed under one of them is an
 * answer to the question v9 asked, and a new question wearing its id would
 * silently inherit it.
 *
 * ─── WHAT RETIRES, AND WHY EACH ONE DOES ─────────────────────────────────────
 *
 *   C7, C8      the payment time windows. The platform stops storing them under
 *               spec 71, so the estate stops asking. Their compiler wiring goes
 *               with them.
 *   D1, D2, D3  the estate-level agent limits and the agents' overseer. Agent
 *   D5          controls live in the twelve role templates and in the agent
 *               account dialect, and nothing ever read these four.
 *   AG4         "may this agent pay off its list?" — `agentlaw.ts` denies an
 *               off-list agent payment REGARDLESS OF ANY ANSWER, so the question
 *               implied a choice that does not exist. Asking it was the fault.
 *   A2, A3,     know-your-business facts, not policy. The industry description
 *   A3D, A6,    moves to the START of the KYB flow (`routes/kyc.ts`), whose
 *   A7          record may be referenced back for IDENTIFICATION ONLY and never
 *               for policy.
 *   A10, A12,   promised roads that do not exist. A10 said it built a node per
 *   E1          entity; A12 said it opened a wallet account per agent; E1 said
 *               it opened a delegated interview per level. None of the three was
 *               ever read by anything, and no census fact any other machinery
 *               genuinely uses was lost with them — A1, A4, A5, A8, A9 and A11
 *               are the ones that are used, and all six survive.
 *   C2, C3,     THE ESTATE'S AGGREGATE IS DERIVED, NEVER ASKED (decision six).
 *   C3W, C4,    In the founder's words: "The aggregate is the total of what the
 *   C13, C13L,  estate can move — we can add all of the answers of the wallets
 *   C14, C14N,  and automatically we know the full answer." So the estate's
 *   C17, C17D,  capacity per measure is the SUM across its wallet accounts'
 *   C17E        compiled limits (`services/estatecapacity.ts`), displayed where
 *               its capacity is spoken and never put to the client. C17E follows
 *               C17D out because it existed only behind it.
 *   C5, C6      the estate-wide approved list. Lists live on the accounts that
 *               pay. A charter that asks no destination question authors NO
 *               destination rule — never "anyone, freely".
 *
 * Twenty-eight questions in all, and NOT ONE OF THEM IS WA2, which version 10
 * added the day before this one and which decides `requesterCountsAsSigner`.
 *
 * AND THE REQUIREMENT RETIRES FROM P4 / O4 / AG6 — "who runs this account", one
 * question in three dialects. See the block above `WHO_RUNS_IT_NOTE`.
 *
 * ─── PART C IS RENAMED, BECAUSE IT NO LONGER HOLDS A CEILING ─────────────────
 *
 * "Part C — The company ceiling" now holds the networks, the release quorum and
 * its roster, the separation of duties, how long a hold may wait, the security
 * contact and the change quorums. Not one ceiling among them. A heading that
 * names a thing the part does not contain is the same overclaim count 4 is about,
 * one level up, so the part is "Part C — The company's rules".
 *
 * ─── AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d) ─────────────────────────
 *
 * RETIREMENT IS PROSPECTIVE. `seedCatalog` writes rows keyed by version and never
 * rewrites one, so an interview begun under v10 goes on reading v10's rows: it
 * keeps the prompt-as-asked it recorded, it reads back its history in full, and
 * it still compiles — `compileCharter` reads whatever ANSWERS an interview has
 * rather than demanding a fixed set, and every read of a retired question is kept
 * for the estates that answered it. A retired question is one this estate stops
 * ASKING. It is never a rewrite of what a client already said.
 *
 * `questioncatalog.v10.ts` — new with this version — is the record of what v10
 * asked before one question of it was retired, and the law test in
 * `onboardingcompiler.test.ts` holds this catalog against it through a named
 * RETIREMENT list beside a named amendment list, exactly as spec 57's and spec
 * 60's lists held v8 against v7 and v9 against v8.
 *
 * AND WA2 IS NOT RETIRED. Version 10 (spec 65) added it the day before this one:
 * "may the person who submits a payment also be one of those who approve it?" —
 * a question the account interview never asked and the estate answered for the
 * client. It decides `requesterCountsAsSigner`, so it decides something, so it
 * stays. The retirement list below is held against v10, WA2 included.
 */
/**
 * Version 12 (31 August 2026): THE WAIT THAT HAS NO CLOCK — C16 retires, because
 * nothing expires.
 *
 * The founder's decision five of 30 August 2026, in his own words: "The payment
 * will be held until the answer is provided. Only the answer can end the block
 * that payment held. And of course, the client is free to cancel the payment."
 *
 * The access platform enacted it: a held request no longer expires, on any layer,
 * and the stored approval-window field is no longer enforced by anything. What was
 * left behind here was a question that still asked for it:
 *
 *   C16   "When a payment is held for approval, how long may it wait before it is
 *         refused automatically?" — four choices, one of them Custom.
 *   C16C  "How long, then? Name the length of time."
 *
 * The pair promised an AUTOMATIC REFUSAL. No layer performs one. Under the
 * standing law — the questionnaire asks, the client decides, the decisions become
 * the policy, the product enforces the policy — a question whose answer nothing
 * enforces is a promise this estate cannot keep, and the cure is retirement, not a
 * softer sentence on the page. This was the architect's drafting gap when spec 67
 * audited every surviving compilesTo, not the founder's ruling changing.
 *
 * BOTH IDS ARE RETIRED FOR EVER AND NEITHER IS EVER REUSED. Every C16 answer
 * already filed is an answer to the question versions 6 through 11 asked, and a
 * new question wearing its id would silently inherit it.
 *
 * ─── AND PART C KEEPS ITS HEADING ────────────────────────────────────────────
 *
 * "Part C — The company's rules" was named by version 11 for what the part
 * actually holds. It holds one thing less now, and every remaining word of the
 * heading is still true, so nothing about it moves: the amendment list beside this
 * version's retirement list is EMPTY, and the law test proves it by holding every
 * other v11 question against `questioncatalog.v11.ts` byte for byte.
 *
 * ─── AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d) ─────────────────────────
 *
 * RETIREMENT IS PROSPECTIVE, exactly as version 11's was. `seedCatalog` writes
 * rows keyed by version and never rewrites one, so an interview begun under v11
 * goes on reading v11's rows: it keeps the prompt-as-asked it recorded, it reads
 * back the length of time it chose, and it still compiles. What CHANGES for that
 * estate is not its answer but what the platform does with it — nothing — and the
 * read-back says so beside the answer rather than leaving it to be discovered
 * (`services/onboarding.ts`, the recorded-window line).
 *
 * `questioncatalog.v11.ts` — new with this version — is the record of what v11
 * asked before this pair was retired, and the law test in
 * `onboardingcompiler.test.ts` holds this catalog against it through a named
 * RETIREMENT list beside an EMPTY amendment list, exactly as spec 67's lists held
 * v11 against v10.
 */
/**
 * Version 13 (20 September 2026): A ZERO IS A WALL — and the estate says so
 * wherever a figure is written. The founder's ruling of the same day:
 *
 * "If 0 is the upper limit, then nothing should work. 0 is all by default, and
 * it is up to the owner to make the changes and to put real numbers there. That
 * should be made clear in the MCP help and in the manual, and in any notice that
 * we give an owner."
 *
 * Two different things are called nothing. A BLANK money field is ruling 13t: no
 * rule, no limit, the loosest answer, and the read-back has always said so. A
 * WRITTEN ZERO — `cents: "0"`, which the validator accepts — compiles to a rule
 * whose figure is 0, which the engine enforces as a wall: nothing passes it. The
 * estate was right in both cases and said so in neither: `MONEY_NOTE` spoke of a
 * blank field and never of zero.
 *
 * This version REWORDS ONE NOTE and nothing else. `MONEY_NOTE` gains the two
 * sentences the whole estate now says about an amount, read from their one home
 * in the shared package (`ZERO_IS_A_WALL`, `@aeraccounts/shared`):
 *
 *   "Left blank, there is no limit. A zero is not blank: nothing is paid under a
 *   rule of zero until you write a figure."
 *
 * Every money question of the Account Creation Interview carries them — P3, T1,
 * O1, O2, X2, AG2 and AG3 — and no prompt, part, kind or other note moves by a
 * character. The Policy Interview has asked no money question since version 11
 * and is untouched. PN2's note is its own and not `MONEY_NOTE`, as the block
 * above it says, and it stays as it is: its amounts are recorded and not
 * enforced, so a zero written there walls nothing today.
 *
 * THE COMPILER IS UNCHANGED. A blank still compiles to no rule; a zero still
 * compiles to the rule with 0. What changes is the telling: the page says it
 * before the answer, and the read-back (`services/onboarding.ts`) speaks a
 * written zero as "US$0 and 00 cents — nothing is paid under this rule until you
 * write a figure." — on every version, because what a zero does was always the
 * machinery's and never the version's.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). A note is a question's wording
 * as much as its prompt is — it is on the page a client reads before they answer
 * — so a shipped note never changes either, and this is a new version rather
 * than an edit. `seedCatalog` writes rows keyed by version and never rewrites
 * one, so an interview begun under v12 goes on reading v12's rows and v12's note.
 * `questioncatalog.v12.ts` — new with this version — is the record of what v12
 * asked, and it is the first twin to carry each question's NOTE, because this is
 * the first version whose change is in one. The law test in
 * `onboardingcompiler.test.ts` holds this catalog against it through a named
 * amendment list of the seven notes, each with its v12 and its v13 wording, and
 * every other field of every question byte for byte.
 */
/**
 * Version 14 (20 September 2026): THE QUESTIONNAIRE ASKS WHO APPROVES A PAYEE,
 * WHETHER A VENUE MAY BE ONE, AND WHO HOLDS THE WALLET — and every answer reaches
 * the engine (spec 92; the founder's rulings of the same day, the U1 program,
 * version 2, Chain 2).
 *
 * A question is a chain: asked, compiled, carried, enforced, and spoken in the
 * same words at the read-back, the refusal, the MCP and the manual. This version
 * ADDS SEVEN QUESTIONS AND ONE OPTION, and rewords nothing:
 *
 *   C11A   who approves a new payee — the payment approvers at the payment
 *          count, the change approvers at the change count (how every estate
 *          has worked until now, and the default where an older interview never
 *          answered), or the company's CFO or the CFO's delegate;
 *   C11C   behind the third answer only: the CFO or delegate by name and work
 *          email, a roster of one at a count of one;
 *   C19    may a payee address be the contract of a trading venue or exchange —
 *          Yes by default (the founder: unless the questionnaire stipulates
 *          otherwise, it is accepted), and on No one rule for the engine,
 *          `destination_venue is_not "" → deny`, and one refusal at the payee
 *          door the moment such an address is entered;
 *   W1     a seventh purpose, the customer's partial-custody account — the
 *          customer initiates, the company approves above a figure;
 *   WO1    who holds this wallet: one person, who receives it and opens it on
 *          their device — or No one, a wallet operated from AER 360 only;
 *   WO2    the third party to the wallet's activation and its largest payments,
 *          by name, surname, work email and title (CEO, CFO or COO), asked
 *          whether or not WO1 names a person;
 *   WO3    up to what amount the holder may pay alone — asked only where WO1
 *          names one;
 *   WO4    up to what amount two signatures are enough; above it, all three.
 *
 * ─── THE TWO FIGURES THAT ARRIVE WRITTEN ─────────────────────────────────────
 *
 * WO3 and WO4 are the two money questions in the estate whose field is NOT
 * blank: each arrives with US$1.00 already written (the founder, 20 September
 * 2026: "we do not write a number for them; the default should be one dollar").
 * The owner replaces it; until they do, one signature covers a dollar, two cover
 * a dollar, and everything above needs three — and because the two figures are
 * then equal, the read-back refuses to be confirmed until a real figure is
 * written, in the sentence spec 92 gives it. The default is shown as a WRITTEN
 * figure, not a suggestion, and the note beside the field says so. It is a
 * property of the question (`written`), pinned by the law test like the
 * wording: a change to it is a new version, never a quiet edit.
 *
 * ─── WHICH ID THE VENUE QUESTION WEARS, AND WHY NOT C16 ───────────────────────
 *
 * Spec 92 drafts the venue question as "C16". C16 is a RETIRED id: catalog
 * versions 6 through 11 asked it as the waiting window of a held payment, version
 * 12 retired it, and this file has said since version 8 that no question id is
 * ever reused for a different question — every C16 answer already filed is an
 * answer to the question v11 asked, `compileCharter` still reads C16 as a length
 * of time for those estates, and the read-back still speaks it beside the line
 * that says nothing enforces it. A venue question wearing that id would inherit
 * every one of those readings. So it is C19, the next number Part C has never
 * used, and the door's refusal cites C19. The tension and its resolution are in
 * the PR body, as the standing law directs.
 *
 * ─── AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d) ─────────────────────────
 *
 * `seedCatalog` writes rows keyed by version and never rewrites one, so an
 * interview begun under v13 goes on reading v13's rows: it is never asked the
 * seven, it keeps the prompt-as-asked it recorded, and it still compiles —
 * C11A unanswered compiles to the second answer, so no existing charter changes
 * meaning; C19 unanswered compiles to no rule; and a wallet account that never
 * saw WO1 to WO4 keeps its hold rules exactly as today, because the signing
 * tiers are the law of every account that answered them under version 14 or
 * later, and of no other. `questioncatalog.v13.ts` — new with this version — is
 * the record of what v13 asked, and the law test in `onboardingcompiler.test.ts`
 * holds this catalog against it through a named ADDITION list of seven beside an
 * amendment list of one (W1's options), every other field of every question byte
 * for byte.
 *
 * ─── THE STRIKE ──────────────────────────────────────────────────────────────
 *
 * This version also ends two enforcements no live question stands behind: the
 * weekly and monthly volume rules the compiler wrote from C3W and C4 of catalog
 * versions before 11 (the founder, 20 September 2026: the owner's limits are per
 * transaction and per day). An interview replayed under an old version compiles
 * those two answers as recorded, never enforced, and the charter names the gap
 * in words as the payroll cadence does.
 */
/**
 * Version 15 (8 October 2026): NO SIGNING ENTRY IS BORN OR LEFT AT ZERO — the
 * company's two ceilings are asked again (Spec AER360-115; a named person's ruling of 1
 * October 2026, the estate's half of it).
 *
 * "No signing entry on an account is born or left at zero; founder-signs-nothing
 * is a hold or a second-approver rule, never a zero." Since the access
 * platform's Spec 159, a signing entry whose per-payment or daily limit is zero
 * refuses every payment on its account at the front door, in the sentence
 * "<entry>'s per-payment limit has not been set to more than zero. Set it to a
 * figure above zero for the payment to be approved." Every entry this estate
 * drew up was born at zero, and on 7 October 2026 a client company's first
 * payment on Group 100 met that wall. The figures that lift it can only be the
 * client's own: the standing law forbids a default, a floor or a habit.
 *
 * Catalog v11 retired the two questions that held them — C2, the company
 * ceiling, and C3, the daily total — into the derived aggregate (spec 67, count
 * 2). The aggregate stands, as the total of what the wallet accounts can move;
 * what it cannot be is the figure on the estate's OWN signing entries, which
 * sign the estate's payments and which the platform judges. So this version ASKS
 * THE TWO AGAIN, in Part C after the networks and before the approvers,
 * COMPULSORY AND ABOVE ZERO, with a note that says why a zero is not an answer
 * and what the road is instead: approval.
 *
 * THEIR OWN IDS, BECAUSE THEY ARE THE SAME TWO QUESTIONS. The rule against
 * reusing an id is a rule against a DIFFERENT question inheriting old answers;
 * these are the company's absolute per-payment ceiling and its daily total, the
 * compiler has read C2 as `denyCeiling` and C3 as `dailyTotal` for every version
 * that asked them and still does, and every answer filed under v5 to v10 keeps
 * its prompt-as-asked. C3 is version 10's wording byte for byte. C2 is version
 * 10's wording less four words, "on the Aeredium network": its compiled rule has
 * never carried a chain condition, and the figure is now written where it bounds
 * every payment the account signs, on every network, so the question says so.
 *
 * AND ONE STATEMENT MOVES. B1 told a founder that what the company can move is
 * set on the wallet accounts that pay; with the ceilings asked, that is no longer
 * the whole truth, so B1 names them. Nothing else in either interview moves.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). `seedCatalog` writes rows
 * keyed by version and never rewrites one, so an interview begun under v14 is
 * never asked C2 or C3 and compiles exactly as it did; the compulsion is the law
 * of interviews begun under this version or later (`CEILINGS_FROM_CATALOG_VERSION`).
 * An estate whose charter never held the two figures is named — on its write
 * receipt and by the once-run road (`services/charterceilings.ts`) — and is
 * cured by answering them, never by a number of ours. `questioncatalog.v14.ts` —
 * new with this version — is the record of what v14 asked, and the law test in
 * `onboardingcompiler.test.ts` holds this catalog against it through an ADDITION
 * list of two beside an amendment list of one.
 */
/**
 * Version 16 (29 October 2026): THE FIGURES OF A POLICY, UNDER THE OWNER'S FIVE
 * RULINGS OF 29 OCTOBER 2026 (Spec AER360-CAT-16), given after he took the
 * AEREDIUM estate through its Policy Interview on production.
 *
 * One. "When a field is left empty on the upper limit, it means no limit. The
 * lower limit, though, cannot be left empty. If it is left empty, when the
 * owner clicks Next, a message has to appear to say, 'You need to establish a
 * lower limit.'"
 * Two. "A weekly limit automatically gets filled by multiplying the daily limit
 * by 7. A monthly limit is automatically getting filled by multiplying the
 * daily limit by 31."
 * Three. "Simply ask the client to confirm so that he can see the numbers. But
 * it cannot be changed. If he wants to change it, he has to go and change the
 * daily limit."
 * Four. The sandbox allowance: "Add a zero. Make it 100."
 * Five. "We should accept the numbers that the client enters as the numbers for
 * production, and we simply tell the client that we replaced those numbers with
 * the maximum numbers allowed under the sandbox."
 *
 * This version ASKS NOTHING NEW AND RETIRES NOTHING. What moves, and only this:
 *
 *   THE LOWER LIMITS ARE COMPULSORY (ruling one). A lower limit is the figure
 *   above which a payment waits for a second person — O2 (operations and the
 *   general dialect), P3 (payroll), and the per-payment figure of a named
 *   person on PN2. O2 and P3 gain the REQUIRED mark, and their note replaces
 *   the blank's sentence with the ruling's: "This field cannot be left empty.
 *   A zero is not blank: nothing is paid under a rule of zero until you write
 *   a figure." (`LOWER_LIMIT_NOTE`, read from `LOWER_LIMIT_IS_A_WALL` in the
 *   shared package). Pressed Next with one empty, the page says the owner's
 *   sentence, "You need to establish a lower limit."; the read-back, the
 *   confirm and the compiler refuse the same way, walking back to the page.
 *   PN2's note loses "Leave one empty for no limit of that kind": the
 *   per-payment figure is required where a person is named, the daily total
 *   may be blank, meaning no limit, and both stay recorded and not enforced.
 *
 *   THE UPPER LIMITS ARE UNTOUCHED. A blank still means no limit, said in the
 *   note in those words — "Left blank, there is no limit." — on O1 and X2,
 *   which may be blank, and on T1, AG2 and AG3, which keep their required mark
 *   because a ceiling the platform refuses at zero cannot be blank. C2 and C3
 *   keep version 15's note, byte for byte.
 *
 *   THE WEEK AND THE MONTH ARE DERIVED (rulings two and three). No question
 *   asks them; wherever a daily figure is answered — C3 here; O1, X2 and AG3
 *   in a wallet account — the charter records a weekly figure at seven times
 *   it and a monthly figure at thirty-one times it, and the read-back says the
 *   three on one line a founder confirms and cannot edit: "To change the
 *   weekly or monthly figure, change the daily figure." (`@aeraccounts/shared`,
 *   `derivedvolumes.ts`). THEY COMPILE INTO NO RULE (the amendment of 30
 *   October 2026): the compiler writes the daily rule alone, as version 15
 *   wrote it, because on Group 100 the gateway asserts the day's amount only
 *   and the enclaves refuse a weekly or monthly rule with no fact behind it;
 *   their enforcement waits on a gateway spec that asserts the week and the
 *   month. A catalog question's `compilesTo` says so beside each daily figure;
 *   no prompt moves for it.
 *
 *   THE SANDBOX STATEMENT (rulings four and five). B1, the standing statement at
 *   the head of the interview, opens with the sandbox statement: every figure is
 *   answered as it will stand in production and recorded as a production
 *   figure; while the estate is in the sandbox, every figure above the
 *   allowance — US$100 per payment and US$100 in all — is replaced by the
 *   allowance, and the page says so beside the figure; when the estate goes
 *   live the figures take effect with nothing further from the founder. The
 *   word is "sandbox", never "test network". The interview's pages refuse no
 *   figure for the sandbox any more (`services/sandboxlaw.ts`).
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). `seedCatalog` writes rows
 * keyed by version and never rewrites one, so an interview begun under v15 goes
 * on reading v15's rows: it may still leave O2 or P3 empty, it keeps the
 * prompt-as-asked it recorded, and it still compiles — the lower limits are the
 * law of interviews begun under this version or later
 * (`LOWER_LIMITS_FROM_CATALOG_VERSION`), and an existing charter with a blank
 * lower limit is named by the owner's once-run read (`blank-lower-limits`), so
 * that its founder can be written to, and is refused at its next amendment.
 * `questioncatalog.v15.ts` — new with this version — is the record of what v15
 * asked, and the law test in `onboardingcompiler.test.ts` holds this catalog
 * against it through an amendment list of four (B1's prompt; the notes of O2,
 * P3 and PN2) beside a REQUIREMENT list of two (O2, P3), every other field of
 * every question byte for byte.
 */
/**
 * Version 17 (2 November 2026): DEPARTMENTS ON LEVEL 1 (Spec AER360-DEPT-1),
 * the owner's ruling of that day. "Departments are not an afterthought on a
 * settings page; they are part of the policy, born where the policy is born, in
 * the Policy Interview, in an early chapter before the people are named."
 *
 * This version ADDS ONLY. Four questions, and every version-16 question keeps
 * its id, its part, its kind, its prompt and its note byte for byte:
 *
 *   DP1   "How many departments does your company have?" — a count, one or more;
 *   DP2   "Can you please list them?" — one per line, the count matching DP1;
 *   DP3   the departments that have to do with the moving of funds, at least
 *         one, its options the list DP2 answered;
 *   A8D   "Which department is this person in?" — after the census, one
 *         department per person, from the list.
 *
 * THE CHAPTER COMPILES INTO NO RULE. A department is a container of people,
 * not of money: the charter records the list and the placements as part of the
 * policy document, the write creates them on the estate, and no evaluation,
 * figure, signer or platform call reads them (`departments.test.ts` proves a
 * charter compiles to the same rules with and without them).
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). An interview begun under v16
 * goes on reading v16's rows and is never asked the chapter. An estate whose
 * charter was written before it is offered the chapter by the amend road
 * (Spec AER360-116), which carries the census and asks the four; until the
 * founder answers, nobody shows a department. `questioncatalog.v16.ts` — new
 * with this version — is the record of what v16 asked.
 */
/**
 * Version 18 (5 November 2026): A WALLET'S PRINCIPAL CAN BE REPLACED (Spec
 * AER360-PRINCIPAL-1), the owner's rulings of 3 and 5 November. "It needs to
 * be in the policy questionnaire as to who would replace the principal in case
 * of something happening to the principal." "A principal at the creation may
 * not know who his successor will be. Therefore, you need to provide for a
 * time in the future when that decision is made."
 *
 * This version ADDS ONLY. One chapter after "Your departments", one question,
 * and every version-17 question keeps its id, its part, its kind, its prompt
 * and its note byte for byte:
 *
 *   PS1   "Who would replace the principal in case of something happening to
 *         the principal, whether the sale of the business, the replacement by
 *         the force of the law, or an event that is beyond anybody's control
 *         or expectation?" — one row per wallet of the estate, dressed onto
 *         the page from the application database on its way out: the wallet
 *         (read-only), its principal (read-only where the birth recorded one;
 *         a choice among the seated Level 1 people where it did not), and its
 *         successor, a seated Level 1 person other than the principal, or "not
 *         yet decided".
 *
 * THE CHAPTER COMPILES INTO NO RULE. The answers are facts of the charter,
 * written onto each wallet when the charter is written; no evaluation, figure,
 * signer or platform call reads them. A successor named later is an amendment
 * like any other answer, by the amend road, confirmed by the quorum.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). An interview begun under v17
 * goes on reading v17's rows and is never asked the chapter; an estate whose
 * charter was written before it is offered the chapter once by the amend road.
 * `questioncatalog.v17.ts` — new with this version — is the record of what v17
 * asked.
 */
/**
 * Version 19 (6 November 2026): THE ESTATE LEARNS THE FORTY-SEVEN (Spec
 * AER360-NET-1), the owner's ruling of that day: "You need to deliver the 47 …
 * chains, so you change that … table now." The judge — the policy engine —
 * serves forty-six EVM chains and Solana; the estate's chain table now holds
 * exactly those, and the two questions that offer networks offer them all.
 *
 * This version CHANGES ONE THING AND ADDS NOTHING. The OPTIONS of C9 (the
 * Policy Interview's other networks) and X1 (the trading dialect's) become
 * `OTHER_NETWORKS`: the display name of every row of the chain table the
 * platform serves, in the table's order — Solana included, Bitcoin struck
 * (Spec NET-2, 29 October 2026; still not a network C9 or X1 offers, and since
 * version 20 a HOLDING asked by its own question, C9B), Tron later, the AEREDIUM
 * test network fenced out as before. Every version-18 question keeps its id,
 * its part, its kind, its prompt and its note byte for byte; nothing appears
 * and nothing retires. `questioncatalog.v18.ts` — new with this version — is
 * the record of what v18 asked, and the law test in
 * `onboardingcompiler.test.ts` holds this catalog against it with an addition
 * list of none and version 18's four-network offer as a literal.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). An interview begun under v18
 * goes on reading v18's rows and its four-network offer. THE AMEND ROAD ASKS
 * C9 AGAIN: a choice whose options changed between the versions is not
 * carried (`carriable`, Spec AER360-116), so every estate with a written
 * charter answers C9 afresh on its next amendment, from the forty-seven, and
 * the read-back shows it among "What you answered now"; its standing choice
 * stays on the written charter until that amendment is confirmed.
 */
/**
 * Version 20 (12 November 2026): BITCOIN, HELD AS A STORE OF VALUE (Spec
 * AER360-BTC-1). Three rulings of the founder's. 29 October 2026 (Spec NET-2),
 * Bitcoin struck from the networks a company may name: "We can have that in
 * the payment, but certainly not as a supported network. It takes 1 hour to
 * obtain any finality." 10 November 2026: "Bitcoin has to be placed back." 12
 * November 2026, saying what he meant: "you cannot use Bitcoin as a method of
 * payment for high-frequency payments or trading because Bitcoin finality
 * takes 1 hour. However, you cannot deny that Bitcoin is a store of value.
 * Therefore, some of our clients may want to hold their value in Bitcoin and
 * move from there to other networks whenever they want to have high-frequency
 * trading or another method of payment."
 *
 * So bitcoin does not return to C9's list: it is held, and the questionnaire
 * asks whether — the client decides. This version ADDS ONE QUESTION AND
 * CHANGES NOTHING ELSE:
 *
 *   C9B  "Will this company hold bitcoin as a store of value?" — Yes or No,
 *        compulsory, in Part C straight after C9 and not inside it. Its note
 *        says, in the founder's sense, that some companies keep part of their
 *        value in bitcoin and the charter records whether this one will; that
 *        bitcoin is not a method of payment, because a Bitcoin payment takes
 *        about an hour to be final; and that wrapped bitcoin is not offered
 *        (ruling of 13 September 2026). As first built the note said bitcoin
 *        "can be moved from here"; the security reading of 12 November 2026
 *        (Brief AER360-BTC-1b, finding 8) found that a promise of what the
 *        estate cannot yet do, and it was reworded before this version
 *        shipped: no interview was ever asked the earlier words.
 *
 * IT COMPILES INTO NO RULE. Yes writes `bitcoin` onto the charter as a HELD
 * network (`heldNetworks`; `bitcoin-testnet` where the charter is compiled for
 * a sandbox estate); No writes nothing; a charter that was never asked holds
 * no bitcoin. Nothing joins the chain allowlist, nothing is sent to the
 * platform, and C9 and X1 offer exactly what they offered: `OTHER_NETWORKS`
 * is still the chains the platform serves, and a Bitcoin row is not one.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). An interview begun under
 * v19 goes on reading v19's rows and is never asked C9B; a standing company
 * gains it by a charter change, where the amend road asks only what is new.
 * It is NOT owed "before payments can be made" (`charterQuestionsOwed`): no
 * payment waits on it. `questioncatalog.v19.ts` — new with this version — is
 * the record of what v19 asked.
 */
/**
 * Version 21 (17 November 2026): BITCOIN, SENT, AND THE CLIENT'S FEE SCALE
 * (Spec AER360-BTC-2). The owner, 16 November 2026, of the network fee of a
 * Bitcoin payment: "That is up to the client and the client policy to set,
 * not for anybody else." "The gas fee on Bitcoin has to be set in terms of a
 * percentage of the transaction ... it's a percent, not an amount. And the
 * percent is in relation to the total transaction. That needs to be built
 * inside the policy for Bitcoin." "When the client has not set a ceiling,
 * nothing moves, but we explicitly give him a message to tell him why. Then
 * he can fix a limit himself, and then money moves again." And, by the Group
 * 100 session's note of that day: "The fee scale is the client's. For Bitcoin
 * only, when the client's policy says they trade bitcoin, the policy
 * interview shows a scale of the highest network fee the client accepts, as a
 * percentage of the amount the payment sends."
 *
 * This version ADDS ONE QUESTION AND AMENDS ONE NOTE:
 *
 *   C9C  "What is the highest network fee this company accepts on a Bitcoin
 *        payment, as a percentage of the amount the payment sends?" Its own
 *        kind, `fee_scale`: a table of one to eight bands, each a limit in
 *        whole US dollars and a percentage. Straight after C9B, and asked
 *        ONLY where C9B answered Yes. NOT compulsory, and NOTHING ARRIVES
 *        WRITTEN: the owner's recommended scale is shown as the recommended
 *        answer, band by band, and becomes the client's only when the client
 *        takes it. Left with no scale, nothing is written, and the page and
 *        the read-back say that until a scale is set no Bitcoin payment moves.
 *
 *   C9B  ITS NOTE, AMENDED. Version 20's said "Bitcoin is not a method of
 *        payment here", which this spec made untrue: a run may pay a
 *        whitelisted Bitcoin payee. It says now that bitcoin is held here
 *        and may be sent from here to a payee on the whitelist, and keeps the
 *        owner's reason why it is not a method of frequent payment. Its id,
 *        part, kind, prompt and options do not move, so the amend road
 *        carries its answer.
 *
 * WHAT C9C COMPILES TO. The charter records the scale (`bitcoinPayment`).
 * The write puts it on the estate's own policy entry at the access platform,
 * in the platform's own field and form (`bitcoin_fee_scale`: `max_fee_bps`
 * and `below_usd`), UNDER THE ACCOUNT'S OWN KEY. The signing gate judges a
 * Bitcoin payment's fee by it; this estate judges nothing by it and holds no
 * fee figure of its own.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). An interview begun under
 * v20 goes on reading v20's rows, C9B's note as v20 shipped it, and is never
 * asked C9C; a standing company gains the scale by a charter change, where
 * the amend road asks only what is new. It is NOT owed "before payments can
 * be made" (`charterQuestionsOwed`): only a Bitcoin payment waits on it, and
 * the gate's own sentence says so where one is tried.
 * `questioncatalog.v20.ts`, new with this version, is the record of what v20
 * asked.
 */
/**
 * Version 22 (18 November 2026): THE LIMIT IS THE ESTATE'S OWN, AND REMOVING
 * IT IS GOING LIVE (Spec AER360-ONE-1b). The owner, 15 November 2026: "What
 * makes it a sandbox is the limited amount of money that we are permitting to
 * transfer while the client has not onboarded." "$2 means a $2 limit per
 * transaction." "The $2 limit has to be a variable that is manual. And when I
 * remove that variable for a particular client, he goes to no limit.
 * Therefore, he's live." And on 16 November 2026: "Two conditions for a client
 * to go live: 1. They do a KYC. 2. We remove the $2."
 *
 * This version AMENDS ONE PROMPT AND ADDS NOTHING:
 *
 *   B1   THE STATEMENT PART B OPENS WITH. Versions 16 to 21 said "every figure
 *        above the sandbox allowance is replaced by the allowance, US$100 per
 *        payment and US$100 in all … When your estate goes live, your figures
 *        take effect". The first figure is untrue since this spec, and is no
 *        longer a figure of the code: the bound on one transaction is each
 *        estate's own limit, held on its row. The statement now names no
 *        figure. It says the figure answered is recorded for when the estate
 *        is live, that until then one transaction may not exceed the estate's
 *        limit, and that the estate is live when its identity is verified and
 *        AEREDIUM removes that limit. Its id, part and kind do not move, and
 *        it carries no note and no answer, so nothing is carried or compiled
 *        differently.
 *
 * NOTHING COMPILES DIFFERENTLY. B1 is a statement: it has no answer, and no
 * rule, figure or receipt is read from it. The limit is no answer of the
 * client's: it is the realm's law (`services/sandboxlaw.ts`), held at the
 * run's review and before anything is signed, and no question asks it.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). An interview begun under
 * v21 goes on reading v21's B1; the sentence beside each figure, the
 * read-back and the review are dressed at the moment they are served, from
 * the estate's own row, so they name the estate's limit whatever version the
 * interview was begun under. `questioncatalog.v21.ts`, new with this version,
 * is the record of what v21 asked.
 */
/**
 * Version 23 (10 December 2026): EVERY QUESTION SAYS THE ESSENTIAL, AND THE
 * REST IS ITS HELP (Spec AER360-SHORT-1). The owner, 9 December 2026: "The
 * explanations that we are providing are essential, but they are too long.
 * What would be good is to have the essential written down and a button that
 * could say "Read more", where it would pop up a little window with the
 * further explanation as a help." And on 10 December 2026: "The limit should
 * be based on the explanations. The moment it's an explanation, it needs to be
 * behind."
 *
 * This version REWORDS AND ADDS NOTHING. The same questions, in the same
 * order, with the same ids, parts, kinds, answers and conditions, and each
 * compiles to exactly what it compiled to. What moved is the words a person
 * reads:
 *
 *   THE QUESTION'S OWN SENTENCE is a question and nothing else. What a prompt
 *   said beyond its question (who a level is, what "near payments" means, that
 *   a field is mandatory) is no longer in it.
 *
 *   THE EXPLANATION IS A FIELD OF ITS OWN, `help`, served to the page's "Help
 *   with this" and never beside the question. It holds what the prompt said
 *   beyond its question and what the note beside it said, in fewer words.
 *   From this version a question carries NO `note`: nothing stands beside a
 *   question but what a person needs in order to answer it.
 *
 *   A STATEMENT, which is stated and never asked, is the one sentence that is
 *   the statement; the rest of what it said is its help.
 *
 * WHERE THE WORDS ARE. `questioncatalog.words.ts` holds them, one entry a
 * question, and `withWords` lays them over the rows below. A row below still
 * shows the prompt and the note version 22 asked: they are what the frozen
 * twin records, kept here so that this version's change can be read as words
 * and nothing else. A question with no entry of words fails at module load.
 *
 * WHERE THE HELP IS KEPT. The answer store has one column of words beside the
 * prompt, `note`, and this spec adds no column. So a row seeded under version
 * 23 or later carries its help in that column, and the page reads it by the
 * row's own version (`helpIsBehind`): from version 23 the column is served as
 * `help` and nothing is served as a note; before it, the column is the note
 * that stood beside the question, served as it was asked.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). An interview begun under
 * v22 goes on reading v22's rows, each question with its note beside it, and
 * an answer recorded under it reads back as it was asked.
 * `questioncatalog.v22.ts`, new with this version, is the record of what v22
 * asked.
 *
 * ─── VERSION 24: THE TWO STATES' NAMES, AND A PERSON'S LIMITS ENFORCED ───────
 * (Spec AER360-PLAIN-2; the owner's rulings of 9 to 12 December 2026)
 *
 * "The word 'sandbox' should be removed everywhere." "We onboard the client in
 * a limited mode … we switch from limited mode to production mode." And, of
 * the limits a client sets for a named person: "we are enforcing everything
 * that we say to the client or that the client has requested."
 *
 * This version ASKS THE SAME QUESTIONS AND ADDS NONE: the same ids, parts,
 * kinds, answers, conditions and compiles-to lines, in the same order. What
 * changed is words, in `questioncatalog.words.ts`:
 *
 *   B1's help names the two states "limited mode" and "production mode", and
 *   no longer says that an estate "is live".
 *
 *   PN2's help no longer says a person's limits are recorded and not
 *   enforced. They are enforced, by AER 360 itself; the help says where they
 *   are held and that they are not yet a rule of the signing platform's own
 *   judges, and says of a person's trading bounds what was said of them.
 *
 *   And ONE SENTENCE STANDS ON PN2'S PAGE, beside the question and outside its
 *   help: that AER 360 refuses a payment this person enters above these
 *   limits (`onThePageBesideFor`). It is not stored: like the instruction
 *   beside a figure it is made here, from the question, and read by the page.
 *
 * `questioncatalog.v23.ts`, new with this version, is the record of what v23
 * asked: each question's own sentence and its help. An interview begun under
 * v23 goes on reading v23's rows, and an answer recorded under it reads back
 * as it was asked.
 *
 * ─── VERSION 25: THE FLOOR IS THE CLIENT'S OWN ANSWER ────────────────────────
 * (Spec AER360-FLOOR-1; the owner, 18 December 2026)
 *
 * The owner's list of 10 December 2026, its first item: "one rule for each
 * incoming transfer: a token the estate lists, above a small floor, is shown
 * as a deposit; anything else goes to a Spam list." The Spam list was built
 * without the floor (Spec AER360-SPAM-1), because a floor is a figure that
 * decides what a client's own digital assets are called, and no charter
 * answered it. The owner, 18 December 2026: "You cannot hard-code any number.
 * The question is in the policy ... The customer decides the policy, and we
 * do what the policy says."
 *
 * This version ADDS ONE QUESTION AND CHANGES NOTHING ELSE:
 *
 *   C20  "Should small arriving amounts of the digital assets your estate
 *        lists be set aside as spam and, if so, below what amount?" A money
 *        field, the last question of Part C. NOT COMPULSORY, AND NOTHING
 *        ARRIVES WRITTEN: no default, no recommended answer, no suggested
 *        amount, in its own sentence, its help or beside its field. Left
 *        empty, the answer is none. An amount is above zero: a zero would
 *        set nothing aside, and is refused at the page in a sentence that
 *        says to leave the field empty for none.
 *
 * WHAT IT COMPILES TO. The charter records the answer (`incomingFloor`): the
 * amount in US cents, or null where the question was answered with none. A
 * charter whose interview was never asked carries no such key and compiles
 * byte for byte as it did. No rule joins the charter's rule list and nothing
 * is sent to the access platform: the floor is enforced by this estate, where
 * the watcher of incoming transfers records a transfer
 * (`services/incomingtransfers.ts`).
 *
 * ITS ID IS C20, the next number Part C has never used. No id is reused.
 *
 * AND NO INTERVIEW ALREADY ASKED IS TOUCHED (§5d). An interview begun under
 * v24 goes on reading v24's rows and is never asked C20. An estate whose
 * charter was written before this version stands as it stood, with no floor,
 * until it changes its charter, where the amend road asks only what is new.
 * It is NOT owed "before payments can be made" (`charterQuestionsOwed`): it
 * is not compulsory, and no payment waits on it. `questioncatalog.v24.ts`,
 * new with this version, is the record of what v24 asked.
 */
export const CATALOG_VERSION = 25;

/** The version from which the Policy Interview asks the estate's floor for arriving transfers (C20). */
export const INCOMING_FLOOR_FROM_CATALOG_VERSION = 25;

/** The version from which a question's explanation is its help, served behind "Help with this". */
export const HELP_FROM_CATALOG_VERSION = 23;

/**
 * True where a question asked under this catalog version keeps its explanation
 * behind its help. Read by the page (`services/onboarding.ts`) and by the
 * seed, so the two cannot disagree about what the store's one column of words
 * holds for a row.
 */
export function helpIsBehind(catalogVersion: number | null | undefined): boolean {
  return typeof catalogVersion === 'number' && catalogVersion >= HELP_FROM_CATALOG_VERSION;
}

/** The version from which the Policy Interview asks whether the company holds bitcoin (C9B). */
export const HOLD_BITCOIN_FROM_CATALOG_VERSION = 20;

/** The version from which the Policy Interview asks the client's Bitcoin fee scale (C9C). */
export const BITCOIN_FEE_SCALE_FROM_CATALOG_VERSION = 21;

/** The version from which the Policy Interview asks the departments chapter. */
export const DEPARTMENTS_FROM_CATALOG_VERSION = 17;

/** The version from which the Policy Interview asks who would replace each wallet's principal. */
export const SUCCESSORS_FROM_CATALOG_VERSION = 18;

/**
 * THE VERSION FROM WHICH A LOWER LIMIT CANNOT BE LEFT EMPTY (Spec AER360-CAT-16,
 * ruling one). A wallet-account interview begun under this version or later is
 * refused at O2 or P3 left empty — at the page, the read-back, the confirm and
 * the compile — and at a named person's per-payment figure left empty on PN2;
 * an interview begun under an earlier version was never asked under that law
 * and compiles exactly as before, its blank read as no limit. Read by the
 * compiler, the answer door and the read-back from here, so the four cannot
 * come to disagree about which interviews the ruling reaches.
 */
export const LOWER_LIMITS_FROM_CATALOG_VERSION = 16;

/**
 * THE LOWER LIMITS: the figures above which a payment waits for a second
 * person, by the dialect that asks them. O2 is asked of the operations and the
 * general dialect, P3 of payroll; the per-payment figure of a named person on
 * PN2 is the third, and it is a field of a list entry rather than a question
 * (`PRINCIPAL_PER_PAYMENT_FIELD`).
 */
export const LOWER_LIMIT_QUESTION_IDS: readonly string[] = Object.freeze(['O2', 'P3']);

/** The key of PN2's per-payment figure, the lower limit a named person carries. */
export const PRINCIPAL_PER_PAYMENT_FIELD = 'perPayment';

/** True where an interview begun under this catalog version is held to the lower limits. */
export function lowerLimitsApplyTo(catalogVersion: number | null | undefined): boolean {
  return typeof catalogVersion === 'number' && catalogVersion >= LOWER_LIMITS_FROM_CATALOG_VERSION;
}

/**
 * THE DAILY FIGURES, from which the week and the month are derived (Spec
 * AER360-CAT-16, ruling two): C3 for the company; O1, X2 and AG3 for a wallet
 * account. Read by the read-back, which says the three figures on one line
 * beside each of these answers, and held against the compiler's own reads by
 * its suite.
 */
export const DAILY_FIGURE_QUESTION_IDS: Readonly<Record<InterviewType, readonly string[]>> = Object.freeze({
  policy: Object.freeze(['C3']),
  wallet_account: Object.freeze(['O1', 'X2', 'AG3']),
});

/**
 * THE VERSION FROM WHICH THE COMPANY'S TWO CEILINGS ARE COMPULSORY (Spec
 * AER360-115). A Policy Interview begun under this version or later is asked C2
 * and C3, may answer neither with a zero, and does not compile without both; an
 * interview begun under an earlier version was never asked them under that law
 * and compiles exactly as before. Read by the compiler and the answer door from
 * here, so the two cannot come to disagree about which interviews it reaches.
 */
export const CEILINGS_FROM_CATALOG_VERSION = 15;

/** The two questions that hold the estate account's ceilings: per payment, and per day. */
export const CEILING_QUESTION_IDS = Object.freeze({ perPayment: 'C2', perDay: 'C3' } as const);

/** True where an interview begun under this catalog version is held to the two ceilings. */
export function ceilingsApplyTo(catalogVersion: number): boolean {
  return catalogVersion >= CEILINGS_FROM_CATALOG_VERSION;
}

/**
 * THE VERSION FROM WHICH THE SIGNING TIERS ARE THE LAW (spec 92).
 *
 * A wallet account whose interview was begun under this version or later
 * answers WO1 to WO4, and its compiler writes the tier rules and no per-payment
 * hold; an interview begun under an earlier version never saw the questions and
 * keeps its hold rules exactly as today. Read by the compiler and the read-back
 * from here, so the two cannot come to disagree about which interviews the
 * ruling reaches.
 */
export const TIERS_FROM_CATALOG_VERSION = 14;

/** The twelve agent roles — display label to compiled-template id. */
export const AGENT_ROLES: Array<{ id: string; label: string }> = [
  { id: 'observer.v1', label: 'Observer — read-only sign-in; no value movement' },
  { id: 'payer.v1', label: 'Payer — micro-payments and stable transfers' },
  { id: 'swapper.v1', label: 'Swapper — DEX swaps on approved venues' },
  { id: 'yield_holder.v1', label: 'Yield holder — supply, withdraw, claim on yield venues' },
  { id: 'earner.v1', label: 'Earner — receive and claim earned stablecoins' },
  { id: 'rail.v1', label: 'Rail — cross-chain, Aeredium-native rail required' },
  { id: 'dca.v1', label: 'DCA — scheduled dollar-cost-averaging swaps' },
  { id: 'trader.v1', label: 'Trader — active trading across DEX and perp venues' },
  { id: 'yield_optimiser.v1', label: 'Yield optimiser — multi-venue yield and rebalancing' },
  { id: 'staker.v1', label: 'Staker — liquid staking and restaking' },
  { id: 'card_spender.v1', label: 'Card spender — card authorize and settle flow' },
  { id: 'treasury.v1', label: 'Treasury — institutional batch disbursements' },
];

/* `AGENT_ROLE_LABELS` STOOD HERE UNTIL SPEC 67, COUNT 1. It existed for A12's
 * role picker and nothing else; A12 is retired, so the list of bare labels is a
 * dead artifact and follows the question out. `AGENT_ROLES` and
 * `AGENT_ROLE_CATALOGUE` stay: the Agent Corner and the Claude connector read
 * them, and an agent's role is chosen there — which is where it was always
 * actually chosen. */

/**
 * WHAT A PERSON PRIMARILY DOES IN A PAYMENT (spec 57, count 5).
 *
 * The reviewer struck "administers systems" and "oversees only" from the census:
 * they describe a standing in an IT department, not a part in a payment, and the
 * estate enforces neither. These four are the parts a payment actually has, in
 * the order a payment travels them — entered, reviewed, authorised, released.
 *
 * A person may hold several. The question asks for the one that is PRIMARILY
 * theirs, and this list is not a permission grant: what a credential may do is
 * decided by the client's own policy at AAP (§4.2), never by a word typed here.
 */
export const FINANCE_ROLES: readonly string[] = Object.freeze([
  'Enter payments',
  'Review payments',
  'Authorise payments',
  'Release payments',
]);

/**
 * THE TWELVE, AS A CATALOGUE — a name and the power beside it.
 *
 * The founder's walk of 24 August 2026 asks for the twelve roles to be readable
 * ON the Agent Corner, "so choosing a role at the ceremony is never the first
 * time a person reads them". The catalogue is therefore READ-ONLY and it is
 * SPLIT, NOT REWRITTEN.
 *
 * Every label above has carried both halves since it was written — a name, an em
 * dash, and what the role may do — so the catalogue takes them from there rather
 * than adding a second description beside each role. A second description is a
 * second thing to keep true: the week after somebody tightened `payer.v1`, the
 * picker and the catalogue would be saying different things about the same
 * policy, and a person choosing a role would have no way to know which one the
 * compiler believed.
 *
 * `splitRoleLabel` REFUSES a label with no em dash rather than guessing a name.
 * A thirteenth role added without one fails here, at module load, in every test
 * run — not on the founder's screen as a role whose power is the empty string.
 */
export function splitRoleLabel(label: string): { name: string; power: string } {
  const at = label.indexOf('—');
  if (at < 0) {
    throw new Error(
      `agent role label ${JSON.stringify(label)} carries no em dash, so it has no name and no ` +
        'power to split: the Agent Corner\'s catalogue reads the twelve from these labels and ' +
        'must not invent the half that is missing',
    );
  }
  const name = label.slice(0, at).trim();
  const power = label.slice(at + 1).trim();
  if (name === '' || power === '') {
    throw new Error(
      `agent role label ${JSON.stringify(label)} splits into an empty half; the catalogue would ` +
        'show a role with no name or a role with no power',
    );
  }
  return { name, power };
}

/** The twelve, each as id, whole label, name and power. Computed, never typed twice. */
export const AGENT_ROLE_CATALOGUE: Array<{
  id: string;
  label: string;
  name: string;
  power: string;
}> = AGENT_ROLES.map((r) => ({ id: r.id, label: r.label, ...splitRoleLabel(r.label) }));

/** The label spoken on screen resolves to the compiled template id. */
export function roleIdForLabel(label: string): string | null {
  return AGENT_ROLES.find((r) => r.label === label)?.id ?? null;
}

export type InterviewType = 'policy' | 'wallet_account';

/**
 * THE KINDS ARE THE SHARED VOCABULARY (spec 35).
 *
 * They were declared here, and the wizard declared its own copy, and the copies
 * disagreed: catalog v6 added `count` for C14N and the wizard's union never
 * learned it, so a client answering C14 with Yes was walked to a page with a
 * prompt and no control. Nothing failed, because nothing held the two lists
 * against each other.
 *
 * So the union lives in `@aeraccounts/shared` now — with the list of kinds the
 * wizard can actually render, and the drift fence that holds this catalog against
 * it — and this is the name the catalog has always called it by. `count` is still
 * deliberately its own kind, distinct from `money` (cents) and from `percent` (a
 * share), so nothing handling all three can confuse a count of five payments with
 * five cents.
 */
export type QuestionKind = InterviewQuestionKind;

export interface CatalogQuestion {
  questionId: string;
  part: string;
  kind: QuestionKind;
  prompt: string;
  options?: string[];
  /** For list kinds: the fields each entry offers, in reading order. A field
   *  may be a choice — the agent allocation's role field offers the twelve. */
  listFields?: Array<{ key: string; label: string; kind?: 'text' | 'choice'; options?: string[] }>;
  recommended?: string;
  /**
   * The words that stood BESIDE the question, up to catalog version 22. From
   * version 23 no question carries one: an explanation is the question's
   * `help`, and nothing stands beside a question but what a person needs in
   * order to answer it.
   */
  note?: string;
  /**
   * THE EXPLANATION, A FIELD OF ITS OWN (version 23, Spec AER360-SHORT-1):
   * why the thing is asked, how it works, the rule behind it, what happens
   * later. Served to the page's "Help with this" and never beside the
   * question. Paragraphs are separated by a blank line.
   */
  help?: string;
  compilesTo?: string;
  required?: boolean;
  dependsOn?: { questionId: string; oneOf: string[] };
  /** wallet_account only: which purposes ask this. Undefined = every purpose. */
  dialects?: string[];
  /**
   * THE FIGURE THIS MONEY FIELD ARRIVES WITH, ALREADY WRITTEN (spec 92). Cents,
   * as a decimal string, exactly as the answer will carry it. Only WO3 and WO4
   * carry one; every other money question is a blank field. It is served as the
   * page's prior value where no answer stands yet, so the wizard's own money
   * control shows it and Next commits it as written; the read-back speaks it as a
   * figure like any other, and the compiler refuses the two figures where they
   * are still equal. The law test pins it beside the wording.
   */
  written?: { cents: string };
}

const MONEY_NOTE =
  'A blank field — you enter the amount yourself; no amounts are suggested. ' +
  'Recorded in US dollars, the base; your display currency is shown beside it as you type. ' +
  // VERSION 13 (spec 90): A ZERO IS A WALL. The two sentences are read from
  // their one home in the shared package, where the explain door reads them
  // too, so the page and the concierge cannot say two things about one field.
  // The law test pins this version's notes word for word, so a change there is
  // a new catalog version, never a quiet edit of a shipped page.
  ZERO_IS_A_WALL;
// Spec 57, count 7: the display-currency clause was a promise the page did not
// keep — "I inserted figure but AUD equivalent was not shown as expected". The
// wizard now shows it. The note was unchanged then because the note was never the
// thing at fault; it changes at version 13 because it WAS the thing at fault —
// it spoke of a blank field and never of zero.

/**
 * THE NOTE BESIDE A LOWER LIMIT (version 16, Spec AER360-CAT-16, ruling one).
 * `MONEY_NOTE` promises "Left blank, there is no limit", which is true of an
 * upper limit and false of a lower one: the figure above which a payment waits
 * for a second person cannot be left empty. So the blank's sentence gives way
 * to the ruling's — "This field cannot be left empty." — and the zero's
 * sentence stays, both read from their one home in the shared package
 * (`LOWER_LIMIT_IS_A_WALL`), where the explain door reads them too. The field
 * still arrives blank: no figure is suggested, and none is written for the
 * founder.
 */
const LOWER_LIMIT_NOTE =
  'A blank field — you enter the amount yourself; no amounts are suggested. ' +
  'Recorded in US dollars, the base; your display currency is shown beside it as you type. ' +
  LOWER_LIMIT_IS_A_WALL;

/**
 * THE SANDBOX STATEMENT (version 16, Spec AER360-CAT-16, rulings four and
 * five), with which B1 opens — AMENDED AT VERSION 22 (Spec AER360-ONE-1b; the
 * owner, 15 and 16 November 2026). From version 16 to version 21 it said that
 * a figure above the sandbox allowance "is replaced by the allowance, US$100
 * per payment and US$100 in all". The bound on one payment is no longer a
 * figure of the code at all: it is each estate's own limit, on its row. So the
 * statement names NO FIGURE — the page beside each figure and the read-back
 * name the estate's own — and says what the ruling says: the figure answered
 * is recorded for when the estate is live, until then one transaction may not
 * exceed the estate's limit, and the estate is live when its identity is
 * verified and AEREDIUM removes that limit. The law test pins the sentence
 * word for word, so a change is a new catalog version, never a quiet edit of a
 * shipped page. The word is "sandbox", never "test network".
 */
const SANDBOX_STATEMENT =
  'Your estate is in the sandbox until it is live. Answer every figure as it will stand when your estate is ' +
  'live; the estate records your figures for then. Until your estate is live, one transaction may not exceed ' +
  'your estate’s limit, whatever figure you answer, and the page says so beside the figure, with the limit your ' +
  'estate carries. Your estate is live when its identity is verified and AEREDIUM removes that limit, and your ' +
  'figures take effect then with nothing further from you.';

/**
 * What a daily figure's `compilesTo` says of the week and the month (ruling
 * two, as amended on 30 October 2026), written once and read by the four daily
 * questions. The grey line tells the truth of the compile to whoever keeps the
 * catalog and the compiler agreeing: the two figures are derived, shown and
 * recorded, and no rule is written from them until the gateway asserts the
 * week and the month.
 */
const DERIVED_FROM_THE_DAY =
  ' And beside it, derived and never asked: a weekly figure at 7 × D and a monthly figure at 31 × D, in ' +
  'cents, recorded on the charter and said on the read-back on one line; the only way to change the ' +
  'weekly or monthly figure is to change this one. NO weekly_volume or monthly_volume rule is written from ' +
  'them: the gateway asserts the day alone today, and their enforcement waits on it asserting the week ' +
  'and the month.';

/* `COUNT_NOTE` STOOD HERE UNTIL SPEC 67, COUNT 2. It was C14N's alone — the
 * count of payments in a day — and C14N retires into the derived aggregate. The
 * `count` KIND survives in `@aeraccounts/shared` and in the wizard, because the
 * measure survives: the estate's count capacity is now the SUM of its wallet
 * accounts' counts, and the day an account dialect asks for one this note comes
 * back with it. */

/**
 * THE NETWORKS BESIDE AEREDIUM, named once (spec 57, count 8).
 *
 * C9 and X1 ask which OTHER networks an estate uses; ruling 13v puts Aeredium
 * on every allowlist whatever the answer. A whitelist entry now declares the
 * chain its address lives on, and the chains it may declare have to be the same
 * list — so the list is written once and read by all three. A network added to
 * the offer appears on the payee page in the same commit.
 *
 * These are display names and not ids. The compiler writes the registry's id
 * for each (`chainAllowlist`, through `chainIdForName`: "Arbitrum One" is
 * `arbitrum`; spec 106), and lower-cases a name the registry does not hold
 * exactly as it always did ("Bitcoin" is `bitcoin`). A chain declared on a
 * payee entry that the estate has not enabled is not refused HERE: the page
 * records what the client says the address is on, and the whitelist ceremony
 * is where an address on an unenabled network is dealt with.
 *
 * 'Arbitrum One' JOINED THE OFFER on 24 September 2026 (spec 106; a named person, 16:10:
 * "Let's move to Arbitrum."), after 'Ethereum'. Nothing else in the list
 * moved then: removing 'Bitcoin' is the questionnaire owner's ruling, not a
 * builder's. THE CATALOG VERSION STAYED 14 by the spec's own ruling — the
 * harness's book answers 14 — and `seedCatalog` never rewrites a row, so a store
 * seeded with version 14 before this change keeps the three-network offer on
 * its C9 and X1 rows, and its wizard refuses 'Arbitrum One' as a choice never
 * offered, until those two rows are updated by hand. The CHANGELOG's ship note
 * for spec 106 carries the one statement that does it; `spec106.walk.test.ts`
 * proves both the standing row and the cure.
 *
 * THE FORTY-SEVEN JOINED THE OFFER on 6 November 2026 (Spec AER360-NET-1;
 * catalog version 19). The list is no longer written by hand: it is the
 * display name of every row of the chain table the platform serves —
 * `platformChains()`, which is `payouts: true`, not dev-only, not sandbox-only
 * — in the table's order, Solana included. BITCOIN IS STRUCK by the owner's
 * ruling of 29 October 2026 (Spec NET-2) and is not in the table; Tron is
 * later ("the forty-seven now and Tron later"); AEREDIUM is the AEREDIUM test
 * network (2237), sandbox-only and fenced out here as everywhere a founder
 * names a network. A chain added to the table tomorrow appears on C9, X1 and
 * the payee page in the same commit — and in a NEW catalog version, because a
 * shipped question's options never change.
 */
const OTHER_NETWORKS: readonly string[] = Object.freeze(platformChains().map((c) => c.displayName));

/** Version 18's offer, as a literal, for the law test and the amend road's suite: what changed, and from what. */
export const OTHER_NETWORKS_V18: readonly string[] = Object.freeze(['Ethereum', 'Arbitrum One', 'Solana', 'Bitcoin']);
/* `WHITELIST_CHAINS` STOOD BESIDE IT UNTIL SPEC 67, COUNT 2. It was C6's chain
 * dropdown — the estate-wide approved list — and C6 retires: lists live on the
 * accounts that pay. The list is still written once and read by both questions
 * that survive it, C9 and X1. */

/** The percent fields of v6 are blank too, and a share is never a choice. */
const PERCENT_NOTE =
  'A blank percentage field — you enter the share yourself; no share is suggested.';

/**
 * A9's YES ANSWERS — every standing that puts somebody at a level beneath the
 * root (spec 60, count 1).
 *
 * Written once and read by every question gated on A9 — B4 and E0, since spec 67
 * retired A10 and E1 — for the reason spec 57 wrote OTHER_NETWORKS once: two
 * `dependsOn` arrays holding hand-copied option strings are two places for one of
 * them to be spelled differently, and a `dependsOn` that misses an option does
 * not fail loudly. It silently skips a page the client should have been asked.
 */
const LEVELS_BENEATH: readonly string[] = Object.freeze([
  'Yes — our custody clients',
  'Yes — partial custodians who hold alongside us',
  'Yes — divisions of this company with their own limits',
  'Yes — more than one of these',
]);

/* ═══════════════════════════════════════════════════════════════════════════
 * VERSION 14'S OWN WORDS (spec 92), each written once and read by everything
 * that judges the answer: the compiler, the read-back, the cross-checks' mirror
 * test and the payee door. An option matched on a prefix is one careless edit to
 * a sentence away from silently reversing a client's answer, so every reader
 * imports the string and none of them retypes it.
 * ═══════════════════════════════════════════════════════════════════════════ */

/** C11A — who approves a new payee. The three answers, as the page offers them. */
export const PAYEE_APPROVAL_OPTIONS = Object.freeze({
  /** The people who release payments (C11), at the payment count (C10). */
  paymentApprovers:
    'The people who approve payments (the people you named just above), at the number you set for a payment',
  /** The census (A8, else C11) at the change count (C12, or C12D) — how every estate has worked. */
  changeApprovers: 'The people who may change these rules, at the number you set for a change',
  /** One officer's authority: the CFO or the CFO's delegate, named at C11C, at a count of one. */
  cfo: 'The company’s CFO, or the person the CFO has delegated',
});

/** C19 — may a payee address be a venue's contract. Yes is the founder's default. */
export const VENUE_CONTRACT_OPTIONS = Object.freeze({
  yes: 'Yes',
  no: 'No — only wallets held by people or companies',
});

/** WO1 — who holds this wallet. A person named here, or nobody at all. */
export const HOLDER_OPTIONS = Object.freeze({
  person: 'One person, named here',
  noOne: 'No one: this wallet is held by no person’s device and is visible and operated from AER 360 only',
});

/** WO2 — the third party's title: a title in place of a standing (the founder, 20 September 2026). */
export const THIRD_PARTY_TITLES: readonly string[] = Object.freeze(['CEO', 'CFO', 'COO']);

/**
 * THE FIGURE WO3 AND WO4 ARRIVE WITH: one dollar, in cents, as the answer carries
 * it. "We do not write a number for them; the default should be one dollar."
 */
export const WRITTEN_ONE_DOLLAR = Object.freeze({ cents: '100' });

/**
 * The note beside the two written fields. Not `MONEY_NOTE`, deliberately: that
 * note opens "A blank field" and promises "left blank, there is no limit", and
 * neither is true of a field that arrives written and cannot be left blank. What
 * is carried across is the rest of the discipline — the base currency, the lens
 * beside the field, and what a written zero does, read from the one home the
 * whole estate reads it from.
 */
const TIER_NOTE =
  'This field starts at one dollar. Write the real figure. ' +
  'Recorded in US dollars, the base; your display currency is shown beside it as you type. ' +
  ZERO_IS_NOT_BLANK;

/**
 * The note beside the company's two ceilings (version 15, Spec AER360-115) —
 * "onboarding that explains why zero is not allowed", in a named person's list for the
 * spec. Not `MONEY_NOTE`, deliberately: that note promises "left blank, there is
 * no limit" and says a zero is a wall nothing passes, and neither is an answer
 * here — the field is compulsory, and a zero is refused at the page. What is
 * carried across is the blank field's own discipline, then the spec's sentence
 * (`CHARTER_CEILINGS_REQUIRED`, said word for word by the refusals too) and the
 * road instead of a zero, both read from their one home in the shared package.
 */
const CEILING_NOTE =
  'A blank field — you enter the amount yourself; no amounts are suggested. ' +
  'Recorded in US dollars, the base; your display currency is shown beside it as you type. ' +
  `${CHARTER_CEILINGS_REQUIRED} ${NOTHING_ALONE_IS_APPROVAL_NOT_ZERO}`;

/* ------------------------------------------------------------------------- */
/* The Policy Interview — the general charter, once per estate.              */
/* ------------------------------------------------------------------------- */

/**
 * LAY VERSION 23'S WORDS OVER THE ROWS (Spec AER360-SHORT-1). Each row keeps
 * everything but its words: its id, part, kind, answers, conditions and what
 * it compiles to. Its prompt becomes the question's own sentence; the note
 * that stood beside it is gone from it; and its help is the explanation, its
 * paragraphs joined by a blank line. A row with no entry of words is a fault
 * found here, at module load, in every test run, and never on a founder's page.
 */
function withWords(
  interview: string,
  rows: readonly CatalogQuestion[],
  words: Readonly<Record<string, QuestionWords>>,
): CatalogQuestion[] {
  const asked = new Set(rows.map((row) => row.questionId));
  for (const id of Object.keys(words)) {
    if (!asked.has(id)) throw new Error(`${interview}: words are written for ${id}, which is not asked`);
  }
  return rows.map((row) => {
    const said = words[row.questionId];
    if (!said) {
      throw new Error(
        `${interview}: question ${row.questionId} has no words in questioncatalog.words.ts; from catalog ` +
          'version 23 on, every question’s own sentence and its help are written there',
      );
    }
    const { note: _besideTheQuestionUntilVersion22, ...shape } = row;
    void _besideTheQuestionUntilVersion22;
    return {
      ...shape,
      prompt: said.ask,
      ...(said.help && said.help.length > 0 ? { help: said.help.join('\n\n') } : {}),
    };
  });
}

const POLICY_ROWS: CatalogQuestion[] = [
  // --- Part A — the census ------------------------------------------------
  {
    questionId: 'A1', part: 'Part A — The census', kind: 'text', required: true,
    prompt: 'What is the company’s legal name?',
    compilesTo: 'the estate’s name on its AAP account, on its policy entry and on every compiled record; and the KYB subject the transit gate verifies (services/kyc/subjects.ts).',
  },
  {
    questionId: 'A4', part: 'Part A — The census', kind: 'text', required: true,
    prompt: 'What country is the company in?',
    compilesTo: 'the estate’s country: the jurisdiction a KYB check runs under (services/kyc/jurisdiction.ts) and the country the sanctions screen judges (services/sanctions.ts). It also decides which display currency A5 recommends. No policy rule. (Spec 67, count 4: it used to claim a recommended TIMEZONE as well — that was C7/C8’s, and C7/C8 are retired.)',
  },
  {
    // SPEC 57, COUNT 4 — A DROPDOWN, NOT A LINE OF PROSE. The reviewer typed
    // "XXXXX" into the free-text field and the interview moved on. A display
    // currency this platform cannot price is a lens that shows nothing, so the
    // question now offers the currencies this deployment actually serves —
    // read from the `supported_currencies` registry, minus any whose
    // jurisdiction the platform's sanctions configuration names.
    questionId: 'A5', part: 'Part A — The census', kind: 'currency', required: true,
    prompt: 'What currency do you want your numbers displayed in?',
    note: 'Display only. The base is US dollars for every company, enforced and never asked — every figure is recorded in USD and live-translated into your display currency as a lens.',
    recommended: 'the currency of your country — Australia is offered AUD, Japan is offered JPY; changeable at will later',
    compilesTo: 'the workspace display lens. No policy rule: policy amounts evaluate in USD.',
  },

  // --- Part A, version 17 — YOUR DEPARTMENTS (Spec AER360-DEPT-1) ----------
  //
  // The owner's ruling of 2 November 2026: departments "are part of the
  // policy, born where the policy is born, in the Policy Interview, in an early
  // chapter before the people are named", three questions "in the owner's
  // words and in this order". Facts, never a preference about rules: nothing
  // here asks how a department should sign, and no rule is compiled from any
  // of it. DP3's options and A8D's choice are the list DP2 answered, dressed
  // onto the page on its way out (`services/departmentchapter.ts`), the way
  // A5's currencies are: a shipped version cannot bake in a client's own list.
  {
    questionId: 'DP1', part: DEPARTMENTS_PART, kind: 'count', required: true,
    prompt: 'How many departments does your company have?',
    compilesTo: 'the length of the department list (DP2), which must match it. No policy rule: a department is a container of people, not of money.',
  },
  {
    questionId: 'DP2', part: DEPARTMENTS_PART, kind: 'list', required: true,
    prompt: 'Can you please list them?',
    listFields: [{ key: 'name', label: 'Department' }],
    compilesTo: 'the estate’s departments, the whole list kept, each name one to sixty characters and unique ignoring case; created on the estate when this charter is written (services/departments.ts). No policy rule.',
  },
  {
    questionId: 'DP3', part: DEPARTMENTS_PART, kind: 'multi_choice', required: true,
    prompt: 'Can you point to those that will be onboarded on AER 360 that have to do with the moving of funds and approving clients’ fund movement or companies’ fund movement?',
    compilesTo: 'which departments move funds, listed first; at least one. The options are DP2’s list. No policy rule: no evaluation reads a department.',
  },

  // --- Part A, version 18 — IF SOMETHING HAPPENS TO A PRINCIPAL ------------
  // (Spec AER360-PRINCIPAL-1). The owner's words, one question, one row per
  // wallet of the estate. The rows, the people and the principal already on
  // record are dressed onto the page on its way out from the application
  // database (`routes/onboarding.ts`, the way A5's currencies are): a shipped
  // version cannot bake in a client's own wallets. Not compulsory as a kind,
  // because an estate with no wallet yet answers it with an empty list; where
  // wallets exist the page refuses a row left out. Facts, never a preference
  // about rules.
  {
    questionId: SUCCESSOR_QUESTION_ID, part: SUCCESSORS_PART, kind: 'list', required: false,
    prompt: SUCCESSOR_QUESTION_PROMPT,
    note: 'One row per wallet. The principal of each wallet was named when the wallet was created; where none was recorded, name one here. If you do not know yet who would replace a principal, choose “not yet decided” — you can name a successor later by changing the charter.',
    listFields: [
      { key: 'wallet', label: 'Wallet' },
      { key: 'principal', label: 'Principal', kind: 'choice', options: [] },
      { key: 'successor', label: 'Successor', kind: 'choice', options: [] },
    ],
    compilesTo: 'each wallet’s successor on the wallet’s own record, and the principal of a wallet born before the principal was recorded, written when this charter is written (services/walletprincipals.ts). No policy rule: no evaluation reads a principal or a successor; a principal is replaced only by a charter change confirmed by the quorum.',
  },
  {
    // SPEC 57, COUNT 5 — THE ROLES ARE A DROPDOWN, AND THEY ARE PAYMENT ROLES.
    // "Administers systems" and "oversees only" described a person's standing in
    // an IT department, not their part in a payment, and free text let three
    // people describe the same job three ways. The four here are the payment
    // roles the estate actually enforces. The question asks what a person
    // PRIMARILY does because many people do several, and a roster that made
    // somebody choose one of several true answers without saying so would be
    // recording a fact nobody meant.
    questionId: 'A8', part: 'Part A — The census', kind: 'list', required: true,
    prompt: 'Name them. For each person: full name, work email, and what they PRIMARILY do — many people do several of these, so choose the one that is mostly theirs.',
    listFields: [
      { key: 'name', label: 'Full name' },
      { key: 'email', label: 'Work email' },
      { key: 'role', label: 'What they primarily do', kind: 'choice', options: [...FINANCE_ROLES] },
    ],
    compilesTo: 'the estate’s census (`changeApprovers`): the people the write may draw the change-governance rosters from, and where a KYB check finds the founding person’s work email. It invites nobody — spec 67, count 4: no write step in this application sends an invitation, and this line used to say it did.',
  },
  {
    // VERSION 17 (Spec AER360-DEPT-1) — THE PEOPLE FIELD. "The people chapter
    // then asks, for each person, which department he is in, exactly one, from
    // the list." Its own question rather than a fourth field of A8, so that an
    // estate amending a charter written before version 17 is asked this and the
    // chapter, and its census is carried (Spec AER360-116: a founder is asked
    // what is new and nothing else). The entries arrive pre-filled with A8's
    // people; the department is a choice among D2's list, dressed onto the page.
    questionId: 'A8D', part: 'Part A — The census', kind: 'list', required: true,
    prompt: 'Which department is this person in?',
    listFields: [
      { key: 'name', label: 'Full name' },
      { key: 'email', label: 'Work email' },
      { key: 'department', label: 'Department', kind: 'choice', options: [] },
    ],
    compilesTo: 'each person’s one department, on the person’s seat when this charter is written (services/departments.ts). A person may be placed in a department that does not move funds. No policy rule: no evaluation reads a department.',
  },
  {
    /* SPEC 60, COUNT 1 — THE CENSUS QUESTION THE WHOLE READING TURNED ON.
     *
     * Version 8 asked whether "companies you OWN (subsidiaries)" would operate
     * at differing levels, and offered "Yes — companies we own" as an answer. A
     * client reading it was told that the thing a level below the root holds is
     * OWNERSHIP. The founder's ruling of 29 August 2026 says the opposite: a
     * level is a STANDING within one company — custody clients, partial
     * custodians, divisions — one bill, one charter, one company.
     *
     * THE OPTIONS MOVE WITH THE PROMPT, and that is why this was a new catalog
     * version rather than an edit. An answer of "Yes — companies we own" is
     * filed under v8 and replays against v8's row; a v9 interview is offered the
     * standings, and B4 and Part E depend on those words still (A10 did too,
     * until spec 67 retired it).
     */
    questionId: 'A9', part: 'Part A — The census', kind: 'single_choice', required: true,
    prompt: 'Will anyone stand at a level beneath you on the AER 360 system — your custody clients, partial custodians who hold alongside you, or divisions of this company that carry their own limits? Every level here is a STANDING inside this one company: one bill, one charter, one company.',
    options: [
      'No — this company stands alone',
      'Yes — our custody clients',
      'Yes — partial custodians who hold alongside us',
      'Yes — divisions of this company with their own limits',
      'Yes — more than one of these',
    ],
    note: 'A separate company is not a level. It is designated a subsidiary, it walks its own onboarding from the beginning, and it is billed as its own client — that road is in the estate, not on this page.',
    compilesTo: 'gates the visibility grant (B4) and the tighten-only statement (E0). It builds no tree: a level beneath this estate is opened by the sub-estate designation ceremony (services/subestates.ts), never by an answer here — spec 67, count 4, and A10, which named the entities, is retired.',
  },
  {
    questionId: 'A11', part: 'Part A — The census', kind: 'single_choice', required: true,
    prompt: 'Does the company use AI agents or automated systems anywhere near payments — paying, trading, purchasing, moving digital assets?',
    options: ['No', 'Yes'],
    compilesTo: 'gates Part D — which is now the agents’ pace question (D4) and the statement above it. A “No” still shows Part D pre-answered for one-breath confirmation.',
  },

  // --- Part B — standing (stated, never asked) -----------------------------
  {
    questionId: 'B1', part: 'Part B — Standing', kind: 'statement',
    // VERSION 15 (Spec AER360-115) — B1 names the two ceilings Part C now asks.
    // Version 14's sentence said that what the company can move is set on the
    // wallet accounts that pay, which stopped being the whole truth the moment
    // the company's own ceilings were asked again; the capacity half is
    // unchanged, because the capacity is still added up and never asked.
    // VERSION 16 (Spec AER360-CAT-16) — B1 OPENS WITH THE SANDBOX STATEMENT
    // (rulings four and five): the figures are answered as they will stand in
    // production and recorded so, the sandbox replaces a figure above its
    // allowance until the estate goes live, and the founder does nothing at the
    // move. Version 15's sentences follow it, byte for byte.
    prompt: `${SANDBOX_STATEMENT} You are founding this estate. You are level 1. Your answers here set who decides — who approves, who may change the rules, who sees what, and the networks this company uses — and the two ceilings no payment of this company may pass: the most one payment may be, and the most a day’s payments may total. What each wallet account can move is set on that account, and your estate’s capacity is their total, added up and never asked. A level is a STANDING within this one company — your custody clients, your partial custodians, your divisions. Level 1 controls all levels; each level controls only the levels beneath it; no level controls above itself.`,
    compilesTo: 'nothing by itself — standing selects what later screens may offer and enforce. The sandbox statement is the realm’s law said before the figures (services/sandboxlaw.ts): a figure above the allowance is recorded as the production figure, the signing entries carry the allowance until the transit writes the charter’s figures to them, and the review holds every sandbox payment to it.',
  },
  {
    questionId: 'B2', part: 'Part B — Standing', kind: 'statement',
    prompt: 'What stands beside you cannot see you, and you cannot see it. Each standing lives in its own branch of the tree: visible in full to the levels above, invisible to others.',
    compilesTo: 'the silo — structural in the hierarchy, stated out loud here.',
  },

  // --- Part B, version 7 — THE VISIBILITY CHARTER (law 1) -------------------
  //
  // DRAFT WORDING. The founder settles it at PR review; the builder invents no
  // option and no default. What is NOT draft is the SHAPE, which the law fixes:
  // level 1's own sight is a statement because it is law, and everything below
  // it is a question because it is the client's authored choice.
  {
    questionId: 'B3', part: 'Part B — Standing', kind: 'statement',
    prompt: 'You see every level of this estate, always — that is what being level 1 is, and nothing on the next page can change it. Below you, sight is GRANTED and never assumed: a level sees only its own level unless you say otherwise. Nothing sees above itself, and nothing sees beside itself, ever — that is not yours to grant or ours to offer.',
    compilesTo: 'nothing by itself — the statement declares the law the next page authors within.',
  },
  {
    // A9 is what says a level beneath you exists at all, so this page is gated
    // on it exactly as Part E is: an estate that is just one
    // company has no relationship to grant, and ruling 13u says a gate answered
    // "No" compiles to nothing and skips. It still compiles to the fail-closed
    // grant, which is the honest record of an estate with nothing to grant.
    questionId: 'B4', part: 'Part B — Standing', kind: 'multi_choice',
    dependsOn: { questionId: 'A9', oneOf: [...LEVELS_BENEATH] },
    prompt: 'AER 360 carries four levels in all: you at level 1, and three beneath you — the deepest being the agents and their wallets. Which levels beneath you may see the level beneath THEM? Tick each grant you are making. You are not on this list: you see everything already. Anything you leave unticked stays unseen — a level that is not granted sight of the level below it cannot see it, cannot list it, and is not told it is there.',
    options: [
      'Level 2 may see level 3',
      'Level 3 may see level 4 — the agents and their wallets',
    ],
    note: 'Leaving every box unticked is a real answer, and it is the safest one: each level below you sees only its own level. You can grant sight later through your own change ceremony; a grant beneath you can always be tightened and never widened past what you set here.',
    compilesTo: 'the visibility grant record on the workspace: one entry per ticked relationship, levels relative to your own root. Every AER 360 list, report, dashboard and export is scoped to it, and a level asking beyond its grant is answered exactly as it would be for something that does not exist.',
  },

  // --- Part C — the company's rules -----------------------------------------
  {
    questionId: 'C9S', part: 'Part C — The company’s rules', kind: 'statement',
    prompt: 'The Aeredium network is enabled by default. It is the native network for the wallets and for the entire ecosystem of AER 360, and it cannot be switched off — every client operates on Aeredium; opting out of it is opting out of being a client.',
    compilesTo: 'the compiler ALWAYS writes aeredium into the chain allowlist; no answer can remove it.',
  },
  {
    questionId: 'C9', part: 'Part C — The company’s rules', kind: 'multi_choice',
    prompt: 'Which OTHER networks may this company use, in addition to Aeredium? Choosing none is allowed, and means Aeredium only.',
    options: [...OTHER_NETWORKS],
    recommended: 'only the networks the company actually uses today',
    compilesTo: 'chain not-in-list [aeredium + choices] → deny.',
  },
  // --- version 20 — BITCOIN, HELD AS A STORE OF VALUE (Spec AER360-BTC-1) ---
  //
  // Beside C9 and not inside it. C9 names the networks a company PAYS on, and
  // the engine's chain rule is drawn up from it; bitcoin is not one of them and
  // never joins that list ("certainly not as a supported network"). This asks
  // the one thing the founder ruled a client may decide: whether the company
  // HOLDS bitcoin. The prompt, the note and the two options are read from
  // their one home in the shared package, where the compiler, the read-back
  // and the law test read them too. No answer is recommended: it is the
  // client's decision, and nothing is suggested.
  {
    questionId: BITCOIN_QUESTION_ID, part: 'Part C — The company’s rules', kind: 'single_choice', required: true,
    prompt: HOLD_BITCOIN_PROMPT,
    options: [HOLD_BITCOIN_OPTIONS.yes, HOLD_BITCOIN_OPTIONS.no],
    note: HOLD_BITCOIN_NOTE,
    // (BTC-2) What Yes compiles to moved with Spec AER360-BTC-2. Version 20's
    // line said `bitcoin-testnet` for a sandbox estate, a main network row
    // closed until the estate could sign a spend, nothing sent to the
    // platform, and no payment door taking a Bitcoin row.
    compilesTo:
      'on Yes, bitcoin is written onto the charter as a HELD network (heldNetworks: bitcoin, for every estate whatever ' +
      'its realm), and the charter records that the company may send it (bitcoinPayment: the chain bitcoin, the ' +
      'company’s own per-payment ceiling, and the fee scale of the next question). Each wallet shows its key’s own ' +
      'address on the Bitcoin network, read through two sources. At the write, the estate’s own signing entry at the ' +
      'access platform names bitcoin among its chains, by a deliberate word, and names the estate’s whitelist of payees ' +
      'as its destination allowlist, under the account’s own key; that, with the per-payment limit the ceilings step ' +
      'writes, is what puts the estate’s Bitcoin payments on the signing gate’s paying road. On No, and unanswered, ' +
      'nothing is written, the estate holds no bitcoin, and its entry is not touched. No rule joins the charter’s rule ' +
      'list and nothing joins the chain allowlist C9 compiles.',
  },
  // --- version 21 — THE CLIENT'S BITCOIN FEE SCALE (Spec AER360-BTC-2) ------
  //
  // Straight after C9B, and asked only where it answered Yes. The fee is the
  // client's to bound ("not for anybody else"), as a percentage of the amount
  // a payment sends, by bands of the payment's size. NOT COMPULSORY, AND
  // NOTHING ARRIVES WRITTEN: the owner's recommended scale is shown as the
  // recommended answer and becomes the client's only when the client takes
  // it; left with none, nothing is written and no Bitcoin payment moves, and
  // the page and the read-back say so. The prompt and the note are read from
  // their one home in the shared package, where the page and the law test
  // read them too.
  {
    questionId: BITCOIN_FEE_SCALE_QUESTION_ID, part: 'Part C — The company’s rules', kind: 'fee_scale',
    dependsOn: { questionId: BITCOIN_QUESTION_ID, oneOf: [HOLD_BITCOIN_OPTIONS.yes] },
    prompt: BITCOIN_FEE_SCALE_PROMPT,
    note: BITCOIN_FEE_SCALE_NOTE,
    recommended: RECOMMENDED_BITCOIN_FEE_SCALE_SAID,
    compilesTo:
      'the charter records the scale (bitcoinPayment.feeScale), and the write puts it on the estate’s own signing entry at ' +
      'the access platform in the field bitcoin_fee_scale — each band its max_fee_bps, hundredths of a percent, and every ' +
      'band but the last its below_usd, whole US dollars — under the account’s own key and under no other. A scale that is ' +
      'given replaces the one that stood, whole. The signing gate holds a Bitcoin payment’s fee to it: the fee passes where ' +
      'fee × 10000 is no greater than the amount sent × the band’s max_fee_bps, the band chosen by the gate’s own valuation ' +
      'of the amount. This estate judges nothing by it and holds no fee figure of its own. Left with no scale, nothing is ' +
      'written, and the gate refuses every Bitcoin payment of the estate until one is set.',
  },
  /* --- version 15 — the company's two ceilings, asked again (Spec AER360-115) --
   *
   * After the networks and before the approvers: the ceilings bound every
   * payment on every network C9 names, so the networks are asked first, and the
   * approval questions their note points to ("say so with the approvers in the
   * questions that follow") come after them, as B1 now lists them — who decides,
   * the networks, then the two ceilings. COMPULSORY: an empty field is refused at the
   * page and the charter does not compile without both. ABOVE ZERO: a zero is
   * refused at the page in `CHARTER_CEILINGS_REQUIRED`'s words, because the
   * platform reads a zero as a wall on every payment of the account, and the
   * road for "nothing leaves on one person's word" is the approvers below.
   * BLANK FIELDS STILL: no figure arrives written and none is suggested — the
   * spec's "the figures are the client's own answers, never a default of ours".
   *
   * WHAT THEY BECOME (`services/charterceilings.ts`): at the write, the
   * per-payment and daily limits of every signing entry this estate drew up on
   * its own account — `aer-accounts` and each "(author)" entry — in WHOLE US
   * DOLLARS, rounded UP from the cents so a ceiling is never made smaller than
   * the one answered: each such limit that stands at zero takes the figure, and
   * a limit that already stands is kept, because changing it is a change of the
   * company's rules that C12's quorum governs ("limits raised"). The read-back
   * says which figure is written, and, answered again, that a standing one is kept.
   */
  {
    questionId: 'C2', part: 'Part C — The company’s rules', kind: 'money', required: true,
    prompt: 'Is there an amount so large that no one in this company should ever make a payment of it — no approval, no exception?',
    note: CEILING_NOTE,
    compilesTo:
      'the per-payment limit — max_amount_per_tx_usd, whole US dollars, rounded up from the cents — of every ' +
      'signing entry the estate drew up on its own account (aer-accounts, and each “(author)” entry), written ' +
      'at the write before any other step where that limit stands at zero, and a limit that already stands kept ' +
      '(a change of it is C12’s to agree) (services/charterceilings.ts); and transaction_amount greater-than Y ' +
      '→ deny, placed FIRST in the charter’s rule list. Unanswered or zero, the charter does not compile ' +
      '(CHARTER_INCOMPLETE, walked back here).',
  },
  {
    questionId: 'C3', part: 'Part C — The company’s rules', kind: 'money', required: true,
    prompt: 'How much is the maximum total of payments that can be made daily?',
    note: CEILING_NOTE,
    compilesTo:
      'the daily limit — max_amount_per_day_usd, whole US dollars, rounded up — of the same entries, written at ' +
      'the same step on the same terms: the platform refuses a payment that takes the day’s total above it. The charter’s rule ' +
      'list also records daily_volume has-exceeded D → hold_for_manual_approval, as every version that asked C3 ' +
      'has; no step writes the Policy Interview’s rule list to the platform. Unanswered or zero, the charter does ' +
      'not compile (CHARTER_INCOMPLETE, walked back here).' +
      DERIVED_FROM_THE_DAY,
  },
  {
    questionId: 'C10', part: 'Part C — The company’s rules', kind: 'single_choice', required: true,
    prompt: 'When a payment is held for approval, how many people must approve online to release it?',
    options: ['1', '2', '3', '4', '5'],
    recommended: '2, when the finance roster honestly supports it',
    compilesTo: 'a Multisig, purpose transaction, min_signatures = the answer; require-actions reference it.',
  },
  {
    questionId: 'C11', part: 'Part C — The company’s rules', kind: 'roster_multi', required: true,
    prompt: 'Name them — choose from the people you told us about.',
    compilesTo: 'the multisig’s signers. And one approver seat at the write (spec 81): when a person named here is the confirming key holder — their address is the one the estate was opened under, or one their credential redeemed an invitation at — the write records that credential as an approver on the estate’s policy entry, the same seat the People room’s one press records.',
  },
  /* --- version 14 — who approves a new payee (spec 92) ---------------------
   *
   * THE ROSTER THE PAYEE CEREMONY RUNS ON has been the change roster since
   * change governance existed: a new payee is a change to the rules, approved by
   * the census at the change count. The founder's ruling of 20 September 2026
   * makes it the client's choice, in three answers, each naming the people and
   * the count it compiles to. The COUNT the first answer borrows is C10's — the
   * one question of this interview that carries a payment count — so no count
   * question of C11A's own is asked; the spec's C11B exists only where the
   * interview carried none.
   *
   * THE THIRD ANSWER OPENS C11C, in ruling 13u's pattern: a gate answered any
   * other way skips its child, and the child's roster is one person at a count
   * of one, which no belt can trip on.
   *
   * UNANSWERED — every interview begun before this version — compiles to the
   * second answer, so no existing charter changes meaning.
   */
  {
    questionId: 'C11A', part: 'Part C — The company’s rules', kind: 'single_choice', required: true,
    prompt: 'When a new payee address is added, who must approve it before it can be paid?',
    options: [
      PAYEE_APPROVAL_OPTIONS.paymentApprovers,
      PAYEE_APPROVAL_OPTIONS.changeApprovers,
      PAYEE_APPROVAL_OPTIONS.cfo,
    ],
    note:
      'Today the second is how every estate has worked: a new payee is a change to the rules. ' +
      'Choose the first if the people who release payments should also admit payees; choose the ' +
      'third if one officer’s authority admits them.',
    compilesTo:
      'the whitelist_mutation roster the write draws up, and its threshold: C11’s people at C10’s count; ' +
      'the census at C12 (or C12D), exactly as governanceSignersFor writes it today; or C11C’s one person at ' +
      'a count of one. Unanswered, the second. Spec 89’s belt runs on whichever roster results. It ends ' +
      'at the platform’s ceremony; the engine is untouched.',
  },
  {
    questionId: 'C11C', part: 'Part C — The company’s rules', kind: 'list', required: true,
    dependsOn: { questionId: 'C11A', oneOf: [PAYEE_APPROVAL_OPTIONS.cfo] },
    prompt: 'Name the CFO, or the person the CFO has delegated: full name and work email.',
    listFields: [{ key: 'name', label: 'Full name' }, { key: 'email', label: 'Work email' }],
    note:
      'One person. Someone you already named in the census, or someone new — a roster needs a ' +
      'person who holds a credential of their own.',
    compilesTo:
      'the whitelist_mutation roster of that one person at a count of one. Read-back: “A new payee is ' +
      'approved by <name>, the CFO’s authority.”',
  },

  // --- v6 §2.5 — the separation of duties (requester_counts_as_signer) ------
  {
    questionId: 'C15', part: 'Part C — The company’s rules', kind: 'single_choice', required: true,
    prompt: 'May the person who prepares a payment also count among those who release it?',
    options: ['No', 'Yes'],
    compilesTo:
      'the account’s multisig record: requester_counts_as_signer = (answer is Yes); ' +
      'and on every compiled require_signatures / require_multisig rule, the exclude_requester action param when No.',
  },

  /* --- version 14 — may a venue's contract be a payee (spec 92) --------------
   *
   * The founder's ruling of 20 September 2026: unless the questionnaire
   * stipulates otherwise, a payee address that is a venue's contract is
   * ACCEPTED. This is the stipulation. On No, one rule for the engine —
   * `destination_venue is_not "" → deny`, engine spec E13's condition, which is
   * the venue id when the destination is a known venue contract on its chain and
   * empty otherwise — and one refusal at the payee door, the moment such an
   * address is entered. The venue table is the engine's, copied into
   * `@aeraccounts/shared` (`venues.ts`) and held to the engine's by a drift test;
   * it is CLOSED, so the sentence says "a known trading venue's contract" and
   * never "any contract". Its id is C19 and not the C16 the spec drafts: see the
   * version 14 header.
   */
  {
    questionId: 'C19', part: 'Part C — The company’s rules', kind: 'single_choice', required: true,
    prompt:
      'May a payee address be the contract of a trading venue or exchange, such as a swap router, ' +
      'rather than a person’s or a company’s wallet?',
    options: [VENUE_CONTRACT_OPTIONS.yes, VENUE_CONTRACT_OPTIONS.no],
    note:
      'A venue contract is a program, not a person. Paying one is how a trade or a deposit is made; ' +
      'if this estate never does that, say No and the estate will refuse such an address when it is entered.',
    compilesTo:
      'on No, the rule destination_venue is_not "" → deny in the charter’s policy, and the payee door’s ' +
      'refusal PAYEE_IS_VENUE_CONTRACT for an address in the engine’s venue table. On Yes, and unanswered, ' +
      'no rule, and the door accepts as today.',
  },

  /* --- v6 §2.7 — RETIRED BY VERSION 12: how long a held payment may wait ----
   *
   * C16 and C16C stood here from version 6 to version 11. They asked a client to
   * name the length of time after which a held payment would be refused
   * automatically, and compiled it to `second_approver_window_secs` on the policy
   * entry the write drew up.
   *
   * The founder's decision five of 30 August 2026 ended the thing they asked
   * about: a held payment waits until an approver answers, only the answer ends
   * the hold, and the person who submitted it may cancel it. Nothing expires, on
   * any layer, so the question promised an automatic refusal that does not exist.
   *
   * The ids are retired for ever and neither is ever reused. Answers already filed
   * under them stay on the record, are still read back, and are read back beside a
   * line saying the length they name is not enforced.
   */

  // --- v6 §2.8 — who is told, the moment something is refused --------------
  {
    questionId: 'C18', part: 'Part C — The company’s rules', kind: 'list', required: true,
    prompt: 'Who should be told, immediately, when something is refused, paused, or halted? Name the security contact — a person, with a work email.',
    listFields: [{ key: 'name', label: 'Full name' }, { key: 'email', label: 'Work email' }],
    note: 'One person. It may be someone you already named in the census, or someone new.',
    // SPEC 68, COUNT 3 — REWRITTEN TO DESCRIBE EXACTLY WHAT NOW EXISTS.
    //
    // It used to read: "the notify_security_contact action, and the AAP
    // account's security contact record." Neither half was true. This compiler
    // emits no `notify_security_contact` rule — the engine's own vocabulary
    // requires a `contact_id` for that action and this platform holds no contact
    // register to mint one from (`enginevocabulary.ts`) — and no write reaches
    // an AAP security-contact record. The answer compiled to
    // `charter.securityContact` and was read by nothing.
    //
    // What exists now is a road in THIS service, and this line says so and says
    // no more. `compilesTo` is read by whoever keeps the catalog and the
    // compiler honest with each other, and a line describing a rule that is not
    // emitted is the exact defect the fidelity audit found.
    compilesTo:
      'charter.securityContact, and the notification road behind it: this service emails the ' +
      'named contact when the client’s own policy denies a payment, holds one for a second ' +
      'approver, or stops one under a rule that halts the account — one message per payment run ' +
      'and per kind, every send audited. No engine action is emitted: notify_security_contact ' +
      'requires a contact_id this platform has no register to mint.',
  },

  {
    questionId: 'C12', part: 'Part C — The company’s rules', kind: 'single_choice', required: true,
    prompt: 'If these rules themselves ever need to change — limits raised, a person removed, the list edited — how many of these people must agree to the change?',
    options: ['1', '2', '3', '4', '5'],
    recommended: 'at least 2; for level 1, the strictest the roster supports',
    compilesTo: 'MutationGovernancePolicy over the mutation operations at the chosen quorum. The ancestor chain always retains control — by doctrine, not invitation.',
  },

  // --- v6 §2.6 — per-purpose change quorums, extending C12 -------------------
  {
    questionId: 'C12A', part: 'Part C — The company’s rules', kind: 'single_choice', required: true,
    prompt: 'Should some kinds of change need more agreement than others?',
    options: ['No', 'Yes'],
    // Ruling 13u (spec 34, count 2).
    note: 'Answering “No” keeps the single quorum you just set, and the next three questions are skipped.',
    compilesTo: '“No” keeps C12’s single quorum as today. “Yes” opens C12B, C12C and C12D.',
  },
  {
    questionId: 'C12B', part: 'Part C — The company’s rules', kind: 'single_choice',
    dependsOn: { questionId: 'C12A', oneOf: ['Yes'] },
    prompt: 'How many must agree to change the payment rules?',
    options: ['1', '2', '3', '4', '5'],
    compilesTo: 'a mutation-governance policy scoped [policy_create, policy_update, policy_delete] at this count.',
  },
  {
    questionId: 'C12C', part: 'Part C — The company’s rules', kind: 'single_choice',
    dependsOn: { questionId: 'C12A', oneOf: ['Yes'] },
    prompt: 'How many must agree to change who the approvers are?',
    options: ['1', '2', '3', '4', '5'],
    compilesTo: 'a mutation-governance policy scoped [multisig_create, multisig_update, multisig_delete] at this count.',
  },
  {
    questionId: 'C12D', part: 'Part C — The company’s rules', kind: 'single_choice',
    dependsOn: { questionId: 'C12A', oneOf: ['Yes'] },
    prompt: 'How many must agree to change the approved lists?',
    options: ['1', '2', '3', '4', '5'],
    compilesTo: 'a mutation-governance policy scoped [whitelist_add, whitelist_remove, whitelist_modify] at this count.',
  },

  // --- version 25 — THE FLOOR FOR ARRIVING TRANSFERS (Spec AER360-FLOOR-1) ---
  //
  // The last question of Part C, after the rules for paying and for changing
  // the rules: the one rule of the company's that is about what ARRIVES. The
  // owner's list of 10 December 2026 names "a small floor"; his law forbids a
  // figure in code; so the figure is asked. A BLANK MONEY FIELD: not
  // compulsory, nothing written, nothing recommended, no amount suggested
  // anywhere on its page. Empty is the answer NONE. An amount is above zero,
  // and a zero is refused at the page (`validateValue`). The prompt, the help
  // and the instruction beside the field are read from their one home in the
  // shared package (`incomingfloor.ts`), where the read-back, the Incoming
  // transfers page and the law test read them too.
  {
    questionId: INCOMING_FLOOR_QUESTION_ID, part: 'Part C — The company’s rules', kind: 'money',
    prompt: INCOMING_FLOOR_PROMPT,
    compilesTo:
      'the charter records the answer (incomingFloor.usdCents): the amount in US cents, or null where the field was left ' +
      'empty, which is no floor. Never asked, the charter carries no such key. No rule joins the charter’s rule list and ' +
      'nothing is sent to the access platform. This estate enforces it where the watcher of incoming transfers records a ' +
      'transfer of a digital asset the estate lists, from outside the estate (services/incomingtransfers.ts): by the ' +
      'charter in force then, a transfer whose worth by the estate’s own valuation is below the amount stands in the Spam ' +
      'list and no transfer in is recorded from it; at the amount or above it, a transfer in is recorded as before; where ' +
      'no worth can be had, or the charter cannot be read, the floor is not applied and the row says which. Each transfer ' +
      'is judged once and keeps what it was judged by.',
  },

  // --- Part D — the agents --------------------------------------------------
  {
    questionId: 'D0', part: 'Part D — The agents', kind: 'statement',
    prompt: 'An agent can never be an approver. People release agents’ held payments; never the reverse. This is the platform’s rule, not a choice.',
    compilesTo: 'nothing by itself — it is stated, not compiled. It is true structurally rather than by a rule: every roster this write draws up is built from the people the census and the approver lists name, each with a work email, and an agent is never one of them. Spec 67, count 4: this line claimed a compiler check that does not exist.',
  },
  {
    questionId: 'D4', part: 'Part D — The agents', kind: 'single_choice',
    dependsOn: { questionId: 'A11', oneOf: ['Yes'] },
    prompt: 'If an agent suddenly starts paying much faster than its own usual pattern, what should happen?',
    options: ['Pause it — hold everything for a person to review', 'Stop it cold — halt the agent’s account until a person restores it'],
    recommended: 'Stop it cold',
    compilesTo: 'velocity_spike → hold_for_manual_approval, or → trigger_account_halt.',
  },

  // --- Part E — the levels beneath -------------------------------------------
  //
  // SPEC 60, COUNT 1 — the heading and both its questions. A part called "The
  // organisations beneath" told a client, before they read a word of it, that
  // what stands below them is a separate organisation. It is a level, and a
  // level is a standing.
  {
    questionId: 'E0', part: 'Part E — The levels beneath', kind: 'statement',
    dependsOn: { questionId: 'A9', oneOf: [...LEVELS_BENEATH] },
    prompt: 'Everything a level beneath you charters must fit inside your capacity — the total of what your wallet accounts can move, which is added up from them and never asked of you here. You can always tighten a level beneath you; if it ever needs more room, its manager can ask you for it, and you approve or decline.',
    // THE LINE, IN ITS OWN STRING. It belongs beside this statement and it
    // cannot be IN it: the wording law forbids a sentence that speaks of a
    // level and of a separate company in one breath, because that is exactly
    // how version 8 came to tell a client that a level was a company they
    // owned. So the standing is stated above and the company is stated here.
    note: 'A separate company is not one of these. It is designated a subsidiary, it keeps its own arithmetic, and this estate’s capacity neither counts it nor caps it — attaching one grants sight, never sum, never governance.',
    compilesTo: 'the tighten-only lattice (services/onboardingcompiler.ts, assertWithinParentCeiling), whose parent side is this estate’s DERIVED aggregate. Loosening travels upward as a request. It binds a sub-estate — a level of this same company — and never a designated subsidiary.',
  },

  // --- Part R — recovery (v6 §2.4; the largest gap the review found) ---------
  {
    questionId: 'R0', part: 'Part R — Recovery', kind: 'statement',
    prompt: 'Recovery exists, and it is governed. If the people who hold this estate are ever gone, or their passkeys are ever lost, there is a way back in — and the way back in obeys rules you set here, exactly as payments do. Nothing about recovery happens outside them.',
    compilesTo: 'nothing by itself — the account’s recovery configuration is written from the answers that follow.',
  },
  {
    questionId: 'R1', part: 'Part R — Recovery', kind: 'single_choice', required: true,
    prompt: 'If access is ever lost — people gone, passkeys lost — should this estate be recoverable?',
    options: ['No', 'Yes'],
    // Ruling 13u (spec 34, count 2).
    note: 'Answering “No” switches recovery off, and the next two questions are skipped.',
    compilesTo: 'require_recovery_configured on the AAP account. “No” compiles to false and skips.',
  },
  {
    questionId: 'R2', part: 'Part R — Recovery', kind: 'multi_choice',
    dependsOn: { questionId: 'R1', oneOf: ['Yes'] },
    prompt: 'Which ways back in do you accept?',
    options: ['Self-recovery', 'Recovery by your approvers acting together'],
    compilesTo: 'accepted_recovery_methods — “self” and “multisig” — on the AAP account.',
  },
  {
    questionId: 'R3', part: 'Part R — Recovery', kind: 'single_choice',
    dependsOn: { questionId: 'R1', oneOf: ['Yes'] },
    prompt: 'How many accepted methods must succeed before recovery is granted?',
    options: ['1', '2'],
    note: 'Bounded by how many ways back in you accepted above.',
    compilesTo: 'minimum_recovery_methods_required on the AAP account.',
  },

  // --- Part G — the read-back -------------------------------------------------
  {
    questionId: 'G1', part: 'Part G — The read-back', kind: 'statement',
    prompt: 'Nothing has been recorded as policy yet. Your whole charter is now read back in plain sentences — the chain of command first, then the people, the networks, the agents — and beside them your estate’s capacity, which nobody asked you for: it is the total of what your wallet accounts can move, added up. Confirming is the authoring act, under your own passkey.',
    compilesTo: 'the confirmation moves the interview to confirmed; the compiler takes over from there.',
  },
];

/** The Policy Interview as catalog version 23 asks it: the rows above, in version 23's words. */
export const POLICY_INTERVIEW: CatalogQuestion[] = withWords('the Policy Interview', POLICY_ROWS, POLICY_WORDS);

/* ------------------------------------------------------------------------- */
/* The Account Creation Interview — once per wallet account, every time.     */
/* ------------------------------------------------------------------------- */

/**
 * "WHO RUNS THIS ACCOUNT" — THE REQUIREMENT RETIRES, THE QUESTION SURVIVES
 * (spec 67, count 1; the founder's decision ten of 30 August 2026).
 *
 * P4, O4 and AG6 are one question in three dialects, and all three were
 * MANDATORY. A client could not open a payroll account without naming who runs
 * payroll — and the answer reached nothing: `compileCharter` reads the three
 * into `charter.principal`, and no route, no write step, no rule and no screen
 * in this repository has ever read that field. No enrolment link is generated
 * from it. No approver group names it. It is a name in a JSON column.
 *
 * The founder's law is that a question whose answer decides nothing must not be
 * ASKED as though it did. So the requirement goes and the question stays, in
 * EXACTLY THE PATTERN PN2 ALREADY USES: optional, and labelled on its own page
 * with what it does today. A client may still record who runs the account —
 * plenty of estates want it on the record — but nobody is stopped at the door
 * for a fact the platform does nothing with, and nobody is told it is policy.
 *
 * These two strings are written once and read by all three dialects for the
 * reason `OTHER_NETWORKS` is written once: three hand-copied honesty notes are
 * three places for one of them to drift into a promise the others do not make.
 */
const WHO_RUNS_IT_NOTE =
  'Optional — leave it empty and nothing is refused. AND SAID BEFORE YOU ANSWER: this name is ' +
  'RECORDED against this account’s charter and it is NOT POLICY. It grants nothing, it approves ' +
  'nothing, it is named in no rule, and no invitation is sent from it. Your read-back says so in ' +
  'full, and the day the platform can carry it, it is this answer that carries.';

const WHO_RUNS_IT_COMPILES_TO =
  'the `principal` field on this account’s charter, and nothing else. RECORDED AND NOT ENFORCED, ' +
  'in PN2’s pattern: no rule names it, no approver group is drawn from it, and no enrolment link ' +
  'is generated. Spec 67, count 1 — the requirement retires; the record survives.';

const PAYROLL = 'Payroll — paying the people who work here';
const TREASURY = 'Treasury — holding and protecting the company’s digital assets';
const OPERATIONS = 'Operations — day-to-day business payments';
const TRADING = 'Trading — buying and selling on venues';
const AGENT = 'Agents — the wallet account holding your agents’ wallets';
const OTHER = 'Something else (describe it, and the general dialect is used)';
/**
 * THE SEVENTH PURPOSE (spec 92): a customer's partial-custody account. The
 * customer — the Principal — initiates, and the company approves above a figure;
 * the signing tiers WO3 and WO4 are that figure. It walks no dialect of its own:
 * the spec names none, and a dialect invented here would be questions nobody
 * ruled on. So it answers the questions every purpose answers, and its charter
 * authors no destination rule (whitelistMode null), which the payment road reads
 * as the standing law — whitelisted, or declared a one-off.
 */
const CUSTOMER = 'A customer’s account — the customer initiates, the company approves above a figure';
export const CUSTOMER_ACCOUNT_PURPOSE = CUSTOMER;

/** Every purpose but the agents' — the purposes that hold a wallet a person may hold. */
const NON_AGENT_PURPOSES: readonly string[] = Object.freeze([PAYROLL, TREASURY, OPERATIONS, TRADING, OTHER, CUSTOMER]);
export const WALLET_HOLDER_PURPOSES = NON_AGENT_PURPOSES;

/**
 * WHAT THE WALLET'S HOLDER IS CALLED (spec 92): the Principal of a customer's
 * account, the Officer of every other wallet. Decided by W1's answer and read
 * from here by the compiler and the read-back, so every screen speaks one word.
 * It applies only where WO1 names a person; a wallet held by no one has nobody
 * to call anything.
 */
export type HolderTitle = 'Officer' | 'Principal';
export function holderTitleFor(purpose: string | null | undefined): HolderTitle {
  return purpose === CUSTOMER ? 'Principal' : 'Officer';
}

/**
 * The figure a money question of the live catalog arrives with, or null for the
 * blank field every other money question is. Read by the page that serves the
 * question where no answer stands yet, so the field shows it and Next commits it.
 */
export function writtenFigureFor(type: InterviewType, questionId: string): { cents: string } | null {
  return catalogFor(type).find((q) => q.questionId === questionId)?.written ?? null;
}

const ACCOUNT_ROWS: CatalogQuestion[] = [
  {
    questionId: 'W0', part: 'Standing', kind: 'statement',
    prompt: 'You are creating a wallet account. Everything you set here must fit inside your company’s ceiling. This account’s policy governs the account and every wallet beneath it. Those wallets — the units carrying the chain addresses themselves — are unlimited, and have no questions and no policy of their own, by design.',
    compilesTo: 'the wallet account is the policy-bearing unit (§2a); child wallets inherit wholesale.',
  },
  {
    questionId: 'WN', part: 'The wallet account', kind: 'text', required: true,
    prompt: 'What should this wallet account be called?',
    compilesTo: 'the account’s name in AAP and on every AER 360 screen.',
  },
  {
    questionId: 'W1', part: 'The purpose', kind: 'single_choice', required: true,
    prompt: 'What is this wallet account for?',
    // VERSION 14 (spec 92): the customer's account joins the six. An option is
    // wording, so the twin records W1 as version 13 offered it and the law test
    // names this one addition; every other field of W1 is byte for byte.
    options: [PAYROLL, TREASURY, OPERATIONS, TRADING, AGENT, OTHER, CUSTOMER],
    compilesTo: 'dialect selection — which questions follow and which recommended answers they carry — and the `purpose` recorded on the charter, which is what decides where this account’s destination question is asked (services/crosschecks.ts). Spec 67, count 4: nothing pre-answers a purpose from the twelve templates; the templates dress an AGENT’S wallet, and this line claimed otherwise.',
  },

  // --- payroll ---------------------------------------------------------------
  {
    questionId: 'P1', part: 'The payroll dialect', kind: 'list', required: true, dialects: [PAYROLL],
    dependsOn: { questionId: 'W1', oneOf: [PAYROLL] },
    prompt: 'Who gets paid from this account? For each entry: person or provider, address, plain name.',
    listFields: [{ key: 'label', label: 'Person or provider' }, { key: 'address', label: 'Address' }],
    compilesTo: 'whitelist allow_only — this account pays the list and no one else.',
  },
  {
    questionId: 'P2', part: 'The payroll dialect', kind: 'single_choice', dialects: [PAYROLL],
    dependsOn: { questionId: 'W1', oneOf: [PAYROLL] },
    prompt: 'When does payroll run?',
    options: ['Monthly, on a set day', 'Fortnightly', 'Weekly', 'Custom — days, hours, and the timezone the run is anchored to'],
    compilesTo: 'the cadence, RECORDED AND NOT ENFORCED (services/timewindow.ts, `payrollCadence`): the policy engine has no rule for a cadence, so the three fixed answers emit no rule at all and the charter names the gap in words. “Custom” refuses rather than guesses. Spec 67, count 4: this line claimed day and hour windows that were never emitted.',
  },
  {
    // VERSION 16 (Spec AER360-CAT-16, ruling one): A LOWER LIMIT, required —
    // the figure above which a salary payment waits for a second person cannot
    // be left empty. Its note says so in the ruling's words; the prompt is
    // version 15's, byte for byte.
    questionId: 'P3', part: 'The payroll dialect', kind: 'money', required: true, dialects: [PAYROLL],
    dependsOn: { questionId: 'W1', oneOf: [PAYROLL] },
    prompt: 'What is the largest single salary payment?',
    note: LOWER_LIMIT_NOTE + ' Capped by the company ceiling.',
    compilesTo: 'transaction_amount gt X → hold_for_manual_approval. `gt` is strict, so a payment exactly at X passes. A lower limit: left empty, the page, the read-back, the confirm and the compiler refuse with “You need to establish a lower limit.” (catalog version 16 and later).',
  },
  {
    questionId: 'P4', part: 'The payroll dialect', kind: 'roster_single', dialects: [PAYROLL],
    dependsOn: { questionId: 'W1', oneOf: [PAYROLL] },
    prompt: 'Who runs payroll? (optional)',
    note: WHO_RUNS_IT_NOTE,
    compilesTo: WHO_RUNS_IT_COMPILES_TO,
  },

  // --- treasury ----------------------------------------------------------------
  {
    questionId: 'T1', part: 'The treasury dialect', kind: 'money', required: true, dialects: [TREASURY],
    dependsOn: { questionId: 'W1', oneOf: [TREASURY] },
    prompt: 'What is the absolute most that may ever leave treasury in one payment? This question is mandatory for a treasury account.',
    note: MONEY_NOTE + ' The field cannot be left empty. Capped by the company ceiling.',
    compilesTo: 'transaction_amount greater-than Y → deny, placed first.',
  },
  {
    questionId: 'T3', part: 'The treasury dialect', kind: 'single_choice', dialects: [TREASURY],
    dependsOn: { questionId: 'W1', oneOf: [TREASURY] },
    prompt: 'Should a payment to anywhere new always wait for approval, even a small one?',
    options: ['Yes — always', 'Only above the usual approval band'],
    recommended: 'Yes — always',
    compilesTo: 'new_destination is true → hold.',
  },
  {
    questionId: 'T4', part: 'The treasury dialect', kind: 'percent', dialects: [TREASURY],
    dependsOn: { questionId: 'W1', oneOf: [TREASURY] },
    // SPEC 57, COUNT 2 — "digital assets leaving", never "money leaving". The
    // question T4 asks is unchanged in every other respect: this is the same
    // share of the same balance, halting on the same outflow. Only the noun the
    // client reads has changed, because digital assets are not money and this
    // estate does not call them money anywhere a client can hear it.
    prompt: 'If more than a set share of this account’s balance is paid out in one day — digital assets leaving the account, not arriving — should the account stop cold? Enter the share as a percentage.',
    note: 'A blank percentage field — you enter the share yourself. Only outgoing payments count toward the share; deposits never trigger a halt. Leaving it empty means the account never halts on pace.',
    // v6 §2.10 — THE MAPPING DEBT, PAID. The grey line used to name
    // velocity_spike, which is a different control: velocity_spike compares an
    // account against its own past pace, and T4 asks about a share of the
    // account's balance today. No such condition existed, so T4's answer
    // reached the charter and stopped there. Spec 01 built the condition; this
    // line, and the compiler, now name it. The PROMPT is untouched — the
    // wording law protects what the screen asked, and this grey line is not
    // rendered to the client (see WizardPage.question).
    compilesTo: 'daily_outflow_balance_share greater-than X per cent → trigger_account_halt. Units: percent, 0–100.',
  },

  // --- operations -----------------------------------------------------------------
  {
    questionId: 'O1', part: 'The operations dialect', kind: 'money', dialects: [OPERATIONS, OTHER],
    dependsOn: { questionId: 'W1', oneOf: [OPERATIONS, OTHER] },
    prompt: 'How much does this account normally pay in one day?',
    note: MONEY_NOTE,
    compilesTo: 'daily_volume has-exceeded D → hold.' + DERIVED_FROM_THE_DAY,
  },
  {
    // VERSION 16 (Spec AER360-CAT-16, ruling one): A LOWER LIMIT, required —
    // the figure above which a payment waits for a second person cannot be left
    // empty. Its note says so in the ruling's words; the prompt is version
    // 15's, byte for byte.
    questionId: 'O2', part: 'The operations dialect', kind: 'money', required: true, dialects: [OPERATIONS, OTHER],
    dependsOn: { questionId: 'W1', oneOf: [OPERATIONS, OTHER] },
    prompt: 'Below what amount may one person pay without a second approval?',
    note: LOWER_LIMIT_NOTE,
    compilesTo: 'transaction_amount gt X → hold_for_manual_approval, released by the account’s approvers. `gt` is strict, so a payment exactly at X passes and nothing is emitted for the amounts below it. A lower limit: left empty, the page, the read-back, the confirm and the compiler refuse with “You need to establish a lower limit.” (catalog version 16 and later).',
  },
  {
    questionId: 'O3', part: 'The operations dialect', kind: 'single_choice', dialects: [OPERATIONS, OTHER],
    dependsOn: { questionId: 'W1', oneOf: [OPERATIONS, OTHER] },
    prompt: 'Pay anyone, but pause the first payment to somewhere new?',
    options: ['Yes', 'List only', 'Anyone, freely'],
    recommended: 'Yes',
    compilesTo: 'hold_non_listed plus new_destination → hold; or allow_only; or no list rule.',
  },
  {
    questionId: 'O4', part: 'The operations dialect', kind: 'roster_single', dialects: [OPERATIONS, OTHER],
    dependsOn: { questionId: 'W1', oneOf: [OPERATIONS, OTHER] },
    prompt: 'Who runs this account day to day? (optional)',
    note: WHO_RUNS_IT_NOTE,
    compilesTo: WHO_RUNS_IT_COMPILES_TO,
  },

  // --- trading ----------------------------------------------------------------------
  {
    questionId: 'X1', part: 'The trading dialect', kind: 'multi_choice', dialects: [TRADING],
    dependsOn: { questionId: 'W1', oneOf: [TRADING] },
    prompt: 'Which networks does this account trade on, in addition to Aeredium — which is enabled by default and cannot be switched off?',
    options: [...OTHER_NETWORKS],
    compilesTo: 'chain not-in-list [aeredium + choices] → deny.',
  },
  {
    questionId: 'X1V', part: 'The trading dialect', kind: 'list', dialects: [TRADING],
    dependsOn: { questionId: 'W1', oneOf: [TRADING] },
    prompt: 'Name the venues and counterparties: for each, the address and a plain name.',
    listFields: [{ key: 'label', label: 'Plain name' }, { key: 'address', label: 'Address' }],
    compilesTo: 'the counterparty whitelist.',
  },
  {
    questionId: 'X2', part: 'The trading dialect', kind: 'money', dialects: [TRADING],
    dependsOn: { questionId: 'W1', oneOf: [TRADING] },
    prompt: 'What is the most this account may move in one day?',
    note: MONEY_NOTE + ' Capped by the company ceiling.',
    compilesTo: 'daily_volume has-exceeded D → hold.' + DERIVED_FROM_THE_DAY,
  },
  {
    questionId: 'X3', part: 'The trading dialect', kind: 'single_choice', dialects: [TRADING],
    dependsOn: { questionId: 'W1', oneOf: [TRADING] },
    prompt: 'If this account’s pace suddenly jumps well beyond its own baseline, what should happen?',
    options: ['Pause for review at 1.5× the usual pace', 'Pause at 2×', 'Pause at 3×'],
    recommended: 'Pause at 2×',
    compilesTo: 'velocity_spike has-exceeded the multiplier → hold.',
  },
  {
    questionId: 'X4', part: 'The trading dialect', kind: 'single_choice', dialects: [TRADING],
    dependsOn: { questionId: 'W1', oneOf: [TRADING] },
    prompt: 'May it ever trade with a counterparty not on the list?',
    options: ['No — the list only', 'Pause anywhere new for approval'],
    recommended: 'No — the list only',
    compilesTo: 'allow_only, or hold_non_listed with new_destination → hold.',
  },

  // --- v6 §2.9 — the trading protections ------------------------------------
  // These four conditions FAIL CLOSED at the engine: a rule that names one on a
  // request that did not carry the fact is refused, not skipped. They are asked
  // in the trading dialect only, and they are enforceable only once the wallet
  // asserts the declared bounds on a trading submission. See the PR.
  {
    questionId: 'X5', part: 'The trading dialect', kind: 'percent', dialects: [TRADING],
    dependsOn: { questionId: 'W1', oneOf: [TRADING] },
    prompt: 'How far may a trade’s price slip from the price quoted before the trade must be abandoned? Enter a share as a percentage.',
    note: PERCENT_NOTE + ' Leaving it empty means no slippage bound.',
    compilesTo: 'slippage_bps at-most (percent × 100 = basis points) → deny above it. Units: basis points.',
  },
  {
    questionId: 'X6', part: 'The trading dialect', kind: 'percent', dialects: [TRADING],
    dependsOn: { questionId: 'W1', oneOf: [TRADING] },
    prompt: 'Should every trade be checked against an independent reference price? Enter the largest allowed difference as a percentage.',
    note: PERCENT_NOTE + ' Leaving it empty means no reference-price check.',
    compilesTo: 'price_deviation_bps at-most (percent × 100 = basis points) → deny above it. Units: basis points.',
  },
  {
    questionId: 'X7', part: 'The trading dialect', kind: 'single_choice', dialects: [TRADING],
    dependsOn: { questionId: 'W1', oneOf: [TRADING] },
    prompt: 'Should every trade be rehearsed as a dry run first, and refused if the rehearsal fails?',
    options: ['No', 'Yes'],
    compilesTo: 'simulation_passed is true, else deny.',
  },
  {
    questionId: 'X8', part: 'The trading dialect', kind: 'single_choice', dialects: [TRADING],
    dependsOn: { questionId: 'W1', oneOf: [TRADING] },
    // WORDING NEEDED: spec 02 §2.9 names X8's mapping but gives no draft
    // prompt. This sentence is written in the catalog's plain style so the
    // question exists and compiles; the founder settles it at review.
    prompt: 'Should every trade be checked against an independent price oracle, and refused if the oracle disagrees?',
    options: ['No', 'Yes'],
    compilesTo: 'oracle_check_passed is true, else deny.',
  },

  // --- agent -------------------------------------------------------------------------
  {
    questionId: 'AG0', part: 'The agent dialect', kind: 'statement', dialects: [AGENT],
    dependsOn: { questionId: 'W1', oneOf: [AGENT] },
    prompt: 'An agent can never be an approver. People release an agent’s held payments; never the reverse. This is the platform’s rule, not a choice. And for this account, the §2a law inverts (§2b): each agent’s wallet carries its OWN policy — one wallet per agent, one role per wallet, chosen from the twelve; the same role may dress several agents. Every agent is BORN FROZEN: nothing moves until you attach its role here in AER 360.',
    compilesTo: 'the off-list denial this account always carries, emitted unconditionally and proved to stand FIRST in the rule list (services/agentlaw.ts, `assertWhitelistLaw`). The approver half is stated, not compiled: no rule refuses an agent as a signer, and none is needed — every roster is built from the people the approver lists name. Spec 67, count 4.',
  },
  {
    questionId: 'AG2', part: 'The agent dialect', kind: 'money', required: true, dialects: [AGENT],
    dependsOn: { questionId: 'W1', oneOf: [AGENT] },
    prompt: 'What is the most ANY agent’s wallet can pay in one payment? This is the outer ceiling — each agent’s own role policy may only tighten it.',
    note: MONEY_NOTE + ' Nothing above the company ceiling.',
    compilesTo: 'transaction_amount greater-than X → deny.',
  },
  {
    questionId: 'AG3', part: 'The agent dialect', kind: 'money', required: true, dialects: [AGENT],
    dependsOn: { questionId: 'W1', oneOf: [AGENT] },
    prompt: 'And in one day, across ALL the agents in total?',
    note: MONEY_NOTE,
    compilesTo: 'daily_volume has-exceeded D → deny.' + DERIVED_FROM_THE_DAY,
  },
  {
    questionId: 'AG5', part: 'The agent dialect', kind: 'single_choice', dialects: [AGENT],
    dependsOn: { questionId: 'W1', oneOf: [AGENT] },
    prompt: 'If this agent suddenly starts paying much faster than its own usual pattern, what should happen?',
    options: ['Pause it — hold everything for a person to review', 'Stop it cold — halt the account until a person restores it'],
    recommended: 'Stop it cold',
    compilesTo: 'velocity_spike → hold, or → trigger_account_halt.',
  },
  {
    questionId: 'AG6', part: 'The agent dialect', kind: 'roster_single', dialects: [AGENT],
    dependsOn: { questionId: 'W1', oneOf: [AGENT] },
    prompt: 'Who oversees this agent — the person who answers for it when it is paused or halted? (optional)',
    note: WHO_RUNS_IT_NOTE,
    compilesTo: WHO_RUNS_IT_COMPILES_TO,
  },

  /* ─── Part PN — the principals below level one (spec 60, count 2) ──────────
   *
   * THE CFO'S REAL ASK, in the founder's terms: "A person below level one can
   * hold an AREA OF RESPONSIBILITY with its own caps, inside the same company and
   * the same charter — a trader with a lower per-payment and daily trading limit,
   * a division head whose division carries its own daily ceiling."
   *
   * It is asked in the ACCOUNT interview and not the Policy Interview because
   * that is where the caps it must fit inside are answered: an area of
   * responsibility is scoped to one account's policy, and the ruling is explicit
   * that it compiles into the SAME account's policy — "not as a second estate,
   * not as a child organisation".
   *
   * WHAT AN ANSWER HERE CAN AND CANNOT REACH is stated on the page, in the note
   * on PN2, because the honesty rule this house already follows for the asset
   * rule and the payroll cadence applies here with more force: the policy engine
   * has no condition that names a credential, so these caps are AUTHORED AND
   * RECORDED and no rule is emitted for them. `principalScopingGap()` in
   * `onboardingcompiler.ts` is the sentence, with its citations; the note here is
   * the short form a client reads before they answer.
   */
  {
    questionId: 'PN0', part: 'Part PN — Areas of responsibility', kind: 'statement',
    prompt: 'A person here can hold an AREA OF RESPONSIBILITY with its own limits — a trader who may pay less in one payment than this account allows, a division head whose division carries its own daily ceiling. It stays inside this same company and this same charter: it is a scoped limit set attached to one named person, tighter than this account’s own and never wider. It is not a second estate, and it is not a company beneath you.',
    compilesTo: 'nothing by itself — the statement declares what the next two pages author within.',
  },
  {
    questionId: 'PN1', part: 'Part PN — Areas of responsibility', kind: 'single_choice', required: true,
    prompt: 'Does anyone here hold an area of responsibility with limits tighter than this account’s own?',
    options: ['No', 'Yes'],
    // Ruling 13u: the gate answered "No" compiles to nothing and skips.
    note: 'Answering “No” records no areas of responsibility, and the next question is skipped.',
    compilesTo: 'gates PN2. “No” compiles to no principal limit sets at all.',
  },
  {
    questionId: 'PN2', part: 'Part PN — Areas of responsibility', kind: 'list',
    dependsOn: { questionId: 'PN1', oneOf: ['Yes'] },
    prompt: 'Name each one. For each: the person — by the work email your census gave them — what they are responsible for, and the limits that are theirs alone.',
    listFields: [
      { key: 'email', label: 'The person — work email, from the people you named' },
      { key: 'area', label: 'What they are responsible for' },
      { key: 'perPayment', label: 'The most they may pay in one payment — US dollars' },
      { key: 'dailyTotal', label: 'The most they may pay in one day, in total — US dollars' },
      // THE TRADING PROTECTIONS, per person, on an account that trades. The two
      // numeric bounds are figures they may hold TIGHTER than the account's; the
      // two checks are offered in one direction only — a person may be required
      // to pass a check the account does not require, and nobody can be excused
      // one it does. A widening is not on the page at all.
      { key: 'slippage', label: 'Their own maximum slippage, as a percentage (trading accounts only)' },
      { key: 'priceDeviation', label: 'Their own maximum price deviation, as a percentage (trading accounts only)' },
      {
        key: 'dryRun',
        label: 'Must their trades be rehearsed as a dry run first? (trading accounts only)',
        kind: 'choice',
        options: ['As this account has it', 'Yes — required for this person'],
      },
      {
        key: 'oracleCheck',
        label: 'Must their trades be checked against a price oracle? (trading accounts only)',
        kind: 'choice',
        options: ['As this account has it', 'Yes — required for this person'],
      },
    ],
    // Ruling 13t's discipline: blank amount fields, no suggested amounts, and
    // nothing here is a dropdown. An amount this compiler cannot read REFUSES
    // and names this page, rather than being coerced into a number nobody typed.
    // THE NOTE IS PN2'S OWN AND NOT `MONEY_NOTE`, deliberately. That note ends
    // "your display currency is shown beside it as you type", which is true of the
    // money CONTROL and not of a text box inside a list — and a promise a page
    // does not keep is the exact fault the CFO's review found at the amount fields
    // (spec 57, count 7). What is carried across is the discipline: a blank field,
    // no suggested amounts, and nothing offered as a choice.
    // VERSION 16 (Spec AER360-CAT-16, ruling one): "Leave one empty for no limit
    // of that kind" goes. A named person's per-payment figure is a LOWER LIMIT
    // and cannot be left empty; their daily total may be, meaning no limit of
    // that kind. Both stay recorded and not enforced, said as before.
    note:
      'Blank fields — you enter the amounts yourself, in whole US dollars; nothing is suggested and ' +
      'nothing here is a list to pick from. The most a named person may pay in one payment cannot be left ' +
      'empty; the most they may pay in one day may be, meaning no limit of that kind. Every amount ' +
      'must fit inside this account’s own limits: an area of responsibility tightens and never widens. ' +
      'AND SAID BEFORE YOU ANSWER: the policy engine has no rule that can be pointed at one person’s ' +
      'credential, so these limits are RECORDED against the charter and NOT ENFORCED — no rule will ' +
      'hold or refuse a payment for exceeding them. Your read-back says so in full, and the day the ' +
      'platform can carry them they compile from the answers you give here.',
    compilesTo: 'one principal limit set per entry on this account’s charter, scoped to the named person. Recorded and not enforced: see the charter’s own sentence for why, and what would change it. The per-payment figure is a lower limit: an entry naming a person and leaving it empty is refused at the page, the read-back, the confirm and the compile with “You need to establish a lower limit.” (catalog version 16 and later).',
  },

  // --- the people (every purpose; founder's ruling, 3 August) ------------------------
  {
    questionId: 'WQ', part: 'The approvers', kind: 'single_choice', required: true,
    prompt: 'When this account holds a payment for approval, how many people must agree to release it?',
    options: ['1', '2', '3', '4', '5'],
    recommended: '2, when the roster honestly supports it; for treasury, the most it supports',
    compilesTo: 'the account’s transaction multisig threshold; every hold action releases through it.',
  },
  {
    questionId: 'WA1', part: 'The approvers', kind: 'list', required: true,
    prompt: 'Name them. For each approver: full name, and work email. No policy exists without named people — and when more than one signature is required, name at least that many.',
    listFields: [{ key: 'name', label: 'Full name' }, { key: 'email', label: 'Work email' }],
    note: 'An agent is never an approver; every name here is a person.',
    compilesTo: 'the release roster’s signers, and the change-governance rosters’ where this interview names no census. The compiler refuses a charter that names fewer people than the threshold demands. It sends no invitation — spec 67, count 4: no write step in this application invites anybody, and this line said it did. It does seat ONE person at the write (spec 81): when an address named here is the address the estate was opened under, or one the confirming credential redeemed an invitation at, the write records that credential as an approver on the estate’s policy entry — the same seat the People room’s one press records. Every other name here takes its seat as its key is enrolled.',
  },

  /* --- spec 65, count 2 — may the submitter be one of the eyes? -------------
   *
   * ASKED HERE, beside WQ and WA1, because this is where the approvers are
   * being shaped and this is a fact about them: how many must agree, who they
   * are, and whether the person who submitted may be one of them.
   *
   * THE CONSEQUENCE IS IN THE OPTION, not in a note beneath it. This is the one
   * answer on this page whose two choices are indistinguishable to a reader who
   * does not already know the machinery — "Yes" and "No" say nothing about what
   * happens to a payment — and the client is choosing the consequence, so the
   * consequence is what the choice says. The strings are also the vocabulary
   * `approvallaw.ts` reads, held against this page by the mirror test in
   * `interviewcrosschecks.test.ts`.
   *
   * AND ANSWERING "No" WITH ONE APPROVER NAMED IS REFUSED AT THIS PAGE. A
   * charter that separates the duties while naming a single approver can never
   * release anything: the cross-check table judges the pair, and the interview
   * says so where it can still be answered rather than writing a deadlock (spec
   * 56's law — a charter the compiler would refuse is refused at the questions).
   */
  {
    questionId: 'WA2', part: 'The approvers', kind: 'single_choice', required: true,
    prompt: 'May the person who submits a payment also be one of those who approve it?',
    options: [
      'Yes — one person can both submit and release, where the quorum allows it',
      'No — every release needs at least one approver who did not submit it; with a quorum of 1 this means someone other than the submitter must approve',
    ],
    note:
      'Answering “No” beside a single named approver is refused: nobody would be left who could ' +
      'release a payment. Name a second approver first, or answer Yes.',
    compilesTo:
      'the account’s multisig record: requester_counts_as_signer = (answer is Yes); ' +
      'and on every compiled require_signatures / require_multisig rule, the exclude_requester action param when No.',
  },

  /* ═══ VERSION 14 — THE WALLET'S PEOPLE AND TIERS (spec 92) ═══════════════════
   *
   * The founder's rulings of 20 September 2026, for every purpose but the
   * agents': who holds the wallet, who is the third party to its activation and
   * its largest payments, and the two figures that make three signing tiers.
   *
   * THE TIERS ARE THE SIGNING LAW of every wallet account whose interview answers
   * these questions under catalog version 14 or later: one signature up to WO3
   * (the holder's own passkey), two up to WO4, three above it. For such an
   * account the compiler writes the tier rules and no per-payment hold rule,
   * because the second and third signatures ARE the approval, and AER 360's
   * approval inbox serves payments a clerk enters. Every charter compiled from an
   * interview that never saw these questions keeps its hold rules exactly as
   * today; nothing is retrofitted.
   *
   * WO1 IS ITS OWN KIND, `person_or_none`: one person by name and work email, or
   * — as an explicit answer, never an absence — nobody, a wallet held by no
   * person's device and operated from AER 360 only. WO3 hangs off the first
   * answer exactly as a child hangs off a gate; a wallet held by no one is not
   * asked up to what amount its holder pays alone, and its first tier is one
   * approver's passkey.
   *
   * WO3 AND WO4 ARRIVE WRITTEN at one dollar (`written`), the only two money
   * fields in the estate that do. The owner replaces them; until they do the two
   * figures are equal, and the read-back refuses to be confirmed in spec 92's
   * words: "The figure for two signatures must be above the figure for one; as
   * written, two signatures would never be asked."
   */
  {
    questionId: 'WO1', part: 'The wallet’s people', kind: 'person_or_none', required: true,
    dependsOn: { questionId: 'W1', oneOf: [...NON_AGENT_PURPOSES] },
    prompt:
      'Who holds this wallet? Name the one person who will receive it and open it on their device: ' +
      'full name and work email — or answer No one.',
    options: [HOLDER_OPTIONS.person, HOLDER_OPTIONS.noOne],
    listFields: [{ key: 'name', label: 'Full name' }, { key: 'email', label: 'Work email' }],
    note:
      'The person named here is this wallet’s Officer — or, for a customer’s account, its Principal: ' +
      'the one who receives the wallet and opens it on their own device. A wallet held by no one is ' +
      'operated from AER 360 only, by the people this charter names, and their passkeys are its signatures.',
    compilesTo:
      'the account’s holder record — name, work email and the word for them, Officer or Principal by W1 — ' +
      'carried to the platform at invitation (spec 93 reads it); or the record that the wallet has no ' +
      'holder: its payments are entered and approved inside AER 360 by the people the charter names, the ' +
      'approvers’ passkeys are its signatures, and its activation ceremony has no holder’s passkey in it. ' +
      'No rule.',
  },
  {
    questionId: 'WO2', part: 'The wallet’s people', kind: 'list', required: true,
    dependsOn: { questionId: 'W1', oneOf: [...NON_AGENT_PURPOSES] },
    prompt:
      'Name the third party to this wallet’s activation and to its largest payments. Full name, surname, ' +
      'work email, and their title.',
    listFields: [
      { key: 'name', label: 'Full name' },
      { key: 'surname', label: 'Surname' },
      { key: 'email', label: 'Work email' },
      { key: 'title', label: 'Title', kind: 'choice', options: [...THIRD_PARTY_TITLES] },
    ],
    note:
      'One person, with a passkey of their own. A wallet held by no one still has a third party to ' +
      'its activation.',
    compilesTo:
      'a signer on the account’s signing roster beside WA1’s people, with a passkey of their own (spec 91 ' +
      'makes that a credential of their own). No rule by itself; the third signature above WO4 is theirs to give.',
  },
  {
    questionId: 'WO3', part: 'The wallet’s people', kind: 'money', required: true,
    dependsOn: { questionId: 'WO1', oneOf: [HOLDER_OPTIONS.person] },
    prompt: 'Up to what amount may the holder pay alone, with their own passkey only?',
    note: TIER_NOTE,
    written: WRITTEN_ONE_DOLLAR,
    compilesTo:
      'transaction_amount gt WO3 → require_signatures 2, placed after every deny and before the account’s ' +
      'hold rules; the compiler refuses at the read-back where WO4 is not above it. Not asked for a wallet ' +
      'held by no one, whose first tier is one approver’s passkey.',
  },
  {
    questionId: 'WO4', part: 'The wallet’s people', kind: 'money', required: true,
    dependsOn: { questionId: 'W1', oneOf: [...NON_AGENT_PURPOSES] },
    prompt: 'Up to what amount are two signatures enough? Above this figure all three are required.',
    note: TIER_NOTE,
    written: WRITTEN_ONE_DOLLAR,
    compilesTo:
      'transaction_amount gt WO4 → require_signatures 3, placed before the two-signature rule because the ' +
      'engine is first-match-wins; the compiler refuses at the read-back where WA1 and WO2 name fewer than ' +
      'three people. A written zero is a wall and reads back as such.',
  },

  // --- shared closing ---------------------------------------------------------------
  {
    questionId: 'WCW', part: 'The wallets', kind: 'statement',
    dependsOn: { questionId: 'W1', oneOf: [PAYROLL, TREASURY, OPERATIONS, TRADING, OTHER, CUSTOMER] },
    prompt: 'Once this account lives, wallets are created beneath it without limit — each carrying its own chain addresses, the 42-character EVM address and every other enabled network’s format. Every one of them comes under this account’s one policy, wholesale. There are no per-wallet questions, ever.',
    compilesTo: 'no questions by design (§2a, §5c).',
  },
  {
    questionId: 'WCA', part: 'The wallets', kind: 'statement', dialects: [AGENT],
    dependsOn: { questionId: 'W1', oneOf: [AGENT] },
    prompt: 'Once this account lives, your agents gain the facility to create wallets beneath it — one per agent. Each agent is born frozen and takes its policy HERE: one of the twelve roles, attached in AER 360, adjustable beside its name — tighten or widen, save, and the save is attested by your approvers’ passkeys.',
    compilesTo: 'per-agent role attachment (§2b); an agent denies everything until its role is attached.',
  },
  {
    questionId: 'WG1', part: 'The read-back', kind: 'statement',
    prompt: 'Nothing is recorded until this account’s charter is read back — its standing, purpose, people, limits, list — and confirmed under your own passkey. On confirmation the writes travel in dependency order and the last step opens the account on the platform.',
    compilesTo: 'confirmed → compiled → written; the write receipt records what reached AAP.',
  },
];

/** The Account Creation Interview as catalog version 23 asks it: the rows above, in version 23's words. */
export const ACCOUNT_INTERVIEW: CatalogQuestion[] = withWords(
  'the Account Creation Interview',
  ACCOUNT_ROWS,
  ACCOUNT_WORDS,
);

/* ------------------------------------------------------------------------- */

export function catalogFor(type: InterviewType): CatalogQuestion[] {
  return type === 'policy' ? POLICY_INTERVIEW : ACCOUNT_INTERVIEW;
}

/**
 * THE ONE INSTRUCTION BESIDE A FIGURE, FROM VERSION 23 (Spec AER360-SHORT-1):
 * what a person needs before typing an amount, and nothing else. A signing
 * tier arrives written at one dollar; a company ceiling is required and is
 * refused at zero; a required figure cannot be left empty; and any other,
 * left blank, is no limit. Each says what a zero does where a zero is taken,
 * in the founder's own sentence (spec 90). Null for every question that is
 * not a figure.
 *
 * NOT STORED: it is made from the question's own kind and standing, here, and
 * read by the page (`services/onboarding.ts`) and by the library's article on
 * the question (`library/corpus.ts`), so the two say one thing.
 */
export function figureInstructionFor(
  type: InterviewType,
  q: { questionId: string; kind: string; required?: boolean | null },
): string | null {
  if (q.kind !== 'money') return null;
  if (writtenFigureFor(type, q.questionId)) return `${FIGURE_STARTS_AT_ONE_DOLLAR} ${ZERO_IS_NOT_BLANK}`;
  if (
    type === 'policy' &&
    (q.questionId === CEILING_QUESTION_IDS.perPayment || q.questionId === CEILING_QUESTION_IDS.perDay)
  ) {
    return CEILING_FIGURE_INSTRUCTION;
  }
  // THE FLOOR FOR ARRIVING TRANSFERS (Spec AER360-FLOOR-1, C20) is no limit on a payment: left blank it is no floor,
  // and a zero is refused. "Left blank, there is no limit" would say of it what is not so.
  if (type === 'policy' && q.questionId === INCOMING_FLOOR_QUESTION_ID) return INCOMING_FLOOR_FIGURE_INSTRUCTION;
  return q.required ? LOWER_LIMIT_IS_A_WALL : ZERO_IS_A_WALL;
}

/** The version from which the sentence that a person's limits are enforced stands on PN2's page. */
export const PERSON_LIMITS_SAID_ON_THE_PAGE_FROM_CATALOG_VERSION = 24;

/** The question that names each area of responsibility and the limits that are that person's alone. */
export const PRINCIPAL_LIMITS_QUESTION_ID = 'PN2';

/**
 * WHAT STANDS ON A QUESTION'S PAGE BESIDE IT, OUTSIDE ITS HELP (Spec
 * AER360-SHORT-1; Spec AER360-PLAIN-2, item 6): the one thing a person needs in
 * order to act, which the owner's rule of 10 December 2026 keeps on the page.
 *
 *   BESIDE A FIGURE, what an empty field and a zero do (`figureInstructionFor`).
 *
 *   BESIDE THE QUESTION THAT SETS A PERSON'S OWN LIMITS, from version 24, that
 *   AER 360 refuses a payment this person enters above them. A person about
 *   to write a limit for somebody needs to know that it will be held, and
 *   until that version the page said, behind its help, that it would not be.
 *
 * Null for every other question. NOT STORED: made here from the question and
 * the version it is asked under, and read by the page
 * (`services/onboarding.ts`) and by the library's article on the question
 * (`library/corpus.ts`), so the two say one thing. An interview begun under an
 * earlier version reads as that version asked it.
 */
export function onThePageBesideFor(
  type: InterviewType,
  q: { questionId: string; kind: string; required?: boolean | null; catalogVersion?: number | null },
): string | null {
  const figure = figureInstructionFor(type, q);
  if (figure !== null) return figure;
  const version = q.catalogVersion ?? CATALOG_VERSION;
  if (
    type === 'wallet_account' &&
    q.questionId === PRINCIPAL_LIMITS_QUESTION_ID &&
    version >= PERSON_LIMITS_SAID_ON_THE_PAGE_FROM_CATALOG_VERSION
  ) {
    return PRINCIPAL_LIMITS_ARE_ENFORCED;
  }
  return null;
}

/**
 * Seed the catalog into the answer store, idempotently by
 * (version, interview type, question id). Existing rows are left untouched —
 * a shipped version never changes; wording changes are a NEW version.
 */
export async function seedCatalog(odb: OnboardingDb): Promise<void> {
  for (const type of ['policy', 'wallet_account'] as const) {
    const wanted = catalogFor(type);
    for (let i = 0; i < wanted.length; i++) {
      const q = wanted[i];
      if (!q) continue;
      const existing = await odb
        .select({ id: questionCatalog.id })
        .from(questionCatalog)
        .where(
          and(
            eq(questionCatalog.catalogVersion, CATALOG_VERSION),
            eq(questionCatalog.interviewType, type),
            eq(questionCatalog.questionId, q.questionId),
          ),
        )
        .limit(1);
      if (existing.length > 0) continue;
      await odb.insert(questionCatalog).values({
        catalogVersion: CATALOG_VERSION,
        interviewType: type,
        questionId: q.questionId,
        part: q.part,
        ord: i,
        kind: q.kind,
        prompt: q.prompt,
        options: q.options ?? null,
        listFields: q.listFields ?? null,
        recommended: q.recommended ?? null,
        // THE STORE'S ONE COLUMN OF WORDS BESIDE THE PROMPT. From version 23 a
        // question carries no note and the column holds its help, which the
        // page serves behind "Help with this" (`helpIsBehind`); no column was
        // added for it.
        note: q.help ?? q.note ?? null,
        compilesTo: q.compilesTo ?? null,
        required: q.required ?? false,
        dependsOn: q.dependsOn ?? null,
        dialects: q.dialects ?? null,
      });
    }
  }
}
