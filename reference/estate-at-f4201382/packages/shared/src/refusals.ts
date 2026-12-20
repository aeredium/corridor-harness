/**
 * The refusal vocabulary.
 *
 * "Fail closed: unpriced value, unreachable policy, missing provisioning → loud
 * refusal" (README) and "refuse early, with provenance" (architecture §6). This
 * module is what makes both testable: the list of things this service may refuse
 * for is CLOSED, each entry carries plain language a non-technical accountant
 * can act on, and each refusal instance carries the provenance of the limit that
 * stopped it — which policy, which rate row, which cap, which period.
 *
 * Adding a case means adding it here, in the open. Nothing may widen the
 * vocabulary at the point of use, which is the failure mode the ground rules
 * name explicitly: "never widen an error vocabulary silently".
 */

import type { StaleCredential } from './passkeys.js';
// THE STANDINGS, SPOKEN (spec 40). The words "a viewer", "an author and a
// viewer" belong to `standings.ts` — the module whose whole subject is what a
// person IS in this estate — and this file READS them rather than keeping a
// second copy. The arrival announcement says a person's standing out of the
// same three functions, so what they hear on arriving and what they hear at a
// refusal can never be two different words for one standing.
import { spokenRequirement, spokenStandings } from './standings.js';
// THE ESTATE'S LIMIT FOR ONE TRANSACTION (Spec AER360-117; Spec
// AER360-ONE-1b): the sentence lives with the realm's law, and the code's
// message reads it from there. It is the default alone and names no figure:
// every raise names the estate's own (`perTransactionLimitSentence`). And the
// sentence a stored row that names the allowance's refusal is read as (Spec
// AER360-PLAIN-2, item 2).
import {
  ALLOWANCE_NO_LONGER_HELD_SENTENCE,
  LIMITED_MODE,
  LIVE_REALM,
  PRODUCTION_MODE,
  SANDBOX_PAYMENT_CEILING_SENTENCE,
  SANDBOX_REALM,
} from './realm.js';
import { usdCentsSaid } from './money.js';

export const REFUSAL_CODES = [
  // --- provisioning and workspace state (§4.1) ---------------------------
  'WORKSPACE_NOT_PROVISIONED',
  'WORKSPACE_SUSPENDED',
  'BASE_CURRENCY_UNSET',
  'AAP_UNREACHABLE',
  // THE PLATFORM'S OWN ANSWER, ON A ROAD WITH NO CATCH OF ITS OWN (spec 97,
  // change 3). The access platform answered a request this estate sent —
  // refused it, could not carry it out, or answered in a shape this estate will
  // not act on — and the road that asked had no named refusal for that answer.
  // Until spec 97 such an answer fell through the house's error handler to
  // INTERNAL_ERROR, the sentence this house reserves for the things it has NO
  // words for: on 20 and 21 September 2026 the platform said `429 token limit
  // reached: 3/3 active tokens — revoke an existing token or upgrade your plan`
  // to three re-invitations, and the founder read "Something went wrong at our
  // end" three times. Rule 13: a refusal is told in the refusing party's words.
  // The platform's status, its own sentence and the road it answered on travel
  // in the detail, and the sentence a person reads says what the platform did,
  // classified by its status (`platformRefusedSentence`). NEVER for a request
  // that did not reach the platform — that is AAP_UNREACHABLE, and the two must
  // never be one code, or a refusal would be told as an outage.
  'PLATFORM_REFUSED',

  // --- identity, roles, ceremony (§4.2, §6.3) ----------------------------
  'NOT_AUTHENTICATED',
  // THE CLEAN DOOR (spec 27). "You are not signed in" was the sentence a person
  // was refused with when their browser offered a passkey this estate has never
  // enrolled — a GHOST left behind by an enrolment that failed after the
  // authenticator had already saved the key. It is a different fact from "not
  // signed in", the person can act on the difference, and the client keys the
  // browser cleanup off it, so it is named rather than folded in.
  'PASSKEY_NOT_ENROLLED',
  'INVITE_INVALID',
  // --- the Invitation Center (spec A2) ------------------------------------
  //
  // Three cases the one INVITE_INVALID could not say. It is the sentence an
  // INVITEE reads at a dead link, and the Center's refusals are read by the
  // INVITER, who is present, holds the register, and can act on what they are
  // told — the same reasoning that moved Defect D's ambiguity from redemption
  // to mint.
  'INVITE_NOT_FOUND',
  'INVITE_NOT_REVOCABLE',
  'INVITE_ROLE_NOT_AVAILABLE',
  // THE MINT-AND-REVOKE SPIRAL, MADE UNREACHABLE (spec 64, count 2). A second
  // invitation minted while one stands is what a key holder does when the panel
  // will not admit that the first one exists. The panel now admits it, and this
  // is the refusal that closes the road the client actually walked.
  'INVITE_ALREADY_STANDING',
  // An invitation this estate will not send again: one that no longer stands, or
  // one minted before invitations could be re-sent at all. Named rather than
  // folded into INVITE_NOT_FOUND or INVITE_NOT_REVOCABLE — the row is there, the
  // key holder is looking at it, and “nothing to send again” is a different fact
  // from “no such invitation” and from “cannot be withdrawn”. Which of the two
  // cases it is travels in `detail.cause`.
  'INVITE_NOT_RESENDABLE',
  'ROLE_NOT_GRANTED',
  'POLICY_UNREACHABLE',
  'SUBMITTER_MAY_NOT_APPROVE',
  'APPROVER_ALREADY_SIGNED',
  'STEP_UP_REQUIRED',
  'STEP_UP_INVALID',
  'STEP_UP_STALE',
  'DIGEST_MISMATCH',

  // --- the onboarding wizard (§5d) ----------------------------------------
  'INTERVIEW_NOT_FOUND',
  'INTERVIEW_NOT_OPEN',
  'ANSWER_INVALID',
  'CHARTER_INCOMPLETE',
  // A QUORUM LARGER THAN THE ROSTER THAT WOULD MEET IT (spec 89, count 2). The
  // interview asks how many people must agree to change the rules — C12, and
  // C12B–C12D where one kind of change needs more agreement than another — and
  // the compiler writes that number as the threshold of a roster whose members
  // are the people the estate named. A threshold no roster can reach is a
  // charter under which no payee could ever be approved and no rule could ever
  // be changed. It is its own code, and not ANSWER_INVALID or
  // CHARTER_INCOMPLETE, because it is neither an answer that does not fit its
  // question nor an answer that is missing: both answers are lawful on their
  // own pages, and the sentence has to name the roster's PURPOSE in the
  // estate's words, the number, the people on the list by name, and the two
  // pages that can settle it. Raised at the read-back (the last page before a
  // passkey authors the charter), at the confirm, and again at the compile for
  // an interview confirmed before this code existed.
  'QUORUM_EXCEEDS_ROSTER',
  // THE WRITE THAT DID NOT FINISH (spec 51, count 4). The charter compiled and
  // its write to the access platform stopped partway — the platform refused a
  // step, or could not be reached for one. The estate KNOWS this: the cause is
  // already on the interview row, and there is a page built to say it. Before
  // this code the compile route had no way to say so and the failure escaped as
  // INTERNAL_ERROR — the sentence this house reserves for the things it has NO
  // words for — which is what a tester met on the reopened road on 28 August
  // 2026. A failure the estate has words for must never wear that sentence.
  'CHARTER_WRITE_UNFINISHED',
  'WRITE_NOT_RESUMABLE',
  // THE WRITE THAT WAITS FOR APPROVALS (spec 109). Three codes, and none of
  // them is a failure of the write: each names a fact about where the write
  // STANDS. A client company pressed "Finish the write" eleven times on 24
  // September 2026 and read, every time, the platform's 409 — "mutation requires
  // multisig approval: whitelist_modify requires 0/2 approvals" — dressed as a
  // write that did not finish. The list's creation is a governed change on the
  // new account, collected on the roster the client's own WQ and WA1 wrote, and
  // a ceremony is a WAIT, not a failure; the interview stands
  // `awaiting_approvals`, the approvers sign it where they stand, and the write
  // finishes on the press that completes the count.
  //
  // ONE WRITE AT A TIME. Another press is inside the write of this interview —
  // holding the interview's own lock — and this press did nothing: nothing was
  // signed and nothing was written. 409, a state clash, and the sentence says
  // when to look again.
  'WRITE_IN_PROGRESS',
  // A SIGNATURE OFFERED ON A CEREMONY THIS INTERVIEW DOES NOT HOLD: the id is
  // not the one on the interview's receipt, the platform no longer lists it, or
  // the interview does not stand waiting — it is written, it is compiled after
  // a failure, or its author has reopened it and is changing an answer. Which of
  // those travels in `detail.cause`, in words. 404: nothing to sign under that
  // id here, and the platform was not asked.
  'CEREMONY_NOT_LISTED',
  // THE CEREMONY NO LONGER COLLECTS SIGNATURES: the platform's record is past
  // its expiry, or holds it rejected, cancelled, failed or consumed. Nothing was
  // signed; the road on is the author's Finish the write, which opens a fresh
  // ceremony at nought. 409, beside APPROVER_ALREADY_SIGNED: the request is well
  // formed and the record is past the point where the act means anything.
  'CEREMONY_CLOSED',
  // A CHARTER CHANGE WAITS FOR ITS QUORUM (Spec AER360-118). A client
  // Assets, 9 October 2026: the charter answers C12 with two, the read-back told
  // the first named person that the second named person would be asked, and the write took one. Three codes, and
  // none of them is a failure of the write: each names a fact about where a
  // change STANDS.
  //
  // ONE CHANGE IN FLIGHT. A charter change confirmed by one person is waiting
  // for the others the charter names, and *Change the charter* is refused in
  // words until it is approved or withdrawn: 409, a state the estate stands in.
  'CHARTER_CHANGE_WAITING',
  // A COUNT THE ROSTER CAN NEVER REACH, refused at the confirm before anything
  // is held: the standing charter asks more people to agree to a change than
  // it names. 409, beside QUORUM_EXCEEDS_ROSTER, which is the same shape of
  // fact caught one interview earlier.
  'CHARTER_CHANGE_QUORUM_UNREACHABLE',
  // A PRESS ON A CHANGE THIS ESTATE DOES NOT HOLD under that id, or one that no
  // longer waits — written, or withdrawn. 404, the shape CEREMONY_NOT_LISTED has
  // for the same fact; which of the two travels in `detail.cause`.
  'CHARTER_CHANGE_NOT_LISTED',
  // THE LOOP THAT MUST SPEAK (spec 47, count 3). The one refusal in this
  // vocabulary that NO ROUTE RAISES: it is composed in the BROWSER, by the
  // wizard, at the moment its own routing catches itself handing a person
  // between two pages that disagree about where the interview stands. It is a
  // named code and not a bare sentence for the reason every other entry here is
  // one — the words a client reads live in this file, and a fault a client is
  // asked to report by name has to have a name — and its status is decided
  // beside every other code's in `apps/server/src/http.ts`, because a code with
  // no status is a code that becomes a silent 422 the day something does raise
  // it.
  'WIZARD_PAGES_DISAGREE',

  // --- payees and caps (§5) ----------------------------------------------
  'ADDRESS_NOT_WHITELISTED',
  'ADDRESS_PROMOTION_PENDING',
  // THE DOOR THAT REFUSES AN ADDRESS THE CHAIN CANNOT PAY (spec 69, count 4).
  // The 0xJohnDoe incident: a string that is an address on no chain was accepted
  // into a live promotion and forwarded to the access platform. It is its own
  // code and not folded into ADDRESS_NOT_WHITELISTED, because the two are
  // different facts with different cures — "this address is not on your list"
  // asks a person to get it approved, and "this is not an address" asks them to
  // correct what they typed. Told the first when the second is true, a person
  // goes looking for an approver.
  'ADDRESS_MALFORMED',
  // THE PRESS THE PLATFORM WOULD NOT COUNT (spec 77). An approve press adds the
  // caller's signature to the wallet's own ceremony (spec 75), and the platform
  // may refuse to count it — most often because the roster seat naming this
  // person has no key bound to it, or is bound to somebody else's. That refusal
  // used to escape as INTERNAL_ERROR: eight presses on 31 August 2026 each told
  // the person the estate had broken, when in truth their signature was
  // declined for a reason and nothing had changed. Its own code, so the
  // sentence can say both of those things.
  'SIGNATURE_NOT_COUNTED',
  // THE ROSTER DECIDES WHO MAY PRESS (spec 95, count 1). A new payee is
  // approved by the people on the roster the platform collects its ceremony
  // against — the census the compiler wrote, at the client's count — and until
  // spec 95 the approve door asked instead for the approver SEAT, which the
  // policy grants only to a credential the charter names at C11. Ben was on the
  // roster the platform counted and refused at the estate's door before the
  // platform ever heard him; two of four could never be gathered when only one
  // of the four might press. The door now admits a caller who holds a seat OR
  // is an active signer of that roster, and refuses everybody else in the
  // roster's own words, naming the people who may.
  'NOT_ON_PAYEE_ROSTER',
  // THE PLATFORM'S NO ON THE PROPOSE ROAD (spec 79, count 1). Sending an
  // address for approval is a call to the access platform, and the platform can
  // refuse it for reasons that are entirely about this request — a chain it
  // will not hold, a wallet that is not this account's, a whitelist that is
  // closed. Every one of those used to escape as INTERNAL_ERROR, which tells a
  // person the estate has broken when in truth their proposal was declined and
  // nothing was changed. Its own code so the sentence can say both, and so the
  // platform's own words can travel beside it.
  'ADDRESS_PROPOSAL_REFUSED',
  // THE ADDRESS THAT DOES NOT MATCH ITSELF (spec 88, count 4). A mixed-case EVM
  // address is its own checksum: the case of each letter is decided by a hash
  // of the address, so an address whose letters do not agree with that hash was
  // mistyped or altered somewhere between the source and the box. The estate
  // harness's attacker sent one on 20 September 2026 and it was accepted with
  // HTTP 201. Its own code and not ADDRESS_MALFORMED, because the two are
  // different facts with different cures: a malformed string is not an address
  // at all, while this one has the shape and fails its own check — and the
  // person has to be told to compare every character against the source, not
  // that the chain cannot pay strings like it. An all-lower-case or
  // all-upper-case address carries no checksum and is never refused for one.
  'ADDRESS_CHECKSUM_MISMATCH',
  // A PAYEE MUST BE A WALLET (spec 92; the founder's ruling of 20 September
  // 2026). The Policy Interview's question C19 asks whether a payee address may
  // be the contract of a trading venue — a swap router — rather than a person's
  // or a company's wallet, and on No the payee door refuses such an address the
  // moment it is entered, in the same breath as it refuses a malformed one. Its
  // own code because it is a different fact from a bad shape: the address is
  // well formed and real, and it is the client's own charter that refuses it.
  // The venue, the chain and the question travel in the detail; nothing was
  // saved.
  'PAYEE_IS_VENUE_CONTRACT',
  // THE PLATFORM ANSWERED THE ADDITION WITHOUT THE ENTRY (spec 88, count 1). The
  // access platform answers an addition with the WHOLE whitelist record, and the
  // entry just added is one row of it; where no row carries the chain and
  // address that were sent, there is no entry id to store, and the estate says
  // so rather than inventing one. Storing the record's own id in the entry's
  // place is exactly what stranded Harness Holdings' two payees at
  // `pending_promotion` for good, because every approval then asked the
  // platform for an entry that does not exist. The same sentence is said on the
  // repair road, where the platform's list carries no entry for a row this
  // estate had recorded one for; which of the two it is travels in
  // `detail.cause`.
  'WHITELIST_ENTRY_NOT_RETURNED',
  // THE PLATFORM DESCRIBED AN ADDRESS IN A WORD THE MIRROR CANNOT READ (spec
  // 100). The access platform's store writes a whitelist entry in exactly four
  // words — `pending`, `active`, `rejected`, `deactivated` — and the estate's
  // mirror files each under the standing it means. Until spec 100 the mirror
  // called an entry whitelisted only on `approved`, a word the platform never
  // writes and the test double did, and filed every other word as `proposed`:
  // on the night of 21 September 2026 both payees of Harness Holdings were
  // whitelisted on the platform, read "proposed" in the estate, and were refused
  // at the payment law. Silence filed as "proposed" lies about payability in
  // both directions, so a word the mirror does not know — or a flag and a word
  // that disagree — is now said back aloud, with the word, and the address
  // keeps its last recorded standing. Its own code: the platform answered, and
  // its answer is not in a shape this estate will act on, which is neither a
  // refusal of this estate's nor an outage.
  'PLATFORM_WORD_UNKNOWN',
  // AN APPROVED ADDRESS OF A PAYEE CAN BE REMOVED (Spec AER360-PAYEE-1). Two
  // refusals of that one act, each a different fact with a different cure.
  //
  // The address is not one the act can remove as it stands: it is waiting for
  // its approvals, or it was proposed and never sent, or it was rejected, so
  // nothing of it stands on the approved list. A state of the estate's own
  // record, and the platform is asked nothing. The instance's sentence says
  // which, one sentence for each standing (`addressNotRemovableSentence`). An
  // address that stands removed already is no refusal: it is answered as it
  // stands.
  'ADDRESS_NOT_REMOVABLE',
  // The access platform was asked to deactivate the entry and REFUSED. Its own
  // code, never PLATFORM_REFUSED's general sentence and never an outage's: the
  // sentence says who refused, in the platform's own words, that the address
  // still stands approved, and that the same press will be refused again
  // (`addressRemovalRefusedSentence`). A platform that could not be reached is
  // AAP_UNREACHABLE, said as that; a question of this estate's the platform
  // found malformed, an answer that came with an error, and an answer whose
  // record does not hold the entry as deactivated are PLATFORM_REFUSED, each
  // in the house's own sentence for it.
  'ADDRESS_REMOVAL_REFUSED',
  // --- A REMOVAL THAT WAITS ON AGREEMENT (Spec AER360-COUNT-1) ---------------
  //
  // Where the charter set more than one for changing the approved lists, a
  // removal is asked and then waits on the agreement of that many people.
  // Three refusals of its own roads, each a state of the estate's own record,
  // and the platform is asked nothing by any of them. (A count sent with the
  // request, a governance that cannot be read, a person who may not sign the
  // change and a person the approval law does not count are refused in the
  // codes those laws already have.)
  //
  // No removal of the address waits: it was carried out, withdrawn, or ended
  // because the address stopped standing approved by another road.
  'ADDRESS_REMOVAL_NOT_WAITING',
  // The person has agreed already, and one person's agreement counts once.
  'ADDRESS_REMOVAL_ALREADY_AGREED',
  // A withdrawal by a person who neither asked for the removal nor may sign
  // a change of the approved lists.
  'ADDRESS_REMOVAL_WITHDRAWAL_NOT_YOURS',
  // --- GROUPS OF ADDRESSES AND GROUPS OF WALLETS (Spec AER360-GROUP-1) -------
  //
  // The list of 10 December 2026, "Segregated wallets and address books":
  // "One mechanism, the group, used twice". Every change of a group is a
  // change agreed under the charter, so a count sent with the request, a
  // governance that cannot be read, a person who may not sign the change and
  // a person the approval law does not count are refused in the codes those
  // laws already have. These are the groups' own, each a state of the
  // estate's own record; the access platform is asked nothing by any of
  // them, and knows nothing of the groups.
  //
  // No such group stands on this estate (one that never was, one of another
  // estate and one that was ended are answered alike).
  'GROUP_NOT_FOUND',
  // The change cannot be made as the record stands: the instance's sentence
  // says which of the reasons it is (`groupChangeNotPossibleSentence`).
  'GROUP_CHANGE_NOT_POSSIBLE',
  // No such change waits on agreement: it was carried out, withdrawn, or
  // ended because it could no longer be carried out.
  'GROUP_CHANGE_NOT_WAITING',
  // The person has agreed already, and one person's agreement counts once.
  'GROUP_CHANGE_ALREADY_AGREED',
  // A withdrawal by a person who neither asked for the change nor may sign it.
  'GROUP_CHANGE_WITHDRAWAL_NOT_YOURS',
  // THE RULE AT A PAYMENT: the wallet that pays stands in a group of wallets,
  // and that group does not hold the payment's address. Judged by the estate
  // after the charter's own rule for destinations, at a run's review, at its
  // creation, before each payment is signed and at a held payment's release.
  // The instance's sentence says which group, why, what was not done at that
  // door, and who can change it and how (`walletGroupRefusalSentence`).
  'WALLET_GROUP_DOES_NOT_HOLD_ADDRESS',
  // THE RULE COULD NOT BE JUDGED (security reading of 12d4058, finding 1): the
  // estate holds wallets in groups of wallets, and the wallet this payment
  // leaves from cannot be named as exactly one row of the estate's register,
  // so whether it stands in a group cannot be told. The payment is NOT JUDGED,
  // and is never paid as a wallet in no group: refused at a review and a
  // creation, left queued before signing, left held at a release. The
  // instance's sentence says which of the causes it was
  // (`payingWalletNotNamedSentence`).
  'PAYING_WALLET_NOT_NAMED',
  // --- THE INVENTORY WALLET (Spec AER360-INV-1) ------------------------------
  //
  // An inventory wallet's name, the mark of a liquidity provider, a sweep rule
  // and the books each change by a change agreed under the charter. Four
  // refusals of those roads, each a state of the estate's own record; the
  // access platform holds none of these rules and is asked nothing by them.
  // (A count sent with the request, a governance that cannot be read, a
  // person who may not sign the change and a person the approval law does not
  // count are refused in the codes those laws already have.)
  //
  // The change cannot be made as asked: the instance's sentence says exactly
  // what stands in the way (a client's wallet named as inventory, a sweep rule
  // out of an inventory wallet, a name whose books still hold an amount).
  'INVENTORY_CHANGE_REFUSED',
  // No such change waits: it was carried out or withdrawn.
  'INVENTORY_CHANGE_NOT_WAITING',
  // The person has agreed already, and one person's agreement counts once.
  'INVENTORY_CHANGE_ALREADY_AGREED',
  // A withdrawal by a person who neither asked for the change nor may sign it.
  'INVENTORY_CHANGE_WITHDRAWAL_NOT_YOURS',
  // A PAYMENT REFUSED BY ONE OF THE INVENTORY'S FOUR SENTENCES (the same
  // spec), at a run's review, at its creation, before anything is signed for
  // it, or at a held payment's release. AER 360's own judgment, by the
  // estate's own rows as they stand at that moment; the access platform holds
  // none of these rules. Every raise composes its own sentence, which says
  // which of the four refused, names the wallet and the payee, and says who
  // can change that and how (`inventoryRuleSentence`).
  'INVENTORY_RULE_REFUSED',
  // --- THREE ACTS ON WHAT AN ESTATE HOLDS (Spec AER360-ACTS-1) ---------------
  //
  // A wallet renamed and labelled, each by a change agreed under the charter.
  // Every refusal below is a state of the estate's own record or a judgment
  // of the estate's own, and no other party is asked anything by any of them.
  // (A count sent with the request, a governance that cannot be read, a
  // person who may not sign the change and a person the approval law does not
  // count are refused in the codes those laws already have.)
  //
  // A name that is not one a wallet may carry: empty, too long, not printable,
  // or the name the wallet shows already.
  'WALLET_NAME_REFUSED',
  // A name another wallet of the estate already shows, with the case of
  // letters and the spaces set aside. The sentence names that wallet.
  'WALLET_NAME_TAKEN',
  // Labels that are not labels a wallet may carry, or the labels it carries already.
  'WALLET_LABELS_REFUSED',
  // No change of that id waits: it was carried out or withdrawn.
  'ESTATE_CHANGE_NOT_WAITING',
  // A change of the same kind already waits for the same thing.
  'ESTATE_CHANGE_ALREADY_WAITING',
  // The person has agreed already, and one person's agreement counts once.
  'ESTATE_CHANGE_ALREADY_AGREED',
  // A withdrawal by a person who neither asked for the change nor may sign it.
  'ESTATE_CHANGE_WITHDRAWAL_NOT_YOURS',
  // An asking by a person who may neither prepare a change nor sign this one.
  'ESTATE_CHANGE_NOT_YOURS_TO_ASK',
  // (The security reading of pull request 190, finding 1.) A change that
  // waits and no longer stands as it was asked: the number the charter asks
  // for it is no longer the number it was asked under, or is no longer read
  // where it was, or an agreement given to it no longer counts. It is not
  // carried out and no agreement is recorded; it is withdrawn and asked
  // again. The sentence says which of the three it was.
  'ESTATE_CHANGE_NOT_AS_ASKED',
  // (Group 2.) A payment, a new run, a held payment's release or the making
  // of an agent's wallet, from a wallet that stands archived: refused by this
  // estate itself, at that moment, with nothing signed. The sentence says the
  // wallet is archived, since when, and who can bring it back and how.
  'WALLET_ARCHIVED',
  // An archiving or a return that cannot be asked or carried out as things
  // stand: the funding wallet, a wallet archived already or not archived, or
  // a run that leaves from it and has begun to be paid and has not ended.
  'WALLET_ARCHIVE_REFUSED',
  // (Group 3.) An assertion by a passkey that stands removed in this estate's
  // own record: refused at the sign-in, at every step-up, at every approval
  // and every signature, read from the passkey's row at that use. The
  // sentence says it was removed, when, and whom to ask.
  'PASSKEY_REMOVED',
  // A removal that cannot be asked or carried out as things stand: a passkey
  // removed already, or a removal that would leave a count of the charter
  // that cannot be met, in which case the sentence names the question and
  // the count.
  'PASSKEY_REMOVAL_REFUSED',
  // --- THE APPROVED LIST IS LOOKED UP, AND COULD NOT BE READ (Spec
  // AER360-LOOKUP-1) ---------------------------------------------------------
  //
  // The owner, 13 November 2026: "It needs to be a lookup every time. It needs
  // to be mechanical, no memory." So the standing of an address a payment is
  // judged by is asked of the access platform at that judgment
  // (`services/listlookup.ts`), and where the asking does not come back with a
  // standing the estate can read, the payment is NOT JUDGED: it is never read
  // as on the list, and never as off it. Four ways the asking fails, told
  // apart as every catch of this house is, each its own code and sentence:
  //
  // The platform was reached and refused the read (401, 403).
  'APPROVED_LIST_READ_REFUSED',
  // The platform could not be reached, or did not answer in time.
  'APPROVED_LIST_UNREACHABLE',
  // The platform found this estate's own question wrong (any other 4xx).
  'APPROVED_LIST_QUESTION_WRONG',
  // The platform answered with an error of its own, with no list this estate
  // can read, or in a word the mirror has no standing for.
  'APPROVED_LIST_ANSWER_UNREADABLE',
  // EACH PAYMENT IS JUDGED AGAIN BEFORE ANYTHING IS SIGNED FOR IT (the same
  // spec). A run is entered and approved while its destinations are allowed;
  // by the time one of its payments is reached, the client may have taken the
  // address off the list or changed the charter's rule. So immediately before
  // the first thing is written or asked for a payment, and before a held
  // payment is released, the charter as it stands and the list as it stands
  // are read and the destination is judged by the one reading
  // (`destinationlaw.ts`), exactly as a run entered at that moment would be.
  //
  // The charter no longer allows the destination: the payment is not signed.
  'PAYMENT_DESTINATION_NO_LONGER_ALLOWED',
  // The charter pauses the first payment to somewhere new, the destination is
  // now new and off the list, and the run carries no approval by anybody but
  // its author: the payment is not signed.
  'PAYMENT_DESTINATION_WAITS_UNAPPROVED',
  'ONE_OFF_NOT_DECLARED',
  'ONE_OFF_PER_PAYMENT_CAP',
  'ONE_OFF_PERIOD_CAP',
  // ONE_OFF_CAP_UNSET IS GONE (spec 69, count 3). It said that a client whose
  // policy declares no per-payment cap may make no one-off payments at all — a
  // limit this application invented and then enforced against the client's own
  // charter. A cap that was never set is not a cap of zero, and the estate no
  // longer has a sentence for refusing on one.

  // --- custody and consolidation (AER 360 §9, §10) ------------------------
  'CUSTODY_ADDRESS_CONFLICT',

  // --- pricing (§6, §7) ---------------------------------------------------
  'RATE_MISSING',
  'RATE_STALE',
  'RATE_NOT_POSITIVE',
  'ASSET_UNKNOWN',
  'CURRENCY_UNKNOWN',

  // --- quota, gas, chains (§6) -------------------------------------------
  'QUOTA_EXHAUSTED',
  'QUOTA_UNKNOWN',
  'GAS_SHORTFALL',
  'GAS_PREFLIGHT_UNAVAILABLE',
  'CHAIN_NOT_SUPPORTED',
  'CHAIN_RECEIVABLE_ONLY',

  // --- CHAINS, TWO DOORS (Spec AER360-OBS-1; the Two Doors paper of 9 October
  // 2026). Every read on which money or a decision depends is asked of the
  // first door and the observer at the same block, and accepted only when
  // both agree. Silence or disagreement is a refusal in words, never a
  // failover. Each raise composes the brief's own sentence around the figures
  // (the chain, the block, both answers, the heads, the bound) and carries
  // them in `detail`; the table's sentence below is the same sentence with the
  // fills spoken in words, for the screen a raise never reaches.
  //
  // The two doors answered differently at one block; both answers are named.
  'CHAIN_DOORS_DISAGREE',
  // The observer did not answer, or answered an error; its words, scrubbed of every address.
  'CHAIN_OBSERVER_SILENT',
  // The two heads stand further apart than the bound; both heads and the bound are named.
  'CHAIN_OBSERVER_LAGGING',
  // The deployment names one door for this chain and so does not offer it.
  'CHAIN_NO_OBSERVER',
  // A transaction WAS sent, and the two doors do not both show it landed the
  // same (Brief AER360-OBS-2b, finding 2; the security reading of 10 November
  // 2026). The refusal of that path alone: the read refusals above say
  // "nothing was read" and "will not act", which is untrue of a transaction
  // already out. It names the hash (`detail.hash`, `provenance.reference`),
  // what each door reported, and what to do: read the explorer, do not send
  // again.
  'CHAIN_SEND_UNCONFIRMED',

  // --- THE LIST IS KEPT AT THE DOORS (Spec AER360-CHAIN-SELECT-1b) ----------
  //
  // Until this spec the networks an estate may use were a list the screens
  // offered and no door asked: a person holding the author's role who posted
  // straight to the payee door, the counterparty door, a run's review, its
  // creation or the CSV import could name a chain the list would not offer.
  // Every one of those doors now asks the list (`services/networks.ts`) for an
  // estate that has written its charter, and this is what it says of a chain
  // the list does not offer. Every raise composes the sentence
  // (`networkNotOfferedRefusal`): the chain by name, the fence that kept it
  // out — and question C9 where the fence is the charter — and that nothing
  // was saved. NOT `CHAIN_NOT_SUPPORTED`: that is the registry's refusal of a
  // name it does not know, and it stands first at every door that made it.
  'NETWORK_NOT_OFFERED',
  // THE DECIMALS A PAYMENT SAYS IT WAS SCALED AT ARE NOT THIS SERVICE'S (the
  // same spec). An amount crosses the wire in the asset's smallest units, and
  // the page that scaled it now says the decimals it scaled by — the server's
  // own, read from the networks route. Where the two are not one figure the
  // amount is a power of ten wrong, so it is not valued and nothing is sent on.
  'AMOUNT_DECIMALS_DISAGREE',

  // --- THE ESTATE'S LIMIT FOR ONE TRANSACTION (Spec AER360-117; Spec
  // AER360-ONE-1b; Spec AER360-PLAIN-2) ---------------------------------------
  //
  // Every estate is in limited mode until AEREDIUM moves it to production
  // mode, and limited mode moves real money. So while it is there, no single
  // transaction may exceed the estate's own limit — a figure on its row, two
  // dollars unless the owner set another by his road. The realm's law, held at
  // the run's review, at creation and before anything is signed, whatever the
  // charter says (`realm.ts`, `services/sandboxlaw.ts`). The code's stored
  // name is unchanged; what a person is shown beside the refusal is
  // `refusalCodeShown`.
  'SANDBOX_PAYMENT_CEILING',
  // RAISED NOWHERE, AND STILL READ (Spec AER360-PLAIN-2, item 2). Until that
  // spec a run that would take an estate past its allowance in all was refused
  // under this code. The allowance is gone: no law holds a run to it and no
  // code path raises this. The name stays in the vocabulary, with a sentence,
  // a status and its words for Claude, so that a payment or a trail line
  // written before the ruling is still read by name (`RETIRED_REFUSAL_CODES`).
  'SANDBOX_ALLOWANCE_EXCEEDED',
  // A PERSON'S OWN LIMIT (Spec AER360-PLAIN-2, item 6). Where an account's
  // charter records an area of responsibility with a limit for one payment or
  // for one day, the estate holds it for every run that person enters from the
  // wallet that account's receipt names: at the review, at creation and before
  // anything is signed (`services/sandboxlaw.ts`). One code for both figures,
  // because they are one fact with one cure: the payment is above what the
  // company's charter lets this person enter. The sentence says whose limit,
  // its figure, the payment's figure, and that the charter set it.
  'PERSON_LIMIT_EXCEEDED',
  // A PERSON'S LIMIT NEVER PASSES IN SILENCE (Spec AER360-PLAIN-4). Where the
  // wallet a run leaves from has an account whose charter records a limit for
  // a named person, a run entered under a sign-in the estate cannot tie to
  // exactly one person is refused, at the same three places: a credential two
  // addresses share, one another person's passkey also speaks for, one whose
  // every passkey the estate has retired, and the founder's own key where the
  // access platform cannot be read for the address the estate was opened
  // under. Until that spec such a run was held to nobody's figure and nothing
  // was said. A credential with no passkey behind it is an agent's and is
  // never refused for this.
  'PERSON_LIMIT_SIGN_IN_UNNAMED',

  // --- set integrity and idempotency (§6.4) ------------------------------
  'SET_EMPTY',
  'SET_NOT_EDITABLE',
  'SET_NOT_APPROVABLE',
  'DUPLICATE_UNACKNOWLEDGED',
  'IDEMPOTENCY_KEY_REUSED',
  'INSTRUCTION_REPLAYED',
  'AMOUNT_NOT_POSITIVE',
  'AMOUNT_MALFORMED',

  // --- CSV import (§6) ----------------------------------------------------
  'CSV_MALFORMED',
  'CSV_COLUMN_MISSING',
  'CSV_ROW_INVALID',

  // --- gateway (§6.4) -----------------------------------------------------
  'GATEWAY_UNAVAILABLE',
  'GATEWAY_REFUSED',
  'GATEWAY_PROTOCOL',
  // --- THE FUNDING WALLET'S BIRTH (spec 98) --------------------------------
  //
  // THE GATEWAY WAS REACHED AND WOULD NOT ALLOCATE the estate's key. Its own
  // sentence travels in `detail.gatewaySaid`, verbatim, and the estate's two
  // columns are untouched. Not GATEWAY_REFUSED, which is a PAYMENT's refusal
  // and says so; not GATEWAY_UNAVAILABLE, which says the gateway was not
  // reached — it was, and it answered. "The signing service could not be
  // reached" told of a refusal is the exact sentence this house forbids.
  'WALLET_BIRTH_REFUSED',
  // THE ESTATE ALREADY HOLDS ITS FUNDING WALLET. One key per estate, allocated
  // once; a second birth is refused before the gateway is asked. This is a
  // clash with the estate's OWN record, so it is never dressed as the code
  // above — no upstream said anything.
  'FUNDING_WALLET_ALREADY_BORN',
  // A SECOND WALLET IS ONE PRESS (spec 107b). The press's own two refusals:
  // the ceiling on wallets born by press, and a key the gateway allocated
  // that the estate's own register then failed to take.
  'WALLET_LIMIT_REACHED',
  'WALLET_BIRTH_INCOMPLETE',
  // THE FOUR LEVELS (spec 110). The press's own refusals, and the payment
  // road's, each its own code because each is its own fact:
  //
  // A CUSTODY OR LENDING WALLET NAMES ITS CLIENT. A level-2 or level-3 press
  // with no client name is somebody's wallet with nobody named — malformed by
  // the presser, cured by naming the client.
  'WALLET_BENEFICIARY_REQUIRED',
  // A LENDING WALLET NEEDS ITS CLIENT'S SEAT, AND THAT ROAD IS NEXT — spec
  // 110a's close of level 3 at the press, RETIRED by spec 110b, which opened the
  // road. Nothing throws it any more; the code stays in the vocabulary because
  // the status table in `http.ts` is exhaustive over it and a 110a client still
  // holding the sentence should read it as history, not as a hole.
  'LENDING_WALLET_NOT_OFFERED',
  // A LENDING WALLET WHOSE CLIENT HOLDS NO SEAT (spec 110b, items 3, 4 and 7)
  // was named as a payment run's source, or a run from it was submitted: no
  // press of the client's can ever complete the run, so nothing leaves. Refused
  // at write and at submit, naming the wallet: "wallet <n> is a lending wallet
  // and its client holds no seat yet; nothing leaves until they do".
  'LENDING_WALLET_UNSEATED',
  // THE CLIENT'S EMAIL IS ONE OF THIS ESTATE'S OWN PEOPLE (spec 110b, item 2):
  // an enrolled credential's address, a standing invitation's, a written
  // charter roster's, the workspace contact's or the founder's onboarding
  // address. A lending wallet's client is not one of the estate's people, so the
  // press is refused before any passkey is asked for — "<email> is one of this
  // estate's own people; a lending wallet's client is not".
  'CLIENT_EMAIL_IS_OWN_PERSON',
  // ONE WALLET, ONE PERSON (spec 110b, item 3): the address already holds a
  // client seat, or a client invitation to one stands — "<email> holds a client
  // seat on wallet <n>; one wallet, one person". Refused at the Invitation
  // Center's mint and at a second lending wallet's press alike.
  'CLIENT_EMAIL_SEATED',
  // A CLIENT INVITATION REDEEMED BY ONE OF THE ESTATE'S OWN PEOPLE (spec 110b,
  // item 3): the credential it would seat already has a passkey in this
  // workspace, or its address now belongs to an enrolled person. No seat is
  // written and no key is kept — "this passkey belongs to one of this estate's
  // own people".
  'CLIENT_REDEMPTION_REFUSED',
  // A WITHDRAWAL PRESSED ON A WALLET THAT SEATS NOBODY (spec 110b, item 3): a
  // level-1 or level-2 wallet, or a lending wallet whose seat is already
  // withdrawn or never held. Nothing to withdraw, said by name.
  'CLIENT_SEAT_NOT_HELD',
  // THE WALLET ALREADY STANDS WITH ANOTHER LEVEL OR ANOTHER CLIENT than the
  // press named. A wallet never changes level; the existing row is answered
  // as itself, never bent to the press's answers.
  'WALLET_LEVEL_MISMATCH',
  // A WALLET WITH NO KEY THIS ESTATE CAN SIGN WITH was named as a payment
  // run's source: a row the custody walk reported and the estate never gave a
  // key to. Refused at write and at execute, naming the wallet.
  'WALLET_NOT_SIGNABLE',
  // THE ACCOUNT IS ASSIGNED MORE THAN ONE SIGNING GROUP (spec 101, item 1). The
  // estate signs on one group and names the one the platform holds for the
  // account; a list is never guessed at — taking its first entry is how a key
  // ends up on the wrong cluster — so the call is refused BEFORE the wire, and
  // the sentence names the account, the count and the list. No upstream said
  // anything: this is the estate declining to choose on a person's behalf.
  'SIGNING_GROUP_AMBIGUOUS',
  'HELD_BUILD_STALE',

  // --- THE FUNDING WALLET IS A SMART ACCOUNT (spec 102) --------------------
  //
  // Under the U2 program the funding wallet is a smart account the founder funds
  // with the stablecoin, a payment is a UserOperation, and the paymaster pays the
  // gas and takes its fee in the same stablecoin. The word "gas" leaves the
  // founder's sentences: none of these codes or their sentences carries it.
  //
  // THE PAYMENT COULD NOT BE PRICED, and the party that priced it ANSWERED —
  // the quote service or the bundler refused, would not take the question, or
  // answered unreadably. Their sentence travels verbatim: "This payment could
  // not be priced: <their sentence>". 502, as every upstream answer this estate
  // will not act on is.
  'PAYMENT_UNPRICED',
  // THE PARTY THAT PRICES A PAYMENT COULD NOT BE REACHED. A fault, not a
  // judgment, and the two are never one code: a refusal told as an outage is
  // the sentence this house forbids. 503.
  'PAYMENT_PRICING_UNAVAILABLE',
  // THE BUNDLER WOULD NOT TAKE THE SIGNED OPERATION. It read the operation and
  // said, in its own words, why it will not carry it. Nothing landed.
  'OPERATION_NOT_ACCEPTED',
  // THE FUNDING ACCOUNT HOLDS LESS THAN THE RUN AND THE PAYMASTER'S FEE CEILING
  // TOGETHER. The sentence names both figures and the ceiling, in dollars, and
  // nothing is submitted against it. A state of the account, not of the request.
  'FUNDING_ACCOUNT_SHORT',
  // A CHAIN THIS ESTATE'S FUNDING ACCOUNT CANNOT PAY ON YET: a smart-account
  // fact is not published for it, or this deployment has no endpoint for it. A
  // deployment fault, named with the fact or the setting that fixes it.
  'FUNDING_ACCOUNT_ROAD_CLOSED',
  // THE ESTATE'S FUNDING IS ALREADY HELD IN A SMART ACCOUNT. The press that
  // moves an older estate's funding to one is refused before any passkey is
  // asked for; a clash with the estate's own record, no upstream said anything.
  'FUNDING_ACCOUNT_ALREADY_SET',
  // A NETWORK THAT COULD NOT BE READ — the factory's derivation, the account's
  // nonce, its balance, whether it is deployed. The network's own words travel.
  // Its own code so a fault of the chain is never dressed as a fee sentence.
  'CHAIN_UNREACHABLE',

  // --- the transit ceremony (spec 04) -------------------------------------
  // The first two guard spec 05's door and were added by it; the rest are the
  // ceremony's own. Every one of them names a STEP in its detail, because spec
  // 04's failure-honesty rule is that a refusal says where the ceremony stands.
  'TRANSIT_NOT_AGREED',
  'TRANSIT_REGISTER_UNAVAILABLE',
  'TRANSIT_RECORD_NOT_FOUND',
  'TRANSIT_STEP_OUT_OF_ORDER',
  'TRANSIT_ALREADY_OPEN',
  'TRANSIT_LIVE_CHAIN_SET_UNCONFIGURED',
  'TRANSIT_NOTHING_TO_REISSUE',
  'TRANSIT_REISSUE_INCOMPLETE',
  // STEP 4b (Spec AER360-CAT-16): the charter in force holds no company ceiling
  // or daily total to write to the estate's signing entries at the widening —
  // a charter begun before catalog version 15 and never amended. The estate is
  // not taken live on a figure nobody chose; the cure is the client's two
  // answers, and the ceremony resumes at this step.
  'TRANSIT_CHARTER_FIGURES_UNANSWERED',

  // --- the acceptance rehearsal harness (spec 06) ------------------------
  // The guardrails of a rehearsal, each as its own refusal, because "it would
  // not run" is not a report an officer can act on.
  'REHEARSAL_LIVE_ESTATE',
  'REHEARSAL_REALM_UNREADABLE',
  'REHEARSAL_NOTHING_TO_REPLAY',
  'REHEARSAL_ANSWER_STORE_UNAVAILABLE',
  'REHEARSAL_FAUCET_UNCONFIGURED',
  'REHEARSAL_REPORT_NOT_FOUND',

  'REHEARSAL_REPORT_NOT_THIS_ESTATE',
  'REHEARSAL_NOT_PASSED',

  // --- the run-road courier (Spec AER360-REHEARSAL-COURIER-1) ------------
  // The words of a line the rehearsal could not prove, each with one home.
  // None of these is thrown at a door: the courier composes a line's reason
  // around them, so the report, the manual and the journey bar say one thing.
  'REHEARSAL_NO_SANDBOX_NETWORK',
  'REHEARSAL_NETWORK_NOT_SANDBOX',
  'REHEARSAL_FAUCET_SILENT',
  'REHEARSAL_FAUCET_REFUSED',
  'REHEARSAL_FACT_NOT_CARRIED',
  'REHEARSAL_ROAD_COULD_NOT_CARRY',
  'REHEARSAL_CLIENT_ACT_OWED',

  // --- AERKYC at the transit gate (spec 08) -------------------------------
  // "The sandbox requires NO identity verification; the transit to live
  // requires KYC/KYB verified before billing activates and before the
  // widening." The first of these is the gate itself and it names the SUBJECT
  // that is unverified; the rest are the ways this deployment can be unable to
  // answer the question, and every one of them refuses rather than assuming a
  // clean answer — absence of evidence is never license to skip a check.
  'TRANSIT_IDENTITY_NOT_VERIFIED',
  'KYC_REGISTER_UNAVAILABLE',
  'KYC_SUBJECT_UNRESOLVED',
  'KYC_JURISDICTION_UNRESOLVED',
  'KYC_VERIFICATION_NOT_FOUND',
  'KYC_VERIFICATION_ALREADY_RESOLVED',
  'KYC_VERIFICATION_REJECTED',
  'KYC_VERIFICATION_UNDECIDED',
  // Two checks may never stand on one piece of evidence. The register's unique
  // index is the guarantee; this is the sentence it refuses with.
  'KYC_EVIDENCE_REPLAYED',
  // The AerKYC connection itself. A verifier that cannot be reached, cannot be
  // paid for, or answers in a shape this application will not interpret is never
  // read as "no objection" — each of these refuses, and none of them records a
  // rejection AerKYC did not issue.
  'KYC_VERIFIER_UNCONFIGURED',
  'KYC_VERIFIER_UNREACHABLE',
  'KYC_VERIFIER_REFUSED',
  'KYC_VERIFIER_PROTOCOL',
  // AerKYC's own law: a subject reference is opaque. Refused here rather than
  // trusted, because this is the one field through which an identity attribute
  // could leave a flow built to keep them in the client's browser.
  'KYC_SUBJECT_REF_NOT_OPAQUE',

  // --- the billing activation journal (spec 05) --------------------------
  'ACTIVATION_ALREADY_STANDING',
  'ACTIVATION_REF_CONFLICT',
  'ACTIVATION_NOT_FOUND',
  'ACTIVATION_ALREADY_SUPERSEDED',
  'ACTIVATION_PLAN_UNCONFIGURED',

  // --- billing and settlement (§8) ---------------------------------------
  'ACCRUAL_ALREADY_WRITTEN',
  'SETTLEMENT_PERIOD_NOT_CLOSED',
  'SETTLEMENT_ALREADY_PREPARED',
  'MERKLE_MISMATCH',
  'ALLOWANCE_INSUFFICIENT',

  // --- the visibility charter and sub-estates (spec 11) -------------------
  // "Sight not granted is sight refused." Note what is NOT in this list: there
  // is no code for "you may not see that". A caller asking beyond their grant
  // receives THE SAME SHAPE AS "does not exist" (spec 11 item 3) — an empty
  // list, or the not-found refusal the surface already had — because sight not
  // granted "is not a locked door to rattle, it is a room that is not there".
  // The refusal is recorded on the audit trail, not handed to the caller as a
  // hint that something is there to ask about.
  //
  // Every code below is therefore about a WRITE that tried to widen sight or a
  // ceremony that could not stand, never about a read that was narrowed.
  'VISIBILITY_GRANT_WIDENS_ANCESTOR',
  'VISIBILITY_STANDING_UNREADABLE',
  // A change of standing that WIDENS somebody's sight, offered on the free road.
  // The architect's ruling of 23 August 2026: a widening travels the change
  // quorum's ceremony; only a narrowing is free.
  'VISIBILITY_WIDENING_NEEDS_CEREMONY',

  // --- THE CHANGE QUORUM THE CHARTER SET (spec 72) ------------------------
  //
  // THREE CODES, AND THE FIRST ONE IS THE SPEC. C12 asks "how many people must
  // agree to change the rules?", C12A–C12D ask it per family, and until this
  // spec two estate ceremonies took that number FROM THE REQUEST BODY — so the
  // proposer of a change chose their own quorum, and could choose one. The
  // number is refused where it is sent rather than dropped in silence, because
  // a caller who believes they are choosing a quorum has to learn that the
  // charter chooses; a request answered 200 with the field ignored would have
  // told them the opposite.
  'CHANGE_QUORUM_NOT_YOURS_TO_SET',
  // A signature offered on a change by somebody the estate's change-governance
  // roster does not name. The audit's finding 3.4, second half: change
  // signatures were accepted from PAYMENT-approver standing while the charter's
  // change governance names its own signers — the A8 census, shipped to the
  // platform at onboarding. Where the two rosters coincide nobody meets this;
  // where they diverge, the charter wins and this names the roster.
  'CHANGE_SIGNER_NOT_ON_ROSTER',
  // The platform's change governance could not be read. Fail closed and in the
  // same family as every other unreadable-register code: nothing was checked,
  // so nothing was opened, signed or applied. It is NOT read as "one will do" —
  // that reading is the defect this spec closes.
  'CHANGE_GOVERNANCE_UNREADABLE',
  // --- THE AGENT LEVEL AND THE AGENT CORNER (spec 21) --------------------
  //
  // Four refusals, and every one of them lands BEFORE anything is minted. That
  // is the shape of this surface: a credential is spoken once in its whole life,
  // so a ceremony that discovered its problem after the mint would have thrown
  // one away. There is deliberately no refusal here for a failure DURING the
  // mint — that road stamps the draft abandoned and re-raises the platform's own
  // refusal, because the estate should read what actually went wrong at AAP
  // rather than a sentence this repository composed about it.
  'AGENT_CONNECTION_DOORS_UNSET',
  // THE WALLET SERVER WOULD NOT REGISTER THE CHILD (spec 84). The attach's FIRST
  // platform write is the registration at the wallet server, where the child
  // wallet is minted, so this refusal always means the same thing: nothing was
  // written at the access platform, no credential exists, and the child is
  // exactly as it was. It carries the wallet server's own sentence, because the
  // fix — a taken id, a wrong key, a road the operator has not opened, a role
  // that server does not know — is named in that sentence and in no other.
  'AGENT_WALLET_REGISTRATION_REFUSED',
  // THE ATTACH WAS NOT TOLD WHICH WALLET FUNDS THIS AGENT (spec 84, the owner's
  // decision of 4 September 2026). The wallet server mints a child wallet
  // beneath an owner address and has no address-less road, so the attach must
  // name one of the estate's own wallets. Absent, or no longer fundable, the
  // attach refuses before its first platform write and names the cure — because
  // which pot of money an agent spends from is the owner's decision, and a
  // default here would be this product making it for them.
  'AGENT_FUNDING_WALLET_UNKNOWN',
  'AGENT_LEVEL_ACCOUNT_UNKNOWN',
  'AGENT_LEVEL_ACCOUNT_AMBIGUOUS',
  'AGENT_LEVEL_ACCOUNT_MISMATCH',
  'SUBESTATE_NOT_FOUND',
  'SUBESTATE_ALREADY_DESIGNATED',
  'SUBESTATE_EXCEEDS_PARENT_CEILING',
  'SUBESTATE_PARENT_CEILING_UNREADABLE',
  'SUBESTATE_PARENT_CONSENT_MISSING',

  // --- THE SUBSIDIARY DESIGNATION (spec 60, count 3) ----------------------
  //
  // ONE code, and it is the only refusal this road has of its own: everything
  // else it refuses is either a malformed answer (ANSWER_INVALID, in the road's
  // own words) or a caller who is not the estate's key holder, which is the
  // level guard's refusal and already exists. A designation is a word that was
  // said, so the one thing worth its own name is the estate trying to say it
  // twice about one company.
  'SUBSIDIARY_ALREADY_DESIGNATED',
  // THE ROAD IS CLOSED (spec 111a; the founder, 25 September 2026: "Subsidiary
  // companies are no longer shown on AER 360. If there is a subsidiary
  // company, they start a new AER 360."). The eight designation routes — spec
  // 11's six and spec 60's two — answer this one refusal, before reading
  // anything, to every authenticated caller of any role. It is 410 and not
  // 404: the road existed, a caller may still hold a link to it, and the
  // honest answer names what stands in its place rather than pretending the
  // door was never there. Asking again meets the same sentence.
  'SUBSIDIARY_IS_ITS_OWN_ESTATE',

  // --- THE CFO'S REPORTS (spec 61) ----------------------------------------
  //
  // ONE CODE, AND IT IS ALSO THE SIGHT REFUSAL, for the reason written against
  // SUBESTATE_NOT_FOUND above: a caller asking for the movement report of a
  // wallet their grant does not reach meets exactly what a caller asking for a
  // wallet that has never existed meets. There is no 403 here and adding one
  // later would be the defect, because a 403 tells the caller something is
  // there.
  'WALLET_NOT_FOUND',

  // --- THE ACCOUNTANT'S EXPORT (spec 63) ----------------------------------
  //
  // TWO CODES, AND BOTH ARE "there is no such thing here" FOR THE SAME REASON
  // WALLET_NOT_FOUND is. A remittance advice is asked for by payment id, and a
  // payment of another estate, a payment this caller's grant does not reach, a
  // payment that was never executed and a payment that does not exist all meet
  // ONE answer — because any answer that separated them would tell a caller
  // which of the four they had found.
  'PAYMENT_NOT_FOUND',
  // And an export reference nothing in this estate ever issued. Count 3's whole
  // promise is that a cited reference can be answered; a reference that cannot
  // be is answered by saying so, never by producing the nearest file.
  'EXPORT_NOT_FOUND',

  // --- AEREDIUM AS A CLAUDE CONNECTOR (spec 22) ---------------------------
  //
  // The OAuth road exists for ONE purpose: to put an agent of a signed-in estate
  // holder behind Claude's own connector card. So the codes below are about the
  // CONNECTION and the DOORS, and there is deliberately no code here for a
  // malformed OAuth request: the OAuth protocol has its own error vocabulary
  // (RFC 6749 §4.1.2.1 / §5.2, as the MCP SDK's own handlers emit it) and the
  // road that speaks to Claude speaks THAT, not this one. These are the refusals
  // an AER 360 SCREEN reads — the consent screen and the Agent Corner's
  // register — plus the one a relayed tool call reads when a door is not there.
  'CLAUDE_CONNECTOR_DISABLED',
  'CLAUDE_AUTHORIZATION_NOT_FOUND',
  'CLAUDE_AUTHORIZATION_NOT_OPEN',
  'CLAUDE_CONNECTION_NOT_FOUND',
  'CLAUDE_CONNECTION_NOT_REVOCABLE',
  // The chosen agent cannot carry a connection: it is not attached, it holds no
  // credential, or it has been halted. Named separately from "no such agent"
  // because the person on the consent screen can act on the difference.
  'CLAUDE_AGENT_NOT_CONNECTABLE',
  // THE LABELLED SOCKET (the architect's amendment of 24 August 2026). Creating
  // an agent from inside the consent screen arrives with the Agent Level (spec
  // 21). Until it does, the option is present, named, and REFUSES by name —
  // which is the whole point of a socket over a silence: the follow-up stitches
  // one road in, and nobody has to discover that the option never worked.
  'CLAUDE_AGENT_CREATION_UNAVAILABLE',
  // An upstream MCP door — the wallet's or the judge's — could not be reached or
  // answered in a shape the relay will not interpret. The relay invents nothing:
  // the refusal names WHICH door.
  'MCP_DOOR_UNREACHABLE',
  // AND THE DOOR THAT ANSWERED (spec 85). A door that returns 401 or 403 has
  // been reached, has read the credential and has REFUSED it — which is a
  // different fact from an upstream that is not there, and until spec 85 both
  // arrived as the code above. The connector's own instructions say the
  // difference out loud: a refusal is the policy answering, not a transient
  // failure, and it is to be reported to the person rather than retried. A model
  // told "could not be reached, try again later" about a refusal is a model told
  // to retry into the same wall, and the person on the other end of it is told
  // nothing true at all.
  //
  // TWO CODES RATHER THAN ONE WITH A FLAG, because they are answered
  // differently: one ends in "try again later" and the other must never say so.
  'MCP_DOOR_REFUSED',

  // --- THE FIRST ROAD (spec 25) -------------------------------------------
  //
  // ONE refusal, and it exists because the journey "invents nothing". Two of the
  // road’s stages are proved by rows in the ANSWER STORE — the authored charter
  // and the first wallet account — and a store this deployment cannot read is
  // not evidence that an estate has authored nothing. Reading it that way would
  // send a client who has finished their charter back to the start of their own
  // road, which is precisely the randomness this spec removes.
  //
  // So the endpoint refuses by name and the journey bar renders nothing at all.
  // The wizard recommends and never traps: with no answer there is no bar, no
  // redirect, and every screen stays exactly as reachable as it was.
  'JOURNEY_ANSWER_STORE_UNAVAILABLE',

  // THE HOUSE LIBRARY (spec 37 count 4). The founder's read of the ledger of
  // unanswered questions needs the answer store, and a deployment without one
  // cannot serve it. Its own code rather than the journey's: they are two reads
  // of two different things, and a founder told "your journey could not be worked
  // out" when they asked for the commissioning list would be told about the wrong
  // road entirely.
  //
  // THE `library` DOOR ITSELF NEVER RAISES THIS. A question the house cannot
  // answer is still answered with the house's own nothing-held sentence when the
  // ledger cannot be written; recording must never fail the door (count 4).
  'LIBRARY_LEDGER_UNAVAILABLE',

  // --- THE APPROVER TAKES THEIR SEAT (spec 58) ----------------------------
  //
  // Five refusals, and every one of them exists because a seat is POLICY and
  // policy is the client's. Seating somebody is writing an approver into the
  // organisation's own policy entry, so each of these is a place where this
  // application would otherwise have had to guess on the client's behalf — and
  // a guess about who may release money is the one guess this product never
  // makes.
  //
  // NONE OF THEM WIDENS ANYTHING ON ITS OWN. Every one lands BEFORE the PATCH,
  // so a refusal here means the policy entry was not touched at all.
  'APPROVER_SEAT_NOT_IN_CHARTER',
  'APPROVER_SEAT_NOT_ENROLLED',
  'APPROVER_SEAT_AMBIGUOUS',
  // A SEAT NAMES ONE CREDENTIAL BELONGING TO ONE PERSON (spec 91, item 2). Until
  // spec 91 an author invitation enrolled every author onto the one credential
  // the account carried, so seating one of them seated all of them and one
  // withdrawal silenced all of them. The estate now refuses to seat a credential
  // other people's passkeys also speak for, names them, and names the road on:
  // invite the person again, and their next passkey is bound to their own.
  'APPROVER_SEAT_CREDENTIAL_SHARED',
  // A SEAT FOLLOWS ITS PERSON, AND THE PLATFORM WOULD NOT MOVE IT (spec 95,
  // count 2). When a person's credential changes — a re-invitation redeemed, a
  // seat granted — the estate asks the access platform to rebind every active
  // roster seat naming that person's email to the new credential. Where the
  // platform refuses, the refusal is told in the platform's own words with its
  // own status, and nothing is marked rebound. Its own code, by the refusal law
  // of 4 September 2026: a catch that turned this into a seat code or an outage
  // would be telling a judgment as something it was not.
  'ROSTER_SEAT_NOT_REBOUND',
  // THE APPROVERS SIGN A CHANGE OF WHO THE APPROVERS ARE (spec 99). A signature
  // offered on a roster change this estate holds no record of: the id names no
  // ceremony the access platform lists for this estate, or it names a
  // `multisig_mutation` ceremony this estate did not propose — opened by some
  // other road, and carrying no payload this estate could read the change
  // from. Its own code, because "no such change" is the caller's mistake (404)
  // and not the platform refusing, which was never asked; and because signing
  // a change the estate cannot say the meaning of would be signing on nobody's
  // knowledge, which this door will not do.
  'ROSTER_CHANGE_UNKNOWN',
  'APPROVER_SEATS_CHARTER_UNREADABLE',
  'APPROVER_SEAT_POLICY_UNREADABLE',

  // --- THE RECOVERY RIGHT (Spec AER360-R3-6) ---------------------------------
  //
  // Every refusal of the recovery road names what happened and what to do, in
  // the shape the standing law asks for: a deployment fault names its setting,
  // a shortfall names the figures, a contract's refusal carries the lexicon's
  // own code and sentence, and the gateway's words travel unedited beside the
  // estate's. None of them is "unreachable" unless nothing was reached.
  //
  // The road is closed on this deployment: the setting that opens it is named.
  'RECOVERY_ROAD_CLOSED',
  // The road is closed for want of its second door (Spec AER360-OBS-2): the
  // deployment names a first source and no observer, and nothing of the
  // recovery right is read through one source alone. The setting is named.
  'RECOVERY_NO_OBSERVER',
  // The network this deployment names and the chain it reaches disagree — the
  // chain id, or the factory's floor — and the road stops in words naming both.
  'RECOVERY_NETWORK_MISMATCH',
  // No sponsor key: nothing can be born or funded, and the once-run road that
  // mints one is named.
  'RECOVERY_SPONSOR_UNCONFIGURED',
  // The sponsor holds less SEAR than the step needs; nothing was sent.
  'RECOVERY_SPONSOR_SHORT',
  // The estate has not opened its right; the press that opens it is named.
  'RECOVERY_NOT_OPENED',
  // The right stands already: a second opening would be a second account.
  'RECOVERY_ALREADY_OPENED',
  // The opening stopped before the kit was confirmed; it continues, never restarts.
  'RECOVERY_OPENING_INCOMPLETE',
  // The signers, the threshold or the waiting period are outside the factory's bounds.
  'RECOVERY_PARAMETERS_INVALID',
  // No funding wallet, so no operating key for the account to obey.
  'RECOVERY_NO_OPERATING_KEY',
  // The kit's values and the chain's disagree; the value is named.
  'RECOVERY_KIT_MISMATCH',
  // The recovery network's gas price stands above the ceiling the deployment
  // sets (RECOVERY_GAS_PRICE_MAX_WEI; Brief AER360-OBS-2b, finding 4): the
  // price, the ceiling and the setting are named, and nothing is built, signed
  // or sent at that price. Raised only where the deployment names a ceiling.
  'RECOVERY_GAS_PRICE_ABOVE_CEILING',
  // A contract refused, in the lexicon's own code and sentence, with what to do.
  'RECOVERY_CONTRACT_REFUSED',
  // A transaction WAS sent and is not confirmed by two sources: the first
  // source had not reported it mined in time, or did not answer for its
  // receipt, or reports it mined where the observer shows no receipt or a
  // different one (Brief AER360-OBS-2b, finding 2). The hash is always in
  // `detail.hash` and `provenance.reference`, with the explorer's link; the
  // sentence says which source reported what. A step of the recovery right
  // left so is RE-READ by its hash at the next press and never sent a second
  // time (`services/recovery/unconfirmed.ts`).
  'RECOVERY_SEND_UNCONFIRMED',
  // No such alarm in this estate's record.
  'RECOVERY_ALARM_NOT_FOUND',
  // The alarm is closed; its state is named and nothing was changed.
  'RECOVERY_ALARM_CLOSED',
  // An announcement whose window or account is not one this estate can record.
  'RECOVERY_ANNOUNCEMENT_INVALID',
  // A replacement of the authority already pending; apply or cancel it first.
  'RECOVERY_REPLACEMENT_PENDING',

  // --- THE SOLANA ROAD (Spec AER360-SOL-114) -----------------------------------
  //
  // The estate's own four sentences (§4): the module's, the gateway's and the
  // platform's travel verbatim beside them.
  //
  // The road is closed on this deployment: fewer than two endpoints, named.
  'SOLANA_ROAD_CLOSED',
  // The payee has no USDC account on Solana yet, so there is nowhere to pay into.
  'SOLANA_TOKEN_ACCOUNT_ABSENT',
  // The wallet's key is not of the curve the payment's network runs on, either way.
  'WALLET_CURVE_MISMATCH',
  // The two endpoints did not answer alike; the road is stopped and the desk told.
  'SOLANA_SOURCES_DISAGREE',
  // The sponsor's fee top-up was broadcast and the network's final word was a failure.
  'SOLANA_TOPUP_FAILED',
  // The sponsor's fee top-up outlived its blockhash without landing; the retry re-asks it.
  'SOLANA_TOPUP_EXPIRED',

  // --- BITCOIN, HELD AS A STORE OF VALUE (Spec AER360-BTC-1) ------------------
  //
  // The founder, 12 November 2026: bitcoin is a store of value a company holds
  // and moves from, and not a method of payment, "because Bitcoin finality
  // takes 1 hour". Three sentences of the estate's own.
  //
  // A JUDGMENT, the same on retry: a door that takes no bitcoin was handed a
  // Bitcoin row. Said by the counterparty door, the deposit door, the import
  // and the EVM transaction builder, each before `CHAIN_RECEIVABLE_ONLY`,
  // whose "not yet" is not true of Bitcoin. Every raise composes the door's own
  // ending (`bitcoinHeldNotPaidRefusal`). (BTC-2) It is no longer said by the
  // payee door, a run's review, its creation or the run road: since Spec
  // AER360-BTC-2 those four admit bitcoin on the Bitcoin network for an estate
  // whose charter says it holds bitcoin, and refuse in the four sentences below.
  'BITCOIN_HELD_NOT_PAID',
  // A DEPLOYMENT FAULT: the setting names fewer than two sources for the
  // network, so nothing on Bitcoin is read. Names the setting.
  'BITCOIN_ROAD_CLOSED',
  // A STOP: the sources did not answer alike on a read value depends on. TWO
  // SENTENCES UNDER ONE CODE (Brief AER360-BTC-1b, finding 1). The one caller
  // whose read met the difference is told the read, each source's answer and
  // the tips. Every later read on that network's road, which is the
  // deployment's and not one estate's, is told only the network, the read,
  // the two tips and the bound: never an address, a transaction or a figure
  // of somebody else's wallet. A SILENT source is never this code and never
  // any code: silence is said as silence.
  'BITCOIN_SOURCES_DISAGREE',
  // A LIMIT PER CALLER (Brief AER360-BTC-1b, finding 3): one person asked for
  // more Bitcoin readings in a minute than one person may. A reading asks
  // outside sources for an address's whole history, so it is bounded per
  // caller. Nothing was read; the next minute asks again.
  'BITCOIN_READS_LIMITED',

  // --- BITCOIN, SENT (Spec AER360-BTC-2) --------------------------------------
  //
  // The owner, 15 November 2026: "Why not let them do it on the real Bitcoin
  // network if we are talking about a few satoshis?" Four sentences of the
  // estate's own. THE GATE'S REFUSALS ARE NOT AMONG THEM: where the signing
  // gate refuses a Bitcoin payment the estate shows the gate's own code and
  // sentence, as they are, on the payment, and writes none in their place.
  //
  // A JUDGMENT: a paying door was asked for bitcoin by an estate whose
  // written charter does not say the company holds bitcoin. Names question C9B.
  'BITCOIN_NOT_HELD',
  // A JUDGMENT: a door was handed the Bitcoin test network's row, which stays
  // in the registry and is offered to nobody.
  'BITCOIN_TEST_NETWORK_NOT_OFFERED',
  // A JUDGMENT OF THE ESTATE'S OWN, BEFORE ANYTHING IS BUILT OR SIGNED: no
  // whitelisted Bitcoin payee, a payee not on the whitelist, a wallet with no
  // Bitcoin address, an amount or a change below what the network carries,
  // confirmed coin that does not come to the amount and the fee, coin that
  // would need gathering first, an amount that cannot be valued. `detail.reason`
  // names which; every raise composes its own sentence with the figures
  // (`bitcoinPaymentNotBuiltRefusal`).
  'BITCOIN_PAYMENT_NOT_BUILT',
  // A FAULT OF THE SOURCES, not a judgment: their fee rates for the target
  // stand further apart than the bound, or one states none. Nothing was
  // signed; the next attempt asks again.
  'BITCOIN_FEE_RATE_UNSETTLED',

  // --- departments on Level 1 (Spec AER360-DEPT-1) ------------------------
  // A founder named a department another of the estate's already carries, ignoring case.
  'DEPARTMENT_NAME_TAKEN',
  // A department's name is one to sixty characters, trimmed.
  'DEPARTMENT_NAME_INVALID',
  // A department named or chosen is not on the estate's list; nothing is created in silence.
  'DEPARTMENT_UNKNOWN',
  // The person to be moved is not one of this estate's own people.
  'DEPARTMENT_PERSON_UNKNOWN',
  // Asked of the Claude road by anyone but a Level 1 seat: refused, and a red flag in the audit.
  'INTERNAL_AFFAIRS_NOT_SHARED',

  // --- a wallet's principal (Spec AER360-PRINCIPAL-1) ---------------------
  // A principal changed by any road but a charter change confirmed by the quorum.
  'PRINCIPAL_REPLACED_BY_CHARTER_CHANGE',
  // The person named as a principal's successor or replacement is not seated on Level 1.
  'PRINCIPAL_NOT_SEATED',
  // The person named to replace the principal is the principal himself.
  'PRINCIPAL_OWN_SUCCESSOR',
  // The case named is not one of the three.
  'PRINCIPAL_CASE_UNKNOWN',
  // The cause is not one to five hundred characters.
  'PRINCIPAL_CAUSE_INVALID',
  // The replaced principal pressed to confirm his own replacement; his seat is set aside.
  'PRINCIPAL_SEAT_SET_ASIDE',
  // A wallet was to be born with no principal, or with one not seated on Level 1.
  'WALLET_PRINCIPAL_REQUIRED',
  // The successor named at a birth or in the chapter is not a seated Level 1 person other than the principal.
  'WALLET_SUCCESSOR_INVALID',

  // --- the incoming transfers, in two lists (Spec AER360-SPAM-1) -----------
  //
  // A person may move a transfer seen arriving into the Spam list or out of
  // it. Three refusals of that one act, each a fact about the row named:
  //
  // The row is not this estate's, or is no row. ONE refusal for both, so that
  // nothing says a row of another estate exists.
  'INCOMING_TRANSFER_NOT_FOUND',
  // The row is held: its address could not be assigned when it was read, so
  // it is not this estate's to mark yet. Said only to an estate that itself
  // holds the address the row arrived at; to anybody else the row is the
  // refusal above. The instance's sentence says why it is held, from the
  // reason the row carries (`heldTransferSentence`).
  'INCOMING_TRANSFER_HELD',
  // The row is a move between the estate's own addresses: nothing arrived, it
  // stands in neither list, and there is nothing to mark.
  'INCOMING_TRANSFER_OWN_MOVE',

  // --- external wallets (Spec AER360-EXT-1) --------------------------------
  //
  // An external wallet is a wallet the estate does not hold the key of: an
  // address, its network and a name. AER 360 reads it and can never pay from
  // it. Its register has two acts, adding one and removing one, and these are
  // what it refuses for. Every raise that knows a figure, a network or a name
  // composes its own sentence around them (the server's
  // `services/externalwallets.ts`).
  //
  // The deployment's setting that states how many an estate may have standing
  // is not set, so the register is closed there. A FAULT OF THE DEPLOYMENT,
  // said as one: never the person's mistake, and never something to try again.
  'EXTERNAL_WALLETS_REGISTER_CLOSED',
  // The estate already has as many standing as the setting states; the
  // sentence gives the figure and says that removing one makes room.
  'EXTERNAL_WALLETS_REGISTER_FULL',
  // A network the registry knows and the nightly close does not read from an
  // address alone (Bitcoin today). NOT `CHAIN_NOT_SUPPORTED`, which is the
  // registry's refusal of a word that is no network and stands first.
  'EXTERNAL_WALLET_NETWORK_NOT_READ',
  // The address is not of its network's form; the sentence says which form
  // that network's addresses take.
  'EXTERNAL_WALLET_ADDRESS_NOT_OF_FORM',
  // The address is one of this estate's own wallets, on any network.
  'EXTERNAL_WALLET_IS_OWN',
  // The same address on the same network already stands in this estate; the
  // sentence names the one that stands.
  'EXTERNAL_WALLET_ALREADY_STANDS',
  // The name is empty, too long, holds a character that cannot be shown, or
  // begins with a character a spreadsheet reads as the start of a formula.
  // `detail.reason` says which, and each has its own sentence.
  'EXTERNAL_WALLET_NAME_INVALID',
  // The caller's sight is narrowed to a part of the estate. External wallets
  // are the whole estate's; the sentence says nothing of whether any exist.
  'EXTERNAL_WALLETS_WHOLE_ESTATE',
  // The row to remove is not this estate's, or is no row: ONE refusal for
  // both, so that nothing says another estate's row exists.
  'EXTERNAL_WALLET_NOT_FOUND',
  // --- external wallets: the proof by a signed message (Spec AER360-EXT-3) --
  //
  // A person of the estate may prove that the estate controls an external
  // wallet: AER 360 gives a short message, the wallet's own key signs it in
  // the wallet's own software, and the signature alone is brought back. These
  // are what that road refuses for. Every raise that knows the wallet, the
  // network or the form composes its own sentence around them (the server's
  // `services/externalwalletproof.ts`).
  //
  // Something of the shape of a private key or of a recovery phrase was
  // handed to a field of an external wallet's forms. AER 360 never holds,
  // asks for or accepts a key of an external wallet: it is refused, nothing
  // of it is kept, logged or said back, and `detail.field` names the field
  // and never its content. Judged before every other judgment of the request.
  'EXTERNAL_WALLET_KEY_NOT_ACCEPTED',
  // The wallet cannot be proven by a signed message, and the sentence says
  // why: its address is not controlled by one key (a contract's address, an
  // account no key produces, a script's address), or AER 360 cannot check
  // signatures of that network or of that form of address. NEVER A PROOF BY
  // ANY WEAKER SIGN.
  'EXTERNAL_WALLET_PROOF_NOT_BY_THIS_ROAD',
  // A signature was brought for a wallet no message has been asked for.
  'EXTERNAL_WALLET_PROOF_NOT_ASKED',
  // What was brought is not a signature of that network's form.
  'EXTERNAL_WALLET_PROOF_NOT_A_SIGNATURE',
  // It is a signature, and it is not this wallet's address's signature of
  // the message asked. Where the network's rule names the address that made
  // it, the sentence names that address.
  'EXTERNAL_WALLET_PROOF_OTHER_ADDRESS',
  // It is this wallet's address's signature of another message AER 360 gave:
  // one given for another external wallet of the estate.
  'EXTERNAL_WALLET_PROOF_OTHER_MESSAGE',
  // It is this wallet's address's signature of a message that has already
  // proven it once. A message is used once.
  'EXTERNAL_WALLET_PROOF_MESSAGE_USED',
  // It is this wallet's address's signature of a message a newer asking has
  // replaced: no longer the one asked.
  'EXTERNAL_WALLET_PROOF_MESSAGE_REPLACED',
  // --- external wallets: put forward as a payee (Spec AER360-EXT-3) ---------
  //
  // The press on an external wallet's row made no proposal, for a reason that
  // is this register's own and not the payees': the row's address has since
  // become one of the estate's own wallets, so it is no external wallet; or
  // the payees' road answered in a form this road could not read, and the
  // sentence says that and that it is not known whether anything was added.
  // EVERY REFUSAL OF THE PAYEES' OWN ROAD IS SAID AS THAT ROAD SAID IT, under
  // its own code, and never under this one.
  'EXTERNAL_WALLET_NOT_PUT_FORWARD',

  // --- connections (Spec AER360-CONNECT-1, Spec AER360-CONNECT-2) ----------
  //
  // A connection lets AER 360 read what an estate holds at a provider outside
  // its own wallets. Its roads ask for one, approve one and remove one, and
  // these are what they refuse for. As built (Spec AER360-CONNECT-1) they
  // answered under four codes that stood before them (`ANSWER_INVALID`,
  // `INTERVIEW_NOT_FOUND`, `APPROVER_ALREADY_SIGNED`,
  // `INTERNAL_AFFAIRS_NOT_SHARED`); since Spec AER360-CONNECT-2 each says what
  // happened in a code of its own. Every raise that knows a provider, a field
  // or how a read ended composes its own sentence around it (the server's
  // `services/connections.ts`).
  //
  // The caller's sight is narrowed to a part of the estate. Connections are
  // the whole estate's; the sentence says nothing of whether any exist.
  'CONNECTIONS_WHOLE_ESTATE',
  // The connection named is not this estate's, was removed, or never was: ONE
  // refusal for the three, so that nothing says another estate's row exists.
  'CONNECTION_NOT_FOUND',
  // The kind named is not on the list of kinds.
  'CONNECTION_KIND_UNKNOWN',
  // The provider named is not one the deployment's reader offers for the
  // kind: matched whole against its list, before anything is read or built.
  'CONNECTION_PROVIDER_NOT_OFFERED',
  // No name, or one longer than a connection's name may be.
  'CONNECTION_NAME_INVALID',
  // What was supplied is not what the provider asks: a field it asks is
  // missing, a field it does not ask was sent, a field is too long, or the
  // request names a field no connection asks for. The sentence names the
  // field by its label and never repeats a value.
  'CONNECTION_FIELDS_NOT_AS_ASKED',
  // The deployment holds no sealing master, so what a client supplies could
  // not be kept sealed. A FAULT OF THE DEPLOYMENT, said as one.
  'CONNECTION_CANNOT_BE_KEPT',
  // The number of approvals read for the estate is not one a connection can
  // wait for. A fault of what was read, never of the request.
  'CONNECTION_APPROVALS_NOT_READ',
  // The one read made at the asking did not succeed, so nothing was saved.
  // The sentence says how the read ended, in that ending's own sentence, and
  // then the provider's own words where it gave any; `detail.outcome` names
  // the ending.
  'CONNECTION_NOT_READ',
  // The connection is made already, so it takes no further approval.
  'CONNECTION_NOT_WAITING',
  // This approver has approved this connection already; it counts once.
  'CONNECTION_ALREADY_APPROVED',
  // More askings that reach a provider than one person, or one estate, may
  // make in an hour (the security reading of a7fb148, finding 2). Each asking
  // reads a provider once with whatever was typed, from the deployment's one
  // address, so they are bounded in number. Refused before the provider is
  // asked: nothing was read, nothing was saved, and the trail gains no row.
  // The raise says whose number was met, the figure, and how long to wait.
  'CONNECTION_ASKINGS_LIMITED',
  // THE CEILING ON THE CONNECTIONS ONE ESTATE HOLDS (Spec AER360-LOWS-1; the
  // security reading of pull request 182 at its last commit, finding 2). It
  // is a setting of the deployment, AER360_CONNECTIONS_PER_ESTATE, and no
  // figure of the code. Where the setting is not set no connection can be
  // asked for on that deployment: a fault of the deployment, said as that,
  // naming the setting. What already stands is still read and shown.
  'CONNECTIONS_ROAD_CLOSED',
  // The estate holds as many connections, standing or waiting for approval,
  // as the deployment's setting allows one estate. Refused before any
  // provider is asked. The raise says how many the estate holds and that the
  // ceiling is the deployment's.
  'CONNECTIONS_CEILING_REACHED',
  // The one read made at the asking was NOT BEGUN: it got no turn to read
  // the provider, so the provider was asked nothing. Not a failure of the
  // key, and not an asking: it is counted against nobody's hour and writes no
  // row of the trail (the same finding).
  'CONNECTION_READ_NOT_BEGUN',

  // --- a provider's deposit address (Spec AER360-CONNECT-3, group 1) -------
  //
  // For a connection that stands, a person may ask where to send one asset
  // on one network to that account, and may put the address read forward as
  // a payee by the payees' own road. A read that gave no address is an
  // answer and not a refusal: it is said by how it ended. These are what the
  // two roads refuse for.
  //
  // The connection waits for approval, so nothing is read from it yet.
  'CONNECTION_NOT_CONNECTED',
  // The network named is not one this estate can pay on today, or does not
  // carry the asset named: by the one list every page's pull-down is drawn
  // from. Refused before the provider is asked.
  'CONNECTION_ADDRESS_NETWORK_NOT_OFFERED',
  // More askings that reach a provider than one person, or one estate, may
  // make in an hour: the one count an asking for a connection is held to,
  // which a read of a deposit address is counted in. Refused before the
  // provider is asked; the trail gains no row.
  'CONNECTION_ADDRESS_ASKINGS_LIMITED',
  // The read made when an address is put forward gave no address that may be
  // paid to, so nothing was put forward. The sentence says why, as the read
  // itself says it.
  'CONNECTION_ADDRESS_NOT_READ',
  // The provider now answers another address than the one the person was
  // shown, so nothing was put forward: an address is read again before it is
  // trusted again.
  'CONNECTION_ADDRESS_CHANGED',
  // This address stands already on the payees' register as put forward from
  // this estate's connections, so a second proposal of it was not made.
  'CONNECTION_ADDRESS_ALREADY_PUT_FORWARD',

  // --- a connection between two estates (Spec AER360-CONNECT-3, group 2) ---
  //
  // Two estates of this deployment connect by a word one opens and the other
  // enters; each agrees under its own charter's count for a change; and each
  // then gives the addresses it chooses. A side that is not this estate's,
  // an approval given twice, a side that does not wait, the ceiling and the
  // road closed are answered in the codes a connection to a provider already
  // has (`CONNECTION_NOT_FOUND`, `CONNECTION_ALREADY_APPROVED`,
  // `CONNECTION_NOT_WAITING`, `CONNECTIONS_CEILING_REACHED`,
  // `CONNECTIONS_ROAD_CLOSED`, `CONNECTION_NAME_INVALID`): they are the same
  // facts. These are the ones that are this road's alone.
  //
  // THE WORD ENTERED WAS NOT ACCEPTED: never made, used already, withdrawn,
  // its connection ended, or this estate's own. ONE refusal and one sentence
  // for all of them, so that nothing says which, and nothing says whether
  // any estate opened anything.
  'ESTATE_CONNECTION_WORD_NOT_ACCEPTED',
  // More tries at a word than one person, or one estate, may make in an
  // hour: the figures an asking for a connection is held to, counted apart.
  // Refused before the word is looked at, so the refusal says nothing of it.
  'ESTATE_CONNECTION_WORD_TRIES_LIMITED',
  // The word has been used, so it can no longer be withdrawn; the connection
  // can be ended.
  'ESTATE_CONNECTION_WORD_USED',
  // Both estates have not agreed, or the connection has ended: nothing is
  // given, taken back or put forward through it.
  'ESTATE_CONNECTION_NOT_CONNECTED',
  // The address named is not one of this estate's own receiving addresses on
  // the network named, so it was not given.
  'ESTATE_CONNECTION_ADDRESS_NOT_OWN',
  // This address is given through this connection already, on that network.
  'ESTATE_CONNECTION_ADDRESS_ALREADY_GIVEN',
  // The address named is not one given through this connection, or was
  // taken back: one refusal for both.
  'ESTATE_CONNECTION_ADDRESS_NOT_FOUND',
  // This estate cannot pay on the network the address was given for, today,
  // by the one list every page's pull-down is drawn from.
  'ESTATE_CONNECTION_ADDRESS_NOT_PAYABLE',
  // The address stands already on the payees' register as put forward from
  // this connection.
  'ESTATE_CONNECTION_ADDRESS_ALREADY_PUT_FORWARD',
  // (The security reading of pull request 187, finding 3) More connections
  // with other estates opened, or more addresses given through them, than
  // one person, or one estate, may in an hour: the figures an asking for a
  // connection is held to, counted apart for each of the two. As built only
  // entering a word was counted, so one person opened and withdrew, or gave
  // and took back, without end, each time a row that is never deleted and,
  // for a giving, a row on the other estate's trail. Withdrawing, taking
  // back and ending only take away and are never refused by it.
  'ESTATE_CONNECTION_ACTS_LIMITED',
  // (The same finding) As many addresses stand given through this
  // connection, by this estate, as may stand given through one. Taking one
  // back makes room.
  'ESTATE_CONNECTION_ADDRESSES_FULL',

  // --- the two that are about the request or the server, not the money ----
  'REQUEST_MALFORMED',
  'INTERNAL_ERROR',
] as const;

export type RefusalCode = (typeof REFUSAL_CODES)[number];

/**
 * Plain language for each code — the sentence the accountant reads inline at
 * entry, not a developer string. Concrete numbers arrive through `provenance`
 * and `detail`, so these stay stable and translatable.
 */
export const REFUSAL_MESSAGES: Readonly<Record<RefusalCode, string>> = Object.freeze({
  INTERVIEW_NOT_FOUND: 'No such interview.',
  INTERVIEW_NOT_OPEN: 'This interview is not at a stage where that action is possible.',
  ANSWER_INVALID: 'That answer does not fit the question as asked.',
  CHARTER_INCOMPLETE: 'The interview cannot compile: a mandatory answer is missing.',
  /* THE DEFAULT SENTENCE ONLY (spec 89, count 2). Every raise of this code
   * composes its own: the roster's purpose in the estate's words, the number
   * asked for, the people on the list by name, and the two ways out. This is
   * what stands if a raise ever reaches a screen without one — still true, still
   * naming both cures, and never "something went wrong". */
  QUORUM_EXCEEDS_ROSTER:
    'One of your rules needs more people to agree than are on the list that would approve it, so as written it could never be met. Either name more people or lower the number. Nothing was confirmed.',
  /* The default sentence, for the case where nothing more specific reached us.
   * It is almost always REPLACED by the record's own words — the compile route
   * carries the interview row's stored cause in `detail.cause`, which is what
   * the write-did-not-finish page reads out. What this sentence must do on its
   * own is say the two things a person needs in one hearing: nothing is lost,
   * and there is a road on. */
  CHARTER_WRITE_UNFINISHED:
    'Your charter is compiled, and writing it to the platform did not finish. Nothing you answered ' +
    'is lost: reopen the interview and confirm again.',
  WRITE_NOT_RESUMABLE: 'This write cannot resume automatically; the provisioning sweep completes it.',
  /* THE WRITE THAT WAITS FOR APPROVALS (spec 109). The first is the whole
   * sentence: another press holds this interview's write, and this one did
   * nothing. The other two are the default sentences only — every raise names
   * the cause (which of the three "not listed" facts it is) or the platform's
   * standing in the parenthesis, through `ceremonyClosedSentence`. */
  WRITE_IN_PROGRESS: 'Another press is finishing this write; read the page again in a moment.',
  CEREMONY_NOT_LISTED:
    'This interview holds no ceremony under that id waiting for signatures, so there is nothing here to sign. Nothing was signed.',
  CEREMONY_CLOSED:
    'This ceremony no longer collects signatures; nothing was signed. Finish the write opens a new one.',
  /* A CHARTER CHANGE WAITS FOR ITS QUORUM (Spec AER360-118). Every raise of
   * these composes the spec's own sentence, naming the people (`charterChangeWaitingSentence`,
   * `charterChangeQuorumUnreachableSentence`); these are what stands where a raise
   * reaches a screen without one. */
  CHARTER_CHANGE_WAITING:
    'A charter change is waiting for the approval of the people your charter names. It must be approved or ' +
    'withdrawn before another is begun.',
  CHARTER_CHANGE_QUORUM_UNREACHABLE:
    'Your charter asks more people to agree to a change than it names; the charter’s people (A8) must be ' +
    'amended first. Nothing was confirmed.',
  CHARTER_CHANGE_NOT_LISTED: 'No charter change of this estate waits under that id. Nothing was signed.',
  /* THE LOOP BREAKER'S SENTENCE (spec 47, count 3), and the whole of it: the
   * fault, whose fault it is not, the one thing to try, and what to do when
   * trying it does not help. A silent loop is the cruelest failure by ear — a
   * sighted person sees the screen flicker; a listener hears nothing at all —
   * so this sentence exists to be the thing that happens INSTEAD of silence.
   * The interview id travels in the refusal's structured detail (see
   * `wizardPagesDisagreeRefusal`), not in these words: an id read aloud in the
   * middle of a sentence is noise, and this sentence has to survive being
   * heard once. */
  WIZARD_PAGES_DISAGREE:
    'This interview’s screens disagree about where you stand — this is a fault on our side, not ' +
    'yours. Reload once; if this sentence returns, write to AEREDIUM with these words.',
  WORKSPACE_NOT_PROVISIONED:
    'This workspace has not finished being set up from your AEGISKey account yet. Nothing can be paid until it has.',
  WORKSPACE_SUSPENDED:
    'This workspace is suspended because the AEGISKey account behind it is suspended.',
  BASE_CURRENCY_UNSET:
    'Choose the currency your books reconcile to before entering payments. Every figure is valued in it.',
  AAP_UNREACHABLE:
    'The access platform could not be reached, so your permissions and limits could not be checked. Nothing was submitted.',
  /* THE DEFAULT SENTENCE ONLY (spec 97, change 3). Every raise of this code
   * composes its own through `platformRefusedSentence`, which says what the
   * platform did — refused, would not accept this estate's question, could not
   * carry it out, or answered unreadably — and quotes the platform's own words;
   * this is what stands if a raise ever reaches a screen without one. */
  PLATFORM_REFUSED:
    'The access platform did not carry out this request, so nothing was changed. Its own status and words are below.',

  NOT_AUTHENTICATED: 'You are not signed in.',
  // The whole thought, in one hearing: what happened, why, and what to do. What
  // it deliberately does NOT say is that the passkey has been removed — that is
  // a fact about the browser in front of the person, not about the estate, and
  // it is said beside this sentence by whichever of the notices in passkeys.ts
  // is true (PASSKEY_CLEANED_NOTICE / PASSKEY_NOT_CLEANED_NOTICE).
  PASSKEY_NOT_ENROLLED:
    'That key belonged to no estate — it was stale, and it can never sign you in.',
  INVITE_INVALID: 'This invite link is expired or has already been used.',
  INVITE_NOT_FOUND: 'No such invitation.',
  INVITE_NOT_REVOCABLE:
    'This invitation can no longer be withdrawn. An invitation that has already been used, or already withdrawn, stays on the record as it is.',
  // A CLIENT IS SEATED FROM THE WALLET'S CARD, NEVER FROM THIS FORM (spec 110b,
  // item 3). The Invitation Center mints an Executive or an Overseer; a lending
  // wallet's client is invited by the press that births the wallet, in the
  // Wallets room, so their seat and their wallet are one act.
  INVITE_ROLE_NOT_AVAILABLE:
    'A client seat is not minted from an invitation. A lending wallet’s client is invited from that wallet’s card in the Wallets room, by the press that births the wallet.',
  // THE ROOM YOU STAND IN (spec 40). This is the sentence a refusal falls back
  // on when there is NO ROOM to name — a sign-in that was refused before any
  // session existed, a Claude connection that has no session at all. Everywhere
  // a signed-in session is refused on its standing, the sentence is composed by
  // `roleNotGrantedRefusal` below and names the estate, the standing held, the
  // standing required and the cure. See that function for why the two are
  // separate: "You are signed into…" said to somebody who is not signed in
  // would be a false sentence, and this refusal's whole job is to be true.
  ROLE_NOT_GRANTED:
    'Your credential does not carry this permission. Permissions come from your organisation’s policy, not from this application.',
  CLAUDE_CONNECTOR_DISABLED:
    'This deployment does not offer the Claude connector. Nothing was changed.',
  CLAUDE_AUTHORIZATION_NOT_FOUND:
    'This connection request is not one this estate is holding. Start again from Claude.',
  CLAUDE_AUTHORIZATION_NOT_OPEN:
    'This connection request has already been answered, or it has expired. Start again from Claude.',
  CLAUDE_CONNECTION_NOT_FOUND: 'No such Claude connection.',
  CLAUDE_CONNECTION_NOT_REVOCABLE:
    'This Claude connection has already been revoked. It stays on the record as it is.',
  CLAUDE_AGENT_NOT_CONNECTABLE:
    'That agent cannot be connected. An agent needs an attached role and a live credential before Claude can act as it.',
  CLAUDE_AGENT_CREATION_UNAVAILABLE:
    'A new agent cannot be created from this screen yet. Create the agent in the Agents section first, then choose it here.',
  MCP_DOOR_UNREACHABLE:
    'One of AEREDIUM’s doors could not be reached, so nothing was done. No action was taken and no answer was invented.',
  /* THE GENERAL SENTENCE, and every door that raises this code replaces it with
   * one that names the room and quotes the door's own words (see
   * `services/mcpdoor.ts` and `services/mcprelay.ts`). This is what is left when
   * there is no door to name — and even then it says the one thing the old
   * sentence got wrong: the door answered, and what it answered was no. */
  MCP_DOOR_REFUSED:
    'One of AEREDIUM’s doors refused the credential this connection presented, so nothing was done. ' +
    'That is the policy answering rather than a fault to retry: no action was taken, no answer was ' +
    'invented, and the person should be told.',
  JOURNEY_ANSWER_STORE_UNAVAILABLE:
    'The answer store could not be reached, so where your estate stands on its journey could not be worked out. Nothing about your estate has changed, and every screen is still reachable.',
  LIBRARY_LEDGER_UNAVAILABLE:
    'The record of questions the house library could not answer is unavailable, so the list of articles waiting to be written could not be read. The library itself still answers, and nothing has been lost.',
  POLICY_UNREACHABLE:
    'Your organisation’s policy could not be read, so this could not be authorised. Nothing was submitted.',
  /* SPEC 65 — THE STANDING SENTENCE NO LONGER CLAIMS A LAW THE CHARTER MADE.
   *
   * It read: "The person who entered a payment run cannot also approve it. A
   * second approver is required." That was this application's own habit, said
   * in the client's name — and it was said to a client whose charter names one
   * approver at a quorum of one, for whom it was a deadlock rather than a
   * protection. Every door that raises this code now replaces it with the
   * CHARTER's own reason (`services/approvallaw.ts`); this is the fallback, and
   * it says only what is true of every case: the charter decides. */
  SUBMITTER_MAY_NOT_APPROVE:
    'This cannot be approved by the same person who submitted it. Whether one person may do ' +
    'both is your organisation’s charter’s decision, and it says not here.',
  APPROVER_ALREADY_SIGNED: 'This approver has already signed this run.',
  STEP_UP_REQUIRED: 'This action needs a passkey confirmation.',
  STEP_UP_INVALID: 'That passkey confirmation could not be verified.',
  STEP_UP_STALE: 'That passkey confirmation has expired. Please confirm again.',
  DIGEST_MISMATCH:
    'This run has changed since it was approved, so the approval no longer applies to it. It must be approved again.',

  ADDRESS_NOT_WHITELISTED:
    'This address is not on your approved payee list. Add it to the list, or mark this payment as a one-off.',
  ADDRESS_PROMOTION_PENDING:
    'This address is still waiting to be approved onto your payee list, so it cannot be paid yet.',
  /* The general sentence. Every door that raises this replaces it with
   * `addressMalformedRefusal`'s composed one, which names the chain and says
   * what that chain's addresses look like — the two things a person needs to
   * correct the box in front of them. This is what is left when there is no
   * chain to name. */
  ADDRESS_MALFORMED:
    'That is not an address the chain it names can pay, so nothing was saved. Check the address and the chain, then try again.',
  SIGNATURE_NOT_COUNTED:
    'The access platform did not count your approval: it does not recognise your key as one of this wallet’s signatories. The address stays exactly as it was — nothing was approved, and nothing was changed.',
  /* THE DEFAULT SENTENCE ONLY (spec 95, count 1). Every raise of this code
   * composes the spec's own sentence through `notOnPayeeRosterSentence`, naming
   * the people the roster carries; this is what stands if a raise ever reaches
   * a screen without one. */
  NOT_ON_PAYEE_ROSTER:
    'A new payee is approved by the people your charter names for it; you are not among them. Nothing was signed.',
  ADDRESS_PROPOSAL_REFUSED:
    'The access platform would not accept this address for approval, so it was not sent. Nothing was changed. The platform’s own words are below.',
  /* THE SPEC'S OWN SENTENCE (spec 88, count 4), verbatim: what is wrong, what
   * was done about it, and what to do, in that order — the founder reads by
   * ear. The checksum is the one signal that an address was mistyped or
   * corrupted, and the cure is not "fix the format" but "compare every
   * character against where it came from". */
  ADDRESS_CHECKSUM_MISMATCH:
    'This address does not match its own checksum, so it is a mistyped or altered address. Nothing was saved. Check every character against the source and enter it again.',
  /* THE DEFAULT SENTENCE ONLY (spec 92). Every raise of this code composes its
   * own through `payeeIsVenueContractRefusal`, naming the venue and the chain;
   * this is what stands if a raise ever reaches a screen without one. */
  PAYEE_IS_VENUE_CONTRACT:
    'This address is the contract of a known trading venue. Your charter says a payee must be a wallet held by a person or a company. Nothing was saved.',
  /* True on both roads that say it: the answer to an addition that carried no
   * row for the address sent, and the platform's list that carries none for a
   * row this estate had recorded. The whitelist and the address travel in the
   * detail — identifiers read aloud mid-sentence are noise. */
  WHITELIST_ENTRY_NOT_RETURNED:
    'The access platform’s answer carries no whitelist entry for this address, so there is no entry to record or to approve, and nothing was recorded. The whitelist and the address are named below.',
  /* THE DEFAULT SENTENCE ONLY (spec 100). Every raise of this code composes
   * its own through `platformWordUnknownSentence`, quoting the platform's word;
   * this is what stands if a raise ever reaches a screen without one. */
  PLATFORM_WORD_UNKNOWN:
    'The access platform described this address in a word this estate does not know; the address keeps its last recorded standing and nothing was changed. The platform’s word is below.',
  /* THE DEFAULT SENTENCES ONLY (Spec AER360-PAYEE-1). Every raise of the first
   * says how the address stands, one sentence for each standing
   * (`addressNotRemovableSentence`), and every raise of the second quotes the
   * platform (`addressRemovalRefusedSentence`); these are what stand if a raise
   * ever reaches a screen without one. */
  ADDRESS_NOT_REMOVABLE:
    'This address does not stand on the approved list, so there is nothing of it to remove. Nothing was changed.',
  ADDRESS_REMOVAL_REFUSED:
    'The access platform refused to remove this address from the approved list. Nothing was changed: the address still stands on the approved list, and the same press will be refused again. The platform’s own words are below.',
  /* A REMOVAL THAT WAITS ON AGREEMENT (Spec AER360-COUNT-1): three states of
   * the estate's own record, each said as what it is. */
  ADDRESS_REMOVAL_NOT_WAITING:
    'No removal of this address is waiting on agreement. It may have been carried out, withdrawn, or ended because the address stopped standing approved. Nothing was changed. The Payees page shows how the address stands.',
  ADDRESS_REMOVAL_ALREADY_AGREED:
    'You have already agreed to the removal of this address, and one person’s agreement counts once. Nothing was changed: the removal still waits on the agreement of others.',
  ADDRESS_REMOVAL_WITHDRAWAL_NOT_YOURS:
    'A removal that waits on agreement can be withdrawn by the person who asked for it, or by a person who may sign a change of the approved lists. You are neither, so nothing was changed.',
  /* GROUPS OF ADDRESSES AND GROUPS OF WALLETS (Spec AER360-GROUP-1). The
   * second and the last are THE DEFAULT SENTENCES ONLY: every raise of
   * GROUP_CHANGE_NOT_POSSIBLE says which reason it is
   * (`groupChangeNotPossibleSentence`), and every raise of
   * WALLET_GROUP_DOES_NOT_HOLD_ADDRESS names the wallet, its group, the
   * address and the door (`walletGroupRefusalSentence`). None says the access
   * platform refused anything: the groups are the estate's own. */
  GROUP_NOT_FOUND:
    'No such group stands on this estate. It may have been ended. Nothing was changed. The Groups page shows the groups that stand.',
  GROUP_CHANGE_NOT_POSSIBLE:
    'This change cannot be made as the estate’s groups stand. Nothing was changed. The Groups page shows how they stand.',
  GROUP_CHANGE_NOT_WAITING:
    'No such change is waiting on agreement. It may have been carried out, withdrawn, or ended because it could no longer be carried out. Nothing was changed. The Groups page shows how the groups stand.',
  GROUP_CHANGE_ALREADY_AGREED:
    'You have already agreed to this change, and one person’s agreement counts once. Nothing was changed: the change still waits on the agreement of others.',
  GROUP_CHANGE_WITHDRAWAL_NOT_YOURS:
    'A change that waits on agreement can be withdrawn by the person who asked for it, or by a person who may sign that change. You are neither, so nothing was changed.',
  WALLET_GROUP_DOES_NOT_HOLD_ADDRESS:
    'The wallet this payment leaves from stands in a group of wallets, and that group does not hold this payment’s address: a wallet in a group pays only the approved addresses of the groups of addresses its group is bound to. Nothing of this payment was signed. This is a rule of your own estate’s groups, and AER 360 holds it; the access platform does not hold this rule and was asked nothing. The groups are changed on the Groups page, by the people your charter names and in the number it set.',
  /* THE DEFAULT SENTENCE ONLY (security reading of 12d4058, finding 1): every
   * raise says which cause it was and what was not done at that door
   * (`payingWalletNotNamedSentence`). It never says the wallet is in no
   * group, and never that the access platform refused anything. */
  PAYING_WALLET_NOT_NAMED:
    'Your estate holds wallets in groups of wallets, and the wallet this payment leaves from could not be named as one wallet of the estate’s register. So whether it stands in a group of wallets could not be told, and this payment was not judged: nothing of it was signed, and it is not paid as a wallet in no group. This is a rule of your own estate’s groups, and AER 360 holds it; the access platform does not hold this rule and was asked nothing. The Wallets page shows the register.',
  /* THE INVENTORY WALLET (Spec AER360-INV-1). The first is the default
   * sentence only: every raise composes its own, which says exactly what
   * stands in the way (`inventory.ts`). */
  INVENTORY_CHANGE_REFUSED:
    'This change to the inventory cannot be made as it was asked. Nothing was changed. The Inventory page shows how the inventory stands.',
  INVENTORY_CHANGE_NOT_WAITING:
    'No such change to the inventory is waiting on agreement. It may have been carried out or withdrawn. Nothing was changed. The Inventory page shows how the inventory stands.',
  INVENTORY_CHANGE_ALREADY_AGREED:
    'You have already agreed to this change, and one person’s agreement counts once. Nothing was changed: the change still waits on the agreement of others.',
  INVENTORY_CHANGE_WITHDRAWAL_NOT_YOURS:
    'A change that waits on agreement can be withdrawn by the person who asked for it, or by a person who may sign that change. You are neither, so nothing was changed.',
  /* THE DEFAULT SENTENCE ONLY: every raise composes its own through
   * `inventoryRuleSentence`, which says which of the four refused. */
  INVENTORY_RULE_REFUSED:
    'AER 360 refused this payment by one of the inventory’s rules: only an inventory wallet pays a liquidity provider; an inventory wallet pays only a liquidity provider or returns money to the wallet it came from; money goes into an inventory wallet only under a sweep rule; and a payment out of one carries no more than the books attribute to the wallet it names. Nothing was signed.',
  /* THREE ACTS ON WHAT AN ESTATE HOLDS (Spec AER360-ACTS-1). The first three
   * are the default sentences only: every raise composes its own, which says
   * what was wrong with the name or the labels and names the wallet that
   * carries a name already. */
  WALLET_NAME_REFUSED: 'That is not a name this wallet can be given. Nothing was changed.',
  WALLET_NAME_TAKEN:
    'Another wallet of this estate already shows that name, with the case of letters and the spaces set aside. Nothing was changed. Choose a name no other wallet of the estate shows.',
  WALLET_LABELS_REFUSED: 'Those are not labels this wallet can be given. Nothing was changed.',
  ESTATE_CHANGE_NOT_WAITING:
    'No such change is waiting on agreement. It may have been carried out or withdrawn. Nothing was changed. The page shows how things stand.',
  ESTATE_CHANGE_ALREADY_WAITING:
    'A change of this kind is already waiting on agreement, so this press added nothing. Agree to it, or withdraw it and ask again.',
  ESTATE_CHANGE_ALREADY_AGREED:
    'You have already agreed to this change, and one person’s agreement counts once. Nothing was changed: it still waits on the agreement of others.',
  ESTATE_CHANGE_WITHDRAWAL_NOT_YOURS:
    'A change that waits on agreement can be withdrawn by the person who asked for it, or by a person who may sign that change. You are neither, so nothing was changed.',
  ESTATE_CHANGE_NOT_YOURS_TO_ASK:
    'This change is asked by a person who may prepare a change in this estate or who may sign it; a person who sees part of the estate asks only where they may sign it. Nothing was asked.',
  /* The default sentence only: every raise composes its own, which says the
   * change, and which it was: the number, where it is read, or whose
   * agreement no longer counts and why. */
  ESTATE_CHANGE_NOT_AS_ASKED:
    'This change no longer stands as it was asked: the number of people your charter asks for it has changed since, or an agreement given to it no longer counts. It is not carried out as it was asked, and your agreement was not recorded. Nothing was changed. Withdraw it and ask again.',
  /* The default sentences only: every raise composes its own, which names the
   * wallet, says since when it is archived and who can bring it back and how,
   * or says what stands in the way of archiving it. */
  WALLET_ARCHIVED:
    'This wallet is archived: kept in the record and no longer used. AER 360 itself refuses a payment from it, and nothing was signed. It can be brought back on the Wallets page, under Archived, by an agreed change.',
  WALLET_ARCHIVE_REFUSED: 'This wallet cannot be archived or brought back as things stand. Nothing was changed.',
  PASSKEY_REMOVED:
    'This passkey was removed from this estate, so it signs nothing here: no sign-in, no approval and no signature. Nothing was signed. A removed passkey is not brought back. To be given a new one, ask a person of your estate who invites people to invite you again.',
  PASSKEY_REMOVAL_REFUSED: 'This passkey cannot be removed as things stand. Nothing was changed.',
  /* THE DEFAULT SENTENCES ONLY (Spec AER360-LOOKUP-1). Every raise of these
   * four composes its own through `approvedListNotReadRefusal`, which says the
   * door it was raised at and what becomes of the run or the payment there;
   * these are what stand if a raise ever reaches a screen without one. Each
   * says the same two things after its own cause: the standing could not be
   * told, and nothing was judged or signed. None says the address is off the
   * list, because nobody read that. */
  APPROVED_LIST_READ_REFUSED:
    'The access platform refused to let this estate read your approved list, so whether this address stands on it could not be told. Nothing was judged, and nothing was signed.',
  APPROVED_LIST_UNREACHABLE:
    'The access platform could not be reached, or did not answer in time, when this estate asked for your approved list, so whether this address stands on it could not be told. Nothing was judged, and nothing was signed.',
  APPROVED_LIST_QUESTION_WRONG:
    'The access platform found the question this estate asked about your approved list to be wrong, so whether this address stands on it could not be told. Nothing was judged, and nothing was signed. The fault is in this estate’s question, not in anything you entered.',
  APPROVED_LIST_ANSWER_UNREADABLE:
    'The access platform answered this estate’s question about your approved list with an error, or in words this estate cannot read, so whether this address stands on it could not be told. Nothing was judged, and nothing was signed.',
  /* THE DEFAULT SENTENCES ONLY (the same spec). Every raise composes its own
   * through `destinationNoLongerAllowedRefusal` or
   * `destinationWaitsUnapprovedRefusal`, naming the address and what stands
   * now; these are what stand if a raise ever reaches a screen without one.
   * Each says what stood when the run was entered, what stands now, that
   * nothing was signed, and what to do. */
  PAYMENT_DESTINATION_NO_LONGER_ALLOWED:
    'When this run was entered, your charter allowed this payment’s destination. As your charter and your approved list stand now, it does not, so this payment was not signed and nothing of it left. Have the address approved onto your list again and make the payment in a new run, or leave it unpaid.',
  PAYMENT_DESTINATION_WAITS_UNAPPROVED:
    'When this run was entered, your charter allowed this payment’s destination. Now the destination is somewhere new that is not on your approved list, and your charter pauses the first payment to somewhere new until somebody other than the person who entered the run has approved it. This run carries no such approval, so this payment was not signed and nothing of it left. Make the payment in a new run, which will wait for its approval, or leave it unpaid.',
  ONE_OFF_NOT_DECLARED:
    'This address is not on your approved payee list. To pay it anyway, mark the payment as a one-off.',
  ONE_OFF_PER_PAYMENT_CAP: 'This one-off payment is larger than your one-off limit allows.',
  ONE_OFF_PERIOD_CAP:
    'One-off payments to this address have reached the limit your policy allows for this period.',

  CUSTODY_ADDRESS_CONFLICT:
    'Two wallets claim the same custody address. A wallet is the thing that holds funds, so one address belongs to exactly one wallet — this is a fault in the wallet records, and the holdings behind it are not shown until it is corrected.',

  RATE_MISSING:
    'There is no exchange rate available for this asset, so the payment cannot be valued in your currency.',
  RATE_STALE:
    'The most recent exchange rate is too old to price this payment safely. Nothing was submitted.',
  RATE_NOT_POSITIVE: 'The exchange rate available for this asset is not usable.',
  ASSET_UNKNOWN: 'This service does not recognise that asset.',
  CURRENCY_UNKNOWN: 'This service does not recognise that currency.',

  QUOTA_EXHAUSTED:
    'This run needs more signatures than your plan has left this month, so it was not submitted.',
  QUOTA_UNKNOWN:
    'Your remaining signature allowance could not be read, so this run was not submitted.',
  GAS_SHORTFALL:
    'The funding account does not hold enough of the chain’s native asset to cover the network fees for this run.',
  GAS_PREFLIGHT_UNAVAILABLE:
    'Network fees for this run could not be estimated, so it was not submitted.',
  CHAIN_NOT_SUPPORTED: 'This service does not pay out on that chain.',
  CHAIN_RECEIVABLE_ONLY:
    'Funds can be received on this chain but not paid out from it yet, so this payment cannot be made.',

  /* CHAINS, TWO DOORS (Spec AER360-OBS-1). The brief's four sentences. Every
   * raise fills the chain, the block, the two answers, the two heads and the
   * bound from the read itself (`services/chains.ts`); these are the same
   * sentences with the fills spoken in words, and they stand where a refusal
   * reaches a screen without its raise. */
  CHAIN_DOORS_DISAGREE:
    'The two sources this service reads this chain through do not agree at the block it read: the first says one figure, the observer says another. Nothing was read, and nothing moves until they agree.',
  CHAIN_OBSERVER_SILENT:
    'The observer of this chain did not answer, so this service will not act on one source alone. Its words are carried with this refusal.',
  CHAIN_OBSERVER_LAGGING:
    'The observer of this chain stands more blocks behind the first source than the bound this deployment allows; nothing was read.',
  CHAIN_NO_OBSERVER:
    'This deployment reads this chain through one source only and does not offer it; the owner adds the observer.',
  CHAIN_SEND_UNCONFIRMED:
    'A transaction was sent to this chain and is not confirmed by two sources: the first source and the observer do not both report it mined in the same block with the same status. Its hash is carried with this refusal. Read it on the network’s explorer before anything else is done, and do not send it again.',

  /* THE LIST IS KEPT AT THE DOORS (Spec AER360-CHAIN-SELECT-1b). The two
   * sentences as they stand where a refusal reaches a screen without its
   * raise. Every raise composes its own around the facts: the chain and the
   * fence (`networkNotOfferedRefusal`), the two figures of decimals
   * (`amountDecimalsDisagreeRefusal`). */
  NETWORK_NOT_OFFERED:
    'That network is not among the networks this estate may use. Nothing was saved.',
  AMOUNT_DECIMALS_DISAGREE:
    'This amount was scaled at a number of decimals this service does not count that asset at on that network, so it was not valued. Nothing was sent on.',

  /* THE ESTATE'S LIMIT (Spec AER360-117; Spec AER360-ONE-1b). The default
   * only: every raise composes its sentence with the figure the estate's own
   * row carries (`perTransactionLimitSentence`). The second is raised nowhere
   * (Spec AER360-PLAIN-2, item 2) and is the sentence a stored row that names
   * it is read as. The third is a default as well: every raise names the
   * person, their figure and the payment's (`personPerPaymentLimitSentence`,
   * `personDayLimitSentence`). */
  SANDBOX_PAYMENT_CEILING: SANDBOX_PAYMENT_CEILING_SENTENCE,
  SANDBOX_ALLOWANCE_EXCEEDED: ALLOWANCE_NO_LONGER_HELD_SENTENCE,
  PERSON_LIMIT_EXCEEDED:
    'This payment is above a limit your company’s charter set for the person who entered it. Make the payment smaller, or have it entered by a person whose limit allows it.',
  // Spec AER360-PLAIN-4: said whole wherever it is raised, at the review, at
  // creation and before anything is signed. It speaks of the sign-in that
  // ENTERED the payment, because at the belt the person pressing may be another.
  PERSON_LIMIT_SIGN_IN_UNNAMED:
    'This account’s charter sets limits for named people, and AER 360 cannot tell which one person the sign-in that entered this payment belongs to, so the payment is refused. ' +
    'Each person enrols a passkey under an invitation of their own; the payment can then be entered again under a passkey that is one person’s alone.',

  SET_EMPTY: 'A payment run needs at least one payment in it.',
  SET_NOT_EDITABLE: 'This run can no longer be edited.',
  SET_NOT_APPROVABLE: 'This run is not waiting for approval.',
  DUPLICATE_UNACKNOWLEDGED:
    'This looks like a payment that has already been made recently. Confirm it is intentional to continue.',
  // THE SENTENCE OF SPEC AER360-RUN-ROAD, ITEM 5, without its facts. The road
  // that meets the reuse composes the whole sentence — the existing run's
  // reference, when it was created and where it stands — and carries the road
  // to its page; this is what stands where a caller names no run.
  IDEMPOTENCY_KEY_REUSED:
    'A different payment run already carries this reference. Open it, or change the reference.',
  INSTRUCTION_REPLAYED: 'This payment has already been submitted.',
  AMOUNT_NOT_POSITIVE: 'A payment amount must be greater than zero.',
  AMOUNT_MALFORMED: 'That amount could not be read as a number.',

  CSV_MALFORMED: 'This file could not be read as a CSV.',
  CSV_COLUMN_MISSING: 'This file is missing a column the importer needs.',
  CSV_ROW_INVALID: 'This row could not be imported.',

  GATEWAY_UNAVAILABLE: 'The signing service could not be reached. Nothing was signed.',
  GATEWAY_REFUSED: 'The signing service refused this payment.',
  GATEWAY_PROTOCOL:
    'The signing service returned a response this application will not interpret, so nothing was done.',
  // The base sentence. The road that meets the refusal appends the gateway's
  // own words to it, so a person reads who refused and what they said, not a
  // summary of it.
  WALLET_BIRTH_REFUSED:
    'The signing gateway would not allocate a key for this estate’s funding wallet, so the estate still has none. Nothing was written.',
  FUNDING_WALLET_ALREADY_BORN:
    'This estate already holds its funding wallet. A key is allocated once for an estate; nothing was changed.',
  // THE CEILING ON WALLETS BORN BY PRESS (spec 107b, item 5): refused at step
  // one, before any passkey is asked for. The figure is the platform's, and
  // the cure is named: AEREDIUM raises it.
  WALLET_LIMIT_REACHED:
    'This estate holds 200 wallets born by press; ask AEREDIUM to raise the ceiling.',
  // A KEY WAS ALLOCATED AND THE REGISTER DID NOT TAKE IT (spec 107b, item 8).
  // The truth of both halves, and the road: the same wallet id pressed again
  // asks the gateway for the same key, which it answers idempotently.
  WALLET_BIRTH_INCOMPLETE:
    'A key was allocated and the register did not take it; press again and the same key is asked for.',
  // THE FOUR LEVELS (spec 110): the press's refusals in the spec's own words.
  WALLET_BENEFICIARY_REQUIRED: 'A custody or lending wallet is somebody’s; name the client.',
  LENDING_WALLET_NOT_OFFERED:
    'A lending wallet needs its client’s seat; that road is next (Spec 110b).',
  // THE CLIENT'S SEAT AND THE CLIENT'S EMAIL (spec 110b). Every site composes
  // the spec's sentence over these, naming the wallet or the address.
  LENDING_WALLET_UNSEATED:
    'This wallet is a lending wallet and its client holds no seat yet; nothing leaves until they do.',
  CLIENT_EMAIL_IS_OWN_PERSON:
    'That email is one of this estate’s own people; a lending wallet’s client is not.',
  CLIENT_EMAIL_SEATED: 'That email holds a client seat on a wallet of this estate; one wallet, one person.',
  CLIENT_REDEMPTION_REFUSED:
    'This passkey belongs to one of this estate’s own people; a lending wallet’s client is not, so no seat was written and the key was not kept.',
  CLIENT_SEAT_NOT_HELD: 'This wallet seats no client, so there is no seat to withdraw.',
  WALLET_LEVEL_MISMATCH:
    'This wallet already stands with another level or another client than the press named. A wallet never changes level; a wallet of another level or for another client is born new.',
  // The site composes the spec's sentence over this base, naming the wallet:
  // "wallet <n> holds no key this estate can sign with; it was reported by the
  // custody walk, not born here".
  WALLET_NOT_SIGNABLE:
    'This wallet holds no key this estate can sign with; it was reported by the custody walk, not born here, so no payment can leave it.',
  // The default only: every raise composes the spec's sentence naming the
  // account, the count and the list (`signingGroupSentence`).
  SIGNING_GROUP_AMBIGUOUS:
    'This estate’s account is assigned more than one signing group, so the estate names none and nothing was sent to the signing gateway. A person must fix the account at the access platform.',
  HELD_BUILD_STALE:
    'The funding account has made other payments since this one was held, so the approval that was signed for it can no longer be sent. Run the payment again to have it re-signed.',
  // THE FUNDING WALLET IS A SMART ACCOUNT (spec 102). The roads compose the
  // spec's sentences over these bases — "This payment could not be priced:
  // <their sentence>", "This account holds US$<balance> of USDC on <chain>; the
  // set needs US$<total> plus the paymaster’s fee of at most US$<ceiling>. Fund
  // it before it can leave." — and none of them says "gas".
  PAYMENT_UNPRICED: 'This payment could not be priced, so it was not submitted.',
  PAYMENT_PRICING_UNAVAILABLE:
    'This payment could not be priced because the service that prices it could not be reached, so it was not submitted.',
  OPERATION_NOT_ACCEPTED: 'The operation was not accepted for submission, so the payment did not leave.',
  FUNDING_ACCOUNT_SHORT:
    'The funding account does not hold enough to cover this run and the paymaster’s fee. Fund it before it can leave.',
  FUNDING_ACCOUNT_ROAD_CLOSED: 'Payments from this estate’s funding account cannot travel on this network yet.',
  FUNDING_ACCOUNT_ALREADY_SET:
    'This estate’s funding is already held in a smart account; nothing was changed.',
  CHAIN_UNREACHABLE: 'The network could not be read, so nothing was submitted.',

  TRANSIT_NOT_AGREED:
    'Billing cannot be activated: the transit to production mode has not reached the point where the client and the officer have agreed the estate works. Nothing was recorded.',
  TRANSIT_REGISTER_UNAVAILABLE:
    'The transit register could not be read, so the ceremony’s state could not be confirmed. Nothing was recorded.',
  TRANSIT_RECORD_NOT_FOUND:
    'No transit to production mode has been opened for this estate yet. The ceremony begins with the acceptance interview.',
  TRANSIT_STEP_OUT_OF_ORDER:
    'That step of the transit cannot happen yet: the step before it has not happened. Nothing was recorded.',
  TRANSIT_ALREADY_OPEN:
    'A transit is already under way for this estate. Continue the one that stands — the record says exactly where it is.',
  TRANSIT_LIVE_CHAIN_SET_UNCONFIGURED:
    'The networks an estate widens onto in production mode have not been configured, so nothing can be widened. Nothing was changed.',
  TRANSIT_NOTHING_TO_REISSUE:
    'This estate holds no compiled policy to re-issue, so there is nothing to widen. Nothing was changed.',
  TRANSIT_REISSUE_INCOMPLETE:
    'One of this estate’s policies could not be re-issued, so the widening was refused in full. Nothing was changed.',
  TRANSIT_CHARTER_FIGURES_UNANSWERED:
    'This estate’s charter does not state the company ceiling (C2) and the daily total (C3), so the widening cannot write them to its signing entries. Answer the two in the Onboarding room; the ceremony continues from this step. Nothing already done was undone.',

  TRANSIT_IDENTITY_NOT_VERIFIED:
    'The move to production mode is refused until identity verification stands verified for everyone it is required of. Limited mode needs no verification; the move to production mode does. Nothing was changed.',
  KYC_REGISTER_UNAVAILABLE:
    'The identity verification register could not be read, so it could not be confirmed that verification stands. Nothing was changed.',
  KYC_SUBJECT_UNRESOLVED:
    'The estate has not recorded enough to say who this verification is of, so none was started. Nothing was changed.',
  KYC_VERIFICATION_NOT_FOUND: 'There is no such identity verification.',
  KYC_VERIFICATION_ALREADY_RESOLVED:
    'That identity verification has already been resolved. A fresh check is a new verification; a resolved one is never re-stated.',
  KYC_VERIFICATION_REJECTED:
    'Identity verification was not passed. The record keeps the attempt, and a fresh check may be started.',
  KYC_VERIFICATION_UNDECIDED:
    'This identity verification has not been decided yet. It is with the verifier, and the record will say so as soon as it is.',
  KYC_EVIDENCE_REPLAYED:
    'That verification evidence is already recorded against another check, so nothing was recorded. Each piece of evidence counts once.',
  KYC_JURISDICTION_UNRESOLVED:
    'The country your company is in could not be read from your answers, so no identity check was started. Nothing was changed.',
  KYC_VERIFIER_UNCONFIGURED:
    'Identity verification is not configured on this deployment, so no check can be made and no estate can be moved to production mode. An estate in limited mode is unaffected.',
  KYC_VERIFIER_UNREACHABLE:
    'The identity verification service could not be reached, so nothing could be checked or read. Nothing was changed.',
  KYC_VERIFIER_REFUSED:
    'The identity verification service refused this request, so nothing was checked. Nothing was changed.',
  KYC_VERIFIER_PROTOCOL:
    'The identity verification service returned a response this application will not interpret, so nothing was recorded.',
  KYC_SUBJECT_REF_NOT_OPAQUE:
    'An identity check is referred to by an opaque reference and never by a person’s details. Nothing was sent.',

  ACTIVATION_ALREADY_STANDING:
    'Billing is already active for this estate. It was activated once, and one activation is all there is — a correction supersedes it, it is never activated twice.',
  ACTIVATION_REF_CONFLICT:
    'That transit record already activated billing for a different estate, so it cannot activate this one.',
  ACTIVATION_NOT_FOUND: 'There is no such billing activation.',
  ACTIVATION_ALREADY_SUPERSEDED:
    'That billing activation has already been corrected, so it cannot be corrected again. Correct the activation that replaced it.',
  ACTIVATION_PLAN_UNCONFIGURED:
    'The plan this estate activates on has not been configured, so billing cannot be activated. Nothing was recorded.',

  REHEARSAL_LIVE_ESTATE:
    'The acceptance rehearsal runs only against an estate in limited mode. This estate is in production mode, where a rehearsal would move money with no limit on it. Nothing was submitted.',
  REHEARSAL_REALM_UNREADABLE:
    'Whether this estate is in limited mode or in production mode could not be read, so it cannot be confirmed to be in limited mode. Nothing was submitted.',
  REHEARSAL_NOTHING_TO_REPLAY:
    'This estate has no confirmed interview, so there is nothing to replay and no compiled policy to rehearse against.',
  REHEARSAL_ANSWER_STORE_UNAVAILABLE:
    'The answer store could not be reached, so the interview could not be replayed. Nothing was submitted.',
  REHEARSAL_FAUCET_UNCONFIGURED:
    'This deployment names no faucet for the rehearsal’s test network, so the rehearsal’s probe transactions cannot be funded. Nothing was submitted.',
  REHEARSAL_REPORT_NOT_FOUND: 'There is no acceptance rehearsal report under that reference.',
  REHEARSAL_REPORT_NOT_THIS_ESTATE:
    'That acceptance rehearsal report belongs to a different estate, so it is not evidence about this one.',
  REHEARSAL_NOT_PASSED:
    'That acceptance rehearsal did not pass: it lists findings that have not been answered. The rehearsal is what "works one hundred per cent" means, and it comes before the transit, not after it.',
  REHEARSAL_NO_SANDBOX_NETWORK:
    'This charter permits no network the acceptance rehearsal can use. The rehearsal submits on the AEREDIUM test network and nowhere else, so nothing was submitted for this line.',
  REHEARSAL_NETWORK_NOT_SANDBOX:
    'The network this deployment names for the acceptance rehearsal is not one kept for rehearsals alone, so the rehearsal will not submit on it. Nothing was submitted.',
  REHEARSAL_FAUCET_SILENT:
    'The test network’s faucet did not answer, so this line was not funded and was not submitted. No balance of the client’s was used in its place.',
  REHEARSAL_FAUCET_REFUSED:
    'The test network’s faucet refused the draw, so this line was not funded and was not submitted. No balance of the client’s was used in its place. The faucet’s own words are carried with this refusal.',
  REHEARSAL_FACT_NOT_CARRIED:
    'A payment run cannot state the fact this line turns on, so the line was not submitted and is not proved.',
  REHEARSAL_ROAD_COULD_NOT_CARRY:
    'The estate’s own payment road could not carry this line, so it is not proved. The estate’s own words are carried with this refusal.',
  REHEARSAL_CLIENT_ACT_OWED:
    'This line is proved by an act that is the client’s under their charter, and the estate’s record holds none in limited mode since the charter’s current version. The officer does not perform it for them.',

  ACCRUAL_ALREADY_WRITTEN: 'A fee has already been recorded for this payment.',
  SETTLEMENT_PERIOD_NOT_CLOSED: 'This billing period is not closed yet.',
  SETTLEMENT_ALREADY_PREPARED: 'A settlement has already been prepared for this period.',
  MERKLE_MISMATCH:
    'The itemised fees do not match the total recorded for this period, so the settlement was not prepared.',
  ALLOWANCE_INSUFFICIENT:
    'The funding account has not granted enough allowance to settle this period’s fees.',

  VISIBILITY_GRANT_WIDENS_ANCESTOR:
    'A charter beneath you cannot be allowed to see more than you allowed. Sight tightens downward and never widens, exactly as money does, so this charter was refused rather than compiled.',
  VISIBILITY_WIDENING_NEEDS_CEREMONY:
    'Giving someone sight they do not have is a change your approvers sign for. Taking sight away is free; granting it travels your change ceremony, exactly as granting money does.',
  VISIBILITY_STANDING_UNREADABLE:
    'Where you stand in this estate\u2019s tree could not be read, so what you may see could not be worked out. Nothing is shown until it can be \u2014 sight not granted is sight refused.',

  /* THE CHANGE QUORUM THE CHARTER SET (spec 72). Each sentence says the same
   * three things a key holder needs in one hearing: what was refused, whose
   * answer decides it instead, and that nothing was recorded. The charter
   * QUESTION each one rests on travels in `detail.cause`, because the question
   * that governs a particular ceremony is a fact about that ceremony and these
   * sentences are frozen. */
  CHANGE_QUORUM_NOT_YOURS_TO_SET:
    'How many people must agree to a change is your charter\u2019s answer, not a number sent with the ' +
    'request. Your estate\u2019s change governance already holds it, and this ceremony takes it from ' +
    'there. Nothing was opened.',
  CHANGE_SIGNER_NOT_ON_ROSTER:
    'Changing these rules is signed by the people your charter names for it, and that list is not ' +
    'the same list as the one that releases a payment. Your signature was not recorded.',
  CHANGE_GOVERNANCE_UNREADABLE:
    'How many must agree to this change, and who may sign it, could not be read from your estate\u2019s ' +
    'change governance \u2014 so it was not guessed at. Nothing was opened, signed or applied.',
  AGENT_CONNECTION_DOORS_UNSET:
    'This deployment has not been told where its MCP doors are, so an agent added here could not ' +
    'be handed a connection. Nothing was minted.',
  AGENT_WALLET_REGISTRATION_REFUSED:
    'The wallet server would not register this agent, so it has no child wallet and nothing was ' +
    'written to your policy engine. Nothing was minted.',
  AGENT_FUNDING_WALLET_UNKNOWN:
    'An agent\u2019s wallet is created beneath one of your own wallets, so adding one has to be told ' +
    'which of them funds it. Nothing was minted.',
  AGENT_LEVEL_ACCOUNT_UNKNOWN:
    'This organisation has no agents account yet, so there is nowhere for an agent to live.',
  AGENT_LEVEL_ACCOUNT_AMBIGUOUS:
    'This organisation holds more than one account, and nothing here can tell which one its ' +
    'agents belong to. Name the agents account.',
  AGENT_LEVEL_ACCOUNT_MISMATCH:
    'There is one Agent Level per organisation, and it holds a different agents account than the ' +
    'one this ceremony named. Nothing was minted.',
  SUBESTATE_NOT_FOUND: 'There is no such sub-estate.',
  WALLET_NOT_FOUND: 'There is no such wallet in this estate’s record.',
  PAYMENT_NOT_FOUND:
    'There is no such executed payment in this estate’s record, so there is no remittance advice to draw.',
  EXPORT_NOT_FOUND:
    'No export of this estate carries that reference. Nothing was issued under it, and nothing else is offered in its place.',
  SUBESTATE_ALREADY_DESIGNATED:
    'That organisation is already a sub-estate. It is designated once; its own level 1 governs it from then on.',
  SUBESTATE_EXCEEDS_PARENT_CEILING:
    'This answer is larger than the ceiling the estate above you set, so the charter was not compiled. Everything a sub-estate charters must fit inside its parent\u2019s charter; ask the estate above you to make room, or answer within it.',
  SUBESTATE_PARENT_CEILING_UNREADABLE:
    'The ceiling of the estate above this one could not be read, so it could not be confirmed that this charter fits inside it. Nothing was compiled.',
  SUBESTATE_PARENT_CONSENT_MISSING:
    'This sub-estate cannot be moved to production mode until the estate above it has recorded its consent. It is a new client commercially, and the parent\u2019s word is part of the record.',
  SUBSIDIARY_ALREADY_DESIGNATED:
    'This estate has already designated a subsidiary under that name. A designation is a record of a decision: it is made once and it stands as it was recorded.',
  SUBSIDIARY_IS_ITS_OWN_ESTATE:
    'A subsidiary company is not shown on AER 360; it starts an AER 360 of its own.',

  /* THE APPROVER TAKES THEIR SEAT (spec 58). Every sentence here names the
   * PERSON's situation and the road on, because the reader is a key holder
   * looking at a panel of seats and the only useful answer is which seat could
   * not be granted and why. None of them says "contact support": every one of
   * these has a next step the key holder can take alone. */
  APPROVER_SEAT_NOT_IN_CHARTER:
    'Only the people your charter names as approvers can be given an approver’s seat. Naming somebody new is done in an interview, which is where policy is authored — not here.',
  APPROVER_SEAT_NOT_ENROLLED:
    'This person holds no credential in this estate yet, so there is nothing to seat. Invite them; their seat completes itself when they bind their passkey.',
  APPROVER_SEAT_AMBIGUOUS:
    'This email address matches more than one enrolled credential, so which one to seat cannot be told from the record. Nothing was changed. Withdraw or revoke the credentials that are no longer this person’s, and grant the seat again.',
  APPROVER_SEAT_CREDENTIAL_SHARED:
    'This person’s passkey speaks for a credential that other people in this estate also hold, so there is no credential of their own to seat, and seating the one they hold would seat everyone who holds it. Nothing was changed. Invite this person again to give them their own; their seat completes itself when they bind their passkey.',
  /* THE DEFAULT SENTENCE ONLY (spec 95, count 2). Every raise composes its own
   * through `rosterSeatNotReboundSentence`, naming the roster, the person and
   * the platform's own words; this stands if a raise ever reaches a screen
   * without one. */
  ROSTER_SEAT_NOT_REBOUND:
    'The access platform would not move this person’s roster seat to their new credential, so the seat stays bound to the credential it held. Nothing was marked rebound. The platform’s own words are below.',
  /* THE APPROVERS SIGN A CHANGE OF WHO THE APPROVERS ARE (spec 99). The one
   * refusal this door adds: nothing to sign under that id. `detail.cause` says
   * which of the two it was — not listed by the platform, or not proposed here. */
  ROSTER_CHANGE_UNKNOWN:
    'No roster change with this id is held for this estate: the access platform lists none, or this estate did not propose it and cannot say what it changes. Nothing was signed.',
  APPROVER_SEATS_CHARTER_UNREADABLE:
    'Your charter could not be read, so the approvers it names could not be listed. No seat was granted or withdrawn.',
  APPROVER_SEAT_POLICY_UNREADABLE:
    'This estate’s own policy entry could not be identified at the access platform, so there is nowhere to record an approver’s seat. Nothing was changed.',

  /* THE WALK THAT CANNOT BE HALF-TAKEN (spec 64, count 2). The general sentence
   * for each; the route composes the SPECIFICS — whose invitation, sent when,
   * expiring when — through `inviteAlreadyStandingSentence` below, so the words
   * still have one home. */
  INVITE_ALREADY_STANDING:
    'An invitation to this person already stands, so a second one was not created. Resend the one that stands, or withdraw it first — two live invitations to one address is how an estate ends up with two keys for one person and no way to tell which to seat.',
  INVITE_NOT_RESENDABLE:
    'This invitation cannot be sent again. Only an invitation that still stands can be — one already used, withdrawn or lapsed stays on the record as it is — and an invitation created before this estate could send one again carries no link to send. Withdraw it and invite this person again.',

  // --- THE RECOVERY RIGHT (Spec AER360-R3-6). The default sentences; every raise
  // that knows a figure, an address or a setting composes its own around them.
  RECOVERY_ROAD_CLOSED:
    'The recovery road is closed on this deployment: it names no endpoint for the recovery network (RECOVERY_RPC). Nothing was read and nothing was sent.',
  RECOVERY_NO_OBSERVER:
    'The recovery road is closed on this deployment: it names one source for the recovery network (RECOVERY_RPC) and no observer (RECOVERY_OBSERVER_RPC is empty and EVM_OBSERVER_URLS does not name the recovery chain). Nothing of the recovery right is read through one source alone; nothing was read and nothing was sent.',
  RECOVERY_NETWORK_MISMATCH:
    'The recovery network this deployment names and the chain it reaches disagree, so the recovery road is stopped. Nothing was sent.',
  RECOVERY_SPONSOR_UNCONFIGURED:
    'This deployment holds no sponsor key for the recovery network (RECOVERY_SPONSOR_PRIVATE_KEY), so no authority or account can be born and no signer can be funded. Nothing was sent. Mint one with recovery-sponsor.mjs --birth and add its line to the environment.',
  RECOVERY_SPONSOR_SHORT:
    'The estate’s sponsor holds less SEAR than this step needs. Nothing was sent. Fund it from the faucet (recovery-sponsor.mjs --fund).',
  RECOVERY_NOT_OPENED:
    'This estate has not set up its recovery right yet. Press “Set up your recovery right” on the Wallets screen.',
  RECOVERY_ALREADY_OPENED:
    'This estate’s recovery right is already set up: its recovery authority and its account stand on the chain. A second opening would be a second account, so nothing was done.',
  RECOVERY_OPENING_INCOMPLETE:
    'The opening of this estate’s recovery right stopped before the kit was confirmed against the chain. Continue it from where it stands: nothing is redone, and the same addresses are used.',
  RECOVERY_PARAMETERS_INVALID:
    'The recovery right cannot be opened with these values: the factory takes 1 to 10 signers, a threshold between 1 and the number of signers, and a waiting period at or above the network’s floor.',
  RECOVERY_NO_OPERATING_KEY:
    'This estate has no funding wallet yet, so there is no operating key for the account to obey. Give the estate its funding wallet first, on the Wallets screen.',
  RECOVERY_KIT_MISMATCH:
    'The kit does not carry the values the chain holds. Download the kit again from the values on this screen, then confirm.',
  RECOVERY_GAS_PRICE_ABOVE_CEILING:
    'The recovery network answers a gas price above the ceiling this deployment sets (RECOVERY_GAS_PRICE_MAX_WEI). Nothing was built, signed or sent at that price.',
  RECOVERY_CONTRACT_REFUSED:
    'The contract refused this step. Nothing was changed on the chain.',
  RECOVERY_SEND_UNCONFIRMED:
    'A transaction was sent to the recovery network and is not confirmed by two sources: the first source and the observer do not both report it mined in the same block with the same status. Its hash is carried with this refusal. Read it on the explorer before anything else is done, and do not send it again.',
  RECOVERY_ALARM_NOT_FOUND: 'There is no such recovery alarm in this estate’s record.',
  RECOVERY_ALARM_CLOSED: 'This recovery alarm is closed, so there is nothing to confirm or cancel. Nothing was changed.',
  RECOVERY_ANNOUNCEMENT_INVALID:
    'An announcement names the account and a window with its start before its end, in the future or open now. Nothing was recorded.',
  RECOVERY_REPLACEMENT_PENDING:
    'A replacement of the recovery authority is already pending. Apply it once its moment has come, or cancel it, before proposing another.',

  // --- THE SOLANA ROAD (Spec AER360-SOL-114 §4). The estate's own four; every
  // raise that knows a figure, an address or a setting composes its own around them.
  SOLANA_ROAD_CLOSED:
    'The Solana road is closed on this deployment: it names fewer than two Solana endpoints (SOLANA_RPC_URLS). Nothing was read and nothing was sent.',
  SOLANA_TOKEN_ACCOUNT_ABSENT:
    'This payee has not received USDC yet, so there is no USDC account on Solana to pay into. Nothing was sent. The payee must receive USDC once before it can be paid here.',
  WALLET_CURVE_MISMATCH:
    'This wallet’s key is not of the curve this payment’s network runs on — a wallet pays only on the network its key’s curve belongs to. Nothing was sent.',
  SOLANA_SOURCES_DISAGREE:
    'The estate’s two Solana endpoints did not answer alike, so the Solana road is stopped. Nothing was read and nothing was sent.',
  /* THE DEFAULT SENTENCES ONLY. Every raise composes its own — the failed one
   * around the cluster's final word, the expired one around the signature and
   * the retry's road — and these stand if one reaches a screen without them. */
  SOLANA_TOPUP_FAILED:
    'The Solana network did not carry the sponsor’s fee top-up. Nothing left the wallet; the platform’s signed top-up stands unbroadcast, and a new run asks it again.',
  SOLANA_TOPUP_EXPIRED:
    'The sponsor’s fee top-up passed its last valid block height without landing on the Solana network, so this attempt is over. Nothing left the wallet; the retry broadcasts the platform’s same signed bytes again.',

  /* BITCOIN, HELD AS A STORE OF VALUE (Spec AER360-BTC-1). The first is the
   * judgment with every door's ending in one; each door composes its own
   * (`bitcoinHeldNotPaidRefusal`). The third is the default only: the raise
   * that met the difference names the read, what each source answered and the
   * tips, and every later raise names the network, the read, the tips and the
   * bound and nothing of any wallet (Brief AER360-BTC-1b, finding 1). */
  // (BTC-2) The judgment's words are corrected with `BITCOIN_HELD_NOT_PAID_JUDGMENT`:
  // until Spec AER360-BTC-2 it said bitcoin "is not a method of payment".
  BITCOIN_HELD_NOT_PAID:
    'Bitcoin is held on this estate as a store of value and is not taken at this door: it is sent from a payment run, to a Bitcoin payee on the whitelist. Nothing was saved, checked or sent.',
  BITCOIN_ROAD_CLOSED:
    'The Bitcoin road is closed on this deployment: it names fewer than two sources to read this Bitcoin network through (BITCOIN_SOURCES). Nothing was read.',
  BITCOIN_SOURCES_DISAGREE:
    'The sources this service reads Bitcoin through did not answer alike, so the Bitcoin road is stopped. Nothing was read, and nothing is shown until they agree.',
  BITCOIN_READS_LIMITED:
    'More Bitcoin readings were asked for than one person may ask for in a minute, so this one was not taken. Nothing was read. Ask again in a minute.',

  /* BITCOIN, SENT (Spec AER360-BTC-2): the default sentences; every raise
   * composes its own with the door, the payment's number and the figures. */
  BITCOIN_NOT_HELD:
    'This estate’s charter does not say that the company holds bitcoin, so it neither holds nor pays bitcoin here. A company holds bitcoin by answering Yes to question C9B of the Policy Interview, through a charter change.',
  BITCOIN_TEST_NETWORK_NOT_OFFERED:
    'The Bitcoin test network is not offered on this estate: bitcoin is held and paid on the Bitcoin network alone, and test coin is not bitcoin.',
  BITCOIN_PAYMENT_NOT_BUILT:
    'This Bitcoin payment was not built. Nothing was built, nothing was signed and nothing was sent.',
  BITCOIN_FEE_RATE_UNSETTLED:
    'This payment’s network fee could not be built: the sources this service reads Bitcoin through do not state one fee rate. Nothing was signed and nothing was sent. Try again in a few minutes.',

  /* DEPARTMENTS ON LEVEL 1 (Spec AER360-DEPT-1): the default sentences, each
   * raise composing the founder's own with the name it is about. */
  DEPARTMENT_NAME_TAKEN: 'A department of that name already exists on this estate.',
  DEPARTMENT_NAME_INVALID: 'A name is one to sixty characters.',
  DEPARTMENT_UNKNOWN: 'There is no department of that name on this estate; a founder adds it on the Departments page first.',
  DEPARTMENT_PERSON_UNKNOWN: 'That person is not one of this estate’s own people.',
  INTERNAL_AFFAIRS_NOT_SHARED: 'This is an internal affair of the organisation and is not shared.',

  /* A WALLET'S PRINCIPAL (Spec AER360-PRINCIPAL-1): the founder's own words. */
  PRINCIPAL_REPLACED_BY_CHARTER_CHANGE:
    'A wallet’s principal is replaced by a charter change confirmed by the quorum, never by an administrative act.',
  PRINCIPAL_NOT_SEATED: 'The successor must be a person already seated on Level 1.',
  PRINCIPAL_OWN_SUCCESSOR: 'The principal cannot be his own successor.',
  PRINCIPAL_CASE_UNKNOWN:
    'The case must be one of: the sale of the business, the replacement by the force of the law, an event beyond anybody’s control or expectation.',
  PRINCIPAL_CAUSE_INVALID: 'A cause is one to five hundred characters.',
  PRINCIPAL_SEAT_SET_ASIDE: 'The seat of the principal being replaced does not count among the confirmers.',
  WALLET_PRINCIPAL_REQUIRED: 'A wallet is born with its principal: name one seated Level 1 person.',
  WALLET_SUCCESSOR_INVALID: 'A successor is a seated Level 1 person other than the principal, or not yet decided.',

  /* THE INCOMING TRANSFERS, IN TWO LISTS (Spec AER360-SPAM-1). */
  INCOMING_TRANSFER_NOT_FOUND: 'This estate holds no incoming transfer under that reference. Nothing was changed.',
  INCOMING_TRANSFER_HELD:
    'That transfer is held and is not this estate’s to mark yet. It stands in neither list until it can be assigned to this estate, and it can be marked then. Nothing was changed.',
  INCOMING_TRANSFER_OWN_MOVE:
    'That transfer is a move between this estate’s own addresses, so nothing arrived. It stands in neither list, Arrived or Spam, and cannot be marked. Nothing was changed.',

  /* EXTERNAL WALLETS (Spec AER360-EXT-1): the sentences as they stand where a
   * refusal reaches a screen without its raise. Every raise that knows the
   * figure, the network or the name composes its own around them. */
  EXTERNAL_WALLETS_REGISTER_CLOSED:
    'The register of external wallets is closed on this deployment: the setting AER360_EXTERNAL_WALLETS_PER_ESTATE, which states how many external wallets an estate may have, is not set. That is a fault of the deployment, not of this estate or of anything a person entered, and no external wallet can be added until it is set.',
  EXTERNAL_WALLETS_REGISTER_FULL:
    'This estate has as many external wallets standing as this deployment allows an estate, so no other can be added. Removing one makes room for another.',
  EXTERNAL_WALLET_NETWORK_NOT_READ:
    'AER 360 does not read that network from an address alone, so an external wallet cannot be added on it. Nothing was added.',
  EXTERNAL_WALLET_ADDRESS_NOT_OF_FORM:
    'That is not an address of the network it names, so nothing was added. Check the address and the network.',
  EXTERNAL_WALLET_IS_OWN:
    'That address is one of this estate’s own wallets, so it is not an external wallet. Nothing was added.',
  EXTERNAL_WALLET_ALREADY_STANDS:
    'That address on that network already stands among this estate’s external wallets. Nothing was added.',
  EXTERNAL_WALLET_NAME_INVALID: 'An external wallet’s name is one to sixty characters. Nothing was added.',
  EXTERNAL_WALLETS_WHOLE_ESTATE:
    'External wallets belong to the whole estate, and are shown and changed only where the whole estate is seen. Your sight is of a part of it.',
  EXTERNAL_WALLET_NOT_FOUND: 'There is no such external wallet in this estate’s register. Nothing was changed.',
  /* EXTERNAL WALLETS, THE PROOF BY A SIGNED MESSAGE (Spec AER360-EXT-3): the
   * sentences as they stand where a refusal reaches a screen without its
   * raise. Every raise that knows the wallet, the network or the address
   * composes its own around them. */
  EXTERNAL_WALLET_KEY_NOT_ACCEPTED:
    'What was entered has the shape of a private key or of a recovery phrase. AER 360 never holds, asks for or accepts a key of an external wallet, so it was refused, nothing of it was kept, and nothing was changed. A proof is the signature alone, made in the wallet’s own software.',
  EXTERNAL_WALLET_PROOF_NOT_BY_THIS_ROAD:
    'This wallet cannot be proven by a signed message, and AER 360 takes no weaker sign as proof. Nothing of the wallet was changed.',
  EXTERNAL_WALLET_PROOF_NOT_ASKED:
    'No message waits to be signed for this wallet, so there is nothing a signature could be checked against. Ask for a message to sign first. Nothing of the wallet was changed.',
  EXTERNAL_WALLET_PROOF_NOT_A_SIGNATURE:
    'What was brought is not a signature of this wallet’s network, so nothing was checked and nothing of the wallet was changed.',
  EXTERNAL_WALLET_PROOF_OTHER_ADDRESS:
    'This is not this wallet’s address’s signature of the message asked. If this wallet’s own key did sign, then what it signed was not the message asked, to the letter. Nothing of the wallet was changed.',
  EXTERNAL_WALLET_PROOF_OTHER_MESSAGE:
    'This is this wallet’s address’s signature of another message, not of the one asked for this wallet. Nothing of the wallet was changed.',
  EXTERNAL_WALLET_PROOF_MESSAGE_USED:
    'This is this wallet’s address’s signature of a message that has already been used: it proved control once, and a message is used once. Ask for a new message to bring a new proof. Nothing of the wallet was changed.',
  EXTERNAL_WALLET_PROOF_MESSAGE_REPLACED:
    'This is this wallet’s address’s signature of a message that is no longer the one asked: a newer asking replaced it. Sign the message that is shown now. Nothing of the wallet was changed.',
  EXTERNAL_WALLET_NOT_PUT_FORWARD:
    'This address is now one of this estate’s own wallets, so it is no external wallet and is not put forward as one. Nothing was added to the payees’ register.',
  CONNECTIONS_WHOLE_ESTATE: 'Connections are read at the root of the estate.',
  CONNECTION_NOT_FOUND: 'No such connection.',
  CONNECTION_KIND_UNKNOWN: 'That is not a kind of connection.',
  CONNECTION_PROVIDER_NOT_OFFERED: 'That is not one of the places this kind of connection can be made to.',
  CONNECTION_NAME_INVALID: 'Give the connection a name of at most 80 characters.',
  CONNECTION_FIELDS_NOT_AS_ASKED: 'What was supplied is not what this connection asks for. Nothing was read and nothing was saved.',
  CONNECTION_CANNOT_BE_KEPT:
    'This deployment holds no sealing master, so a connection cannot be kept. That is a fault of the deployment, not of this estate or of anything a person entered. Nothing was read and nothing was saved.',
  CONNECTION_APPROVALS_NOT_READ:
    'The number of approvals read for this estate is not between one and five, so the connection was not asked for. Nothing was read and nothing was saved.',
  CONNECTION_NOT_READ: 'This connection was not saved: it could not be read.',
  CONNECTION_NOT_WAITING: 'This connection is not waiting for approval.',
  CONNECTION_ALREADY_APPROVED: 'You have already approved this connection.',
  CONNECTION_ASKINGS_LIMITED:
    'More connections were asked for than may be asked for in an hour, so this one was not asked for. Nothing was read and nothing was saved. Ask again later.',
  CONNECTIONS_ROAD_CLOSED:
    'No connection can be asked for on this deployment: the setting AER360_CONNECTIONS_PER_ESTATE, which states how many connections an estate may hold, is not set. That is a fault of the deployment, not of this estate or of anything a person entered. Nothing was read and nothing was saved. The connections that stand are still read and shown.',
  CONNECTIONS_CEILING_REACHED:
    'This estate holds as many connections as this deployment allows an estate, so no other can be asked for. Nothing was read and nothing was saved. Removing one makes room for another.',
  CONNECTION_READ_NOT_BEGUN:
    'This connection was not asked for: too many reads were under way, so the provider was asked nothing. Nothing was read and nothing was saved, and this asking is not counted. Ask again in a moment.',
  CONNECTION_NOT_CONNECTED: 'This connection waits for approval, so nothing is read from it yet. The provider was asked nothing.',
  CONNECTION_ADDRESS_NETWORK_NOT_OFFERED:
    'That is not an asset on a network this estate can pay on today, so no address was asked for. The provider was asked nothing.',
  CONNECTION_ADDRESS_ASKINGS_LIMITED:
    'More askings were made of this estate’s connections than may be made in an hour, so this address was not asked for. The provider was asked nothing. Ask again later.',
  CONNECTION_ADDRESS_NOT_READ: 'Nothing was put forward: the address could not be read again as one this estate can pay to.',
  CONNECTION_ADDRESS_CHANGED:
    'Nothing was put forward: the provider now answers another address than the one you were shown. Read the address again, and put forward what is shown then.',
  CONNECTION_ADDRESS_ALREADY_PUT_FORWARD:
    'Nothing was put forward: this address already stands on the Payees page as put forward from this estate’s connections.',
  ESTATE_CONNECTION_WORD_NOT_ACCEPTED:
    'That word was not accepted. Nothing was connected and nothing was shared. A word is used once, and only while the estate that opened it keeps it open: ask them for a new one.',
  ESTATE_CONNECTION_WORD_TRIES_LIMITED:
    'More words were entered than may be entered in an hour, so this one was not looked at. Nothing was connected. Try again later.',
  ESTATE_CONNECTION_WORD_USED: 'The word has been used, so it can no longer be withdrawn. Nothing was changed. The connection can be ended.',
  ESTATE_CONNECTION_NOT_CONNECTED:
    'This connection is not connected: both estates have not agreed, or it has ended. Nothing is given, taken back or put forward through it.',
  ESTATE_CONNECTION_ADDRESS_NOT_OWN: 'That is not one of this estate’s own receiving addresses on that network, so it was not given.',
  ESTATE_CONNECTION_ADDRESS_ALREADY_GIVEN: 'This address is given through this connection already, on that network. Nothing was changed.',
  ESTATE_CONNECTION_ADDRESS_NOT_FOUND: 'No such address stands given through this connection.',
  ESTATE_CONNECTION_ADDRESS_NOT_PAYABLE: 'Nothing was put forward: this estate cannot pay on the network this address was given for today.',
  ESTATE_CONNECTION_ADDRESS_ALREADY_PUT_FORWARD: 'Nothing was put forward: this address already stands on the Payees page as put forward from this connection.',
  ESTATE_CONNECTION_ACTS_LIMITED:
    'More connections with other estates were opened, or more addresses given through them, than may be in an hour, so this was not done. Nothing was changed. Try again later.',
  ESTATE_CONNECTION_ADDRESSES_FULL:
    'As many addresses stand given through this connection as one estate may have standing given through one. Nothing was given. Taking one back makes room for another.',

  REQUEST_MALFORMED: 'That request could not be read.',
  INTERNAL_ERROR: 'Something went wrong at our end. Nothing was changed.',
});

/**
 * Where the limit that refused came from. This is the "with provenance" half of
 * §6 — a refusal an accountant can escalate without a support ticket, because it
 * names the authority behind it.
 */
export interface RefusalProvenance {
  /** e.g. 'aap_policy', 'rate_row', 'one_off_grants', 'chain_registry'. */
  source: string;
  /** Identifier within that source: a policy entry id, a rate row id, a period. */
  reference?: string;
  /** When the authority was read or observed. */
  observedAt?: string;
  /** The declared rate source name, on anything priced (§7). */
  rateSource?: string;
}

/**
 * THE ROADS A REFUSAL MAY NAME (spec 40, count 4). Closed, like every other
 * vocabulary in this file, and for the same reason: a road invented at the point
 * of use is a road no screen knows how to follow.
 */
export const REFUSAL_ROADS = [
  // THE STALE READ-BACK (the architect's amendment of 27 August 2026, from the
  // live walk). An interview reopened to `in_progress` while a person's browser
  // still showed an old read-back: pressing confirm answered INTERVIEW_NOT_OPEN
  // and left them holding a true sentence and a dead page. The road is back into
  // the wizard at its resumed page, where a fresh read-back is reached by
  // answering forward exactly as the first time.
  'continue_interview',
  // THE RUN THAT ALREADY CARRIES THE REFERENCE (Spec AER360-RUN-ROAD, item 5).
  // A client company, 6 October 2026: a second press of the same run was
  // answered IDEMPOTENCY_KEY_REUSED seven times and named no run, so the
  // founder could not find the one he had made. The road is that run's own
  // page, named by `runId`.
  'open_run',
] as const;

export type RefusalRoad = (typeof REFUSAL_ROADS)[number];

export interface RefusalWay {
  readonly kind: RefusalRoad;
  /**
   * The words of the control that follows this road — the server's, not a
   * screen's, so the refusal's sentence and the button's accessible name cannot
   * drift apart.
   */
  readonly label: string;
  /** The interview the road leads into, when it leads into a wizard. */
  readonly interviewId?: string;
  /** The run whose own page the road leads to, when it leads to a run (`open_run`). */
  readonly runId?: string;
}

/** A refusal, ready to be rendered inline in the UI or returned by the API. */
export interface Refusal {
  code: RefusalCode;
  message: string;
  /** Specifics: the cap, the shortfall, the row that clashed. Never secret. */
  detail?: Record<string, string>;
  /**
   * THE GHOST THIS REFUSAL IS ABOUT (spec 27).
   *
   * Present only when the browser is holding a passkey THIS ESTATE HAS NOT
   * REGISTERED — one it just presented at the door, or one it just created for
   * an enrolment that then failed. The client answers it by calling
   * `PublicKeyCredential.signalUnknownCredential`, and the browser deletes or
   * hides the key.
   *
   * It is a STRUCTURED field rather than a line of `detail` for two reasons: it
   * is machine input, not something a person should be read aloud, and the rule
   * that governs it is absolute — a refusal names a stale credential ONLY when
   * the estate registered nothing. A refusal raised after the enrolment row is
   * written must never carry it, or the browser would be told to delete a
   * passkey that works.
   */
  staleCredential?: StaleCredential;
  /**
   * THE PAGE THIS REFUSAL IS ANSWERED ON (spec 33).
   *
   * Present only on a refusal about the RECORD rather than about the page in
   * front of the person: two answers that contradict each other, one of them
   * somewhere behind. The wizard walks there and renders that question, carrying
   * this refusal's own sentence with it.
   *
   * A STRUCTURED field rather than a line of `detail`, for the same reason
   * `staleCredential` is one: it is machine input. A question id is a thing this
   * product never shows a client — the pages are prose, not numbered — so read
   * aloud as "Fix At: C12" it would be noise in the middle of a sentence that
   * has to be understood on hearing. The `detail.cause` says what to do in
   * words; this says where the wizard goes.
   */
  walkBackTo?: { questionId: string };
  /**
   * THE ROAD THIS REFUSAL NAMES (spec 40, count 4; the architect's amendment of
   * 27 August 2026).
   *
   * "A control pressed in a state that no longer honours it must not merely
   * refuse; it walks the person to where the action lives."
   *
   * Present when there is somewhere to go, and it carries the WORDS of the
   * control as well as the road, because the sentence shown to a client is the
   * one the server wrote and a control's accessible name is part of that
   * sentence. A screen renders the control beside the refusal; a screen that has
   * no way to follow the road renders nothing extra and the sentence still names
   * the road in words, so nobody is left with less than they had.
   *
   * A STRUCTURED field rather than a line of `detail`, for the same reason
   * `walkBackTo` is one: it is machine input. "Road: continue interview" read
   * aloud in the middle of a list of diagnostics is noise.
   */
  road?: RefusalWay;
  /**
   * ONE SENTENCE OF OURS, SAID AFTER THIS REFUSAL'S OWN AND NEVER IN PLACE OF IT
   * (Spec AER360-117, item 2): what the refusal means to the founder and the
   * thing to do, out of `FOUNDER_SENTENCE_FOR_PLATFORM_REFUSAL` (`explain.ts`).
   * Set by the run's review on every refusal it reports, and rendered on its own
   * line beneath the message, which stays word for word above it. Absent on
   * every other refusal, which reads exactly as it always did.
   */
  founderSaid?: string;
  provenance?: RefusalProvenance;
  /** Set when the refusal is one the author may acknowledge and proceed past. */
  acknowledgeable?: boolean;
  /** Which pay in a set or row in a CSV this refusal belongs to, when relevant. */
  rowIndex?: number;
}

/**
 * THE PLATFORM'S OWN REFUSAL, QUOTED FOR A PERSON TO HEAR (spec 44, count 2).
 *
 * Said in ONE place because it is said in two: the dashboard's not-provisioned
 * notice, where a client meets it, and the WORKSPACE_NOT_PROVISIONED refusal
 * every road — the concierge's included — answers a blocked estate with. Two
 * copies of this sentence would be two sentences a week from now.
 *
 * THE WORDS INSIDE THE QUOTATION MARKS ARE THE PLATFORM'S, UNTOUCHED. The only
 * mark this adds is the full stop AFTER the closing quote, and only when the
 * platform's own sentence did not close itself — the founder reads by ear, and a
 * quotation that never lands runs into whatever is said next.
 *
 * An empty refusal composes an empty string, never a sentence about there being
 * nothing to say: the callers fall back to what they said before spec 44, which
 * is the honest thing to do when the platform gave no words.
 */
export function platformSaidSentence(said: string | undefined | null): string {
  const words = (said ?? '').trim();
  if (!words) return '';
  return `The access platform said: “${words}”${/[.!?…]$/.test(words) ? '' : '.'}`;
}

export function refusal(
  code: RefusalCode,
  opts: Omit<Refusal, 'code' | 'message'> & { message?: string } = {},
): Refusal {
  const { message, ...rest } = opts;
  return { code, message: message ?? REFUSAL_MESSAGES[code], ...rest };
}

/**
 * The thrown form. Routes turn this into an HTTP body verbatim, so a refusal
 * reads identically whether it surfaced from a service call or an API call.
 */
export class RefusalError extends Error {
  constructor(readonly refusal: Refusal) {
    super(`${refusal.code}: ${refusal.message}`);
    this.name = 'RefusalError';
  }

  static of(
    code: RefusalCode,
    opts: Omit<Refusal, 'code' | 'message'> & { message?: string } = {},
  ): RefusalError {
    return new RefusalError(refusal(code, opts));
  }
}

export function isRefusalCode(value: string): value is RefusalCode {
  return (REFUSAL_CODES as readonly string[]).includes(value);
}

/* ══════════════════════════════════════════════════════════════════════════
 * A STORED NAME IS NOT SHOWN AS IT IS STORED (Spec AER360-PLAIN-2, item 1)
 *
 * The owner, 9 December 2026: "the word 'sandbox' should be removed everywhere
 * as well." A refusal's code is a stored name: it stands in a payment's failure
 * reason, in the trail, in every client built against this estate, and it is
 * not renamed. But a code is also SHOWN — beside the refusal on a page, in a
 * run's own line, in the manual's reference, and in what Claude is handed to
 * say. So the four codes that carry the old word each have a name they are
 * shown under, here, one by one; every other code is shown as it is stored.
 *
 * WHAT IS STORED AND SENT IS UNCHANGED. `refusalCodeShown` is for a sentence a
 * person reads; nothing compares, stores or sends its answer.
 * ══════════════════════════════════════════════════════════════════════════ */

/** The stored codes that carry the old word, each with the name it is shown under. */
export const REFUSAL_CODES_SHOWN_UNDER_ANOTHER_NAME: Readonly<Partial<Record<RefusalCode, string>>> = Object.freeze({
  SANDBOX_PAYMENT_CEILING: 'LIMIT_FOR_ONE_TRANSACTION',
  SANDBOX_ALLOWANCE_EXCEEDED: 'ALLOWANCE_NO_LONGER_HELD',
  REHEARSAL_NO_SANDBOX_NETWORK: 'REHEARSAL_NO_REHEARSAL_NETWORK',
  REHEARSAL_NETWORK_NOT_SANDBOX: 'REHEARSAL_NETWORK_NOT_FOR_REHEARSALS',
});

/** A refusal's code as a person is shown it, or as Claude is handed it to say. */
export function refusalCodeShown(code: string): string {
  return (REFUSAL_CODES_SHOWN_UNDER_ANOTHER_NAME as Readonly<Record<string, string | undefined>>)[code] ?? code;
}

/**
 * THE OTHER STORED NAMES THAT CARRY THE OLD WORD and can stand among a
 * refusal's specifics, each with the name it is shown under: the two network
 * fences (`networkchoice.ts`), the review's gate, and the journey's stage.
 * What is stored and sent is each name on the left, unchanged.
 */
export const STORED_NAMES_SHOWN_UNDER_ANOTHER_NAME: Readonly<Record<string, string>> = Object.freeze({
  sandbox_only: 'test_network_only',
  sandbox_realm: 'limited_mode_networks',
  sandbox_bound: 'estate_limit',
  working_the_sandbox: 'working_within_the_limit',
});

/**
 * ONE VALUE AMONG A REFUSAL'S SPECIFICS, AS IT IS SHOWN. A value that is a
 * stored name carrying the old word is shown under its other name; the
 * realm's stored value is said by the state's name — `sandbox` wherever it
 * stands, since it is nothing else, and `live` only where the field it stands
 * in is the realm's, because `live` is also said of other things; and every
 * other value is shown exactly as it is.
 */
export function storedNameShown(value: string, field?: string): string {
  if (value === SANDBOX_REALM) return LIMITED_MODE;
  if (value === LIVE_REALM && field !== undefined && /realm/i.test(field)) return PRODUCTION_MODE;
  return STORED_NAMES_SHOWN_UNDER_ANOTHER_NAME[value] ?? refusalCodeShown(value);
}

/**
 * A STORED FAILURE REASON, AS IT IS SHOWN. A payment keeps the refusal that
 * stopped it as `<CODE>: <sentence>`, word for word, and that row is never
 * rewritten. Shown, its code is the code's shown name; and a row that names
 * the allowance's refusal, which nothing raises any more, is read as the
 * sentence the table holds for it today, because the sentence it was written
 * with speaks of a bound that no longer exists. Every other reason is shown
 * exactly as it is stored.
 */
export function failureReasonShown(reason: string): string {
  // A trail line puts the attempt's outcome word first: "refused: <CODE>: <sentence>".
  const outcome = /^[a-z]+: (?=[A-Z])/.exec(reason)?.[0] ?? '';
  const rest = reason.slice(outcome.length);
  const at = rest.indexOf(':');
  const code = at <= 0 ? rest : rest.slice(0, at);
  if (!isRefusalCode(code)) return reason;
  if (code === 'SANDBOX_ALLOWANCE_EXCEEDED') return `${outcome}${refusalCodeShown(code)}: ${REFUSAL_MESSAGES[code]}`;
  return `${outcome}${refusalCodeShown(code)}${at <= 0 ? '' : rest.slice(at)}`;
}

/**
 * THE CODES NO CODE PATH RAISES ANY MORE, kept in the vocabulary so that a
 * stored row which names one is still read (Spec AER360-PLAIN-2, item 2, in
 * the manner Spec AER360-ONE-1a retired the fence `sandbox_realm`). A suite
 * holds that nothing in the shipped sources raises any of them.
 */
export const RETIRED_REFUSAL_CODES = ['SANDBOX_ALLOWANCE_EXCEEDED'] as const satisfies readonly RefusalCode[];

export function isRetiredRefusalCode(code: string): boolean {
  return (RETIRED_REFUSAL_CODES as readonly string[]).includes(code);
}

/* ══════════════════════════════════════════════════════════════════════════
 * A PERSON'S OWN LIMIT, REFUSED IN A SENTENCE THAT TELLS THE TRUTH (Spec
 * AER360-PLAIN-2, item 6): whose limit, its figure, the payment's figure, and
 * that the company's charter set it. Composed by the one law that holds it
 * (`services/sandboxlaw.ts`) with the figures it read; the table's own
 * sentence for `PERSON_LIMIT_EXCEEDED` is what is said where none is in hand.
 * ══════════════════════════════════════════════════════════════════════════ */

/** A payment above the person's figure for one payment. */
export function personPerPaymentLimitSentence(args: {
  email: string;
  limitUsdCents: bigint;
  amountUsdCents: bigint;
}): string {
  return (
    `This payment is ${usdCentsSaid(args.amountUsdCents)}, and ${args.email} may pay at most ` +
    `${usdCentsSaid(args.limitUsdCents)} in one payment from this account: your company’s charter set that limit for them. ` +
    `Make the payment ${usdCentsSaid(args.limitUsdCents)} or less, or have it entered by a person whose limit allows it.`
  );
}

/**
 * A payment that would take what the person has entered in the day above
 * their figure for a day. The day is the day in UTC, and the sentence says so.
 */
export function personDayLimitSentence(args: {
  email: string;
  limitUsdCents: bigint;
  amountUsdCents: bigint;
  enteredUsdCents: bigint;
}): string {
  return (
    `This payment is ${usdCentsSaid(args.amountUsdCents)} and would take what ${args.email} has entered from this account ` +
    `today to ${usdCentsSaid(args.enteredUsdCents + args.amountUsdCents)}, and they may pay at most ` +
    `${usdCentsSaid(args.limitUsdCents)} in one day: your company’s charter set that limit for them. ` +
    'The day is counted in UTC. Make the payment smaller, enter it on another day, or have it entered by a person whose limit allows it.'
  );
}

/* ══════════════════════════════════════════════════════════════════════════
 * THE ROOM YOU STAND IN (spec 40)
 *
 * The founder's ruling of 27 August 2026, on a client company's founder's report. A
 * person holding passkeys for more than one estate signed in with the wrong key,
 * landed in a workspace where he is a viewer, and met "Your credential does not
 * carry this permission. Required author. Held viewer." — every word of it true,
 * and none of it enough. It named neither the room he was standing in nor the
 * cure. Diagnosis cost an hour; the refusal knew the answer the whole time. The
 * founder: "That will keep on happening with users that have more than one
 * passkey."
 *
 * ─── ONE HOME, NOT PER-ROUTE COPIES ────────────────────────────────────────
 *
 * Every guard in this product that refuses a signed-in session on its STANDING
 * composes its sentence here. Nine sites throw ROLE_NOT_GRANTED across the
 * server; a sentence assembled at each of them would be nine sentences, and the
 * day one of them was edited the other eight would be the ones a client met.
 * The guards supply the FACTS — which estate, what is held, what is needed, and
 * their own extra clause where they have one — and this module supplies every
 * word.
 *
 * ─── WHY IT IS NOT THE STATIC MESSAGE ──────────────────────────────────────
 *
 * `REFUSAL_MESSAGES.ROLE_NOT_GRANTED` cannot say any of this: it is one frozen
 * string and the estate's name is not known until a request arrives. It stays as
 * the sentence for the refusals that have NO room to name — a sign-in refused
 * before a session existed, a Claude connection that never had one — because
 * "You are signed into…" said to somebody who is not signed in would be a false
 * sentence, and a refusal's whole job is to be true.
 *
 * ─── WRITTEN TO BE HEARD ONCE ──────────────────────────────────────────────
 *
 * The founder reads by ear. So the sentence is ordered the way a person needs
 * it: WHERE THEY ARE first, because that is the fact the hour was lost to; then
 * WHAT THIS ACTION NEEDS, with the policy attribution folded into the same
 * sentence rather than added as a fourth one nobody can act on; then THE CURE,
 * last, so the thing to do is the last thing heard. Three sentences, each
 * complete on its own, none of them requiring the others to be understood.
 * ══════════════════════════════════════════════════════════════════════════ */

/**
 * THE CURE, IN THE MULTI-KEY CASE — the one sentence the old refusal was missing.
 *
 * It offers no other estate and no shortcut into one. It says what the person's
 * own device will do, and why the labels on their keys are worth reading: the
 * keys were already labelled with their estate's name by the clean door of spec
 * 27, and this is where that labelling finally earns its keep.
 */
/**
 * WHAT A CLIENT'S SEAT REACHES (spec 110b, item 3), said on every standing
 * refusal a client meets — between the room and the multi-key cure, where a
 * guard's own clause goes — so a person seated as a lending wallet's client who
 * opens any other door is told what their seat is for rather than only what it
 * is not.
 */
export const CLIENT_SEAT_REACH =
  'A client’s seat reaches the payment runs of their own lending wallet — reading them and ' +
  'pressing to approve them — and nothing else in this estate.';

export const ESTATE_KEY_CURE =
  'If you meant a different estate, sign out and choose that estate’s key when your ' +
  'device offers the picker — each key is labelled with its estate’s name.';

/** The words of the control that offers the door beside the refusal (spec 40, count 3). */
export const SIGN_OUT_AND_CHOOSE = 'Sign out and choose a different key';

/**
 * THE FACTS A GUARD SUPPLIES. Everything else about the sentence is this
 * module's.
 */
export interface RoomAndStanding {
  /**
   * THE ESTATE THE SESSION STANDS IN, by the name its own client reads.
   *
   * Exactly one estate ever travels here, and that is the whole of spec 40's
   * privacy law: the refusal must never name the OTHER estates a person might
   * belong to, because the estate knows only itself. There is no parameter on
   * this interface through which a second name could arrive.
   */
  readonly workspace: string;
  /** The standings this session actually holds, in the evaluation's own order. */
  readonly held: readonly string[];
  /**
   * The standing the action needs, or null when the verdict is not about a
   * standing at all — the level-1 charter, another estate's record. Those
   * guards say what they need in `because`, in their own words.
   */
  readonly required: string | null;
  /**
   * The guard's own further fact, when its verdict needs one. One sentence,
   * ending in a full stop, said between the room and the cure.
   */
  readonly because?: string;
  /**
   * WHERE AN APPROVER'S STANDING COMES FROM (spec 58, count 5).
   *
   * Supplied only by the guards that refuse on the APPROVER standing, and only
   * when this deployment could actually read the estate's charter. Absent means
   * absent: the refusal then says exactly what it said before this spec, which
   * is the correct answer for a deployment that cannot read the charter — a
   * sentence about seats composed on no evidence would be a door drawn where
   * none was known to exist.
   */
  readonly approverSeat?: ApproverSeatStanding;
}

/**
 * THE TWO FACTS BEHIND THE APPROVER SENTENCES (spec 58, count 5).
 *
 * Both are read from the estate's own newest written charter, and neither is
 * ever inferred from the other. A charter that names approvers and does not name
 * YOU, and a charter that names nobody at all, are different situations with
 * different next steps, and the person hearing the refusal has to be able to
 * tell them apart.
 */
export interface ApproverSeatStanding {
  /** Does the compiled charter name anybody at all as an approver? */
  readonly charterNamesApprovers: boolean;
  /**
   * DOES THE REFUSED CALLER HOLD THE ESTATE'S PEN (spec 64, count 4)?
   *
   * The road a refusal names has to be one the person hearing it can walk.
   * "Approver standing is granted by this estate's key holder" is a useful
   * sentence to somebody who must go and ask; said TO the key holder it is the
   * product telling them to ask themselves — the exact shape of unhelpfulness
   * the founder's ruling of 30 August 2026 is about. So the guard reports
   * whether this caller is the one who would be asked, and the sentence changes.
   */
  readonly callerHoldsThePen: boolean;
  /**
   * Is the refused caller's OWN email address one the charter names?
   *
   * False when the charter does not name them AND when this estate holds no
   * email for their credential — the two are one answer here on purpose, because
   * the sentence this flag turns on is a positive claim ("your charter names
   * you"), and a positive claim is made only on evidence.
   */
  readonly callerIsNamed: boolean;
}

/**
 * THE ROAD TO AN APPROVER'S SEAT — the sentence the client's refusal lacked.
 *
 * The founder of an estate met ROLE_NOT_GRANTED at the payee-approve door on 29
 * August 2026 holding every true sentence this refusal has ever said and no way
 * at all to act on them. "Permissions come from your organisation's policy" is
 * true and it is where the sentence stopped: it named the authority and not the
 * hand that exercises it. This names the hand and the room.
 */
export const APPROVER_SEAT_ROAD =
  'Approver standing is granted by this estate’s key holder, from the approver seats in the ' +
  'People room.';

/**
 * SAID ONLY TO SOMEBODY THE CHARTER NAMES. It is the difference between "you are
 * not an approver here" and "you are one of this estate's approvers and nobody
 * has turned the key yet", and the second is what the founder's own case
 * actually was.
 */
export const APPROVER_SEAT_YOURS_UNGRANTED =
  'Your charter names you an approver; your seat has not been granted yet.';

/**
 * NO DOOR IS DRAWN THAT DOES NOT EXIST. A charter naming no approvers has no
 * seat to grant, so sending its holder to the People room would send them to an
 * empty panel. The road on is the one that authors policy — an interview.
 */
export const APPROVER_SEAT_CHARTER_NAMES_NONE =
  'Your charter names no approvers, so there is no seat for anyone to grant yet — approvers are ' +
  'named in an interview, which is where policy is authored.';

/**
 * The approver sentences, in the order they are heard: WHAT IS TRUE OF YOU
 * first, then WHERE THE SEAT COMES FROM. A person who is named needs to hear
 * that before they hear the room, because it is the fact that makes the room
 * worth walking to.
 */
/**
 * THE MATCHING ROAD, FOR A KEY HOLDER THE CHARTER NAMES (spec 64, count 4).
 *
 * Said INSTEAD OF `APPROVER_SEAT_ROAD` and never beside it. The road sentence
 * names the hand that grants a seat; when the hand is the reader's own, naming
 * it is a sentence they must translate before they can act, and the whole cure
 * of count 4 is that this person needs nobody. One press, in a named room.
 */
export const APPROVER_SEAT_TAKE_YOUR_OWN =
  'Your charter names you — take your seat in the People room with one press.';

export function approverSeatSentences(seat: ApproverSeatStanding | undefined): string[] {
  if (!seat) return [];
  if (!seat.charterNamesApprovers) return [APPROVER_SEAT_CHARTER_NAMES_NONE];
  if (!seat.callerIsNamed) return [APPROVER_SEAT_ROAD];
  return [
    APPROVER_SEAT_YOURS_UNGRANTED,
    // THE ONE OR THE OTHER. A person who cannot grant their own seat is told who
    // can; a person who can is told to.
    seat.callerHoldsThePen ? APPROVER_SEAT_TAKE_YOUR_OWN : APPROVER_SEAT_ROAD,
  ];
}

/**
 * THE COMPLETE SENTENCE.
 *
 * "You are signed into Northbridge Holdings as a viewer. This action needs an
 * author — permissions come from your organisation’s policy, not from this
 * application. If you meant a different estate, sign out and choose that
 * estate’s key when your device offers the picker — each key is labelled with
 * its estate’s name."
 */
export function roleNotGrantedSentence(room: RoomAndStanding): string {
  const parts = [`You are signed into ${room.workspace} as ${spokenStandings(room.held)}.`];
  if (room.required !== null) {
    parts.push(
      `This action needs ${spokenRequirement(room.required)} — permissions come from your ` +
        'organisation’s policy, not from this application.',
    );
  }
  if (room.because) parts.push(room.because);
  // SPEC 110b, ITEM 3: a client hears what their seat reaches, once, from this
  // one home — whichever door refused them.
  if (room.held.includes('client')) parts.push(CLIENT_SEAT_REACH);
  // SPEC 58, COUNT 5: between the guard's own clause and the multi-key cure,
  // because these sentences are about THIS estate and the cure below is about
  // another one — and a person who has just been told their seat is ungranted
  // must not hear "sign out" as the next thing.
  parts.push(...approverSeatSentences(room.approverSeat));
  parts.push(ESTATE_KEY_CURE);
  return parts.join(' ');
}

/**
 * THE THREE FIELDS, STRUCTURED, beside the sentence.
 *
 * So a screen and the concierge's explain road can speak the same truth without
 * either of them parsing prose. `held` and `required` keep the wire words the
 * guards have always sent — the audit trail, the existing suites and the
 * concierge all read them — and `workspace` is the field spec 40 adds.
 */
export function roleNotGrantedDetail(room: RoomAndStanding): Record<string, string> {
  return {
    workspace: room.workspace,
    held: room.held.join(',') || 'none',
    // Absent, never 'none', when the verdict is not about a standing: a detail
    // line reading "Required: none" is a line a person has to interpret, and
    // those guards say what they need in `because` instead.
    ...(room.required === null ? {} : { required: room.required }),
  };
}

/**
 * THE WHOLE REFUSAL, ready to throw. The one call every standing guard makes.
 *
 * `detail` merges the guard's own lines AFTER the three fields, so a guard may
 * add a `cause` and may never quietly overwrite the room.
 */
export function roleNotGrantedRefusal(
  room: RoomAndStanding,
  opts: Omit<Refusal, 'code' | 'message' | 'detail'> & { detail?: Record<string, string> } = {},
): Refusal {
  const { detail, ...rest } = opts;
  return refusal('ROLE_NOT_GRANTED', {
    message: roleNotGrantedSentence(room),
    detail: { ...roleNotGrantedDetail(room), ...(detail ?? {}) },
    ...rest,
  });
}

/** The thrown form of the same, because every one of the nine sites throws. */
export function roleNotGrantedError(
  room: RoomAndStanding,
  opts: Omit<Refusal, 'code' | 'message' | 'detail'> & { detail?: Record<string, string> } = {},
): RefusalError {
  return new RefusalError(roleNotGrantedRefusal(room, opts));
}

/* ══════════════════════════════════════════════════════════════════════════
 * THE ROAD OUT OF A STALE PAGE (spec 40, count 4)
 *
 * The architect's amendment of 27 August 2026, from that night's live walk, and
 * the case that proved it twice: an interview was reopened to `in_progress`
 * while a person's browser still showed an old read-back. Pressing its confirm
 * answered INTERVIEW_NOT_OPEN with "confirm happens at the read-back" — true,
 * and useless. The person was left holding a true sentence and a dead page.
 *
 * "A control pressed in a state that no longer honours it must not merely
 * refuse; it walks the person to where the action lives."
 *
 * It is the same law as counts 1 to 3 above and as the reopen control of spec
 * 33: a refusal that names its cure is one the person acts on alone. So the
 * words live here, once, and three surfaces read them — the refusal's own
 * sentence, the control the refusal offers, and the control a read-back puts in
 * place of a confirm it has learnt the interview will not honour.
 * ══════════════════════════════════════════════════════════════════════════ */

/**
 * THE CONTROL'S WORDS. Said by the refusal's own door and by the read-back that
 * replaced its confirm, so the person meets one name for one road.
 */
export const CONTINUE_THE_INTERVIEW = 'Continue the interview';

/**
 * THE ROAD, IN THE SENTENCE. The last thing heard, because it is the thing to
 * do — the same ordering as the estate-key cure above.
 */
export const CONTINUE_TO_FRESH_READ_BACK =
  'Continue the interview to reach a fresh read-back.';

/**
 * THE REFUSAL A CONFIRM MEETS WHEN THE INTERVIEW HAS RETURNED TO ITS QUESTIONS.
 *
 * Two sentences: what happened, then the road. Neither needs the other to be
 * understood, which is the rule for everything spec 40 adds.
 *
 * IT CARRIES THE TRUE STATE, as this refusal always has, and that is now
 * load-bearing rather than diagnostic: a browser holding a stale read-back
 * learns from `detail.state` where the interview actually stands, and can put
 * that state's own page in front of the person instead of the one it was
 * showing. The refusal is the freshest fact the browser has.
 *
 * NO NEW POWER AND NO STATE CHANGE. The verdict is the verdict; what is added is
 * a door and the words for it.
 */
export function confirmNotAtReadBackRefusal(interviewId: string, state: string): Refusal {
  return refusal('INTERVIEW_NOT_OPEN', {
    message:
      'This interview is no longer at its read-back, so there is nothing on this page left to ' +
      `confirm — it has returned to its questions since this page was read. ${CONTINUE_TO_FRESH_READ_BACK}`,
    // `cause` is the sentence this refusal has always carried in its detail, kept
    // word for word: the audit trail and the estate's own vocabulary read it.
    detail: { state, cause: 'confirm happens at the read-back' },
    road: { kind: 'continue_interview', label: CONTINUE_THE_INTERVIEW, interviewId },
  });
}

/* ══════════════════════════════════════════════════════════════════════════
 * THE STUCK PAGE OFFERS TO FINISH (spec 56, count 4)
 *
 * The AEREDIUM CFO's walk of 29 August 2026. His confirm SUCCEEDED — the
 * authoring act stands under his passkey, at 05:38:33 — and the compile that
 * followed refused. Pressing the read-back's confirm a second time answered
 * INTERVIEW_NOT_OPEN with "confirm happens at the read-back": true of the state
 * machine, and useless to a person whose confirm had already happened. The only
 * door offered was Reopen, which asks him to walk the whole interview again for
 * a charter he has already authored and would rather simply see written.
 *
 * So the estate says where he stands and what remains, and the page beside this
 * refusal offers BOTH doors: finish the write, or reopen and change an answer.
 *
 * THE SECOND DOOR IS NOT A NEW POWER. "Finish the write" is the compile road he
 * has already travelled, pressed again — the authoring act is done and is not
 * repeated, and the write step resumes from its own receipt rather than writing
 * anything twice. The words live here because two surfaces say them: this
 * refusal, and the control the standing page renders.
 * ══════════════════════════════════════════════════════════════════════════ */

/**
 * THE CONTROL'S WORDS. Said by the standing page's button and by the sentence
 * below, so a person meets one name for one road.
 */
export const FINISH_THE_WRITE = 'Finish the write';

/**
 * WHAT REMAINS, AND THE TWO WAYS ON. The last thing heard, because it is the
 * thing to do — the same ordering as every other road in this vocabulary.
 */
export const THE_WRITE_IS_WHAT_REMAINS =
  'Finish the write, or reopen the interview to change an answer and confirm again.';

/* ══════════════════════════════════════════════════════════════════════════
 * THE WRITE THAT WAITS FOR APPROVALS (spec 109)
 *
 * A client company, 24 September 2026, 23:24 to 23:30: eleven presses of
 * "Finish the write", each answered with the platform's own 409 — the creation
 * of the account's approved-destinations list is a governed change on the NEW
 * account, collected on the roster the client's own answers wrote (WA1 at WQ),
 * and the platform holds it as a ceremony until that many of them sign. The
 * estate read the ceremony as a failure and offered a retry that met it again.
 *
 * These are the words the estate says instead. EVERY NUMBER IS THE PLATFORM'S,
 * read off its own record of the ceremony; the names are the estate's, as the
 * roster and the People register hold them. The card, the sign answer and the
 * refusals compose from here, so the wizard, a viewer's Onboarding screen and
 * the suite speak one set of words.
 * ══════════════════════════════════════════════════════════════════════════ */

/** The card's heading, on the wizard's standing page and on a viewer's Onboarding screen. */
export const WRITE_WAITING_FOR_APPROVALS = 'The write is waiting for approvals';

/** The subject every ceremony before Spec AER360-118 collected for: the account's approved-destinations list. */
export const CEREMONY_SUBJECT_LIST = 'The approved-destinations list';
/** The subject where the platform holds the quorum’s write of the company’s ceilings as a ceremony (P-118). */
export const CEREMONY_SUBJECT_CEILINGS = 'The company’s ceilings (C2 and C3)';

/**
 * WHAT FINISH THE WRITE DOES WHILE A CEREMONY WAITS. Said beside the control
 * wherever it stands on the waiting card: it re-presents the list to the
 * platform, which applies it once the count is met, and it puts no signature
 * on the ceremony — the approvers do that, under their own passkeys.
 */
export const FINISH_THE_WRITE_DOES_NOT_SIGN =
  'Finish the write asks the platform again; it does not sign.';

/** The control's words: the person signs as themself, by the name the roster holds for them. */
export function signAsControlLabel(name: string): string {
  return `Sign as ${name}`;
}

/**
 * WHAT THE HAND WHOSE SIGNATURE MET THE COUNT IS TOLD: the write finished on
 * that same press, as them. Said by the card once the sign route answers
 * `written`; the receipt page is the author's, and this sentence is theirs.
 */
export const WRITE_FINISHED_ON_YOUR_SIGNATURE =
  'Your signature completed the count, and the write finished.';

/** The facts one waiting-card sentence is composed from — an `InterviewCeremonyView` without its own sentence. */
export interface InterviewCeremonySentenceFacts {
  /**
   * WHAT THE CEREMONY CREATES OR CHANGES, as the sentence names it (Spec
   * AER360-118): the approved-destinations list, as every ceremony before that
   * spec was, or the company’s ceilings where the platform holds the quorum’s
   * write of C2 and C3 as a ceremony (P-118). Absent, the list.
   */
  subject?: string;
  /** `awaiting` | `approved` | `applied` | `expired` | `closed`, read off the platform's record. */
  state: 'awaiting' | 'approved' | 'applied' | 'expired' | 'closed';
  /** The platform's own status word, verbatim; `not listed` where it lists nothing. */
  platformStatus: string;
  expiresAt: string | null;
  requiredSignatures: number | null;
  signaturesCollected: number | null;
  signedBy: ReadonlyArray<{ name: string }>;
  /** The active signers who have not signed, by name. */
  maySign: readonly string[];
  callerMaySign: boolean;
  callerHasSigned: boolean;
  /** Whether the caller holds author standing — whether Finish the write is theirs to press. */
  callerIsAuthor: boolean;
  /** The interview's author, by the name the estate holds. */
  authorName: string;
}

/** "second", "third", "fourth", "fifth" — the next signature, where one remains. */
function ordinalPerson(n: number): string {
  return ['first', 'second', 'third', 'fourth', 'fifth'][n - 1] ?? `${n}th`;
}

/** Who presses Finish the write, for a reader who holds author standing and for one who does not. */
function finishTheWriteBy(facts: Pick<InterviewCeremonySentenceFacts, 'callerIsAuthor' | 'authorName'>): string {
  return facts.callerIsAuthor
    ? `press ${FINISH_THE_WRITE}`
    : `the author (${facts.authorName}) presses ${FINISH_THE_WRITE}`;
}

/**
 * THE SENTENCE ON THE WAITING CARD, one row per (state, may sign, has signed,
 * author or not). The spec's own shapes:
 *
 *   awaiting, may sign      "The approved-destinations list — 1 of 2 approvals.
 *                            Signed by the first named person. Waiting for the second named person."
 *   awaiting, has signed    "… You have signed. A second person must sign; a
 *                            second press by you counts nothing."
 *   awaiting, not on roster "… Only the first named person and the second named person may sign this."
 *   approved                "All approvals are in; press Finish the write" to an
 *                            author, "…; the author (the first named person) presses Finish the
 *                            write" otherwise.
 *   expired / closed        "This ceremony no longer collects signatures (…).
 *                            Finish the write opens a new one." with the same tail.
 */
export function interviewCeremonySentence(facts: InterviewCeremonySentenceFacts): string {
  const collected = facts.signaturesCollected ?? 0;
  const required = facts.requiredSignatures ?? 0;
  const signed = facts.signedBy.map((s) => s.name);
  const count =
    `${facts.subject ?? CEREMONY_SUBJECT_LIST} — ${collected} of ${required} approvals.` +
    (signed.length > 0 ? ` Signed by ${peopleInWords(signed)}.` : '') +
    (facts.maySign.length > 0 ? ` Waiting for ${peopleInWords(facts.maySign)}.` : '');
  switch (facts.state) {
    case 'awaiting':
      if (facts.callerHasSigned) {
        const remaining = Math.max(required - collected, 0);
        const next =
          remaining === 1
            ? `A ${ordinalPerson(collected + 1)} person must sign`
            : `${remaining} more people must sign`;
        return `${count} You have signed. ${next}; a second press by you counts nothing.`;
      }
      if (facts.callerMaySign) return count;
      return (
        `${count} Only ${facts.maySign.length > 0 ? peopleInWords(facts.maySign) : 'the people the roster names'} may sign this.`
      );
    case 'approved':
      return `All approvals are in; ${finishTheWriteBy(facts)}.`;
    case 'applied':
      return `All approvals are in and the platform applied the list; ${finishTheWriteBy(facts)} to record it.`;
    case 'expired':
    case 'closed': {
      const standing =
        facts.state === 'expired'
          ? `expired${facts.expiresAt ? ` at ${facts.expiresAt}` : ''}; the platform holds it ${facts.platformStatus}`
          : facts.platformStatus;
      return facts.callerIsAuthor
        ? `This ceremony no longer collects signatures (${standing}). ${FINISH_THE_WRITE} opens a new one.`
        : `This ceremony no longer collects signatures (${standing}). The author (${facts.authorName}) presses ` +
            `${FINISH_THE_WRITE}, which opens a new one.`;
    }
  }
}

/**
 * THE REFUSAL A SIGNATURE MEETS ON A CEREMONY THAT NO LONGER COLLECTS (spec 109,
 * item 4): the platform's standing in the parenthesis — its own status word,
 * or the expiry it is past — and the road on.
 */
export function ceremonyClosedSentence(standing: string): string {
  return (
    `This ceremony no longer collects signatures (${standing}); nothing was signed. ` +
    `${FINISH_THE_WRITE} opens a new one.`
  );
}

/**
 * THE SAME LAW AT THE LIST'S CEREMONY (spec 109, item 4): the approved-
 * destinations list is created by the people on the roster the platform
 * collects the ceremony on — WA1's people at WQ's count — and a caller who is
 * not one of them is told so, naming who is. Beside `notOnChangeRosterSentence`
 * so the three rosters are spoken the same way.
 */
export function notOnListRosterSentence(
  names: readonly string[],
  opts: { subject?: 'list' | 'ceilings' } = {},
): string {
  const who = names.length === 0 ? 'nobody the roster currently names' : peopleInWords(names);
  // THE SAME LAW WHERE THE CEREMONY IS THE QUORUM'S WRITE OF THE CEILINGS (Spec
  // AER360-118): the people who sign it are the ones the charter names for a
  // change to the money rules, and the sentence says what is being signed.
  const thing = opts.subject === 'ceilings' ? 'This change to the company’s ceilings is signed by' : 'This list is created by';
  return `${thing} ${who}; you are not among them. Nothing was signed.`;
}

/**
 * THE SIGNATURE COUNTED AND THE WRITE DID NOT FINISH (spec 109, item 2). Said
 * on the sign road where the count was met, the write ran as the presser and a
 * later step refused: what stands (the signature), what did not (the write, in
 * the record's own words), and whose press carries on.
 */
export function signedAndWriteUnfinishedSentence(cause: string, authorName: string): string {
  return (
    `Your signature counted and the write did not finish: ${cause}; ` +
    `the author (${authorName}) presses ${FINISH_THE_WRITE}.`
  );
}

/**
 * THE REFUSAL A CONFIRM MEETS WHEN THE INTERVIEW IS ALREADY CONFIRMED.
 *
 * Two sentences: where the person stands, then what remains. Neither needs the
 * other to be understood, which is the rule for everything this vocabulary adds.
 *
 * IT CARRIES THE TRUE STATE, and that is load-bearing rather than diagnostic: a
 * browser holding a stale read-back learns from `detail.state` where the
 * interview actually stands and renders that state's own page — with both doors
 * on it — immediately, rather than after something else happens to reload.
 *
 * THE `cause` EXPLAINS THIS REFUSAL and is not the record's testimony about a
 * write. Nothing may copy it onto a page as the row's own words; see spec 56,
 * count 3, which is the defect that made the rule explicit.
 */
export function confirmAlreadyConfirmedRefusal(state: string): Refusal {
  return refusal('INTERVIEW_NOT_OPEN', {
    message:
      'This interview is already confirmed under your passkey, so there is nothing on this page ' +
      `left to confirm — what remains is writing its charter to the platform. ${THE_WRITE_IS_WHAT_REMAINS}`,
    detail: { state, cause: 'this interview is already confirmed; writing its charter is what remains' },
  });
}

/* ══════════════════════════════════════════════════════════════════════════
 * THE RUNG THAT CANNOT BE MISSED, AND THE LOOP THAT MUST SPEAK (spec 47)
 *
 * The founder's ruling of 28 August 2026, on a client company's founder's second
 * blocked evening. His reopened wallet interview held every answer and stood
 * `in_progress` for two days: the advance to the read-back fired in exactly one
 * moment — inside the answer handler, when the page's question came back null —
 * and on the reopened road that moment was missed once and could never come
 * again. The interview page and the read-back page then handed him to each
 * other, silently, every second, across every browser he owned.
 *
 * Two sentences live here, for the two things the estate had no words for:
 *
 *   THE RECONCILIATION PAGE. A contradiction found on the way to the read-back
 *   used to be a refusal and nothing else; a person who navigated away from it
 *   was left with an interview that looked complete and advanced nowhere. Now
 *   the PAGE ITSELF is served with the sentence on it, and this is what that
 *   page says about why it and not the read-back.
 *
 *   THE LOOP BREAKER'S SENTENCE, in `REFUSAL_MESSAGES` above, said by the
 *   browser when the wizard's own routing catches itself bouncing a person
 *   between two pages that disagree. A loop breaker is not a cure — the derived
 *   state and the reconciliation page are the cure — it is the guarantee that
 *   the NEXT missed rung costs one sentence instead of two days.
 * ══════════════════════════════════════════════════════════════════════════ */

/**
 * WHY THIS PAGE AND NOT THE READ-BACK. Said before the contradiction's own
 * sentence, because a person arriving here — by resuming, by reopening, by
 * following any road — expected the read-back and needs to know first that the
 * interview has not lost their place.
 *
 * IT PROMISES NOTHING ABOUT WHICH ANSWER TO CHANGE. The contradiction's own
 * sentence offers both ways out ("Name more people first, or choose 1"), and a
 * preface claiming this is the only page that can settle it would contradict the
 * sentence it introduces.
 */
export const RECONCILE_ON_THIS_PAGE =
  'Two of the answers on record cannot both stand, so the interview waits here rather than at ' +
  'its read-back: this is the page whose answer can settle them. Nothing has been recorded as ' +
  'policy, and every answer you gave is safe.';

/**
 * THE RECONCILIATION PAGE'S REFUSAL (spec 47, count 2) — the same verdict the
 * answer handler and the read-back's door raise, said to somebody who is
 * STANDING ON the page that can answer it rather than to somebody who has just
 * pressed Next.
 *
 * THE SAME CODE, deliberately. One verdict has one name in this vocabulary:
 * `ANSWER_INVALID` is what a quorum beside a roster that cannot meet it has
 * always been refused with, at the page, at the read-back and at the compiler.
 * A second code for the same fact would be a second thing to keep in agreement.
 *
 * NO `walkBackTo`, for the reason `assertAnswerFitsCrossChecks` gives: the
 * person is already on the page, and a walk-back from here would take them off
 * a page they have not finished.
 *
 * NO `cause` IN THE DETAIL, and this is the one place in the vocabulary that
 * omits it. Everywhere else the sentence travels in `detail.cause` because the
 * message is the code's general one; here the sentence IS in the message, and a
 * detail repeating it would read the same words twice into one announcement.
 * The numbers stay, because numbers are what a person copies down.
 */
export function reconcileOnThisPageRefusal(spoken: {
  /** The contradiction's own sentence — both numbers and both ways out. */
  readonly sentence: string;
  /** The question this page asks: the quorum's, the one that may never exceed. */
  readonly questionId: string;
  readonly quorum: number;
  /** The question the people were named in. */
  readonly namedIn: string;
  readonly named: number;
}): Refusal {
  return refusal('ANSWER_INVALID', {
    message: `${RECONCILE_ON_THIS_PAGE} ${spoken.sentence}`,
    detail: {
      questionId: spoken.questionId,
      quorum: String(spoken.quorum),
      namedIn: spoken.namedIn,
      named: String(spoken.named),
    },
  });
}

/**
 * THE LOOP BREAKER'S SENTENCE, named for the two surfaces that read it: the
 * refusal the browser composes, and the suites that hold this behaviour to the
 * estate's own words rather than to a string retyped in a test file.
 *
 * It is `REFUSAL_MESSAGES`' own entry and not a second copy of it — the words
 * are declared once, in the table where every other refusal's words are.
 */
export const WIZARD_PAGES_DISAGREE_SENTENCE = REFUSAL_MESSAGES.WIZARD_PAGES_DISAGREE;

/**
 * THE REFUSAL THE WIZARD SPEAKS INSTEAD OF BOUNCING (spec 47, count 3).
 *
 * Composed in the browser, by the only party that can know it: no single request
 * is wrong when two pages disagree, so no server route can see the cycle. The
 * words are the estate's all the same, out of the table above — the house law is
 * that a screen renders refusals and never composes its own prose, and a
 * browser-composed refusal is no exception to it.
 *
 * THE INTERVIEW ID IN THE STRUCTURED DETAIL. It is what makes "write to AEREDIUM
 * with these words" a report somebody can act on, and it is in the detail rather
 * than in the sentence because a uuid read aloud mid-sentence is noise.
 */
export function wizardPagesDisagreeRefusal(interviewId: string): Refusal {
  return refusal('WIZARD_PAGES_DISAGREE', { detail: { interview: interviewId } });
}

/* ══════════════════════════════════════════════════════════════════════════
 * A WRITTEN CHARTER SAYS SO (spec 43, count 3)
 *
 * a named person, after his own charter was written: "If I go to onboarding, it lets
 * me start the process from scratch, not informing me that it was done already."
 *
 * The screen was not lying in any sentence it said. It was lying by omission: it
 * offered "Begin the Policy Interview" to an estate whose Policy Interview was
 * written and in force, and a person acting on that invitation could not know
 * whether they were about to add a charter, replace one, or lose one.
 *
 * THE POWERS DO NOT CHANGE. Running a new interview is exactly as possible as it
 * was — the road out of a standing charter is a new interview, and this spec's
 * non-goal says so in as many words. What changes is that the estate now states
 * where it stands, and the control says what pressing it will do.
 *
 * THE WORDS LIVE HERE, beside the interview's other one-source vocabulary, for
 * the reason that vocabulary lives here at all: two surfaces say them. The
 * Onboarding screen says them where the invitation used to be, and the
 * concierge's explain road speaks the amendment law when somebody asks what a
 * charter is — see `explain.ts`, which reads the sentence rather than restating
 * it. A client told two different things about how a charter is amended has been
 * told one wrong thing.
 *
 * COMPLETE BY EAR. Two sentences, each whole on its own: where the charter
 * stands, then how it is changed. The date is the last thing in the first
 * sentence, so a listener hears the fact before the timestamp.
 * ══════════════════════════════════════════════════════════════════════════ */

/**
 * HOW A CHARTER IS CHANGED. Said on the Onboarding screen beneath a standing
 * charter, and by the concierge to anyone who asks what a charter is.
 *
 * "It is never repeated" is the half that answers a named person: a second interview is
 * not a second charter beside the first, and it does not take effect by being
 * started. It replaces the standing answers WHEN IT IS CONFIRMED, which is the
 * same authoring act the first one needed.
 */
export const CHARTER_AMENDED_BY_INTERVIEW =
  'A charter is amended by running a new interview — it is never repeated; a new interview ' +
  'replaces the standing answers when it is confirmed.';

/**
 * THE CONTROL'S WORDS where the fresh-start invitation used to be. It says what
 * pressing it does, so a person who has a charter already is never invited to
 * "begin" something they have finished.
 *
 * REWORDED BY SPEC AER360-116 (a named person, 9 October 2026, with the Customer Support
 * hat). It read "Amend the charter with a new interview" — our words, not the
 * founder's: "a new interview" promised him the whole interview again, and on 8
 * October 2026 that is exactly what it gave him. The road is the same road (a
 * new interview), and it now begins holding every answer the charter already
 * gave, so the control says what a founder does with it — and the note beneath
 * it says the rest.
 */
export const AMEND_THE_CHARTER_CONTROL = 'Change the charter';

/** Said beneath that control: what the founder will find when they press it. */
export const CHANGE_THE_CHARTER_NOTE = 'Your answers are carried over; change only what you want to.';

/**
 * WHERE THE CHARTER STANDS, AND HOW IT IS CHANGED — the whole sentence the
 * written state says.
 *
 * `date` is taken already in words rather than as a timestamp: the browser says
 * a date in the reader's own zone and the server says one in the deployment's,
 * and neither wants an ISO string read aloud. This module owns the SENTENCE; the
 * caller owns the calendar.
 */
export function charterInForceSentence(date: string): string {
  return `Your charter is written and in force since ${date}. ${CHARTER_AMENDED_BY_INTERVIEW}`;
}

/* ══════════════════════════════════════════════════════════════════════════
 * AMEND ASKS ONLY WHAT IS NEW (Spec AER360-116)
 *
 * A named person, 9 October 2026: "The two questions that you've added should be the only
 * questions that he has to answer, and you add them to whatever he had already
 * done." A written charter's answers are carried into the interview that amends
 * it — the same question, the same kind, the same options — and the founder
 * answers only the rest. These are the words every surface says about it, each
 * once: the notice on the home page and in the Onboarding room (and Claude's
 * `whats_next`, so the screen and Claude say one sentence), the progress line of
 * an amending interview, and the read-back's two groups.
 *
 * THE DATE IS TAKEN ALREADY IN WORDS, as `charterInForceSentence` takes it: the
 * browser says a date in the reader's own zone, the same way it says the date
 * the charter has been in force since, so the screen names one charter by one
 * date. This module owns the sentences; the caller owns the calendar.
 *
 * COUNTED OUT LOUD, never "question(s)": one question, two questions.
 * ══════════════════════════════════════════════════════════════════════════ */

/** "1 new question" / "2 new questions". */
function newQuestionsCounted(count: number): string {
  return `${count} new ${count === 1 ? 'question' : 'questions'}`;
}

/**
 * THE NOTICE: a written charter that the current catalog asks compulsory
 * questions of which it never answered. Said on the home page and in the
 * Onboarding room, and by Claude's `whats_next`, in the founder's words.
 */
export function charterNewQuestionsSentence(count: number): string {
  return `Your charter has ${newQuestionsCounted(count)} to answer before payments can be made.`;
}

/** The notice's one control: it begins the amending interview and lands on the first of them. */
export function answerTheNewQuestionsControl(count: number): string {
  return `Answer the ${newQuestionsCounted(count)}`;
}

/**
 * THE PROGRESS LINE OF AN AMENDING INTERVIEW, in words, in place of the page's
 * position: a founder asked two questions is not helped by "question 14 of 34".
 */
export function amendingProgressSentence(date: string, toAnswer: number, carried: number): string {
  const asked = `${toAnswer} ${toAnswer === 1 ? 'question' : 'questions'} to answer`;
  const kept = `${carried} ${carried === 1 ? 'answer' : 'answers'} carried over`;
  return `Amending your charter of ${date}: ${asked}; ${kept}.`;
}

/** Said after the spoken sentence of every read-back line rendered from a carried answer. */
export function carriedFromCharterSaid(date: string): string {
  return `(carried from your charter of ${date})`;
}

/** The read-back of an amendment: the answers given now come first, under this heading. */
export const ANSWERED_NOW_HEADING = 'What you answered now';

/** And the carried lines after them, folded by default, under this one. */
export function carriedGroupHeading(date: string): string {
  return `Carried from your charter of ${date}, unchanged`;
}

/**
 * WHO WILL BE ASKED TO APPROVE THE AMENDMENT, said on the page before the
 * confirm where the standing charter's change quorum (C12) means another person
 * must agree: named, so the founder knows before the passkey, and not after.
 */
export function approversWillBeAskedSentence(names: readonly string[]): string {
  const said =
    names.length <= 1
      ? (names[0] ?? '')
      : `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
  return `${said} will be asked to approve this change.`;
}

/* ══════════════════════════════════════════════════════════════════════════
 * A CHARTER CHANGE WAITS FOR ITS QUORUM (Spec AER360-118)
 *
 * A client company, 9 October 2026. The charter answers C12 with a change
 * quorum of two and names the first named person and the second named person; the first named person amended it, the
 * read-back told him "The second named person will be asked to approve this change", and
 * the write took one. Nothing was ever put before the second named person. The first named person, 20:12: "The second named person
 * did not see any approval request in the Approver inbox on his system, and
 * there was no notification for him."
 *
 * These are the words every surface says about a change that waits — the home
 * page, the Approver inbox's card, the refusals, the email — each said once,
 * here, so the proposer, the approver and the suite read one set of words. The
 * NAMES are the charter's own (A8, or C11 on a charter compiled before the
 * census); the COUNT is C12's; the DATE is taken already in words, as every
 * date this vocabulary says is, so the server says it in the reader's own zone.
 * ══════════════════════════════════════════════════════════════════════════ */

/** "the second named person" / "the second named person and the third named person" / "A, B and C" — the way a person says a list. */
function namesSaid(names: readonly string[]): string {
  return names.length <= 1 ? (names[0] ?? '') : `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

/** "the second named person’s approval" / "the second named person and the third named person’s approval" — whose approval the change waits for. */
function approvalOf(names: readonly string[]): string {
  return names.length === 0 ? 'the approval of the people your charter names' : `${namesSaid(names)}’s approval`;
}

/** The inbox section's heading, above *Payments waiting approval*. */
export const CHARTER_CHANGES_WAITING_HEADING = 'Charter changes waiting approval';

/** The card's one control where the reader may sign. */
export const APPROVE_CHANGE_CONTROL = 'Approve this change with passkey';

/** The proposer's control on the home page and in the Onboarding room, under passkey. */
export const WITHDRAW_CHANGE_CONTROL = 'Withdraw this change';

/** The first line of the card: "Charter change, confirmed by the first named person on 9 Oct 2026 at 6:55 pm". */
export function charterChangeCardTitle(confirmedBy: string, when: string): string {
  return `Charter change, confirmed by ${confirmedBy} on ${when}`;
}

/**
 * THE COUNT, in the grammar of the pending-approval sentence (spec 89):
 * "0 of 2 approvals recorded for this change. One more is needed, from the second named
 * person." The confirmer's own agreement is the confirm itself and is never a
 * recorded approval, which is why "0 of 2" and "one more" stand together.
 */
export function changeApprovalsSentence(args: {
  required: number;
  recorded: number;
  needed: number;
  mayStillApprove: readonly string[];
}): string {
  const recorded = `${args.recorded} of ${args.required} ${args.required === 1 ? 'approval' : 'approvals'} recorded for this change.`;
  if (args.needed <= 0) return `${recorded} The count is met.`;
  const needed = `${spelledCount(args.needed)} more ${args.needed === 1 ? 'is' : 'are'} needed`;
  if (args.mayStillApprove.length === 0) {
    return `${recorded} ${needed}, but nobody your charter names is left to give it: as the charter stands, the count can never be met.`;
  }
  return `${recorded} ${needed}, from ${orSaid(args.mayStillApprove)}.`;
}

/** "One", "Two" … as the pending-approval sentence spells a small count. */
function spelledCount(n: number): string {
  return ['No', 'One', 'Two', 'Three', 'Four', 'Five'][n] ?? String(n);
}

/** "the second named person or the third named person" — the people any one of whom may give the next approval. */
function orSaid(names: readonly string[]): string {
  return names.length <= 1 ? (names[0] ?? '') : `${names.slice(0, -1).join(', ')} or ${names[names.length - 1]}`;
}

/** The refusal where the reader is not one of the people the charter names: "This change is approved by the first named person and the second named person; you are not among them." */
export function changeApprovedBySentence(names: readonly string[]): string {
  const who = names.length === 0 ? 'the people your charter names' : namesSaid(names);
  return `This change is approved by ${who}; you are not among them.`;
}

/** The card for the person who confirmed the change: their confirmation is their agreement, and it counts once. */
export function confirmerAgreedSentence(waitingOn: readonly string[]): string {
  return (
    'You confirmed this change under your passkey, and that confirmation is your agreement; it counts once. ' +
    `It is waiting for ${approvalOf(waitingOn)}.`
  );
}

/** The card for an approver who has already pressed. */
export const CHANGE_ALREADY_APPROVED_BY_YOU = 'You have already approved this change.';

/**
 * ONE CHANGE IN FLIGHT: "A charter change confirmed by the first named person on 9 Oct
 * 2026 is waiting for the second named person’s approval. It must be approved or withdrawn
 * before another is begun."
 */
export function charterChangeWaitingSentence(args: {
  confirmedBy: string;
  date: string;
  waitingOn: readonly string[];
}): string {
  return (
    `A charter change confirmed by ${args.confirmedBy} on ${args.date} is waiting for ${approvalOf(args.waitingOn)}. ` +
    'It must be approved or withdrawn before another is begun.'
  );
}

/** THE COUNT THE ROSTER CAN NEVER REACH, refused at the confirm: "Your charter asks two people to agree to a change and names only the first named person; the charter’s people (A8) must be amended first." */
export function charterChangeQuorumUnreachableSentence(args: { required: number; named: readonly string[] }): string {
  const people = `${spelledCount(args.required).toLowerCase()} ${args.required === 1 ? 'person' : 'people'}`;
  const named = args.named.length === 0 ? 'nobody' : `only ${namesSaid(args.named)}`;
  return `Your charter asks ${people} to agree to a change and names ${named}; the charter’s people (A8) must be amended first.`;
}

/** The proposer's home page: "Your charter change is waiting for the second named person’s approval." */
export function yourChangeWaitsSentence(waitingOn: readonly string[]): string {
  return `Your charter change is waiting for ${approvalOf(waitingOn)}.`;
}

/** An approver's home page, where they may sign. */
export const CHARTER_CHANGE_WAITING_FOR_YOU = 'A charter change is waiting for your approval.';

/** The door the approver's notice offers, into the Approver inbox. */
export const OPEN_THE_APPROVER_INBOX = 'Open the Approver inbox';

/** After Spec AER360-117's sentence on a payment the standing limit refused while a change that raises it waits. */
export function changeRaisingThisWaitsSentence(waitingOn: readonly string[]): string {
  return `A charter change raising this is waiting for ${approvalOf(waitingOn)}.`;
}

/**
 * THE APPROVAL COUNTED AND THE WRITE DID NOT FINISH, as Spec 109 says it of a
 * signature: what stands (the approval), what did not (the write, in the
 * record's own words), and whose press carries on.
 */
export function approvedAndWriteUnfinishedSentence(cause: string, authorName: string): string {
  return `Your approval counted and the write did not finish: ${cause}; the author (${authorName}) presses ${FINISH_THE_WRITE}.`;
}

/** The same fact for a reader who did not press: the author's road, or the author's own. */
export function changeApprovedWriteUnfinishedSentence(cause: string, authorName: string, callerIsAuthor: boolean): string {
  return callerIsAuthor
    ? `All approvals are in and the write did not finish: ${cause}; press ${FINISH_THE_WRITE}.`
    : `All approvals are in and the write did not finish: ${cause}; the author (${authorName}) presses ${FINISH_THE_WRITE}.`;
}

/** The card's line for a person the charter names whom the estate could not email. */
export function notEmailedSaid(name: string): string {
  return `${name} could not be emailed: no address enrolled.`;
}

/** The email's subject, for a charter change and for a payment run. */
export const APPROVAL_WAITING_SUBJECT = Object.freeze({
  charter_change: 'AER 360: a charter change is waiting for your approval',
  payment_run: 'AER 360: a payment run is waiting for your approval',
});

/** The email's one sentence of what to do. */
export const APPROVAL_WAITING_WHAT_TO_DO = Object.freeze({
  charter_change: `Open AER 360, go to the Approver inbox, and press ${APPROVE_CHANGE_CONTROL}.`,
  payment_run: 'Open AER 360, go to the Approver inbox, and press Approve with passkey.',
});

/** What the hand whose approval met the count is told: the change was written on that same press. */
export const CHANGE_WRITTEN_ON_YOUR_APPROVAL = 'Your approval completed the count, and the charter change is written.';

/** The Onboarding room's card heading while a change waits. */
export const CHANGE_WAITING_FOR_APPROVAL_HEADING = 'Your charter change is waiting for approval';

/** What is true of the standing charter until the change is written — said beside every wait. */
export const STANDING_CHARTER_UNTIL_WRITTEN =
  'Until it is approved and written, your charter in force is the one before; nothing in it has changed.';

/* ══════════════════════════════════════════════════════════════════════════
 * THE WHITELIST DECIDES THE WAIT (spec 69, count 1)
 *
 * The founder's decision three, in his words: "If it's a whitelisted payment, it
 * should not wait. If it's a new payment that is not whitelisted, it should
 * wait." And the charter's own third answer, the strict one, which is not a wait
 * at all: an estate that answered "only the list" refuses everything off it.
 *
 * THE SENTENCE A CLIENT HEARS IS ABOUT THEIR OWN CHARTER, not about this
 * application's opinion of unlisted addresses. `ADDRESS_NOT_WHITELISTED`'s
 * standing sentence offers a one-off as the way through — "Add it to the list,
 * or mark this payment as a one-off" — and under the strict mode that sentence
 * is FALSE: a one-off is refused there too. Told it, a person marks the payment
 * as a one-off, is refused again, and has learnt nothing about why.
 *
 * WHICH ANSWER SAID SO travels in `detail` and in the provenance, never in the
 * sentence: a question id read aloud mid-sentence is noise, and the estate's
 * refusals name their source for the reader who goes looking, not for the
 * listener who has to act.
 * ══════════════════════════════════════════════════════════════════════════ */

/**
 * A destination refused because the estate's charter pays only its approved list.
 *
 * `charterQuestionId` is the page of the interview that answered the destination
 * question — null where the mode came from a law rather than an answer (the
 * agents account, whose off-list denial is not a choice, and the payroll
 * dialect, which pays its own roster and nobody else).
 */
export function offCharterListRefusal(args: {
  chain: string;
  address: string;
  charterQuestionId: string | null;
  rowIndex?: number;
}): Refusal {
  return refusal('ADDRESS_NOT_WHITELISTED', {
    message:
      'Your charter says this estate pays only the addresses on its approved list, so this ' +
      'payment cannot be made and marking it a one-off will not help. Put this address on the ' +
      'list and have it approved, then pay it.',
    detail: {
      chain: args.chain,
      address: args.address,
      whitelistMode: 'allow_only',
      ...(args.charterQuestionId ? { charterQuestionId: args.charterQuestionId } : {}),
    },
    provenance: {
      source: 'charter',
      ...(args.charterQuestionId ? { reference: args.charterQuestionId } : {}),
    },
    ...(args.rowIndex === undefined ? {} : { rowIndex: args.rowIndex }),
  });
}

/* ══════════════════════════════════════════════════════════════════════════
 * THE APPROVED LIST IS LOOKED UP AT EACH PAYMENT, AND NEVER TAKEN FROM MEMORY
 * (Spec AER360-LOOKUP-1)
 *
 * The owner, 13 November 2026: "The agent is not allowed to keep any wallet in
 * memory. It needs to look up the whitelists every time because whitelists are
 * the prerogative of the clients. It can change them. A wallet that was real
 * yesterday may no longer be authorized today." And: "It needs to be a lookup
 * every time. It needs to be mechanical, no memory."
 *
 * So the standing a destination is judged by is asked of the access platform
 * at the judgment itself: at a run's review, at its creation, at each payment
 * before anything is built or signed for it, and at the release of a held
 * payment. The sentences below are what a person reads where that asking did
 * not come back with a standing the estate can read. THE PAYMENT IS THEN NOT
 * JUDGED. No sentence here says an address is off the list, because nobody
 * read that; each says what was asked, why no answer could be read, what was
 * not done, and what to do.
 *
 * THIS IS NOT THE LAST GUARD, and no sentence says it is: between this
 * judgment and a signature the list can still change, and the access
 * platform's own engine judges the signature.
 * ══════════════════════════════════════════════════════════════════════════ */

/** Why the asking came back with no standing: the four of the house's law for a catch. */
export const APPROVED_LIST_NOT_READ_CAUSES = ['refused', 'unreachable', 'question_wrong', 'unreadable'] as const;
export type ApprovedListNotReadCause = (typeof APPROVED_LIST_NOT_READ_CAUSES)[number];

/** The four doors of the estate that ask: a run's review, its creation, a payment before it is signed, a held payment's release. */
export const APPROVED_LIST_DOORS = ['review', 'creation', 'payment', 'release'] as const;
export type ApprovedListDoor = (typeof APPROVED_LIST_DOORS)[number];

/** The code each cause is refused under. */
export const APPROVED_LIST_NOT_READ_CODE = Object.freeze({
  refused: 'APPROVED_LIST_READ_REFUSED',
  unreachable: 'APPROVED_LIST_UNREACHABLE',
  question_wrong: 'APPROVED_LIST_QUESTION_WRONG',
  unreadable: 'APPROVED_LIST_ANSWER_UNREADABLE',
} as const satisfies Record<ApprovedListNotReadCause, RefusalCode>);

const APPROVED_LIST_NOT_READ_LEAD: Readonly<Record<ApprovedListNotReadCause, string>> = Object.freeze({
  refused: 'The access platform refused to let this estate read your approved list',
  unreachable: 'The access platform could not be reached, or did not answer in time, when this estate asked for your approved list',
  question_wrong: 'The access platform found the question this estate asked about your approved list to be wrong',
  unreadable: 'The access platform answered this estate’s question about your approved list with an error, or in words this estate cannot read',
});

/** What becomes of the run or the payment at each door, and the thing to do there. */
const APPROVED_LIST_NOT_READ_AT: Readonly<Record<ApprovedListDoor, string>> = Object.freeze({
  review: 'So this run was not judged, and nothing was created. Review it again in a few minutes.',
  creation: 'So this run was not judged, and it was not created. Submit it again in a few minutes.',
  payment:
    'So this payment was not judged: nothing of it was built or signed, and it stays queued. Press Retry on the run to attempt it again.',
  release:
    'So this held payment was not judged and was not released: nothing was completed, and it stays held. Press Approve again in a few minutes.',
});

/**
 * THE SENTENCE, COMPOSED: the cause, what could not be told and of which
 * address, the platform's own words where it gave any, and what becomes of
 * the run or the payment at the door that asked.
 */
export function approvedListNotReadSentence(args: {
  cause: ApprovedListNotReadCause;
  door: ApprovedListDoor;
  /** The destination, where one address is spoken of; absent, the sentence says "this address". */
  chain?: string;
  address?: string;
  /** The platform's own sentence, where it answered with one. */
  platformSaid?: string | null;
}): string {
  const which = args.address && args.chain ? `${args.address} on ${args.chain}` : 'this address';
  const said = platformSaidSentence(args.platformSaid);
  const ours =
    args.cause === 'question_wrong' ? ' The fault is in this estate’s question, not in anything you entered; if these words come back, send them to us.' : '';
  return `${APPROVED_LIST_NOT_READ_LEAD[args.cause]}, so whether ${which} stands on it could not be told.${said ? ` ${said}` : ''} ${APPROVED_LIST_NOT_READ_AT[args.door]}${ours}`;
}

/** The refusal itself: the cause's own code, the composed sentence, and the platform's status, words and road in the detail. */
export function approvedListNotReadRefusal(args: {
  cause: ApprovedListNotReadCause;
  door: ApprovedListDoor;
  chain?: string;
  address?: string;
  platformSaid?: string | null;
  detail?: Record<string, string>;
  /** The platform's entry, list or road the refusal is about, where there is one. */
  reference?: string;
  rowIndex?: number;
}): Refusal {
  return refusal(APPROVED_LIST_NOT_READ_CODE[args.cause], {
    message: approvedListNotReadSentence(args),
    detail: {
      outcome: args.cause,
      door: args.door,
      ...(args.chain ? { chain: args.chain } : {}),
      ...(args.address ? { address: args.address } : {}),
      ...(args.platformSaid ? { platformSaid: args.platformSaid } : {}),
      ...(args.detail ?? {}),
    },
    provenance: { source: 'aap_whitelist', ...(args.reference ? { reference: args.reference } : {}) },
    ...(args.rowIndex === undefined ? {} : { rowIndex: args.rowIndex }),
  });
}

/**
 * WHY THE CHARTER, AS IT STANDS NOW, DOES NOT ALLOW A DESTINATION IT ALLOWED
 * WHEN THE RUN WAS ENTERED: the three refusing answers of the one reading of
 * the destination rule (`destinationOutcome`, in the server's
 * `destinationlaw.ts`), by the names that reading gives them.
 */
export const DESTINATION_NO_LONGER_ALLOWED_CAUSES = ['off_list', 'promotion_pending', 'not_declared'] as const;
export type DestinationNoLongerAllowedCause = (typeof DESTINATION_NO_LONGER_ALLOWED_CAUSES)[number];

/** The two doors a payment is judged at after its run was entered: before anything is signed for it, and at the release of a held payment. */
export type PaymentJudgmentDoor = Extract<ApprovedListDoor, 'payment' | 'release'>;

/** What was not done at each of the two doors, and what stays as it was. */
const NOT_SIGNED_AT: Readonly<Record<PaymentJudgmentDoor, string>> = Object.freeze({
  payment: 'So this payment was not signed: nothing of it was built, nothing was asked of the signing service, and nothing left.',
  release: 'So this held payment was not released: nothing was completed, nothing left, and it stays held.',
});

/**
 * THE SENTENCE OF A PAYMENT THE CHARTER NO LONGER ALLOWS: what stood when the
 * run was entered, what stands now, what was not done, and what to do. What
 * stood then is said as what the estate knows of it: the run was entered, so
 * its destination was allowed. What stands now is what was read at this
 * moment.
 */
export function destinationNoLongerAllowedSentence(args: {
  cause: DestinationNoLongerAllowedCause;
  door: PaymentJudgmentDoor;
  chain: string;
  address: string;
  /** The payment was entered as a declared one-off, to an address chosen from no list. */
  isOneOff: boolean;
}): string {
  const entered = `When this run was entered, your charter allowed this payment to ${args.address} on ${args.chain}.`;
  const now =
    args.cause === 'promotion_pending'
      ? 'Now that address has been proposed for your approved list and is not approved onto it, and it is not paid until it is.'
      : args.cause === 'not_declared'
        ? 'Now that address is not on your approved list, and this payment was not entered as a one-off.'
        : args.isOneOff
          ? 'Now your charter pays only the addresses on its approved list, and this payment was entered as a one-off to an address that is not on it; a one-off is not paid under that rule.'
          : 'Now that address is not on your approved list, and your charter pays only the addresses on its list.';
  const listIt = args.isOneOff ? 'Put the address on your approved list and have it approved' : 'Have the address approved again on the Payees page';
  const todo =
    args.door === 'payment'
      ? `${listIt}, then make this payment in a new run; or leave it unpaid.`
      : `${listIt}, then press Approve again; or reject the held payment and leave it unpaid.`;
  return `${entered} ${now} ${NOT_SIGNED_AT[args.door]} ${todo}`;
}

/** The refusal itself, with what was read at the judgment in the detail. */
export function destinationNoLongerAllowedRefusal(args: {
  cause: DestinationNoLongerAllowedCause;
  door: PaymentJudgmentDoor;
  chain: string;
  address: string;
  isOneOff: boolean;
  /** The charter's destination rule as it stands now, in the compiler's own word; absent where no rule was authored. */
  whitelistMode?: string | null;
  /** The list's word for the address as it was looked up, in the mirror's reading; absent for a one-off, which is on no list. */
  listStatus?: string | null;
  /** The page of the interview that answered the destination question, where one did. */
  charterQuestionId?: string | null;
}): Refusal {
  return refusal('PAYMENT_DESTINATION_NO_LONGER_ALLOWED', {
    message: destinationNoLongerAllowedSentence(args),
    detail: {
      cause: args.cause,
      door: args.door,
      chain: args.chain,
      address: args.address,
      enteredAs: args.isOneOff ? 'a declared one-off' : 'a payee’s address',
      whitelistMode: args.whitelistMode ?? 'no rule authored',
      ...(args.listStatus ? { listStatus: args.listStatus } : {}),
      ...(args.charterQuestionId ? { charterQuestionId: args.charterQuestionId } : {}),
    },
    provenance: { source: 'charter', ...(args.charterQuestionId ? { reference: args.charterQuestionId } : {}) },
  });
}

/**
 * THE SENTENCE OF A PAYMENT THAT WAITS AND WAS NEVER APPROVED BY ANOTHER.
 * Under "pause the first payment to somewhere new" a destination that is new
 * and off the list waits for one approval from somebody who is not the run's
 * author. A run entered while the address stood approved was never made to
 * wait; where it carries no such approval, the payment is not signed.
 */
export function destinationWaitsUnapprovedSentence(args: { door: PaymentJudgmentDoor; chain: string; address: string }): string {
  const todo =
    args.door === 'payment'
      ? 'Make this payment in a new run, which will wait for its approval, or have the address approved onto your list first; or leave it unpaid.'
      : 'Reject the held payment and make it in a new run, which will wait for its approval, or have the address approved onto your list and press Approve again.';
  return (
    `When this run was entered, your charter allowed this payment to ${args.address} on ${args.chain}. ` +
    'Now that address is somewhere new that is not on your approved list, and your charter pauses the first payment to somewhere new until somebody other than the person who entered the run has approved it. ' +
    `This run carries no such approval. ${NOT_SIGNED_AT[args.door]} ${todo}`
  );
}

/** The refusal itself. */
export function destinationWaitsUnapprovedRefusal(args: {
  door: PaymentJudgmentDoor;
  chain: string;
  address: string;
  isOneOff: boolean;
  listStatus?: string | null;
  charterQuestionId?: string | null;
}): Refusal {
  return refusal('PAYMENT_DESTINATION_WAITS_UNAPPROVED', {
    message: destinationWaitsUnapprovedSentence(args),
    detail: {
      cause: 'waits',
      door: args.door,
      chain: args.chain,
      address: args.address,
      enteredAs: args.isOneOff ? 'a declared one-off' : 'a payee’s address',
      whitelistMode: 'hold_non_listed',
      ...(args.listStatus ? { listStatus: args.listStatus } : {}),
      ...(args.charterQuestionId ? { charterQuestionId: args.charterQuestionId } : {}),
    },
    provenance: { source: 'charter', ...(args.charterQuestionId ? { reference: args.charterQuestionId } : {}) },
  });
}

/* ══════════════════════════════════════════════════════════════════════════
 * A PAYEE MUST BE A WALLET (spec 92; the founder's ruling of 20 September 2026)
 *
 * "Unless the questionnaire stipulates otherwise, it is accepted." Question C19
 * of the Policy Interview is the stipulation, and this is the sentence the
 * payee door says when a charter that answered No meets the contract of a
 * trading venue the estate knows. It is the spec's sentence verbatim, with the
 * venue's published name and the chain filled in and the question named in the
 * parenthesis the spec wrote — so a person reading it knows both what the
 * address is and where their own answer lives.
 * ══════════════════════════════════════════════════════════════════════════ */

/** The door's sentence, exactly as spec 92 writes it. */
export function payeeIsVenueContractSentence(args: {
  /** The venue's published name — "Uniswap v3" — never its bare id. */
  venueName: string;
  chain: string;
  /** The catalog question that answered No: C19. */
  questionId: string;
}): string {
  return (
    `This address is the contract of ${args.venueName} on ${args.chain}. Your charter says a ` +
    `payee must be a wallet held by a person or a company (question ${args.questionId}). ` +
    'Nothing was saved.'
  );
}

/** The refusal itself: the sentence, and the venue, the chain and the address in the detail. */
export function payeeIsVenueContractRefusal(args: {
  venue: string;
  venueName: string;
  chain: string;
  address: string;
  questionId: string;
}): Refusal {
  return refusal('PAYEE_IS_VENUE_CONTRACT', {
    message: payeeIsVenueContractSentence({
      venueName: args.venueName,
      chain: args.chain,
      questionId: args.questionId,
    }),
    detail: {
      venue: args.venue,
      chain: args.chain,
      address: args.address,
      charterQuestionId: args.questionId,
    },
    provenance: { source: 'charter', reference: args.questionId },
  });
}

/* ══════════════════════════════════════════════════════════════════════════
 * THE SIGNING TIERS' TWO REFUSALS (spec 92; the founder's rulings of 20
 * September 2026)
 *
 * A wallet account interviewed under catalog version 14 or later answers two
 * money questions that arrive already written at one dollar: WO3, up to what
 * amount the holder may pay alone, and WO4, up to what amount two signatures
 * are enough. The compiler writes them as the account's signing law and refuses
 * — at the read-back, at the confirm and at the compile — the two states under
 * which that law could not be what the person meant. Both sentences are the
 * spec's, verbatim; the second takes the figure and the count it names.
 * ══════════════════════════════════════════════════════════════════════════ */

/** WO4 not above WO3: the two-signature tier would never be reached. */
export const TIER_TWO_NOT_ABOVE_ONE =
  'The figure for two signatures must be above the figure for one; as written, two signatures would never be asked.';

/** Three signatures asked above WO4, but fewer than three people named at WA1 and WO2. */
export function tiersNeedThreePeople(args: {
  /** WO4, spoken as a figure — "US$50,000 and 00 cents". */
  figure: string;
  /** How many distinct people WA1 and WO2 name between them. */
  named: number;
}): string {
  return (
    `Three signatures are asked above ${args.figure} but only ${args.named} ` +
    `${args.named === 1 ? 'person is' : 'people are'} named; name more or lower the tiers.`
  );
}

/* ══════════════════════════════════════════════════════════════════════════
 * THE ROSTER DECIDES WHO MAY PRESS, AND A SEAT FOLLOWS ITS PERSON (spec 95)
 *
 * Two sentences with one home each, composed here beside every other refusal
 * this product says, so the doors that raise them compose no prose of their
 * own. Both take the estate's own facts — the people a roster names, the
 * roster a seat sits on, the platform's own words — and put them where the
 * founder reads them: in the sentence, by ear, in this order.
 * ══════════════════════════════════════════════════════════════════════════ */

/** "Harriet Founder, Ada Approver, Ben Signatory and Cora Clerk" — a list as a person reads it. */
function peopleInWords(names: readonly string[]): string {
  if (names.length <= 1) return names[0] ?? '';
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

/**
 * THE REFUSAL AT THE PAYEE DOORS (spec 95, count 1), in the spec's own words:
 *
 *   "A new payee is approved by <names>; you are not among them."
 *
 * The names are the roster's active signers as the platform holds them — the
 * display name where the roster carries one, else the name the People register
 * holds for that email, else the email itself (count 3). A roster with nobody
 * on it is said as what it is rather than as an empty list mid-sentence.
 */
export function notOnPayeeRosterSentence(names: readonly string[]): string {
  const who = names.length === 0 ? 'nobody the roster currently names' : peopleInWords(names);
  return `A new payee is approved by ${who}; you are not among them.`;
}

/**
 * THE SAME LAW AT THE ROSTER-CHANGE DOOR (spec 99): a change of who the
 * approvers are is signed by the people on the roster the access platform
 * collects the ceremony against — the census the charter wrote, C12C's family
 * — and a caller who is not one of them is told so in the roster's own words,
 * naming who is. Composed here beside the payee door's sentence so the two
 * rosters are spoken the same way; the code it travels under is spec 72's
 * `CHANGE_SIGNER_NOT_ON_ROSTER`, which is the same law by name.
 */
export function notOnChangeRosterSentence(names: readonly string[]): string {
  const who = names.length === 0 ? 'nobody the roster currently names' : peopleInWords(names);
  return `A change of who the approvers are is signed by ${who}; you are not among them. Nothing was signed.`;
}

/**
 * THE PLATFORM WOULD NOT MOVE THE SEAT (spec 95, count 2): what was asked, of
 * which roster, for whom; that nothing was marked rebound; and the platform's
 * own status and sentence, unedited, because those are the words an operator
 * acts on. `standing` says what the road that asked has already done — a seat
 * that was granted before the rebind was refused is still granted, and a
 * sentence that let a reader believe otherwise would be a wrong message.
 */
export function rosterSeatNotReboundSentence(args: {
  /** The person, by the name the estate holds for them, else their email. */
  person: string;
  /** The roster's name as the platform records it, or null where the rosters could not be listed at all. */
  roster: string | null;
  /** The platform's HTTP status, or 0 where nothing answered. */
  platformStatus: number;
  /** The platform's own sentence, or '' where it gave none. */
  platformSaid: string;
  /** What already stands, said first — or '' where nothing was changed before. */
  standing?: string;
}): string {
  const answered =
    args.platformStatus === 0
      ? `the access platform could not be reached${args.platformSaid ? ` (${args.platformSaid})` : ''}`
      : `the access platform answered HTTP ${args.platformStatus}${args.platformSaid ? `: ${args.platformSaid}` : ''}`;
  const asked =
    args.roster === null
      ? `The access platform would not list this estate’s rosters, so no seat of ${args.person}’s could be ` +
        `moved to their new credential: ${answered}.`
      : `The access platform would not move ${args.person}’s seat on the roster “${args.roster}” to their new ` +
        `credential: ${answered}.`;
  return (
    `${args.standing ? `${args.standing} ` : ''}${asked} ` +
    'The seat stays bound to the credential it held, so their presses are not counted to them until it ' +
    'is moved. Nothing was marked rebound.'
  );
}

/* ═══════════════════════════════════════════════════════════════════════════
 * A PLATFORM REFUSAL REACHES THE CALLER IN THE PLATFORM'S WORDS (spec 97)
 * ═══════════════════════════════════════════════════════════════════════════ */

/**
 * WHAT THE PLATFORM DID, READ OFF ITS STATUS — the refusal law of 4 September
 * 2026 ("every catch classifies"), applied to the one code spec 97 gives an
 * uncaught platform answer.
 *
 * A 4xx is the platform's JUDGMENT, and asking again meets the same answer; a
 * 400 or a 422 is a judgment about THIS ESTATE'S question, which is this
 * house's mistake and never the caller's; a 5xx is the platform failing to act,
 * which may pass; and a 2xx whose body this estate would not act on is an answer
 * this estate could not read. Four different fixes, so the word travels in the
 * refusal's detail and the trail can tell them apart, and the sentence a person
 * reads says which. A status of 0 never reaches here: a request nothing
 * answered is AAP_UNREACHABLE.
 */
export type PlatformOutcome = 'refused' | 'malformed' | 'failed' | 'answered';

export function platformOutcome(platformStatus: number): PlatformOutcome {
  if (platformStatus >= 500) return 'failed';
  if (platformStatus === 400 || platformStatus === 422) return 'malformed';
  if (platformStatus >= 400) return 'refused';
  return 'answered';
}

/**
 * THE PLATFORM'S ANSWER, TOLD AS WHAT IT WAS, for a road that had no catch of
 * its own. The status is the platform's; the words inside the quotation marks
 * are the platform's, untouched; and the sentence says whether asking again can
 * change anything — because "try again later" told of a refusal, and "you were
 * refused" told of an outage, are both the wrong messages this house has paid
 * for before (AERAccounts #103/#105).
 */
export function platformRefusedSentence(args: {
  /** The platform's HTTP status. Never 0: a request nothing answered is AAP_UNREACHABLE. */
  platformStatus: number;
  /** The platform's own sentence, redacted, or '' where it gave none. */
  platformSaid: string;
}): string {
  const said = args.platformSaid ? `: “${args.platformSaid}”` : '';
  const http = `HTTP ${args.platformStatus}`;
  switch (platformOutcome(args.platformStatus)) {
    case 'refused':
      return (
        `The access platform refused this request (${http})${said}. Nothing was changed, and asking ` +
        'again will meet the same answer until what the platform names has changed.'
      );
    case 'malformed':
      return (
        `The access platform would not accept the request this estate sent it (${http})${said}. ` +
        'That is a fault in this estate’s request, not in yours; nothing was changed.'
      );
    case 'failed':
      return (
        `The access platform was reached and could not carry out this request (${http})${said}. ` +
        'Nothing was changed; it may answer differently in a moment.'
      );
    case 'answered':
      return (
        `The access platform answered this request (${http}) in a shape this estate will not act ` +
        `on${said}. Nothing was changed.`
      );
  }
}

/**
 * THE CLIENT'S OWN GOVERNANCE HOLDS THE REBIND (spec 95, count 2). A roster
 * update is a change to who the approvers are — C12C's family — and an estate
 * whose charter asks more than one person to agree to such a change is answered
 * with a CEREMONY rather than a moved seat. Not a refusal and not a fault: the
 * platform saying where the agreement goes, and this is the sentence that says
 * so to the person, with the ceremony's own numbers.
 */
export function rosterSeatAwaitingSentence(args: {
  person: string;
  roster: string;
  pendingTxId: string;
  requiredSignatures: number;
  signaturesCollected: number;
}): string {
  return (
    `${args.person}’s seat on the roster “${args.roster}” was not moved yet: your charter asks ` +
    `${args.requiredSignatures} ${args.requiredSignatures === 1 ? 'person' : 'people'} to agree to a change of ` +
    `who the approvers are (C12C), and the access platform holds that change as ceremony ${args.pendingTxId} ` +
    `at ${args.signaturesCollected} of ${args.requiredSignatures}. The seat stays bound to the credential it ` +
    'held until they agree.'
  );
}

/* ═══════════════════════════════════════════════════════════════════════════
 * THE SEAT VIEW READS THE ROSTER, AND A NOT-COUNTED PRESS NAMES THE RETIRED
 * PASSKEY AND THE ROAD (spec 105)
 *
 * The harness run of 22 September 2026: `GET /v1/approver-seats` answered
 * Ada's seat "seated" on her current credential while the platform's roster
 * still bound her seat to a passkey she had retired, and her press was refused
 * in the platform's words alone — true, but without the road. These are the
 * sentences that close that gap, composed here so the panel's summary, the line
 * beside the seat and the refusal at the press cannot come to say three things.
 * ═══════════════════════════════════════════════════════════════════════════ */

/**
 * WHAT `rosterSaid` CARRIES WHERE NO ROSTER NAMES THE PERSON (spec 105): the
 * spec's own words. Neither a failure nor a judgment — the platform was read and
 * holds no seat under this address, so nothing about the roster is claimed.
 */
export const NO_ROSTER_NAMES_THIS_PERSON = 'no roster names this person';

/**
 * A SEAT THE ROSTER STILL HOLDS UNDER A RETIRED PASSKEY (spec 105) — the clause
 * the panel's summary carries for a seat whose `onRoster` is false, and the
 * line the People screen shows beside that seat. It names the person and the
 * road: the grant press proposes the move (spec 95), and nothing else does.
 */
export function seatOnRetiredPasskeySentence(name: string): string {
  return `${name}’s seat is on the roster under a retired passkey; grant the seat again to propose the move.`;
}

/**
 * A SEAT THE ROSTER HOLDS UNDER ANOTHER OF THE PERSON'S OWN PASSKEYS (spec 105)
 * — still enrolled, so still theirs. An active passkey is never called retired
 * and never evicted by a press, so the summary says so and names no road: there
 * is nothing to cure.
 */
export function seatUnderAnotherPasskeySentence(name: string): string {
  return `${name}’s seat is on the roster under another of their passkeys.`;
}

/**
 * THE ROSTERS COULD NOT BE READ (spec 105), classified the way every catch in
 * this house classifies (the refusal law of 4 September 2026): nothing
 * answered, the platform refused, the platform failed, or it would not accept
 * the estate's own question — each in its own words with the platform's
 * sentence beside it, and none of them "something went wrong". Carried on the
 * wire as `rosterSaid`, so a seat whose roster standing is unknown says why.
 */
export function rostersUnreadSentence(args: {
  /** The platform's HTTP status, or 0 where nothing answered. */
  platformStatus: number;
  /** The platform's own sentence, redacted, or '' where it gave none. */
  platformSaid: string;
}): string {
  const said = args.platformSaid ? `: ${args.platformSaid}` : '';
  if (args.platformStatus === 0) {
    return (
      'the access platform could not be reached when asked to list this estate’s rosters' +
      `${args.platformSaid ? ` (${args.platformSaid})` : ''}`
    );
  }
  if (args.platformStatus === 401 || args.platformStatus === 403) {
    return `the access platform refused to list this estate’s rosters, HTTP ${args.platformStatus}${said}`;
  }
  if (args.platformStatus >= 500) {
    return `the access platform failed to list this estate’s rosters, HTTP ${args.platformStatus}${said}`;
  }
  return `the access platform answered the roster list with HTTP ${args.platformStatus}${said}`;
}

/**
 * THE PLATFORM DID NOT COUNT A PRESS BECAUSE THE ROSTER STILL NAMES A RETIRED
 * PASSKEY (spec 105, item 2) — the spec's sentence, verbatim. Said only where the
 * presser's seat reads `onRoster: false` by the same function the seat view
 * reads, so the refusal and the People screen cannot disagree about one seat;
 * the platform's own sentence travels beside it in `platformSaid`. The press
 * proposes nothing: the road is a founder's grant, under People.
 */
export const SIGNATURE_NOT_COUNTED_RETIRED_PASSKEY =
  'The access platform did not count your approval: this wallet’s roster still names a passkey you no ' +
  'longer hold. Nothing was approved. A founder can grant your seat again under People to propose the move.';

/* ═══════════════════════════════════════════════════════════════════════════
 * A WORD THE ESTATE DOES NOT KNOW IS REFUSED ALOUD (spec 100)
 * ═══════════════════════════════════════════════════════════════════════════ */

/**
 * THE PLATFORM DESCRIBED AN ADDRESS IN A WORD THE MIRROR CANNOT READ (spec
 * 100). The spec's own sentence, composed here so it has one home: what the
 * platform said, in its own word and untouched inside the quotation marks; that
 * this estate does not know it; and that the address keeps its last recorded
 * standing. Where the word and the platform's `active` flag DISAGREE — `pending`
 * flagged active, or `active` flagged not, with nothing on record — the sentence
 * names the contradiction instead, because a flag and a word that disagree are
 * not a standing and neither half may be believed over the other. A platform
 * that gave no word at all is said as exactly that, never as an empty quotation.
 */
export function platformWordUnknownSentence(args: {
  /** The platform's status word for the entry, verbatim ('' where it gave none). */
  platformSaid: string;
  /** The platform's `active` flag on the same entry. */
  platformActive: boolean;
  /** True where the word and the flag disagree; false where the word is simply unknown. */
  contradiction: boolean;
}): string {
  const said = args.platformSaid ? `as “${args.platformSaid}”` : 'with no standing word at all';
  const flagged = args.contradiction ? ` and as ${args.platformActive ? 'active' : 'not active'} at once` : '';
  const known = args.contradiction ? ' as one standing' : '';
  return (
    `The access platform described this address ${said}${flagged}, which this estate does not know${known}; ` +
    'the address keeps its last recorded standing and nothing was changed.'
  );
}

/* ══════════════════════════════════════════════════════════════════════════
 * THE DESIGNATION ROADS ARE CLOSED (spec 111a): the one refusal the eight closed
 * handlers answer, composed here so two route files cannot come to say it two
 * ways. The ruling is quoted once, beside the code above.
 * ══════════════════════════════════════════════════════════════════════════ */

/** The sentence, in the spec's own lower-case words, carried as the cause. */
export const SUBSIDIARY_IS_ITS_OWN_ESTATE_CAUSE =
  'a subsidiary company is not shown on AER 360; it starts an AER 360 of its own';

/** The refusal every closed designation road answers. */
export function subsidiaryIsItsOwnEstateRefusal(): Refusal {
  return refusal('SUBSIDIARY_IS_ITS_OWN_ESTATE', {
    detail: { cause: SUBSIDIARY_IS_ITS_OWN_ESTATE_CAUSE },
  });
}
