/**
 * THE ESTATE'S ACTIONS, IN WORDS (Spec AER360-TRAIL-1) — the one table.
 *
 * The owner, 10 December 2026: "Vault action in this one, you need to have all
 * the specific requests kept as a historical trail." By that he means an
 * administrative request on the estate: adding or removing a person, a device,
 * a payee's address, a rule, an agent, a wallet, and the like. In AER 360's
 * words these are the estate's actions, and the Actions page reads them from
 * `audit_log`.
 *
 * EVERY KIND THE TRAIL CAN HOLD HAS ONE ROW HERE, and a row is one of two
 * things:
 *
 *   SHOWN — a plain label, a sentence for a person, the group it belongs to,
 *   what its subject is, and, FIELD BY FIELD, what of the row's `detail` the
 *   page may show. Nothing else of `detail` reaches the page.
 *
 *   THE MACHINERY'S OWN — a row the platform writes of its own working (a
 *   price read, a session, a step of a payment on its way). It is kept and is
 *   in the `audit` register's file; it is not shown on the page.
 *
 * The server's suite holds this table against `AUDIT_ACTIONS` key for key, so
 * no kind can be added to the trail without its words, and no kind can stand
 * here that the trail does not know.
 *
 * NEVER A CREDENTIAL, A KEY, A TOKEN, A SECRET OR THE ADDRESS OF A MACHINE.
 * A field is named here only where the writer of its kind was read and the
 * field is a fact a person may read. `looksLikeAKey` is the belt beneath the
 * table: a named field whose name or value has the shape of one is withheld
 * all the same, by the server, before anything is served.
 *
 * Imports nothing.
 */

/** The eight groups of the owner's brief, in the order the page offers them. */
export const ACTION_GROUPS = [
  'people',
  'charter',
  'payees',
  'wallets',
  'agents',
  'recovery',
  'payments',
  'billing',
] as const;
export type ActionGroup = (typeof ACTION_GROUPS)[number];

/** Each group as the pull-down says it. */
export const ACTION_GROUP_LABELS: Readonly<Record<ActionGroup, string>> = Object.freeze({
  people: 'People and devices',
  charter: 'The charter and its rules',
  payees: 'Payees and addresses',
  wallets: 'Wallets',
  agents: 'Agents',
  recovery: 'Recovery',
  payments: 'Payments',
  billing: 'Billing',
});

/**
 * WHAT A ROW'S SUBJECT IS, where the estate keeps a row it can be named from.
 * The server reads the name from that row, inside the estate; where a kind
 * names none, the page says the kind's own noun and no name.
 */
export const ACTION_SUBJECTS = ['run', 'payment', 'payee', 'payee_address', 'agent', 'wallet', 'charter_change', 'none'] as const;
export type ActionSubject = (typeof ACTION_SUBJECTS)[number];

/** One field of `detail` the page may show: the field's name in the row, and its label. */
export type ActionField = readonly [key: string, label: string];

export interface ShownAction {
  readonly shown: true;
  readonly group: ActionGroup;
  /** The plain label, a few words. */
  readonly label: string;
  /** The sentence for a person. */
  readonly sentence: string;
  /** What the row is about, as a noun: "a payment run". */
  readonly on: string;
  readonly subject: ActionSubject;
  /** How the act stands in its request: it asks, it signs, it ends, or it is a step on the way. */
  readonly part: ActionPart;
  readonly fields: readonly ActionField[];
}

export interface MachineryAction {
  readonly shown: false;
}

export type ActionWords = ShownAction | MachineryAction;

/**
 * WHERE AN ACT STANDS IN ITS REQUEST. Acts that share a subject are shown
 * together as one request and what became of it: who asked, who signed, how
 * it ended. `refused` is an end as well, and is said as one.
 */
export const ACTION_PARTS = ['asked', 'signed', 'ended', 'refused', 'step'] as const;
export type ActionPart = (typeof ACTION_PARTS)[number];

/** The mark that a kind is the machinery's own and is not shown on the page. */
export const MACHINERY: MachineryAction = Object.freeze({ shown: false });

const act = (
  group: ActionGroup,
  part: ActionPart,
  label: string,
  sentence: string,
  on: string,
  subject: ActionSubject = 'none',
  fields: readonly ActionField[] = [],
): ShownAction => Object.freeze({ shown: true, group, part, label, sentence, on, subject, fields: Object.freeze([...fields]) });

const THE_ESTATE = 'the estate';
const A_RUN = 'a payment run';
const A_PAYMENT = 'a payment';
const AN_ADDRESS = 'a payee’s address';
const A_WALLET = 'a wallet';
const AN_AGENT = 'an agent';
const A_CHANGE = 'a change to the charter';
const THE_CHARTER = 'the charter';
const AN_INVITATION = 'an invitation';
const THE_RECOVERY = 'the recovery right';
const AN_INCOMING_TRANSFER = 'an incoming transfer';
const AN_EXTERNAL_WALLET = 'an external wallet';
const THE_INVENTORY = 'the inventory';
/** What of a change to the inventory a person may read: what was asked, how it stands, and the count. */
const INVENTORY_CHANGE_FIELDS: readonly ActionField[] = [
  ['change', 'Change'],
  ['said', 'How it stands'],
  ['collected', 'People who have agreed'],
  ['approvalsRequired', 'People who must agree'],
  ['undoesSaid', 'What it undoes'],
];
/** What of an external wallet's row a person may read: the three facts a person gave, and nothing else. */
const EXTERNAL_WALLET_FIELDS: readonly ActionField[] = [
  ['networkName', 'Network'],
  ['address', 'Address'],
  ['name', 'Name'],
];
const A_CONNECTION = 'a connection';
const A_CONNECTION_BETWEEN_ESTATES = 'a connection with another estate';
const A_GROUP_CHANGE = 'a change of the estate’s groups';
const A_WALLET_CHANGE = 'a change to a wallet';
const A_DEVICE_REMOVAL = 'the removal of a device';

/**
 * THE TABLE. Keyed by the kind as the trail stores it; a stored name is never
 * shown to a person.
 */
export const ACTION_WORDS: Readonly<Record<string, ActionWords>> = Object.freeze({
  // ── the estate itself ────────────────────────────────────────────────────
  'workspace.created': MACHINERY,
  'workspace.provisioned': MACHINERY,
  'workspace.provisioning_blocked': MACHINERY,
  'workspace.suspended': act('charter', 'ended', 'Estate suspended', 'The estate was suspended.', THE_ESTATE),
  'workspace.reactivated': act('charter', 'ended', 'Estate reactivated', 'The estate was reactivated.', THE_ESTATE),
  'workspace.base_currency_set': act('charter', 'ended', 'Base currency set', 'The estate’s base currency was set.', THE_ESTATE),
  'workspace.display_currency_set': act('charter', 'ended', 'Display currency set', 'The currency the estate is displayed in was set.', THE_ESTATE),
  'workspace.sandbox_allowance_set': act('charter', 'ended', 'Allowance set', 'An allowance for all of the estate’s payments together was set by AEREDIUM. No such allowance exists any more.', THE_ESTATE),
  'workspace.per_transaction_limit_set': act('charter', 'ended', 'Limit for one transaction set', 'The estate’s limit for one transaction was set by AEREDIUM.', THE_ESTATE),
  'workspace.limit_removed': act('charter', 'ended', 'Limit removed', 'The estate’s limit for one transaction was removed by AEREDIUM, and the estate was moved to production mode.', THE_ESTATE),
  'workspace.billing_stated': act('billing', 'ended', 'Billing stated', 'AEREDIUM stated when billing begins for the estate.', THE_ESTATE),
  'workspace.source_account_set': act('wallets', 'ended', 'Funding account set', 'The estate’s funding account was set.', THE_ESTATE),
  'workspace.credential_sealed': MACHINERY,
  'workspace.credential_renewed': MACHINERY,
  'plan.raised': act('billing', 'ended', 'Plan raised', 'The estate’s plan was raised to hold one more person or agent.', THE_ESTATE),
  'gas.bought': act('billing', 'ended', 'Gas bought', 'Gas was bought by card.', THE_ESTATE),

  // ── wallets ──────────────────────────────────────────────────────────────
  'wallet.born': act('wallets', 'ended', 'Wallet created', 'A wallet was created.', A_WALLET),
  'wallet.registered': act('wallets', 'ended', 'Wallet registered', 'A wallet created earlier was entered in the estate’s register.', A_WALLET),
  'wallet.birth_refused': act('wallets', 'refused', 'Wallet not created', 'A wallet was not created: the signing platform’s answer was refused.', A_WALLET, 'wallet'),
  'wallet.birth_incomplete': act('wallets', 'refused', 'Wallet creation stopped', 'The creation of a wallet stopped before it finished.', A_WALLET, 'wallet'),
  'wallet.client_seated': act('wallets', 'ended', 'Client seated', 'A client took their seat on a wallet.', A_WALLET, 'wallet'),
  'wallet.client_withdrawn': act('wallets', 'ended', 'Client withdrawn', 'A client’s seat on a wallet was withdrawn.', A_WALLET, 'wallet'),
  'wallet.client_seat_refused': act('wallets', 'refused', 'Client not seated', 'A client’s invitation was used and the seat was refused.', A_WALLET, 'wallet'),
  'wallet.account_derived': act('wallets', 'ended', 'Smart account set up', 'The funding wallet’s smart account was set up.', A_WALLET),
  'wallet.charter_facts_recorded': act('wallets', 'ended', 'Principal recorded', 'A wallet’s principal or successor was recorded.', A_WALLET, 'wallet'),
  'wallet_principal_replaced': act('wallets', 'ended', 'Principal replaced', 'A wallet’s principal was replaced.', A_WALLET, 'wallet'),
  // THE REGISTER OF EXTERNAL WALLETS (Spec AER360-EXT-1). The subject is the
  // register's own row and is named by no register the page reads a name
  // from, so the three facts of it are shown as fields: the network by its
  // name, the address in full, and the name the person gave it.
  // (Spec AER360-EXT-3) The sentence of the adding said "Nobody has proven to
  // AER 360 who controls it." of every external wallet, for good. Since the
  // proof by a signed message a wallet can be proven after it was added, so
  // the sentence says what was so WHEN IT WAS ADDED, which stays true of
  // every one: a wallet is always added unproven, and a proof is an act of
  // its own, below, shown with it.
  'external_wallet.added': act('wallets', 'ended', 'External wallet added', 'An external wallet was added: a wallet the estate does not hold the key of, which AER 360 reads and can never pay from. When it was added, nobody had proven to AER 360 who controls it.', AN_EXTERNAL_WALLET, 'none', EXTERNAL_WALLET_FIELDS),
  'external_wallet.removed': act('wallets', 'ended', 'External wallet removed', 'An external wallet was removed. It is read no more, and what was read of it is kept.', AN_EXTERNAL_WALLET, 'none', EXTERNAL_WALLET_FIELDS),
  // THE PROOF BY A SIGNED MESSAGE (Spec AER360-EXT-3, group 1). A proof is a
  // fact of its date: it says the holder of the key signed then.
  'external_wallet.proof_asked': act('wallets', 'step', 'Message to sign asked for', 'A message to sign was asked for, to prove who controls an external wallet. Asking proves nothing: the message waits until the wallet’s own key has signed it.', AN_EXTERNAL_WALLET, 'none', EXTERNAL_WALLET_FIELDS),
  // PUT FORWARD AS A PAYEE (Spec AER360-EXT-3, group 2). The proposal itself is
  // the payees' own act and stands in their group; this says where it came from.
  'external_wallet.put_forward_as_payee': act('wallets', 'step', 'External wallet put forward as a payee', 'An external wallet’s address was put forward as a payee’s address. That made an ordinary proposal in the payees’ register and approved nothing: the address is approved under the charter as any address is.', AN_EXTERNAL_WALLET, 'none', [...EXTERNAL_WALLET_FIELDS, ['payeeName', 'Proposed under the payee'], ['control', 'Who controls it, as it stood then']]),
  'external_wallet.control_proven': act('wallets', 'ended', 'Control of an external wallet proven', 'Control of an external wallet was proven by a signed message: the holder of its key signed the message AER 360 gave. The proof says the key was held on that date, and nothing about any later day.', AN_EXTERNAL_WALLET, 'none', [...EXTERNAL_WALLET_FIELDS, ['provenOn', 'Proven on']]),
  // A WALLET IS RENAMED OR LABELLED (Spec AER360-ACTS-1, group 1). The
  // subject is the change's own row, so one change is one request; the
  // wallet is named in the fields, by its number and by the name it showed
  // when the row was written.
  'wallet.rename_asked': act('wallets', 'asked', 'New name asked for a wallet', 'A person asked for a wallet to be renamed. Nothing changes until the number of people the charter set have agreed.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was asked'],
    ['walletNumber', 'Wallet number'],
    ['nameBefore', 'Name shown'],
    ['nameAfter', 'Name asked'],
    ['approvalsRequired', 'People who must agree'],
  ]),
  'wallet.labels_asked': act('wallets', 'asked', 'Change of labels asked for a wallet', 'A person asked for a wallet’s labels to be changed. Nothing changes until the number of people the charter set have agreed. No rule reads a label.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was asked'],
    ['walletNumber', 'Wallet number'],
    ['walletName', 'Wallet'],
    ['labelsBefore', 'Labels carried'],
    ['labelsAfter', 'Labels asked'],
    ['approvalsRequired', 'People who must agree'],
  ]),
  'wallet.change_agreed': act('wallets', 'signed', 'Change to a wallet agreed to', 'A person agreed, by their own passkey, to a change that was asked for a wallet.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was asked'],
    ['walletNumber', 'Wallet number'],
    ['collected', 'People who have agreed'],
    ['required', 'People who must agree'],
  ]),
  'wallet.renamed': act('wallets', 'ended', 'Wallet renamed', 'The number of people the charter set agreed, and a wallet was renamed. Its number is unchanged, and every record that wrote the earlier name keeps it.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was done'],
    ['walletNumber', 'Wallet number'],
    ['nameBefore', 'Name before'],
    ['nameAfter', 'Name now'],
    ['agreedByCount', 'People who agreed'],
  ]),
  'wallet.labels_changed': act('wallets', 'ended', 'Wallet’s labels changed', 'The number of people the charter set agreed, and a wallet’s labels were changed. No rule reads a label.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was done'],
    ['walletNumber', 'Wallet number'],
    ['walletName', 'Wallet'],
    ['labelsBefore', 'Labels before'],
    ['labelsAfter', 'Labels now'],
    ['agreedByCount', 'People who agreed'],
  ]),
  'wallet.change_withdrawn': act('wallets', 'ended', 'Change to a wallet withdrawn', 'A change that was waiting on agreement for a wallet was withdrawn. Nothing was changed.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was asked'],
    ['walletNumber', 'Wallet number'],
  ]),
  // A WALLET IS ARCHIVED, OR BROUGHT BACK (Spec AER360-ACTS-1, group 2).
  'wallet.archive_asked': act('wallets', 'asked', 'Archiving asked for a wallet', 'A person asked for a wallet to be archived: kept in the record and no longer used. Nothing changes until the number of people the charter set have agreed.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was asked'],
    ['walletNumber', 'Wallet number'],
    ['walletName', 'Wallet'],
    ['leaves', 'What it leaves'],
    ['approvalsRequired', 'People who must agree'],
  ]),
  'wallet.return_asked': act('wallets', 'asked', 'Return asked for an archived wallet', 'A person asked for an archived wallet to be brought back. Nothing changes until the number of people the charter set have agreed.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was asked'],
    ['walletNumber', 'Wallet number'],
    ['walletName', 'Wallet'],
    ['approvalsRequired', 'People who must agree'],
  ]),
  'wallet.archived': act('wallets', 'ended', 'Wallet archived', 'The number of people the charter set agreed, and a wallet was archived: kept in the record and no longer used. Money can still arrive at it and it is still counted.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was done'],
    ['walletNumber', 'Wallet number'],
    ['walletName', 'Wallet'],
    ['leaves', 'What it leaves'],
    ['agreedByCount', 'People who agreed'],
  ]),
  'wallet.returned': act('wallets', 'ended', 'Wallet brought back', 'The number of people the charter set agreed, and an archived wallet was brought back. It pays as before.', A_WALLET_CHANGE, 'none', [
    ['said', 'What was done'],
    ['walletNumber', 'Wallet number'],
    ['walletName', 'Wallet'],
    ['agreedByCount', 'People who agreed'],
  ]),

  // ── people and devices ───────────────────────────────────────────────────
  'session.created': MACHINERY,
  'session.destroyed': MACHINERY,
  'roles.evaluated': MACHINERY,
  'passkey.registered': act('people', 'ended', 'Device added', 'A person added a device: a passkey was registered.', 'a device'),
  // A PASSKEY ENROLLED WITH THE ACCOUNT'S OWN KEY AFTER THE ESTATE'S BIRTH (Spec
  // AER360-SEAT-2, finding 2). The estate's own working, read by its register
  // of who a sign-in is: the enrolment itself is the row above, which is what
  // a person is shown of it. Not an act of its own on the page.
  'passkey.enrolled_by_account_key_after_birth': MACHINERY,
  // A PASSKEY IS REMOVED (Spec AER360-ACTS-1, group 3). The subject is the
  // change's own row, so one removal is one request; the person and the
  // passkey are named in the fields.
  'passkey.removal_asked': act('people', 'asked', 'Removal of a device asked', 'A person asked for a passkey of a person to be removed. Nothing changes until the number of people the charter set have agreed.', A_DEVICE_REMOVAL, 'none', [
    ['said', 'What was asked'],
    ['person', 'Person'],
    ['label', 'Passkey'],
    ['leaves', 'What it leaves'],
    ['approvalsRequired', 'People who must agree'],
  ]),
  'passkey.removal_agreed': act('people', 'signed', 'Removal of a device agreed to', 'A person agreed, by their own passkey, to the removal of a passkey.', A_DEVICE_REMOVAL, 'none', [
    ['said', 'What was asked'],
    ['person', 'Person'],
    ['collected', 'People who have agreed'],
    ['required', 'People who must agree'],
  ]),
  'passkey.removed': act('people', 'ended', 'Device removed', 'The number of people the charter set agreed, and a passkey was removed. It signs nothing from that moment, and every session of the person was ended. Nobody was removed from the estate and no seat was taken away.', A_DEVICE_REMOVAL, 'none', [
    ['said', 'What was done'],
    ['person', 'Person'],
    ['label', 'Passkey'],
    ['sessionsEnded', 'Sessions ended'],
    ['agreedByCount', 'People who agreed'],
  ]),
  'passkey.removal_withdrawn': act('people', 'ended', 'Removal of a device withdrawn', 'A removal of a passkey that was waiting on agreement was withdrawn. Nothing was changed.', A_DEVICE_REMOVAL, 'none', [
    ['said', 'What was asked'],
    ['person', 'Person'],
  ]),
  'person.credential_replaced': act('people', 'ended', 'Earlier sign-in retired', 'A person invited again took a new sign-in, and the earlier one was retired.', 'a person'),
  'invite.minted': act('people', 'asked', 'Person invited', 'A person was invited.', AN_INVITATION),
  'invite.resent': act('people', 'step', 'Invitation sent again', 'An invitation was sent again.', AN_INVITATION),
  'invite.revoked': act('people', 'ended', 'Invitation withdrawn', 'An invitation was withdrawn.', AN_INVITATION),
  'invite.email_recorded': act('people', 'step', 'Email recorded', 'A founder’s email address was recorded on their invitation by AEREDIUM.', AN_INVITATION),
  'approver_seat.granted': act('people', 'ended', 'Approver seat granted', 'A person was given an approver’s seat.', 'an approver’s seat', 'none', [['via', 'How']]),
  'approver_seat.revoked': act('people', 'ended', 'Approver seat withdrawn', 'A person’s approver’s seat was withdrawn.', 'an approver’s seat'),
  'approver_seat.grant_refused': act('people', 'refused', 'Approver seat not given', 'An approver’s seat could not be given.', 'an approver’s seat'),
  'roster.change_proposed': act('people', 'asked', 'Change of approvers proposed', 'A change of who the approvers are was proposed, and waits for signatures.', 'the approvers', 'none', [
    ['rosterName', 'Roster'],
    ['seatEmail', 'Seat'],
    ['requiredSignatures', 'Signatures needed'],
  ]),
  'roster.seat_rebound': act('people', 'ended', 'Approver’s seat moved', 'An approver’s seat was moved to the person’s current sign-in.', 'the approvers', 'none', [
    ['rosterName', 'Roster'],
    ['seatEmail', 'Seat'],
    ['requiredSignatures', 'Signatures needed'],
  ]),
  'department.created': act('people', 'ended', 'Department created', 'A department was created.', 'a department'),
  'department.renamed': act('people', 'ended', 'Department renamed', 'A department was renamed.', 'a department'),
  'department.moves_funds_set': act('people', 'ended', 'Department’s moving of funds set', 'Whether a department has to do with the moving of funds was set.', 'a department'),
  'department.person_moved': act('people', 'ended', 'Person moved', 'A person was placed in a department.', 'a person'),
  'internal_affairs_red_flag': act('people', 'refused', 'Internal affairs asked about', 'Someone outside Level 1 asked about the organisation’s internal affairs and was refused.', THE_ESTATE),
  'visibility.sight_refused': MACHINERY,
  'visibility.grant_recorded': act('charter', 'ended', 'Sight between levels recorded', 'What each level may see was recorded from the charter.', THE_CHARTER, 'none', [['grants', 'What was granted']]),
  'visibility.standing_recorded': act('people', 'ended', 'Person’s place recorded', 'Where a person stands in the estate was recorded.', 'a person’s place', 'none', [
    ['level', 'Level'],
    ['kind', 'How'],
  ]),
  'visibility.standing_widening_opened': act('people', 'asked', 'Wider sight asked for', 'A wider sight was asked for a person, and waits for signatures.', 'a person’s place'),
  'visibility.standing_widening_signed': act('people', 'signed', 'Wider sight signed', 'A person signed a wider sight for somebody.', 'a person’s place'),
  'subestate.designation_opened': act('people', 'asked', 'Sub-estate proposed', 'The naming of a sub-estate was proposed.', 'a sub-estate'),
  'subestate.designation_signed': act('people', 'signed', 'Sub-estate signed', 'A person signed the naming of a sub-estate.', 'a sub-estate'),
  'subestate.designated': act('people', 'ended', 'Sub-estate named', 'A sub-estate was named.', 'a sub-estate'),
  'subestate.parent_consent_recorded': act('people', 'ended', 'Parent’s consent recorded', 'The parent’s consent for a sub-estate to be moved to production mode was recorded.', 'a sub-estate'),
  'subsidiary.designated': act('people', 'ended', 'Subsidiary named', 'A subsidiary was named as a separate company.', 'a subsidiary'),

  // ── payees and addresses ─────────────────────────────────────────────────
  'payee.created': act('payees', 'ended', 'Payee added', 'A payee was added.', 'a payee', 'payee'),
  'payee.updated': act('payees', 'ended', 'Payee changed', 'A payee was changed.', 'a payee', 'payee'),
  'payee.address.proposed': act('payees', 'asked', 'Address proposed', 'A payee’s address was proposed.', AN_ADDRESS, 'payee_address', [
    ['chain', 'Network'],
    ['address', 'Address'],
  ]),
  'payee.address.promotion_requested': act('payees', 'asked', 'Approval asked for an address', 'A payee’s address was sent for approval.', AN_ADDRESS, 'payee_address', [
    ['chain', 'Network'],
    ['address', 'Address'],
  ]),
  'payee.address.promotion_pending_quorum': act('payees', 'signed', 'Address signed', 'A person signed for a payee’s address, and more signatures are needed.', AN_ADDRESS, 'payee_address', [
    ['chain', 'Network'],
    ['address', 'Address'],
  ]),
  'payee.address.membership_repaired': MACHINERY,
  'payee.address.promoted': act('payees', 'ended', 'Address promoted', 'A payee’s address was promoted to the approved list.', AN_ADDRESS, 'payee_address', [
    ['chain', 'Network'],
    ['address', 'Address'],
  ]),
  'payee.address.rejected': act('payees', 'refused', 'Address rejected', 'A payee’s address was rejected.', AN_ADDRESS, 'payee_address', [
    ['chain', 'Network'],
    ['address', 'Address'],
  ]),
  // THE REMOVAL OF AN APPROVED ADDRESS (Spec AER360-PAYEE-1): ONE kind for the
  // one act, whatever became of it. Its row begins with the outcome, `said`:
  // that the address was removed, or that it was not and why, in the refusing
  // party's words. So the label and the sentence say what a person asked, and
  // the first field says what became of it.
  'payee.address.removal': act('payees', 'ended', 'Removal of an address asked', 'A person asked for a payee’s address to be removed from the approved list. What became of it is said first, beside it.', AN_ADDRESS, 'payee_address', [
    ['said', 'What became of it'],
    ['payee', 'Payee'],
    ['chain', 'Network'],
    ['address', 'Address'],
  ]),
  // THE ESTATE'S NOTE THAT IT IS ABOUT TO ASK THE PLATFORM (security reading
  // of pull request 178, finding 4): written before the platform is asked, so
  // that a removal the platform carried out always leaves who asked for it.
  // The estate's own working; what became of the press is the kind above, and
  // that is what the page shows.
  'payee.address.removal_asked': MACHINERY,
  // A REMOVAL THAT WAITS ON AGREEMENT (Spec AER360-COUNT-1): asked, agreed to
  // by each person under their own name, withdrawn, or ended by itself. What
  // becomes of it when the count is met is the removal's own kind, above. The
  // first says what carrying it out would mean for the approved runs.
  'payee.address.removal_waiting': act('payees', 'asked', 'Removal of an address waiting on agreement', 'A person asked for a payee’s address to be removed from the approved list. The address stays approved and can still be paid until the number of people the charter set for changing the approved lists have agreed.', AN_ADDRESS, 'payee_address', [
    ['said', 'How it stands'],
    ['approvalsRequired', 'People who must agree'],
    ['payee', 'Payee'],
    ['chain', 'Network'],
    ['address', 'Address'],
    ['approvedRunsSaid', 'Approved runs'],
  ]),
  'payee.address.removal_agreed': act('payees', 'signed', 'Removal of an address agreed to', 'A person agreed, by their own passkey, to the removal of a payee’s address from the approved list.', AN_ADDRESS, 'payee_address', [
    ['collected', 'People who have agreed'],
    ['required', 'People who must agree'],
    ['payee', 'Payee'],
    ['chain', 'Network'],
    ['address', 'Address'],
  ]),
  'payee.address.removal_withdrawn': act('payees', 'ended', 'Removal of an address withdrawn', 'A removal that was waiting on agreement was withdrawn. The address stands on the approved list as before.', AN_ADDRESS, 'payee_address', [
    ['payee', 'Payee'],
    ['chain', 'Network'],
    ['address', 'Address'],
  ]),
  'payee.address.removal_overtaken': act('payees', 'ended', 'Removal of an address overtaken', 'A removal that was waiting on agreement ended by itself, because the address stopped standing approved by another road.', AN_ADDRESS, 'payee_address', [
    ['said', 'What became of it'],
    ['payee', 'Payee'],
    ['chain', 'Network'],
    ['address', 'Address'],
  ]),
  // GROUPS OF ADDRESSES AND GROUPS OF WALLETS (Spec AER360-GROUP-1): a change
  // of a group, of what it holds or of a binding, asked, agreed to by each
  // person under their own name, carried out, withdrawn, or ended because it
  // could no longer be carried out. The row's first field says the change in
  // one sentence; the acts of one change share its subject.
  'group.change_waiting': act('charter', 'asked', 'Change of a group asked', 'A person asked for a change of the estate’s groups of addresses or of wallets. Nothing takes effect until the number of people the charter set for that change have agreed.', A_GROUP_CHANGE, 'none', [
    ['what', 'The change'],
    ['said', 'How it stands'],
    ['approvalsRequired', 'People who must agree'],
    ['runsSaid', 'Approved runs'],
  ]),
  'group.change_agreed': act('charter', 'signed', 'Change of a group agreed to', 'A person agreed, by their own passkey, to a change of the estate’s groups.', A_GROUP_CHANGE, 'none', [
    ['what', 'The change'],
    ['collected', 'People who have agreed'],
    ['required', 'People who must agree'],
  ]),
  'group.change_carried_out': act('charter', 'ended', 'Change of a group carried out', 'A change of the estate’s groups took effect, on the agreement of the number of people the charter set for it.', A_GROUP_CHANGE, 'none', [
    ['what', 'The change'],
    ['said', 'How it was agreed'],
    ['runsSaid', 'Approved runs'],
  ]),
  'group.change_withdrawn': act('charter', 'ended', 'Change of a group withdrawn', 'A change of the estate’s groups that was waiting on agreement was withdrawn. Nothing was changed.', A_GROUP_CHANGE, 'none', [
    ['what', 'The change'],
  ]),
  'group.change_overtaken': act('charter', 'ended', 'Change of a group not carried out', 'A change of the estate’s groups met its count and could no longer be carried out as the estate’s record stood. Nothing was changed.', A_GROUP_CHANGE, 'none', [
    ['what', 'The change'],
    ['said', 'Why'],
  ]),
  // THE INVENTORY WALLET (Spec AER360-INV-1): a change to an inventory
  // wallet's name, to the mark of a liquidity provider, to a sweep rule or to
  // the books. Asked, agreed to by each person under their own name,
  // withdrawn, or carried out. `change` says which change, in words.
  'inventory.change_asked': act('wallets', 'asked', 'Change to the inventory waiting on agreement', 'A person asked for a change to the inventory. Nothing takes effect until the number of people the charter asks for that change have agreed.', THE_INVENTORY, 'none', INVENTORY_CHANGE_FIELDS),
  'inventory.change_agreed': act('wallets', 'signed', 'Change to the inventory agreed to', 'A person agreed, by their own passkey, to a change to the inventory.', THE_INVENTORY, 'none', INVENTORY_CHANGE_FIELDS),
  'inventory.change_withdrawn': act('wallets', 'ended', 'Change to the inventory withdrawn', 'A change to the inventory that was waiting on agreement was withdrawn. Nothing was changed.', THE_INVENTORY, 'none', INVENTORY_CHANGE_FIELDS),
  'inventory.change_carried_out': act('wallets', 'ended', 'Change to the inventory carried out', 'A change to the inventory was carried out, on the agreement of the number of people the charter asks for it.', THE_INVENTORY, 'none', INVENTORY_CHANGE_FIELDS),
  'counterparty_in.labelled': act('payees', 'ended', 'Sender named', 'A sender of funds was given a name.', 'a sender'),
  // A PERSON'S MARK ON A TRANSFER SEEN ARRIVING (Spec AER360-SPAM-1): which
  // of the two lists it was moved from and to. No balance and no figure is
  // changed by either, and each sentence says so.
  'incoming_transfer.marked_spam': act('payees', 'ended', 'Incoming transfer marked spam', 'A person moved an incoming transfer to the Spam list. No balance and no figure was changed.', AN_INCOMING_TRANSFER, 'none', [
    ['network', 'Network'],
    ['transaction', 'Transaction'],
    ['fromList', 'Moved from'],
    ['toList', 'Moved to'],
  ]),
  'incoming_transfer.marked_not_spam': act('payees', 'ended', 'Incoming transfer marked not spam', 'A person moved an incoming transfer out of the Spam list. No balance and no figure was changed.', AN_INCOMING_TRANSFER, 'none', [
    ['network', 'Network'],
    ['transaction', 'Transaction'],
    ['fromList', 'Moved from'],
    ['toList', 'Moved to'],
  ]),
  'deposit.recorded': MACHINERY,
  'deposit.matched': MACHINERY,

  // ── prices and the books: the machinery's own ────────────────────────────
  'rates.polled': MACHINERY,
  'valuation.captured': MACHINERY,
  'balance.snapshotted': MACHINERY,
  'payment.value_locked': MACHINERY,

  // ── payments ─────────────────────────────────────────────────────────────
  'csv.imported': act('payments', 'step', 'File imported', 'A file of payments was imported.', 'an import'),
  'set.created': act('payments', 'step', 'Run entered', 'A payment run was entered.', A_RUN, 'run'),
  'set.updated': act('payments', 'step', 'Run changed', 'A payment run was changed.', A_RUN, 'run'),
  'set.submitted': act('payments', 'asked', 'Run submitted', 'A payment run was submitted for approval.', A_RUN, 'run', [['approvalsRequired', 'Approvals needed']]),
  'set.approval_recorded': act('payments', 'signed', 'Run signed', 'A person approved a payment run.', A_RUN, 'run'),
  'set.approval_refused': act('payments', 'refused', 'Approval refused', 'A person’s approval of a payment run was refused by the charter.', A_RUN, 'run', [['because', 'Why']]),
  'set.approved': act('payments', 'ended', 'Run approved', 'A payment run was approved.', A_RUN, 'run', [
    ['approvals', 'Approvals given'],
    ['required', 'Approvals needed'],
    ['byPolicy', 'By the rules'],
  ]),
  'set.returned': act('payments', 'step', 'Run sent back', 'A payment run was sent back to the person who entered it, to be changed.', A_RUN, 'run', [
    ['reason', 'What should be changed'],
    ['approvalsLapsed', 'Approvals that lapsed'],
  ]),
  'set.cancelled': act('payments', 'ended', 'Run cancelled', 'A payment run was cancelled.', A_RUN, 'run'),
  'set.execution_started': MACHINERY,
  'set.execution_refused': act('payments', 'refused', 'Run not sent', 'A payment run was approved and could not be sent.', A_RUN, 'run'),
  // A PERSON'S OWN LIMIT REFUSED A RUN (Spec AER360-PLAIN-2, item 6): at its
  // creation, where nothing was written, or before anything of it was signed.
  'set.person_limit_refused': act('payments', 'refused', 'Payment above a person’s limit', 'A payment was refused because it is above a limit the charter set for the person who entered it.', A_RUN, 'run', [
    ['person', 'Whose limit'],
    ['limit', 'Limit for'],
    ['personLimit', 'The limit'],
    ['amount', 'The payment'],
    ['at', 'Refused at'],
  ]),
  // A SIGN-IN THE ESTATE COULD NOT TIE TO ONE PERSON (Spec AER360-PLAIN-4): a
  // run refused, at its creation or before anything of it was signed, because
  // its account's charter sets limits for named people and nobody could be
  // named as the one who entered it.
  'set.person_unnamed_refused': act('payments', 'refused', 'Payment under a sign-in of no one person', 'A payment was refused because its account’s charter sets limits for named people and the sign-in that entered it could not be tied to one person.', A_RUN, 'run', [
    ['cause', 'Why'],
    ['account', 'The account'],
    ['at', 'Refused at'],
  ]),
  // (Spec AER360-SAID-1, group 3) IT SAID "Run settled", "A payment run
  // settled.", of every run that ended, one in which no payment landed among
  // them. A run that ended is said as ended; how many of its payments landed
  // and how many did not are the three lines beneath.
  'set.settled': act('payments', 'ended', 'Run ended', 'A payment run ended.', A_RUN, 'run', [
    ['confirmed', 'Payments made'],
    ['failed', 'Payments failed'],
    ['rejected', 'Payments rejected'],
  ]),
  'instruction.queued': MACHINERY,
  'instruction.building': MACHINERY,
  'instruction.signing': MACHINERY,
  'instruction.held': act('payments', 'asked', 'Payment held', 'A payment was held for a second look.', A_PAYMENT, 'payment', [['reason', 'Why']]),
  'instruction.hold_approved': act('payments', 'ended', 'Held payment released', 'A held payment was released.', A_PAYMENT, 'payment'),
  'instruction.hold_rejected': act('payments', 'refused', 'Held payment rejected', 'A held payment was rejected.', A_PAYMENT, 'payment', [['reason', 'Why']]),
  'instruction.broadcasting': MACHINERY,
  'instruction.confirmed': MACHINERY,
  'instruction.failed': MACHINERY,
  'instruction.rejected': MACHINERY,
  'security_contact.notified': act('payments', 'step', 'Security contact told', 'The estate’s security contact was told of a payment refused, paused or halted.', 'the security contact'),
  'security_contact.notice_failed': act('payments', 'refused', 'Security contact not told', 'The estate’s security contact could not be told.', 'the security contact'),
  'security_contact.no_mail_lane': MACHINERY,
  'mail.approval_waiting': MACHINERY,
  'mail.run_sent_back': MACHINERY,

  // ── billing ──────────────────────────────────────────────────────────────
  'fee.accrued': MACHINERY,
  'settlement.prepared': act('billing', 'step', 'Fee settlement prepared', 'The settlement of a period’s platform fee was prepared.', 'a fee settlement'),
  'settlement.recorded': act('billing', 'ended', 'Fee settled', 'A period’s platform fee was settled.', 'a fee settlement'),
  'settlement.arrears': act('billing', 'refused', 'Fee in arrears', 'A period’s platform fee was not settled when it was due.', 'a fee settlement'),
  'billing.activated': act('billing', 'ended', 'Billing began', 'Billing began for the estate.', THE_ESTATE),
  'billing.activation_superseded': act('billing', 'ended', 'Billing record corrected', 'The record of when billing began was corrected by a newer one.', THE_ESTATE),

  // ── going live: AEREDIUM's steps, and the identity checks ────────────────
  'transit.interviewed': act('charter', 'step', 'Move to production mode: interview held', 'AEREDIUM held the interview for the move to production mode with the estate.', THE_ESTATE),
  'transit.agreed': act('charter', 'step', 'Move to production mode: agreement recorded', 'The estate’s agreement to be moved to production mode was recorded.', THE_ESTATE),
  'transit.billing_activated': act('billing', 'step', 'Move to production mode: billing started', 'Billing was started as the estate was moved to production mode.', THE_ESTATE),
  'transit.widened': act('charter', 'ended', 'Move to production mode: networks added', 'The estate’s rules were issued again with the networks of production mode added.', THE_ESTATE),
  'kyc.started': act('people', 'asked', 'Identity check started', 'An identity check was started.', 'an identity check'),
  'kyc.pending': act('people', 'step', 'Identity check waiting', 'An identity check is waiting for its result.', 'an identity check'),
  'kyc.verified': act('people', 'ended', 'Identity verified', 'An identity check was passed.', 'an identity check'),
  'kyc.rejected': act('people', 'refused', 'Identity not verified', 'An identity check was not passed.', 'an identity check'),
  'kyc.evidence_replayed': MACHINERY,
  'kyc.transit_refused': act('charter', 'refused', 'Move to production mode refused', 'A step of the move to production mode was refused because identity is not verified.', THE_ESTATE),

  // ── reads that left the estate, and the night's own record ───────────────
  'export.generated': MACHINERY,
  'export.issued': act('billing', 'ended', 'Export issued', 'A numbered export was issued for an accountant.', 'an export'),
  'consolidation.refreshed': MACHINERY,
  'close.completed': MACHINERY,
  'close.support_told': MACHINERY,

  // ── the charter and its rules ────────────────────────────────────────────
  'onboarding.interview_started': act('charter', 'step', 'Interview started', 'An interview was started.', 'an interview'),
  'onboarding.draft_deleted': act('charter', 'ended', 'Draft deleted', 'A draft interview was deleted.', 'an interview'),
  'onboarding.interview_abandoned': act('charter', 'ended', 'Draft removed', 'A draft interview was removed by AEREDIUM.', 'an interview'),
  'onboarding.interview_confirmed': act('charter', 'asked', 'Answers confirmed', 'An interview’s answers were confirmed with a passkey.', 'an interview'),
  'onboarding.interview_written': act('charter', 'ended', 'Charter written', 'An interview’s answers were written as the estate’s rules.', 'an interview'),
  'onboarding.interview_reopened': act('charter', 'step', 'Interview reopened', 'An interview was reopened to change an answer.', 'an interview'),
  'onboarding.interview_write_failed': act('charter', 'refused', 'Write stopped', 'The writing of an interview’s answers stopped before it finished.', 'an interview'),
  'onboarding.write_awaiting_approvals': act('charter', 'asked', 'Write waits for signatures', 'The writing of an interview’s answers waits for signatures.', 'an interview'),
  'onboarding.ceremony_signed': act('charter', 'signed', 'Write signed', 'A person signed the writing of an interview’s answers.', 'an interview'),
  'onboarding.change_opened': act('charter', 'asked', 'Charter change proposed', 'A change to the charter was confirmed, and waits for approval.', A_CHANGE, 'charter_change', [
    ['approvalsRequired', 'People who must agree'],
    ['asked', 'Asked to approve'],
  ]),
  'onboarding.change_approved': act('charter', 'signed', 'Charter change approved', 'A person approved a change to the charter.', A_CHANGE, 'charter_change', [
    ['approver', 'Approved by'],
    ['needed', 'Approvals still needed'],
  ]),
  'onboarding.change_written': act('charter', 'ended', 'Charter change applied', 'A change to the charter was applied.', A_CHANGE, 'charter_change'),
  'onboarding.change_withdrawn': act('charter', 'ended', 'Charter change withdrawn', 'A change to the charter was withdrawn.', A_CHANGE, 'charter_change', [['effect', 'What it means']]),
  'charter.ceilings_written': act('charter', 'ended', 'Ceilings written', 'The charter’s ceilings for one payment and for one day were written by AEREDIUM.', THE_CHARTER),
  'policy.vocabulary_repaired': act('charter', 'ended', 'Rule repaired', 'A rule was repaired by AEREDIUM’s sweep.', 'a rule'),
  'policy.vocabulary_repair_proposed': act('charter', 'asked', 'Rule repair proposed', 'The repair of a rule was proposed by AEREDIUM’s sweep.', 'a rule'),
  'policy.vocabulary_repair_refused': act('charter', 'refused', 'Rule repair refused', 'The repair of a rule was refused.', 'a rule'),

  // ── the acceptance rehearsal: AEREDIUM's own run ─────────────────────────
  'rehearsal.started': MACHINERY,
  'rehearsal.faucet_drawn': MACHINERY,
  'rehearsal.probe_submitted': MACHINERY,
  'rehearsal.completed': MACHINERY,
  'rehearsal.refused': MACHINERY,
  'rehearsal.faucet_landed': MACHINERY,
  'rehearsal.probe_answered': MACHINERY,

  // ── agents ───────────────────────────────────────────────────────────────
  // (Spec AER360-LIST-1) With the limits it asks for, in the words the Agents page says them in; a row from before it carries none and says none.
  'agents.child_change_drafted': act('agents', 'asked', 'Agent change prepared', 'An agent was added or changed, and waits for signatures.', AN_AGENT, 'agent', [['limits', 'Its limits']]),
  'agents.child_change_signed': act('agents', 'signed', 'Agent change signed', 'A person signed an agent’s change.', AN_AGENT, 'agent'),
  'agents.child_change_applied': act('agents', 'ended', 'Agent change applied', 'An agent’s change was applied.', AN_AGENT, 'agent'),
  'agents.credential_minted': act('agents', 'step', 'Agent given its sign-in', 'An agent was given its own sign-in.', AN_AGENT, 'agent'),
  'agents.credential_revoked': act('agents', 'ended', 'Agent’s sign-in ended', 'An agent’s sign-in was ended.', AN_AGENT, 'agent'),
  'agents.child_halted': act('agents', 'ended', 'Agent halted', 'An agent was halted.', AN_AGENT, 'agent'),
  'agents.child_archived': act('agents', 'ended', 'Agent removed', 'An agent was removed and is archived.', AN_AGENT, 'agent', [['versions', 'Versions removed'], ['walletAddresses', 'Its wallets, which stay with the company']]),
  'aerpolice.admitted': MACHINERY,
  'agents.level_born': act('agents', 'step', 'Agent Level opened', 'The estate’s Agent Level was opened with its first agent.', THE_ESTATE),
  'agents.pairing_abandoned': act('agents', 'refused', 'Agent not added', 'An agent could not be added, and nothing was created.', AN_AGENT, 'agent'),
  'agents.pairing_held': act('agents', 'asked', 'Agent waits for signatures', 'An agent was prepared and waits for the signatures the charter asks for.', AN_AGENT, 'agent'),
  // (Brief AER360-OFFER-1) Nothing was drafted, so the row names no agent of the register: the name asked for and the
  // role are read from its own detail.
  'agents.role_refused': act('agents', 'refused', 'Agent’s role refused', 'An agent was not added: the agents’ Wallet does not execute the role that was asked for. Nothing was created.', AN_AGENT, 'none', [
    ['agentName', 'Name asked for'],
    ['role', 'Role'],
    ['because', 'Why'],
  ]),
  'claude.client_registered': MACHINERY,
  'claude.token_issued': act('agents', 'ended', 'Claude connected', 'A person connected Claude to the estate.', 'a Claude connection'),
  'claude.token_refreshed': MACHINERY,
  'claude.token_revoked': act('agents', 'ended', 'Claude connection ended', 'A Claude connection was ended.', 'a Claude connection'),
  'claude.relay_refused': MACHINERY,
  'claude.concierge_read': MACHINERY,
  'claude.concierge_refused': MACHINERY,
  'claude.guide_step': MACHINERY,
  'claude.guide_stopped': MACHINERY,

  // ── the platform's own ───────────────────────────────────────────────────
  'platform.aerx_rate_set': MACHINERY,

  // ── recovery ─────────────────────────────────────────────────────────────
  'recovery.opening_begun': act('recovery', 'asked', 'Recovery set-up begun', 'Setting up the recovery right was begun.', THE_RECOVERY),
  'recovery.authority_born': act('recovery', 'step', 'Recovery authority created', 'The recovery authority was created.', THE_RECOVERY),
  'recovery.account_born': act('recovery', 'step', 'Recovery account created', 'The recovery account was created.', THE_RECOVERY),
  'recovery.signer_funded': act('recovery', 'step', 'Recovery signer funded', 'A recovery signer was given what it needs to sign.', THE_RECOVERY),
  'recovery.opening_stopped': act('recovery', 'refused', 'Recovery set-up stopped', 'A step of setting up the recovery right stopped.', THE_RECOVERY),
  'recovery.verified': act('recovery', 'ended', 'Recovery kit confirmed', 'The recovery kit was confirmed against the chain.', THE_RECOVERY),
  'recovery.officers_recorded': act('recovery', 'ended', 'Recovery officers recorded', 'The recovery officers were recorded.', THE_RECOVERY),
  'recovery.standing_instruction_set': act('recovery', 'ended', 'Standing instruction set', 'The standing instruction for an alarm was set.', THE_RECOVERY),
  'recovery.begun': act('recovery', 'asked', 'Recovery begun', 'A recovery was begun on the chain.', THE_RECOVERY),
  'recovery.cancelled': act('recovery', 'ended', 'Recovery cancelled', 'A recovery was cancelled on the chain.', THE_RECOVERY),
  'recovery.completed': act('recovery', 'ended', 'Recovery completed', 'A recovery was completed on the chain.', THE_RECOVERY),
  'recovery.authority_change_proposed': act('recovery', 'asked', 'Change of authority proposed', 'A change of the recovery authority was proposed on the chain.', THE_RECOVERY),
  'recovery.authority_change_cancelled': act('recovery', 'ended', 'Change of authority cancelled', 'A change of the recovery authority was cancelled on the chain.', THE_RECOVERY),
  'recovery.authority_changed': act('recovery', 'ended', 'Authority changed', 'The recovery authority was changed on the chain.', THE_RECOVERY),
  'recovery.rotated': act('recovery', 'ended', 'Operating key replaced', 'The account’s operating key was replaced on the chain.', THE_RECOVERY),
  'recovery.alarm_sent': act('recovery', 'step', 'Alarm sent', 'The recovery alarm was sent to the officers.', THE_RECOVERY),
  'recovery.alarm_not_sent': act('recovery', 'refused', 'Alarm not sent', 'The recovery alarm could not be sent.', THE_RECOVERY),
  'recovery.confirmed_as_own': act('recovery', 'signed', 'Recovery confirmed as the estate’s own', 'An officer confirmed a recovery as the estate’s own.', THE_RECOVERY),
  'recovery.cancel_instructed': act('recovery', 'asked', 'Cancellation instructed', 'An officer instructed that a recovery be cancelled.', THE_RECOVERY),
  'recovery.cancel_submitted': act('recovery', 'step', 'Cancellation sent', 'The cancellation of a recovery was sent to the chain.', THE_RECOVERY),
  'recovery.cancel_refused': act('recovery', 'refused', 'Cancellation refused', 'The cancellation of a recovery was refused.', THE_RECOVERY),
  'recovery.announced': act('recovery', 'asked', 'Recovery announced', 'A recovery was announced by the estate.', THE_RECOVERY),
  'recovery.replacement_authority_born': act('recovery', 'step', 'Replacement authority created', 'A replacement recovery authority was created.', THE_RECOVERY),
  'recovery.replacement_proposed': act('recovery', 'asked', 'Replacement proposed', 'The replacement of the recovery authority was proposed.', THE_RECOVERY),
  'recovery.replacement_refused': act('recovery', 'refused', 'Replacement refused', 'The replacement of the recovery authority was refused.', THE_RECOVERY),
  'recovery.replacement_applied': act('recovery', 'ended', 'Replacement applied', 'The replacement of the recovery authority was applied.', THE_RECOVERY),
  'recovery.watcher_late': MACHINERY,
  'recovery.drill_recorded': act('recovery', 'ended', 'Drill recorded', 'The estate’s recovery drill was recorded.', THE_RECOVERY),
  'recovery.send_unconfirmed': MACHINERY,
  'recovery.send_reread': MACHINERY,

  // ── the roads to the chains: the machinery's own ─────────────────────────
  'solana.road_stopped': MACHINERY,
  'solana.road_cleared': MACHINERY,
  'bitcoin.road_stopped': MACHINERY,
  'bitcoin.road_cleared': MACHINERY,
  'bitcoin.desk_told': MACHINERY,
  'bitcoin.gate_answered': MACHINERY,
  'bitcoin.payment_broadcast': MACHINERY,
  'bitcoin.payment_read': MACHINERY,
  'tron.road_stopped': MACHINERY,
  'tron.road_cleared': MACHINERY,
  'chain.doors_disagreed': MACHINERY,
  'chain.broadcast_observed': MACHINERY,
  'chain.broadcast_unobserved': MACHINERY,

  // ── connections (Spec AER360-CONNECT-1) ──────────────────────────────────
  // Among Wallets: a connection shows what the estate holds outside its own
  // wallets. No field of any of the five is anything the client supplied but
  // the name he gave the connection.
  'connection.requested': act('wallets', 'asked', 'Connection asked for', 'A connection was asked for, was read once, and waits for approval.', A_CONNECTION, 'none', [
    ['name', 'Name'],
    ['provider', 'Where'],
    ['kindLabel', 'Kind'],
    ['approvalsRequired', 'Approvals needed'],
  ]),
  'connection.not_added': act('wallets', 'refused', 'Connection not added', 'A connection was asked for and could not be read, so it was not saved.', A_CONNECTION, 'none', [
    ['name', 'Name'],
    ['provider', 'Where'],
    ['kindLabel', 'Kind'],
    // (Spec AER360-CONNECT-2) The ending in its own sentence. As built this
    // showed `outcome`, which is the stored name of the ending.
    ['ended', 'How the read ended'],
  ]),
  'connection.approved': act('wallets', 'signed', 'Connection approved', 'A person approved a connection.', A_CONNECTION, 'none', [
    ['collected', 'Approvals given'],
    ['required', 'Approvals needed'],
  ]),
  'connection.added': act('wallets', 'ended', 'Connection added', 'A connection was added.', A_CONNECTION, 'none', [
    ['name', 'Name'],
    ['provider', 'Where'],
    ['kindLabel', 'Kind'],
  ]),
  'connection.removed': act('wallets', 'ended', 'Connection removed', 'A connection was removed, and what was supplied for it was destroyed.', A_CONNECTION, 'none', [
    ['name', 'Name'],
    ['provider', 'Where'],
    ['kindLabel', 'Kind'],
  ]),
  // A PROVIDER'S DEPOSIT ADDRESS (Spec AER360-CONNECT-3, group 1). A read is
  // a step and ends nothing; it never shows the address, which is kept
  // nowhere between two reads. A putting forward ends in a proposal on the
  // payees' own road, and shows the address the proposal carries.
  'connection.address_read': act('wallets', 'step', 'Deposit address asked for', 'A person asked a connection where one asset on one network is sent to reach the account.', A_CONNECTION, 'none', [
    ['name', 'Connection'],
    ['provider', 'Where'],
    ['asset', 'Asset'],
    ['networkName', 'Network'],
    ['became', 'What became of it'],
  ]),
  'connection.address_put_forward': act('wallets', 'step', 'Deposit address put forward', 'An address read from a connection was put forward as a payee. It is a proposal: nothing was approved by it.', A_CONNECTION, 'none', [
    ['name', 'Connection'],
    ['provider', 'Where'],
    ['asset', 'Asset'],
    ['networkName', 'Network'],
    ['address', 'Address'],
    ['payeeName', 'Payee'],
    ['cameFrom', 'Where the address came from'],
  ]),
  // A CONNECTION BETWEEN TWO ESTATES (Spec AER360-CONNECT-3, group 2). Each
  // estate's page shows its own acts and what the other estate did toward
  // it: `by` says whose act it was, in words, and never a person of the
  // other estate. The other estate is named only once both have agreed. No
  // field of any row is the word, in any form.
  'estate_connection.opened': act('wallets', 'asked', 'Connection with another estate opened', 'A connection with another estate of AER 360 was opened, and a word was made for the other estate to enter. It waits for approval.', A_CONNECTION_BETWEEN_ESTATES, 'none', [
    ['name', 'Name'],
    ['approvalsRequired', 'Approvals needed'],
  ]),
  'estate_connection.word_entered': act('wallets', 'asked', 'Word entered', 'The word of a connection between two estates was entered. Nothing is shared until both estates have agreed.', A_CONNECTION_BETWEEN_ESTATES, 'none', [
    ['name', 'Name'],
    ['by', 'By'],
    ['approvalsRequired', 'Approvals needed'],
  ]),
  'estate_connection.word_not_accepted': act('wallets', 'refused', 'Word not accepted', 'A word was entered to connect with another estate and was not accepted. Nothing was connected.', A_CONNECTION_BETWEEN_ESTATES),
  'estate_connection.approved': act('wallets', 'signed', 'Connection with another estate approved', 'A person approved this estate’s side of a connection with another estate.', A_CONNECTION_BETWEEN_ESTATES, 'none', [
    ['collected', 'Approvals given'],
    ['required', 'Approvals needed'],
  ]),
  'estate_connection.agreed': act('wallets', 'step', 'One estate agreed', 'One of the two estates of a connection agreed to it, by its own people. Nothing is shared until both have.', A_CONNECTION_BETWEEN_ESTATES, 'none', [
    ['name', 'Name'],
    ['by', 'By'],
  ]),
  // (The security reading of pull request 194, finding 3) A side that had agreed waits for its own approval again: at
  // the moment the other estate's approval would have made the connection, an approval of this side no longer
  // counted by its passkey. On that estate's own trail alone, with no person; the other estate is told nothing.
  'estate_connection.waits_again': act(
    'wallets',
    'step',
    'Connection waits for this estate’s approval again',
    'This estate’s side of a connection with another estate had agreed, and waits for its own approval again: when the other estate agreed, an approval this estate had given no longer counted, because of the passkey it was given with. The connection was not made.',
    A_CONNECTION_BETWEEN_ESTATES,
    'none',
    [
      ['name', 'Name'],
      ['said', 'Why'],
      ['counted', 'Approvals that still count'],
      ['required', 'Approvals needed'],
    ],
  ),
  'estate_connection.connected': act('wallets', 'ended', 'Estates connected', 'Both estates agreed, and the connection was made. Each estate may now give the addresses it chooses.', A_CONNECTION_BETWEEN_ESTATES, 'none', [
    ['name', 'Name'],
    ['otherEstate', 'The other estate'],
  ]),
  'estate_connection.withdrawn': act('wallets', 'ended', 'Word withdrawn', 'The word of a connection between two estates was withdrawn before it was used. Nothing was shared.', A_CONNECTION_BETWEEN_ESTATES, 'none', [['name', 'Name']]),
  'estate_connection.ended': act('wallets', 'ended', 'Connection with another estate ended', 'A connection between two estates was ended. Nothing more is shared; what was given stays shown as given.', A_CONNECTION_BETWEEN_ESTATES, 'none', [
    ['name', 'Name'],
    ['by', 'By'],
    ['otherEstate', 'The other estate'],
  ]),
  'estate_connection.address_given': act('wallets', 'step', 'Address given to another estate', 'An address was given through a connection between two estates. AER 360 carried it between them; nothing was paid and nothing was approved by it.', A_CONNECTION_BETWEEN_ESTATES, 'none', [
    ['name', 'Name'],
    ['by', 'By'],
    ['networkName', 'Network'],
    ['address', 'Address'],
  ]),
  'estate_connection.address_taken_back': act('wallets', 'step', 'Address taken back', 'An address given through a connection between two estates was taken back by the estate that gave it.', A_CONNECTION_BETWEEN_ESTATES, 'none', [
    ['name', 'Name'],
    ['by', 'By'],
    ['networkName', 'Network'],
    ['address', 'Address'],
  ]),
  'estate_connection.address_put_forward': act('wallets', 'step', 'Given address put forward', 'An address another estate gave was put forward as a payee. It is a proposal: nothing was approved by it.', A_CONNECTION_BETWEEN_ESTATES, 'none', [
    ['name', 'Name'],
    ['otherEstate', 'The other estate'],
    ['networkName', 'Network'],
    ['address', 'Address'],
    ['payeeName', 'Payee'],
    ['cameFrom', 'Where the address came from'],
  ]),
});

/** The words of one kind, or null where the table does not know it. */
export function actionWords(kind: string): ActionWords | null {
  return Object.prototype.hasOwnProperty.call(ACTION_WORDS, kind) ? (ACTION_WORDS[kind] as ActionWords) : null;
}

/** Every kind the page shows, optionally of one group: what the read asks the trail for. */
export function shownActionKinds(group?: ActionGroup): string[] {
  return Object.entries(ACTION_WORDS)
    .filter(([, words]) => words.shown && (group === undefined || words.group === group))
    .map(([kind]) => kind);
}

/**
 * THE BELT BENEATH THE TABLE: whether a field's name, or a value, has the
 * shape of a credential, a key, a token, a secret or the address of a machine.
 * A field of that shape is shown to nobody, named in the table or not.
 */
const KEY_LIKE_NAME = /(key|token|secret|bearer|password|passphrase|credential|sealed|mnemonic|seed|cookie|authori[sz]ation|url|uri|endpoint|host)/i;
// Any address with a scheme is the address of a machine; `aek-` is the house's own key's opening.
const KEY_LIKE_VALUE = /\b[a-z][a-z0-9+.-]{1,15}:\/\/|\baek-[A-Za-z0-9]{6,}|BEGIN [A-Z ]*PRIVATE KEY|\bBearer\s+\S+/i;

export function looksLikeAKey(name: string, value: string): boolean {
  return KEY_LIKE_NAME.test(name) || KEY_LIKE_VALUE.test(value);
}

/** The longest value of a field the page shows; a longer one is cut, and says so with an ellipsis. */
export const ACTION_FIELD_MAX = 240;

/**
 * WHAT OF ONE ROW'S `detail` THE PAGE MAY SHOW: the fields the table names for
 * its kind, each a plain value, in the table's order. An object, a list, an
 * empty value and anything key-like are left out.
 */
export function shownFieldsOf(kind: string, detail: unknown): ActionFieldView[] {
  const words = actionWords(kind);
  if (!words || !words.shown || detail === null || typeof detail !== 'object') return [];
  const out: ActionFieldView[] = [];
  for (const [key, label] of words.fields) {
    if (!Object.prototype.hasOwnProperty.call(detail, key)) continue;
    const raw = (detail as Record<string, unknown>)[key];
    if (typeof raw !== 'string' && typeof raw !== 'number' && typeof raw !== 'boolean') continue;
    const text = String(raw).trim();
    if (text === '' || looksLikeAKey(key, text)) continue;
    out.push({ label, value: text.length > ACTION_FIELD_MAX ? `${text.slice(0, ACTION_FIELD_MAX)}…` : text });
  }
  return out;
}

/* ─── what the page reads ───────────────────────────────────────────────── */

export interface ActionFieldView {
  label: string;
  value: string;
}

/** One act, as the page says it. No stored name, no id of a person, nothing of `detail` but the named fields. */
export interface ActionView {
  /** The trail's own id of the row: what the file names as `audit_id`. */
  id: string;
  at: string;
  group: ActionGroup;
  part: ActionPart;
  label: string;
  sentence: string;
  /** The person's name, from the credential; null where the row names nobody. */
  by: string | null;
  fields: ActionFieldView[];
}

/**
 * ONE REQUEST AND WHAT BECAME OF IT: the acts that share a subject, oldest
 * first, with who asked, who signed and how it ended read from them. An act
 * that shares its subject with no other is a request of one.
 */
export interface ActionRequestView {
  /** The newest act's id; the request's place in the list. */
  id: string;
  /** When the newest act was done. */
  at: string;
  group: ActionGroup;
  /** What was done: the sentence of the act that ended it, or of the newest act. */
  sentence: string;
  /** On what: the kind's noun, and the name the estate holds for it where it holds one. */
  on: string;
  onName: string | null;
  askedBy: string | null;
  signedBy: string[];
  /** How it ended, as the ending act's label; null while no act has ended it. */
  ended: string | null;
  acts: ActionView[];
}

export interface ActionPersonView {
  /** What the page sends back to narrow by this person. */
  id: string;
  name: string;
}

export interface ActionsView {
  requests: ActionRequestView[];
  /** The cursor of the next, older page; null where there is none. */
  nextCursor: string | null;
  /** The estate's people, for the pull-down. */
  people: ActionPersonView[];
  /** The road that gives exactly these rows as a file, in the `audit` register's columns. */
  file: string;
}

/** The sentence a person below the root is told, and is shown nothing. */
export const ACTIONS_READ_AT_THE_ROOT = 'The estate’s record of actions is read at the root of the estate.';

/** Who did it, where the row names nobody: said, never left blank. */
export const ACTION_BY_NOBODY = 'no person: the platform’s own act';

/** A page of the Actions read holds at most this many requests. */
export const ACTIONS_PAGE_DEFAULT = 25;
export const ACTIONS_PAGE_MAX = 100;
