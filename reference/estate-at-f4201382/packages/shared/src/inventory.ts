/**
 * THE INVENTORY WALLET, IN WORDS (Spec AER360-INV-1).
 *
 * The list of 10 December 2026, its thirteenth item: "A wallet of the kind
 * Inventory. It faces the liquidity provider. Funds in clients' segregated
 * wallets are moved to it only when they must be sent to the provider, under a
 * written sweep rule. Two safeguards keep segregation true: the books attribute
 * every amount in the inventory wallet to the client it came from, and only the
 * inventory wallet may pay the provider's addresses."
 *
 * This file holds every word a person reads of it: what an inventory wallet
 * is, what the mark of a liquidity provider does, what a sweep rule allows,
 * how each changes, and the sentence of each refusal. The server that refuses
 * and the page that says it use one set of words.
 *
 * WHOSE RULES THESE ARE. They are held by this estate alone, in AER 360. The
 * access platform knows nothing of them and does not hold them, and no
 * sentence here says or lets a person understand that it does.
 *
 * NO FIGURE IS HERE. How many people must agree to a change is the client's
 * own answer in its charter, read where every change's count is read.
 */

/** The eight changes, each an agreed change under the charter. */
export const INVENTORY_CHANGE_KINDS = [
  'provider_mark_put',
  'provider_mark_taken_off',
  'inventory_named',
  'inventory_name_ended',
  'sweep_rule_written',
  'sweep_rule_ended',
  'amount_attributed',
  'books_corrected',
] as const;
export type InventoryChangeKind = (typeof INVENTORY_CHANGE_KINDS)[number];

/** How a change stands: asked and waiting on agreement, carried out, or withdrawn. */
export type InventoryChangeState = 'waiting' | 'carried_out' | 'withdrawn';

/** The family of the charter's changes each belongs to, as the page says it. */
export type InventoryChangeFamily = 'approved_lists' | 'money_rules';

/** The family a kind is agreed under. The mark is a change to the book; every other changes where a wallet's money may go or whose it is said to be. */
export function inventoryChangeFamily(kind: InventoryChangeKind): InventoryChangeFamily {
  return kind === 'provider_mark_put' || kind === 'provider_mark_taken_off' ? 'approved_lists' : 'money_rules';
}

/** The charter's question for each family, in the page's words. */
export const INVENTORY_FAMILY_SAID: Readonly<Record<InventoryChangeFamily, string>> = Object.freeze({
  approved_lists: 'your charter’s answer to how many must agree to change the approved lists',
  money_rules: 'your charter’s answer to how many must agree to change the money rules',
});

/* ─── what each thing is ─────────────────────────────────────────────────── */

export const INVENTORY_WALLET_SAID =
  'An inventory wallet is one of this estate’s own wallets, held for nobody, named as inventory. Only an inventory wallet pays a liquidity provider. ' +
  'Money goes into it from the estate’s other wallets only under a written sweep rule, and its books attribute every amount in it to the wallet it came from.';

export const LIQUIDITY_PROVIDER_MARK_SAID =
  'The mark of a liquidity provider stands on a payee, so every address of that payee, approved today or approved later, is a liquidity provider’s address. ' +
  'Only an inventory wallet pays such an address. The mark says nothing else of the payee and connects AER 360 to nobody.';

export const SWEEP_RULE_SAID =
  'A sweep rule is one written line: this wallet may be swept into this inventory wallet. It carries no figure. ' +
  'Every limit, count and ceiling of your charter binds a sweep as it binds any payment.';

/** Whose rules these are, in the one sentence every page and the manual say. */
export const INVENTORY_RULES_ARE_THIS_ESTATES =
  'These rules and these books are held by AER 360 for this estate alone. The access platform does not hold them and does not judge a payment by them.';

/** Nothing moves by itself, in the one sentence every page and the manual say. */
export const INVENTORY_NOTHING_MOVES_BY_ITSELF =
  'Nothing here moves money by itself. Every sweep, every payment to a liquidity provider and every return is entered by a person, or by an agent where your charter allows that agent the payment, and passes every door a payment passes. ' +
  'AER 360 cannot know why money is moved; what it holds is where the money may go once it is in the inventory wallet.';

/* ─── a change, said ─────────────────────────────────────────────────────── */

/** What a change names, by the names the estate's own rows hold. */
export interface InventoryChangeNames {
  payee?: string | null;
  wallet?: string | null;
  inventoryWallet?: string | null;
  asset?: string | null;
  network?: string | null;
  amount?: string | null;
}

const named = (name: string | null | undefined, otherwise: string): string => (name && name.trim() !== '' ? `“${name.trim()}”` : otherwise);

/** One change as a noun phrase: what is asked. */
export function inventoryChangeSaid(kind: InventoryChangeKind, names: InventoryChangeNames): string {
  const payee = named(names.payee, 'a payee');
  const wallet = named(names.wallet, 'a wallet');
  const inventory = named(names.inventoryWallet, 'an inventory wallet');
  switch (kind) {
    case 'provider_mark_put':
      return `putting the mark of a liquidity provider on the payee ${payee}`;
    case 'provider_mark_taken_off':
      return `taking the mark of a liquidity provider off the payee ${payee}`;
    case 'inventory_named':
      return `naming the wallet ${wallet} as inventory`;
    case 'inventory_name_ended':
      return `ending the name of the wallet ${wallet} as inventory`;
    case 'sweep_rule_written':
      return `writing the sweep rule that the wallet ${wallet} may be swept into the inventory wallet ${inventory}`;
    case 'sweep_rule_ended':
      return `ending the sweep rule that the wallet ${wallet} may be swept into the inventory wallet ${inventory}`;
    case 'amount_attributed':
      return `attributing ${names.amount ?? 'an amount'} of ${names.asset ?? 'an asset'} on ${names.network ?? 'a network'}, which stands with nobody in the books of the inventory wallet ${inventory}, to the wallet ${wallet}`;
    case 'books_corrected':
      return `correcting the books of the inventory wallet ${inventory} by ${names.amount ?? 'an amount'} of ${names.asset ?? 'an asset'} on ${names.network ?? 'a network'}`;
  }
}

const people = (count: number): string => (count === 1 ? '1 person' : `${count} people`);

function namesJoined(names: readonly string[]): string {
  if (names.length <= 1) return names.join('');
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

const capital = (text: string): string => (text === '' ? text : `${text[0]!.toUpperCase()}${text.slice(1)}`);

/** A change that waits, as the answer and the page say it: who asked, how many have agreed and how many more must. */
export function inventoryChangeWaitingSaid(args: { what: string; askedBy: string; required: number; agreedBy: readonly string[] }): string {
  const remaining = Math.max(0, args.required - args.agreedBy.length);
  const agreed =
    args.agreedBy.length === 0 ? 'Nobody has agreed yet' : `${namesJoined(args.agreedBy)} ${args.agreedBy.length === 1 ? 'has' : 'have'} agreed`;
  return (
    `${args.askedBy} asked for ${args.what}. It waits on agreement: your charter asks ${people(args.required)} to agree to this change. ` +
    `${agreed}, and ${remaining === 1 ? '1 more must' : `${remaining} more must`}. Nothing takes effect until then.`
  );
}

/** A change carried out, as the answer says it. */
export function inventoryChangeCarriedOutSaid(args: { what: string; askedBy: string; required: number; agreedBy: readonly string[] }): string {
  if (args.required === 1 && args.agreedBy.length <= 1) {
    const by = args.agreedBy[0] ?? args.askedBy;
    return by === args.askedBy
      ? `${capital(args.what)}, asked by ${by}, was carried out on ${by}’s own agreement: your charter asks 1 person to agree to this change.`
      : `${capital(args.what)}, asked by ${args.askedBy}, was carried out on ${by}’s agreement: your charter asks 1 person to agree to this change.`;
  }
  return `${capital(args.what)}, asked by ${args.askedBy}, was carried out: ${namesJoined(args.agreedBy)} agreed, which is the ${people(args.required)} your charter asks for this change.`;
}

/** A change withdrawn, as the answer says it. */
export function inventoryChangeWithdrawnSaid(args: { what: string; by: string }): string {
  return `${args.by} withdrew the asking for ${args.what}. Nothing was changed.`;
}

/**
 * WHOSE AGREEMENT A CHANGE WAITS ON WHERE THE COUNT IS ONE and the person who
 * pressed is not one whose agreement the charter counts for this change: the
 * agreement of one who is. (No press carries a change out: see the sentence
 * below it, for a person the charter does count.)
 */
export const INVENTORY_PRESS_ASKS_ONLY_SAID =
  'Your charter asks 1 person to agree to this change, and your own press is not one it counts for it, so the change waits on the agreement of a person who may sign it.';

/**
 * WHAT A PERSON THE CHARTER COUNTS IS TOLD WHERE THE COUNT IS ONE (the
 * security reading of pull request 188, finding 3): the press asked, and
 * their own agreement, given under their passkey, carries the change out. A
 * press alone carries nothing out and records no agreement.
 */
export const INVENTORY_ONE_AGREES_UNDER_PASSKEY_SAID =
  'Your charter asks 1 person to agree to this change, and your own agreement is one it counts for it: agree to it under your passkey, where it waits on this page, and it is carried out.';

/**
 * WHO THE CHANGES' ROAD IS FOR (the security reading of pull request 188,
 * finding 2): a person who sees the whole estate. A person whose sight is of
 * a part of it reads what is theirs on the Inventory page and is offered no
 * change there; the server refuses them the asking, the agreeing and the
 * withdrawing in this one sentence, before anything is read, so that no
 * answer of the road tells them what the reads withhold.
 */
export const INVENTORY_CHANGES_ARE_THE_WHOLE_ESTATES_SAID =
  'A change to the inventory is asked for, agreed to and withdrawn by a person who sees the whole estate, and your sight is of a part of it. Nothing was changed.';

/* ─── what a change undoes, named before it is agreed ────────────────────── */

export interface InventoryRunNamed {
  id: string;
  reference: string;
  /** How the run stands, in the run register's own states. */
  status: string;
}

/** What carrying a change out will undo: the runs it will refuse, the sweep rules it ends; or that they could not be read. */
export interface InventoryUndoesView {
  /** False where the runs could not be read, so what the change undoes is not known. */
  read: boolean;
  runs: InventoryRunNamed[];
  /** The sweep rules ended with an inventory wallet's name, each as one line. */
  rules: string[];
  said: string;
}

function runsNamed(runs: readonly InventoryRunNamed[]): string {
  return namesJoined(runs.map((run) => (run.reference.trim() === '' ? 'a run with no reference' : `“${run.reference}”`)));
}

/** The sentence of what a change undoes. */
export function inventoryUndoesSaid(kind: InventoryChangeKind, undoes: { read: boolean; runs: readonly InventoryRunNamed[]; rules: readonly string[] }): string {
  if (!undoes.read) {
    return 'The payment runs this change would undo could not be read, so they are not known. Read the Runs page before you agree.';
  }
  const one = undoes.runs.length === 1;
  const before = 'Each payment is judged again before anything is signed for it, by the rules as they stand at that moment.';
  switch (kind) {
    case 'provider_mark_put':
      return undoes.runs.length === 0
        ? 'No payment run that is entered and not yet paid pays an address of this payee from a wallet that is not inventory, so this change undoes none.'
        : `This change will undo ${one ? 'a payment' : 'payments'} of ${runsNamed(undoes.runs)}: ${one ? 'it pays' : 'they pay'} an address of this payee from a wallet that is not inventory, and once the mark stands such a payment is refused in words and not signed. ${before}`;
    case 'provider_mark_taken_off':
      return undoes.runs.length === 0
        ? 'No payment run that is entered and not yet paid pays an address of this payee from an inventory wallet, so this change undoes none.'
        : `This change will undo ${one ? 'a payment' : 'payments'} of ${runsNamed(undoes.runs)}: ${one ? 'it pays' : 'they pay'} an address of this payee from an inventory wallet, and once the mark is off, an inventory wallet no longer pays it. ${before}`;
    case 'sweep_rule_ended':
      return undoes.runs.length === 0
        ? 'No sweep under this rule is entered and not yet paid, so this change undoes none.'
        : `This change will undo ${one ? 'the sweep' : 'the sweeps'} of ${runsNamed(undoes.runs)}: once the rule has ended, a payment from that wallet into that inventory wallet is refused in words and not signed. ${before}`;
    case 'inventory_name_ended':
      return undoes.rules.length === 0
        ? 'No sweep rule names this inventory wallet, so ending its name ends none.'
        : `Ending this name also ends ${undoes.rules.length === 1 ? 'the sweep rule' : 'the sweep rules'} that ${undoes.rules.length === 1 ? 'names' : 'name'} it: ${undoes.rules.join('; ')}.`;
    default:
      return '';
  }
}

/* ─── the refusals of a change ───────────────────────────────────────────── */

/** Who can change what a refusal names, and how: said at the end of each. */
export const INVENTORY_HOW_IT_CHANGES =
  'The people your charter names for the change can change that, on the Inventory page, by the number your charter asks.';

/** Why a wallet cannot be named as inventory, each in its own sentence. */
export type InventoryNotNameableCause = 'client_wallet' | 'agent_wallet' | 'no_key' | 'funding_wallet' | 'already_inventory' | 'not_found' | 'swept_from';

export function inventoryNotNameableSentence(cause: InventoryNotNameableCause, wallet: { name?: string | null; beneficiary?: string | null; level?: number | null }): string {
  const w = named(wallet.name, 'This wallet');
  const tail = 'Nothing was changed.';
  switch (cause) {
    case 'client_wallet':
      return `The wallet ${w} is held for ${wallet.beneficiary && wallet.beneficiary.trim() !== '' ? `the client ${wallet.beneficiary.trim()}` : 'a client'}, and an inventory wallet is one of the estate’s own wallets, held for nobody. A wallet held for a client is never named as inventory. ${tail}`;
    case 'agent_wallet':
      return `This is an agent’s wallet, and an inventory wallet is one of the estate’s own wallets with a key of its own that the estate’s people sign for. An agent’s wallet is never named as inventory. ${tail}`;
    case 'no_key':
      return `The wallet ${w} holds no key this estate can sign with, so nothing could ever leave it under the inventory’s rules. A wallet without a key is never named as inventory. ${tail}`;
    case 'funding_wallet':
      return `The wallet ${w} is the estate’s funding wallet, the wallet every payment run that names no wallet leaves from. Naming it as inventory would put every such run under the inventory’s rules, so the funding wallet is never named as inventory. ${tail}`;
    case 'already_inventory':
      return `The wallet ${w} is already named as inventory. ${tail}`;
    case 'swept_from':
      return `A sweep rule that stands sweeps the wallet ${w} into an inventory wallet, and no sweep rule leaves an inventory wallet. End that sweep rule first. ${tail}`;
    case 'not_found':
      return `No such wallet stands in this estate. ${tail}`;
  }
}

/** What stands in the way of ending an inventory wallet's name, said exactly. */
export function inventoryNameNotEndableSentence(args: {
  wallet: string;
  /** What the books hold, one line for each: "120 of USDC on base, attributed to “Client A wallet”". */
  held: readonly string[];
  /** The runs with a payment into it or out of it that has not ended. */
  runs: readonly InventoryRunNamed[];
}): string {
  const parts: string[] = [];
  if (args.held.length > 0) parts.push(`its books still hold ${args.held.join('; ')}`);
  if (args.runs.length > 0) parts.push(`${args.runs.length === 1 ? 'a payment' : 'payments'} of ${runsNamed(args.runs)} into it or out of it ${args.runs.length === 1 ? 'has' : 'have'} not ended`);
  return (
    `The name of the wallet “${args.wallet}” as inventory cannot be ended now: ${parts.join(', and ')}. ` +
    'An inventory wallet’s name is ended only when its books hold nothing, attributed or not, and no payment into it or out of it is still on its way. Nothing was changed.'
  );
}

/** Why a sweep rule cannot be written, each in its own sentence. */
export type SweepRuleNotWritableCause = 'from_inventory' | 'not_inventory' | 'same_wallet' | 'already_written' | 'wallet_not_found';

export function sweepRuleNotWritableSentence(cause: SweepRuleNotWritableCause, names: { wallet?: string | null; inventoryWallet?: string | null }): string {
  const w = named(names.wallet, 'that wallet');
  const i = named(names.inventoryWallet, 'that wallet');
  const tail = 'Nothing was changed.';
  switch (cause) {
    case 'from_inventory':
      return `The wallet ${w} is an inventory wallet, and a sweep rule never sweeps out of an inventory wallet: an inventory wallet pays only a liquidity provider, or returns money to the wallet it came from. ${tail}`;
    case 'not_inventory':
      return `The wallet ${i} is not named as inventory, and a sweep rule sweeps only into an inventory wallet. ${tail}`;
    case 'same_wallet':
      return `A sweep rule names two wallets: the wallet that is swept, and the inventory wallet it is swept into. ${tail}`;
    case 'already_written':
      return `A sweep rule already says that the wallet ${w} may be swept into the inventory wallet ${i}. ${tail}`;
    case 'wallet_not_found':
      return `A sweep rule names one wallet of this estate and one inventory wallet, and one of the two named here is no wallet of this estate. ${tail}`;
  }
}

/** Why a mark cannot be put or taken off. */
export type ProviderMarkNotChangeableCause = 'payee_not_found' | 'already_marked' | 'not_marked';

export function providerMarkNotChangeableSentence(cause: ProviderMarkNotChangeableCause, payee: string | null): string {
  const p = named(payee, 'This payee');
  switch (cause) {
    case 'payee_not_found':
      return 'No such payee stands in this estate. Nothing was changed.';
    case 'already_marked':
      return `The payee ${p} already carries the mark of a liquidity provider. Nothing was changed.`;
    case 'not_marked':
      return `The payee ${p} does not carry the mark of a liquidity provider, so there is none to take off. Nothing was changed.`;
  }
}

/** A change that no longer stands as it was asked: judged again when it is carried out, and refused in words. */
export function inventoryChangeNoLongerPossibleSentence(why: string): string {
  return `This change can no longer be carried out as it was asked. ${why} The last agreement was not recorded, and the change still waits: withdraw it, or put right what stands in the way and agree again.`;
}

/* ─── the views ──────────────────────────────────────────────────────────── */

export interface InventoryAgreedView {
  by: string;
  at: string;
}

/** One change, as every road answers it and the page shows it. */
export interface InventoryChangeView {
  id: string;
  kind: InventoryChangeKind;
  family: InventoryChangeFamily;
  /** What is asked, as a noun phrase. */
  what: string;
  state: InventoryChangeState;
  askedBy: string;
  askedAt: string;
  approvalsRequired: number;
  agreed: InventoryAgreedView[];
  remaining: number;
  /** How it stands, in one sentence. */
  said: string;
  /** What carrying it out undoes, named before it is agreed; null where the kind undoes nothing that is named. */
  undoes: InventoryUndoesView | null;
  endedAt: string | null;
  endedBy: string | null;
  /** Whether the person reading asked for it, so the page can offer the withdrawal. */
  askedByYou: boolean;
}

/**
 * WHERE MORE CHANGES WAIT THAN ONE READ SHOWS (the security reading of pull
 * request 188, finding 7): how many are shown, how many more wait, and how
 * each comes to be shown. The figure is the server's, handed in.
 */
export function inventoryWaitingNotShownSaid(shown: number, more: number): string {
  return `The ${shown} changes that have waited longest are shown. ${more} more ${more === 1 ? 'waits and is' : 'wait and are'} not shown here: each is shown once one above it has been carried out or withdrawn.`;
}

/** A wallet of the estate as the inventory's pages name it. */
export interface InventoryWalletNamed {
  walletId: string;
  walletNumber: string;
  name: string;
  level: number;
  /** The client it is held for; null for the estate's own. */
  beneficiary: string | null;
}

export interface InventoryWalletView extends InventoryWalletNamed {
  address: string | null;
  namedAt: string;
  endedAt: string | null;
}

export interface LiquidityProviderView {
  payeeId: string;
  displayName: string;
  markedAt: string;
  takenOffAt: string | null;
  /** Every address the payee holds, whatever its standing in the book: each is a liquidity provider's address while the mark stands. */
  addresses: Array<{ chain: string; address: string; whitelistStatus: string }>;
}

export interface SweepRuleView {
  id: string;
  from: InventoryWalletNamed;
  into: InventoryWalletNamed;
  writtenAt: string;
  endedAt: string | null;
  said: string;
}

/** A sweep rule as one line. */
export function sweepRuleLine(from: string, into: string): string {
  return `the wallet “${from}” may be swept into the inventory wallet “${into}”`;
}

/** The count a family's change takes, as the page is told it before any press. */
export interface InventoryCountView {
  family: InventoryChangeFamily;
  approvalsRequired: number | null;
  /** Said where the count could not be read: a change is refused until it can be. */
  notRead: string | null;
}

export const INVENTORY_COUNT_NOT_READ_SAID =
  'How many people must agree to this change could not be read from your estate’s change governance, so a change is refused until it can be. It is never carried out by one press on a count nobody read.';

/** What the mark's own read says of a payee: on the Payees page. */
export interface PayeeProviderMarkView {
  marked: boolean;
  since: string | null;
  said: string;
}

export const PAYEE_IS_LIQUIDITY_PROVIDER_SAID =
  'Liquidity provider: every address of this payee is paid only by an inventory wallet.';

/* ═══════════════════════════════════════════════════════════════════════════
 * THE FOUR SENTENCES (Spec AER360-INV-1, group 2)
 *
 * Each a narrowing, each judged with no memory, at every door a payment's
 * destination is judged: a run's review, its creation, each payment before
 * anything is signed, and a held payment's release. THEY NARROW; THEY NEVER
 * WIDEN: the charter's own rule for destinations is judged first and exactly
 * as it stands, and every limit, count and ceiling of the charter binds a
 * sweep, a payment to a provider and a return as it binds any payment.
 *
 *   1  A liquidity provider's address is paid only by an inventory wallet.
 *   2  An inventory wallet pays only two things: a liquidity provider's
 *      address, and a return to the very wallet whose money the payment
 *      carries.
 *   3  Money goes into an inventory wallet from the estate's wallets only
 *      under a sweep rule.
 *   4  Every payment out of an inventory wallet names the one wallet whose
 *      money it carries, and carries no more than the books attribute to it.
 *
 * WHO REFUSES. AER 360, for this estate, by the estate's own rows read at
 * that moment. No sentence here says the access platform or the signing
 * service refused: neither holds these rules.
 * ═══════════════════════════════════════════════════════════════════════════ */

export const INVENTORY_SENTENCES: Readonly<Record<1 | 2 | 3 | 4, string>> = Object.freeze({
  1: 'A liquidity provider’s address is paid only by an inventory wallet.',
  2: 'An inventory wallet pays only two things: a liquidity provider’s address, and a return to the very wallet whose money the payment carries.',
  3: 'Money goes into an inventory wallet from the estate’s wallets only under a sweep rule.',
  4: 'Every payment out of an inventory wallet names the one wallet whose money it carries, and carries no more than the books attribute to that wallet.',
});

/** The doors a payment is judged at. */
export type InventoryDoor = 'review' | 'creation' | 'payment' | 'release';

/** Why a sentence refused, where one sentence has more than one way to. */
export type InventoryRuleCause =
  | 'provider_from_other_wallet'
  | 'inventory_pays_elsewhere'
  | 'provider_address_not_approved'
  | 'return_to_another_wallet'
  | 'no_sweep_rule'
  | 'carries_none'
  | 'carries_unknown'
  | 'carries_more'
  | 'carries_more_with_fee';

export interface InventoryRuleRefusalArgs {
  which: 1 | 2 | 3 | 4;
  cause: InventoryRuleCause;
  door: InventoryDoor;
  /** The network and the address the payment pays. */
  chain: string;
  address: string;
  /** The payee as the payment names it. */
  payee: string;
  /** The wallet the payment leaves from, by name; null where the register holds no one row for it. */
  payingWallet: string | null;
  /** The payee that carries the mark and holds the address (sentence 1). */
  provider?: string | null;
  /** The inventory wallet the address is (sentence 3). */
  inventoryWallet?: string | null;
  /** The wallet whose money the payment carries, by name (sentences 2 and 4). */
  carriedWallet?: string | null;
  /** The wallet of the estate the address is, where it is another's than the one carried (sentence 2). */
  otherWallet?: string | null;
  asset?: string;
  /** Sentence 4's figures, each a whole number of the asset's smallest unit. */
  amountMinor?: string;
  attributedMinor?: string;
  carriedByOthersMinor?: string;
  /**
   * The network fee the payment was built with, where it is paid from the
   * inventory wallet's own coin for the wallet the payment carries: a payment
   * in bitcoin (the security reading of pull request 188, finding 8).
   */
  feeMinor?: string;
  rowIndex?: number;
}

/** What was not done at each door, said after what refused. */
function inventoryDoorSaid(door: InventoryDoor): string {
  switch (door) {
    case 'review':
    case 'creation':
      return 'So this payment is refused, and nothing was created.';
    case 'payment':
      return 'So this payment was not signed: nothing of it was built, nothing was asked of the signing service, and nothing left. The rest of the run goes on.';
    case 'release':
      return 'So the release is refused and nothing was signed: the payment stays held.';
  }
}

const walletSaid = (name: string | null | undefined): string => (name && name.trim() !== '' ? `the wallet “${name.trim()}”` : 'the wallet this payment leaves from');

/**
 * THE SENTENCE OF A REFUSAL BY ONE OF THE FOUR: which of the four refused,
 * the wallet and the payee by name, what was not done at this door, and who
 * can change that and how.
 */
export function inventoryRuleSentence(a: InventoryRuleRefusalArgs): string {
  const where = `${a.address} on ${a.chain}`;
  const payee = `the payee “${a.payee}”`;
  const head = `AER 360 refused this payment by the inventory’s rule ${a.which}: ${INVENTORY_SENTENCES[a.which]}`;
  const door = inventoryDoorSaid(a.door);
  let what: string;
  let how: string;
  switch (a.cause) {
    case 'provider_from_other_wallet':
      what = `This payment to ${payee} pays ${where}, an address held by the payee “${a.provider ?? a.payee}”, which carries the mark of a liquidity provider, and it leaves from ${walletSaid(a.payingWallet)}, which is not an inventory wallet.`;
      how =
        'To pay it, enter the payment from an inventory wallet. Or the people your charter names for changing the approved lists can take the mark off that payee, on the Inventory page, by the number your charter asks.';
      break;
    case 'inventory_pays_elsewhere':
      what = `This payment leaves from the inventory wallet “${a.payingWallet ?? ''}” and pays ${payee} at ${where}, which is not an address of a payee that carries the mark of a liquidity provider, and is not an address of ${a.carriedWallet ? `the wallet “${a.carriedWallet}”, whose money it carries` : 'the wallet whose money it carries'}.`;
      how =
        'To pay it, enter the payment from a wallet that is not inventory. Or the people your charter names for changing the approved lists can put the mark of a liquidity provider on that payee, on the Inventory page, by the number your charter asks.';
      break;
    case 'provider_address_not_approved':
      // The address is a marked payee's, and does not stand approved (the security reading of pull request 188,
      // finding 5): an inventory wallet pays a liquidity provider only at an address that stands approved.
      what =
        `This payment leaves from the inventory wallet “${a.payingWallet ?? ''}” and pays ${payee} at ${where}. ` +
        `That address is held by the payee “${a.provider ?? a.payee}”, which carries the mark of a liquidity provider, and it does not stand approved on your approved list: an inventory wallet pays a liquidity provider only at an address that stands approved. ` +
        `It is not an address of ${a.carriedWallet ? `the wallet “${a.carriedWallet}”, whose money the payment carries` : 'the wallet whose money the payment carries'}, either.`;
      how =
        'Pay an address of that payee that stands approved. Or the people your charter names for changing the approved lists can approve this address, on the Payees page, by the number your charter asks.';
      break;
    case 'return_to_another_wallet':
      what = `This payment leaves from the inventory wallet “${a.payingWallet ?? ''}” and carries the money of the wallet “${a.carriedWallet ?? ''}”, and ${where} (${payee}) is an address of the wallet “${a.otherWallet ?? ''}”, which is another wallet. A return goes to the very wallet whose money it carries, and to no other.`;
      how = 'Enter the return to the wallet whose money it carries; or name the wallet it returns to as the one it carries, where the books attribute that amount to it.';
      break;
    case 'no_sweep_rule':
      what = `This payment to ${payee} pays ${where}, which is the own address of the inventory wallet “${a.inventoryWallet ?? ''}”, and no sweep rule that stands says that ${walletSaid(a.payingWallet)} may be swept into it.`;
      how = 'The people your charter names for changing the money rules can write that sweep rule, on the Inventory page, by the number your charter asks.';
      break;
    case 'carries_none':
      what = `This payment to ${payee} leaves from the inventory wallet “${a.payingWallet ?? ''}” and names no wallet whose money it carries.`;
      how = 'Enter it again and say whose money it carries: the form offers the wallets the books hold something for.';
      break;
    case 'carries_unknown':
      what = `This payment to ${payee} leaves from the inventory wallet “${a.payingWallet ?? ''}” and names, as the wallet whose money it carries, one the books of that inventory wallet can attribute nothing to: it is no wallet of this estate, or it is itself an inventory wallet.`;
      how = 'Enter it again and say whose money it carries: the form offers the wallets the books hold something for.';
      break;
    case 'carries_more': {
      const attributed = BigInt(a.attributedMinor ?? '0');
      const others = BigInt(a.carriedByOthersMinor ?? '0');
      const free = attributed - others;
      what =
        `This payment to ${payee} leaves from the inventory wallet “${a.payingWallet ?? ''}” and carries ${a.amountMinor ?? '0'} of ${a.asset ?? ''} on ${a.chain} for the wallet “${a.carriedWallet ?? ''}”. ` +
        `The books attribute ${attributed.toString()} to that wallet, and payments already entered and not yet ended carry ${others.toString()} of it, which leaves ${(free < 0n ? 0n : free).toString()} that a payment can carry. ` +
        'Each figure is a whole number of the asset’s smallest unit.';
      how =
        'Make the payment smaller; or wait until what the books attribute to that wallet is more: by a sweep into the inventory wallet under a sweep rule, or by an attribution the people your charter names agree to on the Inventory page.';
      break;
    }
    case 'carries_more_with_fee': {
      // A PAYMENT IN BITCOIN, JUDGED ONCE IT IS BUILT, WITH ITS FEE (the security reading of pull request 188, finding
      // 8): the fee is paid from the inventory wallet's own coin and is entered against the wallet the payment
      // carries, so what the payment takes of that wallet's line is its amount and its fee together.
      const attributed = BigInt(a.attributedMinor ?? '0');
      const others = BigInt(a.carriedByOthersMinor ?? '0');
      const free = attributed - others;
      const amount = BigInt(a.amountMinor ?? '0');
      const fee = BigInt(a.feeMinor ?? '0');
      what =
        `This payment to ${payee} leaves from the inventory wallet “${a.payingWallet ?? ''}” and carries ${amount.toString()} of ${a.asset ?? ''} on ${a.chain} for the wallet “${a.carriedWallet ?? ''}”. ` +
        `Its network fee, ${fee.toString()}, is paid from the inventory wallet’s own coin for that wallet too, which is ${(amount + fee).toString()} in all. ` +
        `The books attribute ${attributed.toString()} to that wallet, and payments already entered and not yet ended carry ${others.toString()} of it, their fees among it, which leaves ${(free < 0n ? 0n : free).toString()} that a payment and its fee can carry. ` +
        'Each figure is a whole number of the asset’s smallest unit.';
      how = 'Enter the payment again for an amount that, with its network fee, is within what the books attribute to that wallet; or wait until the books attribute more to it.';
      // The payment was built, for its fee is read off what was built; it was not signed.
      return `${head} ${what} So this payment was not signed: nothing was asked of the signing service, and nothing left. The rest of the run goes on. ${how}`;
    }
  }
  return `${head} ${what} ${door} ${how}`;
}

/** The wallet a payment carries, as a run's review and its page say it to each person who reads or approves it. */
export interface PaymentCarriesView {
  walletId: string;
  walletNumber: string;
  name: string;
  beneficiary: string | null;
  said: string;
}

export function paymentCarriesSaid(wallet: { name: string; beneficiary: string | null }): string {
  return wallet.beneficiary && wallet.beneficiary.trim() !== ''
    ? `This payment carries the money of the wallet “${wallet.name}”, held for ${wallet.beneficiary.trim()}.`
    : `This payment carries the money of the wallet “${wallet.name}”, one of the estate’s own.`;
}

/** What a book entry is. */
export const INVENTORY_ENTRY_KINDS = ['swept_in', 'paid_to_provider', 'returned', 'arrived', 'attributed', 'correction', 'network_fee'] as const;
export type InventoryEntryKind = (typeof INVENTORY_ENTRY_KINDS)[number];

/* ═══════════════════════════════════════════════════════════════════════════
 * THE BOOKS, AS A PERSON READS THEM (Spec AER360-INV-1, group 3)
 * ═══════════════════════════════════════════════════════════════════════════ */

/** What the books say of themselves, and what they do not know. */
export const INVENTORY_BOOKS_SAID =
  'The books are entries, added and never changed. Each amount in an inventory wallet is attributed to the wallet it came from, or to nobody. ' +
  'An amount that arrived from outside stands with nobody until the people your charter names attribute it, and an amount that stands with nobody can be paid nowhere.';

export const INVENTORY_BOOKS_DO_NOT_ADJUST =
  'Nothing adjusts the books by itself. Where the books and the network differ, AER 360 says by how much and which way, and does not know why.';

/** Why a balance was not read from a network, which is one of four things; or that this deployment reads none there. */
export type InventoryNetworkNotRead = 'refused' | 'unreachable' | 'malformed' | 'answered_with_an_error' | 'not_read_here';

export function inventoryNetworkNotReadSaid(why: InventoryNetworkNotRead, network: string): string {
  const tail = 'So the books are shown without the network’s balance beside them, and nothing is said of a difference.';
  switch (why) {
    case 'refused':
      return `The balance on ${network} was not read: the network’s reader refused the read. ${tail}`;
    case 'unreachable':
      return `The balance on ${network} was not read: the network’s reader could not be reached, or did not answer in time. ${tail}`;
    case 'malformed':
      return `The balance on ${network} was not read: the answer that came could not be read as a balance. ${tail}`;
    case 'answered_with_an_error':
      return `The balance on ${network} was not read: the network’s reader answered with an error. ${tail}`;
    case 'not_read_here':
      return `This deployment reads no balance of this asset on ${network}. ${tail}`;
  }
}

/** The books beside the network, for one asset on one network: equal, or differing by how much and which way. */
export function inventoryDifferenceSaid(args: { asset: string; network: string; booksMinor: bigint; networkMinor: bigint }): string {
  if (args.booksMinor === args.networkMinor) return `The books and the network agree: each holds ${args.booksMinor.toString()} of ${args.asset} on ${args.network}.`;
  const more = args.networkMinor > args.booksMinor;
  const by = (more ? args.networkMinor - args.booksMinor : args.booksMinor - args.networkMinor).toString();
  return (
    `The books and the network differ by ${by} of ${args.asset} on ${args.network}: ` +
    (more ? `the network holds ${by} more than the books do. ` : `the books hold ${by} more than the network does. `) +
    'AER 360 does not know why. Nothing adjusts the books by itself: an amount that arrived is attributed, and an entry that is wrong is corrected, by a change the people your charter names agree to.'
  );
}

/** Whether arriving transfers are watched on a network, in words. */
export function inventoryWatchedSaid(network: string, watched: boolean): string {
  return watched
    ? `AER 360 watches transfers arriving on ${network}: one that arrives at this wallet from outside is entered as arrived and attributed to nobody.`
    : `AER 360 does not watch transfers arriving on ${network}, so nothing that arrives there from outside is read into these books.`;
}

/** How much of what an inventory wallet holds the books attribute to clients' wallets: said wherever a total includes the wallet. */
export function inventoryTotalSaid(args: { asset: string; network: string; booksMinor: bigint; forClientsMinor: bigint; ownMinor: bigint; nobodyMinor: bigint }): string {
  return (
    `Of the ${args.booksMinor.toString()} of ${args.asset} on ${args.network} these books hold, ${args.forClientsMinor.toString()} is attributed to wallets held for clients, ` +
    `${args.ownMinor.toString()} to the estate’s own wallets, and ${args.nobodyMinor.toString()} stands with nobody. ` +
    'The estate’s totals count this wallet’s balance once, as one of the estate’s own wallets; no total is changed by these books.'
  );
}

/** What stands in the way of an attribution or a correction, each in its own sentence. */
export type BooksChangeNotPossibleCause = 'not_inventory' | 'wallet_not_found' | 'to_inventory' | 'amount_malformed' | 'more_than_nobody' | 'entry_not_found' | 'no_reason' | 'below_nothing';

export function booksChangeNotPossibleSentence(
  cause: BooksChangeNotPossibleCause,
  a: { inventoryWallet?: string | null; wallet?: string | null; asset?: string; network?: string; askedMinor?: string; standsMinor?: string } = {},
): string {
  const tail = 'Nothing was changed.';
  switch (cause) {
    case 'not_inventory':
      return `That wallet is not named as inventory, so it has no books to change. ${tail}`;
    case 'wallet_not_found':
      return `An amount is attributed to a wallet of this estate, and the wallet named here is none. ${tail}`;
    case 'to_inventory':
      return `The wallet ${named(a.wallet, 'named here')} is an inventory wallet, and the books attribute an amount to the wallet it came from, never to an inventory wallet. ${tail}`;
    case 'amount_malformed':
      return `An amount in the books is a whole number of the asset’s smallest unit, never a fraction, and what was sent is not one. ${tail}`;
    case 'more_than_nobody':
      return `The books of the inventory wallet ${named(a.inventoryWallet, '')} hold ${a.standsMinor ?? '0'} of ${a.asset ?? ''} on ${a.network ?? ''} with nobody, and this asks to attribute ${a.askedMinor ?? ''}. Only an amount that stands with nobody can be attributed. ${tail}`;
    case 'entry_not_found':
      return `A correction says which entry it corrects, and the entry named here is none of this estate’s books. ${tail}`;
    case 'no_reason':
      return `A correction says why, in the words of the person who asks, and none were given. ${tail}`;
    case 'below_nothing':
      return `This correction would leave the books of the inventory wallet ${named(a.inventoryWallet, '')} holding less than nothing of ${a.asset ?? ''} on ${a.network ?? ''} for that line: they hold ${a.standsMinor ?? '0'} and it takes ${a.askedMinor ?? ''} away. ${tail}`;
  }
}

/** One amount of the books, for one wallet: what is attributed, and what payments entered and not yet ended carry of it. */
export interface InventoryAttributedView {
  wallet: InventoryWalletNamed;
  amountMinor: string;
  /** What payments out, entered and not yet ended, carry of it. */
  onItsWayOutMinor: string;
}

/** The books beside the network, for one asset on one network. */
export type InventoryNetworkView =
  | { read: true; balanceMinor: string; at: string }
  | { read: false; why: InventoryNetworkNotRead; said: string; at: string };

/** One asset on one network, in one inventory wallet's books. */
export interface InventoryBookLineView {
  asset: string;
  chain: string;
  /** What the books attribute to each wallet within the reader's sight. */
  attributed: InventoryAttributedView[];
  /** What stands with nobody. Null for a reader whose sight is narrowed: it is no amount of theirs. */
  nobodyMinor: string | null;
  /** Sweeps entered and not yet ended, into this wallet, from the wallets within the reader's sight. */
  onItsWayInMinor: string;
  /** The sum of the books, and its moment. Null for a reader whose sight is narrowed. */
  booksMinor: string | null;
  booksAt: string;
  /** The balance read from the network, with its moment; or why it was not read. Null for a reader whose sight is narrowed. */
  network: InventoryNetworkView | null;
  /** By how much the books and the network differ, and which way; null where either was not read or is not shown. */
  differenceSaid: string | null;
  /** How much of this the books attribute to clients' wallets. Null for a reader whose sight is narrowed. */
  totalSaid: string | null;
  watched: boolean;
  watchedSaid: string;
}

export interface InventoryBooksWalletView {
  wallet: InventoryWalletNamed;
  address: string | null;
  lines: InventoryBookLineView[];
}

export interface InventoryBooksView {
  wallets: InventoryBooksWalletView[];
  /** Whether the reader sees the whole estate; where not, every sum is of their own wallets and no other's. */
  wholeEstate: boolean;
  said: { books: string; doNotAdjust: string; rules: string; nothingMovesByItself: string };
}

/** One entry of the books, as a person reads it. */
export interface InventoryEntryView {
  id: string;
  inventoryWallet: InventoryWalletNamed;
  asset: string;
  chain: string;
  /** Signed: above zero into the books, below zero out of them. */
  amountMinor: string;
  /** The wallet it is attributed to; null is NOBODY. */
  attributedTo: InventoryWalletNamed | null;
  kind: InventoryEntryKind;
  kindSaid: string;
  /** The run it rests on, where it rests on a payment. */
  run: { id: string; reference: string } | null;
  /** The entry it corrects, and why, in the words of the person who asked. */
  corrects: string | null;
  reason: string | null;
  at: string;
  by: string | null;
  /**
   * (Spec AER360-JOIN-2, E) On an arrival whose transfer stands in the Spam
   * list of Incoming transfers, set aside by the estate's floor or marked
   * spam by a person: that it stands there, and that its digital assets are
   * in the wallet all the same, in the server's sentence. Absent on every
   * other entry.
   */
  inSpamSaid?: string;
}

/** How much an inventory wallet holds for one wallet: said on that wallet's own page. */
export interface InventoryHeldForView {
  walletId: string;
  lines: Array<{ inventoryWallet: InventoryWalletNamed; asset: string; chain: string; amountMinor: string; onItsWayOutMinor: string }>;
  said: string;
}

export function inventoryHeldForSaid(lines: number): string {
  return lines === 0
    ? 'No inventory wallet’s books attribute an amount to this wallet.'
    : 'What the inventory holds for this wallet, by the books: each amount came from this wallet and is paid on only to a liquidity provider, or returned to this wallet.';
}

/** What a payment entered from an inventory wallet may pay, and whose money it may carry: what the entry form offers. */
export interface InventoryEntryFormView {
  inventoryWallet: InventoryWalletNamed;
  /** The liquidity providers' addresses: the only payees an inventory wallet pays. */
  providers: Array<{ payeeId: string; displayName: string; addresses: Array<{ id: string; chain: string; address: string; whitelistStatus: string }> }>;
  /** The wallets the books hold something for: the only wallets a payment may carry. */
  carries: Array<{
    wallet: InventoryWalletNamed;
    /** The wallet's own addresses, by network: where a return goes. */
    addresses: Array<{ chain: string; address: string }>;
    lines: Array<{ asset: string; chain: string; attributedMinor: string; onItsWayOutMinor: string; freeMinor: string }>;
  }>;
  said: string;
}

export const INVENTORY_ENTRY_FORM_SAID =
  'A payment out of an inventory wallet pays a liquidity provider, or returns money to the wallet it came from, and says whose money it carries. ' +
  'Only the wallets the books hold something for are offered, and no payment carries more than the books attribute to the wallet it names.';

export const INVENTORY_ENTRY_KIND_SAID: Readonly<Record<InventoryEntryKind, string>> = Object.freeze({
  swept_in: 'Swept in',
  paid_to_provider: 'Paid to a liquidity provider',
  returned: 'Returned',
  arrived: 'Arrived from outside',
  attributed: 'Attributed by the people',
  correction: 'A correction',
  network_fee: 'A network fee',
});
