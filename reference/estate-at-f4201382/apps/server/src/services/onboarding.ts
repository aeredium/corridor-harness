/**
 * The Onboarding wizard's lifecycle (architecture §5d).
 *
 * The wizard is the interview of §5c made visible: one question per page, a
 * Next arrow at the end of every page. Every Next COMMITS the answer to the
 * answer store before the next page renders — an interview interrupted at
 * question 30 resumes at question 30, on any device, after any failure.
 *
 * States: in_progress → at_read_back → confirmed → compiled → written.
 * Answers are append-only; a Back-and-change appends revision 2, never
 * overwrites revision 1.
 *
 * ─── THE STATE IS DERIVED, NEVER REMEMBERED (spec 47, count 1) ───────────────
 *
 * The founder's ruling of 28 August 2026, on a client company's founder's second
 * blocked evening. His REOPENED wallet interview held every answer and stood
 * `in_progress` for two days, because the advance to `at_read_back` fired in
 * exactly one moment: inside the answer handler, when the page's question came
 * back null. On the reopened road that moment was missed once — the interview
 * came back to its questions with every question already answered, so no Next
 * was ever pressed — and it could never come again. Diagnosis took three server
 * readings; the cure was an operator's UPDATE by hand.
 *
 * A ONE-MOMENT TRANSITION IS A RUNG THAT CAN BE MISSED. So the transition is no
 * longer a moment: `advanceToReadBack` below is the ONE definition of it, and
 * every read of the interview's page runs it. An interview standing
 * `in_progress` whose visible questions are all answered IS at the read-back,
 * and the read persists that — exactly as the answer handler would, contradiction
 * check included. There is no reachable state in which every question is
 * answered, no contradiction stands, and the read-back is unreachable.
 */
import { and, asc, desc, eq, inArray } from 'drizzle-orm';
import {
  CEILING_ZERO_REFUSED,
  CHARTER_CEILINGS_REQUIRED,
  DEFAULT_SANDBOX_MARK_LETTER,
  HELD_PAYMENT_WAITS,
  LOWER_LIMIT_REQUIRED,
  NO_DAILY_FIGURE_DERIVES_NOTHING,
  RECORDED_WINDOW_IS_NOT_ENFORCED,
  RECORDED_WINDOW_PROMPT,
  RefusalError,
  SANDBOX_REALM,
  SECURITY_CONTACT_ROAD_PROMPT,
  confirmAlreadyConfirmedRefusal,
  confirmNotAtReadBackRefusal,
  derivedVolumesSentence,
  principalScopingGap,
  principalTradingBoundsGap,
  realmOf,
  reconcileOnThisPageRefusal,
  sandboxReadBackSentence,
  securityContactRoadSaid,
  type PersonChoice,
  type Realm,
  type Refusal,
} from '@aeraccounts/shared';
import type { OnboardingDb } from '../db/onboardingclient.js';
import { answers, interviews, questionCatalog } from '../db/onboardingschema.js';
import {
  assertAnswerFitsCrossChecks,
  assertFiguresInOrder,
  assertNoStandingViolation,
  figureOrderLines,
  standingViolations,
  type CompanyFigures,
  type CrossCheckViolation,
} from './crosschecks.js';
import { sandboxFigureRecorded } from './sandboxlaw.js';
import {
  BITCOIN_FEE_SCALE_EDGE_SENTENCE,
  BITCOIN_FEE_SCALE_NOT_SET_SENTENCE,
  BITCOIN_FEE_SCALE_QUESTION_ID,
  BITCOIN_FEE_SCALE_WAY_SENTENCE,
  BITCOIN_QUESTION_ID,
  DEPARTMENT_CHAPTER_QUESTION_IDS,
  DEPARTMENT_QUESTION_IDS,
  HOLD_BITCOIN_OPTIONS,
  HOLD_BITCOIN_READBACK_PROMPT,
  INCOMING_FLOOR_NONE_READ_BACK,
  INCOMING_FLOOR_QUESTION_ID,
  INCOMING_FLOOR_TOO_LONG_REFUSED,
  INCOMING_FLOOR_ZERO_REFUSED,
  incomingFloorCentsHeld,
  incomingFloorReadBack,
  bitcoinFeeScaleSpoken,
  holdBitcoinReadbackSentence,
  readBitcoinFeeScale,
  SUCCESSOR_NOT_YET_DECIDED,
  SUCCESSOR_QUESTION_ID,
  type BitcoinFeeBandTyped,
} from '@aeraccounts/shared';
import {
  assertDepartmentAnswer,
  assertDepartmentChapterConsistent,
  departmentPriorValue,
  dressDepartmentQuestion,
} from './departmentchapter.js';
import {
  CATALOG_VERSION,
  CEILING_QUESTION_IDS,
  DAILY_FIGURE_QUESTION_IDS,
  HOLDER_OPTIONS,
  LOWER_LIMIT_QUESTION_IDS,
  PRINCIPAL_PER_PAYMENT_FIELD,
  VENUE_CONTRACT_OPTIONS,
  catalogFor,
  ceilingsApplyTo,
  helpIsBehind,
  onThePageBesideFor,
  holderTitleFor,
  lowerLimitsApplyTo,
  writtenFigureFor,
  type InterviewType,
  type QuestionKind,
} from './questioncatalog.js';
import { ceilingReadBackSentence } from './charterceilings.js';
import {
  accountCapacityInput,
  capacityPrompt,
  capacityReadBack,
  deriveEstateCapacity,
  type EstateCapacity,
} from './estatecapacity.js';
// A QUORUM NEVER EXCEEDS ITS ROSTER (spec 89, count 2). The check lives in the
// compiler because the roster it measures against is the roster the compiler
// WRITES — one reading of A8 and C11, one sizing of C12 and C12B–C12D — and the
// read-back and the confirm read it from there rather than keeping a twin. The
// compiler imports this module's answer readers in turn; the cycle is
// function-level only, as `approvallaw.ts` and the compiler's already is.
import {
  TIER_HOLD_NOT_WRITTEN,
  TIER_QUORUM_STANDS_ASIDE,
  VOLUME_LIMIT_NOT_ENFORCED,
  assertGovernanceQuorumsMeetRosters,
  assertSigningTiersConsistent,
  lowerLimitRefusal,
  payeeApprovalOf,
  tiersApplyTo,
  usdFigure,
} from './onboardingcompiler.js';

export type InterviewRow = typeof interviews.$inferSelect;
export type CatalogRow = typeof questionCatalog.$inferSelect;
export type AnswerRow = typeof answers.$inferSelect;

export interface AnswerValue extends Record<string, unknown> {
  choice?: string;
  choices?: string[];
  text?: string;
  entries?: Array<Record<string, string>>;
  cents?: string | null;
  percent?: number | null;
  /** A plain whole number that is not money and not a share (v6, C14N). */
  count?: number | null;
  people?: string[];
  acknowledged?: boolean;
  /**
   * THE ONE PERSON A `person_or_none` QUESTION NAMES (spec 92, WO1), behind the
   * question's first option; null behind its second, which is the answer "No
   * one" and not an absence. `choice` carries which of the two was chosen, so a
   * later question gates on it exactly as on a single choice.
   */
  person?: { name: string; email: string } | null;
  /**
   * THE CLIENT'S BITCOIN FEE SCALE, AS TYPED (Spec AER360-BTC-2, C9C): the
   * bands of a `fee_scale` question, each its limit and its percentage as the
   * person typed them, or NULL where the client set no scale. Null is an
   * answer and not an absence: nothing is written, and until a scale is set
   * no Bitcoin payment moves. Judged by the one reading the page itself uses
   * (`readBitcoinFeeScale`).
   */
  scale?: BitcoinFeeBandTyped[] | null;
}

/** The latest revision of each answered question, keyed by question id. */
export function latestAnswers(rows: AnswerRow[]): Map<string, AnswerRow> {
  const latest = new Map<string, AnswerRow>();
  for (const row of rows) {
    const prior = latest.get(row.questionId);
    if (!prior || row.revision > prior.revision) latest.set(row.questionId, row);
  }
  return latest;
}

/**
 * Does this question show, given what has been answered so far? (§5c gates)
 *
 * It reads the question's gate and nothing else, so the notice of Spec
 * AER360-116 can ask it of a question of the live catalog against a written
 * charter's answers with the same function every page asks it with.
 */
export function isVisible(q: Pick<CatalogRow, 'dependsOn'>, latest: Map<string, AnswerRow>): boolean {
  if (!q.dependsOn) return true;
  const gate = latest.get(q.dependsOn.questionId);
  if (!gate) return false;
  const v = gate.value as AnswerValue;
  const answered = v.choice ?? (Array.isArray(v.choices) ? v.choices : undefined);
  if (typeof answered === 'string') return q.dependsOn.oneOf.includes(answered);
  if (Array.isArray(answered)) return answered.some((a) => q.dependsOn!.oneOf.includes(a));
  return false;
}

export async function loadInterview(odb: OnboardingDb, id: string): Promise<InterviewRow> {
  const rows = await odb.select().from(interviews).where(eq(interviews.id, id)).limit(1);
  const row = rows[0];
  if (!row) throw RefusalError.of('INTERVIEW_NOT_FOUND');
  return row;
}

export async function loadCatalog(odb: OnboardingDb, iv: InterviewRow): Promise<CatalogRow[]> {
  return odb
    .select()
    .from(questionCatalog)
    .where(
      and(
        eq(questionCatalog.catalogVersion, iv.catalogVersion),
        eq(questionCatalog.interviewType, iv.interviewType),
      ),
    )
    .orderBy(asc(questionCatalog.ord));
}

export async function loadAnswers(odb: OnboardingDb, interviewId: string): Promise<AnswerRow[]> {
  return odb
    .select()
    .from(answers)
    .where(eq(answers.interviewId, interviewId))
    .orderBy(asc(answers.answeredAt));
}

export interface StartArgs {
  workspaceId: string;
  interviewType: InterviewType;
  credentialId: string;
  displayName: string;
  /**
   * THE DEPLOYMENT'S OWN HALF OF A PAGE'S GATE (spec 57, count 4), asked of every
   * answer a begin would carry (Spec AER360-116). The census's A4 and A5 are
   * judged at the answer ROUTE — against this deployment's sanctions
   * configuration and its currency registry, neither of which the answer store
   * can reach — and a carried answer travels no route, so the route hands its
   * judgment in here. False keeps the answer out of the carry, and the page asks
   * it again, where the person meets the refusal in the page's own words for an
   * answer they gave today. Absent, the catalog's own half is all that is asked.
   */
  admits?: (questionId: string, value: AnswerValue) => Promise<boolean>;
}

/**
 * WHEN A WRITTEN CHARTER CAME INTO FORCE: the receipt's own word for when its
 * write finished, and the row's `updated_at` only where a receipt carries none.
 * Both are facts this service recorded; neither is invented here. One reading,
 * for every surface that names a charter by its date — the standing charter's
 * sentence (spec 43, count 3) and an amendment's (Spec AER360-116).
 */
export function charterInForceSince(row: Pick<InterviewRow, 'writeReceipt' | 'updatedAt'>): string {
  const completedAt = (row.writeReceipt as { completedAt?: unknown } | null)?.completedAt;
  return typeof completedAt === 'string' && completedAt.length > 0 ? completedAt : row.updatedAt.toISOString();
}

/**
 * THE CHARTER IN FORCE: the newest Policy Interview of the workspace that stands
 * `written`, by when it was written — the same "newest standing" rule the
 * charter's own read (`GET /v1/onboarding/charter`) has always followed, so the
 * charter an amendment carries from, the charter the notice counts against and
 * the charter the screen says is in force are one charter.
 */
export async function standingPolicyCharter(odb: OnboardingDb, workspaceId: string): Promise<InterviewRow | null> {
  const [row] = await odb
    .select()
    .from(interviews)
    .where(
      and(
        eq(interviews.workspaceId, workspaceId),
        eq(interviews.interviewType, 'policy'),
        eq(interviews.state, 'written'),
      ),
    )
    .orderBy(desc(interviews.updatedAt))
    .limit(1);
  return row ?? null;
}

/**
 * THE COMPANY'S TWO FIGURES A WALLET ACCOUNT'S ARE HELD UNDER (Spec AER360-117,
 * item 1): the company ceiling (C2) and the daily total (C3) as the charter IN
 * FORCE compiled them — the newest written Policy Interview, by the same rule
 * every reader of "the charter" follows (`standingPolicyCharter`), and never an
 * interview in flight: an amendment nobody has confirmed is not the company's
 * charter yet. Null where no charter stands written; a figure the charter does
 * not state is carried as null, and the pairs against it are said to be
 * unchecked rather than checked against a number of ours.
 */
export async function standingCompanyFigures(odb: OnboardingDb, workspaceId: string): Promise<CompanyFigures | null> {
  const standing = await standingPolicyCharter(odb, workspaceId);
  if (!standing) return null;
  const amounts = (standing.compiledCharter as { amountsUsdCents?: { denyCeiling?: unknown; dailyTotal?: unknown } } | null)
    ?.amountsUsdCents;
  const centsOf = (raw: unknown): string | null => (typeof raw === 'string' && /^\d+$/.test(raw) ? raw : null);
  return { perPaymentCents: centsOf(amounts?.denyCeiling), perDayCents: centsOf(amounts?.dailyTotal) };
}

/* ═══════════════════════════════════════════════════════════════════════════
 * AMEND ASKS ONLY WHAT IS NEW (Spec AER360-116; the first named person, 9 October 2026)
 *
 * "The two questions that you've added should be the only questions that he has
 * to answer, and you add them to whatever he had already done." A client
 * company, 8 October 2026: catalog version 15 asked C2 and C3 again, the second named person was
 * told to amend his charter and answer them, and the begin below handed him a
 * fresh interview at its FIRST question. He was asked everything again, never
 * reached the two, and walked Create Wallet Account looking for them.
 *
 * So a Policy Interview begun beside a written charter now begins holding a copy
 * of every answer of that charter that the current catalog still asks in the
 * same form, and the wizard — unchanged in mechanism, it serves the first
 * unanswered visible question — asks the rest and nothing else.
 *
 * ─── WHAT IS CARRIED ─────────────────────────────────────────────────────────
 *
 * By the catalog's own rule, never by a guess (`carriable`): the question id is
 * asked by the current version, with the same kind, and — for the choice kinds —
 * the same options, byte for byte, read from the answer store's rows for the two
 * versions, which are what each page was and will be served from. A statement is
 * carried whatever its wording; the read-back says its current one.
 *
 * And of those, only what the current page would TAKE today (§4 of the spec: "A
 * carried answer that the current page would refuse is never carried, so no
 * founder meets a refusal for an answer he did not give today"): the catalog's
 * own half (`validateValue`), the cross-question facts the page judges an answer
 * against the answers already on record (`assertAnswerFitsCrossChecks`), and the
 * deployment's half the route hands in (`StartArgs.admits`). An answer any of
 * them refuses is left unanswered, and the page asks it.
 *
 * ONLY WHAT THAT READ-BACK READ. A carried answer is the founder's own because
 * it was read back and confirmed under his passkey; an answer left on record
 * behind a gate he later closed was never read back, never confirmed, and is not
 * carried. A gated answer whose gate was carried travels with it, so the walk is
 * not re-opened at a gate.
 *
 * ─── WHICH INTERVIEW, AND WHICH NOT ──────────────────────────────────────────
 *
 * THE POLICY INTERVIEW ALONE. A charter is amended by a new interview; a wallet
 * account is not — an Account Creation Interview begun beside a written one
 * opens a NEW account ("run in full for every wallet account"), and copying one
 * account's purpose, people, limits and list into another would put answers in
 * its charter that nobody gave for it. That is exactly the second account the second named person
 * did not want, made worse.
 *
 * ─── HOW ─────────────────────────────────────────────────────────────────────
 *
 * The answers to carry are judged first; the new row and its copies are then
 * written in ONE transaction, so no founder ever meets a half-carried interview.
 * Each copy is the answer as it was given — its value, the prompt as it was
 * asked, who answered and when — at revision 1 of the new interview, marked
 * `carried_from_interview_id`. The interview row records `amends_interview_id`.
 * The written charter is not touched. The confirm is unchanged: the passkey signs
 * the digest of every answer, carried ones included, so they are confirmed again
 * as his before anything compiles.
 * ═══════════════════════════════════════════════════════════════════════════ */

/** The choice kinds, whose answers must still find their options on the page. */
const CHOICE_KINDS: readonly string[] = Object.freeze(['single_choice', 'multi_choice', 'person_or_none']);

/**
 * CARRIABLE: may an answer given to `asked` — the question as the version it was
 * asked under served it — stand as the answer to `now`, the same question as the
 * current version serves it? The same id and the same kind, and for a choice
 * kind (the choice part of `person_or_none` included) the same options in the
 * same order, byte for byte. A statement is carriable whatever its wording.
 */
export function carriable(
  asked: Pick<CatalogRow, 'questionId' | 'kind' | 'options'>,
  now: Pick<CatalogRow, 'questionId' | 'kind' | 'options'>,
): boolean {
  if (asked.questionId !== now.questionId || asked.kind !== now.kind) return false;
  if (now.kind === 'statement') return true;
  if (CHOICE_KINDS.includes(now.kind)) {
    return JSON.stringify(asked.options ?? null) === JSON.stringify(now.options ?? null);
  }
  return true;
}

/** One answer of a written charter, as it is carried. */
interface CarriedAnswer {
  questionId: string;
  promptAsAsked: string;
  value: Record<string, unknown>;
  answeredByCredentialId: string;
  answeredAt: Date;
}

/** The current version's rows for an interview type, as the wizard will serve them. */
async function currentCatalogRows(odb: OnboardingDb, interviewType: string): Promise<CatalogRow[]> {
  return odb
    .select()
    .from(questionCatalog)
    .where(and(eq(questionCatalog.catalogVersion, CATALOG_VERSION), eq(questionCatalog.interviewType, interviewType)))
    .orderBy(asc(questionCatalog.ord));
}

/**
 * THE ANSWERS A BEGIN CARRIES out of a written charter — judged, in the order
 * they were asked, before anything is written. See the block above.
 */
async function answersToCarry(
  odb: OnboardingDb,
  written: InterviewRow,
  admits: StartArgs['admits'],
): Promise<CarriedAnswer[]> {
  const asked = await loadCatalog(odb, written);
  const pages = new Map((await currentCatalogRows(odb, written.interviewType)).map((q) => [q.questionId, q]));
  const given = latestAnswers(await loadAnswers(odb, written.id));
  // THE RECORD AS THE CARRY HAS BUILT IT, which is what the page judges the next
  // answer against: the answers already on record when it is committed.
  const onRecord = new Map<string, AnswerRow>();
  const out: CarriedAnswer[] = [];
  for (const q of asked) {
    if (!isVisible(q, given)) continue;
    const answer = given.get(q.questionId);
    if (!answer) continue;
    const page = pages.get(q.questionId);
    if (!page || !carriable(q, page)) continue;
    const value = answer.value as AnswerValue;
    try {
      validateValue(dressDepartmentQuestion(page, onRecord), value);
      assertDepartmentAnswer(written.interviewType, q.questionId, value, onRecord);
      assertAnswerFitsCrossChecks(written.interviewType as InterviewType, q.questionId, value, onRecord);
    } catch (err) {
      // The page would refuse it today: it is asked, not carried.
      if (err instanceof RefusalError) continue;
      throw err;
    }
    if (admits && !(await admits(q.questionId, value))) continue;
    onRecord.set(q.questionId, answer);
    out.push({
      questionId: q.questionId,
      promptAsAsked: answer.promptAsAsked,
      value: answer.value,
      answeredByCredentialId: answer.answeredByCredentialId,
      answeredAt: answer.answeredAt,
    });
  }
  return out;
}

/**
 * The two states in which a run of an interview type is OVER, and beginning that
 * type therefore opens a second row beside it rather than handing the old one
 * back: a charter that is written (amended by a new interview, never by
 * reopening this one — spec 43, count 3) and a draft that was deleted.
 *
 * Named because `startInterview` reads it as the complement of "still this
 * workspace's run": everything else is handed back AS IT STANDS (spec 47,
 * count 4).
 */
const RUN_IS_OVER: readonly string[] = Object.freeze(['written', 'abandoned']);

/**
 * Start (or resume) an interview. A workspace holds at most one interview of
 * each type in flight: starting again returns the run in progress, because
 * "resume at question 30" is the promise (§5d).
 *
 * ─── THE ENTRANCE MUST NOT DEMOTE (spec 47, count 4) ─────────────────────────
 *
 * The architect's amendment of 28 August 2026, from the second act of the same
 * evening's drama. The founder's tester was standing at the read-back and
 * pressed this screen's begin control for the wallet interview; what he was
 * handed back was an interview knocked down to `in_progress`, and the missed
 * rung of count 1 then stranded it — twice in one evening.
 *
 * THE RULE: beginning an interview type whose interview already stands AT OR
 * PAST the read-back returns THAT INTERVIEW AS IT STANDS. Begin is a DOOR, never
 * a demotion. Reopening stays what it has always been: a deliberate, separate
 * act with its own control, its own audit line and its own meaning (see
 * `reopenInterview`) — and it is the ONLY road in this service that walks a
 * state backwards.
 *
 * WHAT THAT MEANS HERE, EXACTLY. This function performs NO WRITE OF ANY KIND to
 * an existing row — not the state, not `updated_at`, not the receipt, not the
 * confirming credential — and the row it hands back is the row it read. The
 * states it hands back untouched are every one an interview can stand in while
 * it is still this workspace's run of that type: `in_progress` (resume at
 * question 30), `at_read_back` (the tester's own case), `confirmed`, and
 * `compiled` with a write that has not finished — whose receipt is what makes a
 * retry a resumption rather than a repetition, so knocking it down would cost
 * the estate the road out of a failed write.
 *
 * `written` AND `abandoned` ARE THE TWO THAT START A FRESH RUN, and neither is a
 * demotion: the standing row is not touched at all. A written charter is amended
 * by a NEW interview and never by reopening the old one (spec 43, count 3, and
 * the founder's ruling behind it); a deleted draft can never become an account.
 * The new run is a second row beside them, exactly as it was before this count.
 *
 * The fence for all of it is in `derivedreadback.test.ts`, which asserts the row
 * is byte-identical after a begin — because "we happen not to write here" is not
 * a law, and this evening is what it costs when it turns out not to be true.
 *
 * ─── AND THE NEW RUN BESIDE A WRITTEN CHARTER CARRIES ITS ANSWERS ────────────
 *
 * Spec AER360-116 (see the block above `carriable`): a Policy Interview begun
 * where the workspace's charter stands written is created at the current
 * version holding every answer of that charter the current catalog still asks
 * in the same form, in the same transaction as its own row, and records which
 * charter it amends. A begin with no written charter of the type writes the
 * row exactly as it always has. Nothing here touches the written charter, and
 * the door above is unchanged: a run in flight is handed back as it stands.
 */
export async function startInterview(odb: OnboardingDb, args: StartArgs): Promise<InterviewRow> {
  const open = await odb
    .select()
    .from(interviews)
    .where(
      and(
        eq(interviews.workspaceId, args.workspaceId),
        eq(interviews.interviewType, args.interviewType),
      ),
    )
    .orderBy(desc(interviews.createdAt));
  const inFlight = open.find((iv) => !RUN_IS_OVER.includes(iv.state));
  // THE DOOR (spec 47, count 4). Returned exactly as it was read: the newest run
  // of this type that is still this workspace's, at whatever rung it stands on.
  if (inFlight) return inFlight;
  // THE CHARTER IN FORCE, by when it was written — the Policy Interview's alone
  // (a wallet account's new interview is a new account, and amends nothing).
  const amends =
    args.interviewType === 'policy'
      ? (open
          .filter((iv) => iv.state === 'written')
          .sort((a, b) => b.updatedAt.getTime() - a.updatedAt.getTime())[0] ?? null)
      : null;
  const carried = amends ? await answersToCarry(odb, amends, args.admits) : [];
  return odb.transaction(async (tx) => {
    const [created] = await tx
      .insert(interviews)
      .values({
        workspaceId: args.workspaceId,
        interviewType: args.interviewType,
        catalogVersion: CATALOG_VERSION,
        startedByCredentialId: args.credentialId,
        startedByDisplayName: args.displayName,
        ...(amends ? { amendsInterviewId: amends.id } : {}),
      })
      .returning();
    if (!created) throw RefusalError.of('INTERVIEW_NOT_FOUND', { detail: { cause: 'insert returned no row' } });
    if (amends && carried.length > 0) {
      await tx.insert(answers).values(
        carried.map((a) => ({
          interviewId: created.id,
          questionId: a.questionId,
          promptAsAsked: a.promptAsAsked,
          value: a.value,
          revision: 1,
          answeredByCredentialId: a.answeredByCredentialId,
          answeredAt: a.answeredAt,
          carriedFromInterviewId: amends.id,
        })),
      );
    }
    return created;
  });
}

/** The compulsory questions a written charter owes the current catalog, and which charter owes them. */
export interface CharterQuestionsOwed {
  /** The written Policy Interview that owes them. */
  interviewId: string;
  catalogVersion: number;
  /** When that charter came into force, as the screens name it. */
  writtenAt: string;
  /** The questions owed, in the order the interview asks them. */
  questionIds: string[];
}

/**
 * WHAT A WRITTEN CHARTER STILL OWES THE CURRENT CATALOG (Spec AER360-116, item 7).
 *
 * Where the workspace's charter in force was asked under a catalog version
 * earlier than the current one, the compulsory questions of the current
 * version it never answered — and that its own answers do not gate off — are
 * questions the founder has to answer before the charter can be written again
 * (a Policy Interview under the current version does not compile without them).
 * Catalog version 15's C2 and C3 are the first case; the rule is general.
 *
 * Read against the live catalog, which is what the current version's rows are
 * seeded from, and against the charter's own answers with the same gate the
 * pages read (`isVisible`). Null where no charter stands written, where it was
 * asked under the current version, or where it owes nothing — never a count of
 * zero dressed as a notice. The home page, the Onboarding room and Claude's
 * `whats_next` all read this one function, so the three cannot disagree.
 */
export async function charterQuestionsOwed(
  odb: OnboardingDb,
  workspaceId: string,
): Promise<CharterQuestionsOwed | null> {
  const standing = await standingPolicyCharter(odb, workspaceId);
  if (!standing || standing.catalogVersion >= CATALOG_VERSION) return null;
  const answered = latestAnswers(await loadAnswers(odb, standing.id));
  const owed = catalogFor('policy').filter(
    (q) =>
      q.required === true &&
      // THE DEPARTMENTS CHAPTER IS NOT OWED BEFORE A PAYMENT (Spec
      // AER360-DEPT-1): no payment waits on it, so it is never counted in a
      // notice that says "before payments can be made". It is offered by its
      // own notice, `departmentChapterOwed`, on the same amend road.
      !DEPARTMENT_CHAPTER_QUESTION_IDS.includes(q.questionId) &&
      // NOR IS THE BITCOIN QUESTION (Spec AER360-BTC-1): C9B asks whether the
      // company will HOLD bitcoin, and no payment waits on the answer, so a
      // standing charter is never told it owes it "before payments can be
      // made". A standing company answers it when it changes its charter,
      // where the amend road asks only what is new; until then it was never
      // asked, and it holds no bitcoin.
      q.questionId !== BITCOIN_QUESTION_ID &&
      !answered.has(q.questionId) &&
      isVisible({ dependsOn: q.dependsOn ?? null }, answered),
  );
  if (owed.length === 0) return null;
  return {
    interviewId: standing.id,
    catalogVersion: standing.catalogVersion,
    writtenAt: charterInForceSince(standing),
    questionIds: owed.map((q) => q.questionId),
  };
}

/**
 * THE DEPARTMENTS CHAPTER OWED BY A CHARTER WRITTEN BEFORE IT EXISTED (Spec
 * AER360-DEPT-1, the paper's §5): "shown the chapter once, by the amend road,
 * which asks a founder only what is new." True where the charter in force never
 * answered DP2 and no amendment of it is in flight that has; false once any
 * written charter of the estate answered the chapter — then the chapter is
 * never offered again. Until the founder answers, nobody shows a department.
 */
export async function departmentChapterOwed(
  odb: OnboardingDb,
  workspaceId: string,
): Promise<{ interviewId: string; writtenAt: string } | null> {
  const standing = await standingPolicyCharter(odb, workspaceId);
  if (!standing) return null;
  const answered = latestAnswers(await loadAnswers(odb, standing.id));
  if (answered.has(DEPARTMENT_QUESTION_IDS.list)) return null;
  return { interviewId: standing.id, writtenAt: charterInForceSince(standing) };
}

export interface WizardPage {
  interviewId: string;
  state: string;
  /** null when every visible question is answered — the wizard goes to read-back. */
  question: null | {
    questionId: string;
    part: string;
    kind: QuestionKind;
    prompt: string;
    options: string[] | null;
    listFields: Array<{ key: string; label: string; kind?: 'text' | 'choice'; options?: string[] }> | null;
    recommended: string | null;
    /**
     * The words beside the question, for an interview begun under catalog
     * version 22 or earlier: served as that version asked them. Null from
     * version 23, where nothing stands beside a question but `instruction`.
     */
    note: string | null;
    /**
     * THE EXPLANATION, BEHIND "Help with this" (catalog version 23, Spec
     * AER360-SHORT-1): a field of its own, never served beside the question.
     * Its paragraphs are separated by a blank line. Null where the question
     * has none, and for an interview begun before version 23.
     */
    help: string | null;
    /**
     * THE ONE INSTRUCTION BESIDE A FIGURE, from version 23: what an empty
     * field and a zero do, in the founder's sentences. Null for every other
     * kind of question, and for an interview begun before version 23, whose
     * note says it.
     */
    instruction: string | null;
    required: boolean;
    /** The answer already on record, for a Back or a resume. */
    priorValue: AnswerValue | null;
    /**
     * THE PEOPLE THIS QUESTION IS ANSWERED FROM, where they are known (Spec
     * AER360-PLAIN-2, item 5): dressed onto the page by the route, which holds
     * the stores they are read from, and absent on every page it does not
     * dress. Each by the name the estate holds and their work email; what an
     * answer sends is the email, as it always was.
     */
    people?: PersonChoice[];
    /** For a list question answered from `people`: the key of the field of each entry that names the person. */
    peopleField?: string;
  };
  /** The progress line, spoken in plain words (§5d). */
  progress: { part: string; positionInPart: number; ofPart: number; position: number; of: number };
  /**
   * The visible, answered question immediately before this page — the BACK
   * target (founder's ruling, 3 August: a Back on every page, one step at a
   * time). Null on the first page.
   */
  previousQuestionId: string | null;
  /**
   * WHAT THE LAST WRITE ATTEMPT RECORDED, in the words the row holds (spec 33,
   * count 4). Null when no write has failed.
   *
   * It travels on the PAGE because the page is what the wizard asks for when it
   * resumes an interview, and an interview standing in `compiled` after a failed
   * write has no question to show: without this the screen has nothing to say
   * and says "Assembling the read-back…" for ever. No interview state is a dead
   * end, so every state's page carries the reason it is stuck.
   */
  writeError: string | null;
  /** True once a passkey has confirmed this interview; a confirmed run is never deleted. */
  confirmed: boolean;
  /**
   * THE CONTRADICTION THIS PAGE IS SERVED TO SETTLE (spec 47, count 2). Null on
   * every ordinary page.
   *
   * Present only on a RECONCILIATION PAGE: an interview with nothing left to ask
   * over answers that contradict each other. The page is the question that can
   * cure it, and this is the estate's own refusal — the sentence, both numbers,
   * and the question ids — for the screen to render in its refusal region
   * verbatim, exactly as it renders a refusal that arrived as an error body.
   *
   * IT TRAVELS ON A 200. Nothing is wrong with the request: the person asked for
   * their page and this IS their page. A refusal in place of the page would leave
   * the wizard with a sentence and nowhere to stand, which is the failure the
   * count exists to remove.
   */
  contradiction: Refusal | null;
  /**
   * AN AMENDING INTERVIEW'S PROGRESS (Spec AER360-116, item 2). Present only on
   * the pages of an interview that carried a written charter's answers; absent
   * on every other page, which reads exactly as it always did.
   *
   * The facts the progress line is said from, in words, in place of the page's
   * position — "Amending your charter of <date>: <n> questions to answer; <m>
   * answers carried over" (`amendingProgressSentence`): the date the amended
   * charter came into force, how many visible questions hold no answer yet, and
   * how many hold the answer that was carried (a carried answer changed by Back
   * is an answer given now, and is no longer counted as carried).
   */
  amending?: {
    amendsInterviewId: string;
    writtenAt: string;
    toAnswer: number;
    carried: number;
  };
}

/**
 * THE CHARTER AN INTERVIEW AMENDS, by id and by the date it came into force —
 * or null for an interview that amends none (Spec AER360-116).
 */
export async function amendedCharterOf(
  odb: OnboardingDb,
  iv: Pick<InterviewRow, 'amendsInterviewId'>,
): Promise<{ interviewId: string; writtenAt: string } | null> {
  if (!iv.amendsInterviewId) return null;
  const [row] = await odb
    .select({ id: interviews.id, writeReceipt: interviews.writeReceipt, updatedAt: interviews.updatedAt })
    .from(interviews)
    .where(eq(interviews.id, iv.amendsInterviewId))
    .limit(1);
  return row ? { interviewId: row.id, writtenAt: charterInForceSince(row) } : null;
}

/**
 * The two states in which the interview's own questions are still its business,
 * and therefore the only two in which a null frontier means "the read-back".
 * `confirmed`, `compiled`, `written` and `abandoned` each have their own page and
 * their own control on the wizard already (spec 33, count 4).
 */
const AT_THE_QUESTIONS = ['in_progress', 'at_read_back'] as const;

/**
 * THE ADVANCE TO THE READ-BACK — ONE DEFINITION, READ BY EVERY DOOR (spec 47,
 * count 1).
 *
 * Called with the answers as they stand and an EXHAUSTED FRONTIER: every visible
 * question holds an answer, so the next page is the read-back. It returns the
 * contradiction standing in the way, or null when the interview now stands at
 * its read-back — and it is the CALLER that decides what a contradiction means,
 * because the two callers owe the person different things:
 *
 *   THE ANSWER HANDLER refuses (spec 33, count 2), carrying the walk-back: the
 *   person just pressed Next, and the refusal walks them to the page that can
 *   answer it.
 *
 *   THE PAGE READ serves that page itself (count 2 below): there is nobody to
 *   refuse — a read asked for a page and must be given one.
 *
 * THE PERSIST IS CONDITIONAL ON THE STATE IT READ. Two reads racing each other
 * write the same row once, and a row that moved on under us (a confirm landing
 * between the load and the write) is left exactly as it is.
 */
export async function advanceToReadBack(
  odb: OnboardingDb,
  iv: InterviewRow,
  latest: Map<string, AnswerRow>,
): Promise<CrossCheckViolation | null> {
  const [standing] = standingViolations(iv.interviewType as InterviewType, latest);
  if (standing) return standing;
  if (iv.state === 'in_progress') {
    await odb
      .update(interviews)
      .set({ state: 'at_read_back', updatedAt: new Date() })
      .where(and(eq(interviews.id, iv.id), eq(interviews.state, 'in_progress')));
  }
  return null;
}

/** The wizard's current page: the first visible question without an answer. */
export async function currentPage(odb: OnboardingDb, interviewId: string): Promise<WizardPage> {
  return pageAt(odb, interviewId, null);
}

/**
 * A page of the wizard: the named question when `questionId` is given (the
 * BACK walk — it must be visible under today's answers), otherwise the first
 * visible unanswered question (the frontier).
 *
 * THIS IS A READ THAT MAY WRITE ONE FIELD (spec 47, count 1), and the field is
 * the interview's own state. See `servePage`.
 */
export async function pageAt(
  odb: OnboardingDb,
  interviewId: string,
  questionId: string | null,
): Promise<WizardPage> {
  return servePage(odb, interviewId, questionId, true);
}

/**
 * The page, computed.
 *
 * `serveTheStandingTruth` is what separates the two callers. TRUE for every read
 * a person is served — the frontier advances to the read-back when nothing is
 * left to ask, and a contradiction is served as the page that can settle it.
 * FALSE for the answer handler's own page build, which owes the person a REFUSAL
 * for a contradiction rather than the page (spec 33, count 2) and which performs
 * the advance itself, through the same `advanceToReadBack`.
 */
async function servePage(
  odb: OnboardingDb,
  interviewId: string,
  questionId: string | null,
  serveTheStandingTruth: boolean,
): Promise<WizardPage> {
  const iv = await loadInterview(odb, interviewId);
  const catalog = await loadCatalog(odb, iv);
  const latest = latestAnswers(await loadAnswers(odb, interviewId));
  const visible = catalog.filter((q) => isVisible(q, latest));
  let idx = questionId === null
    ? visible.findIndex((q) => !latest.has(q.questionId))
    : visible.findIndex((q) => q.questionId === questionId);
  if (questionId !== null && idx === -1) {
    throw RefusalError.of('ANSWER_INVALID', {
      detail: { questionId, cause: 'this question is not part of the interview as answered' },
    });
  }
  /**
   * THE RUNG THAT CANNOT BE MISSED (spec 47, counts 1 and 2).
   *
   * The frontier is empty and the interview is still at its questions: this read
   * is standing exactly where the answer handler stands after the last Next, so
   * it does the same thing the answer handler does.
   *
   * The BACK WALK never gets here — it names its question, so its frontier is
   * never empty — and that is right: a person walking back to a question is
   * being served that question, and advancing an interview under them is not
   * what they asked for. Every road a person is HANDED (a resume, a reopen, a
   * fresh start, the continue road) reads the frontier, so every one of them
   * lands on the honest page.
   */
  let state = iv.state;
  let contradiction: Refusal | null = null;
  if (
    serveTheStandingTruth
    && questionId === null
    && idx === -1
    && (AT_THE_QUESTIONS as readonly string[]).includes(iv.state)
  ) {
    const standing = await advanceToReadBack(odb, iv, latest);
    if (standing === null) {
      state = 'at_read_back';
    } else {
      /* THE RECONCILIATION PAGE (count 2). The read-back is unreachable while a
       * contradiction stands, and "unreachable" used to mean a refusal from
       * whichever door was knocked on — so a contradiction met once and
       * navigated away from left an interview that looked complete, advanced
       * nowhere, and told nobody. The page served IS the page that can settle
       * it, with the contradiction's own sentence on it. */
      const at = visible.findIndex((v) => v.questionId === standing.quorumQuestionId);
      if (at === -1) {
        /* THE PAGE THE CONTRADICTION NAMES IS NOT ASKED. Unreachable by
         * construction — a check's `askedWhen` mirrors the catalog's own gate,
         * and `interviewcrosschecks.test.ts` holds the mirror against the
         * catalog so it cannot drift — and if it ever happens, the read-back is
         * still not served: the estate refuses in the words it has always
         * refused this in, naming the page and the numbers. A refusal that names
         * its cure is not a shrug. */
        assertNoStandingViolation(iv.interviewType as InterviewType, latest);
        /* NOT REACHABLE: the line above throws on the very violation being held
         * here — same function, same answers. It is written anyway so that an
         * edit which ever softens that assertion cannot fall through to serving
         * the read-back, which is the one thing this count forbids absolutely. */
        throw RefusalError.of('INTERNAL_ERROR');
      }
      idx = at;
      contradiction = reconcileOnThisPageRefusal({
        sentence: standing.sentence,
        questionId: standing.quorumQuestionId,
        quorum: standing.quorum,
        namedIn: standing.rosterQuestionId,
        named: standing.named,
      });
    }
  }
  const undressed = idx === -1 ? null : visible[idx] ?? null;
  // THE DEPARTMENTS CHAPTER (Spec AER360-DEPT-1): DP3 and A8D are served with
  // the list DP2 answered, as A5 is served with this deployment's currencies.
  const q = undressed ? dressDepartmentQuestion(undressed, latest) : null;
  const at = idx === -1 ? visible.length : idx;
  // The Back target: the nearest EARLIER visible question that holds an
  // answer. One step at a time, exactly as the pages were walked.
  let previousQuestionId: string | null = null;
  for (let i = at - 1; i >= 0; i--) {
    const candidate = visible[i];
    if (candidate && latest.has(candidate.questionId)) {
      previousQuestionId = candidate.questionId;
      break;
    }
  }
  const part = q?.part ?? visible.at(-1)?.part ?? '';
  const inPart = visible.filter((v) => v.part === part);
  const posInPart = q ? inPart.findIndex((v) => v.questionId === q.questionId) + 1 : inPart.length;
  // AN AMENDMENT SAYS WHERE IT STANDS IN ITS OWN WORDS (Spec AER360-116, item 2).
  const amended = await amendedCharterOf(odb, iv);
  const amending = amended
    ? {
        amending: {
          amendsInterviewId: amended.interviewId,
          writtenAt: amended.writtenAt,
          toAnswer: visible.filter((v) => !latest.has(v.questionId)).length,
          carried: visible.filter((v) => (latest.get(v.questionId)?.carriedFromInterviewId ?? null) !== null).length,
        },
      }
    : {};
  return {
    interviewId,
    state,
    question: q
      ? {
          questionId: q.questionId,
          part: q.part,
          kind: q.kind as QuestionKind,
          prompt: q.prompt,
          options: q.options,
          listFields: q.listFields,
          recommended: q.recommended,
          ...wordsOnThePageAndBehind(q),
          required: q.required,
          /* THE FIGURE THAT ARRIVES WRITTEN (spec 92). WO3 and WO4 are the two
           * money questions whose field is not blank: where no answer stands yet
           * the page carries the catalog's written figure as the value on
           * record, so the wizard's own money control shows it and Next commits
           * it as written — the owner replaces it, and until they do it IS the
           * answer. Every other question's page reads exactly as before. */
          priorValue:
            (latest.get(q.questionId)?.value as AnswerValue)
            ?? writtenFigureFor(iv.interviewType as InterviewType, q.questionId)
            // A8D arrives pre-filled with the census's people (Spec AER360-DEPT-1).
            ?? (departmentPriorValue(iv.interviewType, q.questionId, latest) as AnswerValue | null)
            ?? null,
        }
      : null,
    progress: { part, positionInPart: posInPart, ofPart: inPart.length, position: Math.min(at + 1, visible.length), of: visible.length },
    previousQuestionId,
    writeError: iv.writeError ?? null,
    confirmed: iv.confirmedByCredentialId !== null,
    contradiction,
    ...amending,
  };
}

/**
 * WHAT A PAGE SERVES BESIDE THE QUESTION AND BEHIND ITS HELP, BY THE ROW'S OWN
 * VERSION (Spec AER360-SHORT-1). The store has one column of words beside the
 * prompt. For a row of catalog version 22 or earlier it is the note that stood
 * beside the question, and it is served as it was asked. For a row of version
 * 23 or later it is the question's help: served as `help`, never as a note,
 * and the one thing said beside the question is the instruction a figure
 * needs.
 */
export function wordsOnThePageAndBehind(
  q: Pick<CatalogRow, 'catalogVersion' | 'interviewType' | 'questionId' | 'kind' | 'required' | 'note'>,
): { note: string | null; help: string | null; instruction: string | null } {
  if (!helpIsBehind(q.catalogVersion)) return { note: q.note, help: null, instruction: null };
  return {
    note: null,
    help: q.note,
    // What stands beside the question, on the page: the instruction a figure
    // needs, or, on the page that sets a person's own limits, that AER 360
    // refuses a payment above them (Spec AER360-PLAIN-2, item 6). By the row's
    // own version, so an interview reads as it was asked.
    instruction: onThePageBesideFor(q.interviewType as InterviewType, q),
  };
}

/**
 * C2 or C3 of a Policy Interview begun under the version that made them
 * compulsory (Spec AER360-115) — read off the row's own version, so an interview
 * asked under an earlier catalog keeps the rule it was asked under.
 */
function isCeilingQuestion(q: Pick<CatalogRow, 'interviewType' | 'catalogVersion' | 'questionId'>): boolean {
  return (
    q.interviewType === 'policy' &&
    typeof q.catalogVersion === 'number' &&
    ceilingsApplyTo(q.catalogVersion) &&
    (q.questionId === CEILING_QUESTION_IDS.perPayment || q.questionId === CEILING_QUESTION_IDS.perDay)
  );
}

/**
 * A LOWER LIMIT, as the catalog row knows it (Spec AER360-CAT-16, ruling one):
 * O2 or P3 of a wallet-account interview begun under catalog version 16 or
 * later — the figure above which a payment waits for a second person, which
 * cannot be left empty. Read from the row's own version, the way the ceilings
 * are, so an interview begun under version 15 keeps its blank as no limit.
 */
function isLowerLimitQuestion(q: Pick<CatalogRow, 'interviewType' | 'catalogVersion' | 'questionId'>): boolean {
  return (
    q.interviewType === 'wallet_account' &&
    typeof q.catalogVersion === 'number' &&
    lowerLimitsApplyTo(q.catalogVersion) &&
    LOWER_LIMIT_QUESTION_IDS.includes(q.questionId)
  );
}

/** Validate an answer against its question's kind before it is committed. */
export function validateValue(q: CatalogRow, value: AnswerValue): void {
  const refuse = (cause: string): never => {
    throw RefusalError.of('ANSWER_INVALID', { detail: { questionId: q.questionId, cause } });
  };
  switch (q.kind as QuestionKind) {
    case 'statement':
      if (value.acknowledged !== true) refuse('a statement page is acknowledged by Next');
      return;
    case 'single_choice':
      if (typeof value.choice !== 'string') refuse('choose one option');
      if (!q.options?.includes(value.choice!)) refuse('the choice must be one of the options offered');
      return;
    case 'multi_choice':
      if (!Array.isArray(value.choices)) refuse('choices must be a list');
      for (const c of value.choices!) if (!q.options?.includes(c)) refuse('every choice must be one of the options offered');
      return;
    case 'text':
      if (q.required && !(typeof value.text === 'string' && value.text.trim().length > 0)) refuse('an answer is required here');
      return;
    case 'list':
      if (!Array.isArray(value.entries)) refuse('entries must be a list');
      if (q.required && value.entries!.length === 0) refuse('at least one entry is required here');
      // SPEC AER360-CAT-16, RULING ONE — A NAMED PERSON'S PER-PAYMENT FIGURE IS
      // A LOWER LIMIT (PN2), and cannot be left empty under catalog version 16
      // or later: refused at Next in the owner's sentence, naming the person.
      // Their daily total may be empty, meaning no limit of that kind.
      if (q.questionId === 'PN2' && lowerLimitsApplyTo(q.catalogVersion)) {
        for (const entry of value.entries as Array<Record<string, unknown>>) {
          const email = typeof entry?.email === 'string' ? entry.email.trim() : '';
          const perPayment = typeof entry?.[PRINCIPAL_PER_PAYMENT_FIELD] === 'string' ? (entry[PRINCIPAL_PER_PAYMENT_FIELD] as string).trim() : '';
          if (email !== '' && perPayment === '') {
            throw RefusalError.of('ANSWER_INVALID', {
              message: LOWER_LIMIT_REQUIRED,
              detail: { questionId: q.questionId, cause: LOWER_LIMIT_REQUIRED, person: email },
            });
          }
        }
      }
      return;
    case 'money': {
      // Ruling 13t: a BLANK field. Empty = null = no limit, where legal.
      // SPEC AER360-115 — the company's two ceilings are not such a field: an
      // empty one is refused in the sentence that says why.
      // SPEC AER360-CAT-16, RULING ONE — nor is a LOWER LIMIT (O2, P3, under
      // catalog version 16 or later): pressed Next with it empty, the page says
      // the owner's sentence, "You need to establish a lower limit."
      const ceiling = isCeilingQuestion(q);
      if (value.cents === null || value.cents === undefined) {
        if (isLowerLimitQuestion(q)) {
          throw RefusalError.of('ANSWER_INVALID', {
            message: LOWER_LIMIT_REQUIRED,
            detail: { questionId: q.questionId, cause: LOWER_LIMIT_REQUIRED },
          });
        }
        if (q.required) refuse(ceiling ? CHARTER_CEILINGS_REQUIRED : 'this amount is mandatory and cannot be left empty');
        return;
      }
      if (typeof value.cents !== 'string' || !/^\d+$/.test(value.cents)) refuse('an amount is a whole number of cents');
      // SPEC AER360-115 — A ZERO IS NOT A CEILING. Everywhere else a written zero
      // is an answer, read back as the wall it is (spec 90). On C2 and C3 of a
      // Policy Interview begun under catalog version 15 or later it is refused
      // here, at the page, before it can be committed: the figure becomes the
      // limit of every signing entry the estate drew up, and a zero there is the
      // platform's wall on every payment of the account. "Founder-signs-nothing
      // is a hold or a second-approver rule, never a zero" (a named person, 1 October 2026),
      // and the page's note says the same.
      if (ceiling && BigInt(value.cents!) === 0n) {
        throw RefusalError.of('ANSWER_INVALID', {
          message: CEILING_ZERO_REFUSED,
          detail: { questionId: q.questionId, cause: CHARTER_CEILINGS_REQUIRED },
        });
      }
      // SPEC AER360-FLOOR-1 — A ZERO IS NOT A FLOOR (C20 of the Policy
      // Interview). The answer is none, said by an empty field, or one amount.
      // A floor of zero would set nothing aside and would read back as a
      // floor: it is refused here, at the page, in a sentence that says how
      // to answer none, and it is read as none nowhere.
      if (q.interviewType === 'policy' && q.questionId === INCOMING_FLOOR_QUESTION_ID && BigInt(value.cents!) === 0n) {
        throw RefusalError.of('ANSWER_INVALID', {
          message: INCOMING_FLOOR_ZERO_REFUSED,
          detail: { questionId: q.questionId, cause: INCOMING_FLOOR_ZERO_REFUSED },
        });
      }
      // AND AN AMOUNT WIDER THAN THE RECORD HOLDS IS NOT A FLOOR (the security
      // reading of pull request 186, finding 1). This door held a money field
      // to no width: any digits were taken. The floor is kept beside each
      // transfer it judges in a column of so many digits
      // (`incomingFloorCentsHeld`), and a wider one failed the watcher's
      // write. It is refused here, at the page, where the person can still
      // answer otherwise, in a sentence that says what to do. Of C20 alone:
      // no other money field is this reading's, and none is changed.
      if (q.interviewType === 'policy' && q.questionId === INCOMING_FLOOR_QUESTION_ID && !incomingFloorCentsHeld(value.cents!)) {
        throw RefusalError.of('ANSWER_INVALID', {
          message: INCOMING_FLOOR_TOO_LONG_REFUSED,
          detail: { questionId: q.questionId, cause: INCOMING_FLOOR_TOO_LONG_REFUSED },
        });
      }
      return;
    }
    case 'percent': {
      if (value.percent === null || value.percent === undefined) {
        if (q.required) refuse('this percentage is mandatory');
        return;
      }
      // The bound is the engine's own: ParamPercent is a number in (0, 100],
      // fractions legal (aerkey-policy-engine pkg/policy/v0_5/bounds.go).
      // Half-open at zero on purpose — a zero-percent share is exceeded by
      // every payment and by none at once, which no owner can have meant.
      if (typeof value.percent !== 'number' || value.percent <= 0 || value.percent > 100) refuse('a percentage is between 0 and 100');
      return;
    }
    case 'count': {
      // Ruling 13t's discipline by analogy: a blank field. Empty = no limit,
      // where legal — and C14N is only ever asked behind a Yes on C14.
      if (value.count === null || value.count === undefined) {
        if (q.required) refuse('this number is mandatory');
        return;
      }
      if (typeof value.count !== 'number' || !Number.isInteger(value.count) || value.count < 1) {
        refuse('a count is a whole number of one or more');
      }
      return;
    }
    /* SPEC 57, COUNT 4 — THE CURRENCY DROPDOWN'S OWN HALF OF THE GATE.
     *
     * The answer is a three-letter ISO 4217 code, carried as `text` — the same
     * shape A5 has carried since version 1, so a v7 answer and a v8 answer read
     * identically and nothing downstream has to know which version asked.
     *
     * This checks the SHAPE only. Whether the code is one this deployment
     * actually offers is decided against the `supported_currencies` registry and
     * the sanctions configuration, which live in the application database and
     * the deployment's config — neither of which the answer store can reach. The
     * ROUTE runs that half, before this one is called, and the offer the page
     * was served came from the same road: a person cannot choose what they were
     * not shown, and cannot post what they were not offered.
     */
    case 'currency':
      if (typeof value.text !== 'string' || !/^[A-Za-z]{3}$/.test(value.text.trim())) {
        refuse('choose a currency from the list');
      }
      return;
    case 'roster_single':
      if (q.required && !(Array.isArray(value.people) && value.people.length === 1)) refuse('choose one person from the roster');
      return;
    case 'roster_multi':
      if (!Array.isArray(value.people)) refuse('choose people from the roster');
      if (value.people!.length > 5) refuse('the platform’s hard bound is five signatories');
      if (q.required && value.people!.length === 0) refuse('choose at least one person');
      return;
    /* ONE PERSON, OR NO ONE (spec 92, WO1). The choice is one of the two options
     * the page offers; behind the first, the person is named in full with a work
     * email; behind the second, no person travels at all. Nothing in between is
     * an answer: a name with no email is nobody the platform can hand a wallet
     * to, and a person named beside "No one" is two answers to one question. */
    case 'person_or_none': {
      if (typeof value.choice !== 'string') refuse('choose whether one person holds this, or no one');
      if (!q.options?.includes(value.choice!)) refuse('the choice must be one of the options offered');
      const [personOption] = q.options ?? [];
      if (value.choice === personOption) {
        const person = value.person ?? null;
        if (!person || typeof person !== 'object') refuse('name the person: full name and work email');
        if (!(typeof person!.name === 'string' && person!.name.trim().length > 0)) refuse('the person needs a full name');
        if (!(typeof person!.email === 'string' && person!.email.trim().length > 0)) refuse('the person needs a work email');
        return;
      }
      if (value.person != null) refuse('“No one” names nobody; remove the person or choose the first option');
      return;
    }
    /* THE CLIENT'S BITCOIN FEE SCALE (Spec AER360-BTC-2, C9C). NULL IS AN
     * ANSWER: the client sets no scale, nothing is written, and the page and
     * the read-back say that until one is set no Bitcoin payment moves. A
     * scale that is given is accepted only whole, exactly as the access
     * platform accepts one, and refused BAND BY BAND in words: the page's own
     * judgment (`readBitcoinFeeScale`), made again here so a caller that is
     * not the page is told the same. Nothing is corrected. */
    case 'fee_scale': {
      if (value.scale === null || value.scale === undefined) {
        if (q.required) refuse('a fee scale is required here');
        return;
      }
      if (!Array.isArray(value.scale)) refuse('a fee scale is a list of bands, each with its limit and its percentage');
      const bands = (value.scale as unknown[]).map((raw) => {
        const band = (raw ?? {}) as Record<string, unknown>;
        return {
          belowUsd: typeof band.belowUsd === 'string' ? band.belowUsd : '',
          percent: typeof band.percent === 'string' ? band.percent : '',
        };
      });
      const read = readBitcoinFeeScale(bands);
      if (!read.ok) {
        const sentences = read.refusals.map((r) => r.sentence).join(' ');
        throw RefusalError.of('ANSWER_INVALID', {
          message: `${sentences} Nothing was recorded.`,
          detail: {
            questionId: q.questionId,
            cause: sentences,
            ...Object.fromEntries(read.refusals.map((r, i) => [`refusal${i + 1}`, `${r.band === null ? 'the scale' : `band ${r.band}`}: ${r.sentence}`])),
          },
        });
      }
      return;
    }
    default:
      refuse(`unknown question kind ${q.kind}`);
  }
}

export interface RecordAnswerArgs {
  interviewId: string;
  questionId: string;
  value: AnswerValue;
  credentialId: string;
}

/**
 * DELETE THIS DRAFT (founder's request, 3 August). An unconfirmed interview
 * is voided: state becomes 'abandoned', and every guard that requires an open
 * interview refuses it thereafter — no answer can be appended, no read-back
 * assembled, no confirm accepted, no compile run. The rows remain in the
 * store as history (the record keeps drafts without shame), but the draft is
 * DEAD as a matter of state: it can never become an account. Confirmed
 * interviews refuse deletion — what a passkey authored, no button unwrites.
 */
export async function abandonInterview(
  odb: OnboardingDb,
  interviewId: string,
  opts: { road?: AbandonRoad } = {},
): Promise<void> {
  const iv = await loadInterview(odb, interviewId);
  const refused = abandonRefusal(iv, opts.road ?? 'draft');
  if (refused) throw refused;
  await odb
    .update(interviews)
    .set({ state: 'abandoned', updatedAt: new Date() })
    .where(eq(interviews.id, iv.id));
}

/**
 * THE TWO ROADS TO `abandoned`. `draft` is the founder's Delete this draft and
 * the owner's once-run road: an unconfirmed interview, and nothing a passkey
 * authored. `withdraw_change` is Spec AER360-118's withdrawal of a charter
 * change held for its quorum: the interview WAS confirmed under a passkey, and
 * the withdrawal is itself under the proposer's passkey — what a passkey
 * authored, a passkey may withdraw while nothing of it is written. It admits
 * exactly the state a held change stands in, and no other.
 */
export type AbandonRoad = 'draft' | 'withdraw_change';

/**
 * WHY THIS INTERVIEW MAY NOT BE DELETED, in the product's own words — or null
 * where it may. The one guard `abandonInterview` keeps, named so the owner's
 * once-run road (Spec AER360-116, `abandon-interview`) can say, before anything
 * is written and on its dry run too, exactly what the product would say.
 */
export function abandonRefusal(
  iv: Pick<InterviewRow, 'state' | 'confirmedByCredentialId'>,
  road: AbandonRoad = 'draft',
): RefusalError | null {
  if (road === 'withdraw_change') {
    if (iv.state !== 'awaiting_change_approvals') {
      return RefusalError.of('INTERVIEW_NOT_OPEN', {
        detail: {
          state: iv.state,
          cause: 'only a charter change waiting for its quorum can be withdrawn; nothing of it is written',
        },
      });
    }
    return null;
  }
  if (!['in_progress', 'at_read_back'].includes(iv.state)) {
    return RefusalError.of('INTERVIEW_NOT_OPEN', {
      detail: { state: iv.state, cause: 'only an unconfirmed draft can be deleted' },
    });
  }
  // THE STATE IS NO LONGER THE WHOLE ANSWER (spec 33, count 4). Reopening a
  // failed write returns a CONFIRMED interview to `in_progress` so its answers
  // can be fixed — which would have handed this button an interview a passkey
  // had already authored. What a passkey confirmed, no button unwrites, so the
  // confirming credential is what is asked, not the state.
  if (iv.confirmedByCredentialId !== null) {
    return RefusalError.of('INTERVIEW_NOT_OPEN', {
      detail: {
        state: iv.state,
        cause: 'this interview was confirmed under a passkey; what a passkey authored, no button unwrites',
      },
    });
  }
  return null;
}

/**
 * NEXT: validate, then append the answer — revision 1, or revision n+1 when
 * the person came Back and changed their mind. The append IS the click.
 */
export async function recordAnswer(odb: OnboardingDb, args: RecordAnswerArgs): Promise<WizardPage> {
  const iv = await loadInterview(odb, args.interviewId);
  if (!['in_progress', 'at_read_back'].includes(iv.state)) {
    throw RefusalError.of('INTERVIEW_NOT_OPEN', { detail: { state: iv.state } });
  }
  const catalog = await loadCatalog(odb, iv);
  const q = catalog.find((row) => row.questionId === args.questionId);
  if (!q) throw RefusalError.of('ANSWER_INVALID', { detail: { questionId: args.questionId, cause: 'no such question in this interview' } });
  const latest = latestAnswers(await loadAnswers(odb, args.interviewId));
  if (!isVisible(q, latest)) {
    throw RefusalError.of('ANSWER_INVALID', { detail: { questionId: args.questionId, cause: 'this question is not asked given the answers so far' } });
  }
  // THE DEPARTMENTS CHAPTER (Spec AER360-DEPT-1): DP3's options and A8D's
  // choice are the list DP2 answered, so the page is judged as it was served.
  validateValue(dressDepartmentQuestion(q, latest), args.value);
  assertDepartmentAnswer(iv.interviewType, args.questionId, args.value, latest);
  // A QUORUM MAY NEVER EXCEED THE ROSTER THAT MUST MEET IT (spec 33, count 1).
  // Judged HERE, before the answer is committed, against the answers already on
  // record — see `crosschecks.ts` for the table every door reads. AND A FIGURE
  // IS NEVER SET ABOVE THE ONE IT MAY NOT EXCEED (Spec AER360-117): a wallet
  // account's figures are held under the company charter in force, read here.
  const company =
    iv.interviewType === 'wallet_account' ? await standingCompanyFigures(odb, iv.workspaceId) : null;
  assertAnswerFitsCrossChecks(iv.interviewType as InterviewType, args.questionId, args.value, latest, company);
  const prior = latest.get(args.questionId);
  await odb.insert(answers).values({
    interviewId: args.interviewId,
    questionId: args.questionId,
    promptAsAsked: q.prompt,
    value: args.value,
    revision: (prior?.revision ?? 0) + 1,
    answeredByCredentialId: args.credentialId,
  });
  /* THE PAGE AS THIS DOOR MUST SEE IT (spec 47, count 2). Read WITHOUT the
   * standing truth served, because this door owes a contradiction a REFUSAL and
   * not a page: the person just pressed Next, and the refusal below carries the
   * walk-back that takes them to the page which can answer it. Reading it the
   * other way would hand them the reconciliation page with no sentence about why
   * their Next did not reach the read-back. The advance itself is then performed
   * through the one definition every door shares. */
  const page = await servePage(odb, args.interviewId, null, false);
  if (page.question === null) {
    // THE READ-BACK IS UNREACHABLE WHILE A CONTRADICTION STANDS (count 2).
    // Every visible question is answered, so the next page is the read-back —
    // and the read-back is where a charter is confirmed. The cross-question
    // facts are re-judged on the whole record, because an answer changed on the
    // way back can contradict one nobody has touched since, and the person is
    // walked to the page that can reconcile them rather than shown a charter
    // that could never be written.
    //
    // The answer just given IS committed: the append is the click, and this
    // refusal is about the record as a whole, not about that answer.
    //
    // THE ADVANCE ITSELF IS NO LONGER THIS FUNCTION'S OWN (spec 47, count 1). It
    // was, and being its own was the defect: a transition written out at the one
    // door that fires it is a rung that can be missed by any road that arrives
    // some other way. The refusal below is still raised HERE, in the words and
    // with the walk-back this door has always raised it in — what is shared is
    // the transition, not the verdict's rendering.
    const nowOnRecord = latestAnswers(await loadAnswers(odb, args.interviewId));
    if (await advanceToReadBack(odb, iv, nowOnRecord)) {
      assertNoStandingViolation(iv.interviewType as InterviewType, nowOnRecord);
    }
    if (iv.state === 'in_progress') page.state = 'at_read_back';
  }
  return page;
}

/** The read-back's synthetic first line for a sandbox estate (spec 03). */
export const REALM_READBACK_QUESTION_ID = 'REALM';

export interface ReadbackOptions {
  /** The estate's realm. A sandbox estate is TOLD SO, first, in one sentence. */
  realm?: Realm;
  /** The deployment's mark letter (open ruling 1 — never hardcoded). */
  markLetter?: string;
  /**
   * THE ESTATE'S OWN LIMIT FOR ONE TRANSACTION (Spec AER360-ONE-1b), in US
   * cents, as its row carries it — read by the route from the workspace's own
   * row, which the answer store cannot reach. The read-back names the figure
   * in its first line, and says beside a figure answered above it that the
   * figure is recorded for when the estate is live. A caller that hands in
   * none read no row: the read-back then speaks of "your estate’s limit" and
   * names no figure, because this code holds none.
   */
  perTransactionLimitUsdCents?: bigint | null;
  /**
   * WHICH ROAD THE CEILINGS' WRITE TAKES ON AN AMENDMENT (Spec AER360-118): the
   * quorum's — the standing charter's change quorum (C12) agrees, at the confirm
   * or in the Approver inbox, and a standing limit is replaced — or the one
   * with no quorum behind it, which leaves a standing limit as it stands. Read
   * by the route from the standing charter and the person reading; a caller
   * that states nothing is read as the latter, which is what every read-back
   * said before this spec.
   */
  ceilingsByQuorum?: boolean;
}

/**
 * The read-back (§5c Part G): the whole charter in plain sentences, in asked
 * order — every visible question and the answer it holds, nothing invented.
 *
 * A SANDBOX estate is told where it is BEFORE it is told what it chose (spec
 * 03). The sentence leads rather than trails because it changes the meaning of
 * every line beneath it: the limits the client is about to confirm are real
 * limits, but the network they will be exercised on is not the live one, and a
 * client who learns that after reading their whole charter has read the whole
 * charter under a misunderstanding.
 *
 * It is a LINE IN THE READ-BACK, not a note beside it, so the digest that the
 * confirming passkey signs covers it — the client's signature attests that they
 * were told. The line is synthetic (no question was asked), so it carries the
 * reserved id `REALM` and no answer row exists or is invented for it.
 */
/**
 * B4 — the visibility grant (spec 11, catalog v7). Named here so the read-back's
 * one special case points at a constant rather than at a bare string, and so a
 * reader of this file can find the question it belongs to.
 */
const VISIBILITY_GRANT_QUESTION_ID = 'B4';

/* `CENSUS_LIST_QUESTION_ID` and `CENSUS_NOTE_READBACK_QUESTION_ID` STOOD HERE
 * UNTIL SPEC 67, COUNT 1. They carried the sentence that read A7's band against
 * A8's roster — "You said 2 people work in finance and named 1." A7 is retired,
 * the note has no source, and `crosschecks.ts` says at length why nothing is lost
 * with it: the fact it warned about is REFUSED, at four doors, and always was. */

/**
 * THE ESTATE'S CAPACITY, ADDED UP — the read-back's successor surface for the
 * ten questions catalog v11 retired (spec 67, count 2).
 *
 * The founder's decision six: "The aggregate is the total of what the estate can
 * move — we can add all of the answers of the wallets and automatically we know
 * the full answer." So the estate is no longer asked for a ceiling, a daily, a
 * weekly, a monthly total or a count, and the read-back no longer has ten lines
 * to speak. It has this one, and this one is COMPUTED.
 *
 * A LINE, NOT A NOTE, for the same reason the sandbox realm sentence is one: the
 * read-back IS the authoring act, and the digest the confirming passkey signs
 * covers every line of it. A client confirming a charter is confirming what their
 * estate can move, and they must be signing a page that told them.
 *
 * IT IS SPOKEN ONLY IN THE POLICY INTERVIEW. Capacity is a fact about an ESTATE;
 * a wallet account is one of the things it is added up from, and reading it back
 * on an account's own page would be reading that account its own reflection.
 *
 * IT IS COMPUTED AT THE READ, never from a stored copy. An account opened after
 * this charter was compiled changes the total, and a snapshot cannot know that.
 */
export const ESTATE_CAPACITY_READBACK_QUESTION_ID = 'ESTATE_CAPACITY';

/** PN2 — the areas of responsibility (spec 60, count 2; catalog v9). */
const PRINCIPAL_AREA_QUESTION_ID = 'PN2';

/**
 * The reserved id of the sentence that says what an area of responsibility DOES
 * today: a line in the read-back, never a question.
 *
 * It is a line and not a note beside one for the reason the sandbox realm
 * sentence is: the read-back IS the authoring act, and the digest the confirming
 * passkey signs covers every line of it. A client confirming limits that no rule
 * will enforce must be signing a page that told them so — the honesty rule the
 * payroll cadence and the fail-closed asset rule already follow, at the moment it
 * matters most.
 */
export const PRINCIPAL_GAP_READBACK_QUESTION_ID = 'PN_UNENFORCED';

/**
 * WHERE THE APPROVERS ARE READ BACK — C10 in the Policy Interview, WQ in the
 * Account Creation Interview (spec 73, count 3).
 *
 * Both ask the same thing in their own dialect: when a payment is held for
 * approval, how many people must agree to release it. It is the one page of
 * either interview where a client is thinking about a held payment, so it is
 * where the estate says what a hold actually does — waits for an answer, ends
 * only on one, and can be cancelled by whoever submitted the payment.
 *
 * SAID TO EVERY CLIENT, not only to the ones who once answered C16. A charter is
 * authored under a passkey over the page that was read, and "what happens to a
 * payment your quorum has not answered yet" is part of what that quorum means.
 */
const RELEASE_QUORUM_QUESTION_IDS = ['C10', 'WQ'];

/**
 * The reserved id of that line: a line in the read-back, never a question.
 *
 * A LINE AND NOT A NOTE, by the same law as the two below it — the read-back IS
 * the authoring act, and the digest the confirming passkey signs covers every
 * line of it.
 */
export const HELD_WAIT_READBACK_QUESTION_ID = 'HELD_WAIT';

/**
 * C16 — how long a held payment might wait, asked from catalog v6 to v11 and
 * RETIRED BY v12 (spec 73, count 1). Named here because an interview begun under
 * an earlier version still reads its answer back, and an answer read back with no
 * word about it would be a length of time a client could mistake for a rule.
 */
const RECORDED_WINDOW_QUESTION_ID = 'C16';

/**
 * The reserved id of the sentence that says what a recorded waiting window DOES
 * today: nothing.
 *
 * The area-of-responsibility line's exact shape, one retirement later. §5d
 * removes a QUESTION and never an ANSWER, so an estate that named 24 hours goes
 * on reading back 24 hours — and the standing law will not let that pass for a
 * rule, so the line beside it says, in the client's own reading, that the length
 * is recorded and not enforced and what happens instead.
 *
 * IT APPEARS ONLY WHERE THE ANSWER DOES. An interview walked under v12 never asks
 * C16, has no answer to it, and is told nothing about a window it was never
 * offered — the same rule the security-contact road line follows: no sentence
 * about a road with no traveller on it.
 */
export const RECORDED_WINDOW_READBACK_QUESTION_ID = 'C16_UNENFORCED';

/** C18 — the security contact, told when something is refused (spec 68). */
const SECURITY_CONTACT_QUESTION_ID = 'C18';

/**
 * The reserved id of the sentence that says what the security contact WILL be
 * told: a line in the read-back, never a question.
 *
 * The same law as the area-of-responsibility line above it, pointing the other
 * way. That line exists because a client would otherwise sign limits that
 * nothing enforces; this one exists because a client would otherwise sign a NAME
 * with no description of the promise attached to it. C18 asks "who should be
 * told, immediately, when something is refused, paused, or halted?" and until
 * spec 68 the honest answer to "told how, and about what?" was "nothing" — so
 * the read-back said the name and nothing else. Now there is a road, and the
 * page a passkey signs says exactly what travels it, including the two limits
 * (one message per run and per kind; money events only) that a person would
 * otherwise discover by being surprised.
 */
export const SECURITY_CONTACT_ROAD_READBACK_QUESTION_ID = 'C18_ROAD';

/* ═══════════════════════════════════════════════════════════════════════════
 * SPEC 92's LINES — each a line in the read-back, never a question, by the law
 * every reserved line above follows: the read-back IS the authoring act, and the
 * digest the confirming passkey signs covers every line of it. Each appears only
 * where the answer it speaks about does.
 * ═══════════════════════════════════════════════════════════════════════════ */

/** C11C, behind C11A's third answer: "A new payee is approved by <name>, the CFO's authority." */
export const PAYEE_APPROVER_READBACK_QUESTION_ID = 'C11A_CFO';
/** C19 answered No: such an address will be refused when entered. */
export const VENUE_DOOR_READBACK_QUESTION_ID = 'C19_DOOR';
/** C12D where C11A took the payee roster into the client's own hands: recorded, not applied. */
export const PAYEE_COUNT_UNAPPLIED_READBACK_QUESTION_ID = 'C12D_UNAPPLIED';
/** WO1 naming a person: what that person is called — the Officer, or the Principal. */
export const HOLDER_TITLE_READBACK_QUESTION_ID = 'WO1_TITLE';
/** C3W and C4, asked by catalogs before v11: recorded, and enforced by nothing (the strike). */
export const WEEKLY_UNENFORCED_READBACK_QUESTION_ID = 'C3W_UNENFORCED';
export const MONTHLY_UNENFORCED_READBACK_QUESTION_ID = 'C4_UNENFORCED';
/** P3 and O2 on a tiered account: the per-payment hold the tiers replace. */
export const TIER_HOLD_READBACK_QUESTION_ID = 'HOLD_NOT_WRITTEN';
/**
 * C2 and C3 answered above zero (Spec AER360-115): what each figure becomes —
 * the per-payment and daily limits of the estate's own signing entries, in whole
 * dollars, rounded up where the answer carried cents. Said where the answer is
 * read back, on whichever version asked it, because the write writes it on all.
 */
export const CEILING_PER_PAYMENT_READBACK_QUESTION_ID = 'C2_WRITTEN';
export const CEILING_PER_DAY_READBACK_QUESTION_ID = 'C3_WRITTEN';
/** WQ on a tiered account: what its number does under the tiers. */
export const TIER_QUORUM_READBACK_QUESTION_ID = 'WQ_TIERS';
/**
 * THE WEEK AND THE MONTH, DERIVED FROM THE DAY (Spec AER360-CAT-16, rulings two
 * and three): one line beside each daily figure — C3; O1, X2, AG3 — saying the
 * three figures and that the only way to change the week or the month is to
 * change the day. Synthetic: no field, no page, no Change control.
 */
export const DERIVED_VOLUMES_READBACK_QUESTION_ID = 'DERIVED_WEEK_MONTH';
/**
 * A FIGURE OF A SANDBOX ESTATE ABOVE THE ALLOWANCE (Spec AER360-CAT-16, ruling
 * five): recorded as the production figure, replaced by the allowance in the
 * sandbox — said beside the answer, the page's own sentence repeated.
 */
export const SANDBOX_FIGURE_READBACK_QUESTION_ID = 'SANDBOX_FIGURE';

/**
 * C9B ANSWERED YES (Spec AER360-BTC-1): what holding bitcoin means on this
 * estate, said before the passkey. (BTC-2) One sentence for every estate,
 * whatever its realm, since Spec AER360-BTC-2: each wallet's own address on
 * the Bitcoin network itself, the two sources and the two columns, and how
 * bitcoin is sent from here. Until that spec a sandbox estate was told of a
 * test network address, a live estate that its address opened later, and
 * both that no payment door took Bitcoin and that moving bitcoin out was not
 * yet built. A charter records the answer; what the product does with it
 * today is said where it is read back, never smoothed over. Synthetic: no
 * field, no page, no Change control.
 */
export const HOLD_BITCOIN_READBACK_QUESTION_ID = 'C9B_HELD';

/**
 * C9C, THE FEE SCALE (Spec AER360-BTC-2), where the company holds bitcoin and
 * the question was left with no scale set, or was never answered: the one
 * sentence that says so, said before the passkey, so nobody confirms a
 * charter believing bitcoin will move. Synthetic.
 */
export const FEE_SCALE_UNSET_READBACK_QUESTION_ID = 'C9C_UNSET';

/** The per-payment hold's pages, one per dialect that asks one. */
const PER_PAYMENT_HOLD_QUESTION_IDS = ['P3', 'O2'];

export interface ReadbackLine {
  questionId: string;
  prompt: string;
  spoken: string;
  /**
   * A line no question produced — the realm sentence, the census note. It has no
   * answer row and no page, so the screen offers no "Change this answer" beside
   * it: a control that can only refuse is worse than no control, and worst of
   * all by ear.
   */
  synthetic?: true;
  /**
   * AN AMENDMENT'S TWO GROUPS (Spec AER360-116, item 9). Present only on the
   * read-back of an interview that carried a written charter's answers: `now`
   * for the answers given in this interview, `carried` for the answers carried
   * from the charter — each answer's own reserved lines travelling in its
   * group. The realm sentence before them and the estate's capacity after them
   * belong to neither and carry none.
   */
  group?: 'now' | 'carried';
  /**
   * THIS LINE SPEAKS A CARRIED ANSWER (Spec AER360-116, item 3): the screen says
   * "(carried from your charter of <date>)" after its spoken sentence. Only on an
   * answer's own line — a reserved line beside it is the estate's present words
   * about that answer, not something carried.
   */
  carried?: true;
}

/**
 * THE ESTATE'S WALLET ACCOUNTS, as they stand — the input to its capacity.
 *
 * ONE WORKSPACE'S OWN ACCOUNTS AND NOBODY ELSE'S, which is spec 67's count 3
 * expressed as a WHERE clause: a sub-estate's accounts live in the sub-estate's
 * workspace, and a designated subsidiary is a separate company with its own
 * workspace and its own arithmetic. There is no join here that could reach either,
 * and the founder's sentence is why — "the subsidiary should not be part of this
 * arithmetic because they've got their own arithmetic".
 *
 * COMPILED OR WRITTEN, both. A compiled charter is what the estate has authored;
 * requiring `written` would make the capacity lag its own read-back by a write.
 * `optionalExcludeInterviewId` drops the interview being compiled, so a re-compile
 * of one account replaces its own old figures instead of counting them twice.
 */
export async function estateAccountCapacities(
  odb: OnboardingDb,
  workspaceId: string,
  optionalExcludeInterviewId?: string,
): Promise<ReturnType<typeof accountCapacityInput>[]> {
  const rows = await odb
    .select({ id: interviews.id, charter: interviews.compiledCharter })
    .from(interviews)
    .where(
      and(
        eq(interviews.workspaceId, workspaceId),
        eq(interviews.interviewType, 'wallet_account'),
        // AND THE ACCOUNT WHOSE LIST WAITS FOR APPROVALS (spec 109): the
        // account exists on the platform, so its figures are the estate's.
        inArray(interviews.state, ['compiled', 'awaiting_approvals', 'written']),
      ),
    )
    .orderBy(asc(interviews.createdAt));
  return rows
    .filter((r) => r.id !== optionalExcludeInterviewId)
    .filter((r) => r.charter !== null && typeof r.charter === 'object')
    .map((r) => accountCapacityInput(r.charter as Record<string, unknown>));
}

/** This estate's capacity, computed from its wallet accounts as they stand. */
export async function estateCapacityOf(
  odb: OnboardingDb,
  workspaceId: string,
): Promise<EstateCapacity> {
  return deriveEstateCapacity(await estateAccountCapacities(odb, workspaceId));
}

/**
 * ONE ANSWER, IN WORDS — the read-back's renderer (spec 88, count 3).
 *
 * The estate harness's auditor, 20 September 2026: "read-back (policy) of A5:
 * the read-back says '{"text":"AUD"}'". Every other kind rendered in words; the
 * `currency` kind fell to a `default` arm that stringified the answer as JSON,
 * and a founder confirming their charter under a passkey was asked to confirm
 * JSON. The default arm is gone. The switch is EXHAUSTIVE over the catalog's
 * kinds — the `never` in its last arm is what makes a kind added to the
 * vocabulary without words here a build failure rather than a line of JSON on a
 * founder's page — and the suite walks every kind through this function and
 * asserts words come out.
 *
 * Should a build ever meet a kind its vocabulary does not know — a catalog row
 * served by a newer server to an older process — it throws rather than render:
 * nothing is shown, and the sentence this house reserves for what it has no
 * words for is the honest one, because a kind it cannot say IS a thing it has
 * no words for. That is a fault of the deployment, named in the log, never a
 * page a person is asked to confirm.
 */
export function spokenAnswer(kind: QuestionKind, questionId: string, v: AnswerValue): string {
  switch (kind) {
    case 'statement': return 'Stated and acknowledged.';
    case 'single_choice': return v.choice ?? '';
    case 'multi_choice':
      // SPEC 11, B4 — THE VISIBILITY GRANT IS READ BACK AS THE LAW IT
      // COMPILES TO, not as "None chosen."
      //
      // The read-back IS the authoring act (§5c Part G), and this is the one
      // multi-choice question where an empty answer is a substantive decision
      // rather than an omission — exactly as an empty MONEY field is, which is
      // why that case has always been read back as "no limit; the loosest
      // possible answer" instead of as a blank. A client confirming their
      // charter must be told what leaving every box unticked MEANS, and here
      // it means the fail-closed grant: each level below them sees only its
      // own level.
      return (v.choices ?? []).length > 0
        ? (v.choices ?? []).join(', ')
        : questionId === VISIBILITY_GRANT_QUESTION_ID
          ? 'No grants made — each level below you sees only its own level, and you see every level. The safest answer, and the one that stands until you change it.'
          : 'None chosen.';
    case 'text': return v.text?.trim() || 'Left blank.';
    case 'list':
      // PS1 (Spec AER360-PRINCIPAL-1) is read back as what it records, wallet
      // by wallet — never as the ids and markers its rows carry for the page.
      if (questionId === SUCCESSOR_QUESTION_ID) {
        return (
          (v.entries ?? [])
            .map((e) => {
              const row = e as Record<string, unknown>;
              const successor = typeof row.successor === 'string' && row.successor.trim() !== '' ? row.successor : SUCCESSOR_NOT_YET_DECIDED;
              return `${String(row.wallet ?? '')}: principal ${String(row.principal ?? '')}, successor ${successor}`;
            })
            .join('; ') || 'No wallet yet; nothing to name.'
        );
      }
      return (v.entries ?? []).map((e) => Object.values(e).join(' — ')).join('; ') || 'No entries.';
    case 'money': {
      // THE FLOOR FOR ARRIVING TRANSFERS (Spec AER360-FLOOR-1, C20) IS NO LIMIT
      // ON A PAYMENT, and is read back as what it is: left empty, that no
      // floor is set and every arrival of a listed digital asset is a
      // transfer in; an amount, what an arrival below it is called. "No
      // limit; the loosest possible answer" would say of it what is not so.
      if (questionId === INCOMING_FLOOR_QUESTION_ID) {
        return v.cents == null ? INCOMING_FLOOR_NONE_READ_BACK : incomingFloorReadBack(usdFigure(BigInt(v.cents)));
      }
      if (v.cents == null) return 'Left empty — no limit; the loosest possible answer.';
      const cents = BigInt(v.cents);
      // ONE FORMATTER (spec 92): the figure a person confirms here and the figure
      // the tiers' refusal quotes are spoken by the same function.
      const figure = usdFigure(cents);
      // A ZERO IS A WALL (spec 90; the founder's ruling of 20 September 2026).
      // A blank is ruling 13t's no-rule, read back as such since the first
      // version. A WRITTEN zero compiles to a rule whose figure is 0, which the
      // engine enforces as a wall — nothing passes it — and until this version
      // the read-back spoke it as a figure like any other. The person confirming
      // a charter under their passkey is told what the zero does, on whichever
      // catalog version asked it; every other figure is spoken exactly as before.
      return cents === 0n
        ? `${figure} — nothing is paid under this rule until you write a figure.`
        : `${figure}.`;
    }
    // T4 keeps the sentence it has always been read back with; the percent
    // questions v6 adds get the neutral one, because "never halts on pace"
    // is T4's meaning and nobody else's.
    case 'percent':
      return v.percent == null
        ? (questionId === 'T4' ? 'Left empty — never halts on pace.' : 'Left empty — no share is set.')
        : `${v.percent} per cent.`;
    case 'count':
      return v.count == null
        ? 'Left empty — no limit on how many.'
        : `${v.count.toLocaleString('en-US')} ${v.count === 1 ? 'payment' : 'payments'} in a day.`;
    // A CURRENCY IS READ BACK AS ITS CODE (spec 88, count 3): the answer is a
    // three-letter ISO 4217 code carried as `text`, the way the dropdown hands
    // it over and the way `validateValue` admits it, so the code IS the words.
    // "AUD", never '{"text":"AUD"}'.
    case 'currency': return v.text?.trim() || 'Left blank.';
    case 'roster_single':
    case 'roster_multi': return (v.people ?? []).join(', ') || 'No one chosen.';
    // ONE PERSON, OR NO ONE (spec 92, WO1). A person is spoken by name and work
    // email; "No one" is spoken as the option's own sentence, which is where the
    // read-back says the wallet is operated from AER 360 only.
    case 'person_or_none': {
      const person = v.person ?? null;
      if (person && typeof person === 'object' && typeof person.email === 'string' && person.email.trim()) {
        const name = typeof person.name === 'string' ? person.name.trim() : '';
        return name ? `${name} — ${person.email.trim()}.` : `${person.email.trim()}.`;
      }
      return v.choice?.trim() ? `${v.choice.trim()}.` : 'No one chosen.';
    }
    // THE BITCOIN FEE SCALE (Spec AER360-BTC-2, C9C): read back band by band,
    // each with the payments it applies to and its percentage; or, where the
    // client set none, the one sentence that says so and what stands until one
    // is set. A scale on the record that no longer reads is said to be that,
    // never read in part.
    case 'fee_scale': {
      if (!Array.isArray(v.scale) || v.scale.length === 0) return BITCOIN_FEE_SCALE_NOT_SET_SENTENCE;
      const read = readBitcoinFeeScale(v.scale);
      return read.ok
        ? `${bitcoinFeeScaleSpoken(read.scale)} ${BITCOIN_FEE_SCALE_EDGE_SENTENCE}`
        : 'A fee scale was typed here that does not read as a scale; answer the question again.';
    }
    default: {
      // Exhaustive: a kind added to `InterviewQuestionKind` without an arm above
      // does not compile. At runtime this is a kind this build has never heard
      // of, and the read-back refuses to say anything about it.
      const unrendered: never = kind;
      throw new Error(
        `the read-back has no words for question ${questionId}: its kind "${String(unrendered)}" is not one this build renders; nothing was shown`,
      );
    }
  }
}

/** C11A's reading for the read-back's lines: the compiler's, or null where it would refuse. */
function payeeApprovalOrNull(latest: Map<string, AnswerRow>): ReturnType<typeof payeeApprovalOf> {
  try {
    return payeeApprovalOf(latest);
  } catch (err) {
    if (err instanceof RefusalError) return null;
    throw err;
  }
}

/**
 * THE RECORD AS THE READ-BACK READS IT: the latest answer to each question the
 * interview ASKS under its own gates — an answer left behind a gate the founder
 * later closed is on the record and is not part of the charter, and is judged
 * by nothing (spec 33's law, and the one every page keeps).
 */
function askedAnswers(catalog: CatalogRow[], latest: Map<string, AnswerRow>): Map<string, AnswerRow> {
  const asked = new Map<string, AnswerRow>();
  for (const q of catalog) {
    const answer = latest.get(q.questionId);
    if (answer && isVisible(q, latest)) asked.set(q.questionId, answer);
  }
  return asked;
}

/**
 * THE LOWER LIMITS ARE ANSWERED (Spec AER360-CAT-16, ruling one) — the
 * read-back's door and the confirm's belt, for a wallet-account interview begun
 * under catalog version 16 or later: O2 or P3 asked and left empty, or a named
 * person on PN2 with no per-payment figure, is refused in the owner's sentence
 * and walked back to its page. The page refused it on Next; this is for an
 * answer that reached the record some other way. An interview begun under an
 * earlier version is held to nothing here, and its blank stays no limit.
 */
export function assertLowerLimitsAnswered(
  iv: Pick<InterviewRow, 'interviewType' | 'catalogVersion'>,
  catalog: CatalogRow[],
  latest: Map<string, AnswerRow>,
): void {
  if (iv.interviewType !== 'wallet_account' || !lowerLimitsApplyTo(iv.catalogVersion)) return;
  for (const q of catalog) {
    if (!isVisible(q, latest)) continue;
    // AN ANSWER ON THE RECORD, LEFT EMPTY — never a question the walk has not
    // reached, which is the page's to ask and the advance's to require.
    const row = latest.get(q.questionId);
    if (!row) continue;
    const value = row.value as AnswerValue | undefined;
    if (LOWER_LIMIT_QUESTION_IDS.includes(q.questionId)) {
      const cents = value?.cents;
      if (!(typeof cents === 'string' && /^\d+$/.test(cents))) throw lowerLimitRefusal(q.questionId);
    }
    if (q.questionId === 'PN2') {
      for (const entry of (value?.entries ?? []) as Array<Record<string, unknown>>) {
        const email = typeof entry?.email === 'string' ? entry.email.trim() : '';
        const perPayment = typeof entry?.[PRINCIPAL_PER_PAYMENT_FIELD] === 'string' ? (entry[PRINCIPAL_PER_PAYMENT_FIELD] as string).trim() : '';
        if (email !== '' && perPayment === '') throw lowerLimitRefusal('PN2', email);
      }
    }
  }
}

/** The company figures a wallet account's interview is held under; null for a Policy Interview, which is the company's. */
async function companyFiguresFor(odb: OnboardingDb, iv: InterviewRow): Promise<CompanyFigures | null> {
  return iv.interviewType === 'wallet_account' ? standingCompanyFigures(odb, iv.workspaceId) : null;
}

/** Whether another Policy Interview of this workspace stands written (Spec AER360-115). */
async function earlierPolicyStandsWritten(odb: OnboardingDb, iv: InterviewRow): Promise<boolean> {
  const rows = await odb
    .select({ id: interviews.id })
    .from(interviews)
    .where(
      and(
        eq(interviews.workspaceId, iv.workspaceId),
        eq(interviews.interviewType, 'policy'),
        eq(interviews.state, 'written'),
      ),
    );
  return rows.some((r) => r.id !== iv.id);
}

export async function readback(
  odb: OnboardingDb,
  interviewId: string,
  opts: ReadbackOptions = {},
): Promise<ReadbackLine[]> {
  const iv = await loadInterview(odb, interviewId);
  const catalog = await loadCatalog(odb, iv);
  const latest = latestAnswers(await loadAnswers(odb, interviewId));
  // A QUORUM NEVER EXCEEDS ITS ROSTER (spec 89, count 2), said FIRST and in the
  // estate's own words: which roster, what it is for, who is on it, and the two
  // pages that can settle it. The read-back marks the interview unconfirmable
  // with this refusal rather than assembling a charter under which no payee
  // could ever be approved.
  assertGovernanceQuorumsMeetRosters(iv.interviewType as InterviewType, latest);
  // THE DOOR (spec 33, count 2). The read-back is the last thing a person reads
  // before a passkey authors it, so it is not assembled at all over answers that
  // could never compile. The refusal names the page to fix it on.
  assertNoStandingViolation(iv.interviewType as InterviewType, latest);
  // THE SIGNING TIERS' TWO REFUSALS (spec 92), after the older contradictions:
  // two figures under which two signatures would never be asked, or three could
  // never be given, are refused here in the spec's own words before a passkey
  // is offered.
  assertSigningTiersConsistent(iv.interviewType as InterviewType, iv.catalogVersion, latest);
  // FIGURES IN ORDER (Spec AER360-117), after the tiers, whose sentence says WO3
  // above WO4 first: every pair of figures on the record as it stands — an
  // answer carried from a written charter included — judged before a passkey is
  // offered and walked back to the page that answers it. AND THE LOWER LIMITS
  // ANSWERED (Spec AER360-CAT-16, ruling one), in the owner's sentence. The
  // sandbox refuses no figure here any more (ruling five): a figure above the
  // allowance is read back with the sentence that the sandbox replaces it.
  const asked = askedAnswers(catalog, latest);
  const company = await companyFiguresFor(odb, iv);
  assertFiguresInOrder(iv.interviewType as InterviewType, asked, company);
  assertLowerLimitsAnswered(iv, catalog, latest);
  const orderLines = figureOrderLines(iv.interviewType as InterviewType, asked, company);
  const lines: ReadbackLine[] = [];
  /* THE FACTS SPEC 92's LINES ARE SAID FROM. `tiered` is the compiler's own
   * test, spelled the same way: a wallet account begun under the tiers' version
   * for any purpose but the agents'. `payee` is C11A as the compiler reads it. */
  const purpose = iv.interviewType === 'wallet_account' ? (latest.get('W1')?.value as AnswerValue | undefined)?.choice ?? null : null;
  const tiered =
    iv.interviewType === 'wallet_account'
    && tiersApplyTo(iv.catalogVersion)
    && !(purpose ?? '').startsWith('Agents — the wallet account');
  // C11A as the compiler reads it — and null, not a refusal, where C11C is not
  // yet answered: a read-back asked for mid-walk owes no verdict on a page still
  // to be walked, and the compile's own reader refuses the gap by name.
  const payee = iv.interviewType === 'policy' ? payeeApprovalOrNull(latest) : null;
  /* AN ESTATE ANSWERING ITS POLICY INTERVIEW AGAIN (Spec AER360-115): its write
   * fills each ceiling that stands at zero and changes none that stands, so the
   * ceilings' lines say so where an earlier Policy Interview stands written. */
  const amending = iv.interviewType === 'policy' && (await earlierPolicyStandsWritten(odb, iv));
  if (realmOf(opts.realm) === SANDBOX_REALM) {
    lines.push({
      questionId: REALM_READBACK_QUESTION_ID,
      prompt: 'Where this estate opens',
      spoken: sandboxReadBackSentence(opts.markLetter ?? DEFAULT_SANDBOX_MARK_LETTER, opts.perTransactionLimitUsdCents ?? null),
      synthetic: true,
    });
  }
  /* EACH ANSWER'S LINES, as one block (Spec AER360-116, item 9): the answer's own
   * line and every reserved line said beside it, and whether the answer was
   * carried. An amendment's read-back is reordered by these blocks below. */
  const amendment = iv.amendsInterviewId !== null && iv.amendsInterviewId !== undefined;
  const blocks: Array<{ from: number; to: number; carried: boolean }> = [];
  for (const q of catalog) {
    if (!isVisible(q, latest)) continue;
    const a = latest.get(q.questionId);
    if (!a) continue;
    const v = a.value as AnswerValue;
    const spoken = spokenAnswer(q.kind as QuestionKind, q.questionId, v);
    const carriedAnswer = amendment && (a.carriedFromInterviewId ?? null) !== null;
    const from = lines.length;
    lines.push({ questionId: q.questionId, prompt: q.prompt, spoken, ...(carriedAnswer ? { carried: true as const } : {}) });
    // SPEC AER360-CAT-16, RULING FIVE, AND SPEC AER360-ONE-1b, ITEM 5 — A
    // FIGURE ABOVE THE ESTATE'S LIMIT is recorded for when the estate is live,
    // and until then one transaction may not exceed the limit: the page said
    // it beside the figure, and the read-back repeats it, word for word,
    // beside the answer it is about. The limit is the estate's own, handed in
    // from its row; where none was handed in, nothing is said of a figure
    // nobody read.
    if (q.kind === 'money' || q.kind === 'count') {
      const recorded =
        opts.realm === undefined
          ? null
          : sandboxFigureRecorded(opts.realm, iv.interviewType as InterviewType, q.questionId, v, opts.perTransactionLimitUsdCents ?? null);
      if (recorded) {
        lines.push({
          questionId: SANDBOX_FIGURE_READBACK_QUESTION_ID,
          prompt: 'What this figure does while your estate is in limited mode',
          spoken: recorded,
          synthetic: true,
        });
      }
    }
    // SPEC AER360-CAT-16, RULINGS TWO AND THREE — THE WEEK AND THE MONTH, DERIVED
    // from the daily figure and said beside it on one line a founder confirms
    // and cannot edit: seven and thirty-one times the day, and the one way to
    // change them. A blank daily figure derives nothing, and the line says so.
    if (DAILY_FIGURE_QUESTION_IDS[iv.interviewType as InterviewType].includes(q.questionId)) {
      const day = typeof v.cents === 'string' && /^\d+$/.test(v.cents) ? v.cents : null;
      lines.push({
        questionId: DERIVED_VOLUMES_READBACK_QUESTION_ID,
        prompt: 'The weekly and monthly figures, derived from this one',
        spoken: day === null ? NO_DAILY_FIGURE_DERIVES_NOTHING : derivedVolumesSentence(day),
        synthetic: true,
      });
    }
    // SPEC 60, COUNT 2 — WHAT THESE LIMITS DO TODAY, said where they are read
    // back, one sentence per person, never once in general.
    // SPEC 68, COUNT 3 — WHAT THE CONTACT WILL BE TOLD, said where their name
    // is read back, and only where a name was actually given. An interview that
    // named nobody has promised nobody anything, and a sentence describing a
    // road with no traveller on it would be the read-back inventing a promise.
    // SPEC 73, COUNT 3 — WHAT A HELD PAYMENT IS WAITING FOR, said where the
    // quorum that answers it is read back. The founder's decision five of 30
    // August 2026, in the one home the whole product reads it from.
    if (RELEASE_QUORUM_QUESTION_IDS.includes(q.questionId)) {
      lines.push({
        questionId: HELD_WAIT_READBACK_QUESTION_ID,
        prompt: 'What happens while a payment waits for them',
        spoken: HELD_PAYMENT_WAITS,
        synthetic: true,
      });
    }
    // SPEC 73, COUNT 1 — AND WHAT A LENGTH OF TIME THIS ESTATE ONCE NAMED DOES
    // TODAY. Only for the interviews that were asked C16: retirement is
    // prospective, the answer stays, and it is read back beside the plain
    // statement that nothing enforces it.
    if (q.questionId === RECORDED_WINDOW_QUESTION_ID) {
      lines.push({
        questionId: RECORDED_WINDOW_READBACK_QUESTION_ID,
        prompt: RECORDED_WINDOW_PROMPT,
        spoken: RECORDED_WINDOW_IS_NOT_ENFORCED,
        synthetic: true,
      });
    }
    if (q.questionId === SECURITY_CONTACT_QUESTION_ID) {
      const contact = (v.entries ?? [])
        .map((e) => ({
          name: ((e as Record<string, string>).name ?? '').trim(),
          email: ((e as Record<string, string>).email ?? '').trim(),
        }))
        // THE SAME ONE THE COMPILER TAKES: the first entry carrying an address.
        // "One person" is the question's own instruction, and a read-back that
        // described a different entry from the one that compiles would be a page
        // saying one thing and a charter meaning another.
        .find((e) => e.email.length > 0);
      if (contact) {
        lines.push({
          questionId: SECURITY_CONTACT_ROAD_READBACK_QUESTION_ID,
          prompt: SECURITY_CONTACT_ROAD_PROMPT,
          spoken: securityContactRoadSaid(contact.name.length > 0 ? contact.name : contact.email),
          synthetic: true,
        });
      }
    }
    if (q.questionId === PRINCIPAL_AREA_QUESTION_ID) {
      /* WHAT THE LIMITS DO, PER PERSON (Spec AER360-PLAIN-2, item 6). The
       * money limits are enforced by AER 360 and the read-back says so, for
       * each person named. Until that spec this line said they were recorded
       * and not enforced; the owner rejected that on 12 December 2026 ("we
       * are enforcing everything that we say to the client or that the client
       * has requested").
       *
       * A PERSON'S TRADING BOUNDS ARE THE NEXT SPECIFICATION'S and are said as
       * they were: recorded, not enforced. Said only of a person whose entry
       * carries one — a figure for slippage or price deviation, or a check
       * required of them — and of the bounds alone. */
      const people = (v.entries ?? [])
        .map((e) => e as Record<string, string>)
        .map((e) => ({
          email: (e.email ?? '').trim(),
          tradingBound:
            (e.slippage ?? '').trim() !== '' ||
            (e.priceDeviation ?? '').trim() !== '' ||
            (e.dryRun ?? '').trim().startsWith('Yes') ||
            (e.oracleCheck ?? '').trim().startsWith('Yes'),
        }))
        .filter((p) => p.email.length > 0);
      if (people.length > 0) {
        lines.push({
          questionId: PRINCIPAL_GAP_READBACK_QUESTION_ID,
          prompt: 'What these limits do today',
          spoken: people
            .map((p) => (p.tradingBound ? `${principalScopingGap(p.email)} ${principalTradingBoundsGap(p.email)}` : principalScopingGap(p.email)))
            .join(' '),
          synthetic: true,
        });
      }
    }
    /* ─── SPEC 92 ─────────────────────────────────────────────────────────── */
    // C11C — the CFO's authority, in the spec's sentence, where the third answer
    // named one.
    if (q.questionId === 'C11C' && payee?.answer === 'cfo' && payee.cfo) {
      lines.push({
        questionId: PAYEE_APPROVER_READBACK_QUESTION_ID,
        prompt: 'Who approves a new payee',
        spoken: `A new payee is approved by ${payee.cfo.name || payee.cfo.email}, the CFO’s authority.`,
        synthetic: true,
      });
    }
    // C19 answered No — what the payee door will do, said before the passkey.
    if (q.questionId === 'C19' && v.choice === VENUE_CONTRACT_OPTIONS.no) {
      lines.push({
        questionId: VENUE_DOOR_READBACK_QUESTION_ID,
        prompt: 'What happens to a venue’s contract entered as a payee',
        spoken: 'You answered No: such an address will be refused when entered.',
        synthetic: true,
      });
    }
    // SPEC AER360-BTC-1 — C9B answered Yes: what holding bitcoin means here,
    // said before the passkey. (BTC-2) THE SAME SENTENCE FOR EVERY ESTATE,
    // WHATEVER ITS REALM: since Spec AER360-BTC-2 every estate holds on the
    // Bitcoin network itself and may send from it. Until that spec the realm
    // chose between a test network address and an address that opened later.
    if (q.questionId === BITCOIN_QUESTION_ID && v.choice === HOLD_BITCOIN_OPTIONS.yes) {
      lines.push({
        questionId: HOLD_BITCOIN_READBACK_QUESTION_ID,
        prompt: HOLD_BITCOIN_READBACK_PROMPT,
        spoken: holdBitcoinReadbackSentence(),
        synthetic: true,
      });
      // SPEC AER360-BTC-2 — AND WHERE NO FEE SCALE STANDS BESIDE IT, SAID IN
      // ONE SENTENCE: the question was answered with no scale, or the
      // interview was begun before the catalog asked it. Nothing is written
      // in that silence, and no Bitcoin payment moves until a scale is set.
      const scaleAnswer = (latest.get(BITCOIN_FEE_SCALE_QUESTION_ID)?.value ?? null) as AnswerValue | null;
      if (!scaleAnswer || !Array.isArray(scaleAnswer.scale) || scaleAnswer.scale.length === 0) {
        lines.push({
          questionId: FEE_SCALE_UNSET_READBACK_QUESTION_ID,
          prompt: 'Your Bitcoin fee scale',
          spoken: `${BITCOIN_FEE_SCALE_NOT_SET_SENTENCE} ${BITCOIN_FEE_SCALE_WAY_SENTENCE}`,
          synthetic: true,
        });
      }
    }
    // C12D where the payee roster is the client's own (C11A first or third
    // answer): the number is recorded and applied to nothing, and the person
    // confirming it is told so rather than left to believe it governs the list.
    if (q.questionId === 'C12D' && payee && payee.answer !== 'change_approvers') {
      const who = payee.answer === 'cfo'
        ? `${payee.cfo?.name || payee.cfo?.email || 'the CFO'}, the CFO’s authority, alone`
        : 'the people who approve payments, at the number you set for a payment';
      lines.push({
        questionId: PAYEE_COUNT_UNAPPLIED_READBACK_QUESTION_ID,
        prompt: 'What this number does for the approved lists today',
        spoken:
          'This number is RECORDED against your charter and NOT APPLIED to the approved lists: you ' +
          `chose that a new payee is approved by ${who}, and that roster at that count governs adding, ` +
          'removing and editing a payee.',
        synthetic: true,
      });
    }
    // WO1 naming a person — what that person is called, so every screen speaks
    // the one word: the Officer, or the Principal of a customer's account.
    if (q.questionId === 'WO1' && v.choice === HOLDER_OPTIONS.person && v.person?.email?.trim()) {
      const name = v.person.name?.trim() || v.person.email.trim();
      lines.push({
        questionId: HOLDER_TITLE_READBACK_QUESTION_ID,
        prompt: 'What this person is called',
        spoken: `${name} is this wallet’s ${holderTitleFor(purpose)}: the one person who receives it and opens it on their own device.`,
        synthetic: true,
      });
    }
    // SPEC AER360-115 — WHAT THE COMPANY'S CEILINGS BECOME, said beside each:
    // the figure the signing platform will hold, and that it was rounded up
    // where it carried cents — or, beside a partner not answered above zero,
    // that nothing is written and why, judged as the write judges it. Only a
    // figure above zero becomes a limit; a zero an older version accepted is
    // read back by its own line as the wall it is.
    if (
      iv.interviewType === 'policy' &&
      (q.questionId === CEILING_QUESTION_IDS.perPayment || q.questionId === CEILING_QUESTION_IDS.perDay) &&
      typeof v.cents === 'string' &&
      /^\d+$/.test(v.cents) &&
      BigInt(v.cents) > 0n
    ) {
      const perPayment = q.questionId === CEILING_QUESTION_IDS.perPayment;
      const partner = latest.get(perPayment ? CEILING_QUESTION_IDS.perDay : CEILING_QUESTION_IDS.perPayment);
      lines.push({
        questionId: perPayment ? CEILING_PER_PAYMENT_READBACK_QUESTION_ID : CEILING_PER_DAY_READBACK_QUESTION_ID,
        prompt: perPayment ? 'What the company ceiling becomes' : 'What the daily total becomes',
        spoken: ceilingReadBackSentence(
          perPayment ? 'perPayment' : 'perDay',
          v.cents,
          (partner?.value as AnswerValue | undefined)?.cents,
          {
            amending,
            byQuorum: opts.ceilingsByQuorum === true,
            realm: opts.realm ?? null,
            perTransactionLimitUsdCents: opts.perTransactionLimitUsdCents ?? null,
          },
        ),
        synthetic: true,
      });
    }
    // THE STRIKE — a weekly or monthly total an old interview answered does
    // nothing today, and its read-back says so beside the figure.
    if (q.questionId === 'C3W' && v.cents != null) {
      lines.push({
        questionId: WEEKLY_UNENFORCED_READBACK_QUESTION_ID,
        prompt: 'What the weekly total you named does today',
        spoken: VOLUME_LIMIT_NOT_ENFORCED.weekly,
        synthetic: true,
      });
    }
    if (q.questionId === 'C4' && v.cents != null) {
      lines.push({
        questionId: MONTHLY_UNENFORCED_READBACK_QUESTION_ID,
        prompt: 'What the monthly total you named does today',
        spoken: VOLUME_LIMIT_NOT_ENFORCED.monthly,
        synthetic: true,
      });
    }
    // THE TIERS — the per-payment hold a dialect answered is not written for a
    // tiered account, and WQ's number does something other than what its page
    // asked; both are said where the answers are read back.
    if (tiered && PER_PAYMENT_HOLD_QUESTION_IDS.includes(q.questionId) && v.cents != null) {
      lines.push({
        questionId: TIER_HOLD_READBACK_QUESTION_ID,
        prompt: 'What this figure does under the signing tiers',
        spoken: TIER_HOLD_NOT_WRITTEN,
        synthetic: true,
      });
    }
    if (tiered && q.questionId === 'WQ') {
      lines.push({
        questionId: TIER_QUORUM_READBACK_QUESTION_ID,
        prompt: 'What this number does under the signing tiers',
        spoken: TIER_QUORUM_STANDS_ASIDE,
        synthetic: true,
      });
    }
    // SPEC AER360-117 — EVERY FIGURE THIS ONE MAY NOT EXCEED, said beside it:
    // checked, with both figures; or, against a company figure the charter in
    // force does not state, not checked — in the spec's own words.
    for (const order of orderLines) {
      if (order.lowerQuestionId !== q.questionId) continue;
      lines.push({ questionId: order.questionId, prompt: order.prompt, spoken: order.spoken, synthetic: true });
    }
    blocks.push({ from, to: lines.length, carried: carriedAnswer });
  }
  /* SPEC AER360-116, ITEM 9 — AN AMENDMENT READS THE NEW FIRST. A named person would have
   * re-read thirty-four lines to find his two answers. The answers given now come
   * first, then the answers carried from the charter (the screen folds them),
   * each group in the order the interview asks, each answer with the reserved
   * lines that speak about it. The realm sentence keeps its place before them
   * all; the capacity below keeps its place after them all. Nothing is dropped
   * and nothing is added: the same lines, every one still read back, and the
   * passkey's digest covers every answer exactly as before. */
  if (amendment) {
    const lead = lines.slice(0, blocks[0]?.from ?? lines.length);
    const grouped = (carried: boolean): ReadbackLine[] =>
      blocks
        .filter((b) => b.carried === carried)
        .flatMap((b) => lines.slice(b.from, b.to))
        .map((line) => ({ ...line, group: carried ? ('carried' as const) : ('now' as const) }));
    lines.splice(0, lines.length, ...lead, ...grouped(false), ...grouped(true));
  }
  // SPEC 67, COUNT 2 — THE ESTATE'S CAPACITY, SPOKEN WHERE TEN QUESTIONS USED TO
  // BE ANSWERED. Last, deliberately: it is the total of everything above and
  // beside it, and a total read out before its parts is a number with nothing to
  // check it against.
  if (iv.interviewType === 'policy') {
    const capacity = deriveEstateCapacity(await estateAccountCapacities(odb, iv.workspaceId));
    // SPEC AER360-SAID-1, GROUP 1 — WHERE THIS CHARTER ASKS THE COMPANY ITS TWO
    // CEILINGS (C2, C3), the paragraph says what the charter states beside
    // what the wallet accounts add up to, as this very interview answers them
    // under its own gates; a catalog version that never asked them is read
    // back as it always was. And where the estate is in limited mode, one
    // sentence says its limit holds whatever these figures say. The line is no
    // answer: the passkey's digest is of the answers and covers no line.
    const centsAsked = (questionId: string): string | null => {
      const cents = (asked.get(questionId)?.value as AnswerValue | undefined)?.cents;
      return typeof cents === 'string' && /^\d+$/.test(cents) ? cents : null;
    };
    const company = catalog.some(
      (q) => q.questionId === CEILING_QUESTION_IDS.perPayment || q.questionId === CEILING_QUESTION_IDS.perDay,
    )
      ? { perPaymentCents: centsAsked(CEILING_QUESTION_IDS.perPayment), perDayCents: centsAsked(CEILING_QUESTION_IDS.perDay) }
      : null;
    lines.push({
      questionId: ESTATE_CAPACITY_READBACK_QUESTION_ID,
      prompt: capacityPrompt(company),
      spoken: capacityReadBack(capacity, {
        company,
        limitedMode:
          realmOf(opts.realm) === SANDBOX_REALM ? { limitUsdCents: opts.perTransactionLimitUsdCents ?? null } : null,
      }),
      synthetic: true,
    });
  }
  return lines;
}

/**
 * REOPEN THE INTERVIEW TO FIX IT (spec 33, count 4) — NO INTERVIEW STATE IS A
 * DEAD END.
 *
 * An interview that has been confirmed and compiled and whose WRITE FAILED
 * stands in a state where every action refuses: it is past the read-back so
 * nothing may be answered, past the confirm so it may not be deleted, and its
 * compile will fail again the same way until an answer changes. On 26 August
 * 2026 the estate of a client company was returned to `in_progress` by hand, on the
 * founder's word, with a database statement. This is that act, with a control on
 * it and a name.
 *
 * WHAT IT KEEPS, and why each thing:
 *   - EVERY ANSWER. Answers are append-only and none is touched; the person
 *     changes the one that contradicts and walks forward again.
 *   - THE WRITE RECEIPT. It is what makes the retry idempotent: the next write
 *     resumes at the step that failed instead of opening a second account or
 *     drawing up a second roster.
 *   - THE STORED FAILURE. The row is the only witness to what happened, and a
 *     reopen is not a repair — it is permission to try again. The next completed
 *     write clears it (`save({ error: null })`); nothing else does.
 *   - THE CONFIRMING CREDENTIAL. The authoring act HAPPENED, and the record says
 *     so for ever; confirming again appends a second act, it does not replace the
 *     first. It is also what keeps the delete button refusing (see
 *     `abandonInterview`).
 */
export async function reopenInterview(
  odb: OnboardingDb,
  interviewId: string,
): Promise<InterviewRow> {
  const iv = await loadInterview(odb, interviewId);
  // AND ONE WHOSE LIST WAITS FOR APPROVALS (spec 109): its write has not
  // completed either, and an author who changes the list's name or mode moves
  // the ceremony; one who answers `none` closes it. The receipt is kept, so the
  // account already opened is never opened twice.
  // AND ONE WHOSE CHANGE WAITS FOR ITS QUORUM (Spec AER360-118): its write has
  // not run at all, and an author who reopens it is changing the answers the
  // approvers were asked to agree to — the route voids the change
  // (`onboarding.change_withdrawn`), and a fresh confirm opens a fresh one.
  if (!['confirmed', 'compiled', 'awaiting_approvals', 'awaiting_change_approvals'].includes(iv.state)) {
    throw RefusalError.of('INTERVIEW_NOT_OPEN', {
      detail: {
        state: iv.state,
        cause:
          iv.state === 'written'
            ? 'this interview is written; a written charter is amended by a new interview, never by reopening this one'
            : 'only a confirmed or compiled interview whose write has not completed can be reopened',
      },
    });
  }
  const [updated] = await odb
    .update(interviews)
    .set({ state: 'in_progress', updatedAt: new Date() })
    .where(eq(interviews.id, interviewId))
    .returning();
  if (!updated) throw RefusalError.of('INTERVIEW_NOT_FOUND');
  return updated;
}

/**
 * CONFIRM: the authoring act, recorded under the confirming credential.
 *
 * The sandbox judges no figure here any more (Spec AER360-CAT-16, ruling five):
 * a figure above the allowance is the client's production figure, recorded,
 * and the realm's law is held at the run's review and on the signing entries.
 */
export async function confirmInterview(
  odb: OnboardingDb,
  interviewId: string,
  credentialId: string,
): Promise<InterviewRow> {
  const iv = await loadInterview(odb, interviewId);
  if (iv.state !== 'at_read_back') {
    /* THE ROAD OUT OF A STALE PAGE (spec 40, count 4; the architect's amendment
     * of 27 August 2026). This refusal said "confirm happens at the read-back"
     * and stopped — true, and the person was left on a dead page. Twice, on one
     * walk. It now names the road as well as the fact, and carries the road
     * structurally so the screen can offer the door beside the sentence.
     *
     * ONLY WHERE THERE IS AN INTERVIEW TO CONTINUE. `in_progress` is the state
     * this happens in: the interview was reopened while the browser was looking
     * at an old read-back. The other states are not dead ends either — each has
     * its own page and its own control on this screen already (spec 33, count 4:
     * Reopen for a confirmed or compiled interview whose write failed, and a
     * plain statement for a written or abandoned one) — and calling those roads
     * "continue the interview" would be the wrong words for them. */
    if (iv.state === 'in_progress') {
      throw new RefusalError(confirmNotAtReadBackRefusal(interviewId, iv.state));
    }
    /* AND THE OTHER STALE READ-BACK (spec 56, count 4). The AEREDIUM CFO's
     * confirm SUCCEEDED; the compile that followed refused, his browser stayed on
     * the read-back it had, and pressing confirm again answered "confirm happens
     * at the read-back" — true of the state machine, and false to what he had
     * just done. A person whose authoring act stands is not told to perform it;
     * they are told it stands and what remains, and the page this refusal's state
     * puts them on offers both doors to it. */
    if (
      iv.state === 'confirmed' ||
      iv.state === 'compiled' ||
      iv.state === 'awaiting_approvals' ||
      iv.state === 'awaiting_change_approvals'
    ) {
      // `awaiting_approvals` too (spec 109): the authoring act stands, and what
      // remains is the write — waiting on the approvers, on that state's own page.
      // And `awaiting_change_approvals` (Spec AER360-118): the change waits for
      // the people the charter names, in the Approver inbox.
      throw new RefusalError(confirmAlreadyConfirmedRefusal(iv.state));
    }
    throw RefusalError.of('INTERVIEW_NOT_OPEN', { detail: { state: iv.state, cause: 'confirm happens at the read-back' } });
  }
  // "Never allowed to confirm a charter that cannot be written" (spec 33, count
  // 2). The state machine already makes this unreachable — nothing reaches
  // `at_read_back` over a contradiction — and it is checked anyway, because this
  // is the authoring act and the belt costs one query. The roster check speaks
  // first, for the reason the read-back gives (spec 89, count 2): the confirm
  // refuses what the read-back refused, in the same words.
  const standing = latestAnswers(await loadAnswers(odb, interviewId));
  assertGovernanceQuorumsMeetRosters(iv.interviewType as InterviewType, standing);
  assertNoStandingViolation(iv.interviewType as InterviewType, standing);
  assertSigningTiersConsistent(iv.interviewType as InterviewType, iv.catalogVersion, standing);
  // FIGURES IN ORDER (Spec AER360-117), AND THE LOWER LIMITS ANSWERED (Spec
  // AER360-CAT-16): the read-back refused them first; the confirm refuses them
  // again, in the same words, because this is the authoring act — an answer
  // carried from a written charter, or a company charter written since the
  // read-back, included. The sandbox refuses no figure here (ruling five).
  const catalogRows = await loadCatalog(odb, iv);
  const asked = askedAnswers(catalogRows, standing);
  assertFiguresInOrder(iv.interviewType as InterviewType, asked, await companyFiguresFor(odb, iv));
  assertLowerLimitsAnswered(iv, catalogRows, standing);
  // THE DEPARTMENTS CHAPTER, JUDGED AGAIN (Spec AER360-DEPT-1): a department
  // struck from the list or a person added to the census since their pages
  // were answered is refused here, in the page's own words.
  assertDepartmentChapterConsistent(iv.interviewType, standing);
  const [updated] = await odb
    .update(interviews)
    .set({ state: 'confirmed', confirmedByCredentialId: credentialId, confirmedAt: new Date(), updatedAt: new Date() })
    .where(eq(interviews.id, interviewId))
    .returning();
  if (!updated) throw RefusalError.of('INTERVIEW_NOT_FOUND');
  return updated;
}
