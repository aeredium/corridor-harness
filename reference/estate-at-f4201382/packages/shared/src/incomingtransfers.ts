/**
 * THE INCOMING TRANSFERS, IN TWO LISTS (Spec AER360-SPAM-1): what the page and
 * the server both say of what arrives at an estate's addresses.
 *
 * The owner's list of 10 December 2026, its first item: "one rule for each
 * incoming transfer: a token the estate lists [...] is shown as a deposit;
 * anything else goes to a Spam list. Spam is not counted in a balance, is
 * never offered for sending and carries no link to press. [...] A person may
 * move an item in or out of Spam, and that act is recorded. The Spam list is
 * always visible with its count, so a real deposit is never hidden silently."
 *
 * ONE HOME FOR THE WORDS, so the page, the server and the manual cannot come
 * to say one row two ways: the names of the two lists, the words for a token
 * the estate does not list, what a row says of itself, what each of a
 * person's two acts changes and does not, and the sentence of a possible
 * imitation. And the shapes the read travels in.
 *
 * NOTHING A TOKEN SAYS OF ITSELF IS HERE, AND NOTHING HERE HAS A PLACE FOR IT:
 * no name, no symbol, no decimals, no address a token publishes. A token the
 * estate lists is named by the estate's own table; any other is said in the
 * words below, with the address of its contract and the raw figure.
 *
 * THE FLOOR IS THE CLIENT'S OWN ANSWER, AND NO FIGURE IS HERE (Spec
 * AER360-FLOOR-1; until it, no floor was built). A figure below which an
 * arriving transfer of a listed token is set aside is the estate's answer to
 * a question of its Policy Interview, compiled into its charter. Where the
 * charter in force held one when a transfer was recorded, the row keeps what
 * it was judged by and says so (`incomingfloor.ts`); where it held none, the
 * row says of itself what it said before that spec, word for word.
 *
 * Imports the pages' one shortening of an address, and the floor's words.
 */
import {
  floorNotAppliedSaid,
  notSetAsideByFloorSaid,
  setAsideByFloorSaid,
  setAsideFactSaid,
  setAsideThenMarkedNotSpamSaid,
  type IncomingFloorView,
  type IncomingTransferFloorView,
} from './incomingfloor.js';
import { shortAddress } from './shortaddress.js';

/** The two lists, by the name the read is asked with. */
export const INCOMING_TRANSFER_LISTS = ['arrived', 'spam'] as const;
export type IncomingTransferList = (typeof INCOMING_TRANSFER_LISTS)[number];

/** Each list as a person reads it. */
export const INCOMING_TRANSFER_LIST_NAMES: Readonly<Record<IncomingTransferList, string>> = Object.freeze({
  arrived: 'Arrived',
  spam: 'Spam',
});

/** A person's two marks, as the act names them. */
export const INCOMING_TRANSFER_MARKS = ['spam', 'not_spam'] as const;
export type IncomingTransferMark = (typeof INCOMING_TRANSFER_MARKS)[number];

/** Each mark as a person reads it. */
export const INCOMING_TRANSFER_MARK_WORDS: Readonly<Record<IncomingTransferMark, string>> = Object.freeze({
  spam: 'spam',
  not_spam: 'not spam',
});

/** The list a mark puts a row in. */
export function listOfMark(mark: IncomingTransferMark): IncomingTransferList {
  return mark === 'spam' ? 'spam' : 'arrived';
}

/** A page of the read holds at most this many rows. */
export const INCOMING_TRANSFERS_PAGE_DEFAULT = 25;
export const INCOMING_TRANSFERS_PAGE_MAX = 100;

/**
 * THE CEILING OF THE SPAM LIST'S COUNT. The count is said with every answer,
 * whichever list was asked, and is counted no further than this: above it the
 * answer says "more than" the ceiling. It bounds a read and decides nothing
 * of any transfer.
 */
export const SPAM_COUNT_CEILING = 1_000;

/** A whole number with its commas: 1000 is "1,000". */
function grouped(count: number): string {
  const digits = String(Math.trunc(count));
  let out = '';
  for (let i = 0; i < digits.length; i++) {
    if (i > 0 && (digits.length - i) % 3 === 0) out += ',';
    out += digits.charAt(i);
  }
  return out;
}

/** The count of the Spam list, as it is said beside the list's name. */
export function spamCountSaid(count: number, more: boolean, ceiling: number = SPAM_COUNT_CEILING): string {
  return more ? `more than ${grouped(ceiling)}` : grouped(count);
}

/** What stands where a token's name would: the words for a token the estate does not list. */
export const TOKEN_NOT_LISTED = 'a token this estate does not list';

/**
 * What stands where a token's name would, for a token the estate listed when
 * the transfer was seen and whose contract its table no longer names, where
 * no transfer in was recorded under a name of the estate's.
 */
export const TOKEN_NO_LONGER_LISTED = 'a token this estate listed when it arrived and does not list now';

/** Beside a raw figure: that it is raw, and why. */
export const RAW_FIGURE_SAID = 'raw figure: the decimals of this token are not known and are not asked';

/** The token of a row: the estate's own name for it, or the words for one it does not list; and the contract's address. */
export interface IncomingTransferTokenView {
  /** True where the estate's own table, or the transfer in recorded from the row, names the asset. */
  listed: boolean;
  /** The asset's name from the estate's own table, or the words that stand in its place. Never a word of the token's. */
  name: string;
  /** The address of the token's contract, as the chain's log carried it. */
  contract: string;
}

/** The amount of a row: in the asset's units for a listed token, the raw figure for any other. */
export type IncomingTransferAmountView =
  | { raw: false; minor: string; decimals: number; asset: string }
  | { raw: true; figure: string; said: string };

/** The mark that stands on a row: which, who set it, and when. */
export interface IncomingTransferMarkView {
  mark: IncomingTransferMark;
  /** The person's name as the estate's record holds it for the sign-in. */
  by: string;
  at: string;
}

/** A possible imitation: whose address the sender's is shown alike to, in a sentence. */
export interface IncomingTransferImitationView {
  /** `payee`: a payee of the estate. `own_wallet`: one of the estate's own wallets. */
  like: 'payee' | 'own_wallet';
  /** The payee's name, or the wallet's. */
  name: string;
  /** The address the sender's is shown alike to, in full. */
  address: string;
  /** What both addresses are shown as by the pages' shortening. */
  shownAs: string;
  sentence: string;
}

/** One transfer seen arriving, as the page says it. */
export interface IncomingTransferView {
  id: string;
  /** The list the row stands in. */
  list: IncomingTransferList;
  /** When its block was mined. */
  minedAt: string;
  network: string;
  token: IncomingTransferTokenView;
  amount: IncomingTransferAmountView;
  /** The sender, in full. */
  fromAddress: string;
  /** The address it arrived at, in full, and the estate's name for the wallet that holds it where it has one. */
  toAddress: string;
  toWallet: string | null;
  /** The transaction, in full. */
  txHash: string;
  /** The transfer in recorded from it, where one was. */
  depositId: string | null;
  /** A person's mark, where one stands. */
  mark: IncomingTransferMarkView | null;
  /** A possible imitation, where the sender is shown alike to a payee's address or to one of the estate's own. */
  imitation: IncomingTransferImitationView | null;
  /**
   * What the transfer was judged by when it was recorded (Spec
   * AER360-FLOOR-1): the floor of the charter then in force, its worth and
   * the valuation's date. Null where no floor judged it: the charter in
   * force held none, or the row was recorded before that spec.
   */
  floor: IncomingTransferFloorView | null;
  /** What the row says of itself: what it is counted in and what it is not. */
  says: string[];
}

/** The count of the Spam list, with every answer. */
export interface SpamCountView {
  /** How many rows stand in Spam, counted no further than the ceiling. */
  count: number;
  /** True where more rows stand in Spam than the ceiling. */
  more: boolean;
  ceiling: number;
  /** The count as it is said: "12", or "more than 1,000". */
  said: string;
}

/** One page of one list, newest first. */
export interface IncomingTransfersView {
  list: IncomingTransferList;
  rows: IncomingTransferView[];
  /** The cursor of the next, older page; null where there is none. */
  nextCursor: string | null;
  /** Always, whichever list was asked. */
  spam: SpamCountView;
  /** The estate's floor, or that it set none, or that it is not known and why (Spec AER360-FLOOR-1). Always, whichever list was asked. */
  floor: IncomingFloorView;
}

/** What a mark answers: the row as it stands now, and whether this press changed anything. */
export interface IncomingTransferMarkedView {
  row: IncomingTransferView;
  /** False where the row already stood in the list asked for: nothing was written and nothing was added to the record. */
  changed: boolean;
  sentence: string;
  spam: SpamCountView;
}

/* ─── what a row says of itself ─────────────────────────────────────────── */

/** A row of a token the estate does not list, in Spam by the rule. */
export const UNLISTED_IN_SPAM_SAID =
  'It is in no balance and is valued nowhere, and it is never offered for sending.';

/** A row of a token the estate does not list, which a person marked not spam. */
export const UNLISTED_IN_ARRIVED_SAID =
  'A person marked it not spam, so it stands in Arrived. It is still in no balance and still valued nowhere, and it is never offered for sending: this estate does not list its token.';

/** A row of a listed token that is recorded as a transfer in. */
export const RECORDED_AS_TRANSFER_IN_SAID = 'It is recorded as a transfer in.';

/** A row of a listed token of which no transfer in was recorded. */
export const NO_TRANSFER_IN_RECORDED_SAID = 'No transfer in is recorded from it.';

/**
 * A transfer in that a person marked spam: where it stands, and that the
 * transfer in itself is untouched, whatever it is called.
 */
export const TRANSFER_IN_MARKED_SPAM_SAID =
  'A person marked it spam, so it stands in Spam and its transfer in is left out of the list on the Payees page. The transfer in itself is untouched: its record, its valuation and every balance and total that counts it stand as they were, because the chain holds those digital assets whatever the transfer is called.';

/** A row of a listed token with no transfer in, which a person marked spam. */
export const NO_TRANSFER_IN_MARKED_SPAM_SAID =
  'A person marked it spam, so it stands in Spam. No transfer in is recorded from it, and no balance and no figure is changed.';

/** What a row says of itself, from where it stands and what was made of it. */
export function incomingTransferSays(facts: {
  list: IncomingTransferList;
  /** Whether the estate listed the token when the transfer was seen. */
  tokenListed: boolean;
  /** Whether a transfer in is recorded from the row. */
  transferIn: boolean;
  /** The mark that stands on the row, where a person set one (Spec AER360-FLOOR-1: a row can stand in Spam by the floor, with no mark). */
  mark?: IncomingTransferMark | null;
  /** What the row was judged by when it was recorded, where a floor judged it or could not be applied. */
  floor?: IncomingTransferFloorView | null;
}): string[] {
  if (!facts.tokenListed) return [facts.list === 'spam' ? UNLISTED_IN_SPAM_SAID : UNLISTED_IN_ARRIVED_SAID];
  const floor = facts.floor ?? null;
  // THE FLOOR SET IT ASIDE (Spec AER360-FLOOR-1): the row says why, with the floor and the worth, wherever it stands
  // now, and says nowhere that its amount is in no balance, because it is in one.
  const setAside = floor !== null && floor.call === 'below' ? floor : null;
  if (facts.list === 'spam') {
    // In Spam by the floor alone: no person marked it.
    if (setAside !== null && (facts.mark ?? null) === null) return [setAsideByFloorSaid(setAside, facts.transferIn)];
    const marked = facts.transferIn ? TRANSFER_IN_MARKED_SPAM_SAID : NO_TRANSFER_IN_MARKED_SPAM_SAID;
    return setAside !== null ? [marked, setAsideFactSaid(setAside)] : [marked];
  }
  // In Arrived though the floor set it aside: a person marked it not spam.
  if (setAside !== null) return [setAsideThenMarkedNotSpamSaid(setAside, facts.transferIn)];
  const recorded = facts.transferIn ? RECORDED_AS_TRANSFER_IN_SAID : NO_TRANSFER_IN_RECORDED_SAID;
  if (floor !== null && floor.call === 'at_or_above') return [recorded, notSetAsideByFloorSaid(floor)];
  if (floor !== null && floor.call === 'not_applied') return [recorded, floorNotAppliedSaid(floor)];
  return [recorded];
}

/* ─── a person's two acts ───────────────────────────────────────────────── */

/** The two controls. */
export const MARK_AS_SPAM = 'Mark as spam';
export const MARK_AS_NOT_SPAM = 'Mark as not spam';

/** What each act changes and what it does not, in one sentence. */
export const MARK_AS_SPAM_SAID =
  'Mark as spam moves this transfer to the Spam list and, where it is recorded as a transfer in, leaves that out of the list on the Payees page; it changes no balance, no total and no valuation, and nothing is hidden or removed.';
export const MARK_AS_NOT_SPAM_SAID =
  'Mark as not spam moves this transfer to the Arrived list and, where it is recorded as a transfer in, shows that again in the list on the Payees page; it changes no balance, no total and no valuation, and a token this estate does not list stays in no balance and is offered nowhere for sending.';

/** What a mark answers where it moved the row. */
export function markedSentence(mark: IncomingTransferMark): string {
  return mark === 'spam'
    ? 'The transfer is marked spam and stands in the Spam list. No balance and no figure was changed.'
    : 'The transfer is marked not spam and stands in the Arrived list. No balance and no figure was changed.';
}

/** What a mark answers where the row already stood in that list. */
export function markStandsSentence(list: IncomingTransferList): string {
  // eslint-disable-next-line security/detect-object-injection -- a list of the closed two
  return `The transfer already stands in the ${INCOMING_TRANSFER_LIST_NAMES[list]} list. Nothing was changed, and nothing was added to the record.`;
}

/* ─── the refusals' own words ───────────────────────────────────────────── */

/** Why a transfer is held, as the refusal says it of the reason the row carries. */
export const HELD_TRANSFER_REASONS: Readonly<Record<string, string>> = Object.freeze({
  estate_not_active: 'the estate that holds the address it arrived at is not active',
  wallet_not_active: 'the wallet that holds the address it arrived at is not active',
  contested: 'two estates claim the address it arrived at',
});

/** The refusal of a mark on a row that is held: that it is held, and why. */
export function heldTransferSentence(reason: string): string {
  const why = Object.prototype.hasOwnProperty.call(HELD_TRANSFER_REASONS, reason)
    ? (HELD_TRANSFER_REASONS as Record<string, string>)[reason]
    : 'its address cannot be assigned to one estate';
  return `That transfer is held and is not this estate’s to mark yet: ${why}. It stands in neither list until it can be assigned to this estate, and it can be marked then. Nothing was changed.`;
}

/* ─── the deposits' register ────────────────────────────────────────────── */

/**
 * What the list of transfers in says of those that stand in Spam: how many,
 * that they are not shown in it, and that they are counted as before. Null
 * where none stands there.
 */
export function transfersInSpamSentence(count: number): string | null {
  if (count <= 0) return null;
  return count === 1
    ? '1 transfer in stands in the Spam list and is not shown here. It is still counted in every balance and total that counted it.'
    : `${grouped(count)} transfers in stand in the Spam list and are not shown here. They are still counted in every balance and total that counted them.`;
}

/* ─── the possible imitation ────────────────────────────────────────────── */

/**
 * TRUE WHERE TWO ADDRESSES ARE SHOWN ALIKE: they differ, and the pages' one
 * shortening gives the same words for both. That is the whole test, and it
 * chooses no figure of its own: how much of each end is shown is
 * `shortAddress`'s. The two are compared in one casing, since an address of
 * the networks the watcher reads is the same address in any casing.
 */
export function shownAlike(one: string, other: string): boolean {
  const a = one.toLowerCase();
  const b = other.toLowerCase();
  return a !== b && shortAddress(a) === shortAddress(b);
}

/** The sentence of a possible imitation: whose address the sender's is shown alike to, and that the two are different. */
export function possibleImitationSentence(args: {
  like: 'payee' | 'own_wallet';
  name: string;
  sender: string;
  address: string;
}): string {
  const whose = args.like === 'payee' ? `the address of your payee ${args.name}` : `the address of your own wallet ${args.name}`;
  return (
    `Possible imitation: the sender’s address is shown alike to ${whose}. Both are shown as ${shortAddress(args.sender.toLowerCase())}, ` +
    `and the two addresses are different: the sender’s is ${args.sender} and the other is ${args.address}. ` +
    'Compare the whole address before you pay or name anybody from this row.'
  );
}
