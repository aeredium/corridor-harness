/**
 * THE REALM, and THE MARK (spec 03; the founder's rulings of 22 August 2026).
 *
 * ─── TWO STATES, AND EACH HAS ONE NAME (Spec AER360-PLAIN-2) ─────────────────
 *
 * The owner, 9 December 2026: "You are still talking about a sandbox. … We are
 * not. We are running a limited version that only enables $2 to be moved per
 * transaction. Once the client is moved to production, that limit is removed.
 * … the word 'sandbox' should be removed everywhere as well." And: "We onboard
 * the client in a limited mode. Instead of testnet, we will call it limited
 * mode. Then, once we are sure that the client can work with everything and
 * that it is fully onboarded, we switch from limited mode to production mode."
 *
 * So an estate IS IN LIMITED MODE from its first moment: one transaction may
 * not exceed its limit, a figure held on its own row (two dollars unless
 * AEREDIUM has set another). AEREDIUM MOVES IT TO PRODUCTION MODE, and the
 * limit is gone. Its payments are real money on real networks in both. Every
 * sentence here that a person reads, or that Claude is given to say, names the
 * state by one of those two names and by no other word.
 *
 * WHAT IS STORED DID NOT MOVE, AND NOBODY READS IT: the realm's two stored
 * values (`sandbox`, `live`), the names of the columns, the settings, the
 * refusal codes, the functions and the files, and the mark's letter. Where a
 * stored value is put in front of a person it is said through `modeSaid` and
 * never shown as it is stored.
 *
 * Two facts about this file are load-bearing.
 *
 * THE REALM IS RECORDED ON THE ROW, not merely on the estate. It would be
 * cheaper to read the realm off the workspace at query time and be done — and
 * it would be wrong. The owner's road flips a workspace from one stored value
 * to the other, and the rows it wrote before that moment stay in the client's
 * record forever ("the history stays"). A report that derived the realm from
 * the workspace would, the instant after the move, sum every earlier figure
 * into the client's first report in production mode. So every row that a
 * figure is ever summed from carries the realm it was written under, and no
 * later act can rewrite it.
 *
 * THE LETTER IS CONFIGURATION. The founder's ruling on the mark letter is
 * OPEN — `S` is recommended, `F` is possible — so nothing here hardcodes it.
 * Callers pass the deployment's letter in; the default lives in one place.
 */
import { usdCentsSaid } from './money.js';

/** Where a workspace's transactions land. Values as stored, verbatim. */
export type Realm = 'sandbox' | 'live';

export const SANDBOX_REALM: Realm = 'sandbox';
export const LIVE_REALM: Realm = 'live';

/** Both realms, for exhaustive iteration in tests and surfaces. */
export const ALL_REALMS: readonly Realm[] = Object.freeze([SANDBOX_REALM, LIVE_REALM]);

/**
 * THE TWO NAMES, written so (Spec AER360-PLAIN-2, item 1). An estate "is in
 * limited mode"; AEREDIUM "moves it to production mode"; then it "is in
 * production mode".
 */
export const LIMITED_MODE = 'limited mode';
export const PRODUCTION_MODE = 'production mode';

/**
 * A STORED REALM, SAID TO A PERSON: the one place a stored value becomes a
 * name somebody reads. An absent or unreadable value is limited mode, by the
 * same fail-safe `realmOf` keeps beneath it.
 */
export function modeSaid(realm: unknown): typeof LIMITED_MODE | typeof PRODUCTION_MODE {
  return realmOf(realm) === SANDBOX_REALM ? LIMITED_MODE : PRODUCTION_MODE;
}

/**
 * The mark letter this deployment stamps when none is configured. The founder
 * may still rule `F`; that is why this is a default and not a constant in the
 * stamping code (open ruling 1).
 */
export const DEFAULT_SANDBOX_MARK_LETTER = 'S';

/** The separator between the mark and the reference it marks. */
export const MARK_SEPARATOR = '-';

export function isRealm(value: unknown): value is Realm {
  return value === SANDBOX_REALM || value === LIVE_REALM;
}

/**
 * The realm as stored, or the first of the two when a row predates the column.
 * New estates open in limited mode (ruling 1), which is the realm that carries
 * a limit, so it is the only safe reading of an absent value. The migration
 * leaves no such rows behind; this is the fail-safe beneath it.
 */
export function realmOf(value: unknown): Realm {
  return isRealm(value) ? value : SANDBOX_REALM;
}

export function isSandbox(value: unknown): boolean {
  return realmOf(value) === SANDBOX_REALM;
}

/** The mark itself — `S-`, or whatever letter the deployment carries. */
export function markPrefix(letter: string = DEFAULT_SANDBOX_MARK_LETTER): string {
  return `${letter}${MARK_SEPARATOR}`;
}

/**
 * Stamp a reference for a transaction of an estate in limited mode: `INV-4471`
 * becomes `S-INV-4471`.
 *
 * IDEMPOTENT BY CONSTRUCTION. The builder is not the only thing that touches a
 * reference on its way to the chain, and a reference re-stamped on a retry
 * would read `S-S-INV-4471` — a different reference from the one the audit
 * record already carries, which would break the very reconciliation the mark
 * exists to make possible.
 *
 * A transaction of an estate in production mode is never marked: `live`
 * returns the reference untouched.
 */
export function markReference(
  reference: string,
  realm: Realm,
  letter: string = DEFAULT_SANDBOX_MARK_LETTER,
): string {
  if (realm !== SANDBOX_REALM) return reference;
  const prefix = markPrefix(letter);
  return reference.startsWith(prefix) ? reference : `${prefix}${reference}`;
}

/** Whether a reference already carries this deployment's mark. */
export function isMarkedReference(
  reference: string,
  letter: string = DEFAULT_SANDBOX_MARK_LETTER,
): boolean {
  return reference.startsWith(markPrefix(letter));
}

/**
 * The reference without its mark — for matching a marked row back to the
 * client's own numbering. Presentation and lookup only: the stored reference
 * keeps its mark, always.
 */
export function stripMark(
  reference: string,
  letter: string = DEFAULT_SANDBOX_MARK_LETTER,
): string {
  const prefix = markPrefix(letter);
  return reference.startsWith(prefix) ? reference.slice(prefix.length) : reference;
}

/**
 * WHAT LIMITED MODE IS, IN ONE SENTENCE A PERSON READS (Spec AER360-117, item
 * 3; Spec AER360-ONE-1b; Spec AER360-PLAIN-2). Real money, a limit for each
 * transaction, and what moves the estate to production mode: its identity on
 * record, and AEREDIUM's own act (the owner, 16 November 2026: "Two conditions
 * for a client to go live: 1. They do a KYC. 2. We remove the $2.").
 *
 * It names no network and no asset. An estate in limited mode pays real money
 * on the networks its own charter names, and no sentence here says a test
 * network or money without value of it.
 */
export const SANDBOX_REAL_MONEY =
  'Your estate is in limited mode: a payment you submit is real money and really leaves, and one transaction ' +
  'may not exceed your estate’s limit. AEREDIUM moves your estate to production mode once your estate’s ' +
  'identity is verified, and the limit is removed then; nothing about your charter changes when it does.';

/**
 * THE ESTATE'S LIMIT, SAID (Spec AER360-ONE-1b). The limit for one transaction
 * is a figure held on the estate's own row and nowhere in this code, so every
 * sentence that speaks of it is given the figure by whoever read the row:
 * "your estate’s limit of US$2" where one was handed in, and "your estate’s
 * limit" where the speaker holds no row to read it from. Never a figure of
 * this file's own.
 */
export function estateLimitSaid(limitUsdCents: bigint | null | undefined): string {
  return typeof limitUsdCents === 'bigint' ? `your estate’s limit of ${usdCentsSaid(limitUsdCents)}` : 'your estate’s limit';
}

/**
 * The one plain sentence the charter read-back of an estate in limited mode
 * states: what limited mode is, the mark its payments wear, that every figure
 * answered is recorded for production mode, and that until then one
 * transaction may not exceed the estate's own limit, named with its figure
 * where the reader was handed the row's. The mark is said as what it is, a
 * mark on the reference, and is explained by no other word.
 */
export function sandboxReadBackSentence(
  letter: string = DEFAULT_SANDBOX_MARK_LETTER,
  limitUsdCents?: bigint | null,
): string {
  return (
    `${SANDBOX_REAL_MONEY} Every payment of an estate in limited mode is marked with a leading ` +
    `"${letter}${MARK_SEPARATOR}" on its reference. ` +
    'Every figure you answer is recorded for production mode; until then, one transaction may not exceed ' +
    `${estateLimitSaid(limitUsdCents)}, whatever figure you answer, and your figures ` +
    'take effect when your estate is in production mode, with nothing further from you.'
  );
}

/** The short label a figure of an estate in limited mode wears beside it on a screen. */
export const SANDBOX_LABEL = 'Limited mode';

/** The name the banner's own landmark is announced by. */
export const SANDBOX_BANNER_LABEL = 'Limited mode';

/**
 * THE BANNER an estate in limited mode wears on every screen (Spec
 * AER360-PLAIN-2, item 1). It says four things and no more: that the estate is
 * in limited mode; that one transaction may not exceed its limit, said as the
 * figure; that a payment is real money and really leaves; and that the limit
 * is removed when AEREDIUM moves the estate to production mode.
 *
 * THE FIGURE IS THE ESTATE'S OWN ROW'S, handed in by whoever read it: none is
 * written here. Where the speaker was handed no figure the banner says "its
 * limit" and names none, because a figure nobody read is not said. An estate
 * in production mode has no banner; the caller asks the realm first.
 */
export function sandboxBannerText(limitUsdCents: bigint | null | undefined): string {
  const limit =
    typeof limitUsdCents === 'bigint'
      ? `one transaction may not exceed ${usdCentsSaid(limitUsdCents)}`
      : 'one transaction may not exceed its limit';
  return (
    `Your estate is in limited mode: ${limit}. A payment here is real money and really leaves. ` +
    'The limit is removed when AEREDIUM moves your estate to production mode.'
  );
}

/* ═══════════════════════════════════════════════════════════════════════════
 * THE LIMIT FOR ONE TRANSACTION IS THE ESTATE'S OWN FIGURE, AND THERE IS NO
 * OTHER BOUND OF THIS KIND (Spec AER360-ONE-1b; Spec AER360-PLAIN-2, item 2)
 *
 * The owner, 15 November 2026: "$2 means a $2 limit per transaction. In other
 * words, when they want to move money from this currency to the other, etc.,
 * or make a payment, $2 does more than enough to actually prove it. In
 * Bitcoin, it means a few satoshis." "The $2 limit has to be a variable that
 * is manual. And when I remove that variable for a particular client, he goes
 * to no limit." "The harness should follow the same rules."
 *
 * THE REALM'S LAW, NOT A DEFAULT ANSWER. Nothing here is a figure put to a
 * client or written into a charter: the client's own figures stay the
 * client's, recorded for production mode. This is a bound the estate holds on
 * its own road while it is in limited mode — at every run's review, at
 * creation and before anything is signed, whatever any charter says — and it
 * lifts the moment AEREDIUM moves the estate to production mode.
 *
 * NO FIGURE OF THE LIMIT STANDS HERE OR ANYWHERE IN THE CODE: the limit is
 * `workspaces.per_transaction_limit_usd_cents`, a figure on each estate's own
 * row, null where the estate has none. Every sentence below that speaks of it
 * is a function of the figure whoever read the row hands in. The owner's road
 * (`set-estate-limit`) is its one writer, and removing it is the move to
 * production mode.
 *
 * ─── THE ALLOWANCE IN ALL IS GONE (Spec AER360-PLAIN-2, item 2) ──────────────
 *
 * Until that spec a second bound stood beside the limit: an allowance in all
 * since the estate's birth, US$100 unless the owner set another. Told on 9
 * December 2026 that it would go, because his rule is for each transaction,
 * the owner said: "Okay, let's do that." No law holds a run to it, its
 * sentences and its figure are removed from this file, and its refusal code
 * stays readable where a stored row names it (`refusals.ts`). The column
 * stays in the table and is read by no law.
 * ═══════════════════════════════════════════════════════════════════════════ */

/**
 * THE REVIEW'S ONE SENTENCE for a payment priced above the estate's limit —
 * the estate's own figure, when it lifts, and the thing to do — said by the
 * run's review and by the belt before anything is signed
 * (`SANDBOX_PAYMENT_CEILING`), for every asset alike. THE REFUSAL NAMES THE
 * FIGURE THE ESTATE CARRIES (Spec AER360-ONE-1b, item 1): an estate the owner
 * set at another figure is told that figure and never another estate's.
 */
export function perTransactionLimitSentence(limitUsdCents: bigint): string {
  return (
    `One transaction of your estate may not exceed ${usdCentsSaid(limitUsdCents)} while your estate is in limited mode. ` +
    `Make the payment ${usdCentsSaid(limitUsdCents)} or less.`
  );
}

/**
 * THE SAME REFUSAL WHERE NO FIGURE IS IN HAND: the default the refusal table
 * holds for `SANDBOX_PAYMENT_CEILING`. Every raise in this product composes
 * `perTransactionLimitSentence` with the estate's own figure; this is what a
 * reader of the table alone is told, and it names no figure because this file
 * holds none.
 */
export const SANDBOX_PAYMENT_CEILING_SENTENCE =
  'One transaction of your estate may not exceed your estate’s limit while your estate is in limited mode. Make the payment smaller.';

/**
 * WHAT A STORED ROW THAT NAMES THE ALLOWANCE'S REFUSAL IS READ AS (Spec
 * AER360-PLAIN-2, item 2). `SANDBOX_ALLOWANCE_EXCEEDED` is raised nowhere; a
 * payment or a trail line written before that spec may still name it, and
 * this is the sentence the table holds for it: what the refusal was, and that
 * nothing holds a run to it now.
 */
export const ALLOWANCE_NO_LONGER_HELD_SENTENCE =
  'This run was refused under an allowance for all of an estate’s payments together, which no longer exists. ' +
  'An estate in limited mode is held to its limit for one transaction and to no total.';

/**
 * THE PAGE'S AND THE READ-BACK'S SENTENCE beside a figure a founder answered
 * above his estate's limit (Spec AER360-CAT-16, ruling five; Spec
 * AER360-ONE-1b, item 5): the figure is accepted and recorded for production
 * mode, and until then one transaction may not exceed the estate's limit,
 * named with the figure its row carries.
 */
export function figureRecordedSentence(limitUsdCents: bigint | null | undefined): string {
  return `Recorded for production mode. Until then, one transaction may not exceed ${estateLimitSaid(limitUsdCents)}.`;
}

/**
 * WHERE THE FIGURE FOR A DAY ON A SIGNING ENTRY CAME FROM (Spec
 * AER360-PLAIN-2, item 3), as a receipt says it:
 *
 *   `charter`  the charter states a figure for a day, and the entries carry it;
 *   `kept`     the charter states none, or none is written, and each entry
 *              keeps the figure it holds;
 *   `given`    the same, and an entry that holds none — a new one, or one
 *              standing at zero, which the signing platform reads as a wall —
 *              is given the figure such an entry was given before that spec.
 */
export type EntryDayFigureFrom = 'charter' | 'kept' | 'given';

/**
 * WHAT A WRITE'S RECEIPT SAYS of the signing entries of an estate in limited
 * mode (Spec AER360-ONE-1b, item 4; Spec AER360-PLAIN-2, item 3): per payment
 * the estate's limit, in the whole US dollars the signing platform holds; and
 * per day what the estate's charter states for a day, exactly as the entries
 * of an estate in production mode carry it — or, where the charter states
 * none, that each entry keeps the figure it holds, and what an entry that
 * holds none is given. A figure not written is said as not written, never as
 * a number.
 */
export function limitEntriesReceiptSentence(
  perPaymentUsd: number | null,
  perDay: { from: EntryDayFigureFrom; usd: number | null },
): string {
  const dollars = (usd: number): string => `US$${usd.toLocaleString('en-US')}`;
  const perPayment = perPaymentUsd === null ? 'no per-payment figure written' : `${dollars(perPaymentUsd)} per payment, the estate’s limit`;
  const day =
    perDay.from === 'charter' && perDay.usd !== null
      ? `${dollars(perDay.usd)} per day, the charter’s figure for a day`
      : perDay.from === 'given' && perDay.usd !== null
        ? `per day the figure each entry holds, because the charter states no figure for a day, and ${dollars(perDay.usd)} for an entry that holds none`
        : 'per day the figure each entry holds, because the charter states no figure for a day';
  return `limited mode: entries at ${perPayment}, and ${day}; the charter’s per-payment figure takes effect in production mode`;
}
