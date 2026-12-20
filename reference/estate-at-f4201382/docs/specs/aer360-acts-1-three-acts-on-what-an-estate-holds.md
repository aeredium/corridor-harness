# Spec AER360-ACTS-1 — Three acts on what an estate holds: the record

Written 18 December 2026 by the builder of the branch of this spec, begun at
main `5c1ff22a`. The record is written group by group, as each group is
committed.

## SAID LOUDLY: this record is not at the path its brief names

The brief names this record's file by the spec's whole title, and that name
holds the word for the thing a person signs in with. The doorway refuses a
builder every read and every write of a path that names that word ("A path
naming passkey is never read or written from a session", rule 50), and it
refused the writing of this file there. A refused call is not made another
way, so the record is here, under the same folder and the same spec number,
named for the spec's own heading. THE SESSION MAY MOVE IT. The same rule
refused the reading of `apps/server/src/routes/passkeysign.ts`, which the
brief names among the files to read and to change: it was neither read nor
changed, and group 3 says what that means.

## The owner's words

18 December 2026, shown what is left of the list of 10 December and told that
archiving a wallet, renaming a wallet and removing a device need no answer of
his: "Let's put that one on the road." And his standing law, said again that
day: "You cannot hard-code any number. The question is in the policy, and if
the policy says one person can do that, then that's what it is. ... The
customer decides the policy, and we do what the policy says."

## What the repository held at `5c1ff22a`

- A wallet is a row of `wallets` with a number, a name and a standing. The name
  is what the walk of the hierarchy reported or what the birth wrote, and THE
  WALK REWRITES IT AT EVERY WALK (`services/consolidation.ts`,
  `reconcileWallets`: `set({ name: wallet.name, ... })`). No person could
  rename a wallet, label one or set one aside.
- No person types a wallet's name today. A born wallet is named for its number
  (`Wallet <n>`) or for the client it is held for (`<client> — custody`,
  `<client> — lending`); the one part a person types is the client's name,
  held by `judgeBeneficiaryName` (`services/fundingwallet.ts`): printable, no
  control characters, a letter or a digit, at most `BENEFICIARY_NAME_MAX`.
- `wallets.name` is read to JUDGE as well as to show: `walletprincipals.ts`
  finds the funding wallet's row by `FUNDING_WALLET_NAME`, and the close's
  ledger of what it did not read names a wallet by the register's name and is
  placed back on the register by that name (`closeread.ts`, `placeUnread`).
- The repository's law for a change is `services/changequorum.ts`. The road of
  adding a connection and the road of removing an approved address walk it as
  the brief says.
- Two reads are held by main's own suites to a fixed number of statements:
  `movementsexport.volume.test.ts` and `incomingtransfers.imitation.test.ts`.

## Group 1. A wallet's name and its labels

### What is built

- **One migration, named for what it does**: two tables. `estate_act_changes`
  keeps a change that was asked (what was asked, what stood, who asked and
  when, the count required and where it was read, the digest the agreeing
  passkeys sign, each who agreed, and how it ended). `estate_wallet_marks`
  keeps what the estate itself put on a wallet: its own name and its labels,
  BESIDE the register and never on it. The database refuses every DELETE of
  either, and every UPDATE of a change that no longer waits. No bound and no
  default for a count stands in either table.
- **One row of the list of ceremonies**, `wallets.name_and_labels`
  (`services/changequorum.ts`); no rule of that file changed.
- **The one function of a wallet's shown name**, `shownWalletNames`
  (`services/walletnames.ts`): the estate's own name where an agreed change
  gave one, else the register's, to the letter.
- **The keeping of a change** (`services/estateacts.ts`): asked, agreed under a
  passkey's step-up for the ceremony's purpose, carried out in the same write
  that records the agreement that met the count, or withdrawn.
- **A wallet's name and labels** (`services/walletacts.ts`), the roads
  (`routes/estateacts.ts`), the shared words (`packages/shared/src/estateacts.ts`),
  eight refusals with their sentences and statuses, six kinds of the trail
  with their words, and the Wallets page's card
  (`apps/web/src/components/WalletActs.tsx`, `EstateActs.tsx`).

### THE CODE DISAGREED WITH THE BRIEF IN ONE PLACE: "ONE function says a wallet's shown name"

The brief asks for ONE function. Main's own suites hold two reads to a fixed
number of statements, and one more query at either broke its bound
(`movementsexport.volume.test.ts`: 13 against at most 12;
`incomingtransfers.imitation.test.ts`: 6 against 5). The smallest thing that
keeps the ruling: the rule is written ONCE, in one file, in two forms.
`shownWalletNames` is the function every read calls; `shownWalletNameColumn`
is the same rule written as a column of a query of the register, and is used
by those two reads and by no other. Both are in `services/walletnames.ts` and
neither reads anything the other does not.

### Every place a wallet's name is shown, found by reading the callers

Each calls the one function (or, for the two named, its column form) and
changes nothing else.

| Where | Read | Held by |
|---|---|---|
| The Wallets view of the close, the overview's rail, holdings by network | `closeread.ts`, `closeRows` | `routes/walletnames.test.ts` |
| A wallet the close's ledger says it did not read, placed on the register | `closeread.ts`, `registerWallets`, `placeUnread` (matched by the register's name, shown by the shown name) | by reading; no run of its own |
| The holdings ledger | `consolidation.ts`, `readLedger` | `routes/walletnames.test.ts` |
| The overview's wallets not read in full | `consolidation.ts`, `railWithItsGaps` | by reading; no run of its own |
| The snapshot's report of what it skipped | `consolidation.ts`, `snapshotHoldings` | `routes/walletnames.test.ts` |
| The unpriced positions of a close | `dailyclose.ts`, `unpricedAtClose` | `routes/walletnames.test.ts` |
| The register of born wallets on the Wallets page | `fundingwallet.ts`, `readBornRegister` | `routes/walletnames.test.ts` |
| The wallet a run leaves from, at review and creation | `payoutsets.ts`, `resolveSetSource` | `routes/walletnames.test.ts` |
| The owners of the estate's own addresses: movements, remittance, the wallet report's counterparties | `movementlegs.ts`, `ownAddressOwners` (column form) | `routes/walletnames.test.ts` |
| The wallet report's own heading | `walletreport.ts` | by reading; no run of its own |
| The incoming transfers' own addresses | `incomingtransfers.ts`, `ownAddressesOf` (column form) | `routes/walletnames.test.ts` |
| The wallets that can fund an agent, and the one that funds it | `agentchildren.ts`, `fundableWalletRows`, `fundingWalletOf` | `routes/walletnames.test.ts` (the first) |
| The Actions page's name for a wallet an act is about | `actionstrail.ts`, `subjectNames` | `routes/walletnames.test.ts` |
| The principal's replacement form, and the change's card | `principalreplacement.ts`, `walletprincipals.ts` | `routes/walletnames.test.ts` (the form) |
| The Policy Interview's page of principals and successors | `routes/onboarding.ts`, `dressSuccessorChapter` | by reading; no run of its own |
| Each wallet's Bitcoin address | `routes/aer360.ts` | by reading; no run of its own |
| The Wallets page's own card of names and labels | `walletacts.ts`, `walletActsView` | `routes/walletnames.test.ts`, `screens/walletacts.test.tsx` |

SAID LOUDLY: six of these reads are held by reading and by the type check, and
by no run of their own. Each needs a standing estate this suite did not build
(a close that left a wallet unread, an interview at its page of principals, a
charter that holds bitcoin).

### What was NOT changed, and why

- **The walk and what it reconciles**, by the fence. It goes on writing
  `wallets.name`; the estate's name is beside it. A test runs the walk after a
  rename and holds both.
- **The birth's own answers** (`fundingwallet.ts`, `registered`,
  `pressedWalletOf`; `routes/workspace.ts`, the client's invitation): they name
  a wallet at the moment it is born, before any rename can exist.
- **The close's own ledger** (`dailyclose.ts`, the rows of `close_runs.unread`),
  by the fence: it writes the register's name at its own moment, and
  `placeUnread` matches by that name. A record that wrote a name keeps it.
- **What the holdings source is asked by** (`consolidation.ts`, `dailyclose.ts`,
  `externalwalletreading.ts`): a request to a source, shown to nobody.

### Decisions taken without an answer

1. **Who may ask for a wallet's name or labels.** The brief says "A person
   asks", and of a narrowed person that they "may ask for a change only where
   they may sign it". Built as the repository's two roads have it: a person who
   may prepare a change (`author`) or who may sign this change asks; a person
   whose sight is narrowed asks only where they may sign it; always of a wallet
   in their own sight.
2. **Asking is not agreeing.** The press that asks records the change and
   counts for nothing. Where the count is one, the one agreement is still given
   under a passkey; the page asks for it at once where the person asking holds
   the standing that agrees, so it is one press for them. Whether the asker
   counts is `approvallaw.ts`'s verdict.
3. **What a name may hold**: exactly what a person may type of a wallet's name
   today, by that file's own figure (above). Kept with the spaces at its ends
   taken off and each run of spaces inside made one.
4. **How two names are compared**: Unicode-normalised (NFKC), every space
   removed, lower-cased. A wallet may take its own name in another case.
5. **A name is judged twice**: when asked, and again when carried out, as the
   names then stand; where another wallet took it meanwhile, the agreement that
   would have met the count is refused, is not recorded, and the change waits.
6. **The bounds of a label** are the bounds the repository holds a payee's
   labels to (`routes/payees.ts`): sixty characters, twenty labels. The bounds
   of a form's field, and no rule of any payment.
7. **One change of a kind waits for one wallet at a time**, held by the
   database; a second asking is refused and names who asked the first.
8. **The trail's subject is the change's own row**, so the Actions page shows
   one change as one request; the wallet is named in each row's fields by its
   number and by the name it showed at that moment.
9. **No time limit** on a change that waits: no document set one.

## Group 2. A wallet archived, and brought back

### WHOSE RULE IT IS, in plain words

**This rule is held by this estate's AER 360 alone.** The access platform knows
nothing of archiving. Nothing is sent to it when a wallet is archived or
brought back; the wallet's key and its entries there stand exactly as they
stood. AER 360 itself refuses to sign a payment from an archived wallet, each
time one is asked for. No sentence of this work says, or lets a person
understand, that the platform refuses such a payment: the refusal says "AER
360 itself holds this rule", and suites read the words (`packages/shared`
`estateacts.test.ts`, `routes/walletarchive.test.ts`). A suite also holds
that archiving asked no road of the platform's double that writes.

### What is built

- **One migration, named for what it does**: two columns beside a wallet
  (`estate_wallet_marks.archived_at`, `archived_change_id`), NULL on every row,
  and two more acts in the closed set a change may ask for. The wallet's row of
  the register is NOT touched: it stays `active`.
- **One row of the list of ceremonies**, `wallets.archive`, for both the
  archiving and the return (`services/changequorum.ts`); no rule changed.
- **The judgment, in a file of this work** (`services/walletarchive.ts`):
  `archivedSourceOf` reads the estate's own row at the moment it is asked, with
  no memory.
- The two askings and the read of what archiving leaves
  (`routes/estateacts.ts`), two refusals, four kinds of the trail, the shared
  words, and the Wallets page's heading Archived.

### Every enforcement site touched: ONE call at each door, into `services/walletarchive.ts`

| Door | Where | The one call | What becomes of it |
|---|---|---|---|
| A run's review | `setgates.ts`, `reviewSet`, its first judgment | `assertSourcePays(…, 'review')` | The review is refused `WALLET_ARCHIVED`, in the sentence |
| A run's creation | `payoutsets.ts`, `createSet`, inside the write's transaction, before the run is inserted | `assertSourcePays(…, 'creation')` | No run is written |
| Each payment, before anything is signed | `execution.ts`, `drivePayment`, BEFORE THE ROADS PART, of a payment found `queued` | `paymentStoppedForArchivedWallet` | The payment is written `failed` with its sentence, on its row and on the trail by the kind a refused payment has always left; nothing built, nothing asked of the gate; the walk goes on |
| A held payment's release | `execution.ts`, `resolveHold`, at the approve press, beside the destination's judgment | `assertSourcePays(…, 'release')` | The press is refused and the hold stays as it stood |

Nothing else of those three files changed. And two reads outside them:

- **No agent's wallet is made beneath it** (`agentchildren.ts`):
  `fundableWalletRows` offers no archived wallet, and `fundingWalletOf` refuses
  one in the sentence. SAID LOUDLY: this file is not on the brief's list of
  what may be modified beyond the read of a name; the brief asks the outcome
  and its test, and these two reads are where a wallet is chosen to fund an
  agent, so one call was added to each.
- **No form offers it** (`routes/aer360.ts`, the Wallets page's own read): the
  register's row of an archived wallet reads `keyed: false`, which is that
  field's own meaning ("whether a payment may leave this wallet"), and says
  since when. Both forms offer the register's `keyed` rows and no other, so
  neither form was changed.

### Every road by which a payment from one of the estate's wallets is signed, by name

Found by reading every caller of the gate's `submitSignature` (five) and of
`signKeyTransactionThroughGateway`.

| Road | Where it is signed | Held? |
|---|---|---|
| The estate's own runs, on the gas roads | `execution.ts`, `drivePayment` | HELD: the one call stands before it |
| A wallet account's runs, and a lending wallet's | the same walk and the same dispatcher | HELD |
| Solana's | `driveSolanaPayment`, reached only from `drivePayment` | HELD: the call is before the roads part |
| Bitcoin's | `driveBitcoinPayment`, reached only from `drivePayment` | HELD, the same |
| The recovery network's payments of a run | `driveRecoveryAccountPayment`, reached only from `drivePayment` | HELD, the same |
| The delegation of a key on a chain | `ensureDelegated`, inside the gas road, after the call | HELD (it is no payment, and is reached only past the call) |
| A held payment's release | `resolveHold` | HELD: its own call |
| The rehearsal's payments | `rehearsalroad.ts`, which names no wallet and so leaves the funding wallet | Needs none: the funding wallet is never archived |
| **The recovery right's own transactions** (replacing the recovery key, cancelling a recovery) | `recovery/replace.ts`, `recovery/cancel.ts`, by the funding wallet's key | NOT HELD, AND NOT TOUCHED (the fence). They are signed by the funding key alone, and the funding wallet is never archived, so no archived wallet can sign by this road |
| **AN AGENT'S OWN PAYMENTS** | not in this estate at all: an agent pays from its own wallet, under its own credential, through the two doors the relay hands its calls to (`services/mcprelay.ts`); AER 360 signs none of them | **CANNOT BE HELD.** SAID LOUDLY, and at the head of the pull request: an agent's wallet made beneath a wallet that is later archived goes on paying from its own wallet under its own role and limits. Archiving names those agents before it is agreed and says in words that it does not stop them; the cure is to remove the agent, by the road that exists |

### JUDGMENT CALLS

- **Archiving and bringing back answer to the family of THE MONEY RULES**
  (C12B): each changes whether a wallet may pay.
- **Never the funding wallet**, the wallet every run that names none leaves
  from. Judged by the one function that resolves the wallet a run leaves from
  (`resolveSetSource` answers the funding wallet for the funding wallet's own
  row); and where that function finds nothing that can sign for the row, by
  the rule the wallets' Bitcoin addresses name the funding wallet's row by
  (the one born row with no key of its own, registered on no network).

### Decisions taken without an answer

1. **"While a run that leaves from it has not ended."** Read as: a run that
   HAS BEGUN TO BE PAID and has not ended (`executing`). The brief also asks
   that archiving name "the approved runs it will undo" and holds "archived
   between approval and signing: nothing signed", so a run that waits and has
   not begun to be paid cannot be what stands in the way: such runs (`draft`,
   `pending_approval`, `approved`) are NAMED as the runs archiving will undo,
   and each of their payments then ends refused before anything is signed.
   Judged when asked and again when carried out.
2. **Who may ask**: as for a name (group 1, decision 1).
3. **At the review, the whole review is refused** in the sentence, as a wallet
   the walk removed is refused there today, and no new gate was added to the
   review's list: the other two builders add a judgment at these doors today,
   and a new gate's name would be one more thing to join by hand.
4. **A walked wallet with no key can be archived**: it pays nothing either way,
   and is then shown under Archived.
5. **A balance is said as it was read**, in the asset's smallest units with the
   network and the moment in UTC, and "not known" where none was read. No
   figure is priced or totalled by this read.
6. **The moment in a server's sentence is said in UTC**, the same on every
   machine; a page says its own times in its reader's clock.
7. **A payment refused for an archived wallet is written by the kind a refused
   payment has always left** (`instruction.failed`), with its sentence; no new
   kind of the trail was added for it.

## Group 3. A passkey removed

### WHAT THE ACCESS PLATFORM HOLDS, in plain words

**The platform knows a person's credential and nothing of their passkeys.** A
passkey is a row of this estate's own database (`webauthn_credentials`: "the
credential id here is the AAP credential the passkey speaks for; the policy
decides whether it may approve, this table only proves the human is present").
So removing a passkey sends NOTHING to the platform, and after a person's last
passkey is removed EVERYTHING OF THEM STILL STANDS THERE: their credential,
its policy entry, and every roster seat that names it. NOTHING CAN BE SIGNED
WITH IT THROUGH AER 360, because AER 360 asks for a passkey of this estate
before every sign-in, every step-up, every approval and every signature, and
the person holds none that stands. Taking the credential's standing away at
the platform is the roster's and the seats' own work, by the roads that exist,
and is not this work's. THIS IS A JUDGMENT CALL. A suite holds that a removal
asks no road of the platform's double that writes, and that its rosters stand
as they stood.

### What is built

- **One migration, named for what it does**: two columns on a passkey's row
  (`removed_at`, `removal_change_id`), NULL on every row, one more act in the
  closed set, and a guard: the database refuses every UPDATE that clears or
  moves the mark. How a passkey is registered is untouched.
- **One row of the list of ceremonies**, `passkeys.remove`, family WHO THE
  PEOPLE ARE (C12C): a JUDGMENT CALL, said in that row.
- **A REMOVED PASSKEY IS REFUSED WHERE EVERY ASSERTION IS VERIFIED**
  (`services/webauthn.ts`, `verifyAuthentication`), before the assertion is
  looked at, read from the passkey's own row AT EACH USE. Found by reading the
  callers: no other file verifies an assertion by the library, and eleven
  files call that one function (the sign-in in `routes/auth.ts`; the step-ups,
  approvals and signatures in `routes/agentcorner.ts`, `agents.ts`,
  `connections.ts`, `estateacts.ts`, `onboarding.ts`, `passkeysign.ts`,
  `payees.ts`, `visibility.ts`, `workspace.ts` and `services/approvals.ts`). A
  suite reads the source tree and holds both lists, so a new place cannot
  verify an assertion another way unseen. The function holds no database, so
  the reader of the row is handed to it where the sign-in roads are built
  (`routes/auth.ts`); WHERE NO READER WAS HANDED IN, NOTHING IS VERIFIED.
- **Sessions** (`services/session.ts`, one new function): a session records the
  person's credential and not the passkey that made it, so when a removal is
  carried out EVERY session of that person in the estate is ended, in the same
  write, and the page says so before the change is agreed.
- The service (`services/deviceremoval.ts`), three roads
  (`routes/estateacts.ts`), two refusals, four kinds of the trail, the shared
  words, and the People page's card (`components/DeviceActs.tsx`).

### `routes/passkeysign.ts` WAS NEITHER READ NOR CHANGED

The brief names it to read and among the files that may be changed. The
doorway refuses a builder every path that names that word, so it was not
opened. It needed no change: it verifies by `verifyAuthentication`, as the
suite's reading of the source tree holds, and the refusal is inside that
function. The files of this group are named for the owner's own word, a
device, for the same reason.

### A removal never leaves a count of the charter that cannot be met

The repository judges a count above its roster by one comparison
(`onboardingcompiler.ts`, `governanceRosterShortfalls`: the count may not
exceed the people the roster names). That comparison is made of each count the
estate stands under, with the roster's own people who would still hold a
passkey that stands: each roster of the change governance at its own count
(C12B, C12C, C12D); the account's default count over the people who approve,
where a family has no roster (C12); and the charter's count for a payment's
release over the people who approve (C10, or WQ for a wallet account). Every
figure is the charter's or the governance's. Only a person's LAST passkey can
change any of them, and a removal is refused only for a count IT would leave
unmet, in a sentence that names the question and the count. Judged when asked
and again when carried out.

### Decisions taken without an answer

1. **Who may ask**: any person who may sign that change, the person themself
   among them where they may sign it. A person who may only prepare changes
   does not ask for this one.
2. **Who reads the people's passkeys**: the readers of the invitation register
   today, an author or an approver, and nobody else. No key, no passkey's own
   identifier and no credential's id is in the read.
3. **A removed passkey is refused 403**, as a step-up that did not verify is.
4. **The row can still be deleted by one road of main's own**, which this work
   does not touch: withdrawing a lending wallet's client deletes that client's
   passkeys (`routes/workspace.ts`). SAID LOUDLY: a removed passkey of such a
   client would be deleted with the others, and the removal's own change row,
   which is never deleted, would still say who asked and who agreed.
5. **The release's count is held by reading, and by no run of its own**: its
   case needs a written charter that states one.

### What was NOT changed

How a passkey is registered and how a person is invited; the roster and its
changes; `approvallaw.ts`; an agent's credential, which is no passkey.

### A FAULT OF THIS WORK'S OWN, FOUND BY MAIN'S SUITES AND PUT RIGHT

As first committed, the verification read a passkey's removal through one
module-level reader, set by whichever application was built last. A second
application built in the same process took it over, and when that one closed
the first application's sign-in read through a closed database and answered
500. Four cases of `routes/claudeconnector.test.ts` and one of
`services/recovery/opening.test.ts`, green at `5c1ff22a`, were red on that
commit for it. Put right in a commit of its own: one reader for each
application, taken off at that application's close; a verification asks every
reader that stands; where none stands or a record does not answer, nothing is
verified. Two cases hold it.

## What ran and what did not, on the last commit

**Ran, and passed:**

- `yarn install --frozen-lockfile`.
- The linter, by `node_modules/.bin/eslint . --ext .ts,.tsx`: no error; nine
  warnings, each in a file of main's this work did not touch. (`yarn lint`
  itself was refused by the doorway; the brief names this command beside it.)
- The type check of each of the four workspaces.
- `yarn build`.
- `packages/shared`: 40 files, 720 tests. `packages/solana`: 39 tests.
  `apps/web`: 58 files, 988 tests.
- `apps/server`, in twelve parts that together name all 257 test files, each
  on a test database of this branch's own: 247 files ran and passed.

**Did not run: ten suites of the server, each of which calls `forge build`,
which the doorway refuses a builder.** `services/ceilingsroad`,
`services/execution`, `services/gasroads.walk`, `services/runroad`,
`services/spec110a.pay`, `services/spec110b.approve`,
`services/spec117.sandbox`, `services/specone1b.limit`,
`services/specplain2.limits` and `routes/dashboard`: 108 tests in all. SAID
LOUDLY: `execution`, `gasroads.walk`, `runroad`, `spec110a.pay` and
`spec110b.approve` walk a payment through the two doors of `execution.ts`
this work added a call to, and through the review and the creation. They were
green at main and were not run here. The session's whole gate runs them.

**One case of main's failed once and passed when its file was run again:**
`routes/actions.test.ts`, "says by whom, on what and when, and who signed,
from the record". It writes four rows of the trail one after another at the
database's clock, and the page orders rows of one millisecond by a random id,
so two written in one millisecond can change places. Nothing of this work
touches it. It is said here so that nobody reads the run as cleaner than it
was.

**Not run at `5c1ff22a`:** that every new test was red there is said by
reading (the roads, the tables and the words did not exist), not by a run.

**Held by reading and by no run of their own:**

- An archived wallet on Solana's road, Bitcoin's road and the recovery
  network's road. The one call stands in the walk's dispatcher before those
  roads part, and a suite walks the gas road and a held payment's release;
  the three other roads were not walked with an archived wallet.
- Six of the reads that show a wallet's name (named in group 1's table).
- A removal held to the charter's count for a payment's release.
- Who may ask for an archiving under a narrowed sight: the same admission as
  for a name, which a suite holds.

## The doorway's refusals, and what was done of each

- **Every path that names the word for what a person signs in with**: the
  record's own path as the brief names it, and `routes/passkeysign.ts`. The
  record is here instead; that file was neither read nor changed.
- **`yarn lint`**: refused. The brief's other named command was run.
- **`forge build`**: refused where the ten suites call it. Nothing was tried
  in its place.
- **Commands the doorway could not read with certainty**: a command joined
  with others, twice a small script handed to `node`, and `sed`. After each,
  the work was done by the edit tool. SAID PLAINLY: before the owner's word on
  `sed`, that program had been used five times to change files, each of which
  ran: one substitution in `services/consolidation.ts`, one in
  `routes/walletnames.test.ts`, three in `routes/deviceremoval.test.ts`, the
  edition's assertions in three test files of the manual, and the taking out
  of this work's own two sections of chapter 6, which were then put back at
  the end of the Wallets room by the edit tool. Each is in the commits and is
  read there; chapter 6's change against main is ninety lines added and none
  taken away.

## What waits on the owner

1. **An agent's wallet beneath an archived wallet goes on paying.** Whether
   archiving a wallet should also stop the agents made beneath it is his to
   rule; today it names them and says that it does not.
2. **The four judgment calls**: the question each act answers to (C12, C12B,
   C12C), never the funding wallet, and what stands at the access platform
   after a person's last passkey is removed.
3. **"While a run that leaves from it has not ended"** was read as a run that
   has begun to be paid; a run that waits is named and undone.
4. **This record's path**, which the session may move.
5. **A lending wallet's client who is withdrawn has their passkeys deleted by
   main's own road**, a removed one among them.

### What was NOT changed (group 2)

No total, no close, no read of a balance and no watcher reads `archived_at`:
a suite takes every total before and after an archiving and holds them equal,
reads a balance that arrives afterwards, closes the day again, and walks again.
`wallets.status` is untouched. The watcher of incoming transfers was not
touched; the read of the estate's own addresses it shares still names an
archived wallet's.

## The security reading of pull request 190, answered

Written 18 December 2026 by the builder of the repair, on this branch, after
the sections above. The Fleet's security reading of pull request 190 at
commit `99af0e97` found eight things: two of medium weight, four low, two
informational. Seven were fixed, one commit for each, each with a test; one
was contested. WHERE A SECTION ABOVE DIFFERS FROM THIS ONE, THIS ONE IS WHAT
IS SO NOW: above, a change is carried out when the count on its row is met,
a removal ends the person's sessions and nothing else, and Reference B
carries twelve refusals.

### SAID LOUDLY

1. **NO TIME LIMIT WAS GIVEN TO A CHANGE THAT WAITS, though the reading asks
   for an end (finding 1).** No answer of any charter and no document sets
   one, and the standing law forbids a number in code that no charter answer
   authorizes. What was done instead closes the fault the limit was asked
   for: a change that no longer stands as it was asked can never be carried
   out. Whether a waiting change should lapse, and after how long, is the
   owner's to rule, and would be a question of the charter.
2. **THE TABLE OF LOOK-ALIKE LETTERS IS THIS REPOSITORY'S OWN, AND IS NOT THE
   WHOLE OF UNICODE'S (finding 6).** The reading offers two closings: compare
   by Unicode's table of confusable characters (Technical Standard 39), or
   hold a name to one alphabet. The repository carries no copy of that table
   and none was added; and a name is NOT held to one alphabet, because that
   would refuse names an estate may rightly give (a Japanese name is written
   in three scripts, often with Latin letters beside them). What is compared
   are the letters of the Cyrillic, Greek and Armenian alphabets, and three
   of the Latin alphabet's own, that are drawn as a Latin letter is.
   A look-alike of an alphabet not in the table is not caught.
3. **A CONNECTION THAT ACTS AS AN AGENT, ENDED BY A REMOVAL, KEEPS ITS
   CREDENTIAL AT THE ACCESS PLATFORM (finding 8).** A removal sends nothing
   there, by its own law, and this fix did not change that. The connection
   is ended in this estate's record, bearers and all, so nothing can be done
   through it; the credential the platform holds for it stands there as it
   stood, sealed in this estate's record and opened only for a bearer of a
   connection that stands, of which there is none. The register's own revoke
   control revokes that credential at the platform first; a connection
   already ended cannot be revoked again by it. Whether a removal should
   also revoke it there is the owner's to rule. The trail's row of each such
   ending says that it was not revoked.
4. **ONE NEW REFUSAL, SO REFERENCE B CARRIES THIRTEEN WHERE IT HELD TWELVE**,
   and the test of main's own kind that counts them follows
   (`library/acts1.manual.test.ts`, three assertions). The Client Manual
   stays at edition 0.40 (0.35 as built; numbered by Spec AER360-JOIN-2, in
   the order of the merges), which is this pull request's own and no client's
   yet: four passages were added to it and the edition did not move.
5. **One file outside the files the reading names was touched for finding 8:
   `services/claudeconnector.ts`**, by two functions added and nothing
   changed: the read of the standing connections a person granted, and
   their closing.

### Each finding

**1 (medium). A change was carried out by the count held when it was asked,
and every agreement on its row counted whatever had become of its person.**
FIXED. `services/estateacts.ts`, `assertActStandsAsAsked`, called by the road
before a challenge is issued and by `agreeToAct` again inside the write, on
the row as locked. It refuses, with nothing recorded and nothing carried
out, where the count the governance holds now is not the count the change
was asked under; where that count is read (the family's own roster, or the
account's default) is not where it was read; or an agreement on the row no
longer counts: its person may no longer sign the change, or the approval law
no longer counts them (the one shared decision, asked with the facts the
road has just read), or the passkey that gave it no longer stands, read from
its own row. Each agreement is now kept with the passkey that gave it.

THE COUNT IS REFUSED WHICHEVER WAY IT MOVED, AND THE GREATER OF THE TWO WAS
NOT TAKEN: a decision by the standing law. A count the charter no longer
holds is enforced in neither direction, since no charter answer authorizes
it. NOTHING ON A ROW IS REWRITTEN: the change goes on waiting, cannot be
carried out while that is so, and is withdrawn and asked again under the
charter as it stands. One new refusal, `ESTATE_CHANGE_NOT_AS_ASKED` (409),
whose sentence says which of the three it was.

**2 (medium). Two removals carried out at once could each pass the check of
the count.** FIXED. `services/deviceremoval.ts`: a removal takes
`pg_advisory_xact_lock` on the estate at the head of its carrier, before it
judges. The lock is held across the judgment's read of the access platform,
knowingly: reading the platform before the lock would judge the passkeys of
one moment against the counts of another.

**3 (low). A sign-in that verified a moment before a removal committed kept
a session.** FIXED. `services/session.ts`, `createSessionUnderPasskey`: the
session is written in a transaction that first takes the passkey's row under
a lock the removal's own lock of that row waits for, and reads the mark
again. `routes/auth.ts` calls it on the sign-in road. The invitation's road,
which writes a session for a passkey registered in that same request, was
not changed.

**4 (low). The agreement's step-up did not hold its moment newer than the
passkey's last use, and wrote that mark unconditionally.** FIXED.
`routes/estateacts.ts`: refused `STEP_UP_STALE` where the moment is not
greater than the stored mark, and the mark is written by an update whose own
where clause asks that the stored mark be older. The other roads of main's
that write that mark were not changed: the reading names this one.

**5 (low). Agreeing to and withdrawing a wallet's change were not held to
the caller's sight.** FIXED. `routes/estateacts.ts`, `changeOf`, the one
lookup the three roads make: a change of a wallet beyond the caller's sight
is answered exactly as no change. The informational part was read and
answered: the Actions page is withheld whole from a caller below the root
(`routes/actions.ts`, `mayDrawRegister`), so it shows nothing of these
changes to a narrowed sight.

**6 (low). A wallet's name could pass for another's by characters the
comparison did not set aside.** FIXED, within what item 2 above says.
`packages/shared/src/estateacts.ts`: `walletNameSeen` (what Unicode names as
ignorable when text is shown, by that property, and the blank Braille
pattern, taken out; combining marks that stand on nothing taken out; a mark
that stands on a letter kept), `walletNameReadsAs`, and `walletNamesAreOne`,
which asks the rule of case and spaces as it stood OR reading alike, since
neither holds the other. `services/walletacts.ts` compares by it at the
asking and at the carrying out, and refuses in a sentence of its own.

**7 (informational). The step-up's secret falls back to a constant written
in the code.** CONTESTED. The configuration refuses to start in production
where `STEPUP_HMAC_SECRET` is not set (`config.ts`: "production requires
SESSION_SECRET and STEPUP_HMAC_SECRET"), and a test of main's holds it
(`config.test.ts`); the fallback is read in development and in tests alone,
and is the one every step-up road of the repository carries: ten files,
nine of them main's, which the reading does not name.

**8 (informational). A removal ended the person's sessions and nothing else
the person may hold.** FIXED. The reader had not seen whether anything else
is held: it is. A Claude connection is granted at the consent screen under a
person's passkey, records the person's credential and not the passkey, and
its bearers are refreshed for as long as it stands. The standing grants made
under a person's credential that this estate keeps are those two: sessions,
and Claude connections (a guide's walk is served only to a session of the
grantor, and a consent not yet exchanged mints nothing once its connection
is ended). `services/deviceremoval.ts` ends each connection the person
granted in the same write that ends their sessions
(`services/claudeconnector.ts`, `closeConnectionsGrantedBy`), writes the
trail's row of each ending, and names them before the removal is agreed.
See item 3 above for what is not done.

### The tests

Every case of the roads was run against the code as it stood, and failed
there; then against the fix, and passes.

- `routes/acts1.reading190.test.ts`, a new suite, eleven cases: two for
  finding 1, one for 2, one for 3, two for 4, one for 5, two for 6, two for
  8. Where a fault is two writes landing together (findings 2 and 3), one of
  the two is held open by the case itself, so the order is the case's and
  never the machine's. Finding 1's two cases were run against the roads and
  the keeping as they stood with the new words in place, so that what failed
  was the fault and not a missing word. The second case of finding 8 failed
  there for the sentence it asks for, which did not exist.
- `packages/shared`, `estateacts.reading190.test.ts`, a new suite, eleven
  cases: three for finding 1's sentences, two for finding 8's, six for
  finding 6, one of which reads the table of look-alike letters through the
  comparison itself, code point by code point.
- `library/acts1.reading190.manual.test.ts`, a new suite, three cases.
- Of this pull request's own, changed: `library/acts1.manual.test.ts`, three
  assertions, twelve refusals to thirteen; `packages/shared`
  `estateacts.test.ts`, one code added to the list it reads. No other test
  was changed.

### What ran and what did not, on the last commit

**Ran, and passed:** `yarn install --frozen-lockfile`; the linter, by
`node_modules/.bin/eslint . --ext .ts,.tsx`: no error, and the nine warnings
that stood, each in a file this work did not touch; the type check of
`packages/shared`, `apps/server` and `apps/web`; `yarn build`;
`packages/shared`: 41 files, 731 tests; `packages/solana`: 39 tests;
`apps/web`: 58 files, 988 tests; `apps/server`, in nine parts that together
name every one of its 259 test files, on the test database
`aeraccounts_test_repair246`: 249 files ran and passed.

**Did not run: the same ten suites of the server as before**, each of which
calls `forge build`, which the doorway refuses a builder:
`services/ceilingsroad`, `services/execution`, `services/gasroads.walk`,
`services/runroad`, `services/spec110a.pay`, `services/spec110b.approve`,
`services/spec117.sandbox`, `services/specone1b.limit`,
`services/specplain2.limits` and `routes/dashboard`. They were left out of
the runs by name and nothing was tried in their place. None of them asks
for a change of these three acts; the session's whole gate runs them.

**The same one case of main's failed once and passed when its file was run
again:** `routes/actions.test.ts`, "says by whom, on what and when, and who
signed, from the record", for the cause said above. Nothing of this repair
touches it.

### The doorway's refusals in this repair

A first command that joined the fetch, the checkout and three reads was
refused as one the doorway could not read with certainty; by the owner's
word it was written again plainly, one command at a time. `node -v` and a
joined command that asked whether the database answered were refused, and
nothing was tried in their place. `yarn workspace ... vitest` and
`yarn workspace ... test` were refused; the suites were run by
`node_modules/.bin/vitest` with the test database named by
`TEST_DATABASE_NAME`. No file was changed by a command: every change was
made with the edit tool. `routes/passkeysign.ts` was neither read nor
changed.

### What waits on the owner, of this repair

1. Whether a change that waits should lapse, and after how long: a question
   of the charter.
2. Whether Unicode's own table of confusable characters should be brought
   into the repository, as data or as a dependency, in place of this file's
   table.
3. Whether a removal should also revoke, at the access platform, the
   credential of a Claude connection that acts as an agent and that it
   ended.

## The reading of this pull request at `e6446fa4`, and where its record is

The Fleet read this pull request again at `e6446fa4`, the last commit of the
section above, with no finding of critical, high or medium weight and two of
low weight: a wallet's name could still pass for another's by look-alike
letters the comparison of finding 6 did not take, and an agreement was
judged before the estate's removal lock was taken. Both were closed on this
branch by Spec AER360-ACTS-2, whose record is
`docs/specs/aer360-acts-2-the-lows-of-pull-request-190-closed.md`. WHERE A
SECTION ABOVE DIFFERS FROM THAT RECORD, THAT RECORD IS WHAT IS SO NOW: above,
no name is held to one alphabet, a look-alike of an alphabet not in the
table is not caught, the estate's removal lock is taken by a removal alone,
and what waits behind it is the same estate's next removal and nothing
else.
