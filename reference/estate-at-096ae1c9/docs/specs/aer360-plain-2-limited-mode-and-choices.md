# Spec AER360-PLAIN-2 — Limited mode and production mode; no sandbox anywhere a person reads; no allowance in all; a choice wherever the answers are known; a person's own limits enforced

*The record of Spec AER360-PLAIN-2, finished under Spec AER360-PLAIN-3. Written 12 December 2026. Repaired under Spec AER360-PLAIN-4 the same day: the section directly below, which also corrects four lines further down, each marked where it stands. Repaired again under Spec AER360-PLAIN-5 the same day: the first part of the same section, which corrects the lines of Spec AER360-PLAIN-4 it makes untrue, each marked where it stands. Repaired a third time under Spec AER360-PLAIN-6 the same day: the first part of the same section again, which corrects the lines of both earlier repairs it makes untrue, each marked where it stands.*

## Repaired by Spec AER360-PLAIN-4, by Spec AER360-PLAIN-5, and by Spec AER360-PLAIN-6

*Spec AER360-PLAIN-6: two commits above `7e03329`: `0fb550a` (group 1, a person is named by an invitation or by nothing) and the commit that carries this part (group 2, the record). Spec AER360-PLAIN-4: three commits above `7eb5b6b`, on this branch and in pull request 169: `f8a4e6e` (group 1, the one test), `5698354` (group 2, the law), and `bd8ed05` (group 3, the record). Spec AER360-PLAIN-5: two commits above `bd8ed05`: `3b477a7` (group 1, only the founder's own key is read as the founder) and the commit that carries this part (group 2, the record). Nothing rebased, nothing forced, no second pull request. The doorway refuses a builder the editing of a pull request's text, so this section is the full account, and each closing report says the same.*

### Spec AER360-PLAIN-6: a person is named by an invitation or by nothing

#### Read this first: what was not run, and where the brief and the code disagree

1. **Lint was not run.** The doorway refused `yarn lint` (rule 199 of policy q1-8c23b8e86282). A command the doorway refused is not run another way, so the second spelling was not tried. I read my own changes for an unused name: the suite's helper `accountReads` lost its last reader and is removed with it; I found no other. That is a reading and not a run.
2. **The type check was not run as a phase.** The doorway refused `yarn typecheck` (the same rule), and the second spelling was not tried. `yarn build` ran after the last change to any source and passed for all four workspaces; the server's build compiles every source of the server, its tests among them.
3. **The ten suites that stand on built contracts did not run**, as for the three builders before me: `services/specone1b.limit`, `services/spec117.sandbox`, `services/execution`, `services/runroad`, `services/gasroads.walk`, `services/ceilingsroad`, `services/spec110a.pay`, `services/spec110b.approve`, `routes/dashboard`, `services/specplain2.limits`. I did not ask for `forge build`. None of them carries a change of this repair. Read against this repair, which is a reading and not a run: of the ten only `specplain2.limits` writes an account whose charter records a person's limit, and it names its author and its colleague by an invitation, so nothing of it should now be refused; the others write no such account, so the law leaves by its first way out for them, as before.
4. **One test fails here that is not this work's**: `routes/frontdoor.test.ts`, "the LEDGER applied it", expected 56 and found 57, as the record below already says of the machine's shared test database.
5. **Where the brief and the code disagree, and the code is right.** Each is small, and each is taken the smallest way that keeps the ruling:
   - **A cause the brief does not name stays.** The brief says a credential the register attaches to no address is `unnamed` with the cause `no_invitation`, always. The code holds one more kind of such a credential: one whose every passkey the estate has retired, which has been `unnamed` with the cause `passkey_retired` since Spec AER360-PLAIN-4, and has its own test. It is refused either way. I kept its cause, because the trail's row then says what happened to that sign-in. "Always" is held of every credential with a current holder: however many or few of its kind the estate holds.
   - **The cause's sentence had to change, inside a file the brief fences.** The brief lets `services/sandboxlaw.ts` change "only where they hand the law what it no longer needs", and also says the cause `platform_unread` goes; that cause's word and sentence live in that file. And the sentence of `no_invitation` there ended "as at least one other sign-in of this estate was, and the estate holds no record of which of them is its founder’s", which is untrue of one such sign-in alone and would have been written on the trail's row. Both are changed there, with the paragraph of the file's header that says how a person is named.
   - **"The two suites that hand the law its stores" needed no change.** No suite but `specplain2.personlimit` handed the law a platform. `specone1b.limit` hands `{ odb: null }` and `specplain2.limits` goes by the roads; both compile unchanged.
   - **A refused review asks the platform less, not the same.** A review that refuses a run takes no gas quote for it. So the test that nothing new is read at the roads holds that no door of the platform is asked once more and that the account is read exactly as often, and not that the two reviews ask the same door for door.
   - **`estateCredential` and `addressTheEstateWasOpenedUnder` are typed by the whole context again.** Spec AER360-PLAIN-4 narrowed their types so that the law, which holds no whole context, could ask them. The law asks neither now. What they answer `addressesOfCaller` is unchanged to the letter.
   - **The brief said each new test but the last three is red at `7e03329`.** It is so. I ran the suite on `7e03329`'s product code with the new tests written and before any change to the product: 12 failing, 27 passing. The six new tests of this repair failed; the two tests of the words failed; and four tests of Spec AER360-PLAIN-5 failed, two of them only for the cause's new words and two for what they now hold of a lone key. The test of an estate with no person's limit on record passed there, as the brief says, and so did every test of a person named by an invitation, a shared sign-in, an agent and the engine's policy.

#### The finding, and how it is closed

The security reader's finding of medium weight on `3b477a7`, verified at `7e03329` before I relied on it. `personOfCredential` (`services/approverseats.ts`) named a credential the register attaches to no address by the address the estate was opened under **where it was the only such credential of the estate**. Nothing ties that one credential to the founder; the function's own comment said no record shows which credential the estate was opened under. So when the founder takes an invitation of their own, another person's key enrolled under no invitation becomes the only one of its kind, was read as the founder's, and was looked up under the founder's address. That person's own limit passed with nothing refused and nothing written.

The suite showed it before the repair, in the test "THE READER'S OWN CASE": the estate was opened under Ada's address; Ada and a named person each enrolled under no invitation; Ada takes an invitation of her own; the charter records five dollars for a named person and eight for Ada. On `7e03329`'s code a named person's key was read as `ada@meridian.example`: his six dollars, above his own five, were judged against Ada's eight, and counted in a day gathered under Ada's address.

It is closed in `personOfCredential` and nowhere else.

#### The one rule that now stands

**A person is named by the invitation their sign-in redeemed, or by nothing.** The estate has one sure record of who a sign-in is, and that is it. Everything else is an inference, and three repairs each left one way through by making one.

- **A sign-in is named only by the invitation it redeemed.** A credential with a passkey behind it that the register attaches to exactly one address, and that is that person's alone, is that person, as before.
- **Every other sign-in with a passkey behind it is unnamed, the founder's first key among them.** A credential the register attaches to no address is `unnamed` with the cause `no_invitation`, however many or few of its kind the estate holds. The law refuses it at the review of a run, at its creation and at the belt before anything is signed, with the refusal that already stood, `PERSON_LIMIT_SIGN_IN_UNNAMED`, and the trail's row at creation and at the belt. No new code, no new audit kind.
- **The cure is the founder's too**: a passkey enrolled under an invitation of their own.
- **Only on such a wallet.** All of this binds only where the wallet a run leaves from has an account whose charter records a limit for a named person. Everywhere else the founder's first key pays exactly as it did; two tests hold that, for an estate with no such limit and for another wallet of an estate that has one.

"Enrolled under no invitation" means what the register can see: no invitation that names an address. It holds a passkey bound by the account's key and a passkey bound under a link that was minted with no address, alike.

#### How each kind of credential is now read, at each of the three places

Only where the wallet a run leaves from has an account whose charter records a limit for a named person. This table replaces the tables of the two earlier repairs below.

| The credential that entered the run | At the review (`personLimitGate`) | At creation (`holdPersonLimitsAtCreation`) | At the belt (`assertRunWithinPersonLimits`) |
| --- | --- | --- | --- |
| **An agent**: no passkey of this estate behind it | No gate for a person; not held, not refused | Created; no lock, no row | Not held, not refused, no row |
| **A person named by an invitation**: the register attaches the credential to exactly one address and nobody else's key speaks for it. The founder is one such person once they hold an invitation that names them | Held to the limits the charter records for that address; no gate where it records none | The same, read again under the person's lock | The same |
| **Every sign-in enrolled under no invitation that names its person**, one or several, **the founder's first key among them** | The gate `person_limit` does not pass; every payment handed to it carries `PERSON_LIMIT_SIGN_IN_UNNAMED` on its own row, whatever its size; the review writes nothing | Refused 422 in the same sentence; nothing written but the trail's row `set.person_unnamed_refused`, subject the estate | Refused in the same sentence before anything is signed; the row `set.person_unnamed_refused`, subject the run, beside `set.execution_refused`; the payment keeps the sentence as its failure reason |
| **A shared sign-in** (two addresses share it, or another person's passkey also speaks for it) and **a retired passkey** | As `7e03329`: refused in the same sentence, each with its own cause | As `7e03329` | As `7e03329` |

The cause, in the refusal's detail and on the trail's row: "the sign-in that entered this payment was enrolled under no invitation that names its person, and AER 360 names a person only by the invitation their sign-in was enrolled under". The reader's word for it is `no_invitation`, as before.

**Nobody's day is gathered for an unnamed sign-in.** A named person's day is every credential the register gives that person by an invitation. A key under no invitation is in nobody's day, and no other key is gathered with it.

#### The access platform is no longer read by this law

`personOfCredential` asks the estate's own two records, the passkeys bound and the invitations redeemed, and nothing else. It opens no account key and calls no other service. So:

- The cause `platform_unread` is gone, with its sentence.
- `PersonLimitStores` carries the two stores and nothing else; `personLimitStoresOf` hands those; the two callers of the belt in `services/execution.ts` no longer hand the platform's client and the credential master.
- The law answers the same whether the platform answers or not. A test holds each of the three kinds of credential at each of the three places with the platform's fake asked nothing, and again with it offline.
- The review of a run on such a wallet no longer opens the estate's account key and calls the platform for this law.
- `addressTheEstateWasOpenedUnder` stays for `addressesOfCaller`, the caller it had before Spec AER360-PLAIN-4, answered exactly as before. `attributionOf` and `addressesOfCaller` are untouched.
- The one reading is still made before the transaction that creates a run opens (`createSet`) and handed in. Spec AER360-PLAIN-4 placed it there for the platform's sake; nothing is read at the platform now, and I left the reading where it is, as the smaller change.

An estate with no person's limit on record leaves by the first way out and `personOfCredential` is never called, as before.

#### What changed, by file

- `services/approverseats.ts`: `personOfCredential`, its type and its comment; the types and one comment each of `estateCredential` and `addressTheEstateWasOpenedUnder`, above. `PersonOfCredential` no longer has a `named` reading "by the account", nor the cause `platform_unread`. Nothing else of the file.
- `services/sandboxlaw.ts`: `PersonLimitStores` and `personLimitStoresOf` lose the platform's client and the credential master; the cause's word and its sentence; the call of `personOfCredential`; four comments. No line that judges a payment changed.
- `services/execution.ts`: its two callers of the belt hand two members fewer. `services/setgates.ts`, `services/payoutsets.ts`: a comment each; their code is unchanged, since both hand the law `personLimitStoresOf(ctx)`.
- `packages/shared/src/explain.ts`: the line beside the refusal.
- `services/questioncatalog.words.ts`, and the manual's chapters 5 and 17: the words, next.
- `services/specplain2.personlimit.test.ts`: below.
- Nothing is added to what the platform's policy engine is given; the test that holds the engine's policy byte for byte passes unchanged. No migration, no stored value, no column, no setting. The estate's own limit and its rule are untouched.

#### The words, before and after

The catalogue stays at version 24 and the manual at edition 0.25.

- **The help of PN2, and chapter 5's passage on PN2: one sentence each, the same sentence.** Before: "A sign-in two people share is refused from this account, and so is a sign-in enrolled under no invitation that names its person where your estate holds more than one of them, until each person has a passkey enrolled under an invitation of their own." After: "On an account whose charter sets limits for named people, a payment is entered only under a passkey enrolled by an invitation that names the person, the founder included."
- **The line beside the refusal** (`explain.ts`), and the same words in chapter 17. Before: "AER 360 holds each payment to the limits your company’s charter records for the one person who entered it, so it must know who that is. A sign-in two people share is refused from this account until each has a passkey of their own; an agent is not held to a person’s limit and is not refused for this." After: "AER 360 holds each payment to the limits your company’s charter records for the one person who entered it, so it must know who that is, and it names a person only by the invitation their passkey was enrolled under. A sign-in two people share is refused from this account, and so is a sign-in enrolled under no invitation that names its person, the founder’s own among them, until each person has a passkey enrolled under an invitation of their own; an agent is not held to a person’s limit and is not refused for this."
- **Chapter 17's passage on what the refusal means.** Before: "... a sign-in two people share, or one that another person's passkey also speaks for. A sign-in two people share is refused from this account until each has a passkey of their own." After: "... a sign-in two people share, one that another person's passkey also speaks for, or a sign-in enrolled under no invitation that names its person. AER 360 names a person only by the invitation their passkey was enrolled under, so the first passkey of your estate's founder is refused here as every other such sign-in is. Each is refused from this account until each person, the founder included, has a passkey enrolled under an invitation of their own."
- **The refusal's own sentence is unchanged.** It already gives the cure.

#### The tests

`services/specplain2.personlimit.test.ts`: 39 tests. It had 37; four are removed and replaced, six are new.

New, in the section "Spec AER360-PLAIN-6":

- **The founder's first key, the only sign-in of the estate enrolled under no invitation**, on a wallet whose charter comes to record five dollars for the founder's own address: not refused while no limit is on record; then refused at the review, at creation and at the belt in the sentence of `PERSON_LIMIT_SIGN_IN_UNNAMED`, with the trail's row at creation and at the belt, nothing signed, six dollars and five dollars and one cent alike. No address is read for the key and no day is gathered for it.
- **The same where the limit on record is another person's** and none is recorded for the founder's address: six dollars does not pass as the founder's.
- **The reader's own case**, above: the other's key, now the only one of its kind, is refused at the three places; no day is gathered for it; the founder, named by her invitation, has her own key and her own day, and the other's six dollars are no part of it.
- **The founder, after enrolling a passkey under an invitation that names their address**: named by it and by nothing else; six refused as `PERSON_LIMIT_EXCEEDED` at the review, at creation and at the belt under five recorded for that address, and five passes; six passes at the three places where the only limit on record is another's. The first key stays nobody's and is still refused.
- **On such a wallet the access platform's fake is asked nothing by this law**, at the review's door, creation's and the belt's, for the founder's first key, for a person an invitation names and for an agent; each is read the same with the fake offline; and a review by the founder's first key asks no door of the platform once more than the same review asked before any limit was on record.
- **Only on such a wallet**: the founder's first key pays from another wallet of the same estate, where no person's limit is on record, at the three places, and is the key refused from the wallet that has one.

Held as before and passing: an estate with no person's limit on record (the founder's first key pays, nothing new is read); a person named by an invitation; a credential two addresses share; a credential another person's passkey speaks for; a retired passkey; the agent; the engine's policy byte for byte.

#### Each existing test changed or removed, and why

All in `services/specplain2.personlimit.test.ts`. Each change carries a note where it stands, marked "(PLAIN-6)". No test was weakened or skipped.

**Removed and replaced:**

- "with five dollars recorded for that address, six is refused as PERSON_LIMIT_EXCEEDED at the review, at creation and at the belt, and five passes" (Spec AER360-PLAIN-4). It held the founder's first key named by the address the estate was opened under and held to its figure. **Replaced by the first new test above**, as the brief has it; what it held of a named founder is held again by the fourth new test, of a founder named by an invitation.
- "with no limit recorded for that address, six passes: the founder is named, and the charter holds them to nothing" (Spec AER360-PLAIN-4). It held the same key named and passed. Replaced by the second new test, which holds it refused, and by the last part of the fourth.
- "WHEN THE PLATFORM CANNOT BE READ, on such a wallet, the founder's own key is refused in the new sentence at each of the three places, and not passed" (Spec AER360-PLAIN-4). It held the cause `platform_unread`, and that a caller who hands the law no platform is refused. The cause is gone with the read, and no caller can hand the law a platform. Replaced by the fifth new test, which holds the key refused with the platform offline as with it answering.
- "ON SUCH A WALLET the platform is asked for the founder's address once by each reading, and never for a credential the register attaches to an address, nor for an agent" (Spec AER360-PLAIN-4). It held one read of the account for the founder's key and one more by a review. Replaced by the fifth new test: nothing is asked.

**Changed:**

- "AN ESTATE WITH NO PERSON'S LIMIT ON RECORD is read exactly as before": moved from the section "the platform is read only when it must be" into the section of this spec. Its name says "the founder's first key pays", and the note on its first line no longer calls that key "the one credential the law would have to ask the platform about". What it asserts is unchanged.
- "the sentence, to the letter" (Spec AER360-PLAIN-4): it held that the line beside the refusal contains "A sign-in two people share is refused from this account until each has a passkey of their own". It holds the line whole, as it now reads.
- "THE WORDS FOLLOW THE TRUTH, behind the help": it holds the new sentence in the help of PN2 and in chapter 5, that neither says "more than one of them" any more, and the three sentences of chapter 17's passage as they now read.
- "THREE PEOPLE ENROLLED BY THE ACCOUNT'S KEY UNDER NO INVITATION" and "TWO CREDENTIALS ENROLLED UNDER NO INVITATION" (Spec AER360-PLAIN-5): only the words of the cause they match. What they assert of several sign-ins is unchanged.
- "A LINK MINTED WITH NO ADDRESS NAMES NOBODY" (Spec AER360-PLAIN-5): its first assertion held the lone key named by the estate's address and held to five dollars; it holds that key unnamed. Its name ended "and the founder's key is the founder's only while it is the only one"; it ends "and each is refused, one of them alone as two of them together".
- "A PAYMENT ONE SUCH PERSON ENTERED IS NEVER COUNTED IN ANOTHER'S DAY" (Spec AER360-PLAIN-5): after one of the two takes an invitation it held the other's key, now alone, read as the founder's and given a day. It holds that key still refused with no day read for it; then the founder takes an invitation of her own, and the two days are held apart in both directions as before. Its name is changed to say so.
- The helpers: `lawStores` and `belt` hand the two stores alone; `refusedAtTheThreePlaces` takes the limits the charter comes to record, five dollars for Ada where a caller names none, as before; `of` is the suite's and no longer one section's; `askedDuring` and the cause's pattern are new; `accountReads` is removed with its last reader. The header gains a paragraph on this repair, and its line on how a person is named is corrected.

#### The phases, and what each printed

- `yarn install --frozen-lockfile`: "Done in 4.30s."
- `yarn lint`: **refused by the doorway; not run by either spelling.**
- `yarn typecheck`: **refused by the doorway; not run by either spelling.**
- `forge build`, `forge test`: not asked for.
- `yarn build`, after the last change to a source: "Done in 11.77s", all four workspaces.
- The shared package's suite: 35 suites, 657 tests, all passing.
- The Solana package's suite: 4 suites, 39 tests, all passing.
- The pages' suite: 50 suites, 856 tests, all passing.
- The server's suites, in eight parts, each run once on the code as committed in `0fb550a`: 185 suites; 3,683 tests passing; 1 failing (`routes/frontdoor.test.ts`, the ledger's count, above). Ten suites not run (above).
- `specplain2.personlimit` by itself: 37 passing before any change; 12 failing and 27 passing with the new tests on `7e03329`'s product code; 39 passing after.
- The two scans of `./ci.sh` (secrets, the money path) were not run as phases, and `./ci.sh` was not run as one command.

**Collisions with another builder's tests: none.**

#### Decisions taken without an answer, loudly

1. **A retired passkey keeps its own cause**, `passkey_retired`, and is not folded into `no_invitation` (above). Refused either way.
2. **The cause's sentence and the header of `services/sandboxlaw.ts` are changed**, in a file the brief fences more narrowly (above). Left as they were, the trail's row would have said something untrue of a lone sign-in.
3. **The words say "under no invitation that names its person"**, in chapter 17, in the line beside the refusal and in the cause, where the brief says "under no invitation". Spec AER360-PLAIN-5 decided so and the reason stands: a sign-in the register attaches to no address has often redeemed a link that was minted with no address, and "under no invitation" alone would be untrue of it. The help and chapter 5 say the brief's own sentence.
4. **The line beside the refusal and chapter 17 say why**: "it names a person only by the invitation their passkey was enrolled under". The brief asks them to say the whole of it; without the reason a founder reading the refusal could not tell why their first passkey is refused.
5. **The reading stays before the transaction** in `createSet` (above): the smaller change, and no transaction is made to wait for it.
6. **`estateCredential` and `addressTheEstateWasOpenedUnder` are typed by the whole context again** (above), read as "what `personOfCredential` alone reads".
7. **A test beyond the brief's list**: "Only on such a wallet", for another wallet of the same estate. The brief states the rule and lists no test of it for an estate that has a limit on another wallet.
8. **The founder's own invitation is modelled two ways in the tests**: onto a credential of her own, as the invitation road mints one today (the fourth new test), and onto the credential she already holds, as the register can also show (the reader's own case, and every test of this suite that names its author).
9. **Lint and the type check**: refused, and nothing run in their place.

**Calls the doorway refused or held**, none run again in the refused form: `yarn typecheck`; `yarn lint`; one line that assembled the suite's file with a program the doorway does not read (the owner's line said to change a file with the edit tool, and every change was then made with it); one line that named the test runner by a path outside the working folder (run again as the brief spells it).

#### What waits on the owner

1. **LOUDLY: a founder who has set limits for named people on an account enrols a passkey under an invitation of their own before paying from it.** From the ship, on a wallet whose account records a person's limit, the founder's first key is refused at the review, at creation and at the belt wherever no invitation names it, **alone as it may be**, and so is a run it entered that has not yet been signed. Until Spec AER360-PLAIN-5 that key was named and passed; under Spec AER360-PLAIN-5 it was refused only where a second such sign-in stood. This is the largest change a client will meet, and it is the ruling: no limit on record may pass in silence.
2. **LOUDLY: a record of the founder's own credential, written at an estate's opening, is what would let the first key be named later.** Nothing in this repository writes down which credential an estate was opened under. Such a record is a stored value, which this brief forbids. With it, the founder's first key could be named by that record with no inference; without it, the invitation is the only name.
3. **Production read before the ship, wider than the one Spec AER360-PLAIN-5 asked for.** For each estate whose charter records a person's limit: every credential with a passkey that no invitation attaches to an address, **where there is exactly one as where there are several**. Each of those people, the founder among them, needs an invitation that names them before the ship, or they meet the refusal first.
4. **A founder's first link may already name them, and that record deserves a reading against this finding.** As the code's own account has it (`invite.ts`, `services/founderemails.ts`, Spec AER360-SEAT-CASE; I read the two headers and ran neither): a founder born with `--email` holds an invitation row that carries their address, and `record-founder-emails`, run once per store by the owner, writes the address the estate was opened under onto an account's one redeemed row that carries none. A founder whose row carries their address is named by that invitation and is not refused. **But the second of those is itself the inference this repair removes from the law**: it takes the one row of its kind to be the founder's. Where the one blank row was another person's, that person now holds an invitation that names them by the founder's address, and this law reads them as the founder. I changed nothing there; it is outside this brief's fence and is not the reader's finding. The session's production read can tell: for each estate with a person's limit on record, whose sign-in the row named by the estate's own address is.
5. **The first key stays, and stays refused.** The invitation road gives the founder a credential of their own; the first key is not retired by it (the estate retires a credential only when a later invitation of the SAME address replaces one an earlier invitation of that address enrolled), still signs in, and is still refused on such a wallet. The founder pays from it under the new passkey. Nothing in this repository removes a passkey.
6. **The session's gate, whole**: lint; the type check; the ten suites on built contracts; `frontdoor` on a database of this branch's own migrations.
7. **Decisions 1 to 8 above**, each the owner's to turn over.
8. **What the two earlier repairs left waiting still waits**, but what this repair closes, each marked where it stands below: the law reads credentials, not passkeys; every other finding of the security reader; the description of pull request 169, to be replaced by the session from this section and the two below.

### Spec AER360-PLAIN-5: only the founder's own key is read as the founder

*What follows is the record of Spec AER360-PLAIN-5 as it was written, with the lines Spec AER360-PLAIN-6 makes untrue corrected where they stand, each marked. Its heading is one of them: no key is read as the founder now.*

#### Read this first: what was not run, and where the brief and the code disagree

1. **Lint was not run.** The doorway refused `yarn lint` (rule 199 of policy q1-8c23b8e86282). A command the doorway refused is not run another way, so the second spelling was not tried. I read my own changes for an unused name and found none, which is a reading and not a run.
2. **The type check was not run as a phase.** The doorway refused `yarn typecheck` (the same rule), and the second spelling was not tried. `yarn build` ran after the last change to any source and passed for all four workspaces; the server's build compiles every source of the server, its tests among them.
3. **The ten suites that stand on built contracts did not run**, as for the two builders before me: `services/specone1b.limit`, `services/spec117.sandbox`, `services/execution`, `services/runroad`, `services/gasroads.walk`, `services/ceilingsroad`, `services/spec110a.pay`, `services/spec110b.approve`, `routes/dashboard`, `services/specplain2.limits`. I did not ask for `forge build`. None of them carries a change of this repair. Read against this repair: `specplain2.limits` names its author by an invitation and has no run entered by a key enrolled under none, so nothing of it should now be refused; that is a reading and not a run.
4. **One test fails here that is not this work's**: `routes/frontdoor.test.ts`, "the LEDGER applied it", expected 56 and found 57, as the record below already says of the machine's shared test database.
5. **The brief said each new test but the last two is red at `bd8ed05`. One is not, and the code is right.** The test of the founder's own key, alone, passes on `bd8ed05`'s code too: a key that is the only one enrolled under no invitation was already named by the address the estate was opened under, held to five dollars and passed with no limit on record. What was wrong at `bd8ed05` was every OTHER such key, and those tests are red there. I ran the suite on `bd8ed05`'s product code with the new tests written and before the change: the four new tests of that moment failed (silence where three keys stand; six dollars passed under the founder's nine; five dollars passed for each of two keys; a day that held another person's payment), and so did the test of the words. The fifth new test (a link minted with no address) was written after the change and was not run on the old code; its last assertion is red there by construction, since both keys were read there as the founder.

#### The finding, and how it is closed

The security reader's finding of medium weight on `bd8ed05`. `attributionOf` (`services/approverseats.ts`) answers `account` for every credential the register attaches to no address and that has one holder. `personOfCredential` then named EVERY such credential by the address the estate was opened under, and gathered them all into one person. So a person who is not the founder, enrolled by the account's key under no invitation, and for whom PN2 records a limit under their own address, was never looked up under their own address. Where the charter recorded no limit for the founder's address, nothing was held, nothing was refused and nothing was written. Where it recorded one, that person was held to the founder's figure, and each one's payments were counted in the other's day. The suite showed it: its test of the founder's key held the author's, the approver's and the second approver's keys as one person.

It is closed in `personOfCredential` and nowhere else. A credential the register attaches to no address, with one holder, is named by the address the estate was opened under **only where it is the only such credential of the estate**. Where there are several, each is unnamed, with a cause of its own, and the law refuses each with the refusal that already stands. *(Corrected by Spec AER360-PLAIN-6: this left one way through, the security reader's finding on `3b477a7`. The only such credential is named by nothing either: it is unnamed and refused, as several are.)*

#### Which record shows the founder's credential: none does

I read for a record that ties one passkey's credential to the founder, and the repository holds none.

- **`workspace_credentials`** (`db/schema.ts`; written by `services/provisioning.ts`, read by `estateCredential`) holds two rows for an estate. `account_key` is the account's key itself, sealed; it is written with no `aapTokenId` (`sealAndStore(..., 'account_key', ..., {})`), and the account's key is no credential a passkey is bound to. `api_token` carries an `aapTokenId`, and it is the service credential provisioning mints for the estate's own calls, AFTER the estate is opened, under the name `aer-accounts`. It is no person's sign-in: the two roads that choose a credential for a person leave it out by that name (`roleBearingCredentialIds` and `authorshipEntry`, in `services/invites.ts`). So neither row is the credential the estate was opened under.
- **The founder's own credential is drawn up outside this repository**, by the birth script, before the estate holds a row (`services/invites.ts` and `services/founderemails.ts` say so). The link the founder then redeems was minted with no address until Spec AER360-SEAT-CASE.
- **Nothing else singles one credential out.** The audit rows `workspace.created` and `workspace.provisioned` carry no credential. `passkey.registered` and the birth standing (`recordBirthStanding`) are written for every enrolment alike. No column of `workspaces`, `webauthn_credentials` or `enrollment_invites` marks a founder. The order of rows is no record, and `approverseats.ts` infers nothing from it.

So the brief's second way stands: the founder's key is the only one of its kind, or nobody's. *(Corrected by Spec AER360-PLAIN-6: it is nobody's. Being the only one of its kind is no record either, and the reading above of which record shows the founder's credential, none, is why.)*

#### How each kind of credential is now read, at each of the three places

Only where the wallet a run leaves from has an account whose charter records a limit for a named person. This replaces the third row of the table of Spec AER360-PLAIN-4 below and adds one row; the other rows stand as they are. *(Corrected by Spec AER360-PLAIN-6, whose table above replaces this one: the third row below is gone, the fourth holds of one such credential as of several, and the fifth no longer has "the founder's key with the platform unread", since the platform is not read.)*

| The credential that entered the run | At the review | At creation | At the belt |
| --- | --- | --- | --- |
| **An agent**: no passkey of this estate behind it | As `bd8ed05`: no gate for a person; not held, not refused | As `bd8ed05`: created; no lock, no row | As `bd8ed05`: not held, not refused, no row |
| **A person named by an invitation** | As `bd8ed05`: held to the limits recorded for that address; no gate where none is | As `bd8ed05` | As `bd8ed05` |
| **The founder's own key**: the ONLY credential of the estate that the register attaches to no address, with one holder | Named by the address the estate was opened under, read from the access platform; held to the limits recorded for that address, and passed where none is | The same; the address is read before the transaction opens | The same |
| **A person enrolled under no invitation, where the estate holds more than one such credential** (the founder's own among them, since no record says which it is) | The gate `person_limit` does not pass; every payment handed to it carries `PERSON_LIMIT_SIGN_IN_UNNAMED` on its own row; the review writes nothing | Refused 422 in the same sentence; nothing written but the trail's row `set.person_unnamed_refused`, subject the estate | Refused in the same sentence before anything is signed; the row `set.person_unnamed_refused`, subject the run, beside `set.execution_refused`; the payment keeps the sentence as its failure reason |
| **A shared sign-in, a retired passkey, the founder's key with the platform unread** | As `bd8ed05`: refused in the same sentence, each with its own cause | As `bd8ed05` | As `bd8ed05` |

"Enrolled under no invitation" means what the register can see: no invitation that names an address. It holds a passkey bound by the account's key on the keyed road, and a passkey bound under a link that was minted with no address, alike. Whatever role the credential carries, it counts: an approver's or a reviewer's sign-in under no address is a person's sign-in the estate cannot say is not the founder's.

The new cause, in the refusal's detail and on the trail's row: "the sign-in that entered this payment was enrolled under no invitation that names its person, as at least one other sign-in of this estate was, and the estate holds no record of which of them is its founder’s". The reader's word for it is `no_invitation`. No new code and no new audit kind: the refusal, its sentence, its status and its row are those of Spec AER360-PLAIN-4, and its sentence already says the cure. *(Corrected by Spec AER360-PLAIN-6: the word stands and the cause's sentence is another, given in the part above; "as at least one other sign-in of this estate was" is untrue of one such sign-in alone.)*

**The founder's day is the founder's own**: that one key, together with any credential an invitation attaches to the same address. No other key is gathered into it. *(Corrected by Spec AER360-PLAIN-6: a key under no invitation is in nobody's day. The founder's day is every credential an invitation attaches to the founder's address, as for anybody.)*

**The platform is read less than before, never more.** Several credentials under no invitation are refused from the estate's own records, with the platform asked nothing; a test holds that. The one credential that can be the founder's is read at the platform as before. *(Corrected by Spec AER360-PLAIN-6: the platform is not read by this law at all.)*

**An estate with no person's limit on record is read exactly as before**: it leaves by the first way out and `personOfCredential` is never called.

#### What changed, by file

- `services/approverseats.ts`: `personOfCredential` and its comment, and nothing else. `attributionOf`, `addressesOfCaller`, `estateCredential` and every seat, roster and offer are untouched.
- `services/sandboxlaw.ts`, where it reads that answer: the cause's word in `PersonUnnamed`, its sentence in `UNNAMED_CAUSE`, and the paragraph of the header that says how a person is named. No line of code that judges a payment changed.
- `services/questioncatalog.words.ts` and the manual's chapter 5: the one sentence. Until this repair: "A sign-in two people share is refused from this account until each has a passkey of their own." Now: "A sign-in two people share is refused from this account, and so is a sign-in enrolled under no invitation that names its person where your estate holds more than one of them, until each person has a passkey enrolled under an invitation of their own." The catalogue stays at version 24 and the manual at edition 0.25. *(Corrected by Spec AER360-PLAIN-6: "where your estate holds more than one of them" is no longer so, and the one sentence is another; both are in the part above.)*
- `services/specplain2.personlimit.test.ts`: below.
- Nothing is added to what the platform's policy engine is given; the test that holds the engine's policy byte for byte passes unchanged. No migration, no stored value, no column, no setting.

#### The tests

`services/specplain2.personlimit.test.ts`: 37 tests, 5 of them new. *(39 since Spec AER360-PLAIN-6, whose part above names the tests of this list it changed or replaced: the fourth and the fifth below now hold a lone key refused, and the sixth, "the founder's own key, alone", is replaced.)*

- Three people enrolled by the account's key under no invitation, the estate opened under the address of one, and PN2 comes to record five dollars for another: not refused while no limit is on record; then refused six dollars at the review, at creation and at the belt, each in the sentence of `PERSON_LIMIT_SIGN_IN_UNNAMED`, with the trail's row at creation and at the belt, nothing signed, and one cent refused as six is. Each of the three is read the same, and the platform's fake is asked nothing.
- Where the charter also records nine dollars for the founder's address, such a person entering six is refused, and does not pass under the founder's nine.
- Two credentials enrolled under no invitation: both are refused in the sentence, at the review, at creation and at the belt, even five dollars that is within every figure, with the trail's four rows.
- A link minted with no address names nobody: a sign-in enrolled under one stands with those enrolled by the account's key, and the founder's key is named only while it is the only one.
- A payment one such person entered is never counted in another's day: while two keys stand under no invitation no day is read for either; once one of them holds an invitation of his own, the founder's day holds the founder's payments alone and his day holds his alone, in both directions.
- The founder's own key, alone: the two tests of Spec AER360-PLAIN-4, on an estate whose founder's key is the only one of its kind (below).
- Unchanged and passing: a person named by an invitation, a shared sign-in (two addresses; another person's passkey), a retired passkey, the agent, and the engine's policy byte for byte.

#### Each existing test changed, and why

All in `services/specplain2.personlimit.test.ts`. No test was weakened, skipped or deleted. *(Spec AER360-PLAIN-6: of the five tests named below as standing on the helper, the first, the second, the third and the fifth are since removed and replaced, and the fourth is kept; its part above says why of each.)*

- **The helper `founderEstate`.** It built a scenario's estate, whose three people are each enrolled by the account's key under no invitation, and called its author "the founder's own key": three people's keys read as one. It now gives the two approvers invitations of their own, so the author's key is the only one of its kind. The estate of three keys is kept beside it as `keyedEstate`, for the new tests. Five tests stand on the helper, and their own lines are unchanged but for the one named next:
  - "with five dollars recorded for that address, six is refused as PERSON_LIMIT_EXCEEDED at the review, at creation and at the belt, and five passes". **One assertion changed**: it held that the founder's `credentialIds` contain the author's, the approver's and the second approver's keys; it now holds that they are the author's key and no other.
  - "with no limit recorded for that address, six passes".
  - "WHEN THE PLATFORM CANNOT BE READ, on such a wallet, the founder's own key is refused".
  - "AN ESTATE WITH NO PERSON'S LIMIT ON RECORD is read exactly as before". It would pass on three keys as well; it stays on the founder's lone key because that is the one credential the law would ask the platform about, which is what the test holds was not asked.
  - "ON SUCH A WALLET the platform is asked for the founder's address once by each reading".
- **"THE WORDS FOLLOW THE TRUTH, behind the help"**: it holds the new sentence in the help of PN2 and in chapter 5, and holds of chapter 17 the sentence chapter 17 still says.
- The header gains a paragraph on this repair.

#### The phases, and what each printed

- `yarn install --frozen-lockfile`: "Done in 3.73s."
- `yarn lint`: **refused by the doorway; not run by either spelling.**
- `yarn typecheck`: **refused by the doorway; not run by either spelling.**
- `forge build`, `forge test`: not asked for.
- `yarn build`, after the last change to a source: "Done in 11.26s", all four workspaces.
- The shared package's suite: 35 suites, 657 tests, all passing.
- The Solana package's suite: 4 suites, 39 tests, all passing.
- The pages' suite: 50 suites, 856 tests, all passing.
- The server's suites, in eight parts, each run once on the code as committed in `3b477a7`: 185 suites; 3,681 tests passing; 1 failing (`routes/frontdoor.test.ts`, the ledger's count, above). Ten suites not run (above).
- `specplain2.personlimit` by itself: 32 passing before any change; 31 passing and 5 failing with the new tests on `bd8ed05`'s code; 37 passing after.
- The two scans of `./ci.sh` (secrets, the money path) were not run as phases, and `./ci.sh` was not run as one command.

**Collisions with another builder's tests: none.**

#### Decisions taken without an answer, loudly

1. **No record shows the founder's credential, so the founder's key is the only one of its kind or nobody's.** The id on the `api_token` row of `workspace_credentials` is NOT read as the founder's, for the reasons above. If the owner holds that it should be, the change is one line of `personOfCredential`. *(Corrected by Spec AER360-PLAIN-6: the founder's first key is nobody's, alone or not. That no record shows the founder's credential stands, and is what waits on the owner in the part above.)*
2. **The founder's own key is refused too where a second credential stands under no invitation.** *(Spec AER360-PLAIN-6: and where none does.)* That is the brief's own third test, and it is the largest change a client will meet: a founder who was named and held until this repair is refused on such a wallet from the moment a second sign-in of the estate stands under no address, and stays refused until each of them, the founder among them, holds an invitation that names them.
3. *(Overtaken by Spec AER360-PLAIN-6: nothing is counted. What this item says is not such a credential still holds: an agent, a shared credential and a retired one are each read as they were.)* **What counts as "under that rule"**: every credential with a passkey that the register attaches to no address and that has exactly one current holder, whatever its role, whether bound by the account's key or under a link minted with no address. Not counted: an agent (no passkey), a shared credential, and a credential whose every passkey the estate has retired, which is already refused for that and belonged to a person since given another.
4. **Several are refused before the platform is asked.** So with the platform unreadable, a credential that is one of several is refused for being one of several, and only the lone credential is refused for the unread platform. Both are refused; the cause on the trail differs. *(Overtaken by Spec AER360-PLAIN-6: the platform is not asked, and there is one cause for one such credential as for several.)*
5. *(Overtaken in part by Spec AER360-PLAIN-6: the lone key is in no day and is read at no platform, so the unevenness recorded here is gone. A person's day is every credential an invitation attaches to their address, the founder's as anybody's.)* **The founder's day keeps any credential an invitation attaches to the founder's own address.** That is the register's own attribution of a second credential to one person, as for anybody named by an invitation, and is not another person's key. The unevenness Spec AER360-PLAIN-4 recorded stands: a person named by an invitation under the address the estate was opened under is not read at the platform, so the lone key is not summed into THAT reading's day.
6. **The words say "under no invitation that names its person"**, in the help, the manual and the cause, where the brief says "under no invitation". In production the pages offer no keyed road, and a sign-in the register attaches to no address most often redeemed a link that was minted with no address: "under no invitation" alone would be untrue of it.
7. **"The manual's passage" is read as chapter 5's passage on PN2**, which is what the test of Spec AER360-PLAIN-4 calls by that name. Chapter 17 and the line of ours beside the refusal (`packages/shared/src/explain.ts`) are outside the fence and unchanged (below, what waits). *(Spec AER360-PLAIN-6 changed both, inside its own fence.)*
8. **The header of `services/sandboxlaw.ts` is corrected** in the one paragraph that says how a person is named, read as part of "where it reads that answer": left as it was it would have said every such key is the founder's.
9. **A cause of its own, and no new code or audit kind**: the brief has the refusal that already stands.
10. **Lint and the type check**: refused, and nothing run in their place.

**Calls the doorway refused or held**, none run again in the refused form: `yarn typecheck`; `yarn lint`; and one line of mine that listed the test files with patterns the doorway could not read with certainty (the owner's line said to write it plainly; I listed the folders with the list tool and wrote each filter out).

#### What waits on the owner

1. *(Closed by Spec AER360-PLAIN-6. This case was the security reader's finding on `3b477a7`: such a person is unnamed and refused now, as the founder's first key is. The two ways of closing it that this item names both stand in the part above: the invitation is the cure, and the record at the estate's birth is what waits.)* **The one case this leaves: a single person who is not the founder, enrolled under no invitation, alone.** Where the founder holds an invitation that names them, or holds no passkey at all, and exactly one other person's sign-in stands under no address, that person is read as the founder: held to the limits recorded for the address the estate was opened under, and not to any recorded for their own. Where none is recorded for the estate's address, their own limit passes in silence. Nothing in this repository can tell that person from the founder. Closing it needs either a record of the founder's credential written at the estate's birth (a stored value, which this brief forbids) or an invitation that names them (which the session's production read can arrange).
2. **Production read before the ship, for who is now refused.** On a wallet whose account records a person's limit, in an estate with more than one sign-in under no address, EVERY such sign-in is refused, the founder's own among them, and so is a run already entered that has not yet been signed. The session's read of production should list, for each estate whose charter records a person's limit, the credentials with a passkey that no invitation attaches to an address. Where there is more than one, each person needs an invitation that names them before the ship. Where there is exactly one, it is read as the founder's: confirm that it is (item 1). *(Corrected by Spec AER360-PLAIN-6: where there is exactly one it is refused too, and that person needs an invitation as the others do. The production read is item 3 of what waits in the part above.)*
3. *(Corrected by Spec AER360-PLAIN-6: nothing is counted any more. Every sign-in under no address is refused whatever others stand, and the founder is named only by an invitation that names them. That an old sign-in is not retired and still signs in stands.)* **An old sign-in keeps counting.** The estate retires a credential only when a later invitation of the SAME address replaces one an earlier invitation of that address enrolled. A person enrolled under no address and then invited onto a new credential keeps the old one, unretired, and it still stands under no address. So inviting everybody but the founder does not make the founder's key the only one: the founder is named again only when no other sign-in stands under no address, or when the founder too holds an invitation that names them. Nothing in this repository removes a passkey.
4. *(Closed by Spec AER360-PLAIN-6, on the owner's word in its brief: both say the whole of it now, in the words given in the part above.)* **Chapter 17 and the line beside the refusal still speak only of a shared sign-in.** Chapter 17's passage on `PERSON_LIMIT_SIGN_IN_UNNAMED` and the line of ours beside it say "A sign-in two people share is refused from this account until each has a passkey of their own". That is still true and no longer the whole of it. The brief fenced one sentence of the help and of the manual's passage; these wait on the owner's word.
5. **The session's gate, whole**: lint; the type check; the ten suites on built contracts; `frontdoor` on a database of this branch's own migrations.
6. **What Spec AER360-PLAIN-4 left waiting still waits**, but its item 3, which this repair closes as far as the records allow: a credential whose every passkey is retired is refused; the law reads credentials, not passkeys; every other finding of the security reader; the description of pull request 169.

### Spec AER360-PLAIN-4: a person's own limit never passes in silence

*What follows is the record of Spec AER360-PLAIN-4 as it was written, with the lines Spec AER360-PLAIN-5 makes untrue corrected where they stand, each marked, and then those Spec AER360-PLAIN-6 makes untrue, each marked with its name.*

### Read this first: what was not run

1. **Lint was not run, by either spelling.** The doorway's policy refused `yarn lint` (rule 199 of policy q1-8c23b8e86282). I asked whether the brief's second spelling could stand in for it and was answered no: a command the doorway refused is not run another way. The session's gate covers it. The lint rule most likely to bite is an unused name, and the type check does not look for one; I read my own changes for one and found none, which is a reading and not a run.
2. **`yarn typecheck` was refused the same way** (rule 199), after the answer above, and I ran nothing in its place afterwards. Before that refusal I had run the brief's own second spelling, the type check of each changed workspace by itself (the shared package, the server, the pages), and each passed on the product code as committed. `yarn build` ran after the last change to any file and passed for all four workspaces; the server's build compiles every source of the server, its tests among them.
3. **The ten suites that stand on built contracts did not run**, as for the builder before me: `services/specone1b.limit`, `services/spec117.sandbox`, `services/execution`, `services/runroad`, `services/gasroads.walk`, `services/ceilingsroad`, `services/spec110a.pay`, `services/spec110b.approve`, `routes/dashboard`, `services/specplain2.limits`. I did not ask for `forge build`. **Two of them carry a change of mine that I have not seen run**: `specplain2.limits` (group 1's one line) and `specone1b.limit` (one call, below). Both `services/execution.ts` callers of the belt are changed, and the suites that sign through them are among the ten; the belt's refusals are proven without them, in `specplain2.personlimit`.
4. **One test fails here that is not this work's**: `routes/frontdoor.test.ts`, "the LEDGER applied it", expected 56 and found 57, as the record below already says of the machine's shared test database. Neither the test nor the product was changed for it.
5. **The new tests were not run at `7eb5b6b`.** I did not check the old commit out to watch them fail. They are red there by construction: each reads `REFUSAL_MESSAGES.PERSON_LIMIT_SIGN_IN_UNNAMED` or calls `personLimitStoresOf`, neither of which exists at `7eb5b6b`, and the founder's key and the two shared credentials were each read there as nobody.

### The ruling

A named person, 12 December 2026, told that the limits a client sets for a named person were recorded and not enforced: "But that's not acceptable. Why would we set a limit and not enforce it?" And: "This has to be fixed immediately. You are able to tell who has made the payment by the mere fact that they have to sign into the wallet. Therefore, I reject this stupid [ruling;] we are enforcing everything that we say to the client or that the client has requested."

### The finding, and how it is closed

The security reader's finding of medium weight on pull request 169: `personLimitsOn` (`services/sandboxlaw.ts`) named the person who entered a run by `emailOfCredential`, and where that gave no single address it returned null. No limit was held, nothing was refused, nothing was written to the trail. That fell on a credential two addresses share, on one another person's passkey also speaks for, and on one enrolled by the account's own key with no invitation, which is how a founder enrols. So a limit could be on record, a person could enter a payment above it, and nothing was said.

It is closed in the law's one reading. `personLimitsOn` no longer answers null for a person it cannot name: it answers the limits held, or the sign-in that cannot be named (`PersonUnnamed`), or null where nothing binds. Each of the three places refuses the second.

### How each kind of credential is read, at each of the three places

Only where the wallet a run leaves from has an account whose charter records a limit for a named person. An estate with no such limit on record leaves by the first way out, as before, having read its charters once and nothing else.

| The credential that entered the run | At the review (`personLimitGate`, in `setgates.ts`) | At creation (`createSet`, `holdPersonLimitsAtCreation`) | At the belt (`assertRunWithinPersonLimits`, from `execution.ts`) |
| --- | --- | --- | --- |
| **An agent**: no passkey of this estate behind it | No gate for a person; not held, not refused | Created; no lock, no row | Not held, not refused, no row |
| **A person named by an invitation**: the register attaches the credential to exactly one address and nobody else's key speaks for it | Held to the limits the charter records for that address, as before; no gate where it records none | The same, read again under the person's lock | The same |
| **The founder's own key**: the only credential of the estate enrolled under no invitation, with one holder *(corrected by Spec AER360-PLAIN-5; until it this row read "enrolled by the account's key, under no invitation, with one holder", of every such credential, and each was read as the founder)* *(Removed by Spec AER360-PLAIN-6: no key is read as the founder. This credential is "a person the estate cannot name", the row below, and its table is in that spec's part above.)* | Named by the address the estate was opened under, read from the access platform; held to the limits recorded for that address, and passed where none is | The same; the address is read before the transaction opens | The same |
| **A person the estate cannot name** | The gate `person_limit` does not pass; every payment handed to it carries `PERSON_LIMIT_SIGN_IN_UNNAMED` on its own row; the review writes nothing | Refused 422 in the same sentence; nothing written but the trail's row `set.person_unnamed_refused`, subject the estate | Refused in the same sentence before anything is signed; the row `set.person_unnamed_refused`, subject the run, beside `set.execution_refused`; the payment keeps the sentence as its failure reason |

**A person the estate cannot name** is one of five *(four until Spec AER360-PLAIN-5, which adds the third)* *(four again since Spec AER360-PLAIN-6: the third below holds of one such credential as of several, in other words, and the fourth is gone with the read of the platform)*, and the refusal's detail and the trail's row say which:

- two addresses share the credential (the register attaches it to more than one);
- another person's passkey also speaks for it;
- the credential was enrolled under no invitation that names its person, and so was at least one other of the estate, so no record says which of them is the founder's *(Spec AER360-PLAIN-5)*;
- the credential was enrolled under no invitation and the address the estate was opened under could not be read from the access platform (not configured, not answering, or holding none);
- every passkey bound to the credential has been retired by the estate (`person.credential_replaced`). **This fourth is a decision of mine, below.**

### The new refusal

One new code, `PERSON_LIMIT_SIGN_IN_UNNAMED`, HTTP 422, beside `PERSON_LIMIT_EXCEEDED`. Its sentence, said whole at each of the three places:

> This account’s charter sets limits for named people, and AER 360 cannot tell which one person the sign-in that entered this payment belongs to, so the payment is refused. Each person enrols a passkey under an invitation of their own; the payment can then be entered again under a passkey that is one person’s alone.

It says "the sign-in that entered this payment" because at the belt the person pressing may be another. Its detail carries the cause in words, the credential, and the accounts whose charters set the limits; its provenance is the charter, PN2.

The line of ours beside it (`packages/shared/src/explain.ts`) *(as Spec AER360-PLAIN-4 wrote it; Spec AER360-PLAIN-6 made it say the whole, and its words now are in that spec's part above)*: "AER 360 holds each payment to the limits your company’s charter records for the one person who entered it, so it must know who that is. A sign-in two people share is refused from this account until each has a passkey of their own; an agent is not held to a person’s limit and is not refused for this." The code needed a line of its own there: without one the catch-all is said beside it, and the catch-all says the signing platform refused the payment, which is not true of this refusal.

One new audit kind, `set.person_unnamed_refused`, with its words in `ACTION_WORDS` ("Payment under a sign-in of no one person") and in a run's trail. It is written at creation and at the belt, as a person's limit writes one, by the same writer (`recordPersonLimitRefusal`, which chooses the kind by the refusal's code). A kind of its own was needed: the words of `set.person_limit_refused` say a payment was above a limit, and no figure was exceeded here.

### How an agent is told from a person

By the estate's own record of the passkeys bound in a workspace, `webauthn_credentials`, read by `passkeysBound`: a credential with no row there is an agent's. It is the first thing `personOfCredential` asks, before the register of invitations is read and before any address is asked for, so an agent costs the platform nothing and is not refused when the platform cannot be read. The rows are read raw, not as current holders: a retired passkey is still a passkey a person signs in with, so a credential whose only passkeys are retired is a person's and not an agent's. The existing test "AN AGENT IS NOT HELD TO A PERSON'S FIGURE" passes unchanged.

### When the platform is read

*(Corrected by Spec AER360-PLAIN-6: never, by this law. Everything below this heading told when the address the estate was opened under was read; nothing reads it for this law now. The one reading is still made before the transaction that creates a run opens.)*

Only on a wallet whose account's charter records a person's limit, only for a credential that has a passkey and that the register attaches to no address, only where that credential has one holder, and *(Spec AER360-PLAIN-5)* only where it is the only such credential of the estate. Never for an agent, never for a credential an invitation names, never for one two people hold, and never for an estate with no person's limit on record: a test holds that the platform's fake was asked nothing by any of the law's three doors for such an estate, and that a review on such a wallet by the founder's key reads the account exactly once more than the same review before the limit was recorded.

**Never inside the transaction that creates a run.** `createSet` makes the one reading with `personLimitsOn` before it opens the transaction and hands it to `holdPersonLimitsAtCreation` as `read`. Inside the transaction what is read is the person's day, under the lock, as before. So a creation by the founder's key on such a wallet reads the account twice for this law: once in the review that creation runs, once before the transaction.

Where the deployment keeps no answer store at all, no charter can record a limit, and a run passes as it did; the comment at that line of `personLimitsOn` says so.

### What changed, by file

- `services/approverseats.ts`: the decision `addressesOfCaller` has made since spec 91 is extracted, unchanged, as `attributionOf` (an invitation's address; the account's address; nobody, with why) and `addressTheEstateWasOpenedUnder`. `addressesOfCaller` reads them and answers exactly as it did. `estateCredential` is typed by the three members of the context it reads, so the law can ask the same read. New and exported: `personOfCredential`, whose one reader is the law. No seat, roster or other reader is touched. *(Spec AER360-PLAIN-6: the law no longer asks that read, and `estateCredential` and `addressTheEstateWasOpenedUnder` are typed by the whole context again.)*
- `services/sandboxlaw.ts`, a person's limits only: `personLimitsOn` and its three callers as above; `PersonLimitStores` gains the platform's client and the credential master, both optional, and **a caller that leaves them out can only be refused more**: without them the founder's address cannot be read, and the founder's key is refused, never passed. `personLimitStoresOf` builds the stores from the context. **`assertRunWithinSandbox` takes `people` as a required argument.** *(Spec AER360-PLAIN-6: the stores no longer carry the platform's client and the credential master, and no caller can hand them; `people` is still required.)*
- `services/setgates.ts`, `services/payoutsets.ts`, `services/execution.ts` (its two callers): they hand the law what it needs, and nothing else in them changes.
- `packages/shared/src/refusals.ts`, `explain.ts`, `actions.ts`, `runs.ts`; `apps/server/src/http.ts`, `services/audit.ts`, `routes/views.ts`: the new code with its sentence, its line, its status, and the new audit kind with its words and its place in a run's trail. These are the places Spec AER360-PLAIN-2 put `PERSON_LIMIT_EXCEEDED` and `set.person_limit_refused`, and no others.
- `services/questioncatalog.words.ts`: the help of PN2 gains one paragraph of one sentence, "A sign-in two people share is refused from this account until each has a passkey of their own." *(Spec AER360-PLAIN-5 makes that sentence true of a sign-in enrolled under no invitation too, in the help and in chapter 5; its words are in the part above. Chapter 17 says it as it was.)* *(Spec AER360-PLAIN-6: the one sentence of the help and of chapter 5 is another, and chapter 17 says the whole of it; the words are in that spec's part above.)* The Client Manual says the same sentence in chapter 5's passage on PN2, and chapter 17 lists the new refusal in the screen's words, what it means, and the line beside it. **The catalogue stays at version 24 and the manual at edition 0.25**: neither has shipped.
- `apps/web/src/test/onthepage.register.ts` is unchanged, and the pages' suite passes: no sentence of this repair reaches a page by a word written in a screen. The help's sentence is behind the help, which the register does not hold; the refusal's sentence and the trail's words reach a page through expressions already registered.
- Nothing is added to what the platform's policy engine is given; the existing test that holds the engine's policy byte for byte passes unchanged. No migration, no stored value, no column, no setting. The estate's own limit, the three trading bounds, the two-names work and the pull-downs are untouched.

### The tests

`services/specplain2.personlimit.test.ts`, on the plain harness with no built contract: 32 tests, 11 of them new. *(37 since Spec AER360-PLAIN-5, whose part above names the five it adds and the tests of this list it changed: those of the founder's own key now stand on an estate where that key is the only one enrolled under no invitation.)* *(39 since Spec AER360-PLAIN-6. Of this list, the tests of the founder's own key named by the address the estate was opened under, of that key when the platform cannot be read, and of one read of the account on such a wallet are removed and replaced: the key is refused, and the platform is not read. That spec's part above names each.)*

- A credential two addresses share, six dollars, on a wallet whose charter comes to record a limit: not refused while no limit is on record (reviewed with no gate, created); then refused at the review, at creation and at the belt, each in the new sentence, with the trail's row at creation and at the belt, nothing signed, and one cent refused as six is.
- The same credential paying from another wallet, where no person's limit is on record: not refused.
- A credential a second person's passkey also speaks for: refused the same way, whichever of the two signs in.
- A credential whose every passkey the estate has retired: refused, and the platform is not asked about it.
- The founder's own key: named by the address the estate was opened under. With five dollars recorded for that address, six is refused as `PERSON_LIMIT_EXCEEDED` at all three places and five passes. With no limit recorded for that address, six passes.
- The founder's own key when the platform cannot be read: refused in the new sentence at the law's three doors, with the trail's rows; refused the same where a caller hands the law no platform at all; passed where the deployment keeps no answer store.
- An estate with no person's limit on record: read as before, and the platform's fake was asked nothing.
- On such a wallet: one read of the account for the founder's key, none for a credential an invitation names, none for an agent, and the agent is still not refused with the platform unreadable.
- The sentence to the letter, the line beside it, the trail's words; and the words behind the help, in the catalogue and in the manual, at version 24 and edition 0.25.
- Unchanged and passing: the agent's test, and the engine's policy byte for byte.

*(Spec AER360-PLAIN-6: the test this paragraph speaks of is removed with the cause it held. The test that replaces it is held at the law's own three doors for the same reason.)* **The test of an unreadable platform is held at the law's own three doors, not through the roads.** With the platform's fake offline every road of the product refuses earlier and for its own reason (the session, the quota), so the roads cannot show this refusal; the doors the roads call can, and do.

### Each existing test changed, and why

- `services/specplain2.limits.test.ts` (group 1): one line. The stored row was read from `read.body.instructions`; `GET /v1/sets/:setId` answers with the run under `set` (`routes/sets.ts`, and `services/ceilingsroad.test.ts` reads it so), so it is read from `read.body.set.instructions`. What it asserts is unchanged. **I could not run it; the session's gate is what runs it.**
- `services/specplain2.personlimit.test.ts`: one call. `assertRunWithinSandbox(db, workspace, run)` left `people` out, to show that a caller who hands in no answer store holds the estate's limit alone. `people` is required now, so the call hands `{ odb: null }`, a deployment with no answer store, and asserts the same. Its header's sentence that a credential tied to no one person is held to nobody's figure is corrected.
- `services/specone1b.limit.test.ts`: the same one call, for the same reason. The estate's own limit is asked first and is what refuses there. **I could not run it** (it stands on the built contracts); the server's build compiles it.

No test was weakened, skipped or deleted.

### The phases, and what each printed

- `yarn install --frozen-lockfile`: "Done in 3.56s."
- `yarn lint`: **refused by the doorway; not run by either spelling.**
- `yarn typecheck`: **refused by the doorway.** Before that refusal, the type check of the shared package, of the server and of the pages, each by itself: no output, each passed.
- `forge build`, `forge test`: not asked for; refused to the builder before me.
- `yarn build`, after the last change: "Done in 30.55s", all four workspaces.
- The shared package's suite: 35 suites, 657 tests, all passing.
- The Solana package's suite: 4 suites, 39 tests, all passing.
- The pages' suite: 50 suites, 856 tests, all passing.
- The server's suites, in six parts, each run once on the product code as committed: 185 suites; 3,676 tests passing; 1 failing (`routes/frontdoor.test.ts`, the ledger's count, above). Ten suites not run (above). `specplain2.personlimit` was run again by itself after its last test was added: 32 passing.
- The two scans of `./ci.sh` (secrets, the money path) were not run as phases, and `./ci.sh` was not run as one command.

**Collisions with another builder's tests: none.** No run of mine was emptied under me this time.

### Decisions taken without an answer, loudly

1. **A credential whose every passkey the estate has retired is refused, not read as the founder.** The brief names three ways a person cannot be named; this is a fourth. `addressesOfCaller` offers the account's address to a credential with no current holder as well as to one with one. The brief warns that it does so for a credential with no passkey at all, and says to use the part of that read that fits. A credential whose only passkeys are retired belonged to a person who has since been given a credential of their own; this repository's sign-in reads no retirement, so that passkey still signs in; read as the founder it would be held to the founder's figure, or to none, and the person's own limit would pass in silence. So the founder's key is a key with exactly one current holder, and this one is refused. **The owner can turn this over** in one line of `personOfCredential`; the test is "A CREDENTIAL WHOSE EVERY PASSKEY THE ESTATE HAS RETIRED".
2. **An agent is told by the raw passkey rows**, for the reason just given, and not by the current holders.
3. **"Records a person's limit" is read as a figure for one payment or for a day.** An account that names a person and records for them no figure of either kind (only trading bounds, or nothing) sets no limit this law holds, so nobody is named, read or refused for it. Under today's catalogue a named person always carries a figure for one payment.
4. **Every payment is refused, whatever its size.** It is the sign-in that is refused, so one cent is refused as six dollars is. At the review each payment handed to the gate carries the refusal on its own row; a payment the estate's own limit already refused, or one with no price, is not also refused for this, as Spec AER360-PLAIN-2 has it for a person's figure, and the run is refused by that other gate. At the belt the refusal names no payment.
5. *(Overturned by Spec AER360-PLAIN-5: this decision was the security reader's finding on `bd8ed05`. It gathered every person enrolled under no invitation into the founder, so that a person's own limit passed in silence or they were held to the founder's figure. The founder's day is now the founder's one key, with any credential an invitation attaches to the same address, and no other key.)* **The founder's day is one day over every key the same rule gives the founder**: every credential enrolled by the account's key, under no invitation, with one holder, together with any credential an invitation attaches to the account's address. This follows the existing test that a person with a second credential of their own is one person. One unevenness is left on purpose: a person named by an invitation whose address is also the address the estate was opened under is not read at the platform (the brief forbids it), so the keys enrolled by the account's key are not summed into that person's day.
6. **A new audit kind, and a line of ours beside the refusal**, each because the existing words would have said something untrue of it (above).
7. *(Overtaken by Spec AER360-PLAIN-6: the law's stores carry neither.)* **The platform's client and the credential master are optional on the law's stores, and their absence refuses.** Making them required would have changed the agent's test, which the brief has pass unchanged.
8. **The refusal's code and status**: `PERSON_LIMIT_SIGN_IN_UNNAMED`, 422, beside the code it stands with.
9. **Lint**: asked, and answered that it stays unrun. **The type check**: refused after that answer, and nothing run in its place afterwards.

**Calls the doorway refused**, none run again in the refused form: a line that chained a command with the printing of its exit code (run again plainly, as the owner's line said); a script of edits handed to an interpreter (the edits were made one by one with the edit tool); a line that read a log with a program the doorway does not read (read with the read tool, as the owner's line said); `yarn lint`; `yarn typecheck`.

### What waits on the owner

1. **The session's gate, whole**: lint; the type check; the ten suites on built contracts, `specplain2.limits` with its one line put right and `specone1b.limit` with its one call among them; `frontdoor` on a database of this branch's own migrations.
2. **Production read before the ship, for who would now be refused.** From the deploy, on a wallet whose account records a person's limit, a run entered under a credential two addresses share, or one another person's passkey also speaks for, is refused, and so is a run already entered that has not yet been signed. The session's read of production for the charters that record such limits should also read, for those estates, the credentials that would fall there, so that each person can be invited before the ship and not meet the refusal first.
3. *(Closed by Spec AER360-PLAIN-5 as far as the estate's records allow: only the one credential enrolled under no invitation is read as the founder, and where there are several each is refused. The one case left, a single such person who is not the founder, is item 1 of what waits in the part above.)* *(Closed whole by Spec AER360-PLAIN-6: no such credential is read as the founder, one or several.)* **Any credential enrolled by the account's key under no invitation is read as the founder.** That is the repository's own attribution and the brief's. If a person other than the founder was enrolled that way onto a credential of their own, they are held to the limits recorded for the address the estate was opened under and not to any recorded for their own address. Their cure is an invitation of their own. The same production read can find them.
4. **The law reads credentials, not passkeys.** *(Spec AER360-PLAIN-6: this still waits, in other words. The founder's credential is read as the founder's only where an invitation names it; a person whose retired passkey still sits on a credential an invitation names is read as the person that invitation names.)* A person whose earlier passkey still sits on the founder's credential, its binding retired, still signs in under that credential and is read as the founder. Nothing in a run says which passkey entered it. Closing that is the sign-in's work, not this law's, and it is not attempted here.
5. **Decision 1 above**: a credential whose every passkey is retired is refused.
6. **Every other finding of the security reader** waits on the owner's ruling and is untouched.
7. **The description of pull request 169** is still to be replaced by the session, from the section below and this one.

## The text for the top of pull request 169

**The description of pull request 169 still reads as it did at opening, and this section is the text that replaces it.** The brief has the pull request opened at once and its text completed at the end. The doorway reads `gh pr view`, `gh pr checks`, `gh pr create` and `gh api <endpoint>` as a read; it refused `gh pr edit`, and `gh api` with a method. I tried no other spelling. I asked how the text should be completed, and the answer was the owner's ruling of 26 November 2026: a builder whose rewrite of a pull request's description is refused pushes its commits, leaves the description as it stands, and gives the new description's text in its closing report. So the whole text is in the closing report, and is kept here as well so that it is on the branch. The session replaces the description from this section.

### Begun by one builder, finished by another

Spec AER360-PLAIN-2 was begun by the builder aer360-plain-2, which ended at its limit of turns with nothing committed. Its folder was saved to this branch as the one commit `77fc94cb` (112 files), marked as work in progress. The builder aer360-plain-3 finished the spec from that commit, as new commits above it. Main (`093929c0`, pull request 167) was taken in as the merge commit `e36db83`, with no conflict; nothing was rebased and nothing was pushed by force. Everything main brought is as main has it.

| Group | What | Commit |
| --- | --- | --- |
| 1 | Main taken in; the draft pull request opened | `e36db83` |
| 2 | A person's own limits, proven by tests | `93cbc16` |
| 3 | The server's suites to the end | `f61a6b3`, and the sweep reported below |
| 4 | The pages | `d625516` |
| 5 | The whole | `374da4c`, and the commit that carries this record |
| 6 | The record | the commit that carries this record |

### Read this first: what is not proven here

1. **`forge build --root contracts` was refused by the doorway's policy.** I did not look for another way. The contracts were never built in my folder, so the contracts phase of the gate did not run, and neither did the ten suites of the server that stand on the gas roads, whose harness needs the built contracts: `services/specone1b.limit`, `services/spec117.sandbox`, `services/execution`, `services/runroad`, `services/gasroads.walk`, `services/ceilingsroad`, `services/spec110a.pay`, `services/spec110b.approve`, `routes/dashboard`, and the new `services/specplain2.limits`. The saved work changed two of them (`specone1b.limit`, `spec117.sandbox`) and I have not seen either pass.
2. **`services/specplain2.limits.test.ts` is written and has never been run.** It holds the walks that end in a signature: fifty payments of two dollars reviewed, created and signed by an estate whose row once held an allowance of ten dollars, and the same run refused with one payment of two dollars and one cent; five dollars signed and landed under a person's limit; a colleague's run released by the person and landed. Read it as unproven until the gate runs it. Everything of item 6 that is a refusal is proven without it (below).
3. **One test fails on this machine and will until the shared test database changes**: `routes/frontdoor.test.ts`, "the LEDGER applied it", expected 56 and found 57. It counts the rows of the migration ledger in the test database all three builders share against this branch's journal. This branch's journal has 56 entries, ending at main's 0055, and this work adds no migration. Another builder's branch has applied a migration of its own to that database. Run by itself it fails the same way. Neither the test nor the product was changed for it.
4. **`./ci.sh` was not run as one command**, and its two scans (secrets, the money path) were not run as phases. Every other phase was run by itself (below).

### The owner's rulings, in his words

Of the two states and the old word: "You are still talking about a sandbox. You are saying that we are running a sandbox in the manual. We are not. We are running a limited version that only enables $2 to be moved per transaction. Once the client is moved to production, that limit is removed. The manual needs to be adjusted everywhere for that, and the word 'sandbox' should be removed everywhere as well." And: "We onboard the client in a limited mode. Instead of testnet, we will call it limited mode. Then, once we are sure that the client can work with everything and that it is fully onboarded, we switch from limited mode to production mode. Therefore, we need a switch per client." And of 15 November 2026: "$2 means a $2 limit per transaction." Told on 9 December that the cap of US$100 in all would then go: "Okay, let's do that."

Of answers, 9 December: "We need to, wherever possible, have pull-down menus with options rather than free forms ... I want you to examine every single situation wherever we are asking a question. If we have the information as multiple choice, we need to have it on a pull-down and enable the user to select."

Of what stays on a page, 10 December: "The limit should be based on the explanations. The moment it's an explanation, it needs to be behind." And on 12 December, told that two warnings had been moved behind the help: "given that you have my rulings, why are you asking me again?"

Of a limit that is asked and not enforced, 12 December: "But that's not acceptable. Why would we set a limit and not enforce it?" And: "To be clear, this was not my ruling. This was a stupid ruling. It was made by an agent that impersonated me. This has to be fixed immediately. You are able to tell who has made the payment by the mere fact that they have to sign into the wallet. Therefore, I reject this stupid [ruling;] we are enforcing everything that we say to the client or that the client has requested."

Of an answer that does not come, 30 November: "When an answer does not come through, the builder has to take the most reasonable route to continue the work according to the script. It has to base its decision on what it can reasonably assume and say so loudly, so that we can review at the time of the pull request."

### Item 6: how a person's limits are held, loudly

- **It applies from the ship to every charter that already records such limits.** From the deploy, a payment a named person enters above a figure their account's charter records for them is refused, and so is a run already entered that has not yet been signed. The session reads production before the ship for the estates this touches.
- **The three places.** The review of a run (`personLimitGate`, read in `services/setgates.ts`: a gate named `person_limit`, with each refused payment on its own row), its creation (`holdPersonLimitsAtCreation` in `services/payoutsets.ts`, read again inside the transaction that writes the run, under a lock held for that person), and the belt before anything is signed (`assertRunWithinPersonLimits`, called through `assertRunWithinSandbox` in `services/execution.ts`, for an execution and for the release of a held payment). All in `services/sandboxlaw.ts`, by the code that holds the estate's own limit. In limited mode and in production mode alike.
- **The limit is read as a limit on what a person ENTERS, not on what a person approves or releases.** A run is held to the limits of the person whose passkey authored it (`payout_sets.author_credential_id`), whoever approves or releases it. A run a colleague with no limit entered is not held to the limit of the person who releases it. The owner can turn this over; the tests that would change are in `specplain2.personlimit.test.ts` under "the limit is on what a person ENTERS".
- **Who the person is.** *(Corrected by Spec AER360-PLAIN-4. Until it this line said: "A credential the estate ties to no one person is held to nobody's figure", of a credential two addresses share, one another person's passkey also speaks for, and one enrolled by the account's own key with no invitation. That reading was the security reader's finding on this pull request and is gone.)* The person is named by the estate's own attribution of a credential to an address (`personOfCredential`, on the read `addressesOfCaller` stands on): the invitation the credential redeemed, and, for the founder's own key, the address the estate was opened under. **A sign-in the estate cannot tie to exactly one person is refused** where the wallet's account records a limit for a named person, at all three places. The section "Repaired by Spec AER360-PLAIN-4, by Spec AER360-PLAIN-5, and by Spec AER360-PLAIN-6" above says how each kind of credential is read. *(Spec AER360-PLAIN-5: the founder's own key is the only credential of the estate enrolled under no invitation; where there are several, each is such a sign-in and is refused.)* *(Corrected by Spec AER360-PLAIN-6: the person is named by the invitation the credential redeemed, and by nothing else. The address the estate was opened under names nobody for this law, and the access platform is not read. Every sign-in with a passkey behind it that no invitation names is refused on such a wallet, the founder's first key among them, alone or not; a founder who has set limits for named people on an account enrols a passkey under an invitation of their own before paying from it.)*
- **"What Claude does through that person's own connection."** In this repository a Claude connection that acts does so as an agent, under the agent's own credential and through the platform's doors; it authors no run of the estate's. A connection granted to a person reads and guides; what is entered while it guides is entered on the person's own screen, under their own session. So "what Claude enters through that person's connection" is held as that person's own entry, and the test holds a second session of the person's own sign-in. **An agent is not a person here**: a credential with no passkey of this estate behind it is held to no person's figure and is not refused for it *(Spec AER360-PLAIN-4: told by the estate's own record of bound passkeys; until it an agent was told only by having no address)*.
- **"From that account."** The code ties no run to a wallet account; a run leaves from a wallet. The one link on record is the account's write receipt, which names the wallet. So a person's limits on an account hold the runs that person enters from the wallet that account's receipt names. Where two accounts name one wallet and both name the person, the tighter figure of each kind is held. An account whose receipt names no wallet is read as naming the estate's funding wallet. The code's own note records this as the foreman's decision of 12 December 2026 on the first builder's question.
- **The day is the day in UTC**, on which the run was entered. This repository counts no day for an account's own daily figure (the signing platform counts that one), so by the spec's words the day in UTC is used, and every sentence that speaks of it says so.
- **It only tightens.** The estate's limit, the account's own limits and every approval stand as they did. One payment is refused once: a payment the estate's limit refuses is not also said to be above a person's figure. A payment that carries no US dollar value cannot be held to a person's figure and is refused where one binds, never let through as nothing.
- **Nothing is added to what the signing platform's policy engine is given.** Held byte for byte, over the whole of `enginePolicy`, in `onboardingcompiler.test.ts` and under today's catalogue in `specplain2.personlimit.test.ts`.
- **The refusal and the trail.** *(Spec AER360-PLAIN-4 adds a second code and a second audit kind, `PERSON_LIMIT_SIGN_IN_UNNAMED` and `set.person_unnamed_refused`, for a sign-in the estate cannot tie to one person: see the section above.)* One new code, `PERSON_LIMIT_EXCEEDED` (HTTP 422). For one payment: "This payment is US$6, and ada@meridian.example may pay at most US$5 in one payment from this account: your company's charter set that limit for them. Make the payment US$5 or less, or have it entered by a person whose limit allows it." For a day: "This payment is US$4 and would take what ada@meridian.example has entered from this account today to US$9, and they may pay at most US$8 in one day: your company's charter set that limit for them. The day is counted in UTC. Make the payment smaller, enter it on another day, or have it entered by a person whose limit allows it." One new audit kind, `set.person_limit_refused`, written at creation (subject: the estate, since no run was written) and at the belt (subject: the run), with who was refused, whose limit, its figure and the payment's. The review writes nothing, as the estate's limit's review writes nothing.
- **The words.** Beside the question, on the page and outside its help: "AER 360 refuses a payment this person enters above these limits." In its help: that the limits are held by AER 360 when the person enters a payment, when the run is created and before anything is signed, the day counted in UTC, and that they are not yet a rule of the signing platform's own judges. The read-back says the same, per person. "Recorded and not enforced" is said of no money limit.
- **The trading bounds are untouched in what they do.** What is said of them is the sentence that stood at main, which was then said of every limit a person carried: it is now said of the trading bounds alone, with "limits" read "trading bounds", "payment" read "trade" and "figures" read "bounds" (`principalTradingBoundsGap`). The sentence had to be divided, because whole it said a money limit was not enforced.
- **The note in the code is corrected.** The notes that called "record it and say so" the founder's ruling say that the owner rejected it on 12 December 2026 and that what is asked is enforced.

**What the tests of item 6 found: the law needed no repair.** `specplain2.personlimit.test.ts`, 21 tests, on the plain harness with no built contract. *(Spec AER360-PLAIN-4: the security reader then found the repair those tests did not look for, and the suite holds it in eleven more tests; it has 32. Spec AER360-PLAIN-5 adds five; it has 37. Spec AER360-PLAIN-6 replaces four and adds six; it has 39.)*

### Item 3: the entries' figure for a day, a decision the owner may overrule

With no allowance to read, the signing entries of an estate in limited mode carry per day what the estate's charter states for a day.

| The estate | Before, per payment and per day | After, per payment and per day |
| --- | --- | --- |
| In limited mode, its charter states a figure for a day | The estate's limit (US$2); the allowance in all (US$100, or what its row held) | The estate's limit; the charter's own daily total (C3 on the estate's own entries, an account's own daily total on that account's entry) |
| In limited mode, its charter states no figure for a day, or no charter is written | The estate's limit; the allowance in all | The estate's limit; each entry keeps the figure it holds. On production after the run of 9 December that is US$100 for the entries of 19 estates and US$200 for two of the harness's companies |
| The same, for an entry that holds no figure for a day (a new one, or one standing at zero, which the platform reads as a wall) | The estate's limit; the allowance in all | The estate's limit; the figure Spec AER360-ONE-1b gave it, read from the row's former allowance column (US$100 by default) |
| In production mode | The charter's own figures | Untouched |

The receipt says which of the three a day's figure is. `bring-entries-to-limit` follows, dry first. **Item 2 says the allowance's column stays "unread", and item 3 says a new entry "is given the figure ONE-1b gives it today", which is that column's.** The saved work kept one read of the column, for that figure alone; it holds no run to anything. If the owner would rather a new entry were given another figure, that read goes.

### Every place a stored name is shown under a new word

What is stored and sent is unchanged in every case.

- **The realm's stored values**, `sandbox` and `live`: said "limited mode" and "production mode" (`modeSaid`, `storedNameShown`; `live` only where the field it stands in is the realm's).
- **Refusal codes shown beside a refusal, in a run's line, in the manual's reference and to Claude** (`refusalCodeShown`): `SANDBOX_PAYMENT_CEILING` as `LIMIT_FOR_ONE_TRANSACTION`; `SANDBOX_ALLOWANCE_EXCEEDED` as `ALLOWANCE_NO_LONGER_HELD`; `REHEARSAL_NO_SANDBOX_NETWORK` as `REHEARSAL_NO_REHEARSAL_NETWORK`; `REHEARSAL_NETWORK_NOT_SANDBOX` as `REHEARSAL_NETWORK_NOT_FOR_REHEARSALS`.
- **A stored failure reason** (`failureReasonShown`, on the Runs page): its code under its shown name; a row that names the allowance's refusal is read as the sentence the table holds today.
- **Among a refusal's specifics** (`storedNameShown`): `sandbox_only` as `test_network_only`; `sandbox_realm` as `limited_mode_networks`; `sandbox_bound` as `estate_limit`; `working_the_sandbox` as `working_within_the_limit`.
- **The review's gate** `sandbox_bound`: shown as "Within your estate's limit for one transaction".
- **The journey's stage ids, as handed to Claude** (`journeyStageIdShown`): `working_the_sandbox` as `working_within_the_limit`; `live` as `production_mode`. The concierge hands `mode` ("limited mode" or "production mode") where it handed the stored realm, and `inProductionMode` where it handed `live`.
- **Explain topic ids** (`explainTopicIdShown`), and the topics Claude is told it may ask for.
- **Article addresses** (`ARTICLE_ADDRESSES_RENAMED`): `authored:the-sandbox` at `authored:limited-mode`; `authored:the-sandbox-and-going-live` at `authored:limited-mode-and-production-mode`; `manual:14-going-live` at `manual:14-moving-to-production-mode`; `explain:working_the_sandbox` at `explain:working_within_the_limit`; `explain:live` at `explain:production_mode`. Each old address still finds its article.
- **The name written on a wallet account's entry from now on**: " — LIMITED MODE" where it was " — SANDBOX". An entry already named at the platform is not renamed.
- **One place left as main has it**: `screens/AgentCorner.tsx`, the refusal of an agent's removal, brought by pull request 167, shows a refusal's code as stored. No refusal of that road carries the old word, the brief keeps what main brought as it is, and the spec fences the agent's removal but for a sentence that says the old word.

### Every question examined for a choice, and what was decided

The catalogue's questions, by kind, and the fields of the screens.

- **Now a pull-down, where it was typed:** C11 (the people of the signing roster), P4, O4, AG6 (who runs the account), the person of each entry of PN2, all from the people already named, by name with the email beside it; A4 (the country), from the countries the server's own reading resolves; on the recovery right's set-up, the number of signers, the threshold from the numbers that count allows, and each officer's time zone; on the recovery check, the number of signers and the threshold of a replacement authority.
- **Already a choice, unchanged:** every single-choice and multiple-choice question (A9, A11, B4, C9, C10, C11A, C12 to C12D, C15, C19, D4, R1 to R3, W1, P2, T3, O3, X1, X3, X4, X7, X8, AG5, PN1, WQ, WA2); A5, the currency; the role in A8; the department in A8D; the principal and the successor of each wallet; the third party's title in WO2; the two checks in PN2; the network, the asset, the wallet and the payee wherever a screen asks them.
- **Typed, because the answer cannot be known:** a name (A1, WN, a department's name, the names in A8); the work email of a person being named for the first time (A8); a payee's or a venue's plain name and its address (P1, X1V); an amount (every money question, the amounts of PN2); a percentage (T4, X5, X6, the two bounds of PN2); a count (C14N); a description (the area of PN2); a waiting period; a date and time.
- **Typed, and named by the spec for a pull-down: the identity gate's "What industry is the company in?"** The spec asks for "the industries the identity verifier accepts". This repository holds no such list: the server takes any text of up to 200 characters, keeps it on the subject for identification, and sends the verifier none of it. A list written here would be invented, and would change what is stored. The code is right; the field stays typed. If the verifier publishes its list, the control becomes a pull-down of it.
- **For the owner to rule: C11C, C18, WA1, WO1 and WO2 each name a person by full name and work email, typed.** Each may name a person the census already names or one it does not. The owner's list names P4, O4, AG6, C11 and PN2, which choose among people already named; these five I left typed, as the saved work did.
- **"A typed value outside the list is refused by the server as before."** The server refused one such answer before this spec, and refuses it still: a person of PN2 the census does not name, at the compile. It never refused a country it could not read, or a roster's person outside the census, at the page; it does not begin to. Nothing is judged differently.

### The warning of item 6b, before and after, and the other sentences found

**Before:** inside `<Help about="the standing instruction">` on step 4 of the recovery right's set-up, with one other sentence. **After:** on the page, in a note beside the tick box and directly above "Confirm under my passkey": "With it off, the alarm asks and waits, and a recovery nobody answers completes when its period runs." Registered as a warning. The other sentence of that help ("With it on, the alarm and the cancellation are one motion and your officers are informed rather than asked.") stays behind.

Other sentences behind a help, on the screens of recovery and of onboarding, that state the consequence of an act that cannot be undone or say that a thing asked is not enforced. **None was moved.**

- `screens/RecoveryAnnounce.tsx`, help "announcing a recovery": "A recovery your own officers begin inside the window below is not cancelled under the standing instruction, and its alarm says who announced it." The consequence of announcing: a recovery in that window runs to its end.
- `screens/RecoveryOpening.tsx`, step 1, help "the operating key": "This key will own the account from the start: the account obeys it in ordinary use, and it alone can cancel a recovery while the waiting period runs."
- `screens/RecoveryCheck.tsx`, help "replacing the recovery authority": "The chain waits your account's own waiting period before anyone can apply it, and the proposal raises an alarm as a recovery does."
- `screens/Onboarding.tsx`, the help of PN2: "A person's own slippage and price-deviation bounds, and the checks required of their trades, are recorded against the charter and not enforced: the policy engine has no rule that can be pointed at one person's credential." A thing asked that is not enforced; the next spec's.
- `screens/Onboarding.tsx`, the help of P4, O4 and AG6: "The name is recorded against this account's charter and is not policy: it grants nothing, approves nothing, is named in no rule, and no invitation is sent from it." A thing asked that decides nothing.

### The catalogue's new version and the manual's edition

The catalogue is version 24. Held against its version 23 twin: the same questions in the same order, each in its part and of its kind; no question's own sentence changed; the help changed for B1 (the two states by their names) and PN2 (a person's limits are enforced; the person is chosen), and for no other. An interview begun under version 23 is served and read back as version 23 asked it. The Client Manual is edition 0.25, written "0.25" as main writes "0.24"; chapter 18 gives the edition's account.

### What I found wrong in the saved work, and how I repaired it

1. **No test proved item 6.** Written (group 2). The law itself needed no repair.
2. **Two files named a suite that did not exist**, `specplain2.catalog.test.ts`. Written.
3. **The rehearsal could no longer pass.** With the allowance's road removed, the saved work recorded every line that turns on a running total as unproven, and on that list an unproven line is a finding. Every Policy Interview states a figure for a day, so the acceptance rehearsal of every charter would have failed where it passed before, and the existing end-to-end test, which asserts a pass, failed. The spec changes nothing of what a rehearsal decides of a sound estate. Such a line is now recorded as not applying in limited mode, in words, and is no finding (`services/rehearsalreplan.ts`). **A decision the owner may overrule:** under the other reading the line stays a finding and no rehearsal of a charter with a daily figure passes.
4. **Lint failed**: `services/concierge.ts` kept an import it had stopped using. Removed.
5. **One sentence of the manual failed the spec's own fence**: chapter 6 said in one sentence that an estate holds bitcoin on the Bitcoin network "in limited mode as in production mode, and the Bitcoin test network is offered to no estate". True, and the only sentence of the library that spoke of a test network and of limited mode together. It is two sentences now.
6. **The pages' suite had never been run**: 11 failures in 4 suites, each a test or a register entry that still said what the spec changed. Repaired by the truth (group 4).
7. **Three suites of the server past where the sweep stopped asserted the old sentences**: `rehearsalreplan`, `rehearsalroad`, `sandboxrealm`. Repaired by the truth (group 3).
8. **Tests of the spec's list that were missing** and are written: the server's walk of every article of the library, every refusal and what the concierge hands Claude; the shared choices; the server's half of the pull-downs; the banner; no line of an allowance on the home page and on Wallets; the review; the pull-downs on the pages; the sentence beside PN2; the warning.

### Each existing test changed, and why

**By the first builder, in the saved work** (20 files; each change carries its own note at the place, marked "(PLAIN-2) Before:", saying what the test asserted and why it changed): `library/library.test.ts`, `library/manual.test.ts`, `routes/billingactivation.test.ts`, `routes/concierge.test.ts`, `routes/journey.test.ts`, `routes/networkdoors.test.ts`, `routes/rehearsal.test.ts`, `routes/specone1b.bitcoinlimit.test.ts`, `routes/transit.test.ts`, `services/charterceilings.test.ts`, `services/onboardingcompiler.test.ts`, `services/rehearsal.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts`, `services/specshort1.catalog.test.ts`, `set-sandbox-allowance.test.ts`, and in the shared package `connector.test.ts`, `explain.test.ts`, `journey.test.ts`, `nointernalcitations.test.ts`. They are of three kinds: a sentence item 1 reworded; the allowance of item 2, where a test that held it now holds that it is gone; and the entries' figure for a day of item 3. I read the notes of those I ran and did not rewrite them. Two of the twenty, `spec117.sandbox` and `specone1b.limit`, I could not run.

**By me:**

- `services/onboarding.test.ts`: one test was named "the read-back says, per person, that a principal's limits are not enforced" while it asserted the new sentence. Its name and note tell the truth, and it asserts that "recorded and not enforced" is not said.
- `services/rehearsalreplan.test.ts`: the ceiling's line asserted "the bound of US$100 on a single payment stands in its place until the estate goes live" and "takes effect at transit"; it asserts the sentences of item 1. "The day's total meets the sandbox allowance in all" asserted a run past the allowance refused `SANDBOX_ALLOWANCE_EXCEEDED`; it asserts the line recorded as not applying, with nothing submitted.
- `services/rehearsalroad.test.ts`: the client's-act sentence asserted "Work the sandbox: ..."; it asserts "Work within your estate's limit: ...". "The allowance's line is bounded by what a run carries" asserted the road for the allowance; it asserts that the re-plan records the day's line as not applying whatever the row's column holds. The end-to-end list asserted the day's line matched and denied under the allowance's code, and at least four lines proven by a transaction; it asserts the line not applicable, three lines proven by a transaction, and the list passing with no finding.
- `services/sandboxrealm.test.ts`: two tests asserted the write door's cause matched the old word; they assert "an estate in limited mode". The read-back's sentence asserted the old words; it asserts the sentence of item 1, to the letter.
- `library/manual.test.ts`: asserts the two sentences of chapter 6 where it asserted the one.
- `apps/web/src/emblems.test.tsx`: the arrival note asserted "Estate: live."; it asserts "Estate: in production mode."
- `apps/web/src/screens/aer360.test.tsx` and `fundingwallet.test.tsx`: each asserted the allowance's line on its page; each asserts that the page says no line of an allowance and does not ask the old door.
- `apps/web/src/test/onthepage.register.ts`: the register follows the pages (the component of the allowance gone; codes and stored names as shown; the reworded sentences; the sentence beside a question; the warning, as a warning).

No test was weakened, skipped or deleted to pass.

### Changed outside the wording of the spec's fences, and why the spec could not stand without it

- `routes/workspace.ts` and `packages/shared/src/wire.ts`: the session's workspace carries `perTransactionLimitUsdCents`, because item 1 has the banner say the estate's own figure from its own row; and the allowance's read is removed with its line (item 2). The wire also carries the page's `people`, `peopleField` and the gate `person_limit`.
- `routes/views.ts`, `packages/shared/src/runs.ts`, `actions.ts`, `services/audit.ts`, `http.ts`: the new audit kind's place and words in a run's trail, and the new code's status (item 6 names one code and one audit kind).
- `services/estatelimitroad.ts`: the fence keeps it but for a sentence a person reads, and item 3 names "`bring-entries-to-limit` with its service", which lives in that file.
- `services/rehearsalreplan.ts`, `rehearsalroad.ts`, `rehearsalprobes.ts`, `rehearsalports.ts`, `rehearsal.ts`: the rehearsal's road for the allowance (item 2) and its sentences.
- `apps/server/src/test/personLimits.ts`: a fixture of the tests.

No migration, no stored value, no column, no setting, no dependency. The read of `git diff --stat c4df7edd` found no changed file that needed putting back.

### The phases of the gate, and what each printed

- `yarn install --frozen-lockfile`: done.
- `yarn lint`: 0 errors, 5 warnings, each in a file this work does not touch.
- `yarn typecheck`: all four workspaces pass.
- `forge build --root contracts` and `forge test --root contracts`: **not run. Refused by the doorway's policy.**
- `yarn build`: passes.
- The shared package's suite: 35 suites, 657 tests, all passing.
- The Solana package's suite: 4 suites, 39 tests, all passing.
- The pages' suite: 50 suites, 856 tests, all passing.
- The server's suites, run in six parts after the last change to any code: 185 suites; 3,665 tests passing; 1 failing (`routes/frontdoor.test.ts`, the ledger's count, above). **Ten suites not run** (the gas roads, above).

### Collisions with another builder's tests, counted

Every builder's run on this machine uses one test database and empties it before each test. **Ten of my runs were emptied under me.** Each looked like 401s, 503s, 500s, "workspace not provisioned", a deadlock or a foreign-key failure inside a scenario's own setup, in suites that share nothing else. Once a six-dollar payment was priced at US$8.40, because another run's rate for the coin was read: six times 2,800 over 2,000. Each collided suite was run again and passed, and neither test nor product was changed for any of them. The suites that collided at least once: `specplain2.personlimit` (three times), `rehearsalroad` (four times), `transit` (twice), `sandboxrealm` (twice), `sets`, `approvals`, `charterceilings`, `rehearsal`, `securitycontactroad`, `signinggroup`, `sol114.walk`, `spec106.walk`, `spec107a.walk`, `spec107b.walk`, `spec110a.walk`, `spec111a.walk`, `spendrollups`, `valuelock`, `visibility`, `walletreport`, and the suites of `recovery` (`drill`, `opening`, `payment`, `unconfirmed`, `watcher`, `watcher.reread`). The message of commit `f61a6b3` says "the eighth collision so far" where it was the ninth. An eleventh, of another kind, is `frontdoor`'s ledger count, above, which does not pass on a rerun.

### Decisions taken without a full answer, and what was refused

- **The pull request's text.** Asked; answered by the owner's ruling of 26 November 2026. What I did: this section and the closing report.
- **A test database of this builder's own.** Asked; the answer was no. I kept to the shared database and counted.
- **`forge build --root contracts`**: refused by policy. Not run another way.
- **The identity gate's industry**: no answer sought; the code holds no list, so the field stays typed. If the owner wants a list, it must be given.
- **The rehearsal's line for a running total**: no answer sought; not applicable, so that a sound estate's rehearsal passes as it did.
- **The split of the manual's sentence in chapter 6**, rather than a looser fence.
- **Calls refused for their form**, none run again in the refused form: a line chaining a log, a diff holding a substitution of a command, and the push; a line using a program the doorway does not read; a command naming a file outside the working folder; a pattern holding a backtick. One search timed out at the doorway and was not needed. The first merge call was held and did not run in the hold's time; the merge that ran is the brief's own `git merge origin/main`, so the merge commit carries the default message.
- **A path the policy refuses by its letters**: the tests' global setup file could not be read by name. I did not need it.

### What waits on the owner

1. The session's run of the whole gate, with the contracts built: the ten suites not run here, `specplain2.limits` for the first time, and `frontdoor` on a database of this branch's own migrations.
2. Production read for the charters that record a person's limits, before the ship.
3. Item 6, as read: a limit on what a person enters; the day in UTC; a run tied to an account through the wallet its receipt names. *(Corrected by Spec AER360-PLAIN-4: this line also listed "a credential tied to no one person held to nobody's figure". The owner ruled on it on 12 December 2026; such a sign-in is now refused, and what of the repair waits on the owner is in the section above.)*
4. Item 3, as read: the entries' figure for a day, and the one read of the allowance's column that is left.
5. The rehearsal's line for a running total: not applicable, or a finding.
6. The identity gate's industry: a list, if it is to be a pull-down.
7. C11C, C18, WA1, WO1 and WO2: typed, or chosen.
8. The five sentences behind a help, listed above.
9. The trading bounds, and every other thing an interview asks and does not enforce: the next spec's.
10. The description of pull request 169, to be replaced from this section.
11. `screens/RecoveryCheck.tsx`: its two pull-downs are built and no suite of the pages renders them.

## The specification

The spec is filed with the brief it was built from. Its seven items, in one line each: two states and two names in everything a person reads; the allowance in all gone; the entries' figure for a day the client's own; the Client Manual everywhere; a choice wherever the answers are known; a person's own limits enforced by AER 360, and one warning back on the page; the changelog and this record.
