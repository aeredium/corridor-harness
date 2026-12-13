/**
 * THE FIRST ROAD (spec 25; the founder's walk of 24 August 2026).
 *
 * "When I opened it, it came straight onto the agents… it should start, if you
 * have not onboarded yet, on the onboarding side and the policy questionnaire.
 * That's the very first step, and then there should be a wizard that takes you
 * from there to the next step. Now it takes you randomly to some place. That's
 * not right."
 *
 * ─── WHY THE TABLE LIVES HERE ────────────────────────────────────────────────
 *
 * Spec 25: "The stages' names come from one shared table (the standings pattern —
 * packages/shared), so the wizard, the journey endpoint, and any email or guide
 * that names a step can never disagree."
 *
 * Three surfaces name a stage today — `GET /v1/journey`, the journey bar, and the
 * next-step note on a stage's own screen — and a fourth (an email, a guide) will.
 * A person told "Step 2 of N — Create the first wallet account" by the bar and
 * "step 2: open an account" by an email has been told two things, and one of them
 * is wrong. So the number, the name, the one-sentence meaning and the route ALL
 * live here, once, and no surface writes its own. This is the same law
 * `standings.ts` and `whenInWords` already follow.
 *
 * ─── WHAT THIS MODULE DELIBERATELY DOES NOT KNOW ─────────────────────────────
 *
 * It holds no facts about any estate. Which stage an estate STANDS at is computed
 * on the server from rows the server already holds (`services/journey.ts`), and
 * this table is only the vocabulary that answer is spoken in. It holds no
 * drawing: the road mark is presentation and belongs to the web app.
 *
 * ─── THE COUNT OF THE STAGES IS SPOKEN, NEVER WRITTEN ────────────────────────
 *
 * The bar says "Step 2 of" however many stages the table below holds. That
 * count is `JOURNEY_STAGES.length`, never a literal beside it: a road that
 * gained or lost a stage while a surface still said the old count would be a
 * lie told in the one place a person is counting on. Spec AER360-ONE-1b took
 * two stages out of the table and no surface had a figure to correct.
 *
 * ─── THE ROAD AS THE OWNER RULED IT (Spec AER360-ONE-1b, item 6) ─────────────
 *
 * The owner, 15 and 16 November 2026: "we're starting everybody on a limit
 * basis so that we can onboard them, and then going to live simply means that
 * we remove the limit." "There is one more rule: for us to remove the limit,
 * they need to perform a KYC." "Two conditions for a client to go live: 1. They
 * do a KYC. 2. We remove the $2."
 *
 * So the road is what the client does — the Policy Interview, the first wallet
 * account, working within the limit, the estate's identity verification — and
 * then live, which comes when the owner removes the limit. UNTIL THAT SPEC THE
 * ROAD HAD SEVEN STAGES, and two of them were an officer's: the acceptance
 * rehearsal (fourth) and the transit ceremony (sixth). Both stood between a
 * client and live, and one estate stood at the rehearsal with nothing that it,
 * or an officer, could do to leave it. NO STAGE OF THIS ROAD WAITS ON AN
 * ACCEPTANCE REHEARSAL OR ON A CEREMONY BY AN OFFICER. The rehearsal and the
 * transit stand in the repository, unused by the road; they are no stage of it.
 */
import type { Realm } from './realm.js';

/** The stages of the road, by name, in the order they are walked. */
export type JourneyStageId =
  | 'policy_interview'
  | 'first_wallet_account'
  | 'working_the_sandbox'
  | 'identity_verification'
  | 'live';

/**
 * WHOSE HAND MOVES THE STAGE FORWARD.
 *
 * `estate`   — the client acts, and `route` is the screen they act on.
 * `aeredium` — AEREDIUM acts, and there is no client screen for it at all. One
 *              stage carries it, the last: an estate whose identity is verified
 *              is live when AEREDIUM's owner removes its limit, by his own road
 *              (`set-estate-limit`), and by nothing the client presses.
 *
 * This is recorded rather than left implicit because the wizard must not send a
 * person to a screen where nothing they can do is waiting. That stage's
 * `meaning` says who acts, in words, so a person is never left looking for work
 * that is not theirs. (Until Spec AER360-ONE-1b the second hand was `officer`,
 * and two stages carried it: the acceptance rehearsal and the transit
 * ceremony. No stage is an officer's any more.)
 */
export type JourneyHand = 'estate' | 'aeredium';

export interface JourneyStage {
  /** 1-based, and it is the number a person reads: "Step 2 of N". */
  readonly number: number;
  readonly id: JourneyStageId;
  /** The name in plain words, as every surface says it. */
  readonly name: string;
  /** The stage's one-sentence meaning — what it is for, and who acts. */
  readonly meaning: string;
  /** The route that CONTINUES this stage. Never a dead end. */
  readonly route: string;
  readonly hand: JourneyHand;
}

/**
 * THE ROAD, as the owner ruled it (Spec AER360-ONE-1b): what the client does,
 * and then live.
 *
 * `route` for the last stage is the estate's own home (`/`) and not a screen
 * that does not exist. See `JourneyHand`: the wizard recommends and never traps,
 * so its one link always lands somewhere real, and the meaning says plainly that
 * this step is AEREDIUM's to take.
 *
 * THE LAST STAGE'S MEANING IS TRUE ON BOTH SIDES OF IT. An estate whose identity
 * is verified stands AT the last stage until the owner removes its limit, and
 * the bar says the stage's meaning to it; an estate that is live has passed it.
 * So the sentence says when an estate is live, and is false of neither.
 */
export const JOURNEY_STAGES: readonly JourneyStage[] = Object.freeze([
  {
    number: 1,
    id: 'policy_interview',
    name: 'Run the Policy Interview',
    meaning:
      'Policy is authored by answering questions, one page at a time, and confirmed under your own passkey — until the charter exists the estate has no rules to pay by.',
    route: '/onboarding',
    hand: 'estate',
  },
  {
    number: 2,
    id: 'first_wallet_account',
    name: 'Create the first wallet account',
    meaning:
      'The estate’s first wallet account is born from the Account Creation Interview: its purpose, its ceiling, and the networks it may travel.',
    route: '/onboarding',
    hand: 'estate',
  },
  {
    number: 3,
    id: 'working_the_sandbox',
    // SPEC AER360-ONE-1b: "Work the sandbox" until that spec. What makes it a
    // sandbox, in the owner's words, is "the limited amount of money that we
    // are permitting to transfer while the client has not onboarded", so the
    // stage is named for the limit. The id is unchanged: it names no surface.
    name: 'Work within your estate’s limit',
    meaning:
      // SPEC AER360-117: on Group 100 the sandbox moves real money, so this
      // stage no longer says "nothing can be lost". SPEC AER360-ONE-1b: and it
      // says what bounds it, the estate's own limit, naming no figure because
      // the figure is the estate's and the review names it.
      // SPEC AER360-PLAIN-2: the state is named limited mode, and by no other word.
      'Add the payees you pay, enter payments, and walk them through approval — the estate’s daily work, with real money: while your estate is in limited mode, one transaction may not exceed your estate’s limit, which is enough to prove every rule of your charter.',
    route: '/payees',
    hand: 'estate',
  },
  {
    number: 4,
    id: 'identity_verification',
    name: 'Verify the estate’s identity',
    meaning:
      // SPEC AER360-ONE-1b: "the step of the ceremony you perform yourself"
      // until that spec. There is no ceremony: the checks are the client's
      // condition of going live, and the owner's removal of the limit is the
      // other.
      'The move to production mode asks for two identity checks — the responsible person and the company — and they are yours to make; once both are on record, AEREDIUM removes your estate’s limit.',
    route: '/identity',
    hand: 'estate',
  },
  {
    number: 5,
    id: 'live',
    // SPEC AER360-PLAIN-2: named "Live" until that spec. The id is unchanged.
    name: 'Production mode',
    meaning:
      'Your estate is in production mode once AEREDIUM removes its limit, which it does once your estate’s identity is verified: from then a transaction may be any amount your charter allows, with nothing further from you, and every figure from limited mode stays marked as one.',
    route: '/',
    hand: 'aeredium',
  },
]);

/** How many stages the road has. Spoken, never written as a literal beside it. */
export const JOURNEY_STAGE_COUNT = JOURNEY_STAGES.length;

/** The first and last stage numbers, for the arithmetic that walks the road. */
export const FIRST_JOURNEY_STAGE = 1;
export const LAST_JOURNEY_STAGE = JOURNEY_STAGE_COUNT;

/**
 * A stage by its number.
 *
 * Thrown rather than defaulted, for the reason `standingById` throws: a stage
 * that silently became another stage would send a person down the wrong road and
 * say nothing about it.
 */
export function journeyStage(number: number): JourneyStage {
  const found = JOURNEY_STAGES.find((s) => s.number === number);
  if (!found) throw new Error(`no journey stage numbered ${number}`);
  return found;
}

/** A stage by its id. */
export function journeyStageById(id: JourneyStageId): JourneyStage {
  const found = JOURNEY_STAGES.find((s) => s.id === id);
  if (!found) throw new Error(`no journey stage named ${id}`);
  return found;
}

/**
 * "Step 2 of N — Create the first wallet account" — the bar's own sentence, where N is
 * the count the stage table holds (spec 25 quoted it with the count of its day).
 *
 * THIS IS THE ACCESSIBLE TEXT OF THE JOURNEY BAR, and it is a whole phrase for
 * that reason: the founder reads this product by ear, and "2", the count and a name
 * announced as three fragments beside each other is not a sentence anybody can
 * act on. The em dash reads as a pause.
 */
export function journeyStepLabel(number: number): string {
  return `Step ${number} of ${JOURNEY_STAGE_COUNT} — ${journeyStage(number).name}`;
}

/**
 * THE BAR AT HOME — "Step 1 of N — Run the Policy Interview. You are here."
 *
 * Spec 34, count 1, on a named person's second report from a client company's walk (the
 * first real client walk): "When starting the onboarding process, there is a
 * header with text that is redundant to the actual page text… It also has a
 * button ('Continue') — which is inactive (i.e. pressing it does nothing)."
 *
 * Both observations are one cause. The bar and the screen read from the SAME
 * table on purpose (see the top of this file), so on the stage's OWN screen the
 * meaning sentence is said twice; and the bar's one link points at the route the
 * person is already standing on, which is a control that does nothing.
 *
 * So on the stage's own route the bar collapses to THIS sentence: the step, its
 * name, and where the person is. No meaning sentence — the page below carries it,
 * once — and no Continue, because a control that cannot act may not be offered.
 *
 * ONE EXEMPTION, and it is the meaning sentence's half only: a stage whose route
 * is the estate home has no screen of its own to carry the meaning, so it keeps
 * it. See `journeyAtHomeKeepsMeaning` — the architect's ruling of 27 August 2026.
 * Continue goes in every at-home case, exempted or not.
 *
 * IT IS ONE SENTENCE, for the reason `journeyStepLabel` is one: the founder reads
 * this product by ear, and the whole phrase is what a screen reader announces.
 * "You are here." is the half that says why there is no link.
 */
export function journeyAtHomeLabel(number: number): string {
  return `${journeyStepLabel(number)}. You are here.`;
}

/**
 * THE ESTATE'S OWN HOME — where a stage with no screen of its own sends a person.
 *
 * Named rather than written as `'/'` in three places: it is the route the last
 * stage, AEREDIUM's, carries (see `JOURNEY_STAGES`), and the one the exemption
 * below turns on.
 */
export const ESTATE_HOME_ROUTE = '/';

/**
 * DOES THE AT-HOME FORM KEEP ITS MEANING SENTENCE? — the architect's exemption of
 * 27 August 2026.
 *
 * The at-home form drops the meaning sentence for ONE reason: the page below is
 * already saying it, and a client should not hear the same sentence twice. That
 * reason is true of a stage with a screen of its own — the Policy Interview says
 * what the Policy Interview is for — and it is FALSE of a stage whose route is
 * the estate's home. The last stage is AEREDIUM's (until Spec AER360-ONE-1b the
 * fourth and sixth were an officer's); it has no client screen at all, so its
 * `route` is the home, and the home carries no word about when the limit is
 * removed. Dropping the meaning there would not cure double speech; it would
 * delete the only sentence saying whose step this is and that nothing about it
 * is the client's to do.
 *
 * The architect's ruling, therefore: on a stage whose route is the estate home
 * the at-home form KEEPS its meaning sentence, and STILL offers no Continue —
 * because a link from a screen to itself cannot act, and that half of the cure
 * has nothing to do with double speech.
 *
 * It turns on the ROUTE and not on the hand. `hand` says who acts; this question
 * is about what the screen underneath the bar already says, and the answer to
 * that is the route. A stage that grew a screen of its own tomorrow would need no
 * change here, and an eighth stage landing on the home would be right by default.
 */
export function journeyAtHomeKeepsMeaning(stageRoute: string): boolean {
  return stageRoute === ESTATE_HOME_ROUTE;
}

/**
 * IS THE BAR AT HOME — is the route being looked at the current stage's own
 * route?
 *
 * ONE ANSWER, HERE, because two surfaces ask it: the bar renders its at-home
 * form on this, and the tests assert both forms against it. A comparison written
 * in the component would be a second opinion about what "the stage's own screen"
 * means, and the first time the two disagreed the founder would meet either a
 * dead Continue again or a bar that had gone silent on a screen it was needed on.
 *
 * A TRAILING SLASH IS THE SAME SCREEN. `/onboarding/` and `/onboarding` are one
 * route to everybody except a string comparison, and the person standing on the
 * second of them is just as much at home as the person standing on the first.
 * The root is left as itself: `/` has no trailing slash to trim.
 *
 * Nothing else is normalised. A query string or a fragment is part of a route
 * somebody chose, and this function is deliberately given a PATH — see the bar,
 * which hands it `location.pathname` and never the whole URL.
 */
export function journeyBarIsAtHome(stageRoute: string, currentPath: string): boolean {
  const trim = (path: string): string =>
    path.length > 1 && path.endsWith('/') ? path.slice(0, -1) : path;
  return trim(stageRoute) === trim(currentPath);
}

/**
 * The name of the journey bar's navigation landmark.
 *
 * A landmark, and therefore named: it is announced after the banner and a person
 * navigating by landmark needs to know which one they have reached.
 */
export const JOURNEY_BAR_LABEL = 'Your journey';

/** The one word the bar's link says. Spec 25: "one link — 'Continue'". */
export const JOURNEY_CONTINUE = 'Continue';

/**
 * THE QUIET NOTE A LIVE ESTATE READS instead of a wizard (spec 25: "Post-live,
 * the default landing is the workspace home, and the wizard retires to a quiet
 * 'estate: live' note").
 *
 * It is a note and not a step: no number, no count, no Continue. A live estate
 * has arrived, and a bar still counting steps at it would be the nagging spec 25
 * removes for the viewer.
 */
export const JOURNEY_LIVE_NOTE = 'Estate: in production mode.';

/**
 * A STAGE'S ID, AS IT IS HANDED TO CLAUDE TO SAY (Spec AER360-PLAIN-2, item
 * 1). The ids are stored names: the endpoint answers them, the screens key on
 * them, and they are not renamed. Two of them carry a word a person is no
 * longer told, so where an id is put in front of a person or handed to Claude
 * it is said under the name here, and every other id as it is.
 */
export const JOURNEY_STAGE_IDS_SHOWN_UNDER_ANOTHER_NAME: Readonly<Partial<Record<JourneyStageId, string>>> = Object.freeze({
  working_the_sandbox: 'working_within_the_limit',
  live: 'production_mode',
});

export function journeyStageIdShown(id: string): string {
  return (JOURNEY_STAGE_IDS_SHOWN_UNDER_ANOTHER_NAME as Readonly<Record<string, string | undefined>>)[id] ?? id;
}

/**
 * WHICH ROAD A CALLER IS ON — the standing-aware half of spec 25.
 *
 * "The journey is the AUTHOR's road. A viewer/Overseer lands on the registers
 * their sight allows with no wizard nagging them to author what they cannot; an
 * agent operator lands on their own agent, as law 1 already scopes them."
 *
 *   wizard    — an author of a pre-live estate. The bar walks with them.
 *   registers — a caller who cannot author: no bar, and the landing is the
 *               registers their sight allows.
 *   agent     — an agent operator (spec 11 law 1, the level-4 clause). Their
 *               landing is their own agent and the estate's road is not theirs.
 *   live      — the estate has arrived. The quiet note, and the workspace home.
 */
export type JourneyRoad = 'wizard' | 'registers' | 'agent' | 'live';

/** Whether this road shows the wizard at all. */
export function roadShowsWizard(road: JourneyRoad): boolean {
  return road === 'wizard';
}

/** One stage, as the endpoint answers it. */
export interface JourneyStageView {
  number: number;
  id: JourneyStageId;
  name: string;
  meaning: string;
  /** Done or not — this stage's OWN fact, reported verbatim. */
  done: boolean;
  /** Whether the estate stands here now. Exactly one stage carries it. */
  current: boolean;
  /** The route that continues it. */
  route: string;
  hand: JourneyHand;
  /**
   * ONE SENTENCE THE BAR SAYS IN PLACE OF THE STAGE'S MEANING, where the
   * estate's own rows give the server one to say; null otherwise, and then the
   * meaning stands. Absent on a view an older server sent.
   *
   * SINCE SPEC AER360-ONE-1b it is carried by one stage, the identity
   * verification, and only for an estate that STOOD AT THE ACCEPTANCE REHEARSAL
   * on the road as it was before that spec: its page tells its founder, in one
   * sentence, that it stands at the identity verification now, with the way to
   * the Identity room (`JOURNEY_STOOD_AT_REHEARSAL_SENTENCE`).
   *
   * (Spec AER360-REHEARSAL-COURIER-1 introduced the field for the acceptance
   * rehearsal's stage, to say the one finding of a standing report that was
   * the client's to act on. That stage is no stage of the road any more; the
   * sentence it said is still composed for the officer's own read of a
   * rehearsal, by `journeyYoursSentence` below.)
   */
  yours?: string | null;
}

/**
 * WHAT THE PAGE OF AN ESTATE THAT STOOD AT THE ACCEPTANCE REHEARSAL SAYS (Spec
 * AER360-ONE-1b, item 6): one sentence, said by the bar in the place of the
 * identity stage's meaning, with the way to the Identity room — which is the
 * stage's own route, so the bar's one link beside the sentence goes there. The
 * owner ruled on 15 November 2026 that going live is the removal of the limit,
 * and no rehearsal stands between a client and it.
 */
export const JOURNEY_STOOD_AT_REHEARSAL_SENTENCE =
  'Your estate stands at the identity verification: nothing waits on an acceptance rehearsal any more, and the two checks, of the responsible person and of the company, are yours to make in the Identity room.';

/** The words that were put before the client's own act at the acceptance rehearsal, kept for the officer's read of a rehearsal. */
export const JOURNEY_YOURS_LEAD = 'One thing here is yours to do.';

/**
 * THE SENTENCE A REHEARSAL'S STANDING REPORT YIELDS WHEN A FINDING NEEDS THE
 * CLIENT'S HAND: the lead, then each act the report names, each a whole
 * sentence. Null where there is none. Read by the officer's rehearsal surface
 * (`services/rehearsal.ts`); since Spec AER360-ONE-1b no stage of the road
 * says it, because the rehearsal is no stage of the road.
 */
export function journeyYoursSentence(acts: readonly string[]): string | null {
  const said = acts.map((act) => act.trim()).filter((act) => act !== '');
  if (said.length === 0) return null;
  return `${JOURNEY_YOURS_LEAD} ${said.join(' ')}`;
}

/**
 * WHAT THE BAR SAYS BENEATH THE STEP: the client's own act where the stage
 * carries one, else the stage's meaning. One reader, so the bar and the
 * next-step card cannot say two things.
 */
export function journeyStageSays(stage: Pick<JourneyStageView, 'meaning' | 'yours'>): string {
  const yours = stage.yours?.trim();
  return yours ? yours : stage.meaning;
}

/**
 * `GET /v1/journey` — the whole answer.
 *
 * FACTS ONLY. Every `done` is a row the server already holds, and nothing here is
 * cached: the estate's stage is recomputed on every ask, because a cached stage
 * is a stage a fact can contradict.
 */
export interface JourneyView {
  road: JourneyRoad;
  realm: Realm;
  /** Whether the estate is live. The last stage's own fact. */
  live: boolean;
  /**
   * The stage the estate stands at, by its number — or NULL for a caller the estate's
   * road is not (an agent operator, whose sight law 1 confines to their own
   * accounts). Null is fail-closed and it is not "unknown": it means this caller
   * is not being told the estate's stage, which is different from there being
   * none.
   */
  currentStage: number | null;
  /** `JOURNEY_STAGE_COUNT`, on the wire, so a client never hardcodes the count. */
  stageCount: number;
  /**
   * WHERE A DEFAULT ENTRY LANDS FOR THIS CALLER — the landing law, decided by the
   * server because the client has no honest way to guess it.
   */
  landingRoute: string;
  /** The road, stage by stage. Empty for a caller who is not shown it. */
  stages: readonly JourneyStageView[];
}

/**
 * The stage an answer says is current, or null.
 *
 * This is ALSO what the next-step note reads. A screen that has just completed
 * its stage re-asks the endpoint, and the fresh answer's current stage IS the
 * next step — "The charter is authored. Next: create the first wallet account."
 * There is deliberately no separate "next" accessor: a second way to compute the
 * step a person is being sent to is a second answer that can disagree.
 */
export function currentJourneyStage(view: JourneyView): JourneyStageView | null {
  return view.stages.find((s) => s.current) ?? null;
}
