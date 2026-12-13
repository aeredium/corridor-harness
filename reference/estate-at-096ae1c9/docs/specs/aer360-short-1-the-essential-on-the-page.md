# Spec AER360-SHORT-1 (AERAccounts) — Every page says the essential and the rest is behind "Help with this"; the agents pages in plain words

Branch `feat/aer360-short-1-the-essential-on-the-page`, made at main `77ce6466` (9 December 2026, pull request 160, version 0.160). One draft pull request, 161, pushed in four groups as the brief ordered, each as its own commit. This file records the rulings, what the repository held, what is built, where the code would not allow the brief as written, what is not done, and what waits on the owner. The brief is the law and this file is the record of how it was carried out.

**All four groups are built.** Every screen was read sentence by sentence. Everything in this record was run by the builder, except the contracts and nine suites of the server that need the contracts built, which the builder's doorway refused (`forge build`).

## The rulings

The owner, 9 December 2026: "The explanations that we are providing are essential, but they are too long. What would be good is to have the essential written down and a button that could say "Read more", where it would pop up a little window with the further explanation as a help. It could either say "Further explanation" or "Help with this" function."

10 December 2026, after production carried version 0.160: "the verbosity is still enormous. You need to review the whole thing and be succinct in everything, in the explanations, and provide links with further explanations as help."

10 December 2026, shown a limit of 25 words: "25 words per page is too low. I do not want to set that type of limit. The limit should be based on the explanations. The moment it's an explanation, it needs to be behind. But no restriction in terms of the number of words that you may be using on a page, as some pages may have more function requests than others."

10 December 2026, of the agents page, reading it with a client who had just failed to add an agent: "The whole page of the agent doesn't make much sense." Of the row with the state "abandoned": "That doesn't make sense. Rather than that, it should come up with an error, and it should explicitly say loudly why it hasn't worked out. And then it should have a cross so that it can be removed. It does not need to stay on the page." And: "It's not clear as to how you connect an agent to the platform."

## What the repository held

- No page opened a further explanation: no help component, no disclosure, nothing behind anything.
- Two pages added an agent. The Agents page opened with "One wallet per agent, one role per agent, one policy per role — the same role may dress many agents. An agent without an attachment is frozen", showed its whole form to an estate that could not use it, and asked for two typed names. The Agent Corner showed the connector's address in a box with no steps.
- A failed add was stamped `abandoned` with its reason, re-raised to the page as an ordinary refusal at the top of it, and then listed in both registers as a row whose state read "abandoned". Where the wallet server refused, its own sentence stood only inside a longer cause, and was logged nowhere.
- The question catalogue, version 22: a question's prompt carried its explanation, and a note stood beside it.

## What is built

### 1. "Help with this"

`apps/web/src/components/Help.tsx`, one component. A real button labelled "Help with this", placed directly after the item; where a page holds several, the item is named after the label in the button's accessible name. The help opens in place below the button, as ordinary text; the button says whether it is open; "Close" and the Escape key close it and return to the button. A help may end by naming a chapter of the Client Manual, in words, and with one link to a page AER 360 has.

### 2. The two agents pages

The Agent Corner is the one place an agent is added: what an agent is, in the model's four sentences; a form of one typed name, a role, a network and a funding wallet; the twelve roles as the pull-down's own lines and a help; one button. An estate that cannot add an agent yet is told that in one sentence with its link, and is shown no form. "Connect to Claude" is two numbered lists. A failed add is an alert beneath the button, with the server's sentence, the refusing system's own sentence and status, and a button named "Remove this message". An attempt that did not complete is listed nowhere.

The Agents page keeps its register and changing an agent that exists, with the agent chosen from the register, and sends a person to the Agent Corner to add one.

The server hands the pages `cannotAdd`; a wallet server's refusal carries `said`; neither register is handed an attempt that did not complete; and a refused add's detail is logged with the request, with any key scrubbed.

### 3. Catalog version 23

The same questions, in the same order, with the same answers, conditions and compiles-to lines, held by a digest of everything about a question that is not its words. `questioncatalog.words.ts` holds each question's own sentence and its help; `withWords` lays them over the rows; `questioncatalog.v22.ts` is the frozen twin. No question carries a note. Beside a figure stands one instruction, made from the question's kind and standing and not stored. The store gains no column: a row of version 23 keeps its help in the one column of words beside the prompt, and the page reads that column by the row's own version. An interview begun under version 22 reads as it was asked.

### 4. The screens

Read sentence by sentence, with each explanation written on the page put behind a help: the home page, the approver inbox, Enter payments, Import a file, Sign in, Identity, Reconciliation, Announce a recovery. Read through and found to hold no explanation written there: the Wallets page, Runs, the Bitcoin fee scale, Departments, Invite, the recovery alarm and line, the remittance advice (a document that is printed), the wallet's principal, the shell and the shared pieces.

The last nine, read after the others and pushed as their own commit:

- **Onboarding.** The opening page says the four things in one sentence; what each is, and how an interview works, are behind the help after it. What the Policy Interview and the Account Creation Interview are beyond their one line; what the answer record keeps; what Finish the write and Reopen do; how the read-back's controls work; and that leaving records nothing (still said once, at the base of the first question) are each behind a help. The page that asks a question was done with the catalogue.
- **Payees.** The page says who is paid and that a new address is sent for approval, and that sending it again starts nothing new. What the approved list does, what a payment to an unapproved address follows, that an addition may itself wait on the signatories, who a payee can be, when an address stands, and what naming a source does to earlier transfers are behind helps.
- **People.** The page says to invite someone and say where they belong. What an invitation carries and that it is a one-time link, what is recorded of the email and the phone number, where permissions come from, and why a person may take their own seat are behind helps. The warning before an executive is invited, and the link shown once, stand as they stood.
- **The Claude consent.** What a connection may do is the choice itself and stays on the page. The house sentence, which says how the place works, is behind the page's help. The one sentence for an estate with no agent says "has been given a role" and sends a person to the Agent Corner, where an agent is now added.
- **Recovery check, Recovery drill, Set up the recovery right.** What the standalone tool's first screen is, how replacing the authority works, that the drill moves no assets, what the operating key does, how the signer keys are made, what the sponsor does on the chain, that the values are read from the chain and not the record, how the officers are told, and what the standing instruction does on and off are behind helps. That AEREDIUM keeps none of the signer keys stays on the page.
- **The wallet's movement report.** What the two spreadsheets carry is behind a help.
- **Bitcoin holding.** Read, and left as it stood: the brief closes Bitcoin's own work to this spec. Its sentences are registered as they stand, and the two that are none of the six kinds (the founder's sentence about holding bitcoin, and that the screen calls no depth final) are named in the suite with that reason.

### 5. What holds it

`onthepage.test.tsx` reads each held screen's source and holds every sentence it puts on a page, outside the help, against `test/onthepage.register.ts`, where each is named under what it is: a question, a label, an instruction, a result, a warning or a refusal. A sentence that is none of the six is named in the suite with its reason. No test counts a word. `builderswords.test.tsx` reads every screen.

## Where the code would not allow the brief as written

1. **There is no library page.** The brief has a help end with a link "opening the estate's own library page". The web application has none, and no route hands an article to a browser. Asked of the owner; answered: the smaller thing inside the fence. A help names the manual's chapter in words, and links only to pages AER 360 has.
2. **The Agent Corner's road takes no figures.** The model's form carries "Most per payment, most per day". The road adds an agent with its role's own figures, and the figures are inside the digest the passkey signs, which the fence closes. They are asked on the Agents page, where an agent is changed.
3. **"Prepare for approval" is the Agents page's button.** On the Agent Corner one press with one passkey adds the agent where the company's rules ask for one signature. Its button says "Add this agent".
4. **The catalogue's words are laid over its rows.** The rows of `questioncatalog.ts` still show version 22's prompt and note; version 23's words are in `questioncatalog.words.ts`. The questions could have been rewritten in place; laying the words over them leaves the diff of the rows empty of anything but words, which is what the digest holds.
5. **The manual is one catalog version behind.** `library/manual.test.ts` held the manual's catalog version equal to the live one. The brief closes the manual to this spec, so the test holds that the manual describes version 22 and the catalog is version 23.

## Not reworded

Every screen is on `SCREENS_HELD` in `test/onthepage.register.ts`; `SCREENS_NOT_YET_HELD` is empty, and the suite fails for a screen that is on neither list.

The Bitcoin holding screen's sentences stand as they stood (above). Three of the server's sentences still send a person to "the Agents section" to create an agent (`routes/claudeoauth.ts`, `packages/shared/src/refusals.ts`), where the Agent Corner is now the one place: they are the server's and a refusal's own sentences.

The sentences the server and the shared words compose (the journey's steps, the wallets' and the gas account's sentences, what a run says of itself) are registered on the pages that show them as what they are, and were not reworded: the brief gives refusals' own sentences, emails, the manual and the library to the next spec.

## What waits on the owner

- Three promises of earlier specs that this spec's rule moved, each named in the pull request: the house sentence on the Claude consent (behind the page's help, where it was on the page), the sentence that says why an approver may take their own seat (behind the row's help, where it was beside the button), and the sentence at the base of the first question that leaving records nothing (behind a help there, where it was on the page). If any of the three is to stand on its page, it is registered as left there with its reason and nothing else changes.
- The Bitcoin holding screen's sentences, with Bitcoin's own work.
- The server's sentences that say "the Agents section".
- The library page, so that a help's "Read more" can be a link.
- The Client Manual, which describes the questions as version 22 asked them.
- Whether the Agent Corner should take the two figures when an agent is added. It would put them inside what the passkey signs there.
- The next spec's work, untouched here: the two states' names everywhere, the allowance in all, a pull-down wherever the answers are known, removing an agent, refusals' own sentences.
