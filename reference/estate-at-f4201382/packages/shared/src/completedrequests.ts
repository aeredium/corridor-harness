/**
 * THE COMPLETED REQUESTS OF THE APPROVER INBOX, IN WORDS (Spec AER360-TRAIL-1).
 *
 * The owner, 10 December 2026: "For signature requests, we need the completed
 * and the pending. At the moment, we only have the requests coming. We need to
 * also have the completed ones."
 *
 * The inbox has two lists, "Waiting" and "Completed". This file holds the
 * kinds Completed shows, how each can end, and the shape a row travels in, so
 * the server that reads the record and the page that says it use one set of
 * words. Every row is read from the estate's own record: the request's row,
 * the approvals kept beside it, and the acts the trail kept of it.
 *
 * Imports nothing.
 */

/** The kinds of request Completed shows, in the order the pull-down offers them. */
export const COMPLETED_KINDS = ['payment_run', 'held_payment', 'charter_change', 'payee_address'] as const;
export type CompletedKind = (typeof COMPLETED_KINDS)[number];

/** Each kind as the pull-down and the row say it. */
export const COMPLETED_KIND_LABELS: Readonly<Record<CompletedKind, string>> = Object.freeze({
  payment_run: 'Payment run',
  held_payment: 'Held payment',
  charter_change: 'Change to the charter',
  payee_address: 'Payee’s address',
});

/** How a request ended, as the record's own states let it be said. */
export const COMPLETED_ENDINGS = Object.freeze({
  approved: 'Approved',
  returned: 'Returned for editing',
  cancelled: 'Cancelled',
  released: 'Released',
  rejected: 'Rejected',
  applied: 'Applied',
  withdrawn: 'Withdrawn',
  promoted: 'Promoted to the approved list',
});
export type CompletedEnding = keyof typeof COMPLETED_ENDINGS;

/** What a person did to a request, said after their name. */
export const COMPLETED_DEEDS = Object.freeze({
  approved: 'approved',
  approvedAsClient: 'approved as the wallet’s client',
  released: 'released it',
  rejected: 'rejected it',
  withdrew: 'withdrew it',
  cancelled: 'cancelled it',
  signed: 'signed',
});
export type CompletedDeed = keyof typeof COMPLETED_DEEDS;

/**
 * A RUN SENT BACK LEAVES NO ROW OF ITS RETURN. The road that returns a run for
 * editing puts it back to a draft and records no act, so the record keeps
 * neither who returned it nor when. The row says so, and is placed by the last
 * act of the request the record does keep.
 */
export const RETURN_NOT_RECORDED =
  'The record keeps no row of the return: not who sent it back, nor when. The time shown is the last act it keeps of this request.';

/**
 * AN ADDRESS PROMOTED AND SINCE REMOVED (Spec AER360-PAYEE-1): said first of
 * what has become of it since, before who removed it and when.
 */
export const COMPLETED_SINCE_REMOVED = 'It has since been removed from the approved list.';

/** A person the record names by a sign-in it holds no name for. */
export function unnamedSignIn(credentialId: string): string {
  return `the sign-in beginning ${credentialId.slice(0, 8)}`;
}

export interface CompletedSignerView {
  /** The person's name, from the credential. */
  by: string;
  /** What they did, from `COMPLETED_DEEDS`. */
  did: string;
  at: string | null;
}

export interface CompletedLineView {
  label: string;
  value: string;
}

export interface CompletedPaymentView {
  payeeName: string;
  chain: string;
  asset: string;
  amountMinor: string;
  /** The payment's own state, as stored. */
  status: string;
}

/** One completed request, read from the record. */
export interface CompletedRequestView {
  kind: CompletedKind;
  id: string;
  /** What was asked, in a few words: the run's reference, the payee, the change. */
  asked: string;
  /** Who asked; null where the reader is a wallet's client, who is shown none of the estate's people. */
  askedBy: string | null;
  askedAt: string | null;
  /** Who signed or refused, and when. */
  signed: CompletedSignerView[];
  /** How it ended, from `COMPLETED_ENDINGS`. */
  ended: string;
  /** When: the time the list is ordered by. */
  endedAt: string;
  /** Said beside the time where the record keeps no row of the ending itself. */
  endedNote: string | null;
  /** What has become of it since, where the record says: a run settled, a payment landed. */
  since: string | null;
  /** The detail the row opens to. */
  lines: CompletedLineView[];
  /** A run's payments; null for every other kind. */
  payments: CompletedPaymentView[] | null;
}

export interface CompletedPersonView {
  /** What the page sends back to narrow by this person. */
  id: string;
  name: string;
}

export interface CompletedRequestsView {
  requests: CompletedRequestView[];
  /** The cursor of the next, older page; null where there is none. */
  nextCursor: string | null;
  /** The kinds this reader may be shown, for the pull-down. */
  kinds: CompletedKind[];
  /** The estate's people, for the pull-down; empty for a wallet's client. */
  people: CompletedPersonView[];
  /** Whether the reader is a lending wallet's client, as the waiting list says it. */
  asClient: boolean;
}

/** A page of Completed holds at most this many requests. */
export const COMPLETED_PAGE_DEFAULT = 20;
export const COMPLETED_PAGE_MAX = 100;
