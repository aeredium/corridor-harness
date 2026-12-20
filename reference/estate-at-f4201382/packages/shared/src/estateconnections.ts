/**
 * A CONNECTION BETWEEN TWO ESTATES OF AER 360 (Spec AER360-CONNECT-3, group
 * 2) — the words and the shapes.
 *
 * The owner's list of 10 December 2026, its sixth item: "Second, connections
 * between two AER 360 clients: one sends a request, the other accepts it,
 * and each then holds the other's verified addresses. Requests sent,
 * received, accepted and ended are kept."
 *
 * NO ESTATE CAN FIND ANOTHER. There is no list, no search, and no answer
 * that says whether a name is a client. The first estate OPENS a connection
 * and is given a word to hand to the other by its own means; the other
 * ENTERS the word. A wrong word is answered the same way whatever was wrong
 * with it.
 *
 * EACH SIDE AGREES UNDER ITS OWN CHARTER, by its own count for a change, on
 * the road connections already walk for adding one. Until both have agreed
 * nothing is shared, and each side sees only that a connection waits: the
 * other estate is named to neither.
 *
 * WHAT IS SHARED IS CHOSEN, address by address, each for a network; an
 * address can be taken back. A connection carries addresses and nothing
 * else: nothing is paid, held or released by it. An address the other estate
 * gave can be put forward as a payee by the payees' own road, which approves
 * nothing.
 *
 * WHAT AER 360 KNOWS OF A GIVEN ADDRESS, AND ALL IT KNOWS: which estate gave
 * it, when, and that AER 360 carried it between the two. That is what the
 * list's word "verified" means here.
 *
 * Imports the day's words of the connections' own file, and nothing else.
 */
import { connectionDayInWords } from './connections.js';

/** Which side of a connection an estate stands on: it opened it, or it entered the word. */
export const ESTATE_CONNECTION_SIDES = ['opened', 'entered'] as const;
export type EstateConnectionSide = (typeof ESTATE_CONNECTION_SIDES)[number];

/**
 * HOW ONE ESTATE'S SIDE OF A CONNECTION STANDS.
 *
 *   `waiting`    asked for, and this estate's own count has not yet agreed.
 *   `agreed`     this estate's count has agreed; the connection waits for
 *                the other estate (which has not entered the word yet, or
 *                has not yet agreed).
 *   `connected`  both estates have agreed. Addresses can be given.
 *   `withdrawn`  the estate that opened it withdrew the word before it was
 *                used.
 *   `ended`      ended, by this estate or by the other, at once and alone.
 */
export const ESTATE_CONNECTION_STATES = ['waiting', 'agreed', 'connected', 'withdrawn', 'ended'] as const;
export type EstateConnectionState = (typeof ESTATE_CONNECTION_STATES)[number];

/** Each state as the page says it. */
export const ESTATE_CONNECTION_STATE_LABELS: Readonly<Record<EstateConnectionState, string>> = Object.freeze({
  waiting: 'Waiting for this estate’s approval',
  agreed: 'Waiting for the other estate',
  connected: 'Connected',
  withdrawn: 'Withdrawn',
  ended: 'Ended',
});

/** The states in which a side counts toward the deployment's ceiling on an estate's connections. */
export const ESTATE_CONNECTION_STATES_HELD: readonly EstateConnectionState[] = Object.freeze(['waiting', 'agreed', 'connected'] as const);

/** Who ended a connection, as one side's row keeps it. */
export type EstateConnectionEndedBy = 'this_estate' | 'other_estate';

/** How an act is said to be whose, on an estate's own trail: its own, or the other estate's toward it. */
export const BY_THIS_ESTATE = 'This estate';
export const BY_ANOTHER_ESTATE = 'Another estate, which is named once both have agreed';

/* ── the sentences ───────────────────────────────────────────────────────── */

/**
 * WHAT A WRONG WORD IS ANSWERED, WHATEVER WAS WRONG WITH IT: a word that was
 * never made, one already used, one withdrawn, one whose connection ended,
 * and an estate's own word. The sentence says nothing of which, and nothing
 * of whether any estate opened anything.
 */
export const ESTATE_WORD_NOT_ACCEPTED =
  'That word was not accepted. Nothing was connected and nothing was shared. A word is used once, and only while the estate that opened it keeps it open: ask them for a new one.';

/** What the estate that opened a connection is told with the word, once. */
export const ESTATE_WORD_SHOWN_ONCE =
  'This is the word for the other estate. It is shown this once and AER 360 keeps no copy of it. Hand it to them by your own means; whoever enters it is asking to connect with this estate. It is used once, and you can withdraw it before it is used.';

/**
 * ─── THE WORD HAS AN END, EACH SIDE AGREES KNOWING WHICH ESTATE, AND AN ESTATE
 * ─── IS SAID BY WHAT IT CANNOT CHOOSE (the security reading of pull request
 * ─── 187, finding 2) ────────────────────────────────────────────────────────
 *
 * As built a word was open until it was used or withdrawn, with no end; the
 * estate that opened it could agree before anybody had entered it, over a
 * digest that held nothing of the other estate; and the other estate was
 * known, once both had agreed, by its name alone, which an estate chooses.
 * So whoever came to hold the word, at any later time, was connected with no
 * further act of the estate that opened it, and was named to it by a name of
 * its own choosing.
 *
 * Now: a word is accepted for a limited time (`estateWordEndsSaid`,
 * `ESTATE_WORD_ENDED`); the estate that opened it is asked for its approval
 * only once the word has been entered (`ESTATE_APPROVAL_AFTER_THE_WORD`,
 * `ESTATE_APPROVAL_WAITS_ON_THE_WORD`), and what each side's approvers sign
 * then holds the other estate; and each side is shown the other estate's
 * REFERENCE from the moment the word is entered, and its own, to compare by
 * their own means before they approve (`ESTATE_REFERENCE_WHAT_IT_IS`,
 * `ESTATE_REFERENCE_COMPARE`). A reference is made by AER 360 from the
 * estate's own record and no estate can choose or change it. It finds no
 * estate: no road takes one. The other estate's NAME is still told only once
 * both have agreed, and is then said with its reference beside it.
 */

/** That a word has an end, and when: said with the word where it is shown, and while it is open. */
export function estateWordEndsSaid(endsAt: string): string {
  return `The word is accepted for a limited time: it ends on ${connectionDayInWords(endsAt)}.`;
}

/** What the estate that opened a word is told once the word was not entered in its time. Nothing says so to anybody who enters it: a word that ended is answered as any wrong word. */
export const ESTATE_WORD_ENDED = 'The word was not entered in its time and is accepted no longer. Withdraw it to free its place, and open another connection for a new word.';

/** What the estate that opened a word is told while nobody has entered it: its own approval is not asked for yet. */
export const ESTATE_APPROVAL_AFTER_THE_WORD = 'This estate’s approval is asked for once the word has been entered, so that its approvers know which estate they agree to connect with.';

/** What an approver of the estate that opened a word is answered before anybody has entered it. */
export const ESTATE_APPROVAL_WAITS_ON_THE_WORD =
  'This estate’s approval is not asked for yet: nobody has entered the word, so there is no other estate to agree to connect with. Nothing was approved.';

/** What an estate reference is. */
export const ESTATE_REFERENCE_WHAT_IT_IS = 'An estate reference is made by AER 360, and no estate can choose or change it as it can its name.';

/** What the people who approve are asked to do with it. */
export const ESTATE_REFERENCE_COMPARE = 'Before this estate approves, ask the other estate for its reference by your own means and compare it with the one shown here.';

/**
 * ─── ANOTHER ESTATE'S NAME, AS AER 360 SAYS IT (the security reading of pull
 * ─── request 187 at 187b5978, finding 1) ────────────────────────────────────
 *
 * An estate's name is text its client chose: the access platform's account
 * carries it, nothing of AER 360 checks it, and the provisioning sweep takes
 * it again whenever the account's name has moved. The estate that READS it
 * in one of AER 360's sentences did not write it. As built it stood in those
 * sentences exactly as it was stored, between AER 360's quotation marks and
 * directly before "(estate reference …)": so a name that held a closing
 * quotation mark and those words set a reference of its own choosing ahead
 * of the true one, and a character that reverses or hides text did the same
 * unseen. That is the fault the earlier reading's finding 4 closed for a
 * provider's words.
 *
 * So a name is said only through `estateNameSaid`, and every sentence of
 * this file that takes a name passes it through there itself, whatever its
 * caller did. As that work wrote it, the function took out of a name a list
 * of characters (the control and format characters, the unseen, the
 * quotation marks and the marks that look like one) and kept the rest. THE
 * RULE IT NOW HOLDS IS THE OTHER WAY ABOUT, and is said beneath this note:
 * a list of what is kept. What that work decided still holds under it: every
 * run of white space is one space and the ends are trimmed; AN APOSTROPHE IS
 * A QUOTATION MARK, and a name written with one is said without it; a name
 * is no longer than `ESTATE_NAME_SAID_MAX` characters, and where it was cut
 * it ends in "…", so that a cut name is seen to be cut.
 *
 * What is left can close no quotation and hide nothing, so the reference
 * AER 360 sets beside it is the only one outside the quotation marks. A name
 * of which nothing is left is no name: the estate is then said by its
 * reference alone. THE REFERENCE, AND NEVER THE NAME, IS WHAT TELLS ESTATES
 * APART.
 */

/**
 * ─── WHAT A SAID NAME MAY HOLD, AND NOTHING ELSE (the security reading of
 * ─── pull request 187 at 0770f344, finding 5; Spec AER360-CONNECT-5) ────────
 *
 * The list above is as the earlier work wrote it, and it was a list of what
 * is TAKEN OUT. Whatever such a list does not name passes: the reading of
 * `0770f344` named a quotation mark's look-alikes that it did not hold
 * (U+275E, U+02F6), a character that is shown as nothing (U+2800), marks
 * stacked without end over one letter, and, plainest of all, parentheses and
 * the words "estate reference" themselves, so that a name could still say
 * "(estate reference XXXX-XXXX-XXXX)" of its own choosing inside AER 360's
 * quotation marks.
 *
 * So the rule is turned about. A SAID NAME HOLDS ONLY WHAT IS ON THE LIST OF
 * WHAT IS KEPT, and every other character is left out, whatever it is:
 *
 *   - LETTERS AND DIGITS of any script: the upper-case, lower-case,
 *     title-case and other letters and the decimal digits, with the marks of
 *     length and of repetition that Japanese, Thai and Lao names are written
 *     with. Never one that a reader is not shown (the fillers);
 *   - THE MARKS A LETTER CARRIES (an accent, a vowel sign), only directly
 *     after a letter, and no more than `ESTATE_NAME_MARKS_AFTER_A_LETTER` on
 *     one letter;
 *   - ONE SPACE between two words;
 *   - FIVE MARKS OF PUNCTUATION: the ampersand, the full stop, the comma,
 *     the hyphen and the stroke.
 *
 * Before that the name is read in the plain form of its characters (the
 * Unicode normal form NFKC): a letter written wide, in a circle or as a
 * ligature is said as the letter it stands for. So no quotation mark of any
 * kind is on the list, nor an apostrophe, nor a parenthesis or bracket of
 * any kind, nor a symbol, nor anything unseen.
 *
 * AND TWO THINGS THE KEPT CHARACTERS COULD STILL SPELL ARE TAKEN OUT: the
 * words "estate reference", in any case of their letters, and any run shaped
 * as an estate reference is shaped (three groups of four letters or digits
 * joined by hyphens). A name says no reference at all. The one reference
 * that stands with a name is the one AER 360 sets beside it, outside its own
 * quotation marks, and it stands WHEREVER the name is said: in the
 * connection's sentence, connected and ended, on each address given, and in
 * the name of the payee an address is put forward as.
 *
 * WHAT THIS DOES NOT DO, said so that it is weighed: letters of one script
 * that look like letters of another are letters, and are kept. A name can
 * still be WORDS of its client's choosing. It cannot leave AER 360's
 * quotation marks, cannot say a reference in a reference's shape, and never
 * stands without the true one.
 */

/**
 * HOW LONG A NAME OF ANOTHER ESTATE MAY BE WHERE AER 360 SAYS IT. A technical
 * constant, the length a connection's own name may have (`CONNECTION_NAME_MAX`);
 * no rule of any charter, and read from no request.
 */
export const ESTATE_NAME_SAID_MAX = 80;

/**
 * HOW MUCH OF A STORED NAME IS READ AT ALL before it is said, in the units a
 * text is stored in. Nothing bounds an estate's name where it is stored, and
 * a said name is at most `ESTATE_NAME_SAID_MAX` characters: what lies beyond
 * this is never looked at. A technical constant; read from no request.
 */
export const ESTATE_NAME_READ_MAX = 2000;

/**
 * HOW MANY MARKS ONE LETTER OF A SAID NAME MAY CARRY. The scripts that stack
 * marks on a letter (a vowel sign with a tone mark, a letter written beneath
 * another) stack a few; a name written to cover the line stacks dozens. A
 * technical constant; no rule of any charter, and read from no request.
 */
export const ESTATE_NAME_MARKS_AFTER_A_LETTER = 4;

/** A LETTER OR A DIGIT that is kept: of any script, with the marks of length and of repetition named above. */
const KEPT_LETTER_OR_DIGIT = /^[\p{Lu}\p{Ll}\p{Lt}\p{Lo}\p{Nd}\u0E46\u0EC6\u3005\u309D\u309E\u30FC-\u30FE]$/u;
/** A MARK A LETTER CARRIES. */
const KEPT_MARK = /^[\p{Mn}\p{Mc}]$/u;
/** Never kept, whatever else it is: a character a reader is not shown. */
const NOT_SHOWN = /^\p{Default_Ignorable_Code_Point}$/u;
/** THE FIVE MARKS OF PUNCTUATION that are kept. */
const KEPT_PUNCTUATION: ReadonlySet<string> = new Set(['&', '.', ',', '-', '/']);
/** The mark a name that was cut ends in. It is kept in that one place and in no other. */
const CUT = '…';

/** The words "estate reference", in any case, with nothing between them but what a said name may hold between two words. */
const THE_WORDS_ESTATE_REFERENCE = /estate[ .,&/-]*reference/giu;
/** The same, to ask whether a text spells them. */
const SPELLS_THE_WORDS = /estate[ .,&/-]*reference/iu;
/** A text with the marks its letters carry left off: the letters alone, as a reader reads the words through the marks. */
const lettersAlone = (text: string): string => text.normalize('NFD').replace(/\p{M}+/gu, '');

/** One thing a reference's shape is told by: a letter or digit with the marks it carries, or any other single character. */
interface NameUnit {
  text: string;
  letter: boolean;
}

/**
 * A NAME WITH EVERY RUN SHAPED AS AN ESTATE REFERENCE IS SHAPED TAKEN OUT:
 * three groups of four letters or digits, of any script, each letter with
 * whatever marks it carries, joined by hyphens with or without a space on
 * either side, and standing by itself (no letter or digit directly before
 * or after). A space stands where the run stood. Read unit by unit and by
 * no pattern, so that how long it takes is the length of the name and
 * nothing else.
 */
function withoutRunsShapedAsAReference(text: string): string {
  const units: NameUnit[] = [];
  for (const character of text) {
    const last = units.at(-1);
    if (last?.letter === true && /^\p{M}$/u.test(character)) last.text += character;
    else units.push({ text: character, letter: /^[\p{L}\p{N}]$/u.test(character) });
  }
  const unitAt = (at: number): NameUnit | undefined => (at >= 0 ? units.at(at) : undefined);
  const isLetter = (at: number): boolean => unitAt(at)?.letter === true;
  const is = (at: number, character: string): boolean => unitAt(at)?.text === character;
  /** Where a run so shaped that begins at `start` ends, or -1 where none begins there. */
  const runEnds = (start: number): number => {
    if (isLetter(start - 1)) return -1;
    let at = start;
    for (let group = 0; group < 3; group += 1) {
      if (group > 0) {
        if (is(at, ' ')) at += 1;
        if (!is(at, '-')) return -1;
        at += 1;
        if (is(at, ' ')) at += 1;
      }
      for (let letter = 0; letter < 4; letter += 1) {
        if (!isLetter(at)) return -1;
        at += 1;
      }
    }
    return isLetter(at) ? -1 : at;
  };
  let out = '';
  let at = 0;
  while (at < units.length) {
    const end = runEnds(at);
    if (end === -1) {
      out += unitAt(at)?.text ?? '';
      at += 1;
    } else {
      out += ' ';
      at = end;
    }
  }
  return out;
}

/** One reading of a name: what is kept of it, with the two things kept characters could spell taken out, within the bound. */
function nameSaidOnce(text: string): string {
  const wasCut = text.endsWith(CUT);
  const plain = (wasCut ? text.slice(0, -CUT.length) : text).normalize('NFKC').replace(/\p{White_Space}+/gu, ' ');
  // ONLY WHAT IS ON THE LIST. A mark is kept directly after a letter or digit and the marks that letter already
  // carries, up to the figure; a space only once, and after something.
  let kept = '';
  let marks = 0;
  let afterALetter = false;
  for (const character of plain) {
    if (NOT_SHOWN.test(character)) continue;
    if (KEPT_LETTER_OR_DIGIT.test(character)) {
      kept += character;
      afterALetter = true;
      marks = 0;
    } else if (KEPT_MARK.test(character)) {
      if (!afterALetter || marks >= ESTATE_NAME_MARKS_AFTER_A_LETTER) continue;
      kept += character;
      marks += 1;
    } else if (character === ' ' || KEPT_PUNCTUATION.has(character)) {
      if (character === ' ' && (kept === '' || kept.endsWith(' '))) continue;
      kept += character;
      afterALetter = false;
    }
  }
  // THE TWO THINGS KEPT CHARACTERS COULD STILL SPELL. Where the letters of the name spell the words through the marks
  // they carry (an accent on each letter, a line struck through them), the name is said by its letters alone, and the
  // words are then taken out of it as out of any other.
  const read = SPELLS_THE_WORDS.test(lettersAlone(kept)) ? lettersAlone(kept) : kept;
  const spelled = withoutRunsShapedAsAReference(read.replace(THE_WORDS_ESTATE_REFERENCE, ' ')).replace(/ {2,}/g, ' ').trim().normalize('NFC');
  // What holds no letter and no digit is no name: punctuation alone names nobody.
  if (!/[\p{L}\p{N}]/u.test(spelled)) return '';
  const characters = Array.from(spelled);
  if (characters.length >= ESTATE_NAME_SAID_MAX) {
    // A name of exactly the bound is said whole where it was not cut before; one beyond it is cut, and is seen to be.
    if (characters.length === ESTATE_NAME_SAID_MAX && !wasCut) return spelled;
    return `${characters.slice(0, ESTATE_NAME_SAID_MAX - 1).join('').trimEnd()}${CUT}`;
  }
  return wasCut ? `${spelled}${CUT}` : spelled;
}

/**
 * Another estate's name as AER 360 says it, or null where nothing of it can
 * be said. SAYING IT TWICE CHANGES NOTHING: the name is read again until a
 * reading leaves it as it was, since what is left when one thing is taken
 * out can spell another. Each reading after the first only shortens it, so
 * the readings end; a name that had not settled after as many readings as
 * it may have characters is no name.
 */
export function estateNameSaid(raw: unknown): string | null {
  if (typeof raw !== 'string') return null;
  // A stored name longer than what is read is cut there, and is seen to be cut whatever is left of it.
  let said = nameSaidOnce(raw.length > ESTATE_NAME_READ_MAX ? `${raw.slice(0, ESTATE_NAME_READ_MAX)}${CUT}` : raw);
  for (let reading = 0; reading <= ESTATE_NAME_SAID_MAX; reading += 1) {
    const again = nameSaidOnce(said);
    if (again === said) return said === '' || said === CUT ? null : said;
    said = again;
  }
  return null;
}

/**
 * ANOTHER ESTATE, AS A SENTENCE NAMES IT: by its name between AER 360's own
 * quotation marks, which the name cannot hold, and by its reference beside
 * the name. Where no name can be said, by its reference alone; where neither
 * is handed, as the other estate and nothing more.
 */
export function estateNamedSaid(name: unknown, reference?: string | null): string {
  const said = estateNameSaid(name);
  if (said !== null) return `the estate “${said}”${reference ? ` (estate reference ${reference})` : ''}`;
  return reference ? `the estate that has the estate reference ${reference} (AER 360 says no name for it)` : 'the other estate';
}

/** What is said of a given address, on the side that received it: all AER 360 knows of it. The giver is said by its name, as AER 360 says a name (`estateNameSaid`), and, where it is handed, by its reference beside the name. */
export function estateAddressGivenSaid(args: { estateName: string | null; networkName: string; givenAt: string; estateReference?: string | null }): string {
  return `Given by ${estateNamedSaid(args.estateName, args.estateReference)} on ${connectionDayInWords(args.givenAt)}, for ${args.networkName}. AER 360 carried it between the two estates.`;
}

/** What AER 360 knows of an address another estate gave, and all it knows. */
export const ESTATE_ADDRESS_WHAT_GIVEN_MEANS =
  'AER 360 knows which estate gave this address, when, and that it carried the address between the two estates. That is all it knows: nothing is approved by it, and AER 360 does not say who controls the address.';

/** That a given address was taken back, and when. */
export function estateAddressTakenBackSaid(takenBackAt: string, by: 'this_estate' | 'other_estate'): string {
  return by === 'this_estate'
    ? `Taken back by this estate on ${connectionDayInWords(takenBackAt)}.`
    : `Taken back by the estate that gave it on ${connectionDayInWords(takenBackAt)}.`;
}

/** That the connection has ended, on what was given through it: it stays shown as given, with the date. */
export function estateConnectionEndedOnSaid(endedAt: string): string {
  return `The connection ended on ${connectionDayInWords(endedAt)}. What was given stays shown as given, and nothing more is shared.`;
}

/** What a payee that came from a connection between estates says once that connection ended, or its address was taken back. */
export function estatePayeeEndedSaid(args: { endedAt: string | null; takenBackAt: string | null }): string | null {
  const said: string[] = [];
  if (args.takenBackAt !== null) said.push(`The estate that gave this address took it back on ${connectionDayInWords(args.takenBackAt)}.`);
  if (args.endedAt !== null) said.push(`The connection this address came from ended on ${connectionDayInWords(args.endedAt)}.`);
  return said.length === 0 ? null : `${said.join(' ')} The payee stays a payee.`;
}

/**
 * The name a payee put forward from another estate's given address is given:
 * the estate, by its name as AER 360 says a name and its reference beside
 * the name, and the network. IT SAYS NOTHING OF WHERE THE ADDRESS CAME FROM
 * (the security reading of pull request 187, finding 1): as built it ended
 * ", given by that estate through AER 360 on" and a date, in free text any
 * person who may prepare a payee can write. Where the address came from is
 * said by AER 360's own record alone (`payeeAddressOriginSaid`).
 */
export function estatePayeeName(args: { estateName: string | null; networkName: string; estateReference?: string | null }): string {
  // THE ESTATE'S NAME AS AER 360 SAYS A NAME (the security reading of pull request 187 at 187b5978, finding 1): as built
  // it was handed to the payees' road exactly as it was stored. Where nothing of the name can be said, the estate is
  // named by its reference.
  // AND THE TRUE REFERENCE BESIDE THE NAME (the reading at 0770f344, finding 5; Spec AER360-CONNECT-5). As that work
  // left it the payee was named by the said name alone, so on the Payees page, where the payee is approved, a name
  // stood with no reference near it. Where the caller hands none, the name is as it was.
  const said = estateNameSaid(args.estateName);
  const estate = said !== null ? `${said}${args.estateReference ? ` (estate reference ${args.estateReference})` : ''}` : args.estateReference ? `Estate ${args.estateReference}` : 'Another estate';
  return `${estate}: address on ${args.networkName}`;
}

/** How one side of a connection stands, in one sentence. The other estate is named only once both have agreed. */
export function estateConnectionSaid(args: {
  side: EstateConnectionSide;
  state: EstateConnectionState;
  approvalsGiven: number;
  approvalsRequired: number;
  wordUsed: boolean;
  otherEstate: string | null;
  connectedAt: string | null;
  endedAt: string | null;
  endedBy: EstateConnectionEndedBy | null;
  /**
   * (The security reading of pull request 187, finding 2) When the word stops
   * being accepted, said while it is open and not yet entered; and that it was
   * not entered in its time. Absent where the caller says nothing of either,
   * and the sentence is then as it was.
   */
  wordEndsAt?: string | null;
  wordEnded?: boolean;
  /**
   * (The same finding) This estate's own reference, and the other estate's
   * once the word has been entered: each made by AER 360, which no estate can
   * choose. Absent where the caller hands none, and the sentence is then as it
   * was. The other estate's NAME is still said only once both have agreed.
   */
  ownReference?: string | null;
  otherReference?: string | null;
}): string {
  const own = args.ownReference ?? null;
  const other = args.otherReference ?? null;
  const entered = args.side === 'entered' || args.wordUsed;
  const wordSaid =
    args.side === 'opened'
      ? args.wordUsed
        ? ' The word has been entered by another estate, which is named here once both have agreed.'
        : args.wordEnded === true
          ? ` ${ESTATE_WORD_ENDED}`
          : args.wordEndsAt
            ? ` The word has not been entered yet. ${estateWordEndsSaid(args.wordEndsAt)} ${ESTATE_APPROVAL_AFTER_THE_WORD}`
            : ' The word has not been entered yet.'
      : '';
  // THE REFERENCES, while the two have not both agreed: the other estate's once the word has been entered, this
  // estate's own, what a reference is, and, while this estate has still to approve, what to do with them.
  const references = [
    ...(other !== null && entered ? [args.side === 'opened' ? `The estate that entered the word has the estate reference ${other}.` : `The estate that opened this connection has the estate reference ${other}.`] : []),
    ...(own !== null ? [`This estate’s own reference is ${own}.`] : []),
  ];
  const referencesSaid =
    references.length === 0 ? '' : ` ${[...references, ESTATE_REFERENCE_WHAT_IT_IS, ...(other !== null && entered && args.state === 'waiting' ? [ESTATE_REFERENCE_COMPARE] : [])].join(' ')}`;
  switch (args.state) {
    case 'waiting':
      return `This connection waits for this estate’s own approval: ${args.approvalsGiven} of ${args.approvalsRequired} given. Nothing is shared until both estates have agreed.${wordSaid}${referencesSaid}`;
    case 'agreed':
      return `This estate has agreed. The connection waits for the other estate, and nothing is shared until both have agreed.${wordSaid}${referencesSaid}`;
    case 'connected':
      // THE NAME AS AER 360 SAYS A NAME, AND THE REFERENCE BESIDE IT (the security reading of pull request 187 at
      // 187b5978, finding 1). As built the name stood here as it was stored.
      return `Connected with ${estateNamedSaid(args.otherEstate, other)}${args.connectedAt ? ` since ${connectionDayInWords(args.connectedAt)}` : ''}. Each estate gives the addresses it chooses, one by one.`;
    case 'withdrawn':
      return `The word was withdrawn${args.endedAt ? ` on ${connectionDayInWords(args.endedAt)}` : ''} before it was used. Nothing was shared.`;
    case 'ended': {
      // (The same finding) The other estate's name as AER 360 says a name; where none can be said, "the other estate".
      // AND THE TRUE REFERENCE BESIDE THE NAME (the reading at 0770f344, finding 5; Spec AER360-CONNECT-5). As that work
      // left it this sentence said the name with no reference: the one place on the Connections page where a name
      // stood alone. A side that ended before both had agreed is handed no name, as before, and is told "the other
      // estate" and no more, whatever reference is handed in.
      const who = args.endedBy === 'this_estate' ? 'this estate' : args.connectedAt === null && estateNameSaid(args.otherEstate) === null ? 'the other estate' : estateNamedSaid(args.otherEstate, other);
      return `Ended by ${who}${args.endedAt ? ` on ${connectionDayInWords(args.endedAt)}` : ''}. Nothing more is shared.`;
    }
  }
}

/** What a person is told when a received address was put forward. It approves nothing, and says so. */
export function estateAddressPutForwardSaid(payeeName: string): string {
  return `The address was put forward as the payee “${payeeName}”. It is a proposal and nothing more: it is sent for approval and approved on the Payees page, by the people your charter asks for, and nothing can be paid to it until they have.`;
}

/* ── the shapes the roads answer ─────────────────────────────────────────── */

/** One address given through a connection, as either side is shown it. */
export interface EstateConnectionAddressView {
  id: string;
  chain: string;
  chainName: string;
  address: string;
  givenAt: string;
  takenBackAt: string | null;
  /** What is said of it: who gave it and when, and that it was taken back where it was. */
  said: string;
  /**
   * On an address the OTHER estate gave: whether this estate can put it
   * forward as a payee now; and where it cannot because of the network, the
   * one sentence of why. Absent on an address this estate gave.
   */
  mayPutForward?: boolean;
  notOffered?: string | null;
}

/** One connection between this estate and another, as this estate is shown it. */
export interface EstateConnectionView {
  id: string;
  /** This estate's own name for the connection. */
  name: string;
  side: EstateConnectionSide;
  state: EstateConnectionState;
  stateLabel: string;
  /** How it stands, in one sentence. */
  said: string;
  approvalsRequired: number;
  approvalsGiven: number;
  askedAt: string;
  /** Whether the word this estate opened is still open: not yet used, and so can be withdrawn. Always false on the side that entered. */
  wordOpen: boolean;
  /**
   * The other estate's name. NULL until both have agreed: before that neither
   * side is told who the other is. (The security reading of pull request 187
   * at 187b5978, finding 1) It is the name AS IT STOOD WHEN BOTH AGREED, which
   * this side's own trail kept then, and as AER 360 says a name
   * (`estateNameSaid`); a later change of that estate's name changes nothing
   * here. Null as well where no name was kept or nothing of it can be said:
   * the estate is then said by its reference alone.
   */
  otherEstate: string | null;
  /**
   * (The security reading of pull request 187, finding 2) The other estate's
   * reference, from the moment the word has been entered; and this estate's
   * own. A reference is made by AER 360 and no estate can choose or change
   * it: the two are compared, by the estates' own means, before each
   * approves. Absent from an answer of a server that does not say them.
   */
  otherEstateReference?: string | null;
  ownReference?: string;
  /**
   * (The same finding) Whether this estate's approval can be given now:
   * false on the side that opened while nobody has entered its word. Absent
   * from an answer of a server that does not say it, and the page then offers
   * the approval as it did.
   */
  mayBeApproved?: boolean;
  /** (The same finding) When the word this estate opened stops being accepted; null on the side that entered. */
  wordEndsAt?: string | null;
  connectedAt: string | null;
  endedAt: string | null;
  /** The addresses this estate gave, and those the other estate gave it. Both empty until both have agreed. */
  given: EstateConnectionAddressView[];
  received: EstateConnectionAddressView[];
}

/** One of the estate's own receiving addresses, as it can be chosen to give: a wallet's address on a network. */
export interface EstateOwnAddressView {
  walletName: string;
  chain: string;
  chainName: string;
  address: string;
}

/** The second part of the Connections page's answer. */
export interface EstateConnectionsView {
  connections: EstateConnectionView[];
  /** The estate's own receiving addresses, each for a network: what it may choose to give. */
  ownAddresses: EstateOwnAddressView[];
  /**
   * (The security reading of pull request 187, finding 3) That the page lists
   * only the newest of the connections that were withdrawn or ended, or of the
   * addresses that were taken back, in one sentence; absent or null where it
   * lists them all. Every connection that stands, and every address that
   * stands given, is always listed.
   */
  cut?: string | null;
}

/**
 * WHAT THE PAGE SAYS WHERE ITS LISTS ARE CUT (the security reading of pull
 * request 187, finding 3). As built the read took every side the estate ever
 * had and every address ever given through each, with no limit, at each
 * load; and a row of either is never deleted. Now what stands is always
 * listed, and of what is past only the newest: so many connections withdrawn
 * or ended, and so many addresses taken back. Null where nothing was left
 * out. The whole of it stays on the Actions page.
 */
export function estateConnectionsCutSaid(args: { sidesShown: number | null; takenBackShown: number | null }): string | null {
  const said: string[] = [];
  if (args.sidesShown !== null) said.push(`Only the newest ${args.sidesShown} connections that were withdrawn or ended are listed here.`);
  if (args.takenBackShown !== null) said.push(`Only the newest ${args.takenBackShown} addresses that were taken back are listed here.`);
  return said.length === 0 ? null : `${said.join(' ')} Every connection that stands and every address that stands given is listed, and every act is on the Actions page.`;
}

/** What opening a connection answers: the connection as it waits, and the word, this once. */
export interface EstateConnectionOpenedView {
  connection: EstateConnectionView;
  word: string;
  wordSaid: string;
}

/** What entering a word, approving, withdrawing, ending, giving and taking back answer. */
export interface EstateConnectionChangeView {
  connection: EstateConnectionView;
}

/** What putting a received address forward answers. */
export interface EstateAddressPutForwardView {
  payeeId: string;
  payeeAddressId: string;
  payeeName: string;
  chain: string;
  chainName: string;
  address: string;
  cameFrom: string;
  sentence: string;
}
