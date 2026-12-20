/**
 * Wire types — the contract between apps/server and apps/web, and the shape the
 * JSON API of architecture §9 exports to anyone else.
 *
 * Two rules run through all of it:
 *
 *  1. Money crosses as a STRING of minor units. JSON numbers are doubles and wei
 *     does not fit in one.
 *  2. Every monetary figure carries the rate that produced it — id, source,
 *     timestamp — because §7 requires that every figure can show the rate and
 *     timestamp behind it, and because §9 requires exports to be rate-annotated.
 *     `Valued` is that guarantee expressed as a type: it is impossible to put a
 *     base-currency figure on the wire without the rate row beside it.
 *
 * The field names are also the ISO 20022 seam of §9: the JSON model is meant to
 * be field-compatible so pain.001 / camt.053 become a renderer in phase 2, not a
 * remodel. Nothing here is abbreviated for the sake of it.
 */
import type { ClientSeatState, RosterLevel, WalletLevel } from './levelstanding.js';
import type { InstructionState, SetState } from './states.js';
import type { Refusal } from './refusals.js';
import type { PasskeySignals } from './passkeys.js';
import type { Realm } from './realm.js';
import type { TransitStatus } from './transit.js';
import type { ConnectorRank } from './connector.js';
import type {
  KycKind,
  KycStanding,
  KycStatus,
  KycSubjectIdentity,
  KycSubjectRole,
} from './kyc.js';
import type { PeriodMeasureKey } from './valuelock.js';
import type { SigningGroupStanding } from './signinggroup.js';
import type { PrincipalReplacementView } from './principals.js';
import type { MovementInFiveView, ReportPeriodView } from './walletmovement.js';
import type { NetworkChoiceView } from './networkchoice.js';
import type { ReadInPart } from './readinpart.js';
import type { AgentCannotAddView } from './agentpages.js';
import type { IncomingTransferImitationView } from './incomingtransfers.js';

/**
 * The rate behind a figure (§7: capture-once, derive-forever).
 *
 * Most valuations are a CROSS: the asset is quoted against USD, and USD against
 * the client's mother currency. Both legs are real stored rows and both ids are
 * carried here, because "every valuation event stores the exact rate row it
 * used" means every row it used, not the more convenient one. `rateE8` is the
 * effective asset→quote rate the figure was actually computed at, and
 * `observedAt` is the OLDER of the two legs — the age that governed whether the
 * pricing gate accepted it as fresh.
 */
export interface RateAnnotation {
  /** The asset leg: asset → pivot (or asset → quote when no cross was needed). */
  rateId: string;
  /** The declared source, named in config and in every export (§7). */
  source: string;
  base: string;
  quote: string;
  /** Integer, scaled 1e8: the effective base→quote rate used. */
  rateE8: string;
  observedAt: string;
  /** Present when the rate was crossed: the pivot → quote row. */
  pivot?: string;
  pivotRateId?: string;
  pivotRateE8?: string;
  pivotObservedAt?: string;
}

/**
 * A monetary figure and its provenance. `amountAssetMinor` is the asset amount
 * as paid; `amountBaseMinor` is the same value in the workspace's mother
 * currency at exactly `rate`.
 */
export interface Valued {
  asset: string;
  assetDecimals: number;
  amountAssetMinor: string;
  baseCurrency: string;
  baseDecimals: number;
  amountBaseMinor: string;
  /** USD leg, kept alongside base because §6 prices in both. */
  amountUsdMinor?: string;
  rate: RateAnnotation;
  /** entry | execution | fee | deposit | snapshot (§10). */
  kind: string;
  valuationId: string;
  occurredAt: string;
}

export interface WorkspaceView {
  id: string;
  name: string;
  aapAccountId: string;
  /**
   * WHERE THIS ESTATE'S TRANSACTIONS LAND (spec 03). Carried on the session so
   * every screen can wear the sandbox plainly without a second request — the
   * banner, the labels beside the one number and the spend row, and the badge
   * on every marked row all read this one field.
   */
  realm: Realm;
  /**
   * The letter a sandbox reference is marked with on this deployment (open
   * ruling 1: `S` recommended, `F` possible). Sent so the web renders the mark
   * the server actually stamps, rather than assuming a letter.
   */
  sandboxMarkLetter: string;
  /**
   * THE ESTATE'S OWN LIMIT FOR ONE TRANSACTION, in US cents as a decimal
   * string, from its own row (Spec AER360-PLAIN-2, item 1): what the banner of
   * an estate in limited mode says as its figure. Null where the row carries
   * none, and for an estate in production mode, which carries no limit. No
   * figure of it is written in code, so the web reads it here and nowhere else.
   * Optional on the wire, like every addition to this view: a page from a
   * server that does not carry it yet says the banner with no figure, which is
   * what the banner says of a figure nobody read.
   */
  perTransactionLimitUsdCents?: string | null;
  /** The book's unit of account. USD for every company, enforced (§11a v2.1). */
  baseCurrency: string | null;
  /** The client's DISPLAY choice — a lens, changeable at will (§11a v2.1). */
  displayCurrency: string;
  status: 'active' | 'suspended';
  provisioning: 'provisioned' | 'pending' | 'blocked';
  /** Reason the workspace is not yet transactable, when it is not. */
  provisioningReason?: string;
  /**
   * WHAT THE ACCESS PLATFORM ITSELF SAID (spec 44, count 2).
   *
   * `provisioningReason` above is the stable machine prefix — `aap_call_failed:400`
   * — and every road that matches on it goes on matching on it. This is the
   * platform's own complete sentence for that refusal, redacted, for a person to
   * read: which chain it would not write, and what its canon holds instead.
   *
   * Absent when the refusal carried no usable sentence, and the screens then say
   * exactly what they said before. Nothing is composed to fill the gap.
   */
  provisioningRefusalSaid?: string;
  rateSource: string;
  createdAt: string;
}

/**
 * THE FOUR STANDINGS A SESSION CAN HOLD. Three are the policy engine's
 * (§4.2): `author` (a policy entry carrying `sign`), `approver` (named in
 * `second_approver_credential_ids`), `viewer` (an entry carrying `audit`).
 *
 * `client` (spec 110b, item 3) is the estate's own narrowing, never the
 * platform's: a credential holding a seat in `wallet_client_seats` in this
 * workspace — in any state — is `client` and nothing else, whatever the policy
 * entry behind it grants. The narrowing happens inside `evaluateRoles`
 * (`narrowToClientSeat`, services/roles.ts) and again at `requireSession`, so
 * no road reads the platform's `viewer` for a person the estate seated as a
 * lending wallet's client. A client reaches their own wallet's payment runs and
 * nothing else in the estate.
 */
export type WorkspaceRole = 'author' | 'approver' | 'viewer' | 'client';

export interface SessionView {
  workspace: WorkspaceView;
  credentialId: string;
  displayName: string;
  /** Roles as evaluated by the policy engine, never an app-level checkbox (§4.2). */
  roles: WorkspaceRole[];
  /** When these role grants were last evaluated against AAP. */
  rolesEvaluatedAt: string;
  csrfToken: string;
  /**
   * WHAT THE BROWSER SHOULD BE TOLD ABOUT THIS PERSON'S PASSKEYS (spec 27).
   *
   * Present on the two roads that END IN A SIGN-IN — `login/verify` and
   * `invite/verify` — and absent from `GET /v1/auth/session`, which is a read of
   * a session that already exists rather than a fresh ceremony. The client
   * answers it with `signalCurrentUserDetails` (so a passkey minted before spec
   * 27 gains its estate name in place, the first time its owner signs in) and
   * `signalAllAcceptedCredentials` (so stale siblings of this account are
   * quietly dropped). Both are hints to the browser's own store; a browser
   * without the Signal API ignores the field and nothing is worse than it was.
   */
  passkeySignals?: PasskeySignals;
  /**
   * WHAT BECAME OF THE APPROVER SEAT THIS REDEMPTION WAS OWED (spec 64, count 1).
   *
   * Present only on `invite/verify` — the one road on which a seat can complete
   * itself — and absent everywhere else, exactly as `passkeySignals` is. The
   * enrolment page reads it to say its completing sentence, and the sentence it
   * says is the one this field EVIDENCES rather than the one the page hopes for.
   */
  approverSeat?: RedemptionSeatView;
}

/**
 * WHETHER A SEAT COMPLETED ITSELF, CONFIRMED (spec 64, count 1).
 *
 * The client's walk ended at a page that said nothing at all; the cure is a page
 * that says the completing sentence — and a completing sentence about a seat is
 * only worth saying if somebody checked. So `granted` is READ BACK from the
 * client's own policy after the write, never inferred from the write returning.
 *
 * Three honest shapes and no fourth:
 *
 *   `charterNamedThem: false`                — no seat was owed. The page says the key.
 *   `charterNamedThem: true,  granted: true` — the policy now names this credential.
 *   `charterNamedThem: true,  granted: false`— a seat is owed and is not recorded;
 *                                              `note` says why, and the page says so.
 */
export interface RedemptionSeatView {
  /** Did the estate's newest written charter name this person as an approver? */
  charterNamedThem: boolean;
  /** Does the client's policy name this credential now? Read back, not assumed. */
  granted: boolean;
  /** When a seat was owed and is not recorded, the cause in words. Else null. */
  note: string | null;
}

/**
 * HOW A PAYEE'S ADDRESS STANDS with the estate's approved list: a mirror of
 * the access platform's own word for its entry.
 *
 * `removed` (Spec AER360-PAYEE-1) is a standing of its own beside the four: an
 * address that stood approved and was taken off the approved list, by a
 * person's own act here or at the platform. It is not `proposed`: nothing of
 * it is waiting to be sent, and it is paid as any address that is not on the
 * list is. To stand approved again it is proposed again and gathers its
 * approvals from the beginning.
 */
export type WhitelistStatus = 'proposed' | 'pending_promotion' | 'whitelisted' | 'rejected' | 'removed';

/** Every standing, in the order an address can come to them: what a suite holds the vocabulary against. */
export const WHITELIST_STATUSES: readonly WhitelistStatus[] = Object.freeze([
  'proposed',
  'pending_promotion',
  'whitelisted',
  'rejected',
  'removed',
]);

/**
 * WHO REMOVED AN ADDRESS FROM THE APPROVED LIST, AND WHEN, as the row holds
 * them (Spec AER360-PAYEE-1). Both are null on a row that stands removed and
 * holds neither: the access platform holds the entry deactivated and nobody
 * pressed for it here, and the page says exactly that.
 */
export interface PayeeAddressRemovalView {
  /** When, as the row holds it. */
  at: string | null;
  /** The person's name, from the sign-in that pressed. */
  by: string | null;
}

/**
 * A PAYMENT RUN STILL WAITING TO AN ADDRESS (security reading of pull request
 * 178, finding 1): a run of this estate's that is created and not yet paid,
 * one payment of which is to that address of a payee. Named by the reference
 * its author gave it and by how it stands, so that a person removing the
 * address can find it on the Runs page and cancel it where it should not be
 * paid: the estate's own doors do not read a run again after its creation.
 */
export interface RunWaitingView {
  id: string;
  reference: string;
  /** `draft`, `pending_approval`, `approved` or `executing`: a run in any other state waits for nothing. */
  status: SetState;
}

/**
 * WHAT A REMOVAL SAYS OF THE APPROVED RUNS (Spec AER360-COUNT-1). One of
 * three things, and never silence; none of the three stands for another:
 *
 *   `undone`                     the payments of approved runs waiting to
 *                                pay the address will not be signed while it
 *                                stands removed, and the runs are named by
 *                                their references (or it is said that none
 *                                waits);
 *   `charter_pays_off_its_list`  the charter pays addresses that are not on
 *                                its list, so none is undone;
 *   `charter_not_read`           the charter could not be read, so the runs
 *                                undone are not known.
 */
export const APPROVED_RUNS_SAYINGS = ['undone', 'charter_pays_off_its_list', 'charter_not_read'] as const;
export type ApprovedRunsSaying = (typeof APPROVED_RUNS_SAYINGS)[number];

/**
 * WHY THE SAYING IS WHAT IT IS, as the charter's rule for an address that is
 * not on its list was read. Under `undone`: the charter pays `only_the_list`;
 * or it authored `no_rule` and the estate then pays a payee's address only
 * while it stands on the list; or the address is on the `bitcoin` network,
 * where a payment is signed only to an approved address whatever the charter
 * says of other destinations. Under `charter_pays_off_its_list`: it pays
 * `anyone_freely`, or it `pauses_somewhere_new` and refuses nothing. Under
 * `charter_not_read`: the read `failed`, or the road that wrote the line was
 * handed `no_reader` of the charter.
 */
export const APPROVED_RUNS_GROUNDS = ['only_the_list', 'no_rule', 'bitcoin', 'anyone_freely', 'pauses_somewhere_new', 'failed', 'no_reader'] as const;
export type ApprovedRunsGround = (typeof APPROVED_RUNS_GROUNDS)[number];

export interface ApprovedRunsView {
  saying: ApprovedRunsSaying;
  ground: ApprovedRunsGround;
  /** The approved runs waiting to pay the address when this was said, oldest first: `approved`, or `executing` with that payment not yet signed. */
  runs: RunWaitingView[];
  /** The one sentence, as the answer, the page and the row of the trail say it. */
  said: string;
}

/** One person's agreement to a removal that waits on agreement: who, and when. */
export interface RemovalAgreementView {
  by: string;
  at: string;
}

/**
 * A REMOVAL WAITING ON AGREEMENT (Spec AER360-COUNT-1). Where the charter set
 * more than one for changing the approved lists, a press removes nothing: it
 * records that the removal was asked, and the address stands approved until
 * that many people have agreed, each by their own passkey.
 */
export interface RemovalWaitingView {
  id: string;
  /** Who asked, by the name the record holds for the sign-in, and when. */
  askedBy: string;
  askedAt: string;
  /** The count the charter set for changing the approved lists, as it was read when the removal was asked. */
  approvalsRequired: number;
  /** Each who has agreed, in the order they agreed. */
  agreed: RemovalAgreementView[];
  /** How many more must agree before the address is removed. */
  remaining: number;
  /** That the address stays approved and can still be paid, who asked, how many have agreed and how many more must. */
  said: string;
  /** What carrying it out would mean for the approved runs, as the charter stands now. */
  approvedRuns: ApprovedRunsView;
}

/**
 * A REMOVAL CARRIED OUT ON THE AGREEMENT OF SEVERAL (Spec AER360-COUNT-1): who
 * asked, each who agreed, and the count it took. No one name stands for all.
 */
export interface RemovalByAgreementView {
  askedBy: string;
  askedAt: string;
  agreed: RemovalAgreementView[];
  approvalsRequired: number;
}

/**
 * HOW MANY PEOPLE IT TAKES TO REMOVE AN APPROVED ADDRESS, as the register
 * tells the Payees page before any press (Spec AER360-COUNT-1): the charter's
 * count for changing the approved lists, read where every change's count is
 * read. `approvalsRequired` is null where it could not be read, and `notRead`
 * then says so: a removal is refused until it can be, and is never one press
 * in its place.
 */
export interface RemovalCountView {
  approvalsRequired: number | null;
  notRead: string | null;
}

/**
 * WHERE A PAYEE'S ADDRESS CAME FROM, BY AER 360'S OWN RECORD (the security
 * reading of pull request 187, finding 1): on an address that was put forward
 * from one of the estate's connections, the one sentence the Payees page says
 * beside it. Made by the server from the row it wrote at the putting forward
 * (`payee_address_origins`), which no road lets a person write; never from a
 * payee's name or references, which are a person's own text.
 */
export interface PayeeAddressOriginView {
  said: string;
}

export interface PayeeAddressView {
  id: string;
  chain: string;
  address: string;
  whitelistStatus: WhitelistStatus;
  promotedAt: string | null;
  /**
   * (The security reading of pull request 187, finding 1) Where this address
   * came from, by AER 360's own record, on an address put forward from one of
   * the estate's connections. Absent or null on every other address: one a
   * person typed has no such record, whatever its payee's name says.
   */
  origin?: PayeeAddressOriginView | null;
  /**
   * The removal, on a row that stands `removed`; null on every other row,
   * whatever it once stood as.
   */
  removed: PayeeAddressRemovalView | null;
  /**
   * (Spec AER360-COUNT-1) On a row that stands `removed` by the agreement of
   * several: who asked and each who agreed. Absent or null on every other row,
   * a removal by one press among them.
   */
  removedByAgreement?: RemovalByAgreementView | null;
  /**
   * (Spec AER360-COUNT-1) On a row that stands `whitelisted` and whose removal
   * was asked and waits on agreement. Absent or null where none waits.
   */
  removalWaiting?: RemovalWaitingView | null;
  /**
   * (Spec AER360-COUNT-1) On a row that stands `removed`: what its removal
   * means for the approved runs, as the charter and the runs stand at this
   * read. Absent or null on every other row.
   */
  approvedRuns?: ApprovedRunsView | null;
  /**
   * The payment runs still waiting to this address, oldest first, on a row
   * that stands `whitelisted`: what the question before a removal names.
   * Empty on every other row, and where none waits.
   */
  runsWaiting: RunWaitingView[];
  /** The AAP whitelist membership this local row mirrors, when promoted. */
  platformMembershipId: string | null;
  /**
   * (The security reading of pull request 185, finding 1) On an address the
   * press of the External wallets page proposed: that it was put forward
   * from the estate's register of external wallets, and how its proof stood
   * on that day, read from the record only that press writes. Absent on
   * every other address, WHATEVER ITS PAYEE'S NAME, LABELS OR REFERENCES SAY.
   */
  putForward?: PayeeAddressPutForwardView;
  /**
   * (Spec AER360-GROUP-1) THE GROUPS OF ADDRESSES THIS ADDRESS STANDS IN, by
   * id and name, as the estate's own rows hold them at this read. Empty where
   * it stands in none: only a wallet in no group of wallets pays it then.
   * Absent on an answer written before the groups existed.
   */
  groups?: Array<{ id: string; name: string }>;
  /**
   * FOR A SOLANA ADDRESS, WHETHER ITS USDC TOKEN ACCOUNT STANDS, read live
   * through the estate's two endpoints when the road is open (Spec
   * AER360-SOL-114 §3.4): `false` is the screen's "has not received USDC yet",
   * the state until which no USDC run can be built for this address. `null`
   * where the question was never asked — a chain that is not Solana, or a road
   * that is not open — and the screen says nothing rather than guess.
   */
  solanaUsdcAccount: boolean | null;
}

export interface PayeeView {
  id: string;
  displayName: string;
  defaultAsset: string | null;
  defaultChain: string | null;
  references: Record<string, string>;
  labels: string[];
  addresses: PayeeAddressView[];
  createdAt: string;
  /**
   * THE MARK OF A LIQUIDITY PROVIDER (Spec AER360-INV-1), on a payee that
   * carries it and on no other: since when, and the one sentence of what it
   * means. Absent on a payee that carries none, which reads exactly as before.
   */
  liquidityProvider?: { since: string; said: string };
}

export interface CounterpartyInView {
  id: string;
  label: string;
  chain: string;
  address: string;
  createdAt: string;
  /** Deposits matched to this label so far. */
  matchedDeposits: number;
}

export interface DepositView {
  id: string;
  chain: string;
  asset: string;
  /** The native column, always (two-column law): what arrived, in its own units. */
  amountAssetMinor: string;
  assetDecimals: number;
  fromAddress: string;
  txHash: string;
  receivedAt: string;
  counterpartyId: string | null;
  counterpartyLabel: string | null;
  /** Auto-matched on a previously labelled address (§5), or hand-labelled. */
  matchedAutomatically: boolean;
  /**
   * The translation column. Null when the asset could not be priced at
   * recording: a STATED gap, never a fake zero — the deposit is on the books
   * by amount regardless (founder tour, 1 Aug 2026).
   */
  value: Valued | null;
}

/** One pay as entered, before it becomes an instruction. */
export interface PayInput {
  payeeId?: string;
  payeeAddressId?: string;
  /** Present when the pay is to a non-whitelisted address (§5). */
  oneOff?: { chain: string; address: string; declared: true; payeeName?: string };
  asset: string;
  chain: string;
  /** Minor units of `asset`, as a string. */
  amountMinor: string;
  invoiceRef?: string;
  memo?: string;
  glCode?: string;
}

export interface PayoutInstructionView {
  id: string;
  setId: string;
  sequence: number;
  payeeId: string | null;
  payeeName: string;
  chain: string;
  address: string;
  isOneOff: boolean;
  asset: string;
  amountMinor: string;
  invoiceRef: string | null;
  memo: string | null;
  glCode: string | null;
  status: InstructionState;
  clientRequestId: string;
  txHash: string | null;
  failureReason: string | null;
  /**
   * THE WALLET WHOSE MONEY THIS PAYMENT CARRIES (Spec AER360-INV-1), on a
   * payment out of an inventory wallet and on no other: fixed when the run
   * was entered and never changed after, and said to each person who reads
   * or approves the run. Absent on every other payment.
   */
  carries?: { walletId: string; walletNumber: string; name: string; beneficiary: string | null; said: string };
  /** Set while the instruction is held for a second approver (§6.2). */
  holdId: string | null;
  heldReason: string | null;
  /**
   * WHAT THE HOLD IS WAITING FOR (spec 73, count 3), on every held payment this
   * service projects and null on every payment that is not held.
   *
   * `heldReason` says why the payment stopped; this says what ends it, which is
   * the half a person actually has to act on — and it is the SERVER's sentence,
   * for the same reason a blocked run's is: a screen composing it from a status
   * word is a screen one careless edit away from promising a client a clock that
   * no layer of this platform keeps. The words are `HELD_PAYMENT_WAITS`, out of
   * the one home the whole product reads that fact from.
   */
  heldWaitSentence: string | null;
  /**
   * ONE SENTENCE OF OURS, said on its own line after the platform's sentence
   * and never in place of it (Spec AER360-117, item 2): what the refusal in
   * `failureReason` means to the founder and the thing to do, out of
   * `FOUNDER_SENTENCE_FOR_PLATFORM_REFUSAL` (`explain.ts`). On every payment
   * that carries a `failureReason`; absent on every other. Spec AER360-116's
   * sentence for a run refused under `legacy_limit_zero` where the standing
   * charter does not state its ceilings is one row of the table, and the field
   * it travelled in (`charterSaid`) is this one now. Set by the run's own read,
   * never on a lending wallet's client's view; optional on the wire, so a
   * browser holding yesterday's bundle reads today's run as it always did.
   */
  founderSaid?: string | null;
  /** Entry valuation; execution valuation replaces nothing, it is added (§7). */
  entryValue: Valued;
  executionValue: Valued | null;
  /** Network fee actually paid, captured at execution and converted (§7). */
  gasValue: Valued | null;
  feeAccrual: FeeAccrualView | null;
  /**
   * THE LOCK (spec 59, count 4): what this payment was worth, including fees, at
   * the moment it was made — and never since.
   *
   * Null has two honest readings and the screen can tell them apart from the
   * status beside it: a payment that has not been made yet has nothing to lock,
   * and a payment made before values were locked has nothing recoverable to
   * lock. Neither is ever filled in from a rate read today.
   */
  lockedValue: LockedValueView | null;
}

/** The resolved approval requirement for a set (§6.3, quorum bands). */
export interface ApprovalRequirementView {
  approvalsRequired: number;
  approvalsGiven: number;
  /** The band that applied, and the aggregate it was resolved against. */
  bandThresholdBaseMinor: string;
  aggregateBaseMinor: string;
  /**
   * Credential ids eligible to approve, from the client's policy. EMPTY on the
   * view a lending wallet's client receives (spec 110b): the estate's people
   * are not theirs to learn, and nothing about the bench is theirs to judge.
   */
  eligibleApproverCredentialIds: string[];
  /** Already signed — used to enforce one approval per credential. Empty on a client's view, as above. */
  approvedByCredentialIds: string[];
  /**
   * The submitter, who may never approve (§4.2, enforced server-side). NULL on
   * the view a lending wallet's client receives, for the same reason: the run's
   * author is one of the estate's people.
   */
  submitterCredentialId: string | null;
  /**
   * THE CLIENT'S PRESS ON A LENDING WALLET'S RUN (spec 110b, item 4): the
   * credential of the seated client whose `client` row stands over the current
   * digest, or null where none does — and null for every level-1 and level-2
   * run. It is NOT one of `approvedByCredentialIds` and never counts toward
   * `approvalsRequired`: the client's press and the charter's quorum are two
   * conditions, and neither stands in for the other.
   */
  clientApprovedByCredentialId: string | null;
}

export interface PayoutSetView {
  id: string;
  /**
   * The client's own name for the run — CARRYING THE MARK for a sandbox run
   * (spec 03), because the mark is stored on the reference itself. It travels
   * here verbatim: the surface shows what the record holds.
   */
  reference: string;
  /**
   * The realm this run belongs to (spec 03). On the ROW rather than taken from
   * the workspace, so a client's sandbox history goes on declaring itself after
   * the transit flips the estate to live ("the history stays", spec 04).
   */
  realm: Realm;
  idempotencyKey: string;
  status: SetState;
  sourceAccount: string;
  authorCredentialId: string;
  /** Digest committing to the FULL instruction list; approvals bind to it (§6.3). */
  setDigest: string | null;
  aggregate: Valued | null;
  approval: ApprovalRequirementView | null;
  instructions: PayoutInstructionView[];
  createdAt: string;
  submittedAt: string | null;
  approvedAt: string | null;
  executedAt: string | null;
}

/**
 * ONE ROW OF A RUN'S TRAIL (Spec AER360-RUN-ROAD, item 4): an audit row about
 * the run or one of its payments, in the order it was written.
 *
 * `action` is the audit verb as the trail holds it (`set.created`,
 * `instruction.failed`, …), and the words a person reads for it are
 * `runTrailWords` in `runs.ts`. `said` is the row's OWN words where it carries
 * any — a refusal's code and sentence, a failure's reason, a hold's reason, a
 * landed payment's transaction — copied, never composed, so the page says what
 * the trail says. `credentialId` is who pressed, and null on the view a lending
 * wallet's client receives and on rows the estate wrote for itself.
 */
export interface RunTrailEntry {
  at: string;
  action: string;
  credentialId: string | null;
  /** The payment the row is about, by its place in the run; null for a row about the run. */
  sequence: number | null;
  said: string | null;
}

/**
 * A RUN AS THE RUNS SCREEN READS IT (Spec AER360-RUN-ROAD, item 4): the set's
 * own view and three facts the register and the run's page need beside it.
 */
export interface RunView extends PayoutSetView {
  /**
   * WHO CREATED IT: the names the author's passkeys were enrolled under in this
   * estate, joined with "or" where one credential carries more than one; null
   * where it carries none, and on a client's view, which names none of the
   * estate's people.
   */
  authorName: string | null;
  /**
   * THE AUTHOR'S DEPARTMENT NOW (Spec AER360-DEPT-1), beside the author's name
   * on a Level 1 reader's register and page only; absent on a client's view and
   * for any reader below the root; null where the author is in no department.
   */
  authorDepartment?: string | null;
  /** True while this deployment is executing the run, so a page never offers a second press of the road already running. */
  executionRunning: boolean;
  /** The run's trail, oldest first — on the run's own page; null in the register. */
  trail: RunTrailEntry[] | null;
}

/** What the creation gates report back before a set is allowed to exist (§6). */
export interface SetReviewPayload {
  /** Row-by-row: index-aligned with the pays submitted. */
  rows: Array<{
    index: number;
    payeeName: string;
    chain: string;
    address: string;
    isOneOff: boolean;
    asset: string;
    amountMinor: string;
    value: Valued | null;
    refusals: Refusal[];
  }>;
  /**
   * Gate results in the order §6 states them — and, right after the prices
   * they are measured in, the two bounds the estate holds by itself:
   * `sandbox_bound`, for a workspace in limited mode, no single payment above
   * the estate's own limit (a workspace in production mode carries no such
   * gate); and `person_limit`, where the charter set limits for the person
   * entering the run on the wallet it leaves from (Spec AER360-PLAIN-2, item
   * 6), absent for every other review.
   */
  gates: Array<{
    gate:
      | 'whitelist_or_one_off'
      | 'pricing'
      | 'sandbox_bound'
      | 'person_limit'
      | 'quota'
      | 'gas_preflight'
      | 'duplicate_screen';
    passed: boolean;
    refusals: Refusal[];
    /** Human-readable evidence, e.g. "412 of 500 signatures remain this month". */
    evidence?: string;
  }>;
  aggregate: Valued | null;
  approval: ApprovalRequirementView | null;
  /** True only when every gate passed and the set may be created. */
  acceptable: boolean;
  /** Warnings the author may acknowledge and proceed past (the duplicate screen). */
  acknowledgeable: Refusal[];
}

/** CSV import review (§6, entry by form + CSV import). */
export interface CsvReviewPayload {
  importId: string;
  filename: string;
  /**
   * THE RUN REFERENCE THIS ESTATE ISSUED (spec 57, count 10) — shown with the
   * payments the run produced, so a file uploaded twice by mistake, or three
   * files uploaded in one afternoon, can be told apart afterwards. Null on an
   * import recorded before references were issued.
   */
  runReference: string | null;
  /** The columns the importer recognised, in file order. */
  columns: string[];
  rows: Array<{
    index: number;
    raw: Record<string, string>;
    parsed: PayInput | null;
    refusals: Refusal[];
  }>;
  validRows: number;
  invalidRows: number;
}

export interface FeeAccrualView {
  id: string;
  instructionId: string;
  bps: number;
  period: string;
  value: Valued;
  createdAt: string;
}

export interface SettlementView {
  id: string;
  period: string;
  settlementAsset: string;
  amountBaseMinor: string;
  amountAssetMinor: string;
  accrualsMerkleRoot: string;
  accrualCount: number;
  status: 'open' | 'prepared' | 'submitted' | 'settled' | 'arrears';
  /** The prepared, unsigned transaction. Never signed by this service (§8). */
  preparedTx: {
    chain: string;
    to: string;
    data: string;
    value: string;
    note: string;
  } | null;
  txHash: string | null;
  preparedAt: string | null;
  /** The date the tab is due to be pulled. */
  settlementDate: string;
}

/**
 * One row of the BILLING ACTIVATION JOURNAL (spec 05).
 *
 * The journal RECORDS and never prices. `plan` and `priceRef` are the plan
 * identifiers that were in force at the moment of activation — configuration,
 * carried verbatim. There is no amount here, and there is deliberately no field
 * for one: the founder's pricing is an open ruling, and a number invented by
 * this service would be a price nobody set.
 */
export interface BillingActivationView {
  id: string;
  workspaceId: string;
  /** The spec-04 transit record whose step 3 activated billing. */
  transitRecordRef: string;
  /** The configured plan identifier at activation time. Never an amount. */
  plan: string;
  /** The configured price reference — an identifier, never a number. */
  priceRef: string;
  currency: string;
  /** When the billing period starts, by ruling. */
  activatedAt: string;
  /** The AEREDIUM officer who performed the ceremony. */
  activatedBy: { subject: string; displayName: string | null };
  /** Set when a correction replaced this row. Both rows survive. */
  supersededBy: string | null;
  /** The row this one corrects, when it is itself a correction. */
  supersedes: string | null;
  createdAt: string;
}

/**
 * What a client may read about their own activation: the plan, and the date it
 * began. "Clients may always see what they are being charged from when."
 */
export interface ClientBillingActivationView {
  plan: string;
  priceRef: string;
  currency: string;
  activatedAt: string;
}

/**
 * One row of the outbox the future aer360-billing service consumes (spec 05).
 * No consumer is built here; the outbox simply accumulates truthfully.
 */
export interface BillingEventView {
  id: string;
  activationRef: string;
  payload: Record<string, unknown>;
  /** Null until a consumer has taken it. Nothing in this repo sets it. */
  emittedAt: string | null;
  createdAt: string;
}

export interface BalanceSnapshotView {
  id: string;
  account: string;
  chain: string;
  asset: string;
  snapshotDate: string;
  value: Valued;
}

export interface AuditRowView {
  id: string;
  action: string;
  credentialId: string | null;
  subjectId: string | null;
  detail: Record<string, unknown>;
  at: string;
}

/** Incremental pull for every register (§9: since-cursors). */
export interface Page<T> {
  items: T[];
  /** Opaque; pass back as `since` to continue. Null when caught up. */
  nextCursor: string | null;
  /** The declared rate source, named in every export (§7). */
  rateSource: string;
  generatedAt: string;
}

/** The dashboard's aggregates (the first MVP screen). */
export interface DashboardView {
  baseCurrency: string;
  metrics: {
    paidThisMonth: string;
    paidLastMonth: string;
    receivedThisMonth: string;
    heldForApproval: number;
    holdingsTotalBaseMinor: string;
  };
  /** Per-asset and aggregate series for the fluctuation chart (§7, daily). */
  fluctuation: {
    granularity: 'daily';
    from: string;
    to: string;
    series: Array<{
      key: string;
      label: string;
      points: Array<{ date: string; amountBaseMinor: string; rate: RateAnnotation | null }>;
    }>;
  };
  recentSets: Array<{
    id: string;
    reference: string;
    status: SetState;
    instructionCount: number;
    aggregateBaseMinor: string | null;
    createdAt: string;
  }>;
  /** The live tab and the date it settles (§8). */
  feeTab: {
    period: string;
    accrualCount: number;
    amountBaseMinor: string;
    settlementDate: string;
    settlementAsset: string;
  };
  rateSource: string;
}

/* ---------------------------------------------------------------------------
 * AER 360 — the consolidation dashboard (consolidated architecture v2.0, §11).
 *
 * Phase 1 is READ-ONLY consolidation for a single viewer: levels are DISPLAYED
 * but are not yet a lens (§14, P1). The overview-access grant of §3a arrives in
 * P2 and will scope every one of these payloads; nothing here should be read as
 * a claim that it already does.
 * ------------------------------------------------------------------------- */

/** A currency the client may report in (§11a, the `supported_currencies` registry). */
export interface SupportedCurrencyView {
  code: string;
  displayName: string;
  minorUnitPrecision: number;
}

/**
 * "Every aggregate on screen carries its 'as of' moment. A number that cannot
 * say when it was true does not appear" (§10.4). That rule is expressed here as
 * a type: there is no way to put an aggregate on the wire without its moment.
 */
export interface AsOfAggregate {
  amountBaseMinor: string;
  /** The OLDEST reading the figure is made of — the honest age of the whole. */
  asOf: string;
  /** True when `asOf` is older than this deployment's declared freshness. */
  stale: boolean;
  /** How many holders this figure speaks for. */
  holderCount: number;
  /** And how many named wallets beneath them. */
  walletCount: number;
}

/**
 * One asset holding of one named wallet — and THE TWO-COLUMN LAW as a type
 * (founder's ruling, 1 August 2026).
 *
 * Every wallet report carries two columns side by side: the NATIVE amount in
 * the currency actually held (ETH reported as a number of ETH, SOL as SOL), and
 * that same holding TRANSLATED into the company's reporting currency by the
 * rates service at the snapshot's moment. Neither column ever appears without
 * the other.
 *
 * That is why every field below is required and none is nullable. There is no
 * way to put a native amount on this wire without its translation, and no way
 * to put a translation up without the native amount it came from: a holding
 * that cannot be translated is not rendered as a half-row, it is not sent at
 * all, and the wallet says plainly that it could not be read.
 *
 * `valuedBaseMinor` is the column that sums: wallet → holder → company.
 */
export interface WalletHoldingView {
  asset: string;
  chain: string;
  /** COLUMN ONE — native units of the asset actually held. */
  amountMinor: string;
  /** Decimals for column one, so the browser never guesses an exponent. */
  assetDecimals: number;
  /**
   * COLUMN TWO — the same holding in the reporting currency, at `rate`. NULL
   * when the asset carried no price (§12c): the native column stands, the gap
   * is stated via `unpricedReason`, and nothing enters a sum as zero.
   */
  valuedBaseMinor: string | null;
  unpricedReason?: string | null;
  /** The rate that did the translating — null exactly when the value is. */
  rate: RateAnnotation | null;
  takenAt: string;
}

/**
 * TIER THREE — one named wallet inside a holder: its own number, its own name,
 * its own balance (the founder's two-tier ruling of 1 August 2026).
 */
export interface Aer360WalletView {
  id: string;
  walletNumber: string;
  name: string;
  /**
   * The wallet's REPORTING-CURRENCY SUBTOTAL: the sum of column two across the
   * pairs below. Null when this wallet has never been read — never a zero
   * standing in for an unknown.
   */
  holdingBaseMinor: string | null;
  asOf: string | null;
  /** Why there is no figure, when there is none: a gap that says what it is. */
  absence: string | null;
  /** One two-column pair per asset held (see WalletHoldingView). */
  holdings: WalletHoldingView[];
  /**
   * WHERE THE LATEST CLOSE COULD NOT READ THIS WALLET IN FULL (Spec
   * AER360-SAID-1, group 2): the sum of what it did read, with the label it is
   * never shown without. `holdingBaseMinor` is then NULL, so no reader of this
   * answer can show the part as the wallet's whole. Absent or null on a wallet
   * that was read in full, whose figure is plain.
   */
  readInPart?: ReadInPart | null;
}

/**
 * TIER TWO — a wallet holder, as the rail lists it and the reconciliation
 * opens it. The holder carries the hierarchy attachment and the level; its
 * named wallets are beneath.
 */
export interface Aer360HolderView {
  id: string;
  aapOrgId: string;
  name: string;
  category: string | null;
  /** Depth on the hierarchy path, +1: the anchor node is level 1 (§3, §8). */
  level: number;
  /** The holder's total: the sum of its named wallets. Null when none was read. */
  holdingBaseMinor: string | null;
  asOf: string | null;
  /** The rail's whisper: what this holder spent in the last 24 hours. */
  last24hSpendBaseMinor: string;
  wallets: Aer360WalletView[];
  /** Named wallets with no reading yet. Counted, so the sum can be checked. */
  unreadWalletCount: number;
  /**
   * WHERE THE LATEST CLOSE COULD NOT READ ONE OF THIS HOLDER'S WALLETS IN FULL
   * (Spec AER360-SAID-1, group 2): the sum of what it did read of the holder's
   * wallets, how many of them could not be read in full, and the label.
   * `holdingBaseMinor` is then NULL. Absent or null on a holder whose wallets
   * were all read, whose figure is plain: the label goes where the gap is.
   */
  readInPart?: ReadInPart | null;
}

/**
 * THE ONE NUMBER WHERE THE LATEST CLOSE DID NOT READ EVERYTHING (Spec
 * AER360-SAID-1, group 2): the total of what was read, in the one shape that
 * carries its label, with the moment and what it speaks for. It stands in the
 * answer IN PLACE OF `aggregate`, which is then null.
 */
export interface AggregateReadInPart {
  read: ReadInPart;
  asOf: string;
  /** How many holders the figure of what was read speaks for. */
  holderCount: number;
  /** And how many named wallets beneath them the close read, in full or in part. */
  walletCount: number;
}

/** One figure of the spend row (§11), with the period before it for the cue. */
export interface Aer360SpendPeriodView {
  key: string;
  /**
   * The standing three, and `chosen` for the one figure a reader's own period
   * answers (spec 78, count 1).
   */
  kind: 'day' | 'week' | 'month' | 'chosen';
  /**
   * The civil date the period starts on, IN THE READER'S OWN ZONE (spec 78,
   * count 1). A week starts on its Monday. It was UTC's date until the reviewer
   * observed that every other reporting road on this surface cuts at the
   * reader's midnight and this one did not.
   */
  periodStart: string;
  /**
   * The server's own words for a period the reader chose. Null for the standing
   * keys, whose names the screen has always spoken for itself.
   */
  label: string | null;
  amountBaseMinor: string;
  paymentCount: number;
  /**
   * The equivalent figure for the period before. Read from the register over the
   * reader's own windows, so it is a measured figure and a zero in it means
   * nothing was paid rather than nothing was kept.
   */
  previousAmountBaseMinor: string | null;
  previousPeriodStart: string | null;
}

/**
 * Spend this consolidation could not attribute to any holder: settled payments
 * whose source account matches no holder's custody address. Reported rather
 * than folded in silently — a spend row that quietly omits money is worse than
 * one that says what it could not place.
 */
export interface Aer360UnattributedSpendView {
  amountBaseMinor: string;
  paymentCount: number;
}

/**
 * HOW MUCH HAS BEEN PAID (§11; spec 78, count 1) — the spend row.
 *
 * Carried on the dashboard as the standing row, and answered on its own road
 * (`GET /v1/aer360/spend`) for any period a reader picks. Every boundary behind
 * these figures is cut at midnight in `timeZone`, which the answer names so a
 * reader can see which clock they are reading.
 */
export interface Aer360SpendRowView {
  periods: Aer360SpendPeriodView[];
  unattributed: Aer360UnattributedSpendView | null;
  /** When the register was read for these figures. */
  computedAt: string | null;
  /** The IANA zone every boundary above was cut at midnight in. */
  timeZone: string;
  /** False when that zone is the UTC fallback because no session named one. */
  timeZoneKnown: boolean;
}

/** The spend row on its own road, with the period it answered stated back. */
export interface Aer360SpendAnswerView extends Aer360SpendRowView {
  /** The period the reader chose. Null where they named none and got the row. */
  period: ReportPeriodView | null;
  baseCurrency: string;
  display: Aer360DisplayLens;
}

/** The dashboard payload: the one number, the spend row, the chart, the rail. */
export interface Aer360OverviewView {
  baseCurrency: string;
  baseDecimals: number;
  /**
   * WHICH REALM EVERY FIGURE IN THIS VIEW BELONGS TO (spec 03, ruling 4). It is
   * on the view rather than inferred from the workspace because the view is
   * what a screen renders and what an export carries: the figure and the
   * statement of which world it came from travel together, so a number can
   * never be read — or archived, or pasted into a board pack — without it.
   */
  realm: Realm;
  /**
   * The one number — null when nothing has been read yet (§10.4), AND NULL
   * WHERE THE LATEST CLOSE DID NOT READ EVERYTHING IN THIS READER'S SIGHT: a
   * plain figure here is always the whole. The total of what was read is then
   * in `aggregateReadInPart`, with its label.
   */
  aggregate: AsOfAggregate | null;
  /**
   * Why there is no plain aggregate, when there is none. Plain language, from
   * the server. Where `aggregateReadInPart` stands, this says that the total
   * shown is of what was read and is not the whole.
   */
  aggregateAbsence: string | null;
  /**
   * THE TOTAL OF WHAT WAS READ, WITH ITS LABEL (Spec AER360-SAID-1, group 2),
   * where the latest close could not read a wallet in this reader's sight in
   * full. Absent or null where the close read everything, and where no close
   * has completed.
   */
  aggregateReadInPart?: AggregateReadInPart | null;
  /** Every holder the viewer can see, read or not. */
  totalHolderCount: number;
  /** Every named wallet beneath them. */
  totalWalletCount: number;
  spend: Aer360SpendRowView;
  /** The aggregate's history, and each asset's, from snapshots (§11). */
  fluctuation: {
    granularity: 'daily';
    from: string;
    to: string;
    series: Array<{
      key: string;
      label: string;
      points: Array<{ date: string; amountBaseMinor: string }>;
    }>;
    /**
     * THE DAYS WHOSE CLOSE DID NOT READ EVERY WALLET, WHERE THE ANSWER CAN SAY
     * WHAT WAS READ (Spec AER360-SAID-1, group 2): each with the total of what
     * was read and its label. Such a day is in no series above, so no line of
     * the chart draws a part as the whole; the chart and its table show it
     * apart, with its label. Today this is the latest close's day alone: an
     * earlier such day is still left out of the series and is not named here
     * (the specification's record says why).
     */
    daysReadInPart?: Array<{ date: string; read: ReadInPart }>;
  };
  /** The rail: HOLDERS, highest value first, so the eye and the ear meet the same order. */
  holders: Aer360HolderView[];
  rateSource: string;
  /**
   * The configured hierarchy source ('aap' | 'fixture' | 'none'). 'none' means
   * the company's hierarchy is not connected: emptiness is then an unconnected
   * machine, not an unlucky read, and the empty states say which (founder tour,
   * 1 Aug 2026).
   */
  hierarchySource: string;
  /** When the discovery walk last refreshed the holder list. */
  holdersRefreshedAt: string | null;
  display: Aer360DisplayLens;
}

/**
 * The child view behind the one number (§11): "the one number at the top, and
 * beneath it the exact rows that sum to it — nothing hidden, nothing that
 * doesn't add up".
 */
export interface Aer360ReconciliationView {
  baseCurrency: string;
  baseDecimals: number;
  /** Which realm the rows behind the one number belong to (spec 03). */
  realm: Realm;
  aggregate: AsOfAggregate | null;
  aggregateAbsence: string | null;
  /**
   * The three-tier ledger: company at the top, then holders highest value to
   * lowest, each opening onto its named wallets. Holders never read sort last.
   */
  rows: Aer360HolderView[];
  /** Named wallets with no reading yet: counted, so the sum can be checked. */
  unreadWalletCount: number;
  rateSource: string;
  display: Aer360DisplayLens;
}

/** What one refresh of the pipeline did (§10). Every step reports, none guesses. */
export interface Aer360RefreshView {
  discovery: {
    holdersDiscovered: number;
    holdersUpdated: number;
    holdersRemoved: number;
    walletsDiscovered: number;
    walletsRemoved: number;
    source: string;
  };
  holdings: {
    taken: number;
    /** Never silently dropped: what could not be read, and why, by name. */
    skipped: Array<{ holder: string; wallet: string; asset: string; reason: string }>;
    source: string;
  };
  spend: { rowsWritten: number; paymentsFolded: number; unattributedPayments: number };
  refreshedAt: string;
}

/** THE WALLETS VIEW (§11c, founder's ruling of 1 August, night): a QUERY, not
 * a census. The two-fact headline, then the answer — which states its own
 * count and sum before its rows. Every row remains a door. */
export interface Aer360WalletsAnswer {
  closeDate: string;
  asOf: string;
  totalBaseMinor: string;
  walletCount: number;
  matchCount: number;
  matchTotalBaseMinor: string;
  /** Present when a movement window was asked: NET totals by close subtraction. */
  movement?: {
    fromCloseDate: string;
    toCloseDate: string;
    totalInBaseMinor: string;
    totalOutBaseMinor: string;
    unpricedMoveCount: number;
    /**
     * WHERE THE WINDOW WAS CUT, IN THE VIEWER'S OWN ZONE (spec 61, count 3).
     *
     * The window used to be counted back from the latest close's own UTC date,
     * which made "the last seven days" a different seven days for a reader in
     * London and a reader in Sydney while telling them both the same thing. It
     * is now counted back from the reader's OWN midnight, and this names the
     * boundary that was cut so nobody has to infer it from the close dates.
     *
     * Optional so a browser holding this bundle still renders an answer from a
     * server that does not carry it yet.
     */
    boundaryLabel?: string;
    zoneSentence?: string;
    basis?: string;
    /**
     * THE SAME MOVEMENT, IN ITS FIVE PARTS (spec 78, count 3).
     *
     * The reviewer: "The movement answer also attempts to provide an answer of
     * what was transferred in and transferred out — net movement by comparing
     * the two closes, not gross flows… The movement would ideally show the five
     * component parts the same way in consolidations and wallets."
     *
     * `totalInBaseMinor` and `totalOutBaseMinor` above are what they have always
     * been and are labelled as what they are: the two halves of a NET close-to-
     * close delta, never flows. This is the decomposition he asked for, in the
     * same shape and vocabulary the consolidation's period answer states — the
     * four transaction parts at the values locked when the money moved, over
     * exactly the interval the two closes span, and the fifth as the remainder.
     *
     * Optional so a browser holding this bundle still renders an answer from a
     * server that does not carry it yet.
     */
    inFive?: MovementInFiveView;
  };
  /**
   * MOVED TODAY, IN THE VIEWER'S OWN ZONE (spec 61, count 3).
   *
   * The AEREDIUM CFO asked for "Moved today" to be offered rather than only a
   * rolling window that "may be a period extending over 2 different calendar
   * days". Today has no nightly close to difference, so this figure is read from
   * the movements themselves and says so in `basis` — a different basis from the
   * `movement` above, stated rather than left to look the same.
   */
  todayMovement?: {
    from: string;
    to: string;
    label: string;
    zoneSentence: string;
    basis: string;
    totalInBaseMinor: string;
    totalOutBaseMinor: string;
    /** Movements the record holds by quantity and cannot value. Never a zero. */
    unvaluedMoveCount: number;
  };
  matches: Array<{
    walletId: string;
    walletNumber: string;
    walletName: string;
    holderId: string;
    holderName: string;
    holdingBaseMinor: string | null;
    assetCount: number;
    unpricedCount: number;
    movementInBaseMinor?: string;
    movementOutBaseMinor?: string;
    unpricedMoveCount?: number;
    holdings: WalletHoldingView[];
  }>;
  holders: Array<{ id: string; name: string }>;
  assets: string[];
  /**
   * WHAT THIS ANSWER'S OWN CLOSE DID NOT READ (Spec AER360-LOWS-1; security
   * reading of pull request 181, finding 1). The figures above are the
   * close's sum of what was recorded and no more; this says, for that very
   * close and from the same reading of the database, whether the total was
   * read in part and which wallets were not read in full. The Wallets page
   * takes its labels from here and from no second answer.
   *
   * OPTIONAL ON THE WIRE, AND ITS ABSENCE IS NOT AN ANSWER: a reader handed
   * an answer without it does not know whether the close read everything,
   * and says that; it never shows a figure as whole for want of it.
   */
  closeGaps?: WalletsCloseGapsView;
}

/**
 * The statement of what a close did not read, as the Wallets answer carries
 * it beside that close's figures (Spec AER360-LOWS-1).
 */
export interface WalletsCloseGapsView {
  /** The night of the close this is said of: the answer's own `closeDate`, said again so that the two are held together. */
  closeDate: string;
  /**
   * The answer's total, with its label, where the close could not read
   * something in this reader's sight: how many wallets, or a count of null
   * where the close does not say which. NULL, SAID OUTRIGHT, where the close
   * read everything in this reader's sight: then every figure is whole.
   */
  total: ReadInPart | null;
  /**
   * The wallets in this reader's sight that the close did not read in full,
   * by id: a wallet not read at all, its bitcoin alone, or one network of it.
   * A wallet of which nothing was read is named here and has no row among
   * `matches`. Empty where `total` is null. Where `total` counts null, the
   * close does not say which wallets it missed, and no figure of it is whole
   * whatever is named here.
   */
  walletsNotReadInFull: string[];
}

/**
 * ─── HOLDINGS BY NETWORK AND ASSET (Spec AER360-HOLD-1) ──────────────────────
 *
 * The owner, 10 December 2026: "Insofar as the networks, they need to display
 * the currency of the networks overall for the general view, but also they can
 * be broken down by wallets and amounts. Example on Bitcoin: you can have 500
 * Bitcoins, and those 500 Bitcoins are, let's say, in 10 wallets. You can drill
 * down and see which wallets have what."
 *
 * One line for each asset on each network, read from the latest complete close
 * and summed inside the ledger read from what the caller may see. Each line
 * carries the wallets behind it. A FIGURE THAT IS NOT KNOWN IS NULL, never a
 * zero: a line gives a total only where every balance behind it was read, and
 * a worth only where every one of them was priced.
 */

/** The heading the estate's own wallets stand under. Further headings come with later specs. */
export const HOLDINGS_OF_THIS_ESTATE = 'Wallets of this estate';

/**
 * The heading the external wallets stand under (Spec AER360-EXT-1): wallets
 * the estate does not hold the key of, shown apart from its own. NO FIGURE
 * ADDS THE TWO HEADINGS TOGETHER, anywhere.
 */
export const HOLDINGS_EXTERNAL_WALLETS = 'External wallets';

/**
 * WHAT IS SAID UNDER THAT HEADING, ALWAYS (Spec AER360-EXT-1), in the answer
 * and on the page: whose keys these are not, what AER 360 does and can never
 * do with them, that nobody has proven who controls them, and that they are
 * counted in no total of the estate.
 */
export const HOLDINGS_EXTERNAL_WALLETS_STATEMENT =
  'AER 360 does not hold the keys of these wallets. It reads them and can never pay from them. ' +
  'Nobody has proven to AER 360 who controls them. They are counted in no total of this estate.';

/** One wallet under a line. */
export interface HoldingsWalletView {
  walletId: string;
  /** The wallet's number in the estate's register. Empty for an external wallet, which has none. */
  walletNumber: string;
  name: string;
  /** The holder the wallet stands under. Empty for an external wallet, which stands under none. */
  holderName: string;
  /**
   * AN EXTERNAL WALLET'S ADDRESS, IN FULL (Spec AER360-EXT-1), in a field of
   * its own: plain text, never a link. Absent on a wallet of the estate's own,
   * which is named by its number and its holder.
   */
  address?: string;
  /** In the asset's own smallest unit. Null where this wallet's balance could not be read. */
  amountMinor: string | null;
  /** Its worth in the book's currency. Null where the balance was not read, or was read and not priced. */
  worthBaseMinor: string | null;
  /** Why the balance could not be read, in the close's own words. Null where it was read. */
  unread: string | null;
  /** Why an amount that was read carries no worth. Null where it carries one, and where nothing was read. */
  unpricedReason: string | null;
}

/** One asset on one network. */
export interface HoldingsLineView {
  /** Stable for the page: the network's id and the asset. */
  key: string;
  /** The network's id, as the record names it. */
  network: string;
  /** The network's name, as every page says it. */
  networkName: string;
  /**
   * The asset. Null on a line that stands only because a wallet on this network
   * could not be read: what it holds there is not known, so no asset is named.
   */
  asset: string | null;
  /** The decimals of the asset's own unit; null where they are not known, and the amount is then in its smallest units. */
  assetDecimals: number | null;
  /** The sum of the wallets' amounts, to the last unit. Null where a balance behind this line could not be read. */
  totalMinor: string | null;
  /** The sum of the wallets' worth. Null where there is no total, or where an amount behind it was not priced. */
  worthBaseMinor: string | null;
  /** How many wallets behind this line could not be read. */
  unreadWalletCount: number;
  /** Why a line with a total carries no worth. Null otherwise. */
  unpricedReason: string | null;
  /** The wallets behind the line, largest first; those not read last. */
  wallets: HoldingsWalletView[];
}

/** The lines under one heading. */
export interface HoldingsGroupView {
  /** Stable for the page. `estate` is the estate's own wallets; `external` is the external wallets. */
  key: string;
  heading: string;
  /**
   * What the page says under the heading, always, before its lines (Spec
   * AER360-EXT-1). Absent under the estate's own wallets, which need none.
   */
  statement?: string;
  /** Largest worth first; a line with no worth after those with one, and a line with no total last. */
  lines: HoldingsLineView[];
}

/** The Holdings page's whole answer (`GET /v1/aer360/holdings`). */
export interface Aer360HoldingsView {
  baseCurrency: string;
  baseDecimals: number;
  /** Which realm every figure belongs to (spec 03). */
  realm: Realm;
  /** The close these figures were read at. Null where no close has completed. */
  closeDate: string | null;
  /** The moment that close is as of. Null where no close has completed. */
  asOf: string | null;
  /** Why there is nothing to show, where no close has completed. */
  absence: string | null;
  /**
   * True where the close could not read wallets that it did not name, or named
   * one this estate's register no longer holds under that name. Which lines
   * they stand behind is then not known, and no line gives a total.
   */
  unreadNotPlaced: boolean;
  groups: HoldingsGroupView[];
  /**
   * WHAT THE ESTATE HOLDS AT ITS CONNECTIONS (Spec AER360-CONNECT-1), under
   * its own heading beside the groups above. It is no group of the close: it
   * is read from each connection when the page is opened, it stands on no
   * network and under no wallet, and nothing of it is in any figure above.
   * The page's read always gives it; the page's file does not carry it.
   */
  atConnections?: HoldingsAtConnectionsView;
  display: Aer360DisplayLens;
}

/**
 * ─── EXTERNAL WALLETS (Spec AER360-EXT-1) ────────────────────────────────────
 *
 * The owner, 10 December 2026: "a wallet issued by the system is internal; any
 * other wallet is external." An external wallet is an address, its network and
 * a name, of a wallet the estate does not hold the key of. AER 360 reads it at
 * the nightly close and can never pay from it. Until the proof by a signed
 * message is built, nobody has proven to AER 360 who controls one, and every
 * place that shows one says so.
 */

/** What an external wallet is, in the one sentence its page says. */
export const EXTERNAL_WALLET_IS =
  'An external wallet is a wallet this estate does not hold the key of, which AER 360 reads and can never pay from.';

/**
 * What is said of who controls an external wallet, wherever one is shown,
 * WHILE NO PROOF OF IT STANDS. (Spec AER360-EXT-3) Until the proof by a signed
 * message was built this was said of every external wallet. It is still said
 * of every one that has no proof; one that has is said to be proven, on its
 * date, by a signed message, and by whom the proof was brought
 * (`externalWalletControlProvenSaid`).
 */
export const EXTERNAL_WALLET_CONTROL_NOT_PROVEN = 'Nobody has proven to AER 360 who controls it.';

/**
 * THE DAY OF A PROOF, AS EVERY SENTENCE SAYS IT (Spec AER360-EXT-3): the day,
 * the month in full and the year, of the UTC day, in the one spelling every
 * machine gives (`en-AU`, as `when.ts` fixes it). A sentence of the server's
 * is read by people in many zones, so the day is the record's own, and the
 * sentence says "(UTC)" beside it.
 */
export function proofDay(at: string | Date): string {
  const when = at instanceof Date ? at : new Date(at);
  if (Number.isNaN(when.getTime())) return String(at);
  return when.toLocaleDateString('en-AU', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
}

/**
 * WHAT A PROOF IS AND IS NOT, in one sentence, wherever a proven wallet is
 * shown (Spec AER360-EXT-3): a fact of its date.
 */
export const EXTERNAL_WALLET_PROOF_IS_OF_ITS_DATE =
  'A proof says that the holder of the wallet’s key signed on that date, and nothing about any later day.';

/**
 * WHAT IS SAID OF WHO CONTROLS AN EXTERNAL WALLET THAT HAS BEEN PROVEN (Spec
 * AER360-EXT-3), in place of `EXTERNAL_WALLET_CONTROL_NOT_PROVEN`: that
 * control was proven on that date, by a signed message, and by whom the proof
 * was brought; and that it is a fact of that date.
 */
export function externalWalletControlProvenSaid(args: { provenAt: string | Date; broughtBy: string }): string {
  return (
    `Control of it was proven on ${proofDay(args.provenAt)} (UTC), by a signed message, and the proof was brought by ${args.broughtBy}. ` +
    'That says the holder of its key signed on that date, and nothing about any later day.'
  );
}

/**
 * HOW A MESSAGE IS SIGNED AND WHAT IS BROUGHT BACK (Spec AER360-EXT-3), said
 * beside every message that waits: the wallet's own key, the wallet's own
 * software, the signature alone, and never a key.
 */
export const EXTERNAL_WALLET_PROOF_HOW =
  'Sign this message exactly as it is written, with this wallet’s own key, in the wallet’s own software, and bring back the signature alone. ' +
  // (The security reading of pull request 185, finding 7) It ended "and refuses one." A key is known by its shape, and
  // not every way of writing one down can be known, so the sentence promises what is so and no more.
  'Never enter a private key or a recovery phrase here: AER 360 never asks for one, and refuses one wherever it recognises it.';

/** What asking for a message does and does not do, said beside the control that asks (Spec AER360-EXT-3). */
export const EXTERNAL_WALLET_PROOF_ASKING_SAID =
  'Asking gives a short message made for this one asking. It proves nothing by itself, and it waits until it is signed; asking again replaces it.';

/** Every mark a reader takes for a double quotation mark, straight, curled, angled, primed or wide. */
const DOUBLE_QUOTATION_MARKS = /["\u201C\u201D\u201E\u201F\u00AB\u00BB\u2033\u2034\u2057\u2036\u2037\u301D\u301E\u301F\uFF02]/g;
/** Two or more single marks side by side, which read as one double mark. */
const SINGLE_QUOTATION_MARKS_TOGETHER = /['\u2018\u2019\u201A\u201B\u2032\u2035\u0060\u00B4\uFF07\u2039\u203A]{2,}/g;

/**
 * A PERSON'S OWN NAME OF A THING, SET INSIDE A SENTENCE OF AER 360'S THAT
 * ATTESTS SOMETHING (the security reading of pull request 185, finding 1).
 *
 * An external wallet's name is up to sixty characters of a person's own
 * words, quotation marks among them. Set as it is between the quotation
 * marks of a sentence that says a wallet was proven, a name could close
 * those marks itself and go on in words that read as AER 360's statement
 * about ANOTHER wallet. So where a name stands inside such a sentence it is
 * set between the sentence's own marks, and every double quotation mark
 * inside it is written as a single one, with single marks side by side
 * written as one: nothing inside the name reads as the end of the name. The
 * name itself is kept as it was given, and is shown as it was given wherever
 * it stands alone.
 */
export function namedInASentence(name: string): string {
  return `“${name.replace(DOUBLE_QUOTATION_MARKS, '’').replace(SINGLE_QUOTATION_MARKS_TOGETHER, '’')}”`;
}

/**
 * WHAT IS SAID UNDER THE EXTERNAL WALLETS' HEADING ON HOLDINGS (Spec
 * AER360-EXT-3), in place of the one statement where a wallet under it has
 * been proven. With none proven it is `HOLDINGS_EXTERNAL_WALLETS_STATEMENT`,
 * to the letter. With some proven, each is named with its date and who
 * brought the proof, and of the rest it is said, as before, that nobody has
 * proven who controls them.
 */
export function holdingsExternalWalletsStatement(
  wallets: ReadonlyArray<{ name: string; proof: { provenAt: string | Date; broughtBy: string } | null }>,
): string {
  const proven = wallets.filter((wallet) => wallet.proof !== null);
  if (proven.length === 0) return HOLDINGS_EXTERNAL_WALLETS_STATEMENT;
  const others = wallets.length - proven.length;
  // (The security reading of pull request 185, finding 1) The name is a person's own words, set here inside a
  // sentence that attests: it is set between this sentence's own quotation marks and can hold none of its own
  // (`namedInASentence`), so no name can be worded to close them and read as a statement about another wallet.
  const each = proven
    .map((wallet) => `Control of ${namedInASentence(wallet.name)} was proven on ${proofDay(wallet.proof!.provenAt)} (UTC), by a signed message, and the proof was brought by ${wallet.proof!.broughtBy}.`)
    .join(' ');
  const rest =
    others === 0 ? '' : others === 1 ? ' Nobody has proven to AER 360 who controls the other.' : ' Nobody has proven to AER 360 who controls the others.';
  return (
    'AER 360 does not hold the keys of these wallets. It reads them and can never pay from them. ' +
    `${each}${rest} ${EXTERNAL_WALLET_PROOF_IS_OF_ITS_DATE} They are counted in no total of this estate.`
  );
}

/** What is said of an external wallet no close has read yet. */
export const EXTERNAL_WALLET_NOT_READ_YET = 'Not read yet. It is read at the next close.';

/**
 * WHAT IS SAID OF A ROW OF THE REGISTER WHOSE ADDRESS HAS SINCE BECOME ONE OF
 * THE ESTATE'S OWN (the security reading of `ff76058`, finding 2), in place of
 * what is said of who controls an external wallet. An address is refused at
 * the door where it is the estate's own; one that becomes the estate's own
 * after it was added still stands in the register until a person removes it,
 * and from that moment it is read no more as an external wallet and is under
 * no heading of Holdings as one. Its row says so, in this sentence.
 */
export const EXTERNAL_WALLET_NOW_OWN =
  'This address is now one of this estate’s own wallets, so AER 360 no longer reads it as an external wallet or shows it as one on Holdings. ' +
  'It stays in this register until it is removed.';

/** One balance of an external wallet, as a close read it. */
export interface ExternalWalletBalanceView {
  asset: string;
  /** The decimals of the asset's own unit; null where they are not known, and the amount is then in its smallest units. */
  assetDecimals: number | null;
  /** In the asset's own smallest unit. */
  amountMinor: string;
  /** Its worth in the book's currency. Null where the amount was read and not priced. */
  worthBaseMinor: string | null;
  /** Why an amount carries no worth. Null where it carries one. */
  unpricedReason: string | null;
}

/** What one close said of one external wallet. */
export interface ExternalWalletReadingView {
  /** The close it was read at. */
  closeDate: string;
  /**
   * Why its network could not be read at that close, in the close's own words:
   * the network, the refusal's code and its cause. Null where it was read.
   * NOT READ IS NOT ZERO: where this is not null there is no balance.
   */
  notRead: string | null;
  /** What was read. Empty where the network could not be read. */
  balances: ExternalWalletBalanceView[];
}

/** One external wallet that stands in the estate's register. */
export interface ExternalWalletView {
  id: string;
  /** The network's id, as the record names it. */
  network: string;
  /** The network's name, as every page says it. */
  networkName: string;
  /** In full, as the register keeps it. Plain text: never a link. */
  address: string;
  /** A person's own words. Plain text. */
  name: string;
  /** Who added it, by the name the record holds for their sign-in. */
  addedBy: string;
  addedAt: string;
  /** The last close it was read at, and what that reading said. Null where it has not been read yet. */
  lastReading: ExternalWalletReadingView | null;
  /**
   * What the page says of this row where its address has since become one of
   * the estate's own wallets (`EXTERNAL_WALLET_NOW_OWN`), in the server's
   * words. Null where it has not, which is every row but such a one. A row
   * that carries it still stands and can be removed; it is read no more and
   * is under no heading of Holdings.
   */
  nowOwn: string | null;
  /**
   * WHAT IS SAID OF WHO CONTROLS IT (Spec AER360-EXT-3), in the server's
   * sentence: that nobody has proven it (`EXTERNAL_WALLET_CONTROL_NOT_PROVEN`),
   * or that control was proven on that date, by a signed message, and by whom
   * the proof was brought. The page says it as it came, in the row's "Who
   * controls it" cell, but on a row that carries `nowOwn`.
   */
  control: string;
  /** The newest proof of it. Null where nobody has proven it. */
  proof: ExternalWalletProofView | null;
  /** The message that waits to be signed for it. Null where none waits. */
  proofAsking: ExternalWalletProofAskingView | null;
  /**
   * Why this wallet cannot be proven by a signed message, in the server's
   * sentence: its address is not controlled by one key, or AER 360 cannot
   * check that network's signatures or that form of address. Null where it
   * can. The page then offers no message and says this.
   */
  cannotBeProven: string | null;
  /**
   * How its address stands in the payees' register (Spec AER360-EXT-3, group
   * 2). Null where the address is no payee's. Read from the payees' own
   * tables; nothing of them is changed by this read.
   */
  payee: ExternalWalletPayeeView | null;
}

/**
 * ─── AN EXTERNAL WALLET PUT FORWARD AS A PAYEE (Spec AER360-EXT-3, group 2) ──
 *
 * From an external wallet's row a person who may propose a payee's address
 * can put that wallet forward as a payee: ONE press, which makes an ordinary
 * proposal on the payees' own road. BEING REGISTERED, OR PROVEN, APPROVES
 * NOTHING AND SHORTENS NOTHING: the address is proposed and approved under
 * the estate's charter exactly as any address is.
 */

/** What the press does and does not do, said beside the control that makes it. */
export const EXTERNAL_WALLET_PUT_FORWARD_SAID =
  'Putting one forward makes an ordinary proposal on the Payees page, where it is sent for approval and approved under this estate’s charter as any address is. ' +
  'Being in this register, or proven, approves nothing and shortens nothing.';

/**
 * THE MARK OF AN ADDRESS THAT WAS PUT FORWARD FROM THE REGISTER OF EXTERNAL
 * WALLETS, AS THE PAYEES' REGISTER SAYS IT BESIDE THAT ADDRESS (the security
 * reading of pull request 185, finding 1).
 *
 * As first built the press said this in the payee's NAME ("… (this estate's
 * own external wallet; control proven on …)"), under a label and in the
 * payee's references. All three are fields any person who may propose a
 * payee can type by hand, for any address, so the people who approve could
 * not tell a real press from a hand-written request. THE MARK IS NOW IN NO
 * TEXT A PERSON CAN TYPE: the press records which address it proposed, from
 * which wallet, and which proof stood (`external_wallet_put_forwards`), and
 * the payees' read says this sentence from that record, beside the address
 * and apart from the payee's name. A payee's name is its proposer's own
 * words and is believed for nothing.
 *
 * WHAT THE SENTENCE SAYS, AND NO MORE THAN IS SO. That the address was put
 * forward from the estate's register of external wallets, under which name
 * it was added there and BY WHOM, who put it forward and when, and how its
 * proof stood on that day, with WHO BROUGHT the proof. It does not call the
 * address "this estate's own": a wallet is in the register by one person's
 * act, and a proof is brought by one person with a key that person could
 * have a message signed by. So each is said with the name of the person
 * whose act it was, and the sentence ends by saying that none of the three
 * approves the address. EVERY PART IS A FACT OF ITS DATE.
 */
export function payeeAddressPutForwardSaid(args: {
  /** The wallet's name in the register of external wallets. */
  walletName: string;
  /** Who added the wallet to that register, by the name the record holds for their sign-in. */
  addedBy: string;
  /** Who pressed, by the name the record holds for their sign-in. */
  putForwardBy: string;
  putForwardAt: string | Date;
  /** The proof that stood for the wallet when it was put forward. Null where none did. */
  proof: { provenAt: string | Date; broughtBy: string } | null;
  /** Whether the wallet has since been removed from the register of external wallets. */
  sinceRemoved: boolean;
}): string {
  const day = `${proofDay(args.putForwardAt)} (UTC)`;
  const proof =
    args.proof === null
      ? `On that day nobody had proven to AER 360 who controls it.`
      : `On that day a proof of ${proofDay(args.proof.provenAt)} (UTC) stood for it: ${args.proof.broughtBy} brought a signature made with this address’s key over a message AER 360 gave. ` +
        'That says the holder of that key signed on that date; it says nothing about any later day, and it does not say who holds the key.';
  return (
    `AER 360 wrote this line; nobody typed it. This address was put forward from this estate’s register of external wallets by ${args.putForwardBy}, on ${day}. ` +
    `It is in that register under the name ${namedInASentence(args.walletName)}, added by ${args.addedBy}. ${proof}` +
    `${args.sinceRemoved ? ' It has since been removed from that register.' : ''} ` +
    'Adding a wallet to that register, proving it and putting it forward are each one person’s act, and none of them approves this address.'
  );
}

/** What the Payees page says, once, of the line above and of a payee's name. */
export const PAYEE_PUT_FORWARD_LINE_SAID =
  'Where an address was put forward from this estate’s register of external wallets, AER 360 says so in a line of its own beside the address. ' +
  'Only that line says it. A payee’s name is the words of the person who proposed it, and says nothing AER 360 has checked.';

/** The mark of a payee's address that was put forward from the register of external wallets (`PayeeAddressView.putForward`). */
export interface PayeeAddressPutForwardView {
  /** The external wallet it was put forward from. */
  walletId: string;
  /** That wallet's name in its register, as it was given. */
  walletName: string;
  putForwardAt: string;
  /** `payeeAddressPutForwardSaid`, in the server's words. */
  said: string;
}

/** How an address stands in the payees' register, in words, by the register's own status. */
export function payeeStandingWords(whitelistStatus: string): string {
  switch (whitelistStatus) {
    case 'proposed':
      return 'proposed, and not yet sent for approval';
    case 'pending_promotion':
      return 'waiting for approval';
    case 'whitelisted':
      return 'approved';
    case 'rejected':
      return 'rejected';
    case 'removed':
      return 'removed from the approved list';
    default:
      return 'in a standing this page does not know';
  }
}

/**
 * What an external wallet's row says where its address is a payee's address.
 *
 * THE PAYEE'S NAME IS A PERSON'S OWN WORDS, SET HERE INSIDE A SENTENCE THAT
 * SAYS HOW THE ADDRESS STANDS (Spec AER360-EXT-4, finding 2; the security
 * reading of pull request 185 at `feba7e9d`). In this sentence and the two
 * below it the name stood between the quotation marks exactly as it was
 * given, so a name that held a quotation mark closed them itself and went
 * on in words that read as AER 360's: a payee named
 * `X”, where it stands approved. “Y` made the row of a PROPOSED address say
 * that it stands approved, and this sentence is all the External wallets
 * page shows of the standing. The name is now set as every person's name is
 * set inside a sentence that attests (`namedInASentence`): between the
 * sentence's own marks, with nothing inside it that reads as their end. What
 * follows the closing mark is AER 360's, and is the register's own status.
 * The name itself is answered as it was given, in the row's own field
 * (`ExternalWalletPayeeView.payeeName`), and the status in its own
 * (`whitelistStatus`).
 */
export function externalWalletIsPayeeSaid(args: { payeeName: string; whitelistStatus: string }): string {
  return (
    `This address is in the payees’ register, under the payee ${namedInASentence(args.payeeName)}, where it stands ${payeeStandingWords(args.whitelistStatus)}. ` +
    'What becomes of it there is decided on the Payees page, under this estate’s charter.'
  );
}

/** What the press says where the address is already a payee's: that, and that nothing was added. The name as above (`namedInASentence`). */
export function externalWalletAlreadyPayeeSaid(args: { payeeName: string; whitelistStatus: string }): string {
  return (
    `This address is already a payee’s address: it is in the payees’ register under the payee ${namedInASentence(args.payeeName)}, where it stands ${payeeStandingWords(args.whitelistStatus)}. ` +
    'Nothing was added.'
  );
}

/** What the press says where it made the proposal. The name as above (`namedInASentence`). */
export function externalWalletPutForwardDoneSaid(args: { payeeName: string }): string {
  return (
    `The address was proposed as a payee’s address, under the payee ${namedInASentence(args.payeeName)}. Nothing is approved by that: ` +
    'it is sent for approval and approved on the Payees page, under this estate’s charter, as any address is.'
  );
}

/** How an external wallet's address stands in the payees' register (Spec AER360-EXT-3, group 2). */
export interface ExternalWalletPayeeView {
  payeeId: string;
  payeeName: string;
  /** The payees' register's own status of the address. */
  whitelistStatus: string;
  /** The sentence the row says, in the server's words. */
  said: string;
}

/** What one press of "put forward as a payee" came to (Spec AER360-EXT-3, group 2). */
export interface ExternalWalletPutForwardView {
  walletId: string;
  /** True where the press made a proposal; false where the address was already a payee's and nothing was added. */
  added: boolean;
  said: string;
}

/**
 * ─── THE MOVEMENTS OF AN EXTERNAL WALLET (Spec AER360-EXT-3, group 3) ────────
 *
 * What arrives at an external wallet and what leaves it, in the tokens the
 * estate lists and the network's own coin, read by the doors AER 360 already
 * reads an address's transfers through, and shown on that wallet's own page,
 * newest first. A MOVEMENT OF AN EXTERNAL WALLET IS NEVER A DEPOSIT OF THE
 * ESTATE. Where a movement could not be read the page says for which stretch
 * and why: NOT KNOWN IS NEVER "NOTHING MOVED".
 */

/** What is said on an external wallet's own page, always, above its movements. */
export const EXTERNAL_WALLET_MOVEMENTS_STATEMENT =
  'AER 360 reads this wallet and does not hold it. A movement shown here is no deposit of this estate: it is in none of this estate’s books or totals, ' +
  'it is in neither Arrived nor Spam, and nothing can be done with it from here.';

/** That only the estate's listed tokens and the network's coin are shown. */
export const EXTERNAL_WALLET_MOVEMENTS_ONLY_LISTED =
  'Only the tokens this estate lists and the network’s own coin are shown. A token this estate does not list is not read for an external wallet.';

/** What is said where a wallet's page has no movement to show. Never that nothing moved. */
export const EXTERNAL_WALLET_NO_MOVEMENT_READ =
  'No movement of this wallet has been read. That is what AER 360 has read, and it does not say that nothing moved.';

/** One movement of an external wallet, as it was read. */
export interface ExternalWalletMovementView {
  id: string;
  /** `in`: it arrived at the wallet. `out`: it left it. */
  direction: 'in' | 'out';
  asset: string;
  /** The decimals of the asset's own unit; null where they are not known, and the amount is then in its smallest units. */
  assetDecimals: number | null;
  /** In the asset's own smallest unit. */
  amountMinor: string;
  /** The other address, in full. Null where what was read names none. Plain text: never a link. */
  counterparty: string | null;
  /**
   * WHAT THIS ESTATE'S OWN REGISTERS SAY OF THE OTHER ADDRESS (the security
   * reading of pull request 185, finding 4), in the server's sentence: that
   * it is an approved address of a payee, by the payee's name; that it is
   * one of the estate's own wallets, by its name; or that it is in neither
   * register. Null where the movement names no other address. Anybody can
   * send a listed token from an address of their choosing, so an address is
   * never shown here without what the estate itself knows of it.
   *
   * (Spec AER360-EXT-4, finding 3) EACH IS SAID OF THE MOVEMENT'S OWN
   * NETWORK: the payees' register approves an address by network. Where the
   * address is approved, or recorded as the estate's own, on another network
   * only, the sentence says exactly that, and that the same address can be
   * another party's on this one (`externalWalletCounterpartySaid`).
   */
  counterpartySaid: string | null;
  /**
   * A POSSIBLE IMITATION (the same finding), by the test the Incoming
   * transfers page marks a sender by: the other address is not an approved
   * payee's nor the estate's own, and is shown alike to one that is a
   * payee's or the estate's own. Null where it is none.
   */
  imitation: IncomingTransferImitationView | null;
  /** The transaction, in full. Plain text: never a link. */
  tx: string;
  /** When the block it stands in was mined. */
  at: string;
  blockNumber: number;
}

/**
 * WHAT AN EXTERNAL WALLET'S PAGE SAYS OF THE ADDRESSES ITS MOVEMENTS NAME
 * (the security reading of pull request 185, finding 4), above them, on a
 * network whose movements name another address. A movement is shown
 * whatever its amount and whoever sent it: no figure below which it would be
 * called something else is made here. So the page says what that means.
 */
export const EXTERNAL_WALLET_MOVEMENTS_SENDERS_SAID =
  'Anybody can send a token to this wallet, in any amount, from an address of their choosing, and can choose one that looks like an address you know. ' +
  'An address is no payee’s for being shown here. Never take an address from this page to pay it: pay an approved address of a payee, from the Payees page.';

/**
 * WHAT THE ESTATE'S OWN REGISTERS HOLD OF THE OTHER ADDRESS OF A MOVEMENT,
 * ON THE MOVEMENT'S OWN NETWORK (Spec AER360-EXT-4, finding 3; the security
 * reading of pull request 185 at `feba7e9d`).
 *
 * The payees' register approves an address BY NETWORK, and the estate's rows
 * record its own wallets' addresses by network. The same address on another
 * network is another address: where what stands behind it is a contract, it
 * can be another party's there. As first built the page held the address
 * alone, on any network, so a sender on one network was said to be "an
 * approved address of your payee" where that address was approved on another
 * network only, in AER 360's own sentence. So there are four things to say
 * of an address the registers hold, and no longer two:
 *
 *   `payee`                 an approved address of a payee ON THE MOVEMENT'S
 *                           NETWORK;
 *   `own_wallet`            one of the estate's own wallets, recorded ON THE
 *                           MOVEMENT'S NETWORK;
 *   `payee_elsewhere`       approved on another network only: which networks,
 *                           and for which payee on each;
 *   `own_wallet_elsewhere`  recorded as the estate's own on another network
 *                           only: which; or with no network recorded at all,
 *                           where AER 360 says that it does not know.
 */
export type ExternalWalletCounterpartyKnown =
  | { like: 'payee' | 'own_wallet'; name: string }
  | {
      like: 'payee_elsewhere';
      /** The movement's own network, by its name. */
      network: string;
      /** Each other network the register approves the address on, by its name, with the payee it is approved for there. */
      approvedOn: ReadonlyArray<{ network: string; name: string }>;
    }
  | {
      like: 'own_wallet_elsewhere';
      /** The movement's own network, by its name. */
      network: string;
      /** The estate's name for what holds the address. */
      name: string;
      /** The other networks the estate's rows record the address on, by their names. Empty where they record none. */
      recordedOn: readonly string[];
    };

/**
 * What the estate's own registers say of the other address of a movement, in
 * a sentence. The two sentences of an address held on the movement's own
 * network are to the letter what they were. In the two of an address held on
 * another network only, a person's name stands between the sentence's own
 * marks (`namedInASentence`).
 */
export function externalWalletCounterpartySaid(known: ExternalWalletCounterpartyKnown | null): string {
  if (known === null) return 'This address is in none of this estate’s registers: it is not an approved address of a payee, and not one of this estate’s own wallets.';
  if (known.like === 'payee_elsewhere') {
    const each = known.approvedOn.map((one) => `on ${one.network}, as an address of your payee ${namedInASentence(one.name)}`).join('; ');
    return (
      `This is not an approved address of a payee on ${known.network}. The same address is approved on another network only: ${each}. ` +
      'The payees’ register approves an address network by network, and on another network the same address can be another party’s, so nothing here says that your payee sent this.'
    );
  }
  if (known.like === 'own_wallet_elsewhere') {
    if (known.recordedOn.length === 0) {
      // WHERE AER 360 DOES NOT KNOW, IT SAYS SO: the estate's rows hold the address and record no network for it.
      return (
        `This estate’s records hold this address as your own wallet ${namedInASentence(known.name)} and record no network for it, ` +
        `so AER 360 does not know whether it is this estate’s own on ${known.network}, and nothing here says that your own wallet sent this.`
      );
    }
    return (
      `This estate’s records do not hold this address as one of its own wallets on ${known.network}. ` +
      `They hold it as your own wallet ${namedInASentence(known.name)} on another network only: ${known.recordedOn.join(', ')}. ` +
      'On another network the same address can be another party’s, so nothing here says that your own wallet sent this.'
    );
  }
  return known.like === 'payee' ? `This is an approved address of your payee ${known.name}.` : `This is the address of your own wallet ${known.name}.`;
}

/** What a page of movements says where older ones stand behind it. */
export const EXTERNAL_WALLET_MOVEMENTS_OLDER_SAID = 'Older movements than these were read and are kept. They are on the next page.';

/** An external wallet's own page (`GET /v1/external-wallets/:id/movements`). */
export interface ExternalWalletMovementsView {
  wallet: {
    id: string;
    name: string;
    network: string;
    networkName: string;
    address: string;
    /** What is said of who controls it, as its row of the register says it. */
    control: string;
  };
  /** `EXTERNAL_WALLET_MOVEMENTS_STATEMENT`. */
  statement: string;
  /** `EXTERNAL_WALLET_MOVEMENTS_ONLY_LISTED`, and which tokens and coin that is on this wallet's network. */
  shown: string;
  /**
   * `EXTERNAL_WALLET_MOVEMENTS_SENDERS_SAID`, on a network whose movements
   * name another address. Null where they name none.
   */
  sendersSaid: string | null;
  /** Newest first. At most a page of them. */
  movements: ExternalWalletMovementView[];
  /** Where older movements than these were read and are kept, the sentence that says so. Null otherwise. */
  older: string | null;
  /**
   * THE NEXT PAGE (the security reading of pull request 185, finding 4): the
   * cursor the page of older movements is asked with. Null where this page
   * holds the oldest. As first built there was one page, of the newest, and
   * whoever sent enough transfers pushed every other movement off it.
   */
  nextCursor: string | null;
  /** From when to when this wallet's movements have been read, in a sentence. Null where nothing has been read of it yet. */
  readSaid: string | null;
  /**
   * EVERYTHING THAT WAS NOT READ, each in a sentence that says which stretch
   * or which kind of movement, and why. Never empty of what is so: a wallet
   * no round has come to says that.
   */
  notRead: string[];
}

/** A proof of control of an external wallet (Spec AER360-EXT-3): a fact of its date. */
export interface ExternalWalletProofView {
  provenAt: string;
  /** Who brought the proof, by the name the record holds for their sign-in. */
  provenBy: string;
  /** The message that was signed, to the letter. */
  message: string;
}

/** A message that waits to be signed (Spec AER360-EXT-3). It waits without a time limit; a newer asking replaces it. */
export interface ExternalWalletProofAskingView {
  /** The whole message, to the letter. Plain text: read, copied and signed. */
  message: string;
  askedAt: string;
  /** Who asked for it, by the name the record holds for their sign-in. */
  askedBy: string;
  /** Which form a signature of this wallet's network takes, in words. */
  signatureForm: string;
}

/** One network an external wallet can be added on: one the nightly close reads from an address alone. */
export interface ExternalWalletNetworkView {
  id: string;
  name: string;
  /** Which form that network's addresses take, in words. */
  addressForm: string;
}

/** The External wallets page's whole answer (`GET /v1/external-wallets`). */
export interface ExternalWalletsView {
  /** The wallets standing, oldest first. A removed one is shown nowhere but on the trail. */
  wallets: ExternalWalletView[];
  /** The networks the page offers. A network is chosen, never typed. */
  networks: ExternalWalletNetworkView[];
  /**
   * How many an estate may have standing at one time, as the deployment's
   * setting states it. Null where the setting is not set: the register is
   * then closed on this deployment.
   */
  limit: number | null;
  /** How many more can be added now. Null where the register is closed. */
  room: number | null;
  /** Why nothing can be added on this deployment, in the refusal's own sentence. Null where the register is open. */
  closed: string | null;
  /** Why nothing more can be added, in the refusal's own sentence. Null where there is room, and where the register is closed. */
  full: string | null;
  /** Whether this reader may add and remove: the author's or the approver's role. */
  mayChange: boolean;
  /**
   * Whether this reader may put an external wallet forward as a payee (Spec
   * AER360-EXT-3, group 2): the standing the payees' own road asks of a
   * person who proposes a payee's address.
   */
  mayPropose: boolean;
  /** What a press of "put forward as a payee" came to. Present on the answer of that press and on no other. */
  putForward?: ExternalWalletPutForwardView;
}

/**
 * ─── AT EXCHANGES (Spec AER360-CONNECT-1) ────────────────────────────────────
 *
 * The owner, 10 December 2026: "Connect with other exchanges, centralized
 * exchanges, and wallets. The wallet balance can be visible."
 *
 * For each connection, each asset the provider holds, with its amount as the
 * provider gave it: EXACT DECIMAL TEXT, digit for digit, in no smallest unit
 * of the estate's own. A worth is given only where the asset is one the estate
 * knows and a rate stands; otherwise the asset says, in words, that it is not
 * priced here. A connection that could not be read says so and gives no
 * number. Each connection says when it was read.
 */

/** The heading the balances at connections of the kind `exchange` stand under. */
export const HOLDINGS_AT_EXCHANGES = 'At exchanges';

/** In words, that an amount carries no worth on this page. */
export const NOT_PRICED_HERE = 'Not priced here';

/** One asset a provider holds, under one connection. */
export interface HoldingsConnectionAssetView {
  /** The provider's own code for the asset. */
  code: string;
  /** Exact decimal text, as the provider gave it. */
  total: string;
  /** What is free, where the provider says so. */
  free: string | null;
  /** What is held, where the provider says so. */
  held: string | null;
  /** Its worth in the book's currency, where the estate knows the asset and a rate stands. Null otherwise. */
  worthBaseMinor: string | null;
  /** In words, that it is not priced here. Null where it carries a worth. */
  notPriced: string | null;
}

/** One connection, with what it was read to hold. */
export interface HoldingsConnectionView {
  connectionId: string;
  /** The name the client gave it. */
  name: string;
  /** The provider's own name. */
  providerName: string;
  /** When this was read. */
  readAt: string;
  /** Why it could not be read, in words. Null where it was read; where it is set, `assets` is empty. */
  notRead: string | null;
  assets: HoldingsConnectionAssetView[];
}

/**
 * WHAT THE HEADING SAYS WHERE THE CONNECTIONS COULD NOT BE READ AT ALL (the
 * security reading of pull request 182 at a7fb148, finding 3). The page of
 * the estate's own holdings is answered whatever becomes of the connections:
 * where reading them fails as a whole, everything else of the page is as it
 * is, and this one sentence stands under the heading. It says nothing of
 * why: the cause is the deployment's to read, in its own log.
 */
export const HOLDINGS_AT_CONNECTIONS_NOT_READ =
  'What this estate holds at its connections could not be read just now. Nothing else on this page is changed by that. Open the page again in a moment.';

export interface HoldingsAtConnectionsView {
  heading: string;
  /** The one sentence told to a person who sees part of the estate. Null for a person who sees all of it. */
  withheld: string | null;
  connections: HoldingsConnectionView[];
  /**
   * Set, to `HOLDINGS_AT_CONNECTIONS_NOT_READ`, only where the connections
   * could not be read at all; `connections` is then empty, and that is not a
   * statement that the estate has none. Absent otherwise.
   */
  notRead?: string;
}

/**
 * ─── THE REGISTER, AS THE WALLETS ROOM READS IT (spec 107a, item 4; spec 110) ──
 *
 * Beside the close's answer, whether or not a close has completed: the LIVE
 * count of active wallets in the caller's sight, the rows the estate registered
 * at their birth, and — since spec 110 — THE FOUR GROUPS by the founder's names.
 */

/** One wallet the estate registered at its birth, as the room lists it. */
export interface RegisterWalletView {
  walletId: string;
  walletNumber: string;
  name: string;
  /** The address the row carries; null where it is registered on no chain yet. */
  address: string | null;
  /** True where this row's address is the estate's funding wallet. */
  funding: boolean;
  /** The chains the row carries the address on. */
  chains: string[];
  /** "Fund this account with USDC on base. Gas is bought separately, below." — composed on the server. */
  fundSentence: string;
  /**
   * THE SHAPE OF THIS WALLET'S ROSTER (spec 110, item 5): 1 head office, 2
   * custody, 3 lending; and the client it is held for, null for the estate's
   * own.
   */
  level: WalletLevel;
  beneficiary: string | null;
  /**
   * THE WALLET'S DEPARTMENT (Spec AER360-DEPT-1): the department its principal
   * signer is in now, read and never stored. On a Level 1 reader's register
   * only; null where no principal is on record or the principal is in no
   * department.
   */
  department?: string | null;
  /**
   * THE WALLET'S PRINCIPAL AND SUCCESSOR (Spec AER360-PRINCIPAL-1): on a Level
   * 1 reader's register only, and absent on every other. The principal is null
   * for a wallet born before the principal was recorded (the Policy
   * Interview's chapter asks it); the successor is null where not yet decided.
   */
  principal?: { email: string | null; name: string | null; successorEmail: string | null; successorName: string | null };
  /**
   * THE CLIENT'S SEAT on a lending wallet (spec 110b): the NEWEST seat row's
   * state, and nothing of the person — the name is the wallet's own
   * `beneficiary`, and the email stays on the invitation register, for authors.
   * Null for every level-1 and level-2 wallet, and for a lending wallet nobody
   * has ever been seated on.
   */
  clientSeat: { state: ClientSeatState } | null;
  /**
   * THE CLIENT'S INVITATION to that seat (spec 110b, item 2): the newest
   * `client` invitation minted for this wallet, by its register state, so the
   * card can say *waiting for <name> to accept their seat* while one stands and
   * *no invitation sent yet* where none does. Null for every level-1 and
   * level-2 wallet, and for a lending wallet whose mint never happened.
   */
  clientInvitation: { state: InviteState; expiresAt: string } | null;
  /**
   * WHETHER A PAYMENT MAY LEAVE THIS WALLET (spec 110, item 4): true where the
   * estate holds a `wallet_keys` row for it. The funding wallet's key is on the
   * workspace row, so its own row here reads false and the room pays from it
   * by naming no wallet at all. "Pay from this wallet" appears only where this
   * is true.
   *
   * (Spec AER360-ACTS-1, group 2.) False for a wallet that stands archived,
   * whatever key it holds: no payment may leave it, so no form offers it as
   * the wallet a run leaves from. `archivedSince` then says since when.
   */
  keyed: boolean;
  /** Since when the wallet stands archived (Spec AER360-ACTS-1); absent for a wallet that is not. */
  archivedSince?: string;
}

/**
 * ONE OF THE FOUR GROUPS (spec 110, item 5): the level's name as the founder
 * gave it, how many wallets stand in it within the caller's sight, and — for
 * levels 1 to 3 — what they held at the latest complete close, or null where no
 * close has read them. Level 4 counts the agents' wallets and holds no figure
 * here: its balances are read in the Agent Corner, and `balancesSaid` says so.
 */
export interface RegisterLevelGroupView {
  level: RosterLevel;
  name: string;
  count: number;
  heldBaseMinor: string | null;
  /** The agents' group only: "balances in the Agent Corner". Null for the other three. */
  balancesSaid: string | null;
  /** The agents' group only: the room the balances are read in. */
  route: string | null;
}

export interface RegisterView {
  /** Active wallets of active holders in the caller's sight — the LIVE count, whatever the close read. */
  walletCount: number;
  /** The active born rows in sight, lowest number first. */
  wallets: RegisterWalletView[];
  /** The four groups, in order, by the founder's names. */
  levels: RegisterLevelGroupView[];
}

/**
 * THE PRESS ASKS TWO THINGS (spec 110, item 2), and the passkey binds them.
 *
 * "Whose wallet is this?" — this estate, or a client's name. And, when a client
 * is named, "Does the client sign?" — no (a custody wallet, level 2) or yes (a
 * lending wallet, level 3, then the client's email). Step one and step two of
 * the press both carry these answers, and the digest the passkey signs commits
 * to them: a press whose two halves answer differently is refused.
 */
export interface WalletPressAnswers {
  whose: 'estate' | 'client';
  /** The client's name, where `whose` is `client`. */
  beneficiary?: string | null;
  /** Whether the client signs, where `whose` is `client`. */
  clientSigns?: boolean | null;
  /** The client's email, where the client signs. */
  clientEmail?: string | null;
  /**
   * WHICH NETWORK THE WALLET IS BORN ON (Spec AER360-SOL-114 §3.3): the EVM
   * networks, or Solana. Absent is the press as it was asked before the
   * question existed — the EVM road, the only one there was; the judgment says
   * so in its own words and never invents an answer.
   */
  chain?: 'evm' | 'solana' | null;
}

/**
 * THE WALLET A PAYMENT RUN LEAVES FROM, as the review and the creation answer
 * name it beside the gates (spec 110, item 4). Null is the estate's funding
 * wallet — what a run that names no wallet leaves from.
 */
export interface SetSourceWalletView {
  walletId: string;
  walletNumber: string;
  name: string;
  level: WalletLevel;
  beneficiary: string | null;
  address: string;
}

/**
 * WHAT BECAME OF THE CLIENT'S INVITATION at a lending wallet's birth (spec
 * 110b, item 2), on the press's own answer. The wallet is born either way —
 * the birth is registered BEFORE the estate mints — so the answer says which
 * of three things then happened: the invitation was minted (and whether the
 * email went, as every invitation says); the mint was refused, in the refusing
 * party's words, and the card offers the full press again; or nothing was
 * minted because the wallet already seats its client or already has an
 * invitation standing.
 */
export type ClientInvitationOutcomeView =
  | {
      minted: true;
      inviteId: string;
      /** The one-time link, said here as every mint says it, whether or not the email went. */
      url: string;
      expiresAt: string;
      dispatch: InviteDispatchView;
      planRaised: PlanRaisedView | null;
    }
  | { minted: false; standing: 'seated' | 'invited' }
  | { minted: false; refusal: Refusal };

/**
 * The display lens (§11a as ruled 1 August, v2.1): the base is USD, enforced;
 * what the client chooses is DISPLAY ONLY, translated live against USD at the
 * current rate. The lens travels BESIDE the record — every `*BaseMinor` figure
 * on these views remains USD, untouched — and the client applies it with
 * `applyDisplayRate`, so one stated rate governs the entire surface.
 */
export interface Aer360DisplayLens {
  /** The chosen display currency. May be the base itself. */
  currency: string;
  decimals: number;
  /**
   * USD → display, the freshest within the staleness window. Null when the
   * display IS the base (identity: nothing was looked up, nothing to state)
   * AND when no fresh rate exists — `rateUnavailable` tells the two apart.
   */
  rate: RateAnnotation | null;
  /**
   * True when a non-USD display is chosen but no fresh USD→display rate
   * exists. The surface then falls back to showing USD and says so — a lens
   * without a stated rate is not shown, per the honest-staleness rule (§10.4).
   */
  rateUnavailable: boolean;
}

/**
 * ONE POLICY RE-ISSUED BY THE WIDENING (spec 04, step 4).
 *
 * The re-issue is ADDITIVE: `supersededPolicyEntryId` is the sandbox-era entry,
 * which is NOT deleted and NOT edited — it survives in the register and in AAP's
 * own register beside its successor. `policyEntryId` is the new one, carrying the
 * widened `allowedChains`. Nothing here is a mutation of anything.
 */
export interface TransitPolicyIssueView {
  id: string;
  /** Which of the estate's policies this is: `interview:<id>`. */
  lineage: string;
  /** The wallet account the policy belongs to, by its charter name. */
  accountName: string;
  aapAccountId: string;
  /** The sandbox-era entry. It survives, untouched. */
  supersededPolicyEntryId: string;
  /** The entry the widening issued. */
  policyEntryId: string;
  /** 1 is the entry onboarding wrote; the widening issues 2. */
  version: number;
  /** The widened set: recorded intent + the test set + the granted live set. */
  allowedChains: string[];
  /**
   * The credentials the access platform carried from the superseded entry onto
   * this one, by their UNCHANGED ids. This is what makes the re-issued policy the
   * version IN FORCE rather than merely recorded — and the ids being the same
   * ids is the whole of "same approvers, same passkeys".
   *
   * Empty is legitimate: a policy no credential had been issued against yet.
   */
  reboundCredentialIds: string[];
  issuedAt: string;
}

/**
 * THE TRANSIT RECORD (spec 04). One record per ceremony, and its `status` says
 * exactly where the ceremony stands — which is what makes a partial ceremony
 * resumable rather than lost.
 *
 * Every field that is null is a step that has not happened yet. Nothing here is
 * ever edited: each step STAMPS its own fields once, and a correction is a new
 * record that supersedes this one.
 */
export interface TransitRecordView {
  id: string;
  workspaceId: string;
  status: TransitStatus;
  /** The officer who OPENED the ceremony. Each step's own officer is audited. */
  officer: { subject: string; displayName: string | null };
  /** The spec-06 acceptance report the interview was walked against. */
  acceptanceReportRef: string;
  interviewAt: string;
  interviewNotes: string | null;
  agreementAt: string | null;
  /** The client's named person, as recorded at the agreement. */
  agreementClientPerson: { name: string; email: string } | null;
  /** Every account's policy id and version AT THE AGREEMENT. */
  policyVersions: TransitPolicyVersion[] | null;
  /** The spec-05 journal row this ceremony's step 3 wrote. */
  billingActivationRef: string | null;
  /**
   * Spec 08: the identity verifications the gate ACCEPTED at step 3 — the
   * evidence this transit stood on, by id. Null before step 3.
   */
  kycVerificationRefs: string[] | null;
  widenedAt: string | null;
  /** The live networks as GRANTED, from configuration at the widening. */
  liveChainSet: string[] | null;
  /**
   * STEP 4b (Spec AER360-CAT-16, section 6): the charter's own figures written
   * to the estate's signing entries at the widening, each entry named with the
   * sandbox figure it carried and the charter figure it now carries. Null before
   * the widening, and on a record whose ceremony predates the step.
   */
  ceilingsWritten: TransitCeilingsReceipt | null;
  supersededBy: string | null;
  createdAt: string;
}

/**
 * THE TRANSIT'S RECEIPT FOR THE CHARTER'S FIGURES (Spec AER360-CAT-16, section
 * 6). While an estate stood in the sandbox, every signing entry it drew up
 * carried the sandbox allowance; the widening writes the charter's own figures
 * to them — the company ceiling (C2) and the daily total (C3) onto the estate's
 * own entries, and each wallet account's own figures onto the policy entry
 * re-issued for it — and this is the record of each: the figure it carried,
 * and the figure it now carries. The client does nothing.
 */
export interface TransitCeilingsReceipt {
  /** The receipt's own sentence. */
  said: string;
  /** The estate's own signing entries (aer-accounts and each author entry), written under the estate's key. */
  estate: {
    perPaymentUsd: number;
    perDayUsd: number;
    entries: Array<{
      id: string;
      name: string;
      /** What the entry carried in the sandbox, in whole dollars. */
      carriedPerPaymentUsd: number;
      carriedPerDayUsd: number;
    }>;
    /** Entries that already carried the charter's figures when the widening read them. */
    already: Array<{ id: string; name: string }>;
  };
  /** Each wallet account's re-issued entry, born carrying its own charter's figures. */
  accounts: Array<{
    lineage: string;
    accountName: string;
    policyEntryId: string;
    carriedPerPaymentUsd: number;
    carriedPerDayUsd: number;
    /** The charter's figures, in whole dollars; null where the charter holds none, said in `unwritten`. */
    perPaymentUsd: number | null;
    perDayUsd: number | null;
    unwritten: string[];
  }>;
  at: string;
}

/** One account's policy standing, as recorded at the agreement (step 2). */
export interface TransitPolicyVersion {
  lineage: string;
  accountName: string;
  aapAccountId: string;
  policyEntryId: string;
  version: number;
  /** What the policy allowed at the agreement — the sandbox test set. */
  allowedChains: string[];
}

/**
 * THE RECEIPT of step 4: the record as it now stands, and every policy version
 * the widening issued. Returned by the widening and re-readable afterwards, so
 * the receipt is a fact in the register rather than a message that scrolled past.
 */
export interface TransitReceiptView {
  record: TransitRecordView;
  reissued: TransitPolicyIssueView[];
  /** The realm the estate now writes new rows under. `live` after step 4. */
  realm: Realm;
  /**
   * Spec 08: the estate's identity standing, so "the officer sees verification
   * status inside the transit view" is one read and not two.
   */
  identity: KycStandingView;
}

/* ---------------------------------------------------------------------------
 * AERKYC AT THE TRANSIT GATE (spec 08).
 * ------------------------------------------------------------------------- */

/** One identity verification, as the register holds it. */
export interface KycVerificationView {
  id: string;
  /** `founder` | `company` — the subject the gate requires this row for. */
  subjectRole: KycSubjectRole;
  /** `kyc` for a person, `kyb` for a company. */
  kind: KycKind;
  /** The subject AS THE ESTATE RECORDED THEM (A8's roster, or A1's legal name). */
  subject: KycSubjectIdentity;
  status: KycStatus;
  /** Why a rejection was a rejection. Null on anything else. */
  reasonCode: string | null;
  /** AerKYC's own reference for this check. Opaque on both sides. */
  providerRef: string | null;
  /** The ISO-2 jurisdiction the check was run in, from the estate's A4 answer. */
  jurisdiction: string;
  startedAt: string;
  resolvedAt: string | null;
  /** The validity window the verifier stated. Expiry re-blocks immediately. */
  expiresAt: string | null;
}

/**
 * ONE SUBJECT'S STANDING, computed live from the register.
 *
 * `standing` is the effective word, expiry applied. `verified` is the gate's own
 * question — "does a standing verified row exist for this subject" — and it is
 * NOT simply `standing === 'verified'`: a completed check is not undone by a
 * later re-run that is still pending, or by one that was rejected. Spec 08 asks
 * whether a standing verified row EXISTS, and this is that answer beside the
 * latest row's own word, so a surface can show both without inferring either.
 */
export interface KycSubjectStandingView {
  subjectRole: KycSubjectRole;
  kind: KycKind;
  /** The subject as recorded, when the estate has recorded enough to say. */
  subject: KycSubjectIdentity | null;
  /** Why the subject could not be named, when it could not. */
  unresolvedReason: string | null;
  standing: KycStanding;
  /** THE GATE'S ANSWER for this subject. */
  verified: boolean;
  /** The most recent verification for this subject, if any has been started. */
  latest: KycVerificationView | null;
}

/**
 * THE ESTATE'S IDENTITY STANDING — what the officer sees inside the transit read
 * and what the client sees on their own gate.
 */
export interface KycStandingView {
  /** Who this deployment requires (`TRANSIT_KYC_SUBJECTS`), in a stable order. */
  required: KycSubjectRole[];
  subjects: KycSubjectStandingView[];
  /** True only when every required subject has a standing verified row. */
  verified: boolean;
  /** The required subjects that do not, in the order the gate names them. */
  missing: KycSubjectRole[];
  /**
   * WHAT THE INDUSTRY ON A KYB SUBJECT IS FOR (spec 67, count 1).
   *
   * The industry moved out of the Policy Interview and into the start of the KYB
   * flow, and the founder's decision four puts a law on the record it makes:
   * referenced back FOR IDENTIFICATION ONLY, NEVER POLICY. The sentence rides on
   * the read so that every surface showing the field shows the law beside it, and
   * never writes its own words for it.
   */
  industryIsIdentificationOnly: string;
}

/**
 * THE INVITATION CENTER (spec A2) — one invitation, as the register reports it.
 *
 * WHAT IS ABSENT IS THE CONTRACT: there is no token field, and there never will
 * be one. The raw token is spoken exactly once, in the mint response's `url`, and
 * only its SHA-256 is stored — so a list of invitations cannot carry a working
 * link even by mistake. A type with no field for it is the cheapest way to keep
 * that true across every future surface.
 *
 * `email`, `phone` and `role` are NULLABLE because the operator's CLI has always
 * minted without them and those rows are on the record. The Center itself
 * requires a name, an address and a role at its route.
 */
export type InviteState = 'pending' | 'redeemed' | 'expired' | 'revoked';

export interface InviteRegisterView {
  id: string;
  /** The person's full name, as the inviter typed it. */
  displayName: string;
  email: string | null;
  /** Stored as given: no verification, no SMS (both named non-goals). */
  phone: string | null;
  /** What the inviter ASKED FOR. Never an authority — policy decides powers. */
  role: string | null;
  note: string | null;
  /** Computed from the row, never stored: a stored state drifts past an expiry. */
  state: InviteState;
  /** The credential this invitation enrols, settled at mint (Defect D). */
  credentialId: string | null;
  /**
   * THE LENDING WALLET A CLIENT'S INVITATION SEATS THEM ON (spec 110b). Null on
   * every invitation of the estate's own people.
   */
  walletId: string | null;
  createdAt: string;
  expiresAt: string;
  redeemedAt: string | null;
  revokedAt: string | null;
  revokedByCredentialId: string | null;
  /**
   * WHEN THE INVITATION EMAIL WAS SENT, or null if it never was (spec A2; the
   * founder's ruling of 24 August 2026). Null is not an error: it is the
   * copy-link road — no mail lane on this deployment, or a send that failed —
   * and `dispatchDetail` is the sentence that says which.
   */
  dispatchedAt: string | null;
  /** What became of the email, on success as well as on failure. */
  dispatchDetail: string | null;
  /**
   * THE DEPARTMENT THIS PERSON IS IN NOW (Spec AER360-DEPT-1), on Level 1's
   * read only: absent from the register as any reader below the root receives
   * it, and absent on a client's invitation; null where the person is placed in
   * no department or the estate has not answered the chapter.
   */
  department?: string | null;
  /**
   * THE PLAN WAS RAISED TO HOLD THIS PERSON'S CREDENTIAL (spec 97, change 2),
   * or null. Read from the estate's own trail — the `invite.minted` row this
   * invitation landed carries the raise its mint caused — never from a stored
   * copy of the plan; null for every row minted before the estate fitted its
   * plan, and for every mint that fitted the plan the account already stood
   * on. The register says it in the receipt's own words, `planRaisedSentence`.
   */
  planRaised: PlanRaisedView | null;
  /**
   * WHO ELSE HOLDS THIS INVITATION'S CREDENTIAL (spec 91, item 4).
   *
   * The display names of the other people whose passkeys are bound, in this
   * estate, to the credential this invitation enrolled — as the estate's own
   * passkey rows label them. Empty when the credential is the person's own,
   * when the invitation was never redeemed, and on every but the newest
   * redeemed invitation of one address (the earlier ones are history). A name
   * here is the defect spec 91 cures, still standing for this person: until
   * that spec an author invitation enrolled everybody onto the one author
   * credential the account carried. Invite them again and their next passkey
   * is bound to a credential of their own. The screen says it in one sentence,
   * `sharesCredentialSentence`.
   */
  sharesCredentialWith: string[];
}

/**
 * WHAT BECAME OF THE INVITATION EMAIL. Honest in all three cases: it was sent,
 * the send failed, or this deployment has no mail lane.
 *
 * `reason` is present whichever way it went, because the screen has a sentence to
 * say either way — "Email sent to robin@…" or "…copy the link and send it
 * yourself" — and a person who cannot see the screen must never be left to infer
 * from silence whether a message is on its way.
 */
export interface InviteDispatchView {
  sent: boolean;
  /** The moment a mail server accepted it. Null when nothing was sent. */
  at: string | null;
  reason: string;
}

/**
 * THE ESTATE'S PLAN WAS RAISED TO HOLD ONE MORE CREDENTIAL (spec 97, change 2).
 *
 * Present on a mint receipt and on a register row when the estate raised its
 * plan at the access platform so that the credential would fit: the plan the
 * account stood on and the plan it stands on now, both AS THE PLATFORM REPORTED
 * THEM before and after the raise — the estate carries no table of plans and
 * invents no name. Two steps at one mint (starter to institutional through
 * foundation) read as one raise from the first plan to the last; the trail's
 * `plan.raised` rows hold each step. Null where no raise was needed. The line a
 * person reads is `planRaisedSentence`, in one home, so the receipt and the
 * register can never say it two ways.
 */
export interface PlanRaisedView {
  from: string;
  to: string;
}

/**
 * THE PLAN THE ACCESS PLATFORM REPORTS FOR THIS ESTATE (spec 97, change 2),
 * read at the moment of the answer and never from a stored copy: the estate
 * keeps no table of plans and no ceiling of its own, so the only honest figure
 * is the one the platform gives when asked.
 *
 * `maxTokens` is the platform's ceiling on active credentials on that plan;
 * ZERO IS UNLIMITED, which is the platform's own rule and is said in words on
 * the screen rather than shown as a figure a person would read as "none".
 * `activeCredentials` is counted from the platform's own list of the account's
 * credentials. Where the platform could not be read, `plan` and both figures
 * are null and `absence` says why — in the platform's own words where it gave
 * any, and never as an outage where it refused.
 */
export interface Aer360PlanView {
  plan: string | null;
  maxTokens: number | null;
  activeCredentials: number | null;
  /** When the platform was asked. */
  readAt: string;
  absence: string | null;
  /**
   * THE SIGNING GROUP THE PLATFORM HOLDS FOR THIS ESTATE'S ACCOUNT (spec 101,
   * item 2), read on the same question as the plan. Null exactly when the
   * platform was not read — `absence` then says why — and never a stored
   * copy: the Overview names an account on another group from the platform's
   * live answer.
   */
  signingGroup: Aer360SigningGroupView | null;
}

/** One account's standing against the one signing group, as the Overview says it. */
export interface Aer360SigningGroupView {
  /** The account the platform answered for. */
  accountId: string;
  /** The groups the platform answered, verbatim and in its order. */
  assigned: string[];
  standing: SigningGroupStanding;
  /** The one sentence (`signingGroupSentence`), composed on the server. */
  sentence: string;
}

/**
 * THE MINT RECEIPT — the only place the one-time link exists.
 *
 * The link is returned whether or not the email went, which is the founder's
 * ruling of 24 August 2026 expressed as a type: a dispatch failure never fails a
 * mint, so there is no shape of this object in which the link is absent because
 * a mail server was down.
 */
export interface InviteMintedView {
  invite: {
    id: string;
    displayName: string;
    email: string;
    phone: string | null;
    role: string;
    state: 'pending';
    credentialId: string;
    expiresAt: string;
  };
  /** Shown once. `{ORIGIN}/invite#<token>` — the token rides in the fragment. */
  url: string;
  expiresAt: string;
  credentialId: string;
  accountName: string;
  dispatch: InviteDispatchView;
  /**
   * WHETHER THE ESTATE'S PLAN WAS RAISED TO HOLD THIS CREDENTIAL (spec 97,
   * change 2). Null when the credential fitted the plan the account already
   * stood on. The receipt says it in one line, and the register row for this
   * person says the same line, from the trail.
   */
  planRaised: PlanRaisedView | null;
}

/**
 * THE SAME INVITATION, SENT AGAIN (spec 64, count 2).
 *
 * Deliberately NOT `InviteMintedView`: nothing was minted. There is no
 * `credentialId` on it and no `accountName`, because no credential was drawn up
 * and no estate was named for the first time — the row, its credential and its
 * expiry are the ones that already existed, and `invite` carries them as the
 * register now reads them.
 *
 * `url` IS THE SAME LINK the first message carried, said again. A deployment
 * with no mail lane sends nothing and the key holder copies it, exactly as they
 * do at a mint.
 */
export interface InviteResentView {
  invite: InviteRegisterView;
  url: string;
  expiresAt: string;
  dispatch: InviteDispatchView;
}

/* ---------------------------------------------------------------------------
 * THE APPROVER TAKES THEIR SEAT (spec 58).
 *
 * The diagnosis of 29 August 2026: onboarding writes the estate's policy entry
 * with the approval window the charter compiled and with NO
 * `second_approver_credential_ids` — it cannot list any, because the approvers a
 * charter names are NAMES AND EMAILS and a credential only exists once a person
 * has enrolled a passkey — and no road in the product ever wrote the field
 * afterwards. So in every real estate the approver role was unholdable, and every
 * approval surface stood behind a door nobody could be given the key to.
 *
 * WHAT IS ABSENT IS THE CONTRACT. There is no field on any type below through
 * which a person who is NOT on the compiled charter could be described, offered
 * or seated. The list is closed because policy is authored in an interview and
 * nowhere else; seating a stranger would be authoring policy without one.
 * ------------------------------------------------------------------------- */

/**
 * WHERE ONE CHARTER-NAMED APPROVER STANDS, in four states and no fifth.
 *
 *   `not_enrolled`        — this estate holds no credential for this person AND
 *                           no invitation to them stands. The road on is an
 *                           invitation, and the seat then completes itself at
 *                           redemption (spec 58, count 3).
 *   `invited`             — AN INVITATION STANDS and their key does not exist
 *                           yet. The road on is RESEND, never a second mint.
 *   `enrolled_not_seated` — a credential exists and the policy does not name it.
 *                           The road on is one press (spec 58, count 2), or the
 *                           key holder's own “Take my seat now” (spec 64, count 4).
 *   `seated`              — the policy names their credential. They may approve.
 *
 * ─── WHY `invited` WAS ADDED (spec 64, count 2) ──────────────────────────────
 *
 * Because `not_enrolled` was carrying two different situations and the panel
 * could only say one of them. A founder-grade client received an invitation,
 * clicked the link, left before his passkey was bound, and came back to a row
 * reading “Not yet enrolled” with the action “Invite” — no acknowledgment that
 * an invitation stood open in his name. So he minted a second and withdrew the
 * first, which is the spiral this state ends: there is now a state for “a link
 * is out there”, and its action is Resend.
 *
 * A fifth WORD, ENROLLED, is what `enrolled_not_seated` and `seated` have in
 * common and it is said on screen; it is not a state of its own, because a seat
 * is either recorded in the client's policy or it is not.
 */
export type ApproverSeatState =
  | 'not_enrolled'
  | 'invited'
  | 'enrolled_not_seated'
  | 'seated';

/**
 * THE INVITATION THAT STANDS FOR A SEAT (spec 64, count 2).
 *
 * Carried on the seat so the panel can say “Sent <when>; expires <when>” without
 * cross-reading the invitation register, and so RESEND has an id to name.
 *
 * NO TOKEN, and there is no field here one could travel in. The register has
 * never carried the token and this does not become the exception: the link is
 * said in the mint response and in the resend response, and nowhere else.
 */
export interface StandingInvitationView {
  id: string;
  /** When a mail server accepted it. Null when nothing was ever emailed. */
  sentAt: string | null;
  /** When the invitation was created — always known, unlike `sentAt`. */
  mintedAt: string;
  expiresAt: string;
}

export interface ApproverSeatView {
  /** The person, exactly as the charter names them. Never a name from elsewhere. */
  name: string;
  email: string;
  state: ApproverSeatState;
  /**
   * THE DEPARTMENT THIS PERSON IS IN NOW (Spec AER360-DEPT-1), shown after the
   * role in the panel's own style ("Ada Lovelace, approver, Finance"). On a
   * Level 1 reader's panel only; null where the person is in no department.
   */
  department?: string | null;
  /**
   * The credential this seat resolves to, when the estate can tell.
   *
   * Null in three different situations, and the state beside it says which: no
   * credential is enrolled for this person, several are (`ambiguous`), or the
   * seat is recorded against a credential that is no longer readable.
   */
  credentialId: string | null;
  /**
   * SEVERAL CREDENTIALS ANSWER TO ONE ADDRESS, so which one to seat cannot be
   * told from the record. The seat is still shown — the person is on the charter
   * and is enrolled, both of which are true — and the press refuses by name
   * rather than seating whichever one happened to be found first.
   */
  ambiguous: boolean;
  /**
   * THE INVITATION THAT STANDS FOR THIS PERSON (spec 64, count 2), when one
   * does. Present in the `invited` state, and also alongside `enrolled_not_seated`
   * or `seated` in the rare case where a person was invited twice and redeemed
   * only one of the links — the panel then still has an honest thing to say
   * about the link that is out there.
   */
  invitation: StandingInvitationView | null;
  /**
   * THE KEY HOLDER READING THIS PANEL IS THE PERSON THIS ROW NAMES (spec 64,
   * count 4), on the evidence this estate actually holds — so the row can offer
   * “Take my seat now” and no other row can.
   *
   * FALSE IS NOT A DENIAL OF IDENTITY. It means the estate holds no record
   * attaching this address to the signed-in credential, which is the ordinary
   * case for every row but one. The offer is made on evidence; its absence
   * claims nothing.
   */
  selfSeatable: boolean;
  /**
   * THE ROSTER'S OWN ANSWER (spec 105): does the access platform's roster count
   * the credential this seat names?
   *
   * The seat view builds `credentialId` from the estate's enrolment records, and
   * until spec 105 it called a seat current on that evidence alone — while the
   * platform's roster, which binds a seat to whichever credential of the person
   * pressed first and counts only that one, could still name a passkey the
   * person had since retired. On 22 September 2026 the sandbox estate answered
   * Ada's seat "seated" and the platform refused her press. So the rosters are
   * read, once per request, and this field says what they said:
   *
   *   `true`  — every active roster naming this person's address binds the seat
   *             to this credential, or to another passkey of theirs the estate
   *             STILL enrols (the summary then says so: an active passkey is
   *             never called retired);
   *   `false` — some active roster binds a seat of theirs to a credential the
   *             estate no longer enrols for them — by construction the seat the
   *             grant road will move (`rebindRosterSeats`), so the road is to
   *             grant the seat again;
   *   `null`  — nothing is claimed: the seat is not seated, or names no
   *             credential, or no roster names this person, or the rosters could
   *             not be read. `rosterSaid` says which, where there is a reason.
   */
  onRoster: boolean | null;
  /**
   * WHY NOTHING IS CLAIMED, where `onRoster` is null and there is a reason to
   * give: the platform's own sentence where the read failed (identifiers other
   * than the reader's own redacted), or "no roster names this person". Null
   * where `onRoster` is decided, and on a seat that is not seated.
   */
  rosterSaid: string | null;
}

/**
 * THE APPROVER SEATS PANEL, as the People room reads it.
 *
 * `charterStands` false means no interview of this estate has been WRITTEN, so
 * there is no compiled charter and therefore no roster: the panel says so rather
 * than showing an empty list, which would read as "your charter names nobody".
 */
export interface ApproverSeatsView {
  charterStands: boolean;
  seats: ApproverSeatView[];
  /**
   * THE SEATS COUNTED BY TRUE STATE, in one sentence (spec 64, count 2) — “two
   * seated, one awaiting their key, one not yet invited”.
   *
   * COMPOSED ON THE SERVER and carried on the wire, rather than counted in the
   * browser, for the reason every other sentence in this product is: one home
   * for the words. Empty string when no charter stands, because there is then
   * nothing to count and the panel says a different sentence entirely.
   */
  summary: string;
  /**
   * WHERE A NEW SEAT WOULD BE RECORDED — this estate's own policy entry, the one
   * its authority resolves through. Named on the wire so the panel and the audit
   * trail cannot disagree about where a seat lives.
   *
   * Null when it could not be identified, and a seat can then be granted
   * nowhere; seats ALREADY held are still reported truthfully, because `seated`
   * is read from every active entry of the account — the same union the role
   * evaluation grants the standing from — and a panel that hid a real approver
   * because this field was null would be lying about the fact it exists to state.
   */
  policyEntryId: string | null;
}

/* ---------------------------------------------------------------------------
 * THE APPROVERS SIGN A CHANGE OF WHO THE APPROVERS ARE (spec 99).
 *
 * Spec 95 moves a roster seat to a person's current credential. Where the
 * charter asks more than one person to agree to a change of who the approvers
 * are (C12C), the access platform answers the move with a CEREMONY — a pending
 * `multisig_update` needing the charter's count of signatures — and the seat
 * stays where it was until they sign. These are the shapes of the door the
 * client's people sign that ceremony through: the list, one row of it, and
 * what one signature was answered with.
 *
 * EVERY NUMBER AND EVERY STATUS WORD HERE IS THE PLATFORM'S, read off its own
 * record of the ceremony. The estate adds only what it alone knows — whose seat
 * a ceremony moves, which it recorded when Spec 95's rebind was answered with
 * the ceremony — and the names it holds for the people involved.
 * ------------------------------------------------------------------------- */

/**
 * WHERE A ROSTER CHANGE STANDS, read off the platform's own record:
 *
 *   `awaiting`  the platform holds it `pending`, the count short, not expired.
 *   `approved`  the count is met and the platform holds the change approved and
 *               NOT applied. A governed change is applied only when it is
 *               presented to the platform again with the very same content —
 *               the estate does that the moment its own door completes the
 *               count; this state is what stands where that presentation was
 *               refused or has not yet happened.
 *   `applied`   the platform applied and consumed it; the seat is rebound.
 *   `expired`   the platform's `expires_at` has passed, or its status says so.
 *   `closed`    the platform holds it rejected, cancelled or failed.
 */
export type RosterChangeState = 'awaiting' | 'approved' | 'applied' | 'expired' | 'closed';

/** One signature the platform collected, by the person the estate knows the signer as. */
export interface RosterChangeSignerView {
  /**
   * The seat's display name on the signing roster, else the People register's
   * name for the address the signature carries, else that address, else the
   * credential in short form. Never invented, and the fallback is shown.
   */
  name: string;
  /** The address the signature carries (`user_id`), where the press said one. */
  email: string | null;
  /** The signing credential, in short form — its first eight characters. */
  credentialId: string;
  /** When the platform collected it, as the platform states it; null where it did not say. */
  signedAt: string | null;
}

/** The seat a change moves, as this estate recorded it when the change was proposed. */
export interface RosterChangeSeatView {
  email: string;
  name: string | null;
  /** In short form: the first eight characters. The full ids are on the trail. */
  oldCredentialId: string;
  newCredentialId: string;
}

export interface RosterChangeView {
  pendingTxId: string;
  /**
   * `multisig_update` where this estate proposed the change — Spec 95's rebind
   * recorded the ceremony the platform answered it with, on the trail as
   * `roster.change_proposed`. Null where the platform lists a
   * `multisig_mutation` ceremony no such record names: the row then says "a
   * roster change this estate did not propose" and offers no press, because
   * the platform's record carries no payload this estate could read the change
   * from, and matching it to a seat by guesswork is the one thing refused here.
   */
  operation: string | null;
  proposedHere: boolean;
  proposedAt: string | null;
  /** The road Spec 95's rebind was walked on: `invite_redemption`, `seat_grant`, `self_seat`, or `roster_change` where a met count re-presented it. */
  via: string | null;
  /** The platform's own status word for the ceremony, verbatim. */
  platformStatus: string;
  state: RosterChangeState;
  /** The roster the change moves a seat on, where this estate proposed it. */
  rosterId: string | null;
  rosterName: string | null;
  /** The roster the platform collects the signatures on — the census, C12C's family. */
  signingRosterId: string;
  signingRosterName: string | null;
  seat: RosterChangeSeatView | null;
  requiredSignatures: number;
  signaturesCollected: number;
  signedBy: RosterChangeSignerView[];
  /** The people who may still sign: active signers of the signing roster who have not, by name. */
  maySign: string[];
  /** Whether the CALLER is one of those: a seat on the signing roster is theirs and has not signed. */
  callerMaySign: boolean;
  callerHasSigned: boolean;
  createdAt: string | null;
  expiresAt: string | null;
  /** The one sentence the People screen says under the person's row, composed on the server. */
  sentence: string;
}

export interface RosterChangesView {
  changes: RosterChangeView[];
}

/** A signature's answer: what the platform said, and what the estate did on it. */
export interface RosterChangeSignedView {
  pendingTxId: string;
  requiredSignatures: number;
  signaturesCollected: number;
  signedBy: RosterChangeSignerView[];
  maySign: string[];
  /**
   * `awaiting` — the count is still short. `applied` — this signature met the
   * count, the estate presented the change to the platform again and the
   * platform applied it; `rebound` says where the seat now stands. `approved`
   * — the count is met and the platform holds the change approved and
   * unapplied; `reopened` and the sentence say why.
   */
  state: 'awaiting' | 'approved' | 'applied';
  /** The seat as it now stands on the platform, where the change was applied. */
  rebound: (RosterChangeSeatView & { rosterId: string; rosterName: string }) | null;
  /**
   * Where the count was met and presenting the change again opened a FRESH
   * ceremony — the roster changed since the move was proposed, so the signed
   * change no longer matches it — that ceremony's identity and numbers.
   */
  reopened: { pendingTxId: string; requiredSignatures: number; signaturesCollected: number } | null;
  sentence: string;
}

/* ---------------------------------------------------------------------------
 * THE WRITE THAT WAITS FOR APPROVALS (spec 109).
 *
 * A wallet account whose charter authors an approved-destinations list at a
 * release quorum above one opens the account, writes its rules and its
 * governance, and then meets the client's own governance at the list's
 * creation: the platform holds `whitelist_modify` as a ceremony on the roster
 * the client's WA1 wrote at WQ's count, and applies the list only when the
 * same request is presented again with the count met. Until then the interview
 * stands in this state, and these are the shapes the door onto that ceremony
 * speaks: one waiting ceremony as a viewer reads it, the list of them, and what
 * a press — Finish the write, or a signature — is answered with.
 *
 * EVERY NUMBER AND EVERY STATUS WORD IS THE PLATFORM'S, read off its record of
 * the ceremony under the new account's own key. The estate adds what it alone
 * knows: which interview the ceremony finishes, who its author is, and the
 * names it holds for the people involved.
 * ------------------------------------------------------------------------- */

/**
 * THE STATE AN INTERVIEW STANDS IN WHILE ITS LIST WAITS FOR APPROVALS, beside
 * `compiled` and `written`. The account exists (it counts toward the estate's
 * capacity), the write is not over (Finish the write and Reopen both honour it),
 * and it is not `written` (no `completedAt`, nothing said to be in force).
 */
export const INTERVIEW_AWAITING_APPROVALS = 'awaiting_approvals';

/** One waiting ceremony, as the wizard's card and a viewer's Onboarding screen read it. */
export interface InterviewCeremonyView {
  interviewId: string;
  interviewType: string;
  /** The list the ceremony creates, by the name the write gives it. */
  listName: string;
  pendingTxId: string;
  /** The platform's count; null only where the platform lists the ceremony no more. */
  requiredSignatures: number | null;
  signaturesCollected: number | null;
  /** Read off the platform's status and expiry, exactly as a roster change's is. */
  state: RosterChangeState;
  /** The platform's own status word, verbatim; `not listed` where a read answered 404. */
  platformStatus: string;
  expiresAt: string | null;
  signedBy: RosterChangeSignerView[];
  /** The active signers of the collecting roster who have not signed, by name. */
  maySign: string[];
  /** Whether the CALLER holds a seat on that roster and has not signed. */
  callerMaySign: boolean;
  callerHasSigned: boolean;
  /** The caller's name as the roster shows it, where they hold a seat; else null. */
  callerName: string | null;
  /** Whether the caller holds author standing — whether Finish the write is theirs to press. */
  callerIsAuthor: boolean;
  /** The interview's author, by the name the estate holds. */
  authorName: string;
  /** The one sentence the card says, composed on the server. */
  sentence: string;
}

/** Every waiting ceremony of the caller's workspace — `GET /v1/onboarding/ceremonies`. */
export interface InterviewCeremoniesView {
  ceremonies: InterviewCeremonyView[];
}

/**
 * WHAT A PRESS IS ANSWERED WITH while a list waits — the compile route's 202
 * and the sign route's 200 carry the same body: no charter and no receipt, only
 * where the interview stands and the ceremony as this caller reads it. `written`
 * is the sign route's answer where the presser's signature completed the count
 * and the write finished on the same request; the list of ceremonies is then
 * empty, because none waits.
 */
export interface InterviewWriteWaitView {
  state: typeof INTERVIEW_AWAITING_APPROVALS | 'written';
  interviewId: string;
  ceremonies: InterviewCeremonyView[];
}

/* ---------------------------------------------------------------------------
 * A CHARTER CHANGE WAITS FOR ITS QUORUM (Spec AER360-118).
 *
 * An amendment whose standing charter asks more people to agree to a change
 * than the person confirming it (C12, with A8's roster or C11's, and C15 for
 * whether the confirmer counts) is not written at confirm: the interview stands
 * in the state below, a row is opened in the estate, and the people named are
 * asked — in the Approver inbox, under passkey, and by one email each. The
 * approval that meets the count runs the write in the same request. Until it
 * is written, the standing charter is the one before.
 * ------------------------------------------------------------------------- */

/**
 * THE STATE AN AMENDMENT STANDS IN WHILE ITS QUORUM HAS NOT AGREED, between
 * `confirmed`/`compiled` and `written`, beside spec 109's `awaiting_approvals`.
 * The charter is compiled and nothing of it is written; the write runs on the
 * approval that meets C12's count.
 */
export const INTERVIEW_AWAITING_CHANGE_APPROVALS = 'awaiting_change_approvals';

/** Where a charter change stands: the record's own closed vocabulary. */
export type CharterChangeState = 'pending' | 'approved' | 'written' | 'withdrawn';

/** One line of the read-back's *What you answered now*, as the card repeats it. */
export interface CharterChangeLine {
  prompt: string;
  spoken: string;
}

/** One charter change as the Approver inbox's card reads it — every sentence composed on the server. */
export interface CharterChangeView {
  id: string;
  /** The amending interview; null for a change that amends no interview (a principal's replacement). */
  interviewId: string | null;
  /**
   * WHAT KIND OF CHANGE (Spec AER360-PRINCIPAL-1): an amendment of the charter's
   * answers, or the replacement of a wallet's principal. Absent reads as an
   * amendment, the only kind there was before.
   */
  kind?: 'amendment' | 'principal_replacement';
  /** The replacement this change proposes; present only on a change of that kind. */
  principalReplacement?: PrincipalReplacementView;
  /** The written charter this change amends, by id and by the date it came into force. */
  amends: { interviewId: string; writtenAt: string } | null;
  state: CharterChangeState;
  /** Who confirmed it, by the name the estate holds, and when — and the same moment in the reader's words. */
  confirmedBy: string;
  confirmedAt: string;
  /** "Charter change, confirmed by a named person on 9 Oct 2026 at 6:55 pm". */
  title: string;
  /** The read-back's *What you answered now*, line by line. */
  now: CharterChangeLine[];
  /** How many answers were carried from the charter, and the lines themselves, folded as the read-back folds them. */
  carried: number;
  carriedLines: CharterChangeLine[];
  /** C12's count. */
  approvalsRequired: number;
  /** Approvals recorded, by the people who gave them. */
  approvedBy: string[];
  /** Whether the confirmer's own agreement counts toward the quorum (the approval law's verdict). */
  confirmerCounts: boolean;
  /** How many more approvals the count needs, and from whom any one of them may come. */
  needed: number;
  mayStillApprove: string[];
  /** The people the charter names whom the estate could not email, said in words. */
  notEmailed: string[];
  /** The count, in the grammar of the pending-approval sentence. */
  countSentence: string;
  /** Whether the reader may press, and — where they may not — why, in the estate's words. */
  callerMayApprove: boolean;
  callerHasApproved: boolean;
  callerIsConfirmer: boolean;
  callerIsAuthor: boolean;
  blockedSentence: string | null;
  /** The interview's author, by the name the estate holds. */
  authorName: string;
  /** Where the write stands after the count was met: null while nothing has failed. */
  writeError: string | null;
  /** The one sentence the card says beneath the count: the wait, or the write that did not finish. */
  sentence: string;
}

/** Every charter change of the caller's workspace that waits or stands approved — `GET /v1/charter-changes`. */
export interface CharterChangesView {
  changes: CharterChangeView[];
}

/**
 * WHAT THE COMPILE IS ANSWERED WITH when the standing charter asks for more
 * agreement than the confirmer's: 202, where the interview stands, and the
 * change as this caller reads it — no charter and no receipt, because nothing
 * is written yet. The approve route answers the same shape while the count is
 * short, and `written` on the press that met it.
 */
export interface CharterChangeWaitView {
  state: typeof INTERVIEW_AWAITING_CHANGE_APPROVALS | 'written' | typeof INTERVIEW_AWAITING_APPROVALS;
  /** Null for a change that amends no interview (a principal's replacement). */
  interviewId: string | null;
  change: CharterChangeView | null;
  /** Where the quorum's write met a platform ceremony (P-118), spec 109's own road, as it stands. */
  ceremonies?: InterviewCeremonyView[];
}

/**
 * THE HOME PAGE'S NOTICE while a change waits, read with the charter's standing:
 * the proposer (and any author) is told what waits and on whom, with *Withdraw
 * this change*; an approver who may sign is told something waits for them, with
 * the door to the inbox.
 */
export interface CharterChangeHomeView {
  changeId: string;
  /** Null for a change that amends no interview (a principal's replacement). */
  interviewId: string | null;
  state: CharterChangeState;
  confirmedBy: string;
  confirmedAt: string;
  waitingOn: string[];
  callerIsConfirmer: boolean;
  callerIsAuthor: boolean;
  callerMayApprove: boolean;
  /** The one sentence this caller's notice says, composed on the server. */
  sentence: string;
}

/* ---------------------------------------------------------------------------
 * THE AGENT LEVEL AND THE AGENT CORNER (spec 21).
 *
 * The founder's ruling of 24 August 2026: every organisation gets a standard,
 * named place in the hierarchy where its agents live, and a room at that level
 * with the organisation's agent register and one button.
 *
 * WHAT IS ABSENT IS THE CONTRACT, twice over:
 *
 *   NO CREDENTIAL FIELD ON ANY REGISTER TYPE. `AgentCornerView` carries a
 *   credential PREFIX — eight characters, the constitution's number — and there
 *   is no field anywhere on it for the plaintext. The secret exists in exactly
 *   one type, `AgentHandoutView`, returned by exactly one response, the pairing
 *   that minted it. A type with no field for it is the cheapest way to keep that
 *   true across every future surface.
 *
 *   NO WORD "IMPORT" IN ANY LABEL. Nothing is imported from the assistant's maker — there is
 *   no agent to export. The pairing is minted here and Claude connects to it, and
 *   the server proves that of every handout string before returning one.
 * ------------------------------------------------------------------------- */

/** The organisation's standing, named place for its agents. */
export interface AgentLevelView {
  /** Always `Agent Level` — the founder's word, not configurable. */
  name: string;
  /** The holder row. Null until the first agent is added: lazy birth. */
  holderId: string | null;
  /** The organisation of the agents account this level holds. */
  agentsAccountAapId: string | null;
  /** Its depth in the organisation's tree, for the level badge. */
  depthFromRoot: number | null;
  /** When the first agent brought it into being. */
  bornAt: string | null;
}

/**
 * ONE WALLET OF THE ESTATE THAT COULD FUND AN AGENT (the owner's decision of 4
 * September 2026).
 *
 * The ADDRESS is on it because an owner choosing where their agent's money comes
 * from is entitled to see which address they are choosing — a picker naming only
 * "Wallet 1" asks a person to trust that this product resolved it to the wallet
 * they meant. `holderName` is here for the same reason: two holders may each
 * have a wallet numbered "1", and a list that could not tell them apart would be
 * a list an owner could pick the wrong pot of money from.
 */
export interface AgentFundingWalletView {
  id: string;
  walletNumber: string;
  name: string;
  holderName: string;
  /** The wallet's custody address on the network it is offered for, which the mint would sit beneath. */
  address: string;
}

/**
 * ONE NETWORK AN AGENT MAY BE ADDED ON, WITH THE WALLETS THAT COULD FUND IT
 * THERE (Spec AER360-AGENT-NET-1).
 *
 * The row is the one `GET /v1/workspace/networks` gives this estate for the
 * network, untouched, so the Agent Corner's network select is drawn by the
 * payee form's own component from the same shape. Beside it ride the estate's
 * wallets that hold a custody address on that network: the screen shows the
 * wallet list for the network picked without a second round trip, and a
 * wallet with no address on a network is not offered for it.
 *
 * A network is on this list only where the estate may choose it today, an
 * agent can be added on it, and at least one wallet of the estate holds an
 * address there. So `fundingWallets` is never empty.
 *
 * AND AEREDIUM, WHICH IS NOT A ROW OF THE REGISTRY (Spec AER360-AGENT-NET-2;
 * the owner, 30 November 2026: "I did not exclude AEREDium from anything").
 * It rides this list under its own word, `aeredium`, named AEREDIUM, where a
 * wallet of the estate holds an address under that word. `id` and
 * `displayName` are what the form reads and are on every row. The registry's
 * other fields are on every registry row, as that route gives them, and are
 * ABSENT on AEREDIUM's: this repository's registry holds no native asset, no
 * family and no asset table for that word, and none is made up for it.
 */
export interface AgentNetworkChoiceView
  extends Pick<NetworkChoiceView, 'id' | 'displayName'>,
    Partial<Omit<NetworkChoiceView, 'id' | 'displayName'>> {
  fundingWallets: AgentFundingWalletView[];
}

/**
 * ONE ACCOUNT AN AGENT COULD LIVE UNDER, AS THE FORMS OFFER IT (Spec
 * AER360-AGENT-NET-4, item 3). `id` is what the form sends and no person
 * reads; `name` is what the estate called the account when it opened it (the
 * Account Creation Interview's question WN), which is what a person chooses
 * by.
 */
export interface AgentsAccountChoiceView {
  id: string;
  name: string;
}

/**
 * ONE AGENT THAT WAS REMOVED, AS BOTH AGENTS PAGES SHOW IT UNDER "ARCHIVED
 * AGENTS" (Spec AER360-ARCHIVE-1; the owner, 10 December 2026: "We archive an
 * agent that is unwanted").
 *
 * Its name, its role, when it was removed and by which credential; and its
 * wallet's address, which stays readable because removing an agent moves
 * nothing: any money in its wallet stays with the company. `wallets` holds
 * every distinct address the agent was given, newest first, and is empty for
 * an agent removed before it was given one.
 *
 * NOTHING CAN BE DONE TO ONE, so the view carries nothing to act with: no
 * state, no digest, no credential and no prefix of one. `id` is the id of the
 * version that speaks for the agent, and is a key for a list.
 */
export interface ArchivedAgentView {
  id: string;
  agentName: string;
  roleId: string;
  /** The role in plain words, as the roles route serves them. */
  roleLabel: string;
  /** When it was removed. */
  archivedAt: string;
  /** By which credential. */
  archivedByCredentialId: string;
  wallets: Array<{
    address: string;
    /** The network's name where the agent's record names one; null where it names none. */
    networkName: string | null;
    /** True where the wallet server said the address came from its mock custody. */
    custodyIsMock: boolean;
  }>;
}

/** One agent as the corner's register shows it. Never the credential itself. */
export interface AgentCornerRowView {
  id: string;
  agentName: string;
  childName: string;
  roleId: string;
  /** The role in plain words, as the roles route serves them. */
  roleLabel: string;
  version: number;
  state: string;
  /** Eight characters. Never more of the secret than this, anywhere. */
  credentialPrefix: string | null;
  /**
   * THE NETWORK THIS AGENT WORKS ON (Spec AER360-AGENT-NET-1): the registry id
   * the owner chose when the agent was added (or the word `aeredium`), which
   * the approvers signed, the wallet server registered the agent on and its
   * policy entry permits. NULL where the agent's change records none: it was
   * drafted before the network was a question. (Until Spec AER360-AGENT-NET-2
   * the agents register's draft road did not ask it either; it does now.)
   *
   * `networkWords` is what a screen shows: the registry's name for a recorded
   * network, AEREDIUM for `aeredium`, and for an absent one the sentence that
   * says none is recorded and where such a change is applied. A screen draws
   * no blank and no guess.
   */
  network: string | null;
  networkWords: string;
  /**
   * THE CHILD WALLET AT THE WALLET SERVER (spec 84).
   *
   * `childWalletId` is the one identifier three places name: `agent_wallet_id`
   * on the credential at AAP, `wallet_id` at the Wallet door, and
   * `child_wallet_id` at MCP Police's `check_action`. `childWalletAddress` is
   * the on-chain address the wallet server MINTED for this child — nothing in
   * this estate composes one — and it is the one place an owner reads where
   * their agent's money lives.
   *
   * NULL, BOTH OF THEM, on a child attached before spec 84: it was never
   * registered at the wallet server, and nothing is invented to fill the blank.
   * The screen says what stands in that absence, in the server's own words.
   *
   * `childWalletCustodyIsMock` is true when the wallet server said that address
   * came from its MOCK custody backend: no key exists for it, nothing can be
   * signed for it, and anything sent to it is unrecoverable. A screen that shows
   * such an address says so beside it.
   */
  childWalletId: string | null;
  childWalletAddress: string | null;
  childWalletCustodyIsMock: boolean | null;
  credentialRevokedAt: string | null;
  credentialRevokedReason: string | null;
  /** True when this agent stands at the organisation's Agent Level. */
  atTheAgentLevel: boolean;
  /**
   * CONNECTED VIA CLAUDE (spec 22), or ABSENT when there is no connection.
   *
   * "The connection appears in the Agent Corner's register: this agent is
   * 'Connected via Claude', with when, and a revoke control." This is that
   * register, so the fact rides its rows.
   *
   * OPTIONAL AND ABSENT rather than nullable, for the reason the whole comment at
   * the top of this block gives about credential fields: a screen that receives a
   * null can draw an empty "Connected via Claude" box out of it, and a screen that
   * receives nothing cannot.
   *
   * AND THERE IS STILL NO FIELD FOR A SECRET. `credentialPrefix` here is the
   * CONNECTION credential's eight characters — a different credential from the
   * agent's own, minted for the same agent — and the plaintext of neither has a
   * home on this type.
   */
  claudeConnection?: ClaudeConnectionRowView;
}

/**
 * One standing Claude connection, as a register shows it (spec 22).
 *
 * The agent it belongs to is the row this hangs from, so it is not repeated here.
 * What is here is who let Claude in, when, and the eight characters that let a
 * person say "revoke THAT one" — and a revoke control needs the id.
 */
export interface ClaudeConnectionRowView {
  id: string;
  /** Always "Connected via Claude" — the register's own words, from the server. */
  label: string;
  connectedAt: string;
  /** The OAuth client Claude registered. Not a secret; an identifier. */
  clientId: string;
  /** Eight characters of the CONNECTION credential. Never more, anywhere. */
  credentialPrefix: string;
  /** The credential-holder whose passkey consented to this connection. */
  authorizedByCredentialId: string;
}

/**
 * ONE ESTATE-BOUND CLAUDE CONNECTION, as the register's own section shows it
 * (spec 29 item 2).
 *
 * It is a SEPARATE TYPE from `ClaudeConnectionRowView` rather than that one with
 * every field made optional, and the reason is what each one hangs from. An
 * agent-bound connection is a fact ABOUT AN AGENT and rides the agent's row, so
 * the agent is not repeated on it. An estate-bound connection hangs from nothing
 * — it is the organisation's own — so it carries everything a person needs to
 * account for it: who let Claude in, when, what the connection may do IN WORDS,
 * whether it still stands, and, when it does not, when it was ended and why.
 *
 * AND THERE IS STILL NO FIELD FOR A SECRET. There is no credential behind an
 * estate-bound connection at all — that is what "a grant of nothing" means — so
 * `credentialPrefix` is null and `credentialSaid` is the sentence that says so.
 * A blank cell would leave a listener unable to tell "none" from "not loaded".
 */
export interface ClaudeEstateConnectionRowView {
  id: string;
  /** "Connected via Claude" — the same words the agent rows use, one home. */
  label: string;
  connectedAt: string;
  /** The OAuth client Claude registered. Not a secret; an identifier. */
  clientId: string;
  /** THE RANK, IN WORDS. Always the read-and-explain rank: nothing else may bind to an estate. */
  rank: { id: ConnectorRank; label: string; sentence: string };
  /** The credential-holder whose passkey granted this connection. */
  grantedByCredentialId: string;
  /**
   * NULL, ALWAYS, and said out loud in `credentialSaid`. An estate-bound
   * connection holds no credential of its own. The field exists so the register
   * has one shape for a credential prefix across both kinds of row.
   */
  credentialPrefix: string | null;
  credentialSaid: string;
  /**
   * WHAT A STANDING CONNECTION DOES NOT HOLD (spec 31 item 1), when it does not
   * hold it: the sentence that says a connection granted before guiding existed
   * never gains that power on its own, and what a person would do to add it.
   *
   * NULL on a connection that already guides, because there is nothing to
   * explain there. The absence of a power is invisible, and a person looking at
   * a connection they granted last week deserves to be told why it will not walk
   * them anywhere rather than left to conclude it is broken.
   */
  guideSaid: string | null;
  /** `active` or `revoked`. A revoked connection stays on the register as history. */
  state: string;
  revokedAt: string | null;
  revokedReason: string | null;
  /** True while the revoke control applies. False once it has been used. */
  revocable: boolean;
}

/**
 * ─── THE GUIDE'S TRANSPORT, AS THE SHELL READS IT (spec 31 item 3) ──────────
 *
 * "The concierge writes guide steps server-side against the GRANTOR's identity;
 * the web shell (signed in as that same person) follows them."
 *
 * THE SHAPE IS THE SAFETY. There is no destination on this view that the server
 * did not compose from the closed table, no route the client may propose, and no
 * identifier of anybody but the reader — a session reading this endpoint learns
 * either that a walk of ITS OWN is in progress or that there is none, and there
 * is no third answer in which it learns something about somebody else's screen.
 */
export interface GuideStepView {
  /** The step's own id. Handed back when the shell reports it has arrived. */
  id: string;
  /** The walk this step belongs to, so a stale step cannot end a fresh walk. */
  walkId: string;
  /**
   * `tour`, `lead`, or `wing` — what kind of walk this step belongs to.
   *
   * `wing` (spec 48) is a station of the wallet wing: the shell follows it
   * exactly as it follows any other step — announce, then move, then focus —
   * and the move is to the estate's own Wallets room, where the whole wing is
   * spoken. The announcement it carries says "telling you about" rather than
   * "walking you to", so a station after the first never claims a move that did
   * not happen.
   */
  kind: 'tour' | 'lead' | 'wing';
  /** The destination's own id, out of the closed table. Never a client's word. */
  destinationId: string;
  /** The screen's name, exactly as the sidebar says it. */
  name: string;
  /** The route to move to. Composed by the server from the closed table. */
  route: string;
  /** Where focus lands after the move: the destination's heading, or the bar. */
  focus: 'heading' | 'journey_bar';
  /**
   * THE ANNOUNCEMENT, MADE BEFORE THE VIEW MOVES. Composed on the server from
   * the estate's own words, so the sentence the person hears and the sentence
   * Claude was handed are one sentence.
   */
  announcement: string;
  /** Which stop of how many, on a tour. Null on a `lead`, which has no order. */
  position: { at: number; of: number } | null;
}

/**
 * `GET /v1/guide` — whether anything is walking THIS signed-in person, and what.
 *
 * `guiding` is false and `step` is null for every session that is not the
 * grantor's own, which is not a refusal but an answer: nothing is walking you.
 */
export interface GuideStateView {
  /** True while a walk of this person's own view is live. Drives the banner. */
  guiding: boolean;
  /** The step waiting to be followed, or null. */
  step: GuideStepView | null;
  /** The banner's words, from the shared vocabulary, so the shell composes none. */
  banner: { label: string; sentence: string; stopControl: string } | null;
}

/**
 * WHAT A CLIENT WITHOUT CLAUDE IS TOLD, beside the button (spec 21).
 *
 * The sentence travels from the server so that the screen, a future screen, and
 * anybody reading the API meet the same honest words — the discipline the
 * Invitation Center keeps for its dispatch sentence, and for the same reason.
 */
export interface AnthropicLinkView {
  url: string;
  label: string;
}

/**
 * ONE OF THE TWELVE ROLES, as the catalogue on the corner reads it.
 *
 * `label` is the string the roles route has always served and the ceremony's
 * picker has always shown, BYTE FOR BYTE. `name` and `power` are that same
 * string SPLIT at its em dash — the label has carried both halves since it was
 * written ("Payer — micro-payments and stable transfers"), and the catalogue
 * shows them as a name and its power rather than inventing a second description
 * that would drift from the first the week after it was written.
 */
export interface AgentRoleView {
  id: string;
  /** The whole sentence, unchanged: what the ceremony's picker says. */
  label: string;
  /** The role's name — the half before the em dash. */
  name: string;
  /** What it may do — the half after it. */
  power: string;
}

/**
 * ONE DOOR OF THE CORRIDOR, read from configuration and never invented.
 *
 * The estate's doors have addresses this repository must not know, so `url` is
 * whatever `MCP_POLICE_URL` / `MCP_WALLET_URL` carry and `configured` is decided
 * by the same emptiness test the pairing ceremony's own refusal uses — one
 * answer to "does this deployment have this door", not two.
 *
 * WHEN A DOOR IS ABSENT there is no address, so there is no `url` and no copy
 * button on the screen: `absent` carries a plain sentence saying which door is
 * missing and what it would have been for. An address the screen guessed would
 * be worse than none, because a person would paste it.
 */
export interface AgentDoorView {
  key: 'police' | 'wallet';
  /** The door in words: what it is called. */
  label: string;
  /** What it is for, in one plain sentence. */
  purpose: string;
  /** The configured address, or null when this deployment has not set one. */
  url: string | null;
  /** The configuration key that carries it, so an operator knows what to set. */
  configKey: string;
  /** True only when configuration carries an address for it. */
  configured: boolean;
  /** The plain sentence for an absent door. Null when the door is configured. */
  absent: string | null;
}

/**
 * THE CONNECTOR'S OWN ADDRESS — the third copy row of the Claude and the assistant's maker
 * section (spec 34, count 3).
 *
 * The two doors above are the addresses an AGENT is handed. This is the address
 * CLAUDE is handed: what a person pastes into Claude's own connector settings to
 * put this estate behind their concierge and their guide.
 *
 * COMPOSED FROM CONFIGURATION, NEVER HELD HERE. It is the deployment's connector
 * issuer with the deployment's MCP path under it, which is precisely the RFC 8707
 * resource identifier `claudeConnectorSettings` already computes for the MCP
 * server itself — so the address on the screen is the address the server answers
 * on, and there is no second opinion about it anywhere.
 *
 * NULL, NOT AN EMPTY ROW, on a deployment whose connector is not configured. The
 * law the two doors follow: no label without a field, and no address a screen
 * invented — because a person would paste it.
 */
export interface ClaudeConnectorAddressView {
  key: 'connector';
  /** What the row is called, and whose settings it is for. */
  label: string;
  /** What it is for, in one plain sentence. */
  purpose: string;
  /** The composed address. Present, or the whole row is null. */
  url: string;
}

/**
 * A NAMED SOCKET — something that does not exist yet, named so the absence is a
 * promise somebody can keep rather than a gap somebody has to guess about.
 *
 * The pattern is the handout's signing-key note (spec 21's non-goal): a name and
 * a sentence, and NOTHING ELSE. No number, no field, no column, no null waiting
 * to be filled — an empty field is a defect waiting to be reported.
 */
export interface AgentSocketView {
  /** What it will be called when it arrives. */
  name: string;
  /** Where it will appear — per agent, per estate. */
  where: string;
  /** What it is, and what brings it. Says plainly that it is not here yet. */
  sentence: string;
}

export interface AgentCornerView {
  level: AgentLevelView;
  /**
   * The agents of this organisation. AN AGENT THAT WAS REMOVED IS NOT ONE OF
   * THEM (Spec AER360-ARCHIVE-1): it is handed apart, as `archivedAgents`.
   */
  agents: AgentCornerRowView[];
  /**
   * THE AGENTS THAT WERE REMOVED, kept apart and opened by the button
   * "Archived agents", newest removal first. Empty where none was. Optional
   * on the wire, so a page served by a server that does not carry it yet
   * shows none.
   */
  archivedAgents?: ArchivedAgentView[];
  /**
   * The twelve roles, ONE ARRAY serving two surfaces: the ceremony's picker
   * reads `label`, the read-only catalogue reads `name` and `power`. Two arrays
   * would be two answers to "what are the twelve", and the first time they
   * disagreed nobody could say which one the estate believed.
   */
  roles: AgentRoleView[];
  /**
   * Whether this deployment can hand out a connection at all — both doors
   * configured. False means the button refuses, and `doorsReason` says why in the
   * sentence the refusal itself would carry, so a person is told BEFORE they
   * press rather than after.
   */
  connectionReady: boolean;
  doorsReason: string | null;
  anthropic: AnthropicLinkView;
  /**
   * Agents of some OTHER account of this organisation, which one Agent Level per
   * organisation cannot hold. Empty on every estate the corner itself paired.
   * Shown on the register, labelled, flagged for the architect — never moved.
   */
  accountsAwaitingTheLevel: string[];
  /** The v1 limit, in the estate's own words, from the server. */
  scopeNote: string;
  /** The whitelist law, said on the register itself, as the agents route says it. */
  whitelistLaw: string;

  /* --- WHICH WALLET FUNDS THIS AGENT (the owner's decision of 4 September 2026)
   *
   * The wallet server mints an agent's child wallet as a SUB-WALLET beneath an
   * OWNER ADDRESS: `wallet.funding_address` is required whenever no address is
   * supplied and it refuses 400 without one, because every custody backend it
   * has mints against an owner address. There is no address-less road.
   *
   * That address is a DECISION and not a lookup. Two named wallets of one estate
   * are two different pots of money, and choosing one on the owner's behalf
   * would be this product deciding where their agent spends from. So the attach
   * form carries one required question and these two fields are what it asks
   * over — never a default, never a pre-selection, never the first one in the
   * list quietly standing in for an answer.
   */

  /**
   * ON WHICH NETWORK THE AGENT WORKS, AND WHICH WALLET FUNDS IT THERE (Spec
   * AER360-AGENT-NET-1; the owner's ruling of 29 November 2026). The networks
   * this estate may choose today, by the one judgment every chain select reads
   * (`GET /v1/workspace/networks`), narrowed to those an agent can be added on
   * and a wallet of the estate holds an address on; each with the estate's
   * named wallets that hold one there (active, under an active holder). The
   * form asks the network first and offers the wallets of the network picked.
   * Neither is pre-selected. AEREDIUM rides the list beside them, first, where
   * a wallet holds an address under its word (`AgentNetworkChoiceView`). The
   * agents register's draft form reads this same list (Spec
   * AER360-AGENT-NET-2).
   *
   * Until Spec AER360-AGENT-NET-1 this view carried one flat list, `fundingWallets`: the
   * wallets holding an address under the one typed word `aeredium`. That list
   * is gone; the wallets ride their network.
   *
   * EMPTY is a real answer — this estate cannot add an agent today — and
   * `fundingWalletsReason` is the sentence that says which cause it is.
   */
  networks: AgentNetworkChoiceView[];
  /**
   * Why the form has nothing to choose, or null when it has something: the
   * estate has not written its charter, and is told to do the charter first
   * in the one sentence every door refuses it with (Spec AER360-AGENT-NET-3;
   * the owner's ruling of 30 November 2026); or the
   * estate may choose no network at all (in the networks list's own words), or
   * an agent can be added on none of the networks it may choose (Bitcoin
   * alone, where the agents' Wallet has no road yet), or no wallet
   * of the estate holds an address on any network an agent could be added on
   * (the networks named). The Add button refuses while this is set, and a
   * person is told BEFORE they press.
   */
  fundingWalletsReason: string | null;

  /**
   * WHY THIS ESTATE CANNOT ADD AN AGENT YET, IN ONE SENTENCE WITH ITS LINK
   * (Spec AER360-SHORT-1, item 2), or null where it can: its charter is not
   * written, or no wallet of its holds an address on a network an agent can
   * work on, or this installation is not set up to connect agents. The page
   * says the sentence and shows no form; the fuller reason
   * (`fundingWalletsReason`, `doorsReason`) rides it as `reason`, for the help
   * behind the sentence. Optional on the wire, so a page served by a server
   * that does not carry it yet reads the two reasons as it did.
   */
  cannotAdd?: AgentCannotAddView | null;

  /**
   * WHICH OF YOUR AGENTS ACCOUNTS HOLDS THIS AGENT (Spec AER360-AGENT-NET-4,
   * item 3; the owner, 9 December 2026, of the box that asked for an agents
   * account id: "Nobody knows what that is"). PRESENT ONLY where the estate
   * holds more than one account an agent could live under and has no Agent
   * Level: then both forms ask one more question, and these are its choices,
   * each by the name the estate gave the account when it opened it. ABSENT in
   * every other case, where the account is resolved and nobody is asked: a
   * form cannot draw a question out of a field that is not there. The answer
   * travels as `agentsAccountAapId`, the field both bodies already have.
   */
  agentsAccountChoices?: AgentsAccountChoiceView[];

  /* --- the consolidation (the founder's walk of 24 August 2026) -----------
   *
   * "I was hoping this page was going to consolidate the agents as well as
   * everything else regarding agents, especially subscribing to the assistant's maker." The
   * four fields below are that room: what Claude costs and where the estate's
   * doors are, the twelve roles before the ceremony rather than inside it, the
   * corridor's own state, and what is honestly not here yet.
   */

  /** Both doors of the corridor, from configuration. Police first, then Wallet. */
  doors: AgentDoorView[];
  /**
   * The connector's own address, beside the two agent doors — or null on a
   * deployment that carries no connector configuration (spec 34, count 3).
   */
  connectorAddress: ClaudeConnectorAddressView | null;
  /** What connecting an agent MEANS, in one plain sentence. */
  connectionMeaning: string;
  /**
   * The corridor's state in words, computed from which doors configuration
   * carries — never from whether an agent happens to have connected, which this
   * deployment cannot see (see `namedForLater`).
   */
  corridorSentence: string;
  /** What is named for later and does not exist: a name and a sentence, no field. */
  namedForLater: AgentSocketView[];

  /* --- SPEC 29: THE FRONT-DOOR CONCIERGE ---------------------------------
   *
   * "The Agent Corner's register gains a 'Claude connections' section that lists
   * estate-bound concierge connections." A HOME OF ITS OWN, because these
   * connections hang from no agent: spec 28 put a concierge connection on an
   * agent's row for want of anywhere else, and spec 29 supersedes that for this
   * rank. The agent rows above are untouched — an agent-bound connection still
   * rides `AgentCornerRowView.claudeConnection`, exactly as it did.
   */

  /** The section's own words, from the server, so screen and register agree. */
  claudeConnectionsTitle: string;
  claudeConnectionsSentence: string;
  /** What to say when there are none. A section that renders nothing says nothing. */
  claudeConnectionsEmpty: string;
  /**
   * The organisation's own Claude connections, newest first — the standing ones
   * and the ended ones, because a revocation that vanished from the register
   * would be a fact nobody could account for later.
   *
   * NARROWED LIKE EVERY OTHER REGISTER. An estate-bound connection belongs to
   * the organisation itself and to no node of its tree, so a caller whose sight
   * is narrowed to part of the tree cannot be shown one — and the withholding is
   * recorded on the trail, like every other.
   */
  claudeConnections: ClaudeEstateConnectionRowView[];
}

/**
 * THE HANDOUT — the only place an agent credential exists.
 *
 * Three forms, identical facts, each beside its own copy button on the screen and
 * each plain text a screen reader can walk. The server holds every form against
 * all four connection facts before returning this, so there is no shape of this
 * object in which one form silently works and another does not.
 */
export interface AgentHandoutView {
  /**
   * THIS AGENT'S WALLET, FIRST (Spec AER360-AGENT-NET-4; the owner, 9 December
   * 2026: "that wallet needs to be displayed and shown to the owner"). What
   * the handout's card opens with, before the credential: the heading, the
   * address the wallet server answered when it created the agent's wallet
   * (never one made in this estate), and the name of the network the agent's
   * change records. `address` is null where the wallet server answered none,
   * and `networkName` where the change records no network; the card says what
   * stands in either absence and draws no blank. `custodyIsMock` is the wallet
   * server's own word that the address came from its mock backend, and the
   * card says so beside the address.
   */
  wallet: {
    label: string;
    address: string | null;
    networkName: string | null;
    custodyIsMock: boolean;
  };
  /** Form (a): the `claude mcp add` commands, one per door. */
  command: string;
  /** Form (b): an MCP server configuration block. */
  connectorJson: string;
  /** Form (c): the bare fields, labelled; `secret` marks the one shown once. */
  fields: Array<{ label: string; value: string; secret: boolean }>;
  /** The named, empty socket for the signing key that has its own ceremony. */
  signingKeyNote: string;
}

/**
 * THE PAIRING THE CHARTER HELD (spec 72, count 2).
 *
 * One press mints an agent where the estate's change quorum is ONE, which is
 * every founder-alone estate and was the only case the corner ever had. Where
 * the charter asks for more, the press does what one person's press can lawfully
 * do — it drafts the change and, where C15 lets the proposer's own signature
 * count, records it — and then STOPS. No policy entry, no credential, no
 * handout: "the credential lives" only once the quorum is met, on the agents
 * register's own sign and apply roads, where the remaining signatures are given.
 *
 * A SEPARATE SHAPE FROM `AgentPairedView`, and deliberately not that type with
 * its handout nulled out: a screen holding a paired view is holding the one
 * moment a credential exists, and a shape in which that field can be empty is a
 * shape in which a screen can silently render nothing where the secret was.
 */
export interface AgentPairingHeldView {
  /** The discriminant. Present and true only on the held shape. */
  held: true;
  agent: {
    id: string;
    agentName: string;
    childName: string;
    roleId: string;
    roleLabel: string;
    version: number;
    state: string;
    /** The network the drafted change names, which the remaining signers will sign (Spec AER360-AGENT-NET-1). */
    network: string | null;
    networkWords: string;
  };
  /** The charter's count for a change of this family, and what has been given. */
  approvalsRequired: number;
  signaturesCollected: number;
  /** Whether the presser's own signature counted — C15's answer, applied. */
  proposerSignatureCounted: boolean;
  /** What the person who pressed reads: what happened, and the road on. */
  sentence: string;
}

/** The pairing receipt: what was minted, and the handout, once. */
export interface AgentPairedView {
  agent: {
    id: string;
    agentName: string;
    childName: string;
    roleId: string;
    roleLabel: string;
    version: number;
    state: string;
    policyEntryId: string | null;
    agentCredentialId: string | null;
    credentialPrefix: string | null;
    /** The network the agent was registered on and is permitted on, and no other (Spec AER360-AGENT-NET-1). */
    network: string | null;
    networkWords: string;
    /**
     * THE CHILD WALLET AT THE WALLET SERVER (spec 84).
     *
     * `childWalletId` is the one identifier three places name: `agent_wallet_id`
     * on the credential at AAP, `wallet_id` at the Wallet door, and
     * `child_wallet_id` at MCP Police's `check_action`. `childWalletAddress` is
     * the on-chain address the wallet server MINTED for this child — nothing in
     * this estate composes one — and it is the one place an owner reads where
     * their agent's money lives.
     *
     * NULL, BOTH OF THEM, on a child attached before spec 84: it was never
     * registered at the wallet server, and nothing is invented to fill the blank.
     * The screen says what stands in that absence, in the server's own words.
     *
     * `childWalletCustodyIsMock` is true when the wallet server said that address
     * came from its MOCK custody backend: no key exists for it, nothing can be
     * signed for it, and anything sent to it is unrecoverable. A screen that shows
     * such an address says so beside it.
     */
    childWalletId: string | null;
    childWalletAddress: string | null;
    childWalletCustodyIsMock: boolean | null;
  };
  level: AgentLevelView;
  /** True when this pairing is what brought the Agent Level into being. */
  levelBorn: boolean;
  /** Shown once. The register will never show the credential again. */
  handout: AgentHandoutView;
}

/**
 * What `POST /v1/agents/corner/pair` answers: the credential, or the change
 * still waiting for the signatures the charter asks for. Discriminated by
 * `held`, which only ever appears on the second.
 */
export type AgentPairResultView = AgentPairedView | AgentPairingHeldView;

/**
 * WHERE THE ESTATE'S CHARTER STANDS (spec 43, count 3) — the answer
 * `GET /v1/onboarding/charter` gives.
 *
 * ONE FACT AND ITS DATE, and nothing else. The Onboarding screen asks it for one
 * reason: an estate whose Policy Interview is written must be told so where the
 * fresh-start invitation used to be, and must be told since when. It is a SERVER
 * ANSWER because the browser cannot compute it — the interviews live in the
 * answer store, which no screen reads — and it carries no interview id, no
 * answers and no charter: none of that is needed to say where a client stands,
 * and this is a read every visit to the screen makes.
 */
export type CharterStandingView =
  /** No `policy` interview for this estate stands `written`. */
  | { standsWritten: false; inForceSince: null }
  /**
   * One does, and this is when its write completed, as the receipt recorded it.
   *
   * A UNION AND NOT A NULLABLE FIELD, because the sentence the screen says
   * PROMISES A DATE — "your charter is written and in force since …" — and a
   * standing charter with no date would be that sentence read aloud with a dash
   * in the middle of it. The route never has to reach for one: see what it falls
   * back to when a receipt carries no completion time.
   */
  | {
      standsWritten: true;
      inForceSince: string;
      /**
       * HOW MANY NEW QUESTIONS THE CHARTER OWES (Spec AER360-116, item 7): the
       * compulsory questions of the current catalog that this charter — asked
       * under an earlier version — never answered and its answers do not gate
       * off. Zero where it owes none. Above zero, the home page and the
       * Onboarding room say `charterNewQuestionsSentence` with the one control
       * that answers them. Optional on the wire, so a browser holding
       * yesterday's bundle is not told about a number its server never sent.
       */
      newQuestions?: number;
      /**
       * A CHARTER CHANGE WAITING FOR ITS QUORUM (Spec AER360-118), as this caller
       * reads it: the proposer is told what waits and on whom, an approver that
       * something waits for them. Null where none waits. Optional on the wire,
       * so a browser holding yesterday's bundle is not told about a field its
       * server never sent.
       */
      changeWaiting?: CharterChangeHomeView | null;
      /**
       * THE CHAPTER "IF SOMETHING HAPPENS TO A PRINCIPAL" OWED (Spec
       * AER360-PRINCIPAL-1): present and true where the charter in force never
       * answered PS1, or answered it before the estate held a wallet. Its own
       * notice, never counted in `newQuestions` ("before payments can be
       * made"): no payment waits on it. Optional on the wire.
       */
      successorChapterOwed?: boolean;
    };

// ─── THE VALUE LOCKS AT THE MOMENT OF PAYMENT (spec 59) ─────────────────────

/**
 * ONE PAYMENT AS THE APPROVER'S INBOX SHOWS IT (spec 59, count 3).
 *
 * The CFO: "Before approving a payment the approvers would want to know the fiat
 * equivalent value at that time." AT THAT TIME means at the approver's time, not
 * the author's, so the now-value is computed for this read and is never stored:
 * an approver who opens the inbox an hour later must see the hour's price.
 *
 * `entryValue` is already on the row and stays: `drifted` says whether the two
 * differ enough that both must be shown.
 */
export interface AwaitingPaymentView extends PayoutInstructionView {
  /** What it is worth right now, with provenance — or an honest absence. */
  nowValue: FiatEquivalentView;
  /** True when what it was worth at entry and what it is worth now differ materially. */
  drifted: boolean;
}

/**
 * A RUN'S TOTAL AS OF NOW (spec 59, count 3).
 *
 * Not a `Valued`, on purpose: a run may pay several assets, and a sum across
 * them has no single rate to annotate. It carries the currency, the figure, the
 * moment it was read, and — where any payment in the run could not be priced —
 * the assets that stopped it, so the screen names them rather than showing a
 * total that quietly left money out.
 */
export interface NowTotalView {
  currency: string;
  currencyDecimals: number;
  /** Null when any payment in the run has no price right now. */
  amountMinor: string | null;
  readAt: string;
  /** The assets with no price right now. Empty when the total is whole. */
  unpricedAssets: string[];
  /** The sentence shown in place of the total. Null when there is a total. */
  absence: string | null;
}

/** A run waiting for approval, with what it is worth now beside what it was worth. */
export interface AwaitingSetView extends Omit<PayoutSetView, 'instructions'> {
  instructions: AwaitingPaymentView[];
  /** Stated explicitly so the UI never has to work out why a row is inert. */
  mayApprove: boolean;
  blockedReason: string | null;
  /**
   * WHY, IN THE ESTATE'S OWN WORDS (spec 65, count 3). Null when the row is
   * approvable.
   *
   * The code above says WHICH refusal; this says the charter's own reason for
   * it — the client's answer, the client's count, or the plain absence of both.
   * It is composed on the server because only the server holds the charter, and
   * because a screen composing it from a code is how the sentence "a second
   * approver is required" came to be said to a client whose charter had never
   * asked for one.
   */
  blockedSentence: string | null;
  /**
   * WHICH OF THE TWO CONDITIONS A LENDING WALLET'S RUN STILL WAITS ON (spec
   * 110b, item 4), in the server's words: *2 of 2 approvals; waiting for the
   * client of wallet <n>* or *the client has approved; 1 of 2 approvals*. Null
   * for every level-1 and level-2 run, whose "<given> of <required>" the
   * approval block already says.
   */
  approvalsSaid: string | null;
  nowTotal: NowTotalView;
  /** True when the run's entry total and its now-total differ materially. */
  totalDrifted: boolean;
}

/**
 * WHAT AN ASSET IS WORTH IN FIAT RIGHT NOW, and where that came from (count 1).
 *
 * The one shape every "fiat equivalent" on any screen travels in, and the reason
 * it is one shape: the CFO asked for the figure at entry, at approval and in the
 * consolidation, and three shapes would have been three chances for one of them
 * to arrive without its provenance.
 *
 * `amountMinor` is NULLABLE and `absence` is its twin. An asset with no price
 * answers honestly: the figure is null, the sentence says why, and no caller can
 * render a zero by accident because there is no zero to render.
 */
export interface FiatEquivalentView {
  asset: string;
  /** Null where this service does not know the asset's exponent. */
  assetDecimals: number | null;
  amountAssetMinor: string;
  currency: string;
  currencyDecimals: number;
  /** Integer minor units of `currency`. Null when no price is available. */
  amountMinor: string | null;
  /** The rate, its source and when it was read. Null exactly when the figure is. */
  rate: RateAnnotation | null;
  /** The moment this answer was read. Present whether or not a price existed. */
  readAt: string;
  /** The sentence a screen speaks in place of the figure. Null when there is one. */
  absence: string | null;
}

/** One component of a locked payment value: the figure and the rate behind it. */
export interface LockedFigureView {
  /** Integer minor units of the locked currency. */
  amountMinor: string;
  rate: RateAnnotation;
}

/**
 * THE LOCK (count 4): a payment's fiat value as it stood at the moment the
 * payment was made, and never since.
 *
 * The three components are carried apart rather than pre-summed, because "each
 * with its rate and provenance" cannot be true of a single number: the assets
 * and the network fee are different assets priced by different rate rows, and
 * the platform's fee is a charge in the book's own currency. `totalMinor` is
 * their sum and is stored, so no reader re-derives it.
 */
export interface LockedValueView {
  currency: string;
  currencyDecimals: number;
  lockedAt: string;
  /** The assets paid, at the rate read when they were paid. */
  assets: LockedFigureView;
  /** The network fee. Null when the fee was paid but no rate could price it. */
  networkFee: LockedFigureView | null;
  /** The platform's metered fee, at the payment's own rate. */
  platformFee: LockedFigureView | null;
  /** The assets plus every fee that could be priced. Stored, never recomputed. */
  totalMinor: string;
  /**
   * True when a fee was actually paid that no rate could price, so the total is
   * complete for what it names and says so rather than implying it is the whole.
   */
  feesIncomplete: boolean;
  /** The exact quantity of the network fee, in the chain's own minor units. */
  networkFeeNativeMinor: string | null;
}

/**
 * ONE MEASURE OF A PERIOD (count 5), carrying the sentence that says what it is.
 *
 * `basis` travels on the wire rather than being looked up by the screen because
 * a figure and the sentence describing it must arrive together or a redesign can
 * drop one of them. `moves` is true for exactly one of the five.
 */
export interface PeriodMeasureView {
  key: PeriodMeasureKey;
  label: string;
  basis: string;
  moves: boolean;
  /** Integer minor units of the book's currency. Null when nothing was read. */
  amountBaseMinor: string | null;
  /** How many records this figure is the sum of. */
  count: number;
  /** The sentence shown in place of a figure. Null when there is a figure. */
  absence: string | null;
}

/** A quantity of one asset that no locked value stands behind. */
export interface UnlockedQuantityView {
  asset: string;
  assetDecimals: number | null;
  amountMinor: string;
  paymentCount: number;
}

/**
 * THE PERIOD VIEW (count 5) — the five component measures, each its own figure,
 * and the honest heading for payments that predate the lock.
 */
export interface Aer360PeriodView {
  from: string;
  to: string;
  baseCurrency: string;
  baseDecimals: number;
  realm: Realm;
  measures: PeriodMeasureView[];
  /**
   * Payments recorded before values were locked. Null when there are none — an
   * empty heading on a screen is a question a reader has to answer for
   * themselves.
   */
  preLock: {
    heading: string;
    sentence: string;
    paymentCount: number;
    quantities: UnlockedQuantityView[];
  } | null;
  /** The two moments the holdings measure actually read, so it can say when. */
  holdings: {
    openingAsOf: string | null;
    closingAsOf: string | null;
  };
  /**
   * THE MOVEMENT OF THE ESTATE, IN ITS FIVE PARTS (spec 78, count 3).
   *
   * The reviewer asked for the five component parts "the same way in
   * consolidations and wallets", with the total being 1+3−2−4+5. This is that
   * answer for the whole estate, in the same shape and the same vocabulary the
   * wallets room states its own: the four transaction parts at the values locked
   * when the money moved, and the fifth as the remainder against the change in
   * the valuation of everything held.
   *
   * It stands BESIDE the five measures above rather than replacing them, and the
   * two are not the same reading: the `holdings_change` measure is the whole
   * movement — the difference between the two valuations — while the fifth part
   * here is the piece of it the four transactions do not explain. Both are
   * stated, each says what it is, and neither is quietly relabelled as the other.
   */
  movement: MovementInFiveView;
  /** The period these figures answer, cut in the reader's own zone (spec 78). */
  period: ReportPeriodView;
  computedAt: string;
  /** The display lens, exactly as every other consolidation view carries it. */
  display: Aer360DisplayLens;
}

/**
 * A STANDING RATE (count 1): a price this platform sets rather than reads.
 *
 * Today there is exactly one — AERX, which no market quotes — and it is the
 * founder's to set. It is a rate like any other on the wire: it carries who set
 * it and when, so a figure priced from it can say where it came from in the same
 * breath as a figure priced from a feed.
 */
export interface StandingRateView {
  asset: string;
  quote: string;
  /** Integer, scaled 1e8. */
  rateE8: string;
  setBy: string | null;
  setAt: string;
}

/** The API's error body. A refusal, verbatim. */
export interface ApiErrorBody {
  error: Refusal;
}
