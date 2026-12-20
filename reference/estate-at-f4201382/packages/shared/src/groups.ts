/**
 * GROUPS OF ADDRESSES AND GROUPS OF WALLETS, IN WORDS (Spec AER360-GROUP-1).
 *
 * The list of 10 December 2026, its second item, "Segregated wallets and
 * address books", as the paper of that day proposed it: "One mechanism, the
 * group, used twice: groups of addresses and groups of wallets. A wallet
 * group is bound to the address groups it may pay, so a client's wallets see
 * only that client's book. ... Creating a group, and adding to or removing
 * from one, is an action approved under the charter and kept in the trail."
 *
 * This file holds what a person reads of the groups: the kinds of change and
 * the family of the charter's change law each belongs to, the sentence of
 * each change, how a change that waits is said, what a wallet in a group
 * pays, and the refusal of a payment a wallet's group does not hold. The
 * server that judges and the pages that say it use one set of words.
 *
 * WHOSE RULE IT IS. The groups are kept by the estate alone, in AER 360. The
 * access platform knows nothing of them and does not hold this rule, and no
 * sentence here says or lets a person understand that it does.
 *
 * NO FIGURE IS HERE. How many people a change takes is the client's own
 * answer in its charter, read by the server from the estate's change
 * governance and handed to these sentences.
 */
import { refusal, type Refusal } from './refusals.js';
import type { SetState } from './states.js';

/** The two things a group holds. One mechanism, used twice. */
export const GROUP_KINDS = ['addresses', 'wallets'] as const;
export type GroupKind = (typeof GROUP_KINDS)[number];

/** How each kind of group is called in a sentence. */
export const GROUP_KIND_SAID: Readonly<Record<GroupKind, string>> = Object.freeze({
  addresses: 'group of addresses',
  wallets: 'group of wallets',
});

/**
 * THE TWO FAMILIES OF CHANGE, by the charter's own question on each.
 *
 * A change to a group of addresses is a change to the book: the family of the
 * approved lists. A change to a group of wallets, or to a binding, changes
 * what a wallet may pay: the family of the money rules. The second is a
 * judgment call, said in those words in the pull request.
 */
export const GROUP_CHANGE_FAMILIES = ['approved_lists', 'money_rules'] as const;
export type GroupChangeFamily = (typeof GROUP_CHANGE_FAMILIES)[number];

/** Each family as a sentence names it. */
export const GROUP_CHANGE_FAMILY_SAID: Readonly<Record<GroupChangeFamily, string>> = Object.freeze({
  approved_lists: 'the approved lists',
  money_rules: 'the money rules',
});

/** Every change the groups know, and its family. */
export const GROUP_CHANGE_KINDS = Object.freeze({
  'address_group.make': 'approved_lists',
  'address_group.rename': 'approved_lists',
  'address_group.end': 'approved_lists',
  'address_group.put_address': 'approved_lists',
  'address_group.take_address': 'approved_lists',
  'wallet_group.make': 'money_rules',
  'wallet_group.rename': 'money_rules',
  'wallet_group.end': 'money_rules',
  'wallet_group.put_wallet': 'money_rules',
  'wallet_group.take_wallet': 'money_rules',
  'binding.make': 'money_rules',
  'binding.end': 'money_rules',
} as const);
export type GroupChangeKind = keyof typeof GROUP_CHANGE_KINDS;

export function isGroupChangeKind(kind: string): kind is GroupChangeKind {
  return Object.prototype.hasOwnProperty.call(GROUP_CHANGE_KINDS, kind);
}

/** A change as a request names it and as its row keeps it: the kind, and the rows it is about. */
export type GroupChangeWhat =
  | { kind: 'address_group.make' | 'wallet_group.make'; name: string }
  | { kind: 'address_group.rename' | 'wallet_group.rename'; groupId: string; name: string }
  | { kind: 'address_group.end' | 'wallet_group.end'; groupId: string }
  | { kind: 'address_group.put_address' | 'address_group.take_address'; groupId: string; payeeAddressId: string }
  | { kind: 'wallet_group.put_wallet' | 'wallet_group.take_wallet'; groupId: string; walletId: string }
  | { kind: 'binding.make' | 'binding.end'; walletGroupId: string; addressGroupId: string };

/** The names a change's sentence is said with, read by the server from the estate's own rows. */
export interface GroupChangeNamed {
  kind: GroupChangeKind;
  /** The group's name as it stands (or, for a making, the name asked). */
  group?: string;
  /** The new name, for a renaming. */
  newName?: string;
  /** A payee's address: whose, on which network, and the address in full. */
  payee?: string;
  chain?: string;
  address?: string;
  /** A wallet, as the register names it. */
  wallet?: string;
  /** The two groups of a binding. */
  walletGroup?: string;
  addressGroup?: string;
  /** For an ending: how many members and bindings end with the group. */
  members?: number;
  bindings?: number;
}

const q = (name: string | undefined): string => `“${name ?? ''}”`;
const counted = (n: number, one: string, many: string): string => (n === 1 ? `1 ${one}` : `${n} ${many}`);

/**
 * WHAT A CHANGE IS, in one sentence, as the page says it before it is agreed,
 * as the trail keeps it, and as it is said when it is carried out. It says
 * what follows from the change where that is not plain from its name.
 */
export function groupChangeSaid(n: GroupChangeNamed): string {
  switch (n.kind) {
    case 'address_group.make':
      return `Make the group of addresses ${q(n.group)}. It holds nothing and is bound to nothing until further changes say so.`;
    case 'wallet_group.make':
      return `Make the group of wallets ${q(n.group)}. It holds no wallet and is bound to no group of addresses until further changes say so.`;
    case 'address_group.rename':
      return `Rename the group of addresses ${q(n.group)} to ${q(n.newName)}. Nothing else of it changes.`;
    case 'wallet_group.rename':
      return `Rename the group of wallets ${q(n.group)} to ${q(n.newName)}. Nothing else of it changes.`;
    case 'address_group.end':
      return (
        `End the group of addresses ${q(n.group)}. It is ended and never erased: ${counted(n.members ?? 0, 'address leaves it', 'addresses leave it')} and ` +
        `${counted(n.bindings ?? 0, 'binding to it ends', 'bindings to it end')}, each keeping its dates. A group of wallets left bound to nothing pays nothing.`
      );
    case 'wallet_group.end':
      return (
        `End the group of wallets ${q(n.group)}. It is ended and never erased: ${counted(n.members ?? 0, 'wallet leaves it', 'wallets leave it')} and ` +
        `${counted(n.bindings ?? 0, 'binding of it ends', 'bindings of it end')}, each keeping its dates. A wallet that leaves it stands in no group and pays the estate’s whole book again.`
      );
    case 'address_group.put_address':
      return `Put the address of ${n.payee ?? 'a payee'} on ${n.chain ?? ''}, ${n.address ?? ''}, in the group of addresses ${q(n.group)}. Every group of wallets bound to ${q(n.group)} may then pay it while it stands approved.`;
    case 'address_group.take_address':
      return `Take the address of ${n.payee ?? 'a payee'} on ${n.chain ?? ''}, ${n.address ?? ''}, out of the group of addresses ${q(n.group)}. A wallet whose group reaches it only through ${q(n.group)} no longer pays it.`;
    case 'wallet_group.put_wallet':
      return `Put ${n.wallet ?? 'a wallet'} in the group of wallets ${q(n.group)}. It then pays only the approved addresses of the groups of addresses ${q(n.group)} is bound to, and nothing else.`;
    case 'wallet_group.take_wallet':
      return `Take ${n.wallet ?? 'a wallet'} out of the group of wallets ${q(n.group)}. It then stands in no group and pays the estate’s whole book again, as your charter says of destinations.`;
    case 'binding.make':
      return `Bind the group of wallets ${q(n.walletGroup)} to the group of addresses ${q(n.addressGroup)}: the wallets of ${q(n.walletGroup)} may then pay the approved addresses of ${q(n.addressGroup)}.`;
    case 'binding.end':
      return `End the binding of the group of wallets ${q(n.walletGroup)} to the group of addresses ${q(n.addressGroup)}: the wallets of ${q(n.walletGroup)} no longer pay an address they reach only through ${q(n.addressGroup)}.`;
  }
}

/* ─── a change that waits, and what became of one ───────────────────────── */

function namedList(names: readonly string[]): string {
  if (names.length <= 1) return names.join('');
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

function peopleCounted(n: number): string {
  return n === 1 ? '1 person' : `${n} people`;
}

/** How a change that waits stands: who asked, how many have agreed and how many more must. */
export function groupChangeWaitingSaid(args: { askedBy: string; required: number; agreedBy: readonly string[]; family: GroupChangeFamily }): string {
  const remaining = Math.max(0, args.required - args.agreedBy.length);
  const agreed = args.agreedBy.length === 0 ? 'Nobody has agreed yet' : `${namedList(args.agreedBy)} ${args.agreedBy.length === 1 ? 'has' : 'have'} agreed`;
  return (
    `This change was asked by ${args.askedBy} and is waiting on agreement. It takes ${peopleCounted(args.required)}: the number your charter set for changing ${GROUP_CHANGE_FAMILY_SAID[args.family]}. ` +
    `${agreed}, and ${peopleCounted(remaining)} more must agree before it takes effect. Nothing of it has taken effect.`
  );
}

/** What the press that only asks is answered. */
export function groupChangeAskedSaid(args: { askedBy: string; required: number; agreedBy: readonly string[]; family: GroupChangeFamily }): string {
  return `This press changed nothing. ${groupChangeWaitingSaid(args)}`;
}

/** What one agreement that does not yet meet the count is answered. */
export function groupChangeAgreedSaid(args: { askedBy: string; required: number; agreedBy: readonly string[]; family: GroupChangeFamily }): string {
  return `Your agreement was recorded. ${groupChangeWaitingSaid(args)}`;
}

/**
 * What is said when a change is carried out: by whose agreement, and under
 * which count. No change is carried out by a press alone (security reading
 * of 12d4058, finding 3): under a count of one it is one person's agreement,
 * by their own passkey, and it is said as that, the person who asked named
 * as the one who agreed where they are the same.
 */
export function groupChangeCarriedOutSaid(args: { askedBy: string; required: number; agreedBy: readonly string[]; family: GroupChangeFamily }): string {
  return (
    `This change was carried out. It was asked by ${args.askedBy} and agreed to by ${namedList(args.agreedBy)}: ` +
    `${peopleCounted(args.required)}, the number your charter set for changing ${GROUP_CHANGE_FAMILY_SAID[args.family]}.`
  );
}

/**
 * Said with an agreement where an earlier one no longer counts (security
 * reading of 12d4058, finding 2): the person who gave it is no longer among
 * those who may sign the change, as the estate's change governance holds
 * them when this agreement is given. The trail keeps that they agreed.
 */
export function groupChangeNoLongerCountedSaid(names: readonly string[]): string {
  return `The agreement of ${namedList(names)} no longer counts: ${names.length === 1 ? 'that person is' : 'they are'} no longer among the people who may sign this change.`;
}

/**
 * WHY THE APPROVAL LAW DOES NOT COUNT A PERSON'S AGREEMENT TO A CHANGE, in
 * the four causes of the one shared decision (`services/approvallaw.ts`, on
 * the server, whose vocabulary this mirrors and does not judge).
 */
export const GROUP_AGREEMENT_NOT_COUNTED_CAUSES = ['not_named', 'charter_answered_no', 'quorum_needs_another', 'charter_silent'] as const;
export type GroupAgreementNotCountedCause = (typeof GROUP_AGREEMENT_NOT_COUNTED_CAUSES)[number];

/**
 * Said with an agreement where an earlier one no longer counts BY THE
 * APPROVAL LAW (Spec AER360-GROUP-2, finding 2): the person who gave it may
 * still sign the change, and the law, asked again at this agreement with the
 * change's own asker and the governance as it stands, no longer counts them
 * as one of the eyes. The plain case is the person who asked, under a
 * charter rewritten while the change waited to answer that the person who
 * submits may not approve. It says whose agreement, and which of the law's
 * causes it was. The trail keeps that they agreed.
 */
export function groupChangeNotCountedByTheLawSaid(name: string, because: GroupAgreementNotCountedCause): string {
  const lead = `The agreement of ${name} no longer counts: `;
  switch (because) {
    case 'not_named':
      return `${lead}that person is no longer among the people who may sign this change.`;
    case 'charter_answered_no':
      return `${lead}${name} asked for this change, and your charter now answers that the person who submits may not also approve, so the agreement of the person who asked is not one of those this change takes.`;
    case 'quorum_needs_another':
      return `${lead}${name} asked for this change, and as your charter stands now the number this change takes needs a person other than the one who asked, and nobody else is named who may sign it.`;
    case 'charter_silent':
      return `${lead}${name} asked for this change, and nothing your estate has written could be read to answer whether the person who submits may also approve; until it can, the agreement of the person who asked is not counted.`;
  }
}

/** What a withdrawal is answered. */
export function groupChangeWithdrawnSaid(args: { by: string }): string {
  return `This change was withdrawn by ${args.by}. Nothing was changed.`;
}

/** What is said of a change that could no longer be carried out as the estate's record stood when its count was met. */
export function groupChangeOvertakenSaid(why: string): string {
  return `This change was not carried out, and it no longer waits: ${why} Nothing was changed. Ask for it again if it is still wanted.`;
}

/** Said where the count for a family could not be read, before any press. */
export const GROUP_COUNT_NOT_READ_SAID =
  'How many people must agree to this change is your charter’s answer, and it could not be read just now. Until it can be read a change is refused: it is never carried out by one press in its place.';

/**
 * Said in the count's place to a person who may ask for no change of the
 * groups (security reading of 12d4058, finding 7): the count is read from the
 * estate's change governance for a person who may press, and not for a read
 * that only shows the groups. It says that it was not read, and never that
 * it could not be.
 */
export const GROUP_COUNT_NOT_ASKED_SAID =
  'How many people must agree to a change of the groups is your charter’s answer. It is read for a person who may ask for a change, and was not read for this page.';

/** What the page says of the count before any press. */
export function groupCountSaid(args: { required: number; family: GroupChangeFamily }): string {
  // A PRESS ONLY ASKS, UNDER EVERY COUNT (security reading of 12d4058, finding 3): under a count of one too, a change
  // takes effect on an agreement under a passkey, and never on a press with a session alone.
  return args.required === 1
    ? `Your charter set one person for changing ${GROUP_CHANGE_FAMILY_SAID[args.family]}: a press asks for a change, and it takes effect only when one person who may sign such a change has agreed, by their own passkey.`
    : `Your charter set ${args.required} people for changing ${GROUP_CHANGE_FAMILY_SAID[args.family]}: a press asks for a change, and it takes effect only when that many have agreed, each by their own passkey.`;
}

/* ─── the approved runs a change will undo ──────────────────────────────── */

/**
 * WHAT A CHANGE SAYS OF THE APPROVED RUNS, one of three things and never
 * silence: the approved runs whose payments the groups would no longer hold
 * once it is carried out, by their references; or that it undoes none; or
 * that the estate's runs could not be read, so they are not known.
 *
 * The group's rule refuses under every answer the charter gives of
 * destinations, so the charter is not read to name these runs.
 */
export const GROUP_CHANGE_RUNS_SAYINGS = ['undoes', 'none', 'not_known'] as const;
export type GroupChangeRunsSaying = (typeof GROUP_CHANGE_RUNS_SAYINGS)[number];

export interface GroupChangeRunView {
  id: string;
  reference: string;
  status: SetState;
}

export interface GroupChangeRunsView {
  saying: GroupChangeRunsSaying;
  runs: GroupChangeRunView[];
  said: string;
}

function runsNamed(runs: ReadonlyArray<Pick<GroupChangeRunView, 'reference' | 'status'>>): string {
  return namedList(
    runs.map((run) => {
      const reference = run.reference.trim() === '' ? 'a run with no reference' : `“${run.reference}”`;
      return `${reference} (${run.status === 'executing' ? 'being paid now' : 'approved and not yet paid'})`;
    }),
  );
}

export function groupChangeRunsSaid(args: { saying: GroupChangeRunsSaying; runs: ReadonlyArray<Pick<GroupChangeRunView, 'reference' | 'status'>>; when: 'waiting' | 'carried_out' }): string {
  if (args.saying === 'not_known') {
    return 'The estate’s payment runs could not be read just now, so the approved runs this change undoes are not known. Each payment is judged by the groups as they stand before it is signed.';
  }
  if (args.saying === 'none' || args.runs.length === 0) {
    return args.when === 'waiting'
      ? 'As the runs stand now, carrying this change out undoes no payment of an approved run.'
      : 'When it was carried out, this change undid no payment of an approved run.';
  }
  const one = args.runs.length === 1;
  const lead =
    args.when === 'waiting'
      ? `Carrying this change out will undo payments of ${one ? 'one approved run' : `${args.runs.length} approved runs`}`
      : `This change undid payments of ${one ? 'one approved run' : `${args.runs.length} approved runs`}`;
  const tail =
    args.when === 'waiting'
      ? 'Until it is carried out those payments can still be signed. Once it is, each is judged by the groups before it is signed and is not signed.'
      : 'Each is judged by the groups before it is signed and is not signed; the rest of its run goes on.';
  return `${lead}: ${runsNamed(args.runs)}. ${tail}`;
}

/* ─── what the pages are told ───────────────────────────────────────────── */

/** One agreement, by the name the record holds for the sign-in. */
export interface GroupAgreementView {
  by: string;
  at: string;
}

export type GroupChangeState = 'waiting' | 'carried_out' | 'withdrawn' | 'overtaken';

/** A change, as the page shows it and as each of its roads answers it. */
export interface GroupChangeView {
  id: string;
  kind: GroupChangeKind;
  family: GroupChangeFamily;
  state: GroupChangeState;
  /** What the change is, in one sentence. */
  said: string;
  askedBy: string;
  askedAt: string;
  approvalsRequired: number;
  agreed: GroupAgreementView[];
  remaining: number;
  /** How it stands, in one sentence. */
  standing: string;
  /** The approved runs it will undo, or undid. */
  runs: GroupChangeRunsView;
  /** The groups it is about, for the page to show it beside them. */
  groupIds: string[];
  /** (Spec AER360-GROUP-2, finding 3) The fingerprint of the digest the agreeing passkeys sign: `groupChangeFingerprint`. */
  fingerprint: string;
  /** What the passkey signs, said so that it can be matched with what is read: the fingerprint, and the ids of the groups the change is about. */
  signedSaid: string;
}

/*
 * ─── WHAT IS READ, AND WHAT IS SIGNED (Spec AER360-GROUP-2, finding 3) ──────
 *
 * A person agrees to a change by a sentence built from names. Their passkey
 * signs a digest of the estate, the change's own row, its ceremony and the
 * ids of what it is about. So the agreeing page shows, beside each change
 * that waits, a short fingerprint taken from that digest and the ids of the
 * groups it is about, and shows each group's id under its name: two groups a
 * person takes for one another by their names are told apart by their ids.
 *
 * TWO LENGTHS, TECHNICAL CONSTANTS OF THE PAGE AND NO RULE OF ANY CHARTER'S:
 * how many characters of the digest the fingerprint shows, and how many of a
 * group's id are shown. Each is enough to tell one row from another on a
 * page a person reads, and short enough to be read and compared by eye.
 */
/** How many hexadecimal characters of a change's digest its fingerprint shows. */
export const GROUP_CHANGE_FINGERPRINT_CHARACTERS = 12;
/** How many hexadecimal characters of a group's id are shown beside its name. */
export const GROUP_ID_SHOWN_CHARACTERS = 8;

/** The fingerprint of a change: the first characters of the digest its agreeing passkeys sign, in groups of four. */
export function groupChangeFingerprint(digest: string): string {
  const head = digest.replace(/^0x/, '').slice(0, GROUP_CHANGE_FINGERPRINT_CHARACTERS).toLowerCase();
  return head.match(/.{1,4}/g)?.join('-') ?? '';
}

/** A group's id as the page shows it: its first characters. */
export function groupIdShown(id: string): string {
  return id.replace(/-/g, '').slice(0, GROUP_ID_SHOWN_CHARACTERS).toLowerCase();
}

/** Said under a group's name, where the group is shown. */
export function groupIdSaid(id: string): string {
  return `Id ${groupIdShown(id)}`;
}

/** Said beside a change that waits: what the passkey signs, its fingerprint, and the ids of the groups it is about. */
export function groupChangeSignedSaid(args: { fingerprint: string; groupIds: readonly string[] }): string {
  const ids = args.groupIds.map((id) => groupIdShown(id));
  const about =
    ids.length === 0
      ? 'It is about no group that stands yet.'
      : ids.length === 1
        ? `It is about the group with the id ${ids[0]}.`
        : `It is about the groups with the ids ${namedList(ids)}.`;
  return (
    `Your passkey signs a digest of this estate, this change and the ids of what it is about: a group that stands is in it by its id, never by its name. ` +
    `This change’s fingerprint, the first characters of that digest, is ${args.fingerprint}. ${about} Each group on this page shows its id under its name; match them before you agree.`
  );
}

/** What every road of a change answers: the change as it now stands, and one sentence of what the press did. */
export interface GroupChangeAnswer {
  change: GroupChangeView;
  carriedOut: boolean;
  sentence: string;
}

export interface NamedGroup {
  id: string;
  name: string;
}

/** An address as a group of addresses holds it. */
export interface AddressGroupMemberView {
  payeeAddressId: string;
  payee: string;
  chain: string;
  address: string;
  /** How the address stands with the approved list in the estate's own record. */
  whitelistStatus: string;
  /** Said where the address no longer stands approved; null where it does. */
  notPaidSaid: string | null;
  since: string;
}

export interface AddressGroupView extends NamedGroup {
  members: AddressGroupMemberView[];
  /** The groups of wallets bound to it. */
  boundBy: NamedGroup[];
  since: string;
}

export interface WalletGroupMemberView {
  walletId: string;
  /** The wallet as the register names it. */
  wallet: string;
  since: string;
}

export interface WalletGroupView extends NamedGroup {
  members: WalletGroupMemberView[];
  /** The groups of addresses it is bound to. */
  pays: NamedGroup[];
  /** What its wallets pay, in one sentence; said plainly where it is bound to nothing. */
  paysSaid: string;
  since: string;
}

/** How many people a change of one family takes, as the page is told before any press. */
export interface GroupCountView {
  approvalsRequired: number | null;
  /** The sentence of the count; or, where it could not be read, that it could not; or, where it was not asked for, that it was not. */
  said: string;
  notRead: boolean;
  /** True where the count was not asked for at all: the reader may ask for no change (finding 7). Absent otherwise. */
  notAsked?: boolean;
}

/** A wallet of the estate, as the Groups page and the wallets' pages are told of it. */
export interface WalletGroupingView {
  walletId: string;
  wallet: string;
  group: NamedGroup | null;
  pays: NamedGroup[];
  said: string;
}

/** An approved address that can be put in a group. */
export interface GroupableAddressView {
  payeeAddressId: string;
  payee: string;
  chain: string;
  address: string;
}

export interface GroupsView {
  addressGroups: AddressGroupView[];
  walletGroups: WalletGroupView[];
  /** Every change that waits, oldest first. */
  waiting: GroupChangeView[];
  counts: Record<GroupChangeFamily, GroupCountView>;
  /** Every wallet in the reader's sight, with its group or that it is in none. */
  wallets: WalletGroupingView[];
  /** The approved addresses in the reader's book. */
  addresses: GroupableAddressView[];
  /** Whose rule this is. */
  heldBy: string;
  /** Said to a person whose sight is narrowed: that they are shown the groups of their own wallets. Null for a person of the whole estate. */
  narrowedSaid: string | null;
}

/* ─── what a wallet pays ────────────────────────────────────────────────── */

/** Whose rule the groups' rule is. Said in the record, in the manual, on the page and in every refusal. */
export const GROUPS_RULE_HELD_BY =
  'The groups are kept by your estate in AER 360 alone, and AER 360 holds their rule before a payment is signed. The access platform knows nothing of the groups and does not hold this rule.';

export const WALLET_IN_NO_GROUP_SAID =
  'This wallet is in no group of wallets, so it pays the estate’s whole book, as your charter says of destinations.';

/** What a wallet in a group pays; said plainly where its group is bound to nothing. */
export function walletGroupPaysSaid(args: { group: string; pays: readonly string[] }): string {
  if (args.pays.length === 0) {
    return `This wallet is in the group of wallets ${q(args.group)}, which is bound to no group of addresses, so it pays nothing until ${q(args.group)} is bound to one.`;
  }
  const groups = namedList(args.pays.map((name) => q(name)));
  return `This wallet is in the group of wallets ${q(args.group)} and pays only the approved addresses of ${args.pays.length === 1 ? 'the group of addresses' : 'the groups of addresses'} ${groups}. Your charter’s rule for destinations is judged first; the group can only refuse what the charter would have paid.`;
}

/** The same, said of the group itself where it is shown. */
export function walletGroupBoundSaid(args: { group: string; pays: readonly string[] }): string {
  if (args.pays.length === 0) {
    return `${q(args.group)} is bound to no group of addresses, so its wallets pay nothing until it is bound to one.`;
  }
  return `The wallets of ${q(args.group)} pay only the approved addresses of ${namedList(args.pays.map((name) => q(name)))}.`;
}

/** Said on a wallet where the estate's groups could not be read: that it is not known here, and never that the wallet is in no group. */
export const WALLET_GROUP_NOT_READ =
  'The estate’s groups could not be read just now, so whether this wallet stands in a group of wallets, and what it then pays, is not known here. Nothing was changed.';

/** Said beside an address a group still names and that no longer stands approved. */
export const GROUP_ADDRESS_NOT_APPROVED_SAID =
  'This address no longer stands approved, so it is paid by no rule of a group, though this group still names it. Approved again, it is paid again by the groups that name it.';

/** Said to a person whose sight is narrowed, where payees are shown, and every wallet they may see stands in a group of wallets. */
export const BOOK_NARROWED_SAID =
  'You are shown the addresses your wallets pay: those in the groups of addresses your wallets’ group is bound to. The estate may hold others.';

/**
 * A NARROWED PERSON'S SIGHT OF THE BOOK NEVER FALLS OPEN (Spec
 * AER360-GROUP-2, finding 1; the owner's ruling of 18 December 2026, "repair
 * it"). The estate's whole book is shown only to a person whose sight is not
 * narrowed. A narrowed person is shown the books of the groups their wallets
 * stand in, whatever the standing of those wallets, and an empty book where
 * none of their wallets stands in a group. Each of the three sentences below
 * says what is shown and why, and who can change it; none of them says that
 * a person is shown what their wallets pay where that is not so.
 */
/** Said where no wallet the person may see stands in a group of wallets, a person who may see no wallet among them: the book is empty, why, and who can change that. */
export const BOOK_NARROWED_NO_GROUP_SAID =
  'You are shown no address here. Your sight is narrowed to a part of the estate, and a person whose sight is narrowed is shown the addresses in the groups of addresses their wallets’ groups are bound to; no wallet you may see stands in a group of wallets. ' +
  'The estate’s whole book is shown only to a person who may see the whole estate. ' +
  'On the Groups page, the people your charter names for changing the money rules can put a wallet in a group of wallets and bind that group to a group of addresses, in the number of people your charter set.';

/** Said where some wallet the person may see stands in a group and another, which stands active, stands in none. */
export const BOOK_NARROWED_SOME_IN_NO_GROUP_SAID =
  'You are shown the addresses in the groups of addresses your wallets’ groups are bound to. A wallet you may see stands in no group of wallets: it pays the estate’s whole book, and the whole book is shown only to a person who may see the whole estate, so that wallet brings no address here. ' +
  'On the Groups page, the people your charter names for changing the money rules can put it in a group of wallets, in the number of people your charter set. The estate may hold other addresses.';

/** Said after either of the two sentences of a book that is shown, where a wallet in a group no longer stands active in the register. */
export const BOOK_NARROWED_WALLET_NOT_ACTIVE_SAID =
  'A wallet you may see that no longer stands active in the register is still in its group of wallets until a change takes it out, so its group’s addresses are still shown.';

/**
 * WHAT A NARROWED PERSON IS TOLD OF THE BOOK THEY ARE SHOWN, by the wallets
 * in their sight: how many stand in a group of wallets, whatever their
 * standing in the register; how many of those no longer stand active; and
 * how many stand active in no group.
 */
export function bookNarrowedSaid(args: { inGroups: number; inGroupsNotActive: number; activeInNoGroup: number }): string {
  if (args.inGroups === 0) return BOOK_NARROWED_NO_GROUP_SAID;
  const shown = args.activeInNoGroup === 0 ? BOOK_NARROWED_SAID : BOOK_NARROWED_SOME_IN_NO_GROUP_SAID;
  return args.inGroupsNotActive === 0 ? shown : `${shown} ${BOOK_NARROWED_WALLET_NOT_ACTIVE_SAID}`;
}

/** Said on the Groups page to a person whose sight is narrowed. */
export const GROUPS_NARROWED_SAID =
  'You are shown the groups of the wallets you may see, and the groups of addresses they are bound to. The estate may hold others.';

/* ─── the refusal of a payment a wallet's group does not hold ───────────── */

/**
 * WHY A WALLET'S GROUP DOES NOT HOLD A PAYMENT, four facts with four cures:
 *
 *   `bound_to_nothing`      the wallet's group is bound to no group of
 *                           addresses, so the wallet pays nothing;
 *   `address_outside`       the address stands in no group of addresses the
 *                           wallet's group is bound to;
 *   `one_off`               the payment was entered as a one-off: an address
 *                           chosen from no list stands in no group;
 *   `address_not_approved`  a bound group names the address, and it no longer
 *                           stands approved, so no rule of a group pays it.
 */
export const WALLET_GROUP_REFUSAL_REASONS = ['bound_to_nothing', 'address_outside', 'one_off', 'address_not_approved'] as const;
export type WalletGroupRefusalReason = (typeof WALLET_GROUP_REFUSAL_REASONS)[number];

/** The doors the rule is judged at. A run's creation is judged by its review. */
export type WalletGroupDoor = 'review' | 'payment' | 'release';

const NOT_DONE_AT: Readonly<Record<WalletGroupDoor, string>> = Object.freeze({
  review: 'So this payment is refused, and a run that carries it is not created.',
  payment: 'So it was not signed: nothing was built or asked of the signing service, and nothing left. The rest of its run goes on.',
  release: 'So this held payment was not released: nothing was completed, nothing left, and it stays held.',
});

export interface WalletGroupRefusalArgs {
  reason: WalletGroupRefusalReason;
  door: WalletGroupDoor;
  /** The wallet that pays, as the register names it. */
  wallet: string;
  /** The wallet's group, by name. */
  walletGroup: string;
  /** The groups of addresses the wallet's group is bound to, by name. */
  boundTo: readonly string[];
  chain: string;
  address: string;
}

/**
 * THE SENTENCE: that it is this wallet's group that does not hold the
 * address, which group, what was not done at this door, whose rule it is,
 * and who can change it and how.
 */
export function walletGroupRefusalSentence(a: WalletGroupRefusalArgs): string {
  const bound = namedList(a.boundTo.map((name) => q(name)));
  const stands = `${a.wallet} stands in the group of wallets ${q(a.walletGroup)}`;
  // "It" is the charter, named just before each of these in the sentence's last part.
  const moneyRules = 'those it names for the money rules';
  let fact: string;
  let cure: string;
  switch (a.reason) {
    case 'bound_to_nothing':
      fact = `${stands}, and that group is bound to no group of addresses, so this wallet pays nothing: its group holds no address, ${a.address} on ${a.chain} among them.`;
      cure = `${moneyRules} bind the group to a group of addresses that holds this address, or take the wallet out`;
      break;
    case 'one_off':
      fact = `${stands}, and this payment to ${a.address} on ${a.chain} was entered as a one-off. A one-off is an address chosen from no list and stands in no group of addresses, so this wallet’s group does not hold it.`;
      cure = `enter the payment to a payee’s approved address in a group of addresses that group is bound to, not as a one-off; or ${moneyRules} take the wallet out`;
      break;
    case 'address_not_approved':
      fact = `${stands}, and a group of addresses that group is bound to names ${a.address} on ${a.chain}, but that address no longer stands approved. An address that is not approved is paid by no rule of a group, whatever group still names it, so this wallet’s group does not hold it.`;
      cure = `have the address approved again on the Payees page; or ${moneyRules} take the wallet out`;
      break;
    case 'address_outside':
      fact = `${stands}, and it is this wallet’s group that does not hold ${a.address} on ${a.chain}: it stands in no group of addresses that group is bound to (${bound}).`;
      cure = `those it names for the approved lists put the address in a group that group is bound to, or ${moneyRules} bind it to one that holds the address or take the wallet out`;
      break;
  }
  // KEPT SHORT ON PURPOSE, AND THE GROUP NAMED IN FULL ONCE: a payment refused before signing keeps its reason on its
  // own row, and the walk keeps a thousand characters of it (`execution.ts`). The whole of this sentence, with its
  // code before it, fits there with names as long as a name may be; the shared suite holds that.
  return (
    `${fact} A wallet in a group pays only what its group holds, whatever your charter allows elsewhere. ${NOT_DONE_AT[a.door]} ` +
    `This rule is your own estate’s, held by AER 360; the access platform does not hold it. ` +
    `To change that, on the Groups page, in the number of people your charter set: ${cure}.`
  );
}

/** The refusal itself, with what was read at the judgment in the detail. */
export function walletGroupRefusal(a: WalletGroupRefusalArgs & { walletId: string; walletGroupId: string; isOneOff: boolean; whitelistMode?: string | null; listStatus?: string | null; rowIndex?: number }): Refusal {
  return refusal('WALLET_GROUP_DOES_NOT_HOLD_ADDRESS', {
    message: walletGroupRefusalSentence(a),
    detail: {
      reason: a.reason,
      door: a.door,
      chain: a.chain,
      address: a.address,
      walletId: a.walletId,
      wallet: a.wallet,
      walletGroupId: a.walletGroupId,
      walletGroup: a.walletGroup,
      boundTo: a.boundTo.join(', '),
      enteredAs: a.isOneOff ? 'a declared one-off' : 'a payee’s address',
      heldBy: 'this estate’s groups, in AER 360',
      whitelistMode: a.whitelistMode ?? 'no rule authored',
      ...(a.listStatus ? { listStatus: a.listStatus } : {}),
    },
    provenance: { source: 'wallet_groups', reference: a.walletGroupId },
    ...(a.rowIndex === undefined ? {} : { rowIndex: a.rowIndex }),
  });
}

/* ─── a payment the rule could not be judged for ────────────────────────── */

/**
 * WHY THE WALLET THAT PAYS COULD NOT BE NAMED AS ONE ROW OF THE REGISTER
 * (security reading of 12d4058, finding 1). Until that finding each of these
 * was read as "a wallet in no group", and the payment was paid on the
 * charter's rule alone, the estate's whole book and a one-off among it, with
 * nothing refused and nothing written. Where the estate holds any wallet in a
 * group of wallets, none of them is read so now: the payment is not judged.
 *
 *   `wallet_named_is_no_row`        the run names a wallet that is no row of
 *                                   the estate's register;
 *   `key_wallet_is_no_row`          a key holds the address, and its wallet is
 *                                   no row of the register;
 *   `address_of_no_wallet`          the run names no wallet, no key holds the
 *                                   address, and it is not the funding
 *                                   wallet's address;
 *   `funding_wallet_no_row`         the address is the funding wallet's, and
 *                                   no row of the register is that wallet;
 *   `funding_wallet_several_rows`   more than one row of the register carries
 *                                   the funding wallet's address.
 */
export const PAYING_WALLET_NOT_NAMED_CAUSES = [
  'wallet_named_is_no_row',
  'key_wallet_is_no_row',
  'address_of_no_wallet',
  'funding_wallet_no_row',
  'funding_wallet_several_rows',
] as const;
export type PayingWalletNotNamedCause = (typeof PAYING_WALLET_NOT_NAMED_CAUSES)[number];

const NOT_NAMED_BECAUSE: Readonly<Record<PayingWalletNotNamedCause, string>> = Object.freeze({
  wallet_named_is_no_row: 'the run names a wallet that is no row of the register',
  key_wallet_is_no_row: 'the key that holds the address it leaves from belongs to no wallet of the register',
  address_of_no_wallet: 'no wallet of the register holds the address it leaves from, and that address is not the funding wallet’s',
  funding_wallet_no_row: 'it leaves from the funding wallet’s address, and the register holds no row that is the funding wallet',
  funding_wallet_several_rows: 'it leaves from the funding wallet’s address, and more than one row of the register carries that address',
});

const NOT_JUDGED_AT: Readonly<Record<WalletGroupDoor, string>> = Object.freeze({
  review: 'So this payment is refused, and a run that carries it is not created.',
  payment: 'So it was not signed: nothing was built or asked of the signing service, and nothing left. It stays queued, and is judged again when the run is retried.',
  release: 'So this held payment was not released: nothing was completed, nothing left, and it stays held.',
});

export interface PayingWalletNotNamedArgs {
  cause: PayingWalletNotNamedCause;
  door: WalletGroupDoor;
  chain: string;
  address: string;
}

/**
 * THE SENTENCE: that the wallet could not be named and why, that the payment
 * was therefore not judged and is not paid as a wallet in no group, what was
 * not done at this door, whose rule it is, and where it is put right. Short
 * enough, with its code before it, for the thousand characters a payment's
 * reason keeps on its row.
 */
export function payingWalletNotNamedSentence(a: PayingWalletNotNamedArgs): string {
  return (
    `Your estate holds wallets in groups of wallets, and the wallet this payment to ${a.address} on ${a.chain} leaves from could not be named as one wallet of the estate’s register: ${NOT_NAMED_BECAUSE[a.cause]}. ` +
    `So whether it stands in a group of wallets, and whether that group holds this address, could not be told, and the payment was not judged. It is not paid as a wallet in no group. ${NOT_JUDGED_AT[a.door]} ` +
    `This rule is your own estate’s, held by AER 360; the access platform does not hold it. ` +
    `The Wallets page shows the register; once it names one wallet for the address this payment leaves from, the payment is judged.`
  );
}

/** The refusal itself. It is no judgment of the destination: the payment may pass once the register names its wallet. */
export function payingWalletNotNamedRefusal(a: PayingWalletNotNamedArgs & { whitelistMode?: string | null; rowIndex?: number }): Refusal {
  return refusal('PAYING_WALLET_NOT_NAMED', {
    message: payingWalletNotNamedSentence(a),
    detail: {
      cause: a.cause,
      door: a.door,
      chain: a.chain,
      address: a.address,
      judged: 'not judged: the wallet that pays could not be named as one row of the register',
      heldBy: 'this estate’s groups, in AER 360',
      whitelistMode: a.whitelistMode ?? 'no rule authored',
    },
    provenance: { source: 'wallet_groups' },
    ...(a.rowIndex === undefined ? {} : { rowIndex: a.rowIndex }),
  });
}

/* ─── the refusals of a change ──────────────────────────────────────────── */

/**
 * WHY A CHANGE CANNOT BE MADE AS THE ESTATE'S RECORD STANDS
 * (`GROUP_CHANGE_NOT_POSSIBLE`), each with its own sentence.
 */
export const GROUP_CHANGE_NOT_POSSIBLE_REASONS = [
  'name_taken',
  'name_unchanged',
  'address_not_approved',
  'address_already_in_group',
  'address_not_in_group',
  'wallet_already_in_a_group',
  'wallet_not_in_group',
  'wallet_not_of_the_estate',
  'binding_stands',
  'binding_not_standing',
  'same_change_waits',
  // (Security reading of 12d4058, finding 2) A change that waits is carried out only under the count it was asked
  // under: where the estate's change governance holds another count when an agreement arrives, the change ends.
  'count_changed',
  // (Security reading of 12d4058, finding 6) A group's name is what a person reads in every sentence they agree to,
  // while their passkey signs a digest over ids. So a name holds only characters a person can see, and no two
  // standing groups of one kind read alike; and a change whose own sentence no longer says what the estate's record
  // holds (a group it names was renamed while it waited, say) ends, where it was agreed to under its old words.
  'name_not_plain',
  'name_reads_alike',
  'no_longer_as_asked',
  // (Spec AER360-GROUP-2, finding 3) Two weaknesses a name still had. Every sentence sets a group's name between
  // quotation marks, so a name that held one could end its own quotation and add words that read as part of the
  // change: a name holds no quotation mark. And letters of another writing system drawn as this one's passed both the
  // plain test and the table of look-alikes: a name's letters are of one writing system.
  'name_holds_quotation_mark',
  'name_mixes_scripts',
  // (Security reading of 12d4058, finding 7) How many changes may wait on agreement at one time is bounded, for the
  // estate and for one person, so that every read of the groups stays bounded. The bound is AER 360's own.
  'too_many_wait',
  'too_many_wait_of_yours',
] as const;
export type GroupChangeNotPossibleReason = (typeof GROUP_CHANGE_NOT_POSSIBLE_REASONS)[number];

export function groupChangeNotPossibleSentence(
  reason: GroupChangeNotPossibleReason,
  n: { group?: string; otherGroup?: string; standing?: string; was?: number; is?: number; family?: GroupChangeFamily; asked?: string; now?: string; scripts?: readonly string[] },
): string {
  const tail = ' Nothing was changed.';
  // Whose bound it is, said with it: no rule of the charter's, and nothing of how many must agree.
  const bound = 'This is a bound of AER 360’s own on how many changes may wait at one time, so that this page can always be read; it is no rule of your charter’s.';
  switch (reason) {
    case 'too_many_wait':
      return `${n.is ?? 0} changes of this estate’s groups already wait on agreement, and no more can be asked for until one of them is agreed to or withdrawn on the Groups page. ${bound}${tail}`;
    case 'too_many_wait_of_yours':
      return `${n.is ?? 0} changes you asked for already wait on agreement, and you can ask for no more until one of them is agreed to or withdrawn on the Groups page. ${bound}${tail}`;
    case 'name_not_plain':
      return `A group’s name is read in every sentence a person agrees to, so it holds only characters a person can see. This name holds one that is not seen, or that changes the direction a line is read in. Type the name again.${tail}`;
    case 'name_holds_quotation_mark':
      return `A group’s name is set between quotation marks in every sentence a person agrees to, so it holds no quotation mark of its own: a name that held one could end its own quotation and add words that read as part of the change. The plain typewriter apostrophe, directly after a letter or a digit, is the one such mark a name may hold. Type the name without the others.${tail}`;
    case 'name_mixes_scripts': {
      const scripts = n.scripts ?? [];
      const holds =
        scripts.length >= 2
          ? `This name holds letters of ${namedList(scripts)}. Type it in one writing system.`
          : 'This name holds a letter whose writing system AER 360 cannot tell, so it cannot hold the name to one. Type it in letters of one writing system.';
      return `A group’s name is read in every sentence a person agrees to, so its letters are of one writing system: letters of two writing systems can be drawn alike, and a name that mixes them can read as another group’s. ${holds}${tail}`;
    }
    case 'name_reads_alike':
      return `A ${n.standing ?? 'group'} named ${q(n.otherGroup)} already stands on this estate, and the name ${q(n.group)} reads alike to it: two groups a person cannot tell apart by their names cannot both stand. Choose another name.${tail}`;
    case 'no_longer_as_asked':
      // Said only of a change that ended as overtaken, whose own sentence says that nothing was changed.
      return `What this change says is no longer what the estate’s record holds, and each person agrees to a change by its words. It was asked as: ${n.asked ?? ''} As the record stands it would read: ${n.now ?? ''}`;
    case 'count_changed':
      // Said only of a change that ended as overtaken, whose own sentence says that nothing was changed.
      return (
        `How many people must agree to a change of ${n.family ? GROUP_CHANGE_FAMILY_SAID[n.family] : 'this kind'} is your charter’s answer, and it has changed since this change was asked: ` +
        `it was ${peopleCounted(n.was ?? 0)} then and is ${peopleCounted(n.is ?? 0)} now. A change is carried out only under the number it was asked and agreed to under.`
      );
    case 'name_taken':
      return `A ${n.standing ?? 'group'} named ${q(n.group)} already stands on this estate, and a refusal must be able to name one group by its name. Choose another name.${tail}`;
    case 'name_unchanged':
      return `The group is already named ${q(n.group)}.${tail}`;
    case 'address_not_approved':
      return `Only an address that stands approved can be put in a group of addresses, and this one stands ${n.standing ?? 'otherwise'} in the estate’s record. Have it approved on the Payees page first.${tail}`;
    case 'address_already_in_group':
      return `This address already stands in the group of addresses ${q(n.group)}.${tail}`;
    case 'address_not_in_group':
      return `This address does not stand in the group of addresses ${q(n.group)}, so there is nothing to take out.${tail}`;
    case 'wallet_already_in_a_group':
      return `A wallet stands in one group of wallets or in none, and this wallet already stands in ${q(n.otherGroup)}. Take it out of ${q(n.otherGroup)} first.${tail}`;
    case 'wallet_not_in_group':
      return `This wallet does not stand in the group of wallets ${q(n.group)}, so there is nothing to take out.${tail}`;
    case 'wallet_not_of_the_estate':
      return `A group of wallets holds the estate’s own wallets as its register holds them active, and this is not one.${tail}`;
    case 'binding_stands':
      return `The group of wallets ${q(n.group)} is already bound to the group of addresses ${q(n.otherGroup)}.${tail}`;
    case 'binding_not_standing':
      return `The group of wallets ${q(n.group)} is not bound to the group of addresses ${q(n.otherGroup)}, so there is no binding to end.${tail}`;
    case 'same_change_waits':
      return `The same change was already asked and is waiting on agreement. Agree to it or withdraw it on the Groups page.${tail}`;
  }
}

/* ─── the page's own words ──────────────────────────────────────────────── */

export const GROUPS_PAGE = Object.freeze({
  title: 'Groups',
  lead: 'A group of addresses holds approved addresses of your payees. A group of wallets holds wallets of your estate. A binding says that a group of wallets may pay a group of addresses. A wallet in a group pays only the approved addresses of the groups its group is bound to; a wallet in no group pays the estate’s whole book.',
  addressGroups: 'Groups of addresses',
  walletGroups: 'Groups of wallets',
  waiting: 'Changes waiting on agreement',
  noneWaiting: 'No change is waiting on agreement.',
  noAddressGroups: 'There is no group of addresses yet.',
  noWalletGroups: 'There is no group of wallets yet. Every wallet pays the estate’s whole book.',
  noMembers: 'It holds nothing.',
  agree: 'Agree to this change',
  withdraw: 'Withdraw this change',
  make: 'Ask to make the group',
  rename: 'Ask to rename',
  end: 'Ask to end the group',
  put: 'Ask to put it in',
  take: 'Ask to take it out',
  bind: 'Ask to bind',
  unbind: 'Ask to end the binding',
  nothingDeleted: 'Nothing is deleted: a group is ended and never erased, and a membership or a binding that ended keeps its dates and who agreed. Every change is on the Actions page.',
  noAnswer: 'No answer to this press reached this page, so whether the change was made is not known here. This page, read again, shows how the groups stand.',
});

/** Said on a payee's address: the groups it stands in, or that it stands in none. */
export function addressGroupsSaid(groups: readonly string[]): string {
  if (groups.length === 0) return 'In no group of addresses: only a wallet in no group of wallets pays it.';
  return `In ${groups.length === 1 ? 'the group of addresses' : 'the groups of addresses'} ${namedList(groups.map((name) => q(name)))}.`;
}

/** Said where a payment is entered, of the wallet chosen. */
export function entryOffersSaid(args: { group: string | null; pays: readonly string[] }): string {
  if (args.group === null) return WALLET_IN_NO_GROUP_SAID;
  if (args.pays.length === 0) {
    return `This wallet is in the group of wallets ${q(args.group)}, which is bound to no group of addresses, so it pays nothing and no address is offered. On the Groups page, the people your charter names for changing the money rules can bind ${q(args.group)} to a group of addresses.`;
  }
  return `This wallet is in the group of wallets ${q(args.group)}, so only the approved addresses of ${namedList(args.pays.map((name) => q(name)))} are offered, and a one-off is not paid from it.`;
}
