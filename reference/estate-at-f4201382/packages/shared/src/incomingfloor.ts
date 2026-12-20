/**
 * THE FLOOR BELOW WHICH AN ARRIVING TRANSFER IS SET ASIDE IS THE CLIENT'S OWN
 * ANSWER (Spec AER360-FLOOR-1): the question, and what every page says of it.
 *
 * The owner's list of 10 December 2026, its first item: "one rule for each
 * incoming transfer: a token the estate lists, above a small floor, is shown
 * as a deposit; anything else goes to a Spam list." And his standing law, said
 * again on 18 December 2026: "You cannot hard-code any number. The question is
 * in the policy ... The customer decides the policy, and we do what the policy
 * says."
 *
 * So the floor is a question of the Policy Interview (C20, catalog version
 * 25), answered with nothing or with one amount in US dollars, the unit every
 * estate's books are kept in. NO FIGURE IS HERE: no default, no suggestion,
 * no amount in any sentence. Every amount a sentence below says is handed to
 * it, and comes from an estate's own charter or its own valuation.
 *
 * ONE HOME FOR THE WORDS, so the question's page, the charter's read-back,
 * the Incoming transfers page, a row of it and the manual cannot come to say
 * one floor two ways.
 *
 * WHAT IS SO, AND IS SAID:
 *
 *   NO ANSWER, OR NONE, IS NO FLOOR. Every arriving transfer of a digital
 *   asset the estate lists is recorded as a transfer in, as before this spec.
 *
 *   A FLOOR JUDGES A TRANSFER ONCE, when it is recorded, by the charter in
 *   force then, and what it was judged by is kept: the floor, the worth, and
 *   the date of the valuation. A floor changed later judges what arrives
 *   later.
 *
 *   NOT KNOWN IS NEVER SPAM. Where no worth can be had, or the charter cannot
 *   be read, the floor is not applied, the transfer stands in Arrived, and
 *   its row says which of those happened.
 *
 *   A BALANCE IS WHAT THE NETWORK SHOWS. A transfer set aside by the floor
 *   is of a digital asset the estate lists: its amount is in the wallet, and
 *   in the wallet's balance, whatever the transfer is called. No sentence
 *   here says otherwise.
 *
 * Imports the one way a figure in US cents is said, and nothing else.
 */
import { usdCentsSaid } from './money.js';

/* ─── the question ──────────────────────────────────────────────────────── */

/** The question's id: the next number Part C of the Policy Interview has never used. */
export const INCOMING_FLOOR_QUESTION_ID = 'C20';

/** The question's own sentence, as it stands on its page. */
export const INCOMING_FLOOR_PROMPT =
  'Should small arriving amounts of the digital assets your estate lists be set aside as spam and, if so, below what amount?';

/** Behind "Help with this", a paragraph each. No amount is named in any of them. */
export const INCOMING_FLOOR_HELP: readonly string[] = Object.freeze([
  'Anybody can send a very small amount of a digital asset to any address. Your answer decides what your estate calls such an arrival: a transfer in, or spam.',
  'Leave the field empty and no floor is set: every arriving transfer of a digital asset your estate lists is recorded as a transfer in, however small. That is also what stands for an estate that was never asked this.',
  'Write an amount and it is your estate’s floor. An arriving transfer of a digital asset your estate lists whose worth, when it is recorded, is below your floor stands in the Spam list of the Incoming transfers page and is not recorded as a transfer in. One whose worth is at your floor, or above it, is recorded as a transfer in.',
  'The worth is taken by the valuation your books use. Where no worth can be had for a transfer when it is recorded, it is not set aside: it is recorded as a transfer in, and its row says that the floor was not applied to it.',
  'Setting a transfer aside changes no balance. The digital assets are in your wallet whatever the transfer is called, and a balance shows what the network shows. A person who enters or approves payments can move a transfer out of Spam, or into it, on the Incoming transfers page, and that is recorded.',
  'A transfer is judged once, when it is recorded, by the charter in force then. Changing this answer later judges what arrives later, and nothing already recorded is called anew.',
]);

/** Beside the field, outside the help: what an empty field and a zero do here. */
export const INCOMING_FLOOR_FIGURE_INSTRUCTION =
  'Left blank, no floor is set and no arriving transfer is set aside for its amount. A zero is not a floor: leave the field empty for none, or write an amount above zero.';

/** The page's refusal of a zero, before it can be recorded. */
export const INCOMING_FLOOR_ZERO_REFUSED =
  'A floor of zero would set nothing aside, so it is not taken as a floor. Leave the field empty to set no floor, or write an amount above zero.';

/**
 * HOW WIDE AN AMOUNT THE RECORD HOLDS (the security reading of pull request
 * 186 at f2f3389, finding 1). The floor a transfer was judged by is kept
 * beside it in a column of this many digits and no more
 * (`incoming_transfer_floor_calls.floor_usd_cents`, `numeric(78, 0)`, the
 * width every amount of the server's is kept at). Until that reading any
 * digits above zero were taken as a floor at the page, by the compiler and
 * by the reader of the charter in force; a floor of one digit more reached
 * the insert of the call, which runs on the watcher's own write, and the
 * database refused it: the write failed, the watcher's place did not move,
 * and every later pass failed the same way, for every estate on that
 * network, until the charter was changed.
 *
 * THIS IS THE WIDTH OF A COLUMN AND NO FIGURE OF POLICY. It is no floor, no
 * default and no suggestion, and it chooses nobody's amount: it says only
 * which strings of digits are an amount the record can keep. The server's
 * suite holds it to the column's own declared width.
 */
export const INCOMING_FLOOR_CENTS_DIGITS_HELD = 78;

/**
 * Whether an amount in US cents, written in digits, is one the record holds:
 * it has no more digits than the column, the zeros written before it not
 * counted. One home for the test, so the page, the compiler and the reader
 * of the charter in force cannot come to hold a floor to three widths.
 */
export function incomingFloorCentsHeld(cents: string): boolean {
  let zeros = 0;
  while (zeros < cents.length && cents.charAt(zeros) === '0') zeros += 1;
  return cents.length - zeros <= INCOMING_FLOOR_CENTS_DIGITS_HELD;
}

/** The page's refusal of an amount with more digits than the record holds, before it can be recorded. It names no amount. */
export const INCOMING_FLOOR_TOO_LONG_REFUSED =
  'An amount this long cannot be kept as a floor, so it is not taken. Write a shorter amount, or leave the field empty to set no floor.';

/* ─── the read-back ─────────────────────────────────────────────────────── */

/** The read-back of the question left empty. */
export const INCOMING_FLOOR_NONE_READ_BACK =
  'Left empty: no floor is set. Every arriving transfer of a digital asset this estate lists is recorded as a transfer in, however small.';

/** The read-back of an amount: `figure` is the amount as the read-back speaks every figure. */
export function incomingFloorReadBack(figure: string): string {
  return (
    `${figure}. An arriving transfer of a digital asset this estate lists whose worth, when it is recorded, is below this amount ` +
    'stands in the Spam list of the Incoming transfers page and is not recorded as a transfer in; one at this amount or above it is recorded as a transfer in. ' +
    'Where no worth can be had for a transfer, it is not set aside.'
  );
}

/* ─── what a transfer was judged by ─────────────────────────────────────── */

/**
 * How one transfer was called when it was recorded.
 * `none_set`: the charter in force held no floor, so none judged it.
 * `below`: its worth was below the floor: Spam, and no transfer in.
 * `at_or_above`: its worth was at the floor or above it: a transfer in.
 * `not_applied`: a floor could not be applied, and `why` says which thing
 *   happened: a transfer in, as with no floor.
 */
export const INCOMING_FLOOR_CALLS = ['none_set', 'below', 'at_or_above', 'not_applied'] as const;
export type IncomingFloorCall = (typeof INCOMING_FLOOR_CALLS)[number];

/**
 * WHY A FLOOR WAS NOT APPLIED, one of a closed list. The first two are the
 * estate's own valuation refusing to say a worth; the rest are the estate's
 * charter not being read when the transfer was recorded.
 */
export const INCOMING_FLOOR_NOT_APPLIED_WHYS = [
  'worth_no_rate',
  'worth_rate_too_old',
  'charter_unreachable',
  'charter_refused',
  'charter_answered_with_an_error',
  'charter_malformed',
  'charter_not_known',
] as const;
export type IncomingFloorNotAppliedWhy = (typeof INCOMING_FLOOR_NOT_APPLIED_WHYS)[number];

/** What happened, in words, for each reason a floor was not applied. */
export const INCOMING_FLOOR_NOT_APPLIED_SAID: Readonly<Record<IncomingFloorNotAppliedWhy, string>> = Object.freeze({
  worth_no_rate: 'this estate’s valuation refused to say its worth: it held no rate for this digital asset',
  worth_rate_too_old: 'this estate’s valuation refused to say its worth: the newest rate it held for this digital asset was too old to value with',
  charter_unreachable: 'this estate’s charter could not be read: the store that keeps it could not be reached',
  charter_refused: 'this estate’s charter could not be read: the store that keeps it refused the read',
  charter_answered_with_an_error: 'this estate’s charter could not be read: the store that keeps it answered with an error',
  charter_malformed: 'this estate’s charter could not be read: what it holds for its floor is malformed and is no amount',
  charter_not_known: 'this estate’s charter could not be read, in a way AER 360 has no name for',
});

/** What a transfer was judged by, as its row keeps it and the page is handed it. */
export interface IncomingTransferFloorView {
  call: IncomingFloorCall;
  /** The floor of the charter in force when the transfer was recorded, in US cents; null where none was set or the charter was not read. */
  floorUsdCents: string | null;
  /** The transfer's worth by the estate's valuation then, in US cents; null where none was taken or none could be had. */
  worthUsdCents: string | null;
  /** The date of the valuation: when the rate it used was observed. Null where there was no worth. */
  valuedAt: string | null;
  /** Why a floor was not applied; null for every other call. */
  why: IncomingFloorNotAppliedWhy | null;
  /** When it was judged. */
  judgedAt: string;
}

/** A worth as it is said: the valuation gives whole cents, and less than one is said as that. */
export function worthSaid(usdCents: string): string {
  return /^0+$/.test(usdCents) ? 'less than one US cent' : usdCentsSaid(usdCents);
}

/** A date as a sentence says it: the day and the minute, in UTC. */
export function floorDateSaid(iso: string): string {
  const at = new Date(iso);
  if (Number.isNaN(at.getTime())) return iso;
  const months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const two = (n: number): string => String(n).padStart(2, '0');
  return `${at.getUTCDate()} ${months[at.getUTCMonth()] ?? ''} ${at.getUTCFullYear()}, ${two(at.getUTCHours())}:${two(at.getUTCMinutes())} UTC`;
}

/** The worth and the floor of a judged transfer, in one clause: "its worth, …, by the valuation of …, was below the floor this estate had set, …". */
function judgedClause(floor: IncomingTransferFloorView, relation: 'below' | 'at_or_above'): string {
  const worth = floor.worthUsdCents === null ? 'not known' : worthSaid(floor.worthUsdCents);
  const valued = floor.valuedAt === null ? '' : `, by this estate’s valuation of ${floorDateSaid(floor.valuedAt)},`;
  const set = floor.floorUsdCents === null ? 'not known' : usdCentsSaid(floor.floorUsdCents);
  return relation === 'below'
    ? `its worth when it was recorded, ${worth}${valued} was below the floor this estate had set, ${set}`
    : `its worth when it was recorded, ${worth}${valued} was not below the floor this estate had set, ${set}`;
}

/** Said of every transfer the floor set aside: where its digital assets are. */
export const SET_ASIDE_IS_IN_THE_BALANCE_SAID =
  'Its digital assets are in the wallet all the same, and the wallet’s balance shows what the network shows.';

/** A transfer the floor set aside, standing in Spam by the floor alone. */
export function setAsideByFloorSaid(floor: IncomingTransferFloorView, transferInReportedByHand: boolean): string {
  return (
    `It stands in Spam because ${judgedClause(floor, 'below')}. ` +
    (transferInReportedByHand
      ? 'The watcher recorded no transfer in from it; the transfer in a person reported of it stands as it was. '
      : 'No transfer in was recorded from it, and marking it not spam moves it to Arrived and records none. ') +
    SET_ASIDE_IS_IN_THE_BALANCE_SAID
  );
}

/** A transfer the floor set aside, which a person then marked not spam. */
export function setAsideThenMarkedNotSpamSaid(floor: IncomingTransferFloorView, transferInReportedByHand: boolean): string {
  return (
    'A person marked it not spam, so it stands in Arrived. ' +
    (transferInReportedByHand
      ? `The watcher recorded no transfer in from it, because ${judgedClause(floor, 'below')}; the transfer in a person reported of it stands as it was. `
      : `No transfer in is recorded from it, because ${judgedClause(floor, 'below')}. `) +
    SET_ASIDE_IS_IN_THE_BALANCE_SAID
  );
}

/** Said after a person's own mark of spam, of a transfer the floor had set aside before it. */
export function setAsideFactSaid(floor: IncomingTransferFloorView): string {
  return `When it was recorded the floor had already set it aside: ${judgedClause(floor, 'below')}. ${SET_ASIDE_IS_IN_THE_BALANCE_SAID}`;
}

/** A transfer the floor judged and did not set aside. */
export function notSetAsideByFloorSaid(floor: IncomingTransferFloorView): string {
  const clause = judgedClause(floor, 'at_or_above');
  return `It was not set aside: ${clause}.`;
}

/** A transfer to which a floor could not be applied: which thing happened, and that it was therefore not set aside. */
export function floorNotAppliedSaid(floor: IncomingTransferFloorView): string {
  const why = floor.why ?? 'charter_not_known';
  // eslint-disable-next-line security/detect-object-injection -- a reason of the closed list
  const happened = INCOMING_FLOOR_NOT_APPLIED_SAID[why];
  if (why === 'worth_no_rate' || why === 'worth_rate_too_old') {
    const set = floor.floorUsdCents === null ? '' : ` of ${usdCentsSaid(floor.floorUsdCents)}`;
    return `Its worth could not be had when it was recorded, so the floor this estate had set${set} was not applied and it was not set aside: ${happened}. Not known is never spam.`;
  }
  return `When it was recorded ${happened}, so whether a floor was set was not known, no floor was applied and it was not set aside. Not known is never spam.`;
}

/* ─── the page's one line ───────────────────────────────────────────────── */

/** The estate's floor as the Incoming transfers page is handed it: set, none set, or not known and why. */
export type IncomingFloorView =
  | { known: true; set: false; sentence: string }
  | { known: true; set: true; usdCents: string; since: string | null; sentence: string }
  | { known: false; why: Exclude<IncomingFloorNotAppliedWhy, 'worth_no_rate' | 'worth_rate_too_old'>; sentence: string };

/** The line of an estate that set no floor, whether it was never asked or answered none. */
export const NO_FLOOR_SET_SAID =
  'This estate set no floor: every arriving transfer of a digital asset it lists is recorded as a transfer in, however small.';

/** The line of an estate whose charter in force holds a floor. */
export function floorSetSaid(usdCents: string, since: string | null): string {
  const charter = since === null ? 'by its charter in force' : `by its charter in force since ${floorDateSaid(since)}`;
  return (
    `This estate’s floor is ${usdCentsSaid(usdCents)}, ${charter}: an arriving transfer of a digital asset it lists whose worth, when it is recorded, ` +
    'is below that stands in Spam and is not recorded as a transfer in. Where no worth can be had, it is not set aside.'
  );
}

/** The line where the charter could not be read: AER 360 does not know, and says so, with which thing happened. */
export function floorNotKnownSaid(why: Exclude<IncomingFloorNotAppliedWhy, 'worth_no_rate' | 'worth_rate_too_old'>): string {
  // eslint-disable-next-line security/detect-object-injection -- a reason of the closed list
  return `AER 360 does not know just now whether this estate set a floor: ${INCOMING_FLOOR_NOT_APPLIED_SAID[why]}. The rows below say what each transfer was judged by when it was recorded.`;
}

/** Said under the line, always: a transfer is judged once. */
export const FLOOR_JUDGES_ONCE_SAID =
  'Each transfer is judged once, when it is recorded, by the charter in force then. A floor changed later judges what arrives later; nothing already recorded is called anew.';
