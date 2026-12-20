/**
 * THE WORDS OF THE LIVE CATALOG, VERSION 25 (Spec AER360-SHORT-1 wrote them as
 * version 23; Spec AER360-PLAIN-2 amended two helps and made them version 24;
 * Spec AER360-FLOOR-1 added the words of one question, C20, and made them
 * version 25): for every question of the two interviews, its own sentence,
 * and its help.
 *
 * WHAT VERSION 25 ADDED, AND NOTHING ELSE. The words of C20, the estate's
 * floor for arriving transfers, read from their one home in the shared
 * package. Every other word here is version 24's, and
 * `questioncatalog.v24.ts` records all of them as they were.
 *
 * WHAT VERSION 24 CHANGED, AND NOTHING ELSE. B1's help names the two states
 * "limited mode" and "production mode" and no longer says an estate "is live"
 * (the owner, 9 December 2026: "we switch from limited mode to production
 * mode"). PN2's help no longer says a person's limits are recorded and not
 * enforced: they are enforced, by AER 360 itself (the owner, 12 December 2026:
 * "we are enforcing everything that we say to the client or that the client
 * has requested"). Every other word here is version 23's, and
 * `questioncatalog.v23.ts` records all of them as they were.
 *
 * The owner, 9 December 2026: "The explanations that we are providing are
 * essential, but they are too long. What would be good is to have the
 * essential written down and a button that could say "Read more"". And on 10
 * December: "The moment it's an explanation, it needs to be behind."
 *
 * SO EACH ENTRY IS TWO THINGS AND NO MORE:
 *
 *   `ask`   what stands on the page. For a question, the question and nothing
 *           else. For a statement, which is stated and never asked, the one
 *           sentence that is the statement.
 *   `help`  what is behind "Help with this": why the thing is asked, how it
 *           works, the rule behind it, an example, what happens later. One
 *           string a paragraph, so that no paragraph has to say two things.
 *           Absent where the question explains itself.
 *
 * NOTHING A PERSON NEEDS WAS DELETED. What version 22 said in a prompt beyond
 * its question, and in the note beside it, is in the help here, in fewer
 * words; `onboardingcompiler.test.ts` holds that no question that carried a
 * note is left without a help. WHAT A QUESTION ASKS, ITS ANSWERS AND WHAT THEY
 * COMPILE TO ARE NOT HERE AND DID NOT MOVE: the rows of `questioncatalog.ts`
 * carry them, and this table is laid over those rows by `withWords`.
 *
 * NONE OF THE BUILDERS' OWN WORDS stands here ("frozen", "dress", "ceremony",
 * "abandoned" and the rest), and the sentences rewritten here that spoke of
 * the sandbox say limited mode, and of money what is true: real money, at most
 * the estate's limit for one payment (the owner's ruling of 9 December 2026).
 *
 * A QUESTION WHOSE SENTENCE IS READ FROM ITS ONE HOME in the shared package
 * (C9B, C9C, the successors' question) keeps that sentence: each is a question
 * and nothing else already, and its note is its help, word for word.
 */
import {
  BITCOIN_FEE_SCALE_NOTE,
  BITCOIN_FEE_SCALE_PROMPT,
  BITCOIN_FEE_SCALE_QUESTION_ID,
  BITCOIN_QUESTION_ID,
  CHARTER_CEILINGS_REQUIRED,
  HOLD_BITCOIN_NOTE,
  HOLD_BITCOIN_PROMPT,
  INCOMING_FLOOR_HELP,
  INCOMING_FLOOR_PROMPT,
  INCOMING_FLOOR_QUESTION_ID,
  NOTHING_ALONE_IS_APPROVAL_NOT_ZERO,
  SUCCESSOR_QUESTION_ID,
  SUCCESSOR_QUESTION_PROMPT,
} from '@aeraccounts/shared';

/** One question's words: what stands on the page, and what is behind its help. */
export interface QuestionWords {
  ask: string;
  help?: readonly string[];
}

/** Said behind every figure a person types: whose figure it is, and in what money. */
const A_FIGURE =
  'You enter the amount yourself; no amount is suggested. It is recorded in US dollars, and your display ' +
  'currency is shown beside it as you type.';

/** Said behind every share a person types. */
const A_SHARE = 'You enter the share yourself, as a percentage; no share is suggested.';

/** Behind the company's two ceilings: the law that makes them compulsory, and the road instead of a zero. */
const A_CEILING: readonly string[] = [A_FIGURE, `${CHARTER_CEILINGS_REQUIRED} ${NOTHING_ALONE_IS_APPROVAL_NOT_ZERO}`];

/** Behind "who runs this account": optional, recorded, and not policy. */
const RECORDED_NOT_POLICY =
  'Optional: leave it empty and nothing is refused. The name is recorded against this account’s charter and is ' +
  'not policy: it grants nothing, approves nothing, is named in no rule, and no invitation is sent from it. ' +
  'Your read-back says so in full. When the platform can carry it, this answer is the one it will use.';

const CAPPED = 'It is capped by the company ceiling.';

export const POLICY_WORDS: Readonly<Record<string, QuestionWords>> = {
  A1: { ask: 'What is the company’s legal name?' },
  A4: { ask: 'What country is the company in?' },
  A5: {
    ask: 'What currency do you want your numbers displayed in?',
    help: [
      'Display only. Every figure is recorded in US dollars, for every company, and shown in your display ' +
        'currency at the current rate. You can change it later.',
    ],
  },
  DP1: { ask: 'How many departments does your company have?' },
  DP2: { ask: 'Can you please list them?' },
  DP3: {
    ask: 'Can you point to those that will be onboarded on AER 360 that have to do with the moving of funds and approving clients’ fund movement or companies’ fund movement?',
  },
  [SUCCESSOR_QUESTION_ID]: {
    ask: SUCCESSOR_QUESTION_PROMPT,
    help: [
      'One row per wallet. The principal of each wallet was named when the wallet was created; where none was ' +
        'recorded, name one here.',
      'If you do not know yet who would replace a principal, choose “not yet decided”. You can name a successor ' +
        'later by changing the charter.',
    ],
  },
  A8: {
    ask: 'Who are your people?',
    help: [
      'For each person: full name, work email, and what they primarily do. Many people do several of these; ' +
        'choose the one that is mostly theirs.',
    ],
  },
  A8D: { ask: 'Which department is this person in?' },
  A9: {
    ask: 'Will anyone stand at a level beneath you on the AER 360 system?',
    help: [
      'A level beneath you is your custody clients, partial custodians who hold alongside you, or divisions of ' +
        'this company that carry their own limits. Every level here is a standing inside this one company: one ' +
        'bill, one charter, one company.',
      'A separate company is not a level. It is designated a subsidiary, it goes through its own onboarding ' +
        'from the beginning, and it is billed as its own client.',
    ],
  },
  A11: {
    ask: 'Does the company use AI agents or automated systems anywhere near payments?',
    help: ['Near payments means paying, trading, purchasing, or moving digital assets.'],
  },
  B1: {
    ask: 'You are founding this estate. You are level 1.',
    help: [
      'Your estate is in limited mode. Limited mode moves real money: one payment may be at ' +
        'most your estate’s limit, whatever figure you answer, and the page says so beside the figure. Answer ' +
        'every figure as it will stand in production mode; it is recorded for then.',
      'AEREDIUM moves your estate to production mode once its identity is verified, by removing that limit. ' +
        'Your figures take effect then, with nothing further from you.',
      'Your answers here set who decides: who approves, who may change the rules, who sees what, and the ' +
        'networks this company uses. They also set the two ceilings no payment of this company may pass: the ' +
        'most one payment may be, and the most a day’s payments may total.',
      'What each wallet account can move is set on that account. Your estate’s capacity is their total, added ' +
        'up and never asked.',
      'A level is a standing within this one company: your custody clients, your partial custodians, your ' +
        'divisions. Level 1 controls all levels; each level controls only the levels beneath it; no level ' +
        'controls above itself.',
    ],
  },
  B2: {
    ask: 'What stands beside you cannot see you, and you cannot see it.',
    help: [
      'Each standing lives in its own branch of the tree: visible in full to the levels above, invisible to others.',
    ],
  },
  B3: {
    ask: 'You see every level of this estate, always.',
    help: [
      'That is what being level 1 is, and nothing on the next page can change it.',
      'Below you, sight is granted and never assumed: a level sees only its own level unless you say otherwise. ' +
        'Nothing sees above itself, and nothing sees beside itself, ever.',
    ],
  },
  B4: {
    ask: 'Which levels beneath you may see the level beneath them?',
    help: [
      'AER 360 carries four levels in all: you at level 1, and three beneath you, the deepest being the agents ' +
        'and their wallets. Tick each grant you are making. You are not on this list: you see everything already.',
      'A level that is not granted sight of the level below it cannot see it, cannot list it, and is not told ' +
        'it is there.',
      'Leaving every box unticked is a real answer, and it is the safest one: each level below you sees only its ' +
        'own level. You can grant sight later by changing your charter. A grant beneath you can always be ' +
        'tightened, and never widened past what you set here.',
    ],
  },
  C9S: {
    ask: 'The Aeredium network is always enabled.',
    help: [
      'It is the native network for the wallets and for all of AER 360, and it cannot be switched off: every ' +
        'client operates on Aeredium.',
    ],
  },
  C9: {
    ask: 'Which other networks may this company use, in addition to Aeredium?',
    help: ['Choosing none is allowed, and means Aeredium only.'],
  },
  [BITCOIN_QUESTION_ID]: { ask: HOLD_BITCOIN_PROMPT, help: [HOLD_BITCOIN_NOTE] },
  [BITCOIN_FEE_SCALE_QUESTION_ID]: { ask: BITCOIN_FEE_SCALE_PROMPT, help: [BITCOIN_FEE_SCALE_NOTE] },
  C2: {
    ask: 'Is there an amount so large that no one in this company should ever make a payment of it?',
    help: ['No approval and no exception lets a payment above this figure through.', ...A_CEILING],
  },
  C3: { ask: 'How much is the maximum total of payments that can be made daily?', help: A_CEILING },
  C10: { ask: 'When a payment is held for approval, how many people must approve online to release it?' },
  C11: { ask: 'Who are those approvers?', help: ['Choose them from the people you told us about.'] },
  C11A: {
    ask: 'When a new payee address is added, who must approve it before it can be paid?',
    help: [
      'Today the second is how every estate has worked: a new payee is a change to the rules.',
      'Choose the first if the people who release payments should also admit payees. Choose the third if one ' +
        'officer’s authority admits them.',
    ],
  },
  C11C: {
    ask: 'Who is the CFO, or the person the CFO has delegated?',
    help: [
      'One person, with full name and work email. Someone you already named, or someone new: it must be a ' +
        'person who holds a credential of their own.',
    ],
  },
  C15: { ask: 'May the person who prepares a payment also count among those who release it?' },
  C19: {
    ask: 'May a payee address be the contract of a trading venue or exchange, rather than a person’s or a company’s wallet?',
    help: [
      'A venue contract, such as a swap router, is a program and not a person. Paying one is how a trade or a ' +
        'deposit is made.',
      'If this estate never does that, say No, and the estate will refuse such an address when it is entered.',
    ],
  },
  C18: {
    ask: 'Who should be told, immediately, when something is refused, paused, or halted?',
    help: [
      'Name the security contact: one person, with a work email. It may be someone you already named, or ' +
        'someone new.',
    ],
  },
  C12: {
    ask: 'If these rules themselves ever need to change, how many of these people must agree to the change?',
    help: ['A change is, for example, a limit raised, a person removed, or a list edited.'],
  },
  C12A: {
    ask: 'Should some kinds of change need more agreement than others?',
    help: ['Answering “No” keeps the one number you just set, and the next three questions are skipped.'],
  },
  C12B: { ask: 'How many must agree to change the payment rules?' },
  C12C: { ask: 'How many must agree to change who the approvers are?' },
  C12D: { ask: 'How many must agree to change the approved lists?' },
  // VERSION 25 (Spec AER360-FLOOR-1): the estate's floor for arriving transfers. Its sentence and its help are read
  // from their one home in the shared package; the last paragraph is what stands behind every figure a person types.
  // No amount is named in any of it.
  [INCOMING_FLOOR_QUESTION_ID]: { ask: INCOMING_FLOOR_PROMPT, help: [...INCOMING_FLOOR_HELP, A_FIGURE] },
  D0: {
    ask: 'An agent can never be an approver.',
    help: ['People release agents’ held payments; never the reverse. This is the platform’s rule, not a choice.'],
  },
  D4: { ask: 'If an agent suddenly starts paying much faster than its own usual pattern, what should happen?' },
  E0: {
    ask: 'Everything a level beneath you charters must fit inside your capacity.',
    help: [
      'Your capacity is the total of what your wallet accounts can move. It is added up from them and never ' +
        'asked of you here.',
      'You can always tighten a level beneath you. If it ever needs more room, its manager can ask you for it, ' +
        'and you approve or decline.',
      'A separate company is not one of these. It is designated a subsidiary, it keeps its own arithmetic, and ' +
        'this estate’s capacity neither counts it nor caps it.',
    ],
  },
  R0: {
    ask: 'Recovery exists, and it is governed.',
    help: [
      'If the people who hold this estate are ever gone, or their passkeys are ever lost, there is a way back ' +
        'in. The way back in obeys rules you set here, exactly as payments do.',
    ],
  },
  R1: {
    ask: 'If access is ever lost, should this estate be recoverable?',
    help: [
      'Access is lost when the people are gone or their passkeys are lost.',
      'Answering “No” switches recovery off, and the next two questions are skipped.',
    ],
  },
  R2: { ask: 'Which ways back in do you accept?' },
  R3: {
    ask: 'How many accepted methods must succeed before recovery is granted?',
    help: ['Bounded by how many ways back in you accepted above.'],
  },
  G1: {
    ask: 'Nothing has been recorded as policy yet.',
    help: [
      'Your whole charter is now read back in plain sentences: the chain of command first, then the people, the ' +
        'networks, the agents. Beside them is your estate’s capacity, which nobody asked you for: it is the ' +
        'total of what your wallet accounts can move, added up.',
      'Confirming is the authoring act, under your own passkey.',
    ],
  },
};

export const ACCOUNT_WORDS: Readonly<Record<string, QuestionWords>> = {
  W0: {
    ask: 'You are creating a wallet account.',
    help: [
      'Everything you set here must fit inside your company’s ceiling. This account’s policy governs the ' +
        'account and every wallet beneath it.',
      'Those wallets carry the chain addresses themselves. They are unlimited in number, and have no questions ' +
        'and no policy of their own.',
    ],
  },
  WN: { ask: 'What should this wallet account be called?' },
  W1: { ask: 'What is this wallet account for?' },
  P1: {
    ask: 'Who gets paid from this account?',
    help: ['For each entry: the person or provider, by a plain name, and the address.'],
  },
  P2: { ask: 'When does payroll run?' },
  P3: { ask: 'What is the largest single salary payment?', help: [A_FIGURE, CAPPED] },
  P4: { ask: 'Who runs payroll? (optional)', help: [RECORDED_NOT_POLICY] },
  T1: {
    ask: 'What is the absolute most that may ever leave treasury in one payment?',
    help: ['This question is mandatory for a treasury account.', A_FIGURE, CAPPED],
  },
  T3: { ask: 'Should a payment to anywhere new always wait for approval, even a small one?' },
  T4: {
    ask: 'If more than a set share of this account’s balance is paid out in one day, should the account stop cold?',
    help: [
      A_SHARE,
      'Only outgoing payments count toward the share: digital assets leaving the account, not arriving. ' +
        'Deposits never trigger a halt.',
      'Leaving it empty means the account never halts on pace.',
    ],
  },
  O1: { ask: 'How much does this account normally pay in one day?', help: [A_FIGURE] },
  O2: { ask: 'Below what amount may one person pay without a second approval?', help: [A_FIGURE] },
  O3: { ask: 'Pay anyone, but pause the first payment to somewhere new?' },
  O4: { ask: 'Who runs this account day to day? (optional)', help: [RECORDED_NOT_POLICY] },
  X1: {
    ask: 'Which networks does this account trade on, in addition to Aeredium?',
    help: ['Aeredium is enabled by default and cannot be switched off.'],
  },
  X1V: {
    ask: 'Which venues and counterparties does this account trade with?',
    help: ['For each: the address and a plain name.'],
  },
  X2: { ask: 'What is the most this account may move in one day?', help: [A_FIGURE, CAPPED] },
  X3: { ask: 'If this account’s pace suddenly jumps well beyond its own baseline, what should happen?' },
  X4: { ask: 'May it ever trade with a counterparty not on the list?' },
  X5: {
    ask: 'How far may a trade’s price slip from the price quoted before the trade must be called off?',
    help: [A_SHARE, 'Leaving it empty means no slippage bound.'],
  },
  X6: {
    ask: 'Should every trade be checked against an independent reference price?',
    help: [
      'Enter the largest allowed difference as a percentage. No share is suggested.',
      'Leaving it empty means no reference-price check.',
    ],
  },
  X7: { ask: 'Should every trade be rehearsed as a dry run first, and refused if the rehearsal fails?' },
  X8: {
    ask: 'Should every trade be checked against an independent price oracle, and refused if the oracle disagrees?',
  },
  AG0: {
    ask: 'An agent can never be an approver.',
    help: [
      'People release an agent’s held payments; never the reverse. This is the platform’s rule, not a choice.',
      'In this account each agent’s wallet carries its own policy: one wallet per agent, one role per wallet, ' +
        'chosen from the twelve. The same role may be given to several agents.',
      'An agent can do nothing until you give it its role in AER 360.',
    ],
  },
  AG2: {
    ask: 'What is the most any agent’s wallet can pay in one payment?',
    help: [
      'This is the outer ceiling: each agent’s own role may only tighten it.',
      A_FIGURE,
      'Nothing above the company ceiling.',
    ],
  },
  AG3: { ask: 'And in one day, across all the agents in total?', help: [A_FIGURE] },
  AG5: { ask: 'If this agent suddenly starts paying much faster than its own usual pattern, what should happen?' },
  AG6: {
    ask: 'Who oversees this agent? (optional)',
    help: ['The person who answers for it when it is paused or halted.', RECORDED_NOT_POLICY],
  },
  PN0: {
    ask: 'A person here can hold an area of responsibility with its own limits.',
    help: [
      'For example: a trader who may pay less in one payment than this account allows, or a division head whose ' +
        'division carries its own daily ceiling.',
      'It stays inside this same company and this same charter: a set of limits attached to one named person, ' +
        'tighter than this account’s own and never wider. It is not a second estate, and it is not a company ' +
        'beneath you.',
    ],
  },
  PN1: {
    ask: 'Does anyone here hold an area of responsibility with limits tighter than this account’s own?',
    help: ['Answering “No” records no areas of responsibility, and the next question is skipped.'],
  },
  PN2: {
    ask: 'Who holds each area of responsibility?',
    help: [
      // VERSION 24: the person is chosen from the people named, not typed (Spec AER360-PLAIN-2, item 5).
      'For each: the person, chosen from the people you named, what they are responsible for, and the ' +
        'limits that are theirs alone.',
      'You enter the amounts yourself, in whole US dollars; nothing is suggested. The most a named person may ' +
        'pay in one payment cannot be left empty. The most they may pay in one day may be, meaning no limit of ' +
        'that kind. Every amount must fit inside this account’s own limits: an area of responsibility tightens ' +
        'and never widens.',
      // VERSION 24 (Spec AER360-PLAIN-2, item 6). Until it this paragraph said
      // the limits were recorded and not enforced. They are enforced.
      'The most a person may pay in one payment and in one day are held by AER 360 itself: when that person ' +
        'enters a payment, when the run is created, and again before anything is signed. The day is counted in ' +
        'UTC. They are not yet a rule of the signing platform’s own judges, which have no rule that can be ' +
        'pointed at one person. Your read-back says so for each person you name.',
      // Spec AER360-PLAIN-4: a person's limit never passes in silence, so a
      // sign-in the estate cannot tie to one person is refused where such a
      // limit is on record. Still version 24, which has not shipped.
      // Spec AER360-PLAIN-5: the same one sentence, made true of a sign-in
      // enrolled under no invitation that names its person, where the estate
      // holds several: only the founder's own key is read as the founder.
      // Spec AER360-PLAIN-6: the one sentence says the rule that now stands.
      // Until it the sentence was "A sign-in two people share is refused from
      // this account, and so is a sign-in enrolled under no invitation that
      // names its person where your estate holds more than one of them, until
      // each person has a passkey enrolled under an invitation of their own."
      // One such sign-in is refused as several are, the founder's first key
      // among them: a person is named by an invitation or by nothing. The
      // whole of it is beside the refusal and in the manual's chapter 17.
      'On an account whose charter sets limits for named people, a payment is entered only under a passkey ' +
        'enrolled by an invitation that names the person, the founder included.',
      'A person’s own slippage and price-deviation bounds, and the checks required of their trades, are ' +
        'recorded against the charter and not enforced: the policy engine has no rule that can be pointed at ' +
        'one person’s credential. When the platform can carry them, they compile from the answers you give here.',
    ],
  },
  WQ: { ask: 'When this account holds a payment for approval, how many people must agree to release it?' },
  WA1: {
    ask: 'Who are the approvers?',
    help: [
      'For each approver: full name and work email. No policy exists without named people. When more than one ' +
        'signature is required, name at least that many.',
      'An agent is never an approver; every name here is a person.',
    ],
  },
  WA2: {
    ask: 'May the person who submits a payment also be one of those who approve it?',
    help: [
      'Answering “No” beside a single named approver is refused: nobody would be left who could release a ' +
        'payment. Name a second approver first, or answer Yes.',
    ],
  },
  WO1: {
    ask: 'Who holds this wallet?',
    help: [
      'Name the one person who will receive it and open it on their device, with full name and work email; or ' +
        'answer No one.',
      'The person named is this wallet’s Officer or, for a customer’s account, its Principal. A wallet held by ' +
        'no one is operated from AER 360 only, by the people this charter names, and their passkeys are its ' +
        'signatures.',
    ],
  },
  WO2: {
    ask: 'Who is the third party to this wallet’s activation and to its largest payments?',
    help: [
      'One person, with a passkey of their own: full name, surname, work email and title. A wallet held by no ' +
        'one still has a third party to its activation.',
    ],
  },
  WO3: {
    ask: 'Up to what amount may the holder pay alone, with their own passkey only?',
    help: ['It is recorded in US dollars, and your display currency is shown beside it as you type.'],
  },
  WO4: {
    ask: 'Up to what amount are two signatures enough?',
    help: [
      'Above this figure all three are required.',
      'It is recorded in US dollars, and your display currency is shown beside it as you type.',
    ],
  },
  WCW: {
    ask: 'Wallets are created beneath this account without limit.',
    help: [
      'Each carries its own chain addresses: the 42-character EVM address, and every other enabled network’s ' +
        'format. Every one of them comes under this account’s one policy. There are no per-wallet questions.',
    ],
  },
  WCA: {
    ask: 'Your agents can create wallets beneath this account, one per agent.',
    help: [
      'An agent can do nothing until you give it its role in AER 360: one of the twelve roles. You can tighten ' +
        'or widen the role beside the agent’s name, and the change is signed by your approvers’ passkeys.',
    ],
  },
  WG1: {
    ask: 'Nothing is recorded until this account’s charter is read back and confirmed under your own passkey.',
    help: [
      'It is read back with its standing, purpose, people, limits and list. On confirmation the account is ' +
        'opened on the platform.',
    ],
  },
};
