/**
 * THREE ACTS ON WHAT AN ESTATE HOLDS (Spec AER360-ACTS-1) — the words and the
 * shapes the pages read.
 *
 * The owner, 18 December 2026, shown what is left of the list of 10 December
 * and told that archiving a wallet, renaming a wallet and removing a device
 * need no answer of his: "Let's put that one on the road." And his standing
 * law, said again that day: "You cannot hard-code any number. The question is
 * in the policy, and if the policy says one person can do that, then that's
 * what it is. ... The customer decides the policy, and we do what the policy
 * says."
 *
 * EACH ACT IS A CHANGE AGREED UNDER THE CHARTER. A person asks; the number of
 * people the charter set must agree, each by their own passkey; and only then
 * is the change carried out. Where that number is one, the one person's
 * agreement carries it out. No sentence here holds a number: each is handed
 * the count the estate's change governance held.
 *
 * WHOSE RULES THESE ARE. Every rule of this file is held by the estate's own
 * AER 360 and by nothing else. No sentence here says, or lets a person
 * understand, that any other party holds a name, a label or a change of
 * these; the shared suite reads the words and holds that.
 *
 * Imports nothing.
 */

/** The acts, as a change's row names them. */
export const ESTATE_ACT_KINDS = ['wallet.name', 'wallet.labels', 'wallet.archive', 'wallet.return', 'passkey.remove'] as const;
export type EstateActKindName = (typeof ESTATE_ACT_KINDS)[number];

/** How a change stands. */
export const ESTATE_ACT_STATES = ['waiting', 'carried_out', 'withdrawn'] as const;
export type EstateActStateName = (typeof ESTATE_ACT_STATES)[number];

const peopleCounted = (n: number): string => (n === 1 ? '1 person' : `${n} people`);

function namesListed(names: readonly string[]): string {
  if (names.length <= 1) return names.join('');
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

/* ─── the count, said before any press ───────────────────────────────────── */

/**
 * WHICH OF THE CHARTER'S QUESTIONS AN ACT'S COUNT ANSWERS, in words a person
 * reads beside the count. The identifiers are the charter's own.
 */
export const ESTATE_ACT_QUESTION_WORDS: Readonly<Record<string, string>> = Object.freeze({
  C12: 'how many people must agree to a change of the rules (question C12 of your charter)',
  C12B: 'how many people must agree to a change of the money rules (question C12B of your charter, or C12 where no separate number was named)',
  C12C: 'how many people must agree to a change of who the people are (question C12C of your charter, or C12 where no separate number was named)',
});

/** The question in words, or the identifier itself where this file holds no words for it. */
export function estateActQuestionSaid(question: string): string {
  // eslint-disable-next-line security/detect-object-injection -- read from a frozen table by a key held to it.
  return Object.prototype.hasOwnProperty.call(ESTATE_ACT_QUESTION_WORDS, question) ? ESTATE_ACT_QUESTION_WORDS[question]! : `question ${question} of your charter`;
}

/** How many people an act takes, as the page is told it before any press. */
export interface EstateActCountView {
  /** The charter's count, or null where it could not be read. */
  approvalsRequired: number | null;
  /** The question of the charter the count answers. */
  question: string;
  /** The one sentence of it. */
  said: string;
}

/**
 * THE ONE SENTENCE OF THE COUNT, BEFORE THE PRESS. Where the count is one,
 * one person's agreement carries the change out; where it is more, the first
 * press only asks. The number is the one handed in and no other.
 */
export function estateActCountSaid(args: { required: number; question: string }): string {
  const whose = `That number is your charter’s own answer to ${estateActQuestionSaid(args.question)}.`;
  if (args.required === 1) {
    return `This takes the agreement of 1 person, given by their own passkey, and is then carried out at once. ${whose}`;
  }
  return (
    `This takes the agreement of ${peopleCounted(args.required)}, each by their own passkey. The first press only asks: ` +
    `nothing changes until ${peopleCounted(args.required)} have agreed. ${whose}`
  );
}

/** Said where the count could not be read: the change is refused until it can be, and never falls to one press. */
export function estateActCountNotReadSaid(question: string): string {
  return (
    `How many people must agree is your charter’s own answer to ${estateActQuestionSaid(question)}, and it could not be read when this page was read. ` +
    'Until it can be read this change is refused; it is never carried out by one press in its place.'
  );
}

/* ─── a change that waits, and how one ended ─────────────────────────────── */

/** One person's agreement, as a page names it. */
export interface EstateActAgreementView {
  by: string;
  at: string;
}

/** A change a person asked for, as a page shows it. */
export interface EstateActChangeView {
  id: string;
  kind: EstateActKindName;
  /** What was asked, in one sentence. */
  asks: string;
  state: EstateActStateName;
  askedBy: string;
  askedAt: string;
  approvalsRequired: number;
  agreed: EstateActAgreementView[];
  /** How many more must agree; 0 where it no longer waits. */
  remaining: number;
  /** How it stands, in one sentence. */
  said: string;
  endedAt: string | null;
  /** Who withdrew it, where it was withdrawn. */
  withdrawnBy: string | null;
}

/** The answer of each road of a change: the change as it now stands, and one sentence of what the press did. */
export interface EstateActAnswer {
  change: EstateActChangeView;
  sentence: string;
}

/**
 * A CHANGE THAT WAITS, SAID: that nothing has changed, who asked, how many
 * have agreed and how many more must.
 */
export function estateActWaitingSaid(args: { asks: string; askedBy: string; required: number; agreedBy: readonly string[] }): string {
  const agreed = args.agreedBy.length;
  const remaining = Math.max(0, args.required - agreed);
  const counted = agreed === 0 ? 'Nobody has agreed yet' : `${peopleCounted(agreed)} ${agreed === 1 ? 'has' : 'have'} agreed (${namesListed(args.agreedBy)})`;
  return (
    `${args.asks} Asked by ${args.askedBy}, and waiting on agreement: nothing has changed. ` +
    `${counted}, and ${peopleCounted(remaining)} more must agree before it is carried out.`
  );
}

/** What the press that asks is answered. */
export function estateActAskedSaid(args: Parameters<typeof estateActWaitingSaid>[0]): string {
  return `This press asked and changed nothing. ${estateActWaitingSaid(args)}`;
}

/** What an agreement is answered where more must still agree. */
export function estateActAgreedSaid(args: Parameters<typeof estateActWaitingSaid>[0]): string {
  return `Your agreement was recorded. ${estateActWaitingSaid(args)}`;
}

/** A change carried out: who asked and each who agreed, and no one name for all. */
export function estateActCarriedOutSaid(args: { done: string; askedBy: string; agreedBy: readonly string[]; required: number }): string {
  return `${args.done} ${peopleCounted(args.required)} agreed, the number your charter set. Asked by ${args.askedBy}; agreed by ${namesListed(args.agreedBy)}.`;
}

/** A change withdrawn: who withdrew it, and that nothing changed. */
export function estateActWithdrawnSaid(args: { asks: string; by: string }): string {
  return `${args.asks} It was waiting on agreement and was withdrawn by ${args.by}. Nothing was changed.`;
}

/* ─── a change that no longer stands as it was asked ─────────────────────── */

/**
 * A CHANGE IS CARRIED OUT BY THE CHARTER AS IT STANDS WHEN IT IS CARRIED OUT
 * (the security reading of pull request 190, finding 1). A change that waits
 * keeps the number it was asked under and each agreement given to it. Where
 * the charter no longer asks that number for it, or no longer reads it where
 * it was read, or an agreement given to it no longer counts, the change is
 * not carried out and no further agreement is recorded: it is withdrawn and
 * asked again, under the charter as it stands. Each sentence below says
 * which of the three it was. No sentence here holds a number of its own.
 */
const NOT_AS_ASKED_ENDS = 'So it is not carried out as it was asked, and your agreement was not recorded. Nothing was changed. Withdraw it and ask again: it will then be asked under your charter as it stands.';

/** The number the charter asks for this change is no longer the number it was asked under. */
export function estateActCountChangedSentence(args: { asks: string; askedUnder: number; now: number; question: string }): string {
  return (
    `${args.asks} It was asked when your charter asked ${peopleCounted(args.askedUnder)} for it, and your charter now asks ${peopleCounted(args.now)}: ` +
    `its answer to ${estateActQuestionSaid(args.question)}. A change is carried out by the number your charter holds when it is carried out, and by no other. ${NOT_AS_ASKED_ENDS}`
  );
}

/** The number is the same, and where the charter holds it, and so who signs, is not where it was read when the change was asked. */
export function estateActSignersChangedSentence(args: { asks: string; nowOwnRule: boolean; question: string }): string {
  const now = args.nowOwnRule
    ? 'your charter now names people and a number of its own for a change of this kind'
    : 'your charter no longer names people and a number of its own for a change of this kind, and its answer for a change of the rules stands in their place';
  return (
    `${args.asks} Since it was asked, where your charter holds its answer to ${estateActQuestionSaid(args.question)} has changed: ${now}. ` +
    `A change is carried out by the people and the number your charter holds when it is carried out, and by no others. ${NOT_AS_ASKED_ENDS}`
  );
}

/** Why an agreement given to a change no longer counts, each said as what it is. */
export const ESTATE_ACT_AGREEMENT_NO_LONGER_COUNTS = Object.freeze({
  mayNotSign: 'they are no longer one of the people who may sign a change of this kind',
  notCounted: 'your charter no longer counts them as one of the people who agree to it',
  passkeyRemoved: 'the passkey they agreed with has since been removed',
  passkeyGone: 'the passkey they agreed with is no longer in this estate’s record',
  passkeyNotRecorded: 'which passkey they agreed with was not recorded, so whether it still stands cannot be read',
});

/** An agreement given to the change no longer counts: it names whose, and why. */
export function estateActAgreementNoLongerCountsSentence(args: { asks: string; by: string; because: string }): string {
  return (
    `${args.asks} ${args.by} agreed to it, and that agreement no longer counts: ${args.because}. ` +
    `A change is carried out only by agreements that still count when it is carried out. ${NOT_AS_ASKED_ENDS}`
  );
}

/** The controls of a change, on every page that shows one. */
export const ESTATE_ACT_CONTROLS = Object.freeze({
  agree: 'Agree with passkey',
  withdraw: 'Withdraw',
  /** Said where the passkey gave no answer the page could send. */
  notAgreed: 'The agreement was not given. Nothing was changed, and the change still waits.',
});

/**
 * WHAT A PAGE SAYS WHERE A READ OR A PRESS OF THESE ROADS DID NOT END IN AN
 * ANSWER IT CAN SHOW. A refusal is said in the server's own sentence. Every
 * other ending is said as which of three it was: nothing answered, an answer
 * the page could not read, or an answer with an error and no words. Of a
 * press, the page then says that it does not know whether the press was
 * recorded, because it does not.
 */
export const ESTATE_ACT_NOT_ANSWERED = Object.freeze({
  unreachable: 'No answer came back: AER 360 could not be reached.',
  malformed: 'An answer came back in a form this page could not read.',
  error: (status: number): string => `The answer came back with an error (${status}) and no words of its own.`,
});

/** A read that did not end in an answer the page can show: what was not read, and which of the three it was. */
export function estateActNotReadSaid(what: string, which: string): string {
  return `${what} could not be read. ${which} Nothing was changed.`;
}

/** A press that did not end in an answer the page can show: which of the three it was, and that the page does not know what became of the press. */
export function estateActPressNotAnsweredSaid(which: string): string {
  return `${which} This page does not know whether your press was recorded. Read the page again to see how things stand before pressing again.`;
}

/** Said by the page where a change it asked for takes one person and the person asking may be that one. */
export const ESTATE_ACT_ONE_PRESS_SAID = 'Your passkey is asked for now: your agreement carries this out.';

/* ─── a wallet's name ────────────────────────────────────────────────────── */

/**
 * HOW TWO NAMES ARE COMPARED: with the case of letters set aside, and the
 * spaces at the ends and inside set aside. Two names that fold alike are one
 * name to a person reading a list, and a wallet's name cannot pass for
 * another's. This is one of the questions of the comparison; the others are
 * how a name READS (`walletNameReadsAs`) and how it is DRAWN
 * (`walletNameDrawnAs`), and `walletNamesAreOne` asks each.
 */
export function walletNameFolded(name: string): string {
  return name.normalize('NFKC').replace(/\s+/gu, '').toLowerCase();
}

/**
 * WHAT A PERSON IS NOT SHOWN (the security reading of pull request 190,
 * finding 6): the code points Unicode itself names as ignorable when text is
 * shown (the variation selectors, the combining grapheme joiner, the Hangul
 * fillers, the joiners and the rest of that list, by its own property and no
 * list of this file's), and the blank Braille pattern, which is a symbol
 * that draws nothing.
 */
const NOT_SHOWN = /[\p{Default_Ignorable_Code_Point}\u2800]/gu;

/** A combining mark that stands on nothing: at the head of the text, or after a space. One that stands on a letter is shown with it, and stays. */
const MARK_ON_NOTHING = /(^|\s)\p{M}+/gu;

/**
 * A TEXT AS A PERSON SEES IT: its compatibility forms made one, what is not
 * shown taken out, and the marks that stand on nothing taken out. A mark
 * that stands on a letter is part of how the letter reads, and is kept:
 * "Réserve" is not "Reserve", and a vowel sign is not nothing.
 */
export function walletNameSeen(text: string): string {
  return text.normalize('NFKC').replace(NOT_SHOWN, '').replace(MARK_ON_NOTHING, '$1').normalize('NFKC');
}

/**
 * THE LETTERS OF OTHER ALPHABETS THAT READ AS A LATIN LETTER, each beside the
 * Latin letter it reads as, in its own case: capitals as the capitals they
 * look like, small letters as the small letters they look like.
 *
 * THIS IS A TABLE OF THIS FILE'S OWN, AND IT IS NOT THE WHOLE OF UNICODE'S.
 * Unicode publishes the full table of characters that can be confused
 * (Technical Standard 39); this repository carries no copy of it, and none
 * was added. What is here are the letters of the Cyrillic, Greek and
 * Armenian alphabets, and three of the Latin alphabet's own, that are drawn
 * as a Latin letter is: the ones a name is passed off with in practice. A
 * look-alike of an alphabet not here is not caught by this table, and the
 * record says so.
 */
const READS_AS_LATIN: ReadonlyMap<string, string> = new Map<string, string>([
  // Cyrillic capitals: А В Е К М Н О Р С Т У Х, and Ѕ І Ј Ү Һ Ӏ Ԛ Ԝ Ѵ.
  ['\u0410', 'A'], ['\u0412', 'B'], ['\u0415', 'E'], ['\u041A', 'K'], ['\u041C', 'M'], ['\u041D', 'H'],
  ['\u041E', 'O'], ['\u0420', 'P'], ['\u0421', 'C'], ['\u0422', 'T'], ['\u0423', 'Y'], ['\u0425', 'X'],
  ['\u0405', 'S'], ['\u0406', 'I'], ['\u0408', 'J'], ['\u04AE', 'Y'], ['\u04BA', 'h'], ['\u04C0', 'I'],
  ['\u051A', 'Q'], ['\u051C', 'W'], ['\u0474', 'V'],
  // Cyrillic small letters: а е о р с у х, and ѕ і ј ү һ ӏ ԁ ԛ ԝ ѵ.
  ['\u0430', 'a'], ['\u0435', 'e'], ['\u043E', 'o'], ['\u0440', 'p'], ['\u0441', 'c'], ['\u0443', 'y'],
  ['\u0445', 'x'], ['\u0455', 's'], ['\u0456', 'i'], ['\u0458', 'j'], ['\u04AF', 'y'], ['\u04BB', 'h'],
  ['\u04CF', 'l'], ['\u0501', 'd'], ['\u051B', 'q'], ['\u051D', 'w'], ['\u0475', 'v'],
  // Greek capitals: Α Β Ε Ζ Η Ι Κ Μ Ν Ο Ρ Τ Υ Χ.
  ['\u0391', 'A'], ['\u0392', 'B'], ['\u0395', 'E'], ['\u0396', 'Z'], ['\u0397', 'H'], ['\u0399', 'I'],
  ['\u039A', 'K'], ['\u039C', 'M'], ['\u039D', 'N'], ['\u039F', 'O'], ['\u03A1', 'P'], ['\u03A4', 'T'],
  ['\u03A5', 'Y'], ['\u03A7', 'X'],
  // Greek small letters: α γ ι κ ν ο ρ υ, and the yot.
  ['\u03B1', 'a'], ['\u03B3', 'y'], ['\u03B9', 'i'], ['\u03BA', 'k'], ['\u03BD', 'v'], ['\u03BF', 'o'],
  ['\u03C1', 'p'], ['\u03C5', 'u'], ['\u03F3', 'j'],
  // Armenian: Լ Ս Տ Օ, and զ հ ո ս ց օ.
  ['\u053C', 'L'], ['\u054D', 'U'], ['\u054F', 'S'], ['\u0555', 'O'],
  ['\u0566', 'q'], ['\u0570', 'h'], ['\u0578', 'n'], ['\u057D', 'u'], ['\u0581', 'g'], ['\u0585', 'o'],
  // The Latin alphabet's own: the dotless i, the alpha and the script g.
  ['\u0131', 'i'], ['\u0251', 'a'], ['\u0261', 'g'],
]);

/**
 * A NAME AS IT READS: as a person sees it (`walletNameSeen`), with each
 * letter of another alphabet that is drawn as a Latin letter taken as the
 * letter it reads as, and then the spaces and the case of letters set aside.
 */
export function walletNameReadsAs(name: string): string {
  return [...walletNameSeen(name).replace(/\s+/gu, '')]
    .map((letter) => READS_AS_LATIN.get(letter) ?? letter)
    .join('')
    .toLowerCase();
}

/**
 * MORE LETTERS OF OTHER ALPHABETS THAT ARE DRAWN AS A LATIN LETTER OR A DIGIT
 * IS (Spec AER360-ACTS-2; the reading of pull request 190 at `e6446fa4`,
 * finding 1), read beside the table above by `walletNameDrawnAs` and by
 * nothing else, so that what `walletNameReadsAs` took it takes unchanged.
 *
 * THE GREEK LUNATE SIGMA, which a page draws as a c and whose compatibility
 * form is a sigma: it is taken here on the name as it is kept and shown,
 * before any compatibility form is made one. A LETTER DRAWN AS A DIGIT: the
 * Cyrillic ze as 3 and be as 6. THE LISU ALPHABET, whose upright letters are
 * Latin capitals; its letters that are a Latin letter turned over are drawn
 * as no Latin letter and are not here. THE CAPITALS OF THE CHEROKEE
 * SYLLABARY that are drawn as a Latin letter or a digit is.
 *
 * THIS IS STILL A TABLE OF THIS FILE'S OWN, AND STILL NOT THE WHOLE OF
 * UNICODE'S (Technical Standard 39), of which the repository carries no copy.
 * What it cannot hold is answered another way: see `walletNameMixedWithLatin`.
 */
const ALSO_DRAWN_AS_LATIN: ReadonlyMap<string, string> = new Map<string, string>([
  // Greek: the lunate sigma ϲ Ϲ, and the capital yot Ϳ beside the small one above.
  ['\u03F2', 'c'], ['\u03F9', 'C'], ['\u037F', 'J'],
  // Cyrillic: З as the digit 3 and б as the digit 6; г as r, Ь as b, and the Abkhasian che ҽ as e.
  ['\u0417', '3'], ['\u0431', '6'], ['\u0433', 'r'], ['\u042C', 'b'], ['\u04BD', 'e'],
  // Lisu, the letters that stand upright: ꓐ ꓑ ꓓ ꓔ ꓖ ꓗ ꓙ ꓚ ꓜ ꓝ ꓟ ꓠ ꓡ ꓢ ꓣ ꓦ ꓧ ꓪ ꓫ ꓬ ꓮ ꓰ ꓲ ꓳ ꓴ.
  ['\uA4D0', 'B'], ['\uA4D1', 'P'], ['\uA4D3', 'D'], ['\uA4D4', 'T'], ['\uA4D6', 'G'], ['\uA4D7', 'K'], ['\uA4D9', 'J'],
  ['\uA4DA', 'C'], ['\uA4DC', 'Z'], ['\uA4DD', 'F'], ['\uA4DF', 'M'], ['\uA4E0', 'N'], ['\uA4E1', 'L'], ['\uA4E2', 'S'],
  ['\uA4E3', 'R'], ['\uA4E6', 'V'], ['\uA4E7', 'H'], ['\uA4EA', 'W'], ['\uA4EB', 'X'], ['\uA4EC', 'Y'], ['\uA4EE', 'A'],
  ['\uA4F0', 'E'], ['\uA4F2', 'I'], ['\uA4F3', 'O'], ['\uA4F4', 'U'],
  // Cherokee capitals: Ꭰ Ꭱ Ꭲ Ꭵ Ꭺ Ꭻ Ꭼ Ꮃ Ꮇ Ꮋ Ꮐ Ꮒ Ꮓ Ꮞ Ꮟ Ꮢ Ꮤ Ꮥ Ꮩ Ꮪ Ꮮ Ꮯ Ꮲ Ꮶ Ꮷ Ꮾ Ᏻ Ᏼ.
  ['\u13A0', 'D'], ['\u13A1', 'R'], ['\u13A2', 'T'], ['\u13A5', 'i'], ['\u13AA', 'A'], ['\u13AB', 'J'], ['\u13AC', 'E'],
  ['\u13B3', 'W'], ['\u13B7', 'M'], ['\u13BB', 'H'], ['\u13C0', 'G'], ['\u13C2', 'h'], ['\u13C3', 'Z'], ['\u13CE', '4'],
  ['\u13CF', 'b'], ['\u13D2', 'R'], ['\u13D4', 'W'], ['\u13D5', 'S'], ['\u13D9', 'V'], ['\u13DA', 'S'], ['\u13DE', 'L'],
  ['\u13DF', 'C'], ['\u13E2', 'P'], ['\u13E6', 'K'], ['\u13E7', 'd'], ['\u13EE', '6'], ['\u13F3', 'G'], ['\u13F4', 'B'],
]);

/**
 * THE CHARACTERS OF ONE ALPHABET THAT ARE DRAWN ALIKE: a capital I, the digit
 * 1 and an upright stroke as a small l; the digit 0 as a capital O; a small m
 * as r and n together; and the long s as the f it is drawn as. EACH IS ALIKE
 * ONLY IN THE CASE IT STANDS IN: a capital I is drawn as a small l and as no
 * capital L, and the digit 0 as a capital O and as no small o. So this table
 * is read only where the case of letters is kept.
 */
const DRAWN_ALIKE_IN_ONE_ALPHABET: ReadonlyMap<string, string> = new Map<string, string>([
  ['I', 'l'], ['1', 'l'], ['|', 'l'], ['0', 'O'], ['m', 'rn'], ['\u017F', 'f'],
]);

/** A text with each of its characters taken as the table says it is drawn, and every other left as it is. */
const drawnBy = (text: string, table: ReadonlyMap<string, string>): string => [...text].map((point) => table.get(point) ?? point).join('');

/** Every letter of another alphabet this file takes for a Latin letter or a digit, in its own case. */
const DRAWN_ACROSS_ALPHABETS: ReadonlyMap<string, string> = new Map<string, string>([...READS_AS_LATIN, ...ALSO_DRAWN_AS_LATIN]);

/** The same, and the characters of one alphabet that are drawn alike; a letter of another alphabet drawn as one of those is taken all the way. */
const DRAWN_EXACTLY: ReadonlyMap<string, string> = new Map<string, string>([
  ...[...DRAWN_ACROSS_ALPHABETS].map(([from, to]): [string, string] => [from, drawnBy(to, DRAWN_ALIKE_IN_ONE_ALPHABET)]),
  ...DRAWN_ALIKE_IN_ONE_ALPHABET,
]);

/**
 * A NAME AS IT IS DRAWN (Spec AER360-ACTS-2; the reading of pull request 190
 * at `e6446fa4`, finding 1). `walletNameReadsAs` reads its table on the
 * compatibility form of a name, composed. That form is not what a page
 * shows: it turns the lunate sigma, which is drawn as a c, into a sigma; and
 * a look-alike letter that carries an accent is one code point there, with
 * no entry of its own. So here the tables are read ON THE NAME AS IT IS KEPT
 * AND SHOWN, taken apart into its letters and their marks:
 *
 *   what is not shown is taken out;
 *   each letter is parted from its marks (the canonical decomposition, which
 *   changes nothing of how a letter is drawn), and each is taken as the
 *   table says it is drawn;
 *   compatibility forms are then made one, and the table is read again, for
 *   the letters that only stand once that is done (a mathematical alpha is
 *   no Greek letter until then);
 *   the marks that stand on nothing are taken out, the spaces are set aside,
 *   and each letter is put back together with its marks: an accent that is
 *   shown is kept, on whatever letter it stands.
 *
 * WITH THE CASE OF LETTERS KEPT, the characters of one alphabet that are
 * drawn alike are taken too, since they are alike only as they stand. WITH
 * THE CASE SET ASIDE, only the letters of other alphabets are, each in its
 * own case, and the case is then set aside as the rule of case does.
 */
export function walletNameDrawnAs(name: string, caseOfLetters: 'kept' | 'set aside' = 'kept'): string {
  const table = caseOfLetters === 'kept' ? DRAWN_EXACTLY : DRAWN_ACROSS_ALPHABETS;
  const shown = drawnBy(name.replace(NOT_SHOWN, '').normalize('NFD'), table);
  const madeOne = drawnBy(shown.normalize('NFKD').replace(NOT_SHOWN, ''), table);
  const drawn = madeOne.replace(MARK_ON_NOTHING, '$1').replace(/\s+/gu, '');
  return (caseOfLetters === 'kept' ? drawn : drawn.toLowerCase()).normalize('NFC');
}

/** What two names that are one name differ by, in three words; see `walletNamesAreOneBy`. */
export type WalletNamesOneBy = 'case and spaces' | 'another alphabet' | 'one alphabet';

/**
 * WHETHER TWO NAMES ARE ONE NAME TO A PERSON READING A LIST, AND BY WHAT, or
 * null where they are two. Each question is asked in turn, because none
 * holds another:
 *
 *   `case and spaces`: they are one with the case of letters and the spaces
 *   set aside (`walletNameFolded`, the rule as it first stood);
 *
 *   `another alphabet`: they read alike (`walletNameReadsAs`, as it stood),
 *   or are drawn alike with the case of letters set aside
 *   (`walletNameDrawnAs`): they differ only by what is not shown, or by
 *   letters of another alphabet that look the same;
 *
 *   `one alphabet`: they are drawn alike exactly as they stand, and differ
 *   besides by characters of one alphabet that are drawn alike.
 *
 * NOTHING THAT WAS ONE NAME IS TWO BY THIS: the first two questions as they
 * stood are still asked, and the others only add to them.
 */
export function walletNamesAreOneBy(a: string, b: string): WalletNamesOneBy | null {
  if (walletNameFolded(a) === walletNameFolded(b)) return 'case and spaces';
  if (walletNameReadsAs(a) === walletNameReadsAs(b) || walletNameDrawnAs(a, 'set aside') === walletNameDrawnAs(b, 'set aside')) return 'another alphabet';
  if (walletNameDrawnAs(a) === walletNameDrawnAs(b)) return 'one alphabet';
  return null;
}

/**
 * WHETHER TWO NAMES ARE ONE NAME TO A PERSON READING A LIST: where they are
 * one with the case of letters and the spaces set aside (`walletNameFolded`,
 * the rule as it stood), OR where they read alike (`walletNameReadsAs`): they
 * differ only by what is not shown, or by letters of another alphabet that
 * look the same; OR where they are drawn alike (`walletNameDrawnAs`). Each is
 * asked, because none holds another: two names of one alphabet that differ by
 * case alone are one by the first, whatever their letters look like, and a
 * name passed off with a look-alike letter is one by the others.
 */
export function walletNamesAreOne(a: string, b: string): boolean {
  return walletNamesAreOneBy(a, b) !== null;
}

/**
 * THE ALPHABETS WHOSE LETTERS ARE, MANY OF THEM, DRAWN AS LATIN LETTERS ARE,
 * each with the words a refusal names it by (Spec AER360-ACTS-2; the reading
 * of pull request 190 at `e6446fa4`, finding 1). The tables above hold the
 * look-alike letters this file knows, and no table of this file's is the
 * whole of Unicode's. So a name that carries Latin letters and, beside them,
 * a letter of one of these is not left to the tables: see
 * `walletNameMixedWithLatin`.
 *
 * NO NAME IS HELD TO ONE ALPHABET BY THIS. A name wholly of one of these is
 * a name; and so is a name of Latin letters beside a writing that is not
 * here, as Japanese, Chinese and Korean names are written every day.
 */
const ALPHABETS_DRAWN_AS_LATIN: ReadonlyArray<readonly [RegExp, string]> = [
  [/(?=\p{Script=Cyrillic})\p{L}/u, 'the Cyrillic alphabet'],
  [/(?=\p{Script=Greek})\p{L}/u, 'the Greek alphabet'],
  [/(?=\p{Script=Coptic})\p{L}/u, 'the Coptic alphabet'],
  [/(?=\p{Script=Armenian})\p{L}/u, 'the Armenian alphabet'],
  [/(?=\p{Script=Cherokee})\p{L}/u, 'the Cherokee syllabary'],
  [/(?=\p{Script=Lisu})\p{L}/u, 'the Lisu alphabet'],
  [/(?=\p{Script=Canadian_Aboriginal})\p{L}/u, 'the Canadian Aboriginal syllabics'],
  [/(?=\p{Script=Deseret})\p{L}/u, 'the Deseret alphabet'],
  [/(?=\p{Script=Osage})\p{L}/u, 'the Osage alphabet'],
  [/(?=\p{Script=Old_Italic})\p{L}/u, 'the Old Italic alphabets'],
  [/(?=\p{Script=Gothic})\p{L}/u, 'the Gothic alphabet'],
  [/(?=\p{Script=Runic})\p{L}/u, 'the runic alphabets'],
  [/(?=\p{Script=Tifinagh})\p{L}/u, 'the Tifinagh alphabet'],
];

const A_LETTER = /\p{L}/u;
const OF_NO_ALPHABET = /\p{Script=Common}/u;
const A_LATIN_LETTER = /(?=\p{Script=Latin})\p{L}/u;

/**
 * WHETHER A NAME CARRIES LATIN LETTERS AND, BESIDE THEM, LETTERS OF AN
 * ALPHABET WHOSE LETTERS ARE DRAWN AS LATIN LETTERS ARE: the words of that
 * alphabet, or null. It is asked of the name's letters as they are kept; a
 * letter that is of no alphabet of its own (a mathematical letter, the micro
 * sign) is of the alphabet it is a form of. Digits, signs and marks are of
 * no alphabet, and a name is never held to one by them.
 *
 * WHY: such a name is how one wallet's name is passed off as another's, one
 * letter in the place of the Latin letter it looks like. The tables above
 * take the look-alikes this file knows; where the name reads as another
 * wallet's by them, it is refused as that, naming the wallet. Where it does
 * not, AER 360 DOES NOT KNOW that it reads as no other's, because it does
 * not hold the whole list, and it says so and refuses
 * (`walletNameMixesAlphabetsSentence`).
 */
export function walletNameMixedWithLatin(name: string): string | null {
  const letters = [...name]
    .filter((point) => A_LETTER.test(point))
    .map((point) => (OF_NO_ALPHABET.test(point) ? point.normalize('NFKD') : point))
    .join('');
  if (!A_LATIN_LETTER.test(letters)) return null;
  return ALPHABETS_DRAWN_AS_LATIN.find(([letterOfIt]) => letterOfIt.test(letters))?.[1] ?? null;
}

/** A name as it is kept: the spaces at its ends taken off, and each run of spaces inside it made one. */
export function walletNameKept(raw: string): string {
  return raw.trim().replace(/\s+/gu, ' ');
}

/** The controls and labels of a wallet's name. */
export const WALLET_NAME = Object.freeze({
  heading: 'Names and labels',
  control: 'Rename',
  field: 'New name',
  ask: 'Ask for this name',
  history: 'Every name this wallet has carried',
  numberNeverChanges: 'A wallet’s number never changes.',
});

/** What a rename asks, in one sentence. */
export function walletRenameAsks(args: { walletNumber: string; from: string; to: string }): string {
  return `Wallet ${args.walletNumber}, shown as “${args.from}”, to be renamed “${args.to}”.`;
}

/** What a rename did, once carried out. */
export function walletRenamedSaid(args: { walletNumber: string; from: string; to: string }): string {
  return `Wallet ${args.walletNumber} is now shown as “${args.to}” (it was “${args.from}”). Its number is unchanged, and every record that wrote the earlier name keeps the name it wrote.`;
}

/** The refusal of a name another wallet already shows: it names the wallet that carries it. */
export function walletNameTakenSentence(args: { name: string; carriedByNumber: string; carriedByName: string }): string {
  return (
    `The name “${args.name}” was refused: wallet ${args.carriedByNumber} of this estate already shows “${args.carriedByName}”, ` +
    'and with the case of letters and the spaces set aside the two are one name. Nothing was changed. Choose a name no other wallet of the estate shows.'
  );
}

/**
 * The refusal of a name that reads as a name another wallet already shows,
 * where the two are not one by case and spaces alone: it names the wallet
 * that carries it, and says what the two differ by.
 */
export function walletNameReadsAsSentence(args: { name: string; carriedByNumber: string; carriedByName: string }): string {
  return (
    `The name “${args.name}” was refused: wallet ${args.carriedByNumber} of this estate already shows “${args.carriedByName}”, ` +
    'and the two read as one name: they differ only by characters that are not shown, or by letters of another alphabet that look the same. ' +
    'Nothing was changed. Choose a name no other wallet of the estate shows.'
  );
}

/**
 * The refusal of a name that is drawn as a name another wallet already
 * shows, where the two differ by characters of one alphabet that are drawn
 * alike (Spec AER360-ACTS-2): it names the wallet that carries it, and says
 * each thing two such names may differ by, since they may differ by all
 * three at once.
 */
export function walletNameDrawnAlikeSentence(args: { name: string; carriedByNumber: string; carriedByName: string }): string {
  return (
    `The name “${args.name}” was refused: wallet ${args.carriedByNumber} of this estate already shows “${args.carriedByName}”, ` +
    'and the two read as one name: they differ only by characters that are not shown, by letters of another alphabet that look the same, ' +
    'or by characters of one alphabet that are drawn alike, such as a capital I beside a small l or the digit 1, the letter O beside the digit 0, or r and n together beside m. ' +
    'Nothing was changed. Choose a name no other wallet of the estate shows.'
  );
}

/**
 * The refusal of a name that carries Latin letters and, beside them, letters
 * of an alphabet whose letters are drawn as Latin letters are, where it
 * reads as no other wallet's name that AER 360 can tell (Spec AER360-ACTS-2).
 * It names the alphabet, SAYS THAT AER 360 DOES NOT KNOW, and says what to
 * do. `alphabet` is the words `walletNameMixedWithLatin` answered.
 */
export function walletNameMixesAlphabetsSentence(args: { name: string; alphabet: string }): string {
  return (
    `The name “${args.name}” was refused: it carries Latin letters and letters of ${args.alphabet} together. ` +
    `Some letters of ${args.alphabet} are drawn as Latin letters are, and AER 360 does not hold the whole list of them, ` +
    'so it does not know whether such a name could pass for another wallet’s. Nothing was changed. Write the name in one of the two.'
  );
}

/** The refusal of a name that is the wallet's own already. */
export function walletNameUnchangedSentence(args: { walletNumber: string; name: string }): string {
  return `Wallet ${args.walletNumber} already shows “${args.name}”, so there is nothing to change. Nothing was asked.`;
}

/** The refusals of a name that is not one a wallet may carry. */
export const WALLET_NAME_REFUSALS = Object.freeze({
  empty: 'A wallet’s name is asked. Nothing was changed.',
  tooLong: (max: number, length: number): string => `A wallet’s name is at most ${max} characters; this one is ${length}. Nothing was changed.`,
  unprintable: 'A wallet’s name is printable text with no control characters, and carries at least one letter or digit. Nothing was changed.',
});

/** Where a wallet's first name came from, on the list of every name it has carried. */
export const WALLET_FIRST_NAME_SAID = 'The name this wallet was created or reported with. Nobody agreed it: it was not a change.';

/** One name a wallet has carried, as its page shows it. */
export interface WalletNameCarriedView {
  name: string;
  /** From when it was shown. */
  from: string;
  /** Until when; null for the name it shows now. */
  until: string | null;
  /** Who asked for it; null for the name the wallet was created or reported with. */
  askedBy: string | null;
  agreed: EstateActAgreementView[];
  approvalsRequired: number | null;
}

/* ─── a wallet's labels ──────────────────────────────────────────────────── */

/**
 * NO RULE READS A LABEL. Said on the page beside the labels and in the
 * manual, in these words.
 */
export const LABELS_READ_BY_NO_RULE =
  'A label is a short word the estate puts on a wallet to find it and sort it. No rule reads a label: no payment, no sight, no limit and no count is ever judged by one.';

/** The controls and labels of a wallet's labels. */
export const WALLET_LABELS = Object.freeze({
  heading: 'Labels',
  control: 'Change labels',
  field: 'Labels, separated by commas',
  ask: 'Ask for these labels',
  none: 'No labels',
});

/** How two labels are compared: as two names are. */
export function walletLabelFolded(label: string): string {
  return walletNameFolded(label);
}

function labelsListed(labels: readonly string[]): string {
  return labels.length === 0 ? 'none' : labels.map((l) => `“${l}”`).join(', ');
}

/** What a change of labels asks, in one sentence: what is put on and what is taken off. */
export function walletLabelsAsks(args: { walletNumber: string; name: string; putOn: readonly string[]; takenOff: readonly string[] }): string {
  const parts = [
    ...(args.putOn.length > 0 ? [`put on ${labelsListed(args.putOn)}`] : []),
    ...(args.takenOff.length > 0 ? [`taken off ${labelsListed(args.takenOff)}`] : []),
  ];
  return `The labels of wallet ${args.walletNumber}, “${args.name}”, to be changed: ${parts.join('; ')}.`;
}

/** What a change of labels did, once carried out. */
export function walletLabelsChangedSaid(args: { walletNumber: string; labels: readonly string[] }): string {
  return `The labels of wallet ${args.walletNumber} are now: ${labelsListed(args.labels)}. No rule reads a label.`;
}

/** The refusals of labels that are not labels a wallet may carry. */
export const WALLET_LABELS_REFUSALS = Object.freeze({
  unchanged: 'These are the labels this wallet already carries, so there is nothing to change. Nothing was asked.',
  tooLong: (max: number, label: string): string => `A label is at most ${max} characters; “${label.slice(0, 20)}…” is longer. Nothing was changed.`,
  tooMany: (max: number, count: number): string => `A wallet carries at most ${max} labels; ${count} were asked. Nothing was changed.`,
  unprintable: 'A label is printable text with no control characters, and carries at least one letter or digit. Nothing was changed.',
  twice: (label: string): string => `The label “${label}” was given twice. Nothing was changed.`,
});

/* ─── what the Wallets pages read ────────────────────────────────────────── */

/** One wallet, as the estate named and labelled it. */
export interface WalletActsWalletView {
  walletId: string;
  walletNumber: string;
  /** The name the wallet shows. */
  name: string;
  labels: string[];
  /** Every name it has carried, oldest first, the one it shows now last. */
  names: WalletNameCarriedView[];
  /** The changes that wait for it. */
  waiting: EstateActChangeView[];
  /** How it stands archived; null for a wallet that is not. */
  archived: WalletArchivedView | null;
  /** Why this wallet is never archived, in one sentence, where it is the funding wallet; null otherwise. */
  neverArchived: string | null;
}

/** What the Wallets page reads of names and labels: the wallets in the reader's sight, and the count before any press. */
export interface WalletActsView {
  wallets: WalletActsWalletView[];
  /** How many people a name or a change of labels takes. */
  nameCount: EstateActCountView;
  labelsRule: string;
  /** How many people archiving a wallet, or bringing one back, takes. */
  archiveCount: EstateActCountView;
}

/* ─── a wallet archived, and brought back ────────────────────────────────── */

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

/**
 * A MOMENT, SAID IN UTC, the same on every machine: "18 December 2026 at
 * 03:04 UTC". For a sentence the server composes, which is read by somebody
 * who may be anywhere; a page says a time in its reader's own clock.
 */
export function momentInUtcSaid(iso: string): string {
  const at = new Date(iso);
  if (Number.isNaN(at.getTime())) return iso;
  const two = (n: number): string => String(n).padStart(2, '0');
  return `${at.getUTCDate()} ${MONTHS[at.getUTCMonth()]} ${at.getUTCFullYear()} at ${two(at.getUTCHours())}:${two(at.getUTCMinutes())} UTC`;
}

/**
 * WHAT ARCHIVED MEANS, in the words the page and the manual say: kept and no
 * longer used; still receiving, still read, still counted.
 */
export const ARCHIVED_MEANS =
  'An archived wallet is kept in the record and no longer used. Nothing is paid from it: no new payment run names it, and a payment of a run already made is refused before anything is signed. ' +
  'Nothing of it is hidden or lost: its history, its runs and its key stay; money can still arrive at it; its balances go on being read; the close goes on counting it; and no total leaves it out. ' +
  'It can be brought back by the same agreed change, and then pays as before.';

/**
 * WHOSE RULE IT IS, in plain words: this estate's own AER 360 holds it, and
 * nothing else is told. Said in the record, in the manual and at the head of
 * the pull request.
 */
export const ARCHIVED_IS_THIS_ESTATES_RULE =
  'This rule is held by this estate’s AER 360 and by nothing else. AER 360 itself refuses to sign a payment from an archived wallet, each time one is asked for. ' +
  'Nothing outside AER 360 is told that the wallet is archived, and the wallet’s key and everything recorded of it outside AER 360 stand exactly as they stood.';

/** The controls and labels of archiving. */
export const WALLET_ARCHIVE = Object.freeze({
  heading: 'Archived',
  control: 'Archive',
  ask: 'Ask for this wallet to be archived',
  returnControl: 'Bring back',
  askReturn: 'Ask for this wallet to be brought back',
  leavesHeading: 'What archiving this wallet leaves',
  none: 'No wallet is archived.',
});

/** What an archiving asks, in one sentence. */
export function walletArchiveAsks(args: { walletNumber: string; name: string }): string {
  return `Wallet ${args.walletNumber}, “${args.name}”, to be archived: kept in the record and no longer used.`;
}

/** What a return asks, in one sentence. */
export function walletReturnAsks(args: { walletNumber: string; name: string }): string {
  return `Wallet ${args.walletNumber}, “${args.name}”, to be brought back from the archive, to pay as before.`;
}

/** What an archiving did, once carried out. */
export function walletArchivedSaid(args: { walletNumber: string; name: string }): string {
  return `Wallet ${args.walletNumber}, “${args.name}”, is archived: kept in the record and no longer used. Nothing is paid from it. Money can still arrive at it, its balances are still read, and it is still counted in every total.`;
}

/** What a return did, once carried out. */
export function walletReturnedSaid(args: { walletNumber: string; name: string }): string {
  return `Wallet ${args.walletNumber}, “${args.name}”, is brought back from the archive and pays as before.`;
}

/** How a wallet that stands archived is shown: since when, who asked and who agreed. */
export function walletStandsArchivedSaid(args: { since: string; askedBy: string; agreedBy: readonly string[] }): string {
  return `Archived since ${args.since}. Asked by ${args.askedBy}; agreed by ${namesListed(args.agreedBy)}.`;
}

/** Where a refusal was met: the four places a payment is judged, and the making of an agent's wallet. */
export const ARCHIVED_DOORS = ['review', 'creation', 'payment', 'release', 'agent'] as const;
export type ArchivedDoor = (typeof ARCHIVED_DOORS)[number];

const ARCHIVED_DOOR_SAID: Readonly<Record<ArchivedDoor, string>> = Object.freeze({
  review: 'so no payment run can leave it, and this one was not reviewed further',
  creation: 'so no new payment run names it, and none was created',
  payment: 'so this payment was refused before anything was built or signed',
  release: 'so this held payment was not released, and nothing more was signed',
  agent: 'so no agent’s wallet is made beneath it, and none was',
});

/**
 * THE REFUSAL OF A PAYMENT FROM AN ARCHIVED WALLET, in one sentence: that the
 * wallet is archived, since when, and who can bring it back and how. It says
 * whose refusal it is: AER 360's own.
 */
export function walletArchivedSentence(args: { walletNumber: string; name: string; since: string; door: ArchivedDoor; question: string }): string {
  // eslint-disable-next-line security/detect-object-injection -- `door` is a key of the frozen table, by its type.
  const met = ARCHIVED_DOOR_SAID[args.door];
  return (
    `Wallet ${args.walletNumber}, “${args.name}”, is archived since ${momentInUtcSaid(args.since)}, ${met}. AER 360 itself holds this rule. ` +
    `It can be brought back on the Wallets page, under Archived: a person who may prepare or sign that change asks, and it takes the agreement your charter set for ${estateActQuestionSaid(args.question).replace(/^how many people must agree to /, '')}.`
  );
}

/** What stands in the way of an archiving, each said as what it is. */
export const WALLET_ARCHIVE_REFUSALS = Object.freeze({
  funding: (walletNumber: string): string =>
    `Wallet ${walletNumber} is the funding wallet: the wallet every payment run that names none leaves from. The funding wallet is never archived. Nothing was changed.`,
  already: (walletNumber: string, since: string): string => `Wallet ${walletNumber} is archived already, since ${momentInUtcSaid(since)}. Nothing was changed.`,
  notArchived: (walletNumber: string): string => `Wallet ${walletNumber} is not archived, so there is nothing to bring back. Nothing was changed.`,
  runsInTheWay: (walletNumber: string, runs: ReadonlyArray<{ reference: string }>): string =>
    `Wallet ${walletNumber} cannot be archived yet: ${runs.length === 1 ? 'a payment run that leaves from it has' : `${runs.length} payment runs that leave from it have`} begun to be paid and ${runs.length === 1 ? 'has' : 'have'} not ended (${runs.map((r) => r.reference).join(', ')}). ` +
    'Archive it once what was begun has ended. Nothing was changed.',
});

/** One balance last read of a wallet, with the moment it was read. */
export interface WalletBalanceReadView {
  asset: string;
  chain: string;
  amountMinor: string;
  readAt: string;
}

/** A payment run that leaves from a wallet, as archiving names it. */
export interface WalletRunNamedView {
  reference: string;
  status: string;
}

/**
 * WHAT ARCHIVING A WALLET LEAVES, named before it is agreed: the balances
 * last read with the moment of each, or that they are not known; the client
 * seated on it; the agents' wallets beneath it; the runs it will undo; and
 * what stands in the way, where anything does.
 */
export interface WalletArchiveLeavesView {
  walletId: string;
  walletNumber: string;
  name: string;
  /** Null where no balance of it has been read: not known, and not zero. */
  balances: WalletBalanceReadView[] | null;
  /** The client seated on it, by the name the record holds; null where none is. */
  client: string | null;
  /** The agents whose own wallets were made beneath it. */
  agents: Array<{ name: string; network: string | null }>;
  /** The runs that leave from it and have not begun to be paid: none of their payments will be signed. */
  runsUndone: WalletRunNamedView[];
  /** The runs that have begun to be paid and have not ended: archiving is refused while one stands. */
  runsInTheWay: WalletRunNamedView[];
  /** Each of the above, in one sentence, in order. */
  said: string[];
  /** Why it cannot be archived now, or null. */
  refused: string | null;
}

/** The sentences of what archiving leaves, in order. Money is said as it was read and is never moved. */
export function walletArchiveLeavesSaid(leaves: Pick<WalletArchiveLeavesView, 'balances' | 'client' | 'agents' | 'runsUndone'>): string[] {
  const balances =
    leaves.balances === null
      ? 'What this wallet holds is not known: no balance of it has been read. Archiving moves no money either way.'
      : leaves.balances.length === 0
        ? 'The last reading of this wallet found nothing in it.'
        : `What this wallet held when last read stays in it, and archiving moves none of it: ${leaves.balances
            .map((b) => `${b.amountMinor} of ${b.asset} on ${b.chain}, in its smallest units, read ${momentInUtcSaid(b.readAt)}`)
            .join('; ')}.`;
  const client = leaves.client === null ? 'No client is seated on this wallet.' : `${leaves.client} is seated on this wallet as its client. The seat stands; while the wallet is archived there is no payment for them to sign.`;
  const agents =
    leaves.agents.length === 0
      ? 'No agent’s wallet was made beneath this wallet.'
      : `${leaves.agents.length === 1 ? 'One agent’s wallet was' : `${leaves.agents.length} agents’ wallets were`} made beneath it (${leaves.agents.map((a) => a.name).join(', ')}). ` +
        'An agent’s wallet is the agent’s own, signed for under the agent’s own credential and not by AER 360’s people: archiving this wallet does not stop an agent paying from its own wallet. To stop an agent, remove the agent on the Agents page.';
  const runs =
    leaves.runsUndone.length === 0
      ? 'No payment run that leaves from this wallet is waiting.'
      : `Archiving undoes ${leaves.runsUndone.length === 1 ? 'this payment run, which leaves' : 'these payment runs, which leave'} from this wallet and ${leaves.runsUndone.length === 1 ? 'has' : 'have'} not begun to be paid: ` +
        `${leaves.runsUndone.map((r) => `${r.reference} (${r.status.replace(/_/g, ' ')})`).join(', ')}. No payment of ${leaves.runsUndone.length === 1 ? 'it' : 'them'} will be signed while the wallet is archived.`;
  return [balances, client, agents, runs];
}

/** A wallet that stands archived, as its page shows it under the heading Archived. */
export interface WalletArchivedView {
  since: string;
  askedBy: string;
  agreed: EstateActAgreementView[];
  /** The one sentence of it, with the moment in UTC. */
  said: string;
}

/* ─── the refusals of a change's own roads ───────────────────────────────── */

/** A second asking while one of its kind waits for the same thing: it names who asked. */
export function estateActAlreadyWaitingSentence(args: { asks: string; askedBy: string }): string {
  return `A change of this kind is already waiting on agreement, so this press added nothing. ${args.asks} Asked by ${args.askedBy}. Agree to it, or withdraw it and ask again.`;
}

/* ─── a passkey removed ──────────────────────────────────────────────────── */

/**
 * WHAT REMOVING A PASSKEY IS AND IS NOT, in the words the page and the manual
 * say. It removes one passkey of one person; it removes nobody from the
 * estate and takes no seat away; and a removed passkey is not brought back.
 */
export const PASSKEY_REMOVAL_MEANS =
  'Removing a passkey removes one passkey of one person. From that moment it signs nothing here: no sign-in, no approval and no signature. ' +
  'It removes nobody from the estate and takes no seat away: those are changed by their own roads. A removed passkey is never brought back: a person who needs a passkey is invited again.';

/** Said before the change is agreed: whose sessions are ended, and why all of them. */
export const PASSKEY_REMOVAL_ENDS_SESSIONS =
  'When the removal is carried out, every session of this person in this estate is ended at once, whichever of their passkeys made it: a session does not record which passkey made it. They sign in again with a passkey that stands.';

/**
 * Said before the change is agreed, where the person granted Claude
 * connections that still stand: that they are ended with the sessions, and
 * why all of them (the security reading of pull request 190, finding 8). A
 * connection is granted at a consent screen under a person's passkey and
 * records the person, never the passkey, as a session does.
 */
export function passkeyRemovalEndsConnectionsSaid(standing: number): string {
  const one = standing === 1;
  return (
    `${one ? 'The 1 Claude connection this person granted that still stands is' : `The ${standing} Claude connections this person granted that still stand are`} ended at the same moment, ` +
    `whichever of their passkeys granted ${one ? 'it' : 'them'}: a connection does not record which passkey granted it. ` +
    `Claude can no longer read or act through ${one ? 'it' : 'them'}. A person who may grant a connection grants it again.`
  );
}

/** The controls and labels of a passkey's removal. */
export const PASSKEY_REMOVAL = Object.freeze({
  heading: 'Passkeys',
  control: 'Remove',
  ask: 'Ask for this passkey to be removed',
  leavesHeading: 'What removing this passkey leaves',
  neverUsed: 'never used',
});

/** How a passkey is named: its label, when it was registered and when it was last used. */
export function passkeyNamedSaid(args: { label: string; registeredAt: string; lastUsedAt: string | null }): string {
  return `“${args.label}”, registered ${momentInUtcSaid(args.registeredAt)}, last used ${args.lastUsedAt ? momentInUtcSaid(args.lastUsedAt) : 'never'}`;
}

/** What a removal asks, in one sentence. */
export function passkeyRemovalAsks(args: { person: string; label: string; registeredAt: string; lastUsedAt: string | null }): string {
  return `The passkey of ${args.person}, ${passkeyNamedSaid(args)}, to be removed.`;
}

/** What a removal did, once carried out. */
export function passkeyRemovedSaid(args: { person: string; label: string; sessionsEnded: number; connectionsEnded?: number }): string {
  const connections = args.connectionsEnded ?? 0;
  return (
    `The passkey “${args.label}” of ${args.person} is removed and signs nothing here from this moment. ` +
    `${args.sessionsEnded === 0 ? 'No session of theirs was open.' : `${args.sessionsEnded === 1 ? '1 session of theirs was' : `${args.sessionsEnded} sessions of theirs were`} ended.`} ` +
    // Said only where there was one to end (the security reading of pull request 190, finding 8).
    `${connections === 0 ? '' : `${connections === 1 ? '1 Claude connection they granted was' : `${connections} Claude connections they granted were`} ended. `}` +
    'Nobody was removed from the estate and no seat was taken away.'
  );
}

/**
 * THE REFUSAL OF A REMOVED PASSKEY, at the sign-in, at every step-up, at
 * every approval and every signature: that this passkey was removed, when,
 * and whom to ask.
 */
export function passkeyRemovedSentence(args: { label: string; removedAt: string }): string {
  return (
    `This passkey (“${args.label}”) was removed from this estate on ${momentInUtcSaid(args.removedAt)}, so it signs nothing here: no sign-in, no approval and no signature. Nothing was signed. ` +
    'A removed passkey is not brought back. To be given a new one, ask a person of your estate who invites people to invite you again.'
  );
}

/** How a removed passkey is shown: when, who asked and who agreed. */
export function passkeyStandsRemovedSaid(args: { at: string; askedBy: string; agreedBy: readonly string[] }): string {
  return `Removed ${momentInUtcSaid(args.at)}. Asked by ${args.askedBy}; agreed by ${namesListed(args.agreedBy)}.`;
}

/** What stands in the way of a removal, each said as what it is. */
export const PASSKEY_REMOVAL_REFUSALS = Object.freeze({
  already: (label: string, at: string): string => `The passkey “${label}” was removed already, on ${momentInUtcSaid(at)}. Nothing was changed.`,
  /** The removal would leave a count of the charter that cannot be met: it names the question and the count. */
  countUnmet: (args: { person: string; question: string; count: number; able: number; of: string }): string =>
    `This passkey is the last one ${args.person} holds, and without it they can sign nothing. Removing it would leave ${peopleCounted(args.able)} able to sign ${args.of}, ` +
    `and your charter asks ${peopleCounted(args.count)} for it: its answer to ${estateActQuestionSaid(args.question)}. A removal never leaves a count of the charter that cannot be met, so it was refused and nothing was changed. ` +
    'Have another person invited and seated first, or change that answer of the charter.',
});

/** What the counts a removal is held to are of, in words, by the charter's question. */
export const PASSKEY_COUNT_OF: Readonly<Record<string, string>> = Object.freeze({
  C10: 'a payment run’s release',
  WQ: 'a payment run’s release',
  C12: 'a change of the rules',
  C12B: 'a change of the money rules',
  C12C: 'a change of who the people are',
  C12D: 'a change of the approved lists',
});

/** One seat a person holds, as a removal names it. */
export interface PersonSeatView {
  /** approver | roster | principal | client */
  kind: string;
  said: string;
}

/**
 * WHAT REMOVING A PASSKEY LEAVES, named before it is agreed: whether the
 * person holds another passkey or will have none; each seat the person
 * holds; what cannot be signed without them; whose sessions end; and what
 * stands in the way, where anything does.
 */
export interface PasskeyRemovalLeavesView {
  passkeyId: string;
  person: string;
  label: string;
  /** How many other passkeys of the person stand. */
  otherPasskeys: number;
  seats: PersonSeatView[];
  /** Each of the above, in one sentence, in order. */
  said: string[];
  /** Why it cannot be removed now, or null. */
  refused: string | null;
}

/** The sentences of what a removal leaves, in order. */
export function passkeyRemovalLeavesSaid(args: { person: string; otherPasskeys: number; seats: readonly PersonSeatView[]; connections?: number }): string[] {
  const others =
    args.otherPasskeys > 0
      ? `${args.person} holds ${args.otherPasskeys === 1 ? '1 other passkey' : `${args.otherPasskeys} other passkeys`} that ${args.otherPasskeys === 1 ? 'stands' : 'stand'}, and goes on signing in and signing with ${args.otherPasskeys === 1 ? 'it' : 'them'}.`
      : `This is the only passkey ${args.person} holds. Once it is removed they will have none and cannot sign in until they are invited again.`;
  const seats =
    args.seats.length === 0
      ? `${args.person} holds no seat in this estate.`
      : `${args.person} keeps every seat they hold: ${args.seats.map((s) => s.said).join('; ')}. The removal takes none of them away.`;
  const without =
    args.otherPasskeys > 0 || args.seats.length === 0
      ? null
      : `Until ${args.person} is invited again and holds a passkey, nothing that needs their own signature is signed: where a seat above is one only they hold, what it signs waits.`;
  // The Claude connections the person granted that still stand, where there is one: said last, after the sessions they end with.
  const connections = (args.connections ?? 0) > 0 ? [passkeyRemovalEndsConnectionsSaid(args.connections ?? 0)] : [];
  return [others, seats, ...(without ? [without] : []), PASSKEY_REMOVAL_ENDS_SESSIONS, ...connections];
}

/** One passkey of a person, as the People page shows it. */
export interface PersonPasskeyView {
  id: string;
  label: string;
  registeredAt: string;
  /** Null where it was never used. */
  lastUsedAt: string | null;
  /** How it stands removed; null for a passkey that stands. */
  removed: { at: string; askedBy: string; agreed: EstateActAgreementView[]; said: string } | null;
  /** The removal that waits for it, where one does. */
  waiting: EstateActChangeView | null;
}

/** One person of the estate and their passkeys, the removed among them. */
export interface PersonPasskeysView {
  /** The name the record holds for the person's sign-in. */
  person: string;
  /** True for the reader's own. */
  yours: boolean;
  passkeys: PersonPasskeyView[];
}

/** What the People page reads of passkeys: the people the reader sees today, and the count before any press. */
export interface PeoplePasskeysView {
  people: PersonPasskeysView[];
  count: EstateActCountView;
}

/** Who may ask for a change of a wallet's name or labels. */
export const WALLET_CHANGE_NOT_YOURS_TO_ASK =
  'A change of a wallet’s name or labels is asked by a person who may prepare a change in this estate or who may sign this change; a person who sees part of the estate asks only where they may sign it. Nothing was asked.';
