/**
 * AN APPROVED ADDRESS OF A PAYEE CAN BE REMOVED, IN WORDS (Spec AER360-PAYEE-1).
 *
 * The owner's list of 10 December 2026, of the administrative acts an estate
 * needs: "Remove address or addresses." Until this spec nothing removed an
 * address that stood approved: once on the approved list, an address was on it
 * for ever, and an estate that no longer trusted one could not close it.
 *
 * ONE PERSON'S ACT IS ENOUGH, AND AT ONCE. That is the access platform's own
 * law for closing a destination: it "can only ever narrow what a wallet may
 * pay", so the platform asks no threshold for it, and the estate asks nothing
 * the charter was never asked. To pay the address again it is proposed again
 * and gathers the charter's approvals from the beginning.
 *
 * (As Spec AER360-PAYEE-1 wrote it. Since Spec AER360-COUNT-1 one person's act
 * is enough, and at once, only where the charter's count for changing the
 * approved lists is one; where it is more, the removal waits on agreement.
 * Those words are at the end of this file.)
 *
 * This file holds every word of the act that a person reads: the Payees page's
 * control, its one sentence, the question it asks once, how a removed address
 * is shown, what the act answers, and the sentence of each refusal. The server
 * that refuses and the page that says it use one set of words.
 */
import { platformRefusedSentence } from './refusals.js';
import type { SetState } from './states.js';
import type { ApprovedRunsGround, ApprovedRunsSaying, RunWaitingView, WhitelistStatus } from './wire.js';

/** The control an approved address carries, the two answers to its question, and what is said where no answer could be read. */
export const REMOVE_AN_ADDRESS = Object.freeze({
  button: 'Remove this address',
  remove: 'Remove',
  keep: 'Keep',
  /**
   * Said where the page was answered by nothing it can read as the server's
   * own sentence. (Security reading of pull request 178, finding 3: until
   * that reading it ended "Nothing was changed.", which a page that was
   * answered by nothing does not know.)
   */
  noAnswer: 'No answer to this press reached this page, so whether the address was removed is not known here. The Payees page, read again, shows how it stands.',
});

/**
 * THE ONE SENTENCE BESIDE THE CONTROL: what the act changes and what it does
 * not.
 *
 * AND WHAT IT DOES NOT STOP (security reading of pull request 178, finding
 * 1). Until that reading the sentence said "payments already made are
 * untouched" and nothing of a payment run created and not yet paid, which a
 * person closing a destination they no longer trust would take to be stopped.
 * It is not: the removal cancels no run, and the estate's own doors judge a
 * run's destination at its review and at its creation. So the sentence says
 * it, and where the person can stop such a run.
 *
 * AND WHAT HAPPENS TO SUCH A RUN NOW (Spec AER360-JOIN-1, B). That reading's
 * sentence ended "… is not cancelled by this, and is cancelled on the Runs
 * page where it should not be paid": true while no door of the estate's
 * judged such a run again. Spec AER360-LOOKUP-1 closed that gap: before each
 * payment is signed, and before a held payment is released, the address is
 * looked up at the access platform and the payment is judged as the charter
 * says of an address that is not on its list. So the sentence says that, and
 * what it means under the charter most estates write: where the charter pays
 * only its list, the payment is not signed while the address stands removed.
 * It does not say "is not signed" of every estate, because that is not so:
 * a charter that pays addresses off its list still pays this one.
 */
export const REMOVE_AN_ADDRESS_SAID =
  'The address leaves the approved list at once; payments already made are untouched; a payment run already created to it and not yet paid is not cancelled by this, and its payment to this address is judged again before it is signed, as your charter says of an address that is not on the approved list, so where your charter pays only its list it is not signed while the address stands removed; to pay it again it must be proposed and approved again.';

/* ─── the runs still waiting to the address ─────────────────────────────── */

/**
 * HOW A RUN STILL WAITING STANDS, as the question and the answer say it
 * beside its reference. A run being paid now can no longer be cancelled, and
 * that is said where it is true, so nobody is sent to press what will be
 * refused.
 */
export function runWaitingStanding(status: SetState): string {
  switch (status) {
    case 'draft':
      return 'a draft';
    case 'pending_approval':
      return 'waiting for approval';
    case 'approved':
      return 'approved and not yet paid';
    case 'executing':
      return 'being paid now, so it can no longer be cancelled';
    default:
      // A run in any other state waits for nothing and is never named here.
      return status;
  }
}

function runsWaitingNamed(runs: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>>): string {
  const named = runs.map((run) => {
    const reference = run.reference.trim() === '' ? 'a run with no reference' : `“${run.reference}”`;
    return `${reference} (${runWaitingStanding(run.status)})`;
  });
  if (named.length <= 1) return named.join('');
  return `${named.slice(0, -1).join(', ')} and ${named[named.length - 1]}`;
}

/**
 * WHAT BECOMES OF A RUN STILL WAITING TO A REMOVED ADDRESS (Spec
 * AER360-JOIN-1, B), after the runs are named. Until that spec the sentence
 * ended "cancel it on the Runs page if it should not be paid", because no
 * door of the estate's judged such a run again. Since Spec AER360-LOOKUP-1
 * one does: before a payment is signed, and before a held payment is
 * released, the address is looked up at the access platform and the payment
 * is judged by the charter as it stands. So the words say what happens:
 *
 *   under a charter that pays only its list (and where no rule was authored,
 *   which is read the same way), the payment is not signed while the address
 *   stands removed;
 *
 *   under a charter that pays addresses that are not on its list (anyone,
 *   freely; or a pause for the first payment to somewhere new, which a run
 *   to an address already paid does not meet), the look-up may stop nothing
 *   of it, and the run may still be paid unless a person cancels it. That is
 *   said too: a sentence that said "will not be signed" of every estate
 *   would not be so of these, and a person closing an address they no longer
 *   trust would take the run to be stopped.
 */
function runsWaitingJudgedSaid(one: boolean): string {
  return (
    `Before a payment of ${one ? 'it' : 'theirs'} to this address is signed, AER 360 looks the address up again and judges the payment as your charter says of an address that is not on the approved list: ` +
    'where your charter pays only its list, the payment is not signed while the address stands removed. ' +
    (one
      ? 'Where your charter pays addresses that are not on its list, the run may still be paid: cancel it on the Runs page if it should not be.'
      : 'Where your charter pays addresses that are not on its list, a run may still be paid: cancel on the Runs page any that should not be.')
  );
}

/**
 * THE PAYMENT RUNS STILL WAITING TO THE ADDRESS, NAMED (security reading of
 * pull request 178, finding 1): each by its reference and how it stands, that
 * the removal does not cancel them, and (Spec AER360-JOIN-1, B) what becomes
 * of their payments to the address: `runsWaitingJudgedSaid`.
 *
 * `asked` is the question before the address is removed, which reads the runs
 * the register gave the page and says so where it gave none; `removed` is the
 * answer once it is, which says nothing where none waits.
 */
export function runsWaitingSaid(
  runs: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>>,
  when: 'asked' | 'removed',
): string {
  if (runs.length === 0) {
    return when === 'asked' ? 'When this page was read, no payment run to it was waiting to be paid.' : '';
  }
  const one = runs.length === 1;
  const counted = one
    ? 'One payment run to it is already created and not yet paid'
    : `${runs.length} payment runs to it are already created and not yet paid`;
  const notCancelled = when === 'asked' ? 'Removing the address does not cancel' : 'Removing the address did not cancel';
  return `${counted}: ${runsWaitingNamed(runs)}. ${notCancelled} ${one ? 'it' : 'them'}. ${runsWaitingJudgedSaid(one)}`;
}

/**
 * THE QUESTION BEFORE AN ADDRESS IS REMOVED, asked once, in place. It names
 * the payee, the network and the address in full, because the press cannot be
 * taken back by the same press and a person must see exactly which destination
 * is being closed. And it names the payment runs still waiting to that
 * address, as the register gave them to the page, because the removal cancels
 * none of them, and says what becomes of their payments to it (Spec
 * AER360-JOIN-1, B).
 */
export function removeAddressQuestion(args: {
  payeeName: string;
  network: string;
  address: string;
  runsWaiting: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>>;
}): string {
  return (
    `Remove the address of ${args.payeeName} on ${args.network}, ${args.address}, from the approved list? ` +
    'It leaves the list at once, and this cannot be taken back by pressing again: to pay it again it must be ' +
    `proposed and approved again. Payments already made are untouched. ${runsWaitingSaid(args.runsWaiting, 'asked')}`
  );
}

/** What the act answers where the address was removed, and no payment run to it waits. */
export const ADDRESS_REMOVED_SAID =
  'This address was removed from the approved list. Payments already made are untouched. To pay it again it must be proposed and approved again.';

/** What the act answers where the address already stood removed: as it stands, and nothing was done. */
export const ADDRESS_ALREADY_REMOVED_SAID =
  'This address already stands removed from the approved list. Nothing was changed by this press.';

/** What the act answers where the address was removed: the sentence above, and the runs still waiting to it, named. */
export function addressRemovedSaid(runs: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>>): string {
  return runs.length === 0 ? ADDRESS_REMOVED_SAID : `${ADDRESS_REMOVED_SAID} ${runsWaitingSaid(runs, 'removed')}`;
}

/** What the act answers where the address already stood removed: as it stands, and the runs that still wait to it, named. */
export function addressAlreadyRemovedSaid(runs: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>>): string {
  return runs.length === 0 ? ADDRESS_ALREADY_REMOVED_SAID : `${ADDRESS_ALREADY_REMOVED_SAID} ${runsWaitingSaid(runs, 'removed')}`;
}

/** How a removed address is shown on the Payees page. */
export const REMOVED_ADDRESS = Object.freeze({
  /** Where the row holds neither a name nor a date: nobody pressed for it here. */
  byNobodyHere:
    'Removed at the access platform. This estate holds no record of who removed it or when.',
  /** Beside every removed address: the road back. */
  roadBack: 'To pay it again it must be proposed and approved again.',
});

/** Who removed an address and when, where the row holds them. `when` is the time as the page words it. */
export function removedAddressSaid(args: { by: string | null; when: string | null }): string {
  if (args.by === null && args.when === null) return REMOVED_ADDRESS.byNobodyHere;
  if (args.by !== null && args.when !== null) return `Removed by ${args.by}, ${args.when}.`;
  if (args.by !== null) return `Removed by ${args.by}. The record holds no time for it.`;
  return `Removed ${args.when}. The record holds no name for it.`;
}

/* ─── the trail ─────────────────────────────────────────────────────────── */

/**
 * WHAT BECAME OF A PRESS TO REMOVE AN ADDRESS, in one word: what the trail's
 * row begins with. `removed`; or the platform `refused`; or it could not be
 * reached (`unreachable`); or it found this estate's question `malformed`; or
 * its answer came with an error (`failed`); or it `answered` and this estate
 * will not act on the answer.
 *
 * And `unanswered` (security reading of pull request 178, finding 4): this
 * estate asked, held no answer to its asking, and found on a later read of
 * the payees that the platform still holds the address approved. The word of
 * a press whose record was lost and which removed nothing; written by the
 * register's read, once, so that no asking stands open.
 */
export const ADDRESS_REMOVAL_OUTCOMES = ['removed', 'refused', 'unreachable', 'malformed', 'failed', 'answered', 'unanswered'] as const;
export type AddressRemovalOutcome = (typeof ADDRESS_REMOVAL_OUTCOMES)[number];

/** What the trail says of a removal that was carried out, after the outcome's word. */
export const ADDRESS_REMOVED_ON_THE_TRAIL =
  'The access platform deactivated its entry, and the address left the approved list at once.';

/**
 * WHAT THE ESTATE KNEW OF THE PLATFORM'S ENTRY WHEN IT WROTE WHAT BECAME OF A
 * PRESS (security reading of pull request 178, finding 4), on the trail's row
 * as `platformEntry`: the platform holds it `deactivated`; the platform
 * answered that it did not carry the removal out, so this press left it
 * `untouched`; or no answer said, and what the platform did is `unknown` to
 * this estate. An asking whose only answers are `unknown`, or that has none,
 * is one the register's read completes where the platform is found holding
 * that entry deactivated.
 */
export const ADDRESS_REMOVAL_PLATFORM_ENTRY = ['deactivated', 'untouched', 'unknown'] as const;
export type AddressRemovalPlatformEntry = (typeof ADDRESS_REMOVAL_PLATFORM_ENTRY)[number];

/**
 * What the trail says of a removal whose record a read of the platform's
 * list completed: the platform holds the entry deactivated, a person of this
 * estate had asked for exactly that, and the estate held no answer that
 * settled it. Said of the register's read, and of the removal's own read of
 * the list after an answer that did not say (finding 3 of the same reading).
 */
export const ADDRESS_REMOVAL_COMPLETED_ON_READ =
  'The access platform holds its entry deactivated, and this estate had asked for that and held no answer of the platform’s that settled its asking. The platform’s list was read, and the address now stands removed under the name and the time of the press that asked.';

/**
 * What the trail says of an asking the register's read found unanswered and
 * not carried out: the platform still holds the address approved, so that
 * press removed nothing, and the road is the press again.
 */
export const ADDRESS_REMOVAL_UNANSWERED_ON_READ =
  'This estate asked the access platform to remove this address and held no answer of the platform’s to its asking. When the payees were read, the platform still held the address approved, and it stands approved. If it should be removed, press Remove this address again.';

/** THE ROW BEGINS WITH THE OUTCOME, as the house's rows do: the word, and then what is said of it. */
export function addressRemovalSaid(outcome: AddressRemovalOutcome, words: string): string {
  return `${outcome}: ${words}`;
}

/* ─── the refusals ──────────────────────────────────────────────────────── */

/**
 * AN ADDRESS THAT DOES NOT STAND APPROVED, one sentence for each standing
 * (`ADDRESS_NOT_REMOVABLE`). An address that stands removed already is
 * no refusal: it is answered as it stands (`ADDRESS_ALREADY_REMOVED_SAID`).
 */
export function addressNotRemovableSentence(standing: WhitelistStatus): string {
  switch (standing) {
    case 'pending_promotion':
      return (
        'This address is not on the approved list yet: it is still waiting for its approvals, so there is ' +
        'nothing to remove. An approver can reject it instead. Nothing was changed.'
      );
    case 'proposed':
      return (
        'This address was proposed and has not been sent for approval, so nothing of it stands on the approved ' +
        'list to remove. Nothing was changed.'
      );
    case 'rejected':
      return 'This address was rejected, so nothing of it stands on the approved list to remove. Nothing was changed.';
    case 'removed':
      return ADDRESS_ALREADY_REMOVED_SAID;
    case 'whitelisted':
      // Said to nobody: an approved address is the one the act removes.
      return 'This address stands on the approved list.';
  }
}

/**
 * THE ACCESS PLATFORM REFUSED THE REMOVAL (`ADDRESS_REMOVAL_REFUSED`): who
 * refused, its own sentence where it gave one, that the address still stands
 * approved, and that the same press will be refused again.
 */
export function addressRemovalRefusedSentence(args: {
  /** The platform's HTTP status. Never 0: a request nothing answered is said as that. */
  platformStatus: number;
  /** The platform's own sentence, redacted, or '' where it gave none. */
  platformSaid: string;
}): string {
  const said = args.platformSaid ? `: “${args.platformSaid}”` : '';
  return (
    `The access platform refused to remove this address from the approved list (HTTP ${args.platformStatus})${said}. ` +
    'Nothing was changed: the address still stands on the approved list. The same press will be refused again ' +
    'until what the access platform names has changed.'
  );
}

/** Said after the house's own sentence for an answer of the platform's that is no refusal: how the address stands. */
export const ADDRESS_STILL_STANDS_APPROVED = 'The address still stands on the approved list.';

/**
 * THE PLATFORM WAS REACHED AND DID NOT CARRY THE REMOVAL OUT, AND IT WAS NO
 * REFUSAL: a question of this estate's it found malformed, or an answer that
 * came with an error. The house's own sentence for each
 * (`platformRefusedSentence`), and then how the address stands.
 */
export function addressRemovalNotCarriedOutSentence(args: { platformStatus: number; platformSaid: string }): string {
  return `${platformRefusedSentence(args)} ${ADDRESS_STILL_STANDS_APPROVED}`;
}

/**
 * THE PLATFORM COULD NOT BE REACHED BEFORE IT WAS ASKED ANYTHING OF THE
 * ADDRESS: the estate could not find the platform's list, so the removal was
 * never asked for, and that is what is said.
 *
 * (Security reading of pull request 178, finding 3.) Until that reading this
 * sentence was said of every request nothing answered, and read "The access
 * platform could not be reached, so this address was not removed. Nothing was
 * changed: the address still stands on the approved list." Of a removal that
 * WAS asked and whose answer was lost, the estate knew none of that: the
 * platform may have carried it out. Such a press is now answered by reading
 * the platform's list (`addressRemovedAfterReadSaid`,
 * `addressRemovalNotCarriedOutAfterReadSentence`), or, where that cannot be
 * read either, by saying only what this estate knows
 * (`addressRemovalUnknownSentence`).
 */
export const ADDRESS_REMOVAL_PLATFORM_UNREACHABLE =
  'The access platform could not be reached, so it was not asked to remove this address. Nothing was changed by this press.';

/**
 * THE PLATFORM ANSWERED, AND ITS RECORD HOLDS THE ENTRY OTHERWISE THAN AS
 * DEACTIVATED: an answer this estate will not act on. The row keeps its
 * standing, and the sentence says that of the estate's own record and
 * nothing of the platform's list.
 *
 * (Security reading of pull request 178, finding 3.) Until that reading it
 * ended "Nothing was changed: the address keeps its standing and still stands
 * on the approved list", which is the platform's state and not this
 * estate's to assert. An answer that does not carry the entry at all is no
 * longer said in this sentence: the platform's list is read.
 */
export const ADDRESS_REMOVAL_ANSWER_NOT_ACTED_ON =
  'The access platform answered the removal, and the record it answered with does not hold this address as deactivated, so this estate will not act on the answer. This estate’s record was not changed: it still shows the address as approved.';

/* ─── an answer that does not say whether the removal was carried out ───── */

/**
 * THE ANSWERS OF THE PLATFORM THAT DO NOT SAY WHETHER IT CARRIED THE REMOVAL
 * OUT (security reading of pull request 178, finding 3):
 *
 *   `no_answer`  the removal was asked and no answer reached this estate. The
 *                request may have arrived and been carried out.
 *   `not_found`  the platform answered that it holds no active entry of that
 *                id. It answers so for an entry it has ALREADY deactivated,
 *                by another road or by a press whose answer was lost.
 *   `error`      the platform answered with an error, which may have come
 *                after it deactivated the entry.
 *   `no_entry`   the platform answered the removal and its record does not
 *                carry the entry.
 *
 * Until that reading each was answered "Nothing was changed: the address
 * still stands on the approved list", which the estate did not know and which
 * was false of an entry the platform had deactivated; the row stayed approved
 * and the estate's own destination gate went on reading it as approved. Now
 * the estate READS THE PLATFORM'S LIST before it answers, by the mirror's own
 * read, and writes and says what the platform holds; and where the list
 * cannot be read either, it says what its own record holds and asserts
 * nothing of the platform.
 */
export const ADDRESS_REMOVAL_UNSETTLED_ANSWERS = ['no_answer', 'not_found', 'error', 'no_entry'] as const;
export type AddressRemovalUnsettledAnswer = (typeof ADDRESS_REMOVAL_UNSETTLED_ANSWERS)[number];

/** What is said of such an answer: which it was, and the platform's own words where it gave any. */
export interface AddressRemovalUnsettled {
  answer: AddressRemovalUnsettledAnswer;
  /** The platform's HTTP status, where it answered with one. */
  platformStatus?: number;
  /** The platform's own sentence, redacted, or '' where it gave none. */
  platformSaid?: string;
}

function unsettledAnswerSaid(args: AddressRemovalUnsettled): string {
  const said = args.platformSaid ? `: “${args.platformSaid}”` : '';
  switch (args.answer) {
    case 'no_answer':
      return 'No answer of the access platform’s to this press reached this estate.';
    case 'not_found':
      return `The access platform answered that it holds no active entry for this address (HTTP ${args.platformStatus ?? 404})${said}.`;
    case 'error':
      return `The access platform answered this press with an error (HTTP ${args.platformStatus ?? 500})${said}.`;
    case 'no_entry':
      return 'The access platform answered the removal with a record that does not carry this address’s entry, so this estate did not act on that answer.';
  }
}

/**
 * THE LIST WAS READ AND HOLDS THE ADDRESS AS REMOVED, AFTER A PRESS THAT MAY
 * HAVE DONE IT: the address stands removed, under the name of the press. What
 * the answer was, what the list holds, and the runs still waiting.
 */
export function addressRemovedAfterReadSaid(
  args: AddressRemovalUnsettled & { runsWaiting: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>> },
): string {
  const said =
    `${unsettledAnswerSaid(args)} Its list was read again and holds the address as removed, so it stands removed, under the name of this press. ` +
    'Payments already made are untouched. To pay it again it must be proposed and approved again.';
  return args.runsWaiting.length === 0 ? said : `${said} ${runsWaitingSaid(args.runsWaiting, 'removed')}`;
}

/**
 * THE LIST WAS READ AND HOLDS THE ADDRESS AS REMOVED ALREADY, AND THIS PRESS
 * DID NOT REMOVE IT: the platform answered not found, which it answers of an
 * entry it had deactivated before. The estate's record now follows the
 * platform, and the press is answered as the address stands.
 */
export function addressFoundRemovedSaid(
  args: AddressRemovalUnsettled & { runsWaiting: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>> },
): string {
  const said =
    `${unsettledAnswerSaid(args)} Its list was read again and holds the address as removed already, so this estate’s record now says so. ` +
    'This press removed nothing. To pay it again it must be proposed and approved again.';
  return args.runsWaiting.length === 0 ? said : `${said} ${runsWaitingSaid(args.runsWaiting, 'removed')}`;
}

/**
 * THE LIST HOLDS THE ADDRESS AS REMOVED, AND SO DOES THIS ESTATE'S RECORD
 * ALREADY: another press, made while this one was under way, removed it and
 * was written first (Spec AER360-LOWS-1; security reading of pull request
 * 178 at its last commit, finding 1). This press removed nothing and wrote
 * nothing on the address: who removed it and when stand as they were first
 * written, and the answer carries them beside this sentence.
 *
 * Until that spec such a press was answered `addressFoundRemovedSaid`, "this
 * estate's record now says so", and wrote the row again with no name and no
 * date over the name and the date the other press had just written.
 */
export function addressFoundRemovedAlreadySaid(
  args: AddressRemovalUnsettled & { runsWaiting: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>> },
): string {
  const said =
    `${unsettledAnswerSaid(args)} Its list was read again and holds the address as removed, and this estate’s record already holds it as removed: ` +
    'another press removed it while this one was under way. This press removed nothing and changed nothing, and who removed the address and when stand as they were written. ' +
    'To pay it again it must be proposed and approved again.';
  return args.runsWaiting.length === 0 ? said : `${said} ${runsWaitingSaid(args.runsWaiting, 'removed')}`;
}

/**
 * THE PLATFORM DEACTIVATED THE ENTRY ON THIS PRESS, AND THE ESTATE'S RECORD
 * ALREADY HELD THE ADDRESS AS REMOVED WHEN THE ANSWER CAME (the same
 * finding): another press, answered not found while this one was under way,
 * read the platform's list and wrote the row, under the name and the time of
 * the asking that had no answer yet, which is this press's own. Nothing of
 * the row is written again: the address was removed, and who and when stand
 * as they were first written.
 */
export const ADDRESS_REMOVED_RECORD_ALREADY_STOOD =
  'The access platform deactivated its entry on this press. This estate’s record already held the address as removed when the platform’s answer came, so who removed it and when stand as they were first written.';

/**
 * THE PLATFORM DEACTIVATED THE ENTRY ON THIS PRESS, AND THE ESTATE'S RECORD
 * OF THE ADDRESS HAD BEEN WRITTEN BY ANOTHER HAND TO A STANDING THAT IS NOT
 * REMOVED (the same finding). No road of the estate's is known to do so in
 * the length of a press; were it met, the row is left as that hand wrote it,
 * and the press says what it knows and where the standing is read.
 */
export const ADDRESS_REMOVAL_RECORD_CHANGED_MEANWHILE =
  'The access platform deactivated this address’s entry on this press. This estate’s record of the address was changed by another hand while the press was under way, and is left as it stands. Open the Payees page, which reads the platform’s list, to see how the address stands.';

/**
 * THE LIST WAS READ AND STILL HOLDS THE ADDRESS AS APPROVED: the press removed
 * nothing, and that is now known and not assumed. The road is the press
 * again; after a not-found it is the Payees page first, which reads the
 * platform's list, since the same press would meet the same answer.
 */
export function addressRemovalNotCarriedOutAfterReadSentence(args: AddressRemovalUnsettled): string {
  const road =
    args.answer === 'not_found'
      ? 'Open the Payees page, which reads the platform’s list, before pressing again.'
      : 'Press Remove this address again.';
  return `${unsettledAnswerSaid(args)} Its list was read again and still holds the address as approved, so the address stands approved and nothing was changed. ${road}`;
}

/**
 * THE LIST COULD NOT BE READ EITHER: the estate says what its own record
 * holds and asserts nothing of the platform's, and names the page whose read
 * will settle it.
 */
export function addressRemovalUnknownSentence(args: AddressRemovalUnsettled): string {
  return (
    `${unsettledAnswerSaid(args)} Its list could not be read afterwards, so this estate cannot say whether the address was removed there. ` +
    'This estate’s record was not changed and still shows the address as approved. Open the Payees page, which reads the platform’s list, to see how it stands.'
  );
}

/**
 * THE ROW STANDS APPROVED AND NAMES NO ENTRY OF THE PLATFORM'S
 * (`ADDRESS_NOT_REMOVABLE`, as the sentences by standing are), so there is
 * nothing this estate can ask the platform to deactivate. No road of the
 * estate's writes such a row; one met all the same is refused before the
 * platform is asked anything. Reading the payees again reads the platform's
 * list and writes the entry onto the row.
 */
export const ADDRESS_REMOVAL_NO_ENTRY_HELD =
  'This estate’s record of this address names no entry on the access platform’s list, so there is nothing it can ask the platform to deactivate. Nothing was changed. Open the Payees page again, which reads the platform’s list, and then remove the address.';

/* ═══════════════════════════════════════════════════════════════════════════
 * THE COUNT FOR CLOSING AN ADDRESS (Spec AER360-COUNT-1)
 *
 * The owner, 18 December 2026: "We are repairing all the lows". And his
 * standing law of 12 December 2026: "we are enforcing everything that we say
 * to the client or that the client has requested."
 *
 * Until this spec one person alone closed an approved address, though the
 * charter asks the client how many must agree to change the approved lists.
 * The removal now takes that count. Where it is one, everything above stands
 * as it stood. Where it is more than one, a press removes nothing: it records
 * that the removal was asked, and the removal is WAITING ON AGREEMENT until
 * that many people have agreed, each by their own passkey.
 *
 * TWO WORDS, NEVER ONE. The removal's own code says "asking" of a press's
 * question to the access platform. A removal that waits on the agreement of
 * people is a different thing and is called "waiting on agreement"
 * everywhere: in code, on the trail, on the page and in the manual.
 * ═══════════════════════════════════════════════════════════════════════════ */

const peopleCounted = (n: number): string => (n === 1 ? '1 person' : `${n} people`);

function namesListed(names: readonly string[]): string {
  if (names.length <= 1) return names.join('');
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

/** The controls of a removal that waits on agreement, and of the press that asks for one. */
export const REMOVAL_WAITING_ON_AGREEMENT = Object.freeze({
  /** The answer to the question, where the press asks and removes nothing. */
  ask: 'Ask for the removal',
  agree: 'Agree to the removal',
  withdraw: 'Withdraw the removal',
  /** Said where the passkey gave no answer the page could send. */
  notAgreed: 'The agreement was not given. Nothing was changed: the address stands on the approved list, and its removal still waits.',
});

/**
 * THE ONE SENTENCE BESIDE THE CONTROL WHERE THE COUNT IS MORE THAN ONE: what
 * the press does and what it does not. `REMOVE_AN_ADDRESS_SAID` says "leaves
 * the approved list at once", which is so only where the count is one.
 */
export function removeAnAddressByAgreementSaid(required: number): string {
  return (
    `Removing this address takes the agreement of ${peopleCounted(required)}: the number your charter set for changing the approved lists. ` +
    `Your press asks for the removal and removes nothing. The address stays on the approved list and can still be paid until ${peopleCounted(required)} have agreed, each by their own passkey. ` +
    'Payments already made are untouched; once it is removed, to pay it again it must be proposed and approved again.'
  );
}

/** The question before a removal is asked for, where the count is more than one. It names the payee, the network and the address in full. */
export function removeAddressByAgreementQuestion(args: {
  payeeName: string;
  network: string;
  address: string;
  required: number;
  runsWaiting: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>>;
}): string {
  return (
    `Ask for the address of ${args.payeeName} on ${args.network}, ${args.address}, to be removed from the approved list? ` +
    `Your charter asks ${peopleCounted(args.required)} to agree to a change of the approved lists, so this press removes nothing: ` +
    `the address stays approved and can still be paid until ${peopleCounted(args.required)} have agreed. While it waits, the removal can be withdrawn. ` +
    runsWaitingSaid(args.runsWaiting, 'asked')
  );
}

/**
 * A REMOVAL WAITING ON AGREEMENT, SAID: that the address stays approved and
 * can still be paid until so many people have agreed, who asked, how many
 * have agreed and how many more must. The press's answer and the Payees page
 * say it by this one function; the page gives the time in its own clock.
 */
export function removalWaitingSaid(args: {
  askedBy: string;
  /** When it was asked, as the page words a time; left out where the sentence is the server's. */
  askedWhen?: string | null;
  required: number;
  agreedBy: readonly string[];
}): string {
  const agreed = args.agreedBy.length;
  const remaining = Math.max(0, args.required - agreed);
  const asked = `Its removal was asked by ${args.askedBy}${args.askedWhen ? `, ${args.askedWhen},` : ''} and is waiting on agreement.`;
  const counted =
    agreed === 0 ? 'Nobody has agreed yet' : `${peopleCounted(agreed)} ${agreed === 1 ? 'has' : 'have'} agreed (${namesListed(args.agreedBy)})`;
  return (
    `This address stays on the approved list and can still be paid until ${peopleCounted(args.required)} have agreed to its removal: ` +
    `the number your charter set for changing the approved lists. ${asked} ${counted}, and ${peopleCounted(remaining)} more must agree before it is removed.`
  );
}

/** What the press answers where it asked for a removal that now waits on agreement. */
export function removalAskedSaid(args: Parameters<typeof removalWaitingSaid>[0]): string {
  return `This press removed nothing, and the access platform was asked nothing. ${removalWaitingSaid(args)}`;
}

/** What a second asking is answered while one waits: the one that waits, and that nothing was added. */
export function removalAlreadyWaitingSaid(args: Parameters<typeof removalWaitingSaid>[0]): string {
  return `A removal of this address is already waiting on agreement, so this press added nothing. ${removalWaitingSaid(args)}`;
}

/** What an agreement answers where more must still agree. */
export function removalAgreedSaid(args: Parameters<typeof removalWaitingSaid>[0]): string {
  return `Your agreement to the removal was recorded. ${removalWaitingSaid(args)}`;
}

/**
 * THE REMOVAL WAS CARRIED OUT ON THE AGREEMENT OF THE COUNT: who asked and
 * each who agreed, and no one name for all. What follows it is what follows
 * a removal by one press.
 */
export function removalCarriedOutSaid(args: {
  askedBy: string;
  agreedBy: readonly string[];
  required: number;
  runsWaiting: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>>;
}): string {
  const said =
    `${peopleCounted(args.required)} agreed, the number your charter set for changing the approved lists, and this address was removed from the approved list. ` +
    `Its removal was asked by ${args.askedBy} and agreed by ${namesListed(args.agreedBy)}. ` +
    'Payments already made are untouched. To pay it again it must be proposed and approved again.';
  return args.runsWaiting.length === 0 ? said : `${said} ${runsWaitingSaid(args.runsWaiting, 'removed')}`;
}

/** How a removal carried out by agreement is shown on a removed address. `when` and each time are as the page words them. */
export function removedByAgreementSaid(args: {
  when: string | null;
  required: number;
  askedBy: string;
  agreed: ReadonlyArray<{ by: string; when: string | null }>;
}): string {
  const agreed = namesListed(args.agreed.map((one) => (one.when ? `${one.by} (${one.when})` : one.by)));
  return (
    `Removed${args.when ? ` ${args.when}` : ''} on the agreement of ${peopleCounted(args.required)}, the number your charter set for changing the approved lists. ` +
    `Asked by ${args.askedBy}; agreed by ${agreed}.`
  );
}

/** What a withdrawal answers: who withdrew it, and that the address stands approved as before. */
export function removalWithdrawnSaid(args: { by: string }): string {
  return `The removal that was waiting on agreement was withdrawn by ${args.by}. The address stands on the approved list as before, and the access platform was asked nothing.`;
}

/** What the trail says of a removal that ended by itself because the address stopped being approved by another road. */
export const REMOVAL_OVERTAKEN_SAID =
  'The removal that was waiting on agreement ended by itself: the address stopped standing approved by another road before the count had agreed. Nobody withdrew it and nothing was asked of the access platform for it.';

/** What the trail says of a removal that began to wait on agreement. */
export const REMOVAL_WAITING_ON_THE_TRAIL =
  'The removal of this address was asked and waits on agreement. The address stays on the approved list and can still be paid until the count has agreed.';

/** What the trail says of an agreement. */
export const REMOVAL_AGREED_ON_THE_TRAIL = 'A person agreed to the removal of this address, by their own passkey.';

/** What the trail says of a removal carried out on the agreement of the count, after the outcome's word. */
export const REMOVAL_CARRIED_OUT_ON_THE_TRAIL =
  'The number of people the charter set for changing the approved lists agreed, the access platform deactivated its entry, and the address left the approved list.';

/**
 * Said after the refusal of a removal that the last agreement would have
 * carried out and the access platform did not: the agreement is not kept,
 * so nothing stands agreed that was not carried out, and the road is to
 * agree again.
 */
export const REMOVAL_AGREEMENT_NOT_KEPT_SAID =
  'Your agreement would have met the count, so the removal was put to the access platform at once; since it was not carried out, your agreement was not recorded and the removal still waits on it. Agree again once this is put right.';

/** A withdrawal that meets a removal being carried out at that moment. */
export const REMOVAL_BEING_CARRIED_OUT_SAID =
  'The count has agreed and this removal is being carried out now, so it can no longer be withdrawn. Nothing was changed by this press. The Payees page shows how the address stands.';

/**
 * The count could not be read, as the register tells the page before any
 * press: a removal is refused until it can be, and is never one press in its
 * place. The refusal a press then meets is the change quorum's own.
 */
export const REMOVAL_COUNT_NOT_READ_SAID =
  'How many people must agree to remove an approved address is your charter’s answer for changing the approved lists, and it could not be read from the access platform when this page was read. Until it can be read a removal is refused; it is never carried out by one press in its place.';

/* ─── what a removal says of the approved runs ───────────────────────────── */

function approvedRunsNamed(runs: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>>): string {
  return runsWaitingNamed(runs);
}

/**
 * WHAT A REMOVAL SAYS OF THE APPROVED RUNS: one of three things, and never
 * silence (`APPROVED_RUNS_SAYINGS`). Since the look-up, a payment is judged
 * again before it is signed, so under a charter that pays a payee's address
 * only from its list, removing the address means the payments of approved
 * runs waiting to pay it will not be signed. The removal says which: the
 * runs by their references; or that the charter pays addresses that are not
 * on its list, so none is undone; or that the charter could not be read, so
 * the runs undone are not known.
 *
 * `when` is `removed` where the address was removed, and `waiting` where its
 * removal waits on agreement and is not yet carried out.
 */
export function approvedRunsSaid(args: {
  saying: ApprovedRunsSaying;
  ground: ApprovedRunsGround;
  runs: ReadonlyArray<Pick<RunWaitingView, 'reference' | 'status'>>;
  when: 'removed' | 'waiting';
}): string {
  const { saying, ground, runs, when } = args;
  const n = runs.length;
  const named = n === 0 ? '' : approvedRunsNamed(runs);
  if (saying === 'charter_not_read') {
    const why =
      ground === 'no_reader'
        ? 'Your charter was not read by the road that wrote this'
        : 'Your charter could not be read';
    const waiting =
      n === 0
        ? 'No approved run was found waiting to pay this address.'
        : `${n === 1 ? 'One approved run was' : `${n} approved runs were`} found waiting to pay this address: ${named}.`;
    return (
      `${why}, so it is not known here whether it pays an address that is not on its approved list, and the approved runs ` +
      `${when === 'removed' ? 'this removal undoes' : 'this removal would undo'} are not known. ${waiting}`
    );
  }
  if (saying === 'charter_pays_off_its_list') {
    const rule =
      ground === 'pauses_somewhere_new'
        ? 'Your charter pays addresses that are not on its approved list, pausing only the first payment to somewhere new'
        : 'Your charter pays addresses that are not on its approved list';
    const none = when === 'removed' ? 'so this removal undoes no approved run' : 'so carrying this removal out would undo no approved run';
    const still =
      n === 0
        ? 'No approved run is waiting to pay this address.'
        : `${n === 1 ? 'One approved run is' : `${n} approved runs are`} waiting to pay this address and may still be paid unless cancelled on the Runs page: ${named}.`;
    const pause =
      ground === 'pauses_somewhere_new'
        ? ' A first payment to an address that is not on the list is signed only where its run carries an approval by somebody who is not its author.'
        : '';
    return `${rule}, ${none}. ${still}${pause}`;
  }
  const rule =
    ground === 'bitcoin'
      ? 'A payment in bitcoin is signed only to an approved address of a payee, whatever your charter says of other destinations'
      : ground === 'no_rule'
        ? 'Your charter wrote no rule for paying an address that is not on the approved list, and AER 360 then pays a payee’s address only while it stands on the list'
        : 'Your charter pays a payee’s address only from its approved list';
  if (n === 0) {
    return when === 'removed'
      ? `${rule}. No approved run was waiting to pay this address, so this removal undoes none.`
      : `${rule}. No approved run is waiting to pay this address now, so carrying this removal out now would undo none.`;
  }
  const payments = n === 1 ? 'the payment to this address of one approved run' : `the payments to this address of ${n} approved runs`;
  return when === 'removed'
    ? `${rule}, so this removal undoes ${payments}: ${named}. ${n === 1 ? 'That payment' : 'Those payments'} will not be signed while the address stands removed; nothing else of a run is stopped by it.`
    : `${rule}, so carrying this removal out will undo ${payments}: ${named}. Until it is carried out ${n === 1 ? 'that payment' : 'those payments'} can still be signed.`;
}

/**
 * WHICH OF THE THREE, FROM THE CHARTER'S RULE AS IT WAS READ. `mode` is the
 * charter's own word for its rule, or null where it authored none; `read`
 * says whether the charter could be read at all. Nothing is guessed: a rule
 * this function does not know is said as not read, never as a list kept or
 * not kept.
 */
export function approvedRunsSayingOf(args: {
  read: 'read' | 'failed' | 'no_reader';
  mode: string | null;
  bitcoin: boolean;
}): { saying: ApprovedRunsSaying; ground: ApprovedRunsGround } {
  // A payment in bitcoin is held to an approved payee whatever the charter says of other destinations.
  if (args.bitcoin) return { saying: 'undone', ground: 'bitcoin' };
  if (args.read !== 'read') return { saying: 'charter_not_read', ground: args.read };
  switch (args.mode) {
    case 'allow_only':
      return { saying: 'undone', ground: 'only_the_list' };
    case null:
      return { saying: 'undone', ground: 'no_rule' };
    case 'none':
      return { saying: 'charter_pays_off_its_list', ground: 'anyone_freely' };
    case 'hold_non_listed':
      return { saying: 'charter_pays_off_its_list', ground: 'pauses_somewhere_new' };
    default:
      return { saying: 'charter_not_read', ground: 'failed' };
  }
}
