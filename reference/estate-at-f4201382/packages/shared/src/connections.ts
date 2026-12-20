/**
 * CONNECTIONS (Spec AER360-CONNECT-1) — the one list.
 *
 * The owner, 12 December 2026: "Whenever possible, like exchange, for
 * instance, you need to build this in a generic way and leave it to the user
 * to fill the gap ... he should simply have a drop-down menu that shows all of
 * our exchanges and select and go with that. I don't want to build anything
 * for one particular exchange that would not work."
 *
 * So a connection is built once, for every provider of a kind. This file is
 * the list of the KINDS: for each, what a client may be asked to supply, and
 * what a connection of that kind may do. It holds one kind, an exchange, which
 * reads balances and, since Spec AER360-CONNECT-3, reads a deposit address. A
 * later kind is one more entry here.
 *
 * THE PROVIDERS OF A KIND ARE NOT IN THIS FILE, and are typed by hand nowhere.
 * They are read by the server from the reader it holds for the kind
 * (`services/connectionreader.ts` in the server), each with the fields that
 * provider asks for, and are served to the page with this list.
 *
 * NOTHING A CLIENT SUPPLIES IS EVER ANSWERED BACK. No shape in this file has a
 * place for a field's value: a connection is said by its name, its provider,
 * its state and when it was last read.
 *
 * Imports the one locale a date is said in (`when.ts`) and, as a type alone,
 * the shape of the page's second part (`estateconnections.ts`); nothing else.
 */
import { DATE_LOCALE } from './when.js';
import type { EstateConnectionsView } from './estateconnections.js';

/**
 * What a connection may do; a connection can do nothing that is not here. One
 * ability as built, and since Spec AER360-CONNECT-3 a second: to read where
 * one asset on one network is sent to reach the account. Both read. Nothing
 * here places, moves, sends, withdraws or changes anything at a provider.
 */
export const CONNECTION_ABILITIES = ['read_balances', 'read_deposit_address'] as const;
export type ConnectionAbility = (typeof CONNECTION_ABILITIES)[number];

/** Each ability as a page says it. */
export const CONNECTION_ABILITY_LABELS: Readonly<Record<ConnectionAbility, string>> = Object.freeze({
  read_balances: 'Read balances',
  read_deposit_address: 'Read a deposit address',
});

/**
 * WHAT A CLIENT MAY BE ASKED TO SUPPLY. A provider asks for some of these and
 * never for anything else; a provider that needs something that is not here is
 * not offered. Every one of them is typed into a field that hides it, is
 * sealed with the others, and is shown again nowhere.
 */
export const CONNECTION_FIELDS = ['key', 'secret', 'passphrase', 'account'] as const;
export type ConnectionField = (typeof CONNECTION_FIELDS)[number];

/** Each field as the form labels it. */
export const CONNECTION_FIELD_LABELS: Readonly<Record<ConnectionField, string>> = Object.freeze({
  key: 'Key',
  secret: 'Secret',
  passphrase: 'Passphrase',
  account: 'Account number',
});

/** The longest value a field may carry. A bound on the request, and nothing about any provider. */
export const CONNECTION_FIELD_MAX = 2000;

/** The longest name a client may give a connection. */
export const CONNECTION_NAME_MAX = 80;

export interface ConnectionKind {
  readonly id: string;
  /** As the pull-down says it. */
  readonly label: string;
  /** What a provider of this kind is called, as the second pull-down and the list are labelled. */
  readonly providerLabel: string;
  /**
   * What the form tells a person to do before he fills the fields, beside
   * them. AN INSTRUCTION, AND NOTHING MORE (Spec AER360-CONNECT-2): AER 360
   * does not check what a key is allowed to do, and no sentence says it does.
   */
  readonly instruction: string;
  /**
   * WHAT IS READ, SAID TRULY (Spec AER360-CONNECT-2), in one sentence, on the
   * form and where the balances are shown: the account a provider answers by
   * default, and that other accounts kept there are not shown.
   */
  readonly whatIsRead: string;
  /** The fields a provider of this kind may ask for. */
  readonly fields: readonly ConnectionField[];
  /** Everything a connection of this kind may do. */
  readonly abilities: readonly ConnectionAbility[];
}

/**
 * WHAT IS READ AT AN EXCHANGE (Spec AER360-CONNECT-2). The reader asks a
 * provider one question with nothing added to it, and a provider answers that
 * with the account it gives by default. A provider that keeps other accounts
 * beside it (for margin, for futures, for earning, for sub-accounts) is not
 * asked for them, and nothing is written for one provider to ask.
 */
export const EXCHANGE_WHAT_IS_READ =
  'What is read is the main account as the exchange answers it; other accounts kept at the exchange are not shown.';

/** THE LIST. One kind. */
export const CONNECTION_KINDS = Object.freeze([
  Object.freeze({
    id: 'exchange',
    label: 'An exchange',
    providerLabel: 'Exchange',
    instruction:
      'Create a key at the exchange that can only read. AER 360 never asks for more and never moves anything at an exchange.',
    whatIsRead: EXCHANGE_WHAT_IS_READ,
    fields: CONNECTION_FIELDS,
    abilities: Object.freeze(['read_balances', 'read_deposit_address'] as const),
  }),
] as const satisfies readonly ConnectionKind[]);

export type ConnectionKindId = (typeof CONNECTION_KINDS)[number]['id'];

/** The kind of that id, or null where the list holds none. */
export function connectionKind(id: string): ConnectionKind | null {
  return CONNECTION_KINDS.find((k) => k.id === id) ?? null;
}

/**
 * THE STATES OF A CONNECTION. `waiting`: asked for, read once, and waiting for
 * the people the charter asks to approve it. `connected`: approved, and read.
 * `removed`: taken away, its sealed secret destroyed.
 */
export const CONNECTION_STATES = ['waiting', 'connected', 'removed'] as const;
export type ConnectionState = (typeof CONNECTION_STATES)[number];

/** Each state as the page says it. */
export const CONNECTION_STATE_LABELS: Readonly<Record<ConnectionState, string>> = Object.freeze({
  waiting: 'Waiting for approval',
  connected: 'Connected',
  removed: 'Removed',
});

/**
 * HOW A READ ENDED. `read` is the only outcome that carries figures. The
 * others are kept and said in words, and are never a zero and never an earlier
 * figure shown as new.
 *
 * EACH ENDING IS AN OUTCOME OF ITS OWN (Spec AER360-CONNECT-2), so that a
 * refusal is never told as an outage and an outage never as a refusal:
 *
 *   `refused`         the provider refused the key, or what the key allows.
 *   `place_refused`   the provider refused the place the request came from.
 *   `not_reached`     the provider could not be reached, or answered that it
 *                     is not available. The reader's library tells those two
 *                     by one class of error, so the sentence says both.
 *   `timed_out`       the provider did not answer within the bound of time.
 *   `question_wrong`  the provider found the request itself wrong.
 *   `provider_error`  the provider answered, and its answer was an error that
 *                     is none of the above.
 *   `failed`          the read failed for a cause that is none of the above:
 *                     an answer that could not be taken as it stood, or a
 *                     fault on this side.
 *   `key_not_read_only`  a reader that can tell what a key may do found that
 *                     this one can do more than read. NO READER OF THIS
 *                     REPOSITORY ANSWERS IT: the library the deployment's
 *                     reader stands on cannot say what a key is allowed to do,
 *                     so AER 360 does not check it and nothing says that it
 *                     does. The outcome is kept for a reader that can.
 */
export const CONNECTION_READ_OUTCOMES = [
  'read',
  'refused',
  'place_refused',
  'not_reached',
  'timed_out',
  'question_wrong',
  'provider_error',
  'failed',
  'key_not_read_only',
] as const;
export type ConnectionReadOutcome = (typeof CONNECTION_READ_OUTCOMES)[number];

/** Each outcome that carries no figure, in its own sentence. */
export const CONNECTION_READ_OUTCOME_WORDS: Readonly<Record<Exclude<ConnectionReadOutcome, 'read'>, string>> = Object.freeze({
  refused: 'The provider refused this key, or what this key is allowed to do.',
  place_refused: 'The provider refused the place this request came from.',
  not_reached: 'The provider could not be reached, or answered that it is not available.',
  timed_out: 'The provider did not answer in time.',
  question_wrong: 'The provider found the request AER 360 sent wrong.',
  provider_error: 'The provider answered with an error.',
  failed: 'The read failed.',
  key_not_read_only: 'This key can do more than read. A key that can only read is needed.',
});

/** The longest a provider's own words are kept or shown. */
export const CONNECTION_WORDS_MAX = 300;

/**
 * HOW A READ THAT GAVE NO FIGURE IS SAID, WHEREVER IT IS SAID (Spec
 * AER360-CONNECT-2): the outcome's own sentence, and then the provider's own
 * words where it gave any, as its words and under its name. `words` is what
 * the estate kept of them: bounded, and with every part of what the client
 * supplied taken out before it was kept. Where the provider gave none, what
 * was kept is the outcome's own sentence, and it is said once.
 *
 * THE WORDS ARE SAID TO BE THE PROVIDER'S ONLY WHERE THE PROVIDER ANSWERED:
 * a refusal, a request it found wrong, an answer with an error. Where it
 * could not be reached, did not answer in time, or the read failed for
 * another cause, nobody at the provider said anything that is known to be
 * its own, and the words are what the reader reported; they are said as
 * that.
 */
export const CONNECTION_OUTCOMES_THE_PROVIDER_ANSWERED: readonly ConnectionReadOutcome[] = Object.freeze([
  'refused',
  'place_refused',
  'question_wrong',
  'provider_error',
  'key_not_read_only',
] as const);

export function connectionReadSaid(
  outcome: Exclude<ConnectionReadOutcome, 'read'>,
  words: string | null,
  providerName: string,
): string {
  // eslint-disable-next-line security/detect-object-injection -- an outcome of the closed list
  const own = CONNECTION_READ_OUTCOME_WORDS[outcome];
  if (words === null || words === '' || words === own) return own;
  return CONNECTION_OUTCOMES_THE_PROVIDER_ANSWERED.includes(outcome)
    ? `${own} ${providerName} said: “${words}”`
    : `${own} What was reported: “${words}”`;
}

/** The one sentence a person who sees part of the estate is told. */
export const CONNECTIONS_READ_AT_THE_ROOT = 'Connections are read at the root of the estate.';

/** What a person is told where the connection they named is not one of the estate's. */
export const NO_SUCH_CONNECTION = 'No such connection.';

/* ── the shapes the roads answer ─────────────────────────────────────────── */

/** One provider of a kind, as the pull-down offers it. */
export interface ConnectionProviderView {
  /** The provider's own identifier, as the reader names it. */
  id: string;
  /** The provider's own name. */
  name: string;
  /** The fields this provider asks for, in the order the form asks them. */
  fields: ConnectionField[];
}

/** One kind, with the providers the server reads for it. */
export interface ConnectionKindView {
  id: string;
  label: string;
  providerLabel: string;
  instruction: string;
  /** What is read, in one sentence: the form says it beside the fields. */
  whatIsRead: string;
  abilities: Array<{ id: ConnectionAbility; label: string }>;
  providers: ConnectionProviderView[];
}

/** One connection of the estate. It has no place for anything the client supplied but its name. */
export interface ConnectionView {
  id: string;
  kind: string;
  kindLabel: string;
  providerId: string;
  /** The provider's own name; its identifier where the reader no longer names it. */
  providerName: string;
  name: string;
  state: ConnectionState;
  stateLabel: string;
  /** How many approvals the charter asks, and how many have been given. */
  approvalsRequired: number;
  approvalsGiven: number;
  askedAt: string;
  /** When the connection was made. Null while it waits. */
  connectedAt: string | null;
  /** When it was last read. Null where it never was. */
  lastReadAt: string | null;
  lastReadOutcome: ConnectionReadOutcome | null;
  /**
   * The last read in words where it carried no figure. Null otherwise. Never
   * a provider's words (the security reading of pull request 182, finding
   * 4): the outcome's own sentence, or what AER 360 itself said of the read.
   */
  lastReadWords: string | null;
}

/** The Connections page's whole answer (`GET /v1/connections`). */
export interface ConnectionsView {
  kinds: ConnectionKindView[];
  connections: ConnectionView[];
  /**
   * THE CEILING ON THE CONNECTIONS ONE ESTATE HOLDS (Spec AER360-LOWS-1), as
   * the register of external wallets says its own. `limit` is the
   * deployment's setting, or null where it is not set; `room` is how many
   * more may be asked for, or null with it. `closed` is the one sentence
   * said where the setting is not set (no connection can be asked for, and
   * it is a fault of the deployment); `full` the one said where the estate
   * is at its ceiling. Each null where it does not apply. Optional so that a
   * page holding this bundle still draws an answer from a server that does
   * not carry them yet.
   */
  limit?: number | null;
  room?: number | null;
  closed?: string | null;
  full?: string | null;
  /**
   * THE ADDRESSES PUT FORWARD AS PAYEES FROM THIS ESTATE'S CONNECTIONS (Spec
   * AER360-CONNECT-3), newest first: each with the payee it became, how that
   * payee's address stands today, and where it came from. Optional, as the
   * members above are.
   */
  putForward?: ConnectionPayeeOriginView[];
  /**
   * THE PAGE'S SECOND PART (Spec AER360-CONNECT-3, group 2): this estate's
   * connections with other estates of AER 360, and its own receiving
   * addresses that it may choose to give through one. Optional, as above.
   */
  betweenEstates?: EstateConnectionsView;
}

/** The deployment's setting that states how many connections one estate may hold. */
export const CONNECTIONS_SETTING = 'AER360_CONNECTIONS_PER_ESTATE';

/**
 * WHAT AN ESTATE AT ITS CEILING IS TOLD (Spec AER360-LOWS-1): how many
 * connections it holds, that the ceiling is the deployment's and no rule of
 * the estate's charter, and the road. Said by the refusal and by the page.
 */
export function connectionsCeilingSentence(held: number, limit: number): string {
  return (
    `This estate holds ${held} ${held === 1 ? 'connection' : 'connections'}, standing or waiting for approval, and this deployment allows an estate ${limit}, ` +
    'so no other can be asked for. The ceiling is a setting of this deployment, not a rule of your charter. Removing one makes room for another.'
  );
}

/**
 * WHAT A READ THAT GAVE NO FIGURE SAYS OF WHEN IT WAS TRIED AND WHEN IT WILL
 * BE TRIED AGAIN (Spec AER360-LOWS-1). A read that failed, or was not begun,
 * is not tried again at every opening of Holdings: it is remembered for a
 * time that grows with each failure in a row. The page says so beside the
 * sentence of how the read ended, in whole minutes, so that nobody takes a
 * read remembered for a read just made.
 */
export function connectionTriedAgainSaid(args: { triedAgoMs: number; againInMs: number }): string {
  const minutes = (ms: number): number => Math.max(1, Math.round(ms / 60_000));
  const said = (count: number): string => `${count} ${count === 1 ? 'minute' : 'minutes'}`;
  const tried = args.triedAgoMs < 60_000 ? 'Last tried less than a minute ago.' : `Last tried ${said(minutes(args.triedAgoMs))} ago.`;
  const again =
    args.againInMs <= 0 ? 'It is tried again at the next opening of this page.' : `It will be tried again in about ${said(minutes(args.againInMs))}, when this page is next opened after that.`;
  return `${tried} ${again}`;
}

/** What asking for a connection, or approving one, answers. */
export interface ConnectionChangeView {
  connection: ConnectionView;
}

/* ══════════════════════════════════════════════════════════════════════════
 * A PROVIDER'S DEPOSIT ADDRESS, READ AND PUT FORWARD AS A PAYEE (Spec
 * AER360-CONNECT-3, group 1)
 *
 * The owner's list of 10 December 2026, its sixth item: "The ... deposit
 * addresses come into the address book as verified entries." For a
 * connection that stands, a person may ask where to send one asset on one
 * network to that account. AER 360 reads the answer from the provider under
 * the sealed key and shows it, and the address can be put forward as a payee
 * by the payees' own road.
 *
 * WHAT "VERIFIED" MEANS HERE, AND ALL IT MEANS: AER 360 read the address from
 * the provider under the estate's own key, on the date said. It approves
 * nothing and shortens nothing. The proposal is an ordinary one, and the
 * estate's approvers read where it came from before they agree.
 *
 * EACH SHOWING IS A READ OF THAT MOMENT. A provider may change an address.
 * Nothing is kept as the address between two reads beyond the proposal and
 * the payee themselves, which say the date they were read.
 * ══════════════════════════════════════════════════════════════════════════ */

/**
 * HOW A READ OF A DEPOSIT ADDRESS ENDED WHERE IT GAVE NO ADDRESS. The reader's
 * own endings, each in the sentence it already has, and one that is new here:
 *
 *   `not_answered`  the provider, or this key, cannot answer deposit
 *                   addresses, or holds none for that asset on that network.
 *                   A provider may answer only where an address was made
 *                   before; AER 360 never makes one, since that would change
 *                   the provider's own state.
 */
export const CONNECTION_ADDRESS_ENDINGS = [
  'refused',
  'place_refused',
  'not_reached',
  'timed_out',
  'question_wrong',
  'provider_error',
  'failed',
  'not_answered',
] as const;
export type ConnectionAddressEnding = (typeof CONNECTION_ADDRESS_ENDINGS)[number];

/** Each ending of a deposit address's read, in its own sentence. */
export const CONNECTION_ADDRESS_ENDING_WORDS: Readonly<Record<ConnectionAddressEnding, string>> = Object.freeze({
  refused: CONNECTION_READ_OUTCOME_WORDS.refused,
  place_refused: CONNECTION_READ_OUTCOME_WORDS.place_refused,
  not_reached: CONNECTION_READ_OUTCOME_WORDS.not_reached,
  timed_out: CONNECTION_READ_OUTCOME_WORDS.timed_out,
  question_wrong: CONNECTION_READ_OUTCOME_WORDS.question_wrong,
  provider_error: CONNECTION_READ_OUTCOME_WORDS.provider_error,
  failed: 'The provider answered with what could not be understood, or the read failed on this side.',
  not_answered: 'The provider, or this key, cannot answer deposit addresses, or holds no address for that asset on that network.',
});

/**
 * A read that gave no address, as it is said: the ending's own sentence, and
 * after it only what AER 360 itself said of the read in a sentence of its
 * own. Never a provider's words: of a connection that stands they are kept
 * nowhere and shown to nobody (the security reading of pull request 182,
 * finding 4), and the person who asks here is not known to be the person who
 * typed the key.
 */
export function connectionAddressEndingSaid(ending: ConnectionAddressEnding, ownWords: string | null): string {
  // eslint-disable-next-line security/detect-object-injection -- an ending of the closed list
  const own = CONNECTION_ADDRESS_ENDING_WORDS[ending];
  if (ownWords === null || ownWords === '' || ownWords === own) return own;
  return `${own} ${ownWords}`;
}

/** A day in words, said in the one zone every reader shares: "18 December 2026 (UTC)". */
export function connectionDayInWords(iso: string): string {
  const when = new Date(iso);
  if (Number.isNaN(when.getTime())) return iso;
  return `${when.toLocaleDateString(DATE_LOCALE, { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })} (UTC)`;
}

/**
 * WHY AN ADDRESS THAT WAS READ IS NOT SHOWN. Each is a sentence of its own,
 * and with each no proposal can be made.
 *
 *   `tag`              the provider answered a tag or a memo with the address.
 *   `asset`            the provider answered for another asset, or named none.
 *   `network_unknown`  the provider named a network AER 360 does not know as
 *                      one this estate pays on, or named none.
 *   `network_other`    the provider answered an address on another network
 *                      than the one asked.
 *   `form`             the address is not of the network's form, by the check
 *                      every payee's address passes.
 */
export const CONNECTION_ADDRESS_NOT_SHOWN_REASONS = ['ending', 'tag', 'asset', 'network_unknown', 'network_other', 'form'] as const;
export type ConnectionAddressNotShownReason = (typeof CONNECTION_ADDRESS_NOT_SHOWN_REASONS)[number];

/**
 * THE TAG'S SENTENCE (the brief: "WHERE THE PROVIDER ANSWERS A TAG OR A MEMO,
 * AER 360 SAYS SO IN PLAIN WORDS AND DOES NOT OFFER THE ADDRESS AS A PAYEE").
 * A payment that cannot carry the tag would be lost at the provider, and
 * nothing in AER 360's payments carries one.
 */
export function connectionAddressTagSaid(providerName: string, asset: string, networkName: string): string {
  return (
    `${providerName} answered that a payment of ${asset} on ${networkName} to this account must carry a tag (also called a memo) beside the address. ` +
    'Nothing in AER 360’s payments carries a tag, and a payment sent without it would be lost at the provider. ' +
    'So the address is not shown here and cannot be put forward as a payee.'
  );
}

/**
 * The provider answered for another asset than the one asked, or named none.
 *
 * WHAT THE PROVIDER WROTE IS NOT REPEATED (the security reading of pull
 * request 187, finding 4). As built the code it answered stood in the
 * sentence between quotation marks, and so on the page, in the trail and in
 * a refusal: up to eighty characters of a provider's choosing, the
 * characters that reverse or hide text among them, in a sentence AER 360
 * says and keeps, to a person who is not known to be the one who typed the
 * key. `answered` is read only for whether the provider named an asset.
 */
export function connectionAddressAssetSaid(providerName: string, asked: string, answered: string | null): string {
  return answered === null
    ? `${providerName} answered an address and did not say which asset it is for, so AER 360 does not know that it is for ${asked}. The address is not shown and no proposal is offered.`
    : `${providerName} answered an address for another asset than ${asked}, which was asked. The address is not shown and no proposal is offered.`;
}

/**
 * THE NETWORK'S SENTENCE, where the provider named a network AER 360 does not
 * know (the owner's ruling of 18 December 2026 on this spec: strict). A name
 * is a network of this estate only where it is, exactly, the name or the
 * identifier AER 360's own list of networks holds for it. A provider that
 * names a network by a code of its own is therefore offered nothing, and the
 * sentence says so and never guesses.
 *
 * WHAT THE PROVIDER WROTE IS NOT REPEATED (the security reading of pull
 * request 187, finding 4), for the reason said above the asset's sentence:
 * as built the provider's own word for the network stood here between
 * quotation marks. `answered` is read only for whether a network was named.
 */
export function connectionAddressNetworkUnknownSaid(providerName: string, asked: string, answered: string | null): string {
  return answered === null
    ? `${providerName} answered an address and did not name its network, so AER 360 does not know that it is on ${asked}. The address is not shown and no proposal is offered.`
    : `${providerName} named a network which AER 360 does not know as one this estate pays on. AER 360 cannot tell that it is ${asked}, so the address is not shown and no proposal is offered.`;
}

/** The provider answered an address on another network than the one asked. */
export function connectionAddressNetworkOtherSaid(providerName: string, asked: string, answeredName: string): string {
  return `${providerName} answered an address on ${answeredName}, not on ${asked}, which was asked. The address is not shown and no proposal is offered.`;
}

/** The address is not of the network's form. */
export function connectionAddressFormSaid(providerName: string, networkName: string): string {
  return `${providerName} answered an address that is not of the form of an address on ${networkName}, so it is not shown and no proposal is offered.`;
}

/**
 * WHERE AN ADDRESS CAME FROM, as the proposal and the payee say it: read from
 * that connection, by its name, on that date, for that asset and network.
 */
export function connectionAddressCameFromSaid(args: {
  connectionName: string;
  providerName: string;
  asset: string;
  networkName: string;
  readAt: string;
}): string {
  return `Read by AER 360 from the connection “${args.connectionName}” at ${args.providerName} on ${connectionDayInWords(args.readAt)}, for ${args.asset} on ${args.networkName}.`;
}

/** What the page says beneath an address it shows: what "read" means, and all it means. */
export const CONNECTION_ADDRESS_WHAT_READ_MEANS =
  'AER 360 read this address from the provider under this estate’s own key, at the moment shown. That is all it means: nothing is approved by it. A provider may change an address, so it is read again each time it is shown and again when it is put forward.';

/**
 * THE NAME A PAYEE PUT FORWARD FROM A CONNECTION IS GIVEN: the connection, by
 * the estate's own name for it, the asset and the network.
 *
 * IT SAYS NOTHING OF WHERE THE ADDRESS CAME FROM (the security reading of
 * pull request 187, finding 1). As built the name ended ", read from this
 * connection on" and a date, and the payee's references carried AER 360's
 * sentence of the read. Both are free text of the payees' own road, which
 * any person who may prepare a payee can write with any address: so an
 * address nobody read could stand before the approvers under a sentence in
 * AER 360's voice. Where an address came from is said by AER 360's own
 * record alone (`payeeAddressOriginSaid`), which no person can write.
 */
export function connectionPayeeName(args: { connectionName: string; asset: string; networkName: string }): string {
  return `${args.connectionName}: ${args.asset} on ${args.networkName}`;
}

/**
 * WHERE A PAYEE'S ADDRESS CAME FROM, AS THE PAYEES PAGE SAYS IT BESIDE THE
 * ADDRESS, where the address is sent for approval and approved (the security
 * reading of pull request 187, finding 1). The sentence is made by the server
 * from the row it wrote when the address was put forward, and from nothing a
 * person typed: `cameFrom` is the read's or the giving's own sentence, and
 * `ended` that the connection has since been removed or ended, or the address
 * taken back. It says whose words it is, and whose words a payee's name is.
 */
export function payeeAddressOriginSaid(cameFrom: string, ended: string | null): string {
  return (
    `AER 360’s own record of where this address came from: ${cameFrom}${ended === null ? '' : ` ${ended}`} ` +
    'AER 360 wrote this line itself, from what it kept when the address was put forward. ' +
    'A payee’s name and references are text that a person can type, and are no record of where an address came from.'
  );
}

/** What asking a connection for a deposit address answers (`POST /v1/connections/{id}/deposit-address`). */
export interface ConnectionDepositAddressView {
  connectionId: string;
  connectionName: string;
  providerName: string;
  /** The asset and the network asked, the network by its identifier and its name. */
  asset: string;
  chain: string;
  chainName: string;
  /** When the provider was asked. The read is of that moment and of no other. */
  readAt: string;
  /** The address, only where it may be paid to; null wherever it is not shown. */
  address: string | null;
  /** Why no address is shown, in one sentence; null where one is. */
  notShown: string | null;
  /** Which reason that sentence is; null where an address is shown. */
  reason: ConnectionAddressNotShownReason | null;
  /** How the read ended where it gave no address; null where the provider answered one. */
  ending: ConnectionAddressEnding | null;
  /** Where the address came from, as the proposal would say it; null where none is shown. */
  cameFrom: string | null;
  /** Whether the address can be put forward as a payee. Never true without an address. */
  mayPutForward: boolean;
}

/** What putting an address forward answers: the payee the payees' own road made, and what was done, in one sentence. */
export interface ConnectionAddressPutForwardView {
  payeeId: string;
  payeeAddressId: string;
  payeeName: string;
  chain: string;
  chainName: string;
  address: string;
  cameFrom: string;
  sentence: string;
}

/** What a person is told when an address was put forward. It approves nothing, and says so. */
export function connectionAddressPutForwardSaid(payeeName: string): string {
  return `The address was put forward as the payee “${payeeName}”. It is a proposal and nothing more: it is sent for approval and approved on the Payees page, by the people your charter asks for, and nothing can be paid to it until they have.`;
}

/**
 * ─── A PUTTING FORWARD THAT WAS NOT MADE BECAUSE OF A BOUND OF THE SERVICE
 * ─── (the security reading of pull request 187 at 187b5978, finding 2) ──────
 *
 * As built every putting forward of every estate, from a provider's
 * connection and from another estate's given address alike, waited in one
 * line for the whole process, with no bound on how many waited or on how
 * long a turn was held. Now an estate's puttings forward take turns among
 * themselves, only so many may wait, and a turn has an end. Each of the five
 * ways a press can meet one of those bounds is said here, in its own
 * sentence, for both roads:
 *
 *   `line_full`                as many of the estate's own puttings forward
 *                              as may be under way or waiting already are.
 *                              Nothing was begun.
 *   `turn_not_in_time`         its turn did not come in time. Nothing was
 *                              begun.
 *   `held_too_long`            the turn was taken, and what it must hold was
 *                              not had in time. The payees' road was not
 *                              asked.
 *   `payees_road_not_in_time`  the payees' own road was asked and did not
 *                              answer before the turn's end. Nothing was
 *                              recorded here; WHETHER THAT ROAD WENT ON TO
 *                              MAKE THE PAYEE IS NOT KNOWN, AND THE SENTENCE
 *                              SAYS THAT IT IS NOT KNOWN.
 *   `origin_not_recorded`      the payees' road made the payee, and the
 *                              record of where its address came from was not
 *                              written in time. The payee stands, and the
 *                              sentence says so.
 *
 * The first three say that nothing was changed, which is so. The last two do
 * not say it, since it would not be so. The figures are handed in by the
 * server, whose technical constants they are; none is a rule of any charter.
 *
 * ─── THE LAST TWO ARE NO REFUSALS ANY MORE (the reading of pull request 187
 * ─── at 0770f344, finding 6; Spec AER360-CONNECT-5) ─────────────────────────
 *
 * As that work left them, the last two were answered as the first three are:
 * a refusal, in the code and under the 429 of "more than may be, press
 * again", with the turn's transaction undone, its locks let go, and the
 * request to the payees' road LEFT RUNNING with nothing kept of it. So a
 * payee could be made after the taking back or the end the locks had kept
 * out, and stood with no record of where its address came from; a second
 * press of the same address was not stopped by the first; and the person was
 * answered as one whose press changed nothing.
 *
 * NOW A REQUEST THE PAYEES' ROAD WAS ASKED IS NEVER LET GO OF. Where the
 * turn's end comes first, AER 360 keeps the request, and SETTLES IT WHEN THE
 * ROAD ANSWERS, with no further press: a payee that was made is recorded
 * with where its address came from. Where the payee was made and that record
 * could not be written in time, it is written after. Either is answered as
 * what it is, AN ACT THAT IS NOT YET SETTLED AND WAS NOT REFUSED
 * (`PutForwardNotSettledView`, which the two roads answer under the status
 * of a thing accepted and not finished, and never under a refusal's code),
 * in a sentence that says which of the two happened
 * (`putForwardNotSettledSaid`). A press of an address whose earlier putting
 * forward is not settled yet begins nothing, and is told so.
 *
 * AND ONE REFUSAL IS NEW, where nothing was changed: `stands_with_no_origin`.
 * Before the payees' road is asked, the register is looked on for an address
 * of this estate, on the same network, that stands with no record of where
 * it came from. Where one does, no second payee of it is made.
 */
export const PUT_FORWARD_NOT_DONE_REASONS = ['line_full', 'turn_not_in_time', 'held_too_long', 'stands_with_no_origin'] as const;
export type PutForwardNotDoneReason = (typeof PUT_FORWARD_NOT_DONE_REASONS)[number];

/**
 * HOW A PUTTING FORWARD STANDS WHERE IT IS NOT YET SETTLED. None is a refusal,
 * and none says that nothing was changed.
 *
 *   `payee_not_yet_known`      the payees' own road was asked, and by the
 *                              turn's end AER 360 had not learned whether it
 *                              made the payee. AER 360 DOES NOT YET KNOW,
 *                              keeps the request, and settles it as soon as
 *                              it learns.
 *   `origin_not_yet_recorded`  the payees' road made the payee, and the
 *                              record of where its address came from was
 *                              not written in time. The payee stands; the
 *                              record is being written.
 *   `pressed_before`           this address was pressed before, and that
 *                              putting forward is not settled yet. Nothing
 *                              was begun by this press.
 */
export const PUT_FORWARD_NOT_SETTLED_REASONS = ['payee_not_yet_known', 'origin_not_yet_recorded', 'pressed_before'] as const;
export type PutForwardNotSettledReason = (typeof PUT_FORWARD_NOT_SETTLED_REASONS)[number];

/**
 * WHAT PUTTING AN ADDRESS FORWARD ANSWERS WHERE IT IS NOT YET SETTLED, on
 * both roads, in place of the payee: which of the three it is, the address,
 * and the one sentence. It carries a `sentence` as the answer of a putting
 * forward that was made does, so a page that says that sentence says this
 * one. It names no payee: where one was made, the Payees page and the list
 * of the addresses put forward say it once the record is written.
 */
export interface PutForwardNotSettledView {
  notSettled: PutForwardNotSettledReason;
  chain: string;
  chainName: string;
  address: string;
  sentence: string;
}

/** Whether what a putting forward answered is that it is not yet settled. */
export function isPutForwardNotSettled(answer: object): answer is PutForwardNotSettledView {
  return 'notSettled' in answer && (PUT_FORWARD_NOT_SETTLED_REASONS as readonly unknown[]).includes((answer as { notSettled: unknown }).notSettled);
}

/** A bound of time as a sentence says it: whole seconds, never fewer than one. */
function secondsSaid(ms: number): string {
  const seconds = Math.max(1, Math.ceil(ms / 1000));
  return `${seconds} ${seconds === 1 ? 'second' : 'seconds'}`;
}

/** What a person is told where a putting forward met one of the service's own bounds. */
export function putForwardNotDoneSaid(reason: PutForwardNotDoneReason, figures: { lineAtMost: number; waitAtMostMs: number; turnAtMostMs: number }): string {
  switch (reason) {
    case 'line_full':
      return (
        `Nothing was put forward: the line is full. ${figures.lineAtMost} puttings forward of this estate are already under way or waiting their turn, which is as many as may be at one time. ` +
        'Nothing was changed. Press again in a moment.'
      );
    case 'turn_not_in_time':
      return `Nothing was put forward: its turn did not come within ${secondsSaid(figures.waitAtMostMs)}, because other puttings forward were still under way. Nothing was changed. Press again in a moment.`;
    case 'held_too_long':
      return (
        'Nothing was put forward: the turn took too long. What a putting forward must hold while it is made could not be had in time, so it was given up before the Payees page’s own road was asked. ' +
        'Nothing was changed. Press again in a moment.'
      );
    case 'stands_with_no_origin':
      return (
        'Nothing was put forward: this address already stands on the Payees page, and AER 360 holds no record of where that one came from. ' +
        'Nothing was changed. No second payee of the same address is made here. ' +
        'If the address was put forward a moment ago, its record may still be being written: read this page again in a moment. ' +
        'Otherwise a person typed it, or its record was never written; once it has been rejected or removed on the Payees page, the address can be put forward again.'
      );
  }
}

/**
 * What a person is told where a putting forward is not yet settled. EACH SAYS
 * WHICH OF THE THREE HAPPENED, THAT IT WAS NOT REFUSED OR THAT NOTHING WAS
 * BEGUN, WHAT AER 360 DOES NEXT WITHOUT ANOTHER PRESS, AND WHAT IT DOES NOT
 * YET KNOW. None says that nothing was changed, since that would not be so.
 * Each also says what stands where the settling itself could not be done,
 * so that no sentence here promises more than is kept.
 */
export function putForwardNotSettledSaid(reason: PutForwardNotSettledReason, figures: { turnAtMostMs: number }): string {
  switch (reason) {
    case 'payee_not_yet_known':
      return (
        `This putting forward is not finished, and it was not refused. The Payees page’s own road was asked to make the payee, and AER 360 had not learned within ${secondsSaid(figures.turnAtMostMs)} whether it did, ` +
        'so AER 360 let go of what it was holding for it and answers now. AER 360 does not yet know whether the payee was made. ' +
        'It keeps the request and settles it as soon as it learns, with no further press: a payee that was made is then recorded with where its address came from, and is listed on this page among the addresses put forward; ' +
        'where none was made, nothing is listed, and the address can be pressed again. Do not press again for this address before then. ' +
        'Should a payee of this address come to stand on the Payees page with nothing said beside its address of where it came from, that record could not be written, and pressing again will say so.'
      );
    case 'origin_not_yet_recorded':
      return (
        'The payee was made, and the putting forward is not finished. The Payees page’s own road made the payee, which stands there as a proposal, but AER 360 could not record in time where its address came from. ' +
        'It is recording that now, with no further press: once it has, the address is listed on this page among the addresses put forward, and the Payees page says beside the address where it came from. ' +
        'Until then nothing is said beside it. Do not press again for this address. ' +
        'Should nothing be said beside it after that, the record could not be written, and pressing again will say so.'
      );
    case 'pressed_before':
      return (
        'This address was pressed before, and that putting forward is not settled yet: either the Payees page’s own road has not yet answered whether it made the payee, or AER 360 is still recording where the payee’s address came from. ' +
        'Nothing was begun by this press, and no second payee is made. AER 360 settles the first with no further press. Read this page again in a moment.'
      );
  }
}

/**
 * ONE ADDRESS THAT WAS PUT FORWARD FROM A CONNECTION, as the Connections page
 * lists it: the payee it became, how that payee's address stands today in the
 * payees' own words, and where it came from. `ended` is said where the
 * connection it came from has since been removed or ended; the payee stays a
 * payee.
 */
export interface ConnectionPayeeOriginView {
  id: string;
  payeeId: string;
  payeeAddressId: string;
  payeeName: string;
  chain: string;
  chainName: string;
  address: string;
  /** How the payee's address stands on the payees' own register. */
  whitelistStatus: string;
  cameFrom: string;
  putForwardAt: string;
  /** That the connection it came from has ended, and when; null while it stands. */
  ended: string | null;
}

/** What a payee put forward from a provider's connection says once that connection was removed. */
export function connectionRemovedSinceSaid(removedAt: string | null): string {
  return removedAt === null
    ? 'The connection this address was read from has since been removed. The payee stays a payee.'
    : `The connection this address was read from was removed on ${connectionDayInWords(removedAt)}. The payee stays a payee.`;
}
