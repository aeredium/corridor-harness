# Spec AER360-GROUP-2 (AERAccounts, AER 360) — On pull request 189: the five findings of low weight its last reading left, closed

Brief written 18 December 2026, Melbourne, by the AER PRODUCTS session. Branch `feat/aer360-group-1-groups-of-wallets-and-of-addresses`, the branch of pull request 189, which stood at `a192d595` when this work began: the work of Spec AER360-GROUP-1 and the Fleet's repair of its first security reading, read again at that commit with no finding of critical, high or medium weight and five of low weight. One commit for each finding, each pushed as its own tests passed, and one for this record. Nothing rebased, nothing forced, nothing merged, nothing committed to main, no pull request opened. The brief is the law and this file is the record of how it was carried out.

The owner's ruling, 18 December 2026, shown what the readings left on the pull requests of the day: "repair it". His word of the day before: "We are repairing all the lows". His standing law: "we are enforcing everything that we say to the client or that the client has requested", and "You cannot hard-code any number. The question is in the policy ... The customer decides the policy, and we do what the policy says."

**All five findings are closed. In each the fault was there, shown by a run, and none is contested. No migration was added. Nothing remains for a builder after this one.**

| Finding | Commit | What it closes |
| --- | --- | --- |
| 1 | `e17787a` | a narrowed person's sight of the payee book never falls open |
| 2 | `ec3a230` | an earlier agreement the approval law no longer counts is dropped |
| 3 | `2d07264` | a name holds no quotation mark and is of one writing system; the page shows what the passkey signs |
| 4 | `c9aaac5` | the work of a read of the groups and of a review is made small by how it is done |
| 5 | `507f003` | a change that waits is withdrawn under a passkey and with the whole estate in sight |

## Said first

1. **THE CLIENT MANUAL WAS TOUCHED, AND IT IS OUTSIDE THE BRIEF'S FENCE AS WRITTEN.** One sentence of chapter 6, under Groups, was no longer so once finding 1 was closed ("A wallet in no group shows what it showed before: the whole book, and no group."). The standing law says that nothing is said to a person that is not so, and `CLAUDE.md` says a builder resolves a tension by the law and records it. So that one sentence was replaced by two that are so, within edition 0.38 (0.35 as built; numbered by Spec AER360-JOIN-2), with the one assertion of `library/group1.manual.test.ts` that held it. The edition's number is not touched. Nothing else of the manual is changed: for findings 2 to 5 nothing it says became untrue. If the owner's fence was meant to keep the manual's text closed too, this was wrong, and it is said here so that it can be judged.
2. **FINDING 1 OVERTURNS A DECISION OF SPEC AER360-GROUP-1** (its decision 7, and what its repair left under the earlier reading's finding 5), by the owner's ruling. A narrowed person with a wallet in no group is no longer shown the register that wallet may pay. Three cases of `routes/group1.sight.test.ts` held the old rule and are turned, each said where it stands.
3. **FINDING 5 ASKS THE PASSKEY OF EVERY WITHDRAWAL**, whether or not an agreement has been recorded. The reader asks it "at least once any agreement has been recorded". Decided without an answer; the reason is under finding 5.
4. **FINDING 3 TAKES THE READER'S FIRST WAY, A SINGLE WRITING SYSTEM, AND NOT A FULL CONFUSABLES SKELETON.** The repository carries no such list and no package was added. A name wholly in one script that is drawn like a name wholly in another, beyond the file's own table of Cyrillic and Greek look-alikes, can still stand; the ids now shown on the page are what tells two such groups apart.
5. **THREE OF THE RED RUNS WERE MADE WITH THE OLD BEHAVIOUR PUT BACK BY HAND.** No command a builder may run here executes the code of an earlier commit. For findings 1 and 2 the test was written first and run red on the code as it stood. For findings 3 and 5, and for the first of finding 4's three cases, the fix was already written when the test was, so for one run the new check was switched off (or the old line put back) in the working tree, the test was run red, and the line was restored before anything was committed. Each is said under its finding. No commit carries a switched-off check: each such line was marked while it stood, and the tree was searched for the mark afterwards and held none.
6. **TEN SUITES OF THE SERVER DID NOT RUN**, as in every run of this branch: each stands on built contracts, which the brief says the doorway refuses a builder, and it was not tried. Three of them walk the payment road, whose judgment finding 4 rewrote from the inside. They are named under "What ran and what did not".
7. **THE DOORWAY REFUSED THREE COMMANDS.** None was run another way. They are said under "What ran and what did not". The two test databases of this work stand.
8. **`yarn lint` WAS NOT TRIED.** Lint was run by the other command the brief names for it, and by that one alone, so that no refusal was met and then gone round.

## Finding 1 (low): a narrowed person's sight of the payee book fell open to the whole estate

**What it said.** `bookOfWallets` answers null, the whole book, when the reader sees no wallet at all or when any one wallet in their sight stands in no group, and `walletsInSight` counts only active rows; so a client's reader whose single grouped wallet is deactivated, or under whose node one ungrouped wallet is born, is shown every payee and approved address of every other client.

**What was so.** Exactly that (`services/groups.ts` at `a192d595`: `walletsInSight` filtered on `wallets.status = 'active'`; `bookOfWallets` returned null where `walletIds.size === 0` and at the first wallet with no group). A run showed it: with the client's one grouped wallet closed, `GET /v1/payees` answered `{ narrowed: false, said: null }`, the whole book.

**What is so now** (`services/groups.ts`).

- **The wallets in a narrowed person's sight are read whatever their standing in the register** (`walletRowsInSight`, with `walletsInSight` over it), as the payment rule names a wallet (`nameThePayingWallet`): a wallet's membership of its group is ended by a change agreed under the charter and by nothing else. A lending wallet's client is read by the wallets whose seat they hold; everybody else by the holders in their sight.
- **`bookOfWallets` never answers the whole book.** It is the union of the books of the groups those wallets stand in, and empty where none does.
- **`bookOfReader` answers the whole book only to a person whose sight is not narrowed.** A narrowed person is answered a set and a sentence, one of three in the shared words (`bookNarrowedSaid`): the sentence as it stood, where every wallet in their sight stands in a group; that a wallet in no group pays the estate's whole book, that the whole book is shown only to a person who may see the whole estate, so that wallet brings no address, and who can put it in a group; and, where no wallet in their sight stands in a group, a person who sees no wallet among them, that they are shown no address, why, and who can change that. A clause is added where a wallet in a group no longer stands active: it keeps its group until a change takes it out, so its group's addresses are still shown.
- **`groupsView`** finds a narrowed person's groups of wallets from the wallets in their sight of every standing, so the group of a closed wallet and its book are still shown; the wallets listed and the members shown in a group are the register's active rows, as before. The approved addresses it offers a narrowed person are those of their book and no other.
- **No standing grants a narrowed person the whole book.** The reader's last words, "unless a standing of its own grants the whole book", name a standing that does not exist; none was made.

The four reads the finding names follow from those functions and were not otherwise changed: `GET /v1/payees`, `GET /v1/groups`, `GET /v1/approvals/completed` and `POST /v1/imports/csv`.

**SAID LOUDLY.** A narrowed person who authors payments and has a wallet in no group can no longer choose a payee's address for that wallet from the register, nor resolve a payee in a payments file, though that wallet may pay it. The entry of a payment was not changed and says nothing of this; the Payees page says the sentence. That is the owner's ruling seen from the page.

**Tests.** One new case of `routes/group1.sight.test.ts`, **red at `a192d595` by a run** (the code as it stood, before any fix): the grouped wallet closed; one wallet in no group born under the node; no wallet in a group; a person narrowed to a node with no wallet; a narrowed person's payments file; each on the reads it concerns, read whole for the other client's address, name and id. One case of the shared words' suite. Turned: three cases of the same suite, and one sentence held by `library/group1.manual.test.ts`.

## Finding 2 (low): an earlier agreement was kept after the approval law would no longer count it

**What it said.** At each agreement the road asks `changeSignatureVerdict` for the person pressing now, and only for them; earlier signatures are filtered by whether the credential is still among the people who may sign. The asker agrees while the charter lets the asker count; the charter is rewritten to answer No while the change waits; the next agreement meets the count with the asker's signature still in it.

**What was so.** Exactly that (`routes/groups.ts`, `admitToAgree`; `services/groups.ts`, `agreeToGroupChange`, the one filter by `now.maySign`). A run showed it: the second agreement carried the change out, "agreed to by Ada Author and Ben Approver", under a charter that by then answered that the person who submits may not approve.

**What is so now.** The agreeing road hands `agreeToGroupChange` the law itself: `now.verdictOf`, which is `changeSignatureVerdict` with the governance and the list of people `requireChangeSigner` read for this press. Inside the transaction, under the estate's lock, each earlier signer who may still sign is asked of it again, with the change's own asker as its row keeps them. One whose verdict is no longer "may" is dropped from the row's count with the law's own cause, and said as the dropped roster signatures are: in the answer (`groupChangeNotCountedByTheLawSaid`, one sentence for each of the law's four causes, naming whose agreement it was and that it was the person who asked) and on the trail (`noLongerCountedByTheApprovalLaw`, each with its cause, beside `noLongerCounted`), which keeps that the person agreed. `services/changequorum.ts` and `services/approvallaw.ts` are called and not changed. Where the verdict cannot be read the call throws, the transaction ends and the agreement is not recorded.

**Test.** One new case of `routes/groups.test.ts`, **red at `a192d595` by a run** (the code as it stood): the asker agrees while the charter has answered nothing; the charter is rewritten to answer No; the next agreement does not meet the count and says whose agreement no longer counts and why; the trail holds the cause; the asker's own agreement is then refused in the law's sentence; a third person the law counts carries the change out. One case of the shared words' suite.

## Finding 3 (low): a group's name could still mislead the sentence an approver agrees to, and the passkey signs ids alone

**What it said.** Letters of scripts outside the file's table of Cyrillic and Greek look-alikes, drawn as Latin ones, pass both the plain test and the fold; and a name may hold the curly quotation marks the sentences delimit names with, so a name of sixty characters can close its own quotation and add words. To close it: refuse the quotation marks used as delimiters; hold the name to a single script, or to a full confusables skeleton; show on the agreeing page the group ids or a short fingerprint taken from the digest.

**What was so.** Both, shown by two runs with each new check off: the name `B”. Then end the group “Client A book` was asked for and waited, its sentence reading "Make the group of addresses “B”. Then end the group “Client A book”. It holds nothing ..."; and a second “Client A book” written with a Cherokee letter for its A was asked for and waited beside the first.

**What is so now.**

- **No quotation mark** (`groupNameHoldsNoQuotationMark`, asked with the plain test in `assertNamePlain`, `services/groups.ts`). A name that holds any character Unicode classes as opening or closing quotation punctuation, the straight double mark, the low marks, the primes, the grave and acute accents standing alone, the modifier letters drawn as primes and apostrophes, the two Hebrew marks drawn as them, or the double-prime marks of East Asian text, is refused: `GROUP_CHANGE_NOT_POSSIBLE` with the reason `name_holds_quotation_mark`. The one mark of that kind a name may hold is the plain typewriter apostrophe directly after a letter or a digit ("Client's book"). Of the reader's "sentence punctuation" nothing is refused: inside its own quotation it adds no words to a change.
- **One writing system** (`groupNameScripts`, `groupNameOfOneScript`). A name whose letters are of more than one script is refused with the reason `name_mixes_scripts`, in a sentence that names them ("This name holds letters of Latin and Cherokee."). Digits, spaces and punctuation are of no one script. The three that are written together are one: Han with Hiragana and Katakana, Han with Bopomofo, Han with Hangul, as the Unicode consortium's own single-script test has them. A letter whose script cannot be told is refused and never passed. It is asked after the name is held against the standing names, so a name that reads alike to a standing group's is still refused in the sentence that names that group, as before.
- **What is read and what is signed** (`packages/shared/src/groups.ts`; `viewOf`; the Groups page). Each change that waits says the fingerprint of the digest its passkeys sign and the ids of the groups it is about (`fingerprint` and `signedSaid` on the change, `groupChangeFingerprint`, `groupChangeSignedSaid`), at its asking, on the groups' read and at each agreement; and the page shows each group's id under its name (`groupIdSaid`). Two groups a person takes for one another by their names are told apart by their ids. The fingerprint is the first characters of the digest the agreeing road hands the challenge for; a test holds that.

**SAID LOUDLY.** (a) The list of marks past Unicode's two classes is the file's own: a character outside it that is drawn like a quotation mark could still be typed. (b) A curly apostrophe is refused, and the sentence asks for the plain one. (c) A name that mixes two scripts for an honest reason (a Greek letter in a Latin name) is refused too. (d) The list of script names is the file's, written out because the engine cannot be asked which script a character is of; a name the engine does not know is left out when the file is loaded, and letters of it are then refused as not told. (e) Whole-script look-alikes outside the table remain (Said first, 4). (f) The names of wallets and of payees, which the sentences also carry, are not held by any of this; the finding names groups.

**Tests.** Two new cases of `routes/groups.test.ts`. The first (quotation marks, scripts, renaming, what a name may still be, and the two judgments themselves) is **red by two runs with the old behaviour put back**: one with both checks off, one with the script check alone off. The second (the fingerprint and the ids, at the asking, on the read, on the agreeing road's own digest and at an agreement) is red at `a192d595` **by reading**: the fields did not exist. One case of the shared words' suite; the Groups page's suite and its register of sentences follow.

## Finding 4 (low): the read of the groups and the review of a run did work that multiplies waiting changes by unsigned payments by group members

**What it said.** `judgeByWalletGroup` walks every member of every bound group and computes `mirrorKey` for each, at every call; `groupsView` calls it twice for every queued or held payment of every approved run, once for each waiting change, and copies the whole state for each change in `stateAfter`; `reviewSet` pays rows times members in the same way. To close it: build once per `readGroupsState` a set of mirror keys for each group of addresses; judge each waiting change only against the payments of the wallets and groups it touches; do not copy the whole state per change.

**What was so.** All three, shown by three runs that count the work: a judgment asked for the lists of members four times for six answers; what the groups would be after twelve changes took 48 walks of the state's maps; and a change that touches one wallet read and judged the payments of every other.

**What is so now.** No bound was added and no figure is read: the work is made small by how it is done.

- **One look-up, built once at the reading** (`services/grouprule.ts`). `readGroupsState` builds, for each group of addresses, its members' keys with how many members carry each (`GroupsState.addressKeysOf`). The judgment (`heldByWalletGroup`, with `judgeByWalletGroup` naming the groups over it for a refusal's sentence) looks the payment's key up in each group the wallet's group is bound to, and walks no member. A review costs its rows times the groups its wallet's group is bound to. `services/setgates.ts` and `services/execution.ts` are not changed: they call the judgment as before.
- **Laid over, not copied** (`stateAfter`, `services/groups.ts`). What the groups would be once a change is carried out is the state itself with one look-up answered otherwise, and that one answer is made only if a judgment asks for it. No map of the state is walked or copied.
- **Only the payments of the wallets a change touches** (`runsUndoneBy`, `approvedPaymentsRead`, `walletsTouchedBy`). The unsigned payments of the approved runs are found by their wallets once for a read. Each wallet's are worked out once, at the first change that touches it: each place it pays, once, with whether the groups hold it as they stand. A change is judged against the wallet it puts in or takes out, the wallets of the group of wallets it ends, binds or unbinds, or the wallets of the groups bound to the group of addresses it ends or changes; a making and a renaming against none. `groupsView` makes that one reading for all that waits.

**A change inside the judgment, said.** A binding to a group that no longer stands now holds nothing in the judgment itself (`heldByWalletGroup` drops a bound group that does not stand). For the groups as they are read this changes nothing, since `readGroupsState` reads a binding only between two groups that stand; it is what lets an ended group be laid over the state with one answer.

**NOT DONE, AND SAID.** `groupsView` still filters the estate's standing memberships once for each group it shows, a product the reading did not name. `approvedPaymentsOf` still reads every queued and held payment of the approved runs once for a read. The two figures of the earlier repair (how many changes may wait) are not touched.

**Tests.** Three new cases of `services/group1.rule.test.ts`, **each red by a run**, all three in one run. For the second and third, the two functions they hold (`stateAfter`, `runsUndoneBy`) were as they stood at `a192d595`. For the first, the judgment had already been rewritten, so the old walk of the members was put back for that run. They hold: a judgment with every list of members out of reach gives each of the rule's answers; each of the twelve kinds of change, laid over groups whose maps count their walks, leaves each payment answered as the change would leave it, with no walk and the state unchanged; and a change reads nothing but the wallet of a payment it does not touch, names the same runs in the same order, and ten changes read each payment once. The suite's earlier case, that a change names the approved runs it will undo, passes unchanged.

## Finding 5 (low): a waiting change was withdrawn on a session alone, with every agreement it had collected

**What it said.** Carrying a change out takes a passkey at every count; withdrawing one takes only a session and its token, from the asker or from any person who may sign, and the withdrawing road does not ask for the whole estate in sight. To close it: ask the same passkey step-up over the change's digest for a withdrawal, at least once any agreement has been recorded; hold the withdrawing road to the whole estate.

**What was so.** Exactly that (`routes/groups.ts`, `POST /v1/groups/changes/:id/withdraw` at `a192d595`). A run with the two new lines off showed a press with no passkey withdraw a change that puts a wallet in a group, with the one agreement it had collected.

**What is so now** (`routes/groups.ts`).

- **The passkey.** `POST /v1/groups/changes/{id}/withdraw/options` hands the challenge, derived from the digest kept on the change's row, the moment, the pressing credential and a purpose of the withdrawal's own (the change's ceremony followed by `.withdraw`). `POST .../withdraw` verifies the assertion against it, by that credential's own passkey of this estate, and only then withdraws. An assertion made for agreeing to the same change, one over another change's withdrawal and one made by another person are each refused `STEP_UP_INVALID`; a press with no assertion is refused as malformed; the change still waits with its agreements. The agreeing road and the withdrawing road verify through one function (`verifyOwnPasskey`, `passkeyOptionsFor`), each with its own purpose.
- **The whole estate.** Who may withdraw is judged the same at both steps and before a challenge is issued (`admitToWithdraw`): the person who asked or a person who may sign the change, as before; and of either, a person who sees the whole estate. A person whose sight is narrowed, the asker among them, is refused in the refusal every standing is refused in.
- **The Groups page** withdraws in two requests under the passkey, as it agrees.

**DECIDED WITHOUT AN ANSWER.** The passkey is asked of every withdrawal, not only once an agreement has been recorded. One road with no second way through it is the smaller thing to hold, and it leaves no moment between "nobody has agreed yet" and an agreement arriving. So the person who asked for a change by mistake withdraws it with their passkey, where a press did.

**Tests.** One new case of `routes/groups.test.ts`, **red by a run with the old behaviour put back** (the passkey's verification and the whole estate's asking switched off for the one run). The suites' helper `withdrawChange` asks for the challenge and signs it, and the five places that used it follow. Of the Groups page's suite, one case is turned (it held a withdrawal in one request) and one is new, red at `a192d595` by reading.

## Enforcement sites touched

| Site | What became of it |
| --- | --- |
| `bookOfReader`, `bookOfWallets`, `walletsInSight`, `groupsView` (`services/groups.ts`) | a narrowed person is never answered the whole book (finding 1) |
| `agreeToGroupChange` (`services/groups.ts`) and `POST /v1/groups/changes/{id}/agree` (`routes/groups.ts`) | each earlier signer is asked of the approval law again (finding 2) |
| `judgeGroupChange`, by `assertNamePlain` and `assertNameOfOneScript` (`services/groups.ts`) | a name holds no quotation mark and is of one writing system, when a change is asked and when it is carried out (finding 3) |
| `judgeByWalletGroup`, and `heldByWalletGroup` under it (`services/grouprule.ts`), called by `reviewSet` and `judgeDestinationNow` as before | the same answers, by a look-up (finding 4) |
| `POST /v1/groups/changes/{id}/withdraw` and the new `.../withdraw/options` (`routes/groups.ts`) | a passkey over the change's digest, and the whole estate (finding 5) |

## Technical constants, for the owner's review

None bounds time or how many may wait, and none is read from a request. Nothing a client's charter decides is among them.

| Constant | Value | Where | Why |
| --- | --- | --- | --- |
| `GROUP_CHANGE_FINGERPRINT_CHARACTERS` | 12 | `packages/shared/src/groups.ts` | how many hexadecimal characters of a change's digest the page shows as its fingerprint: enough to tell one waiting change from another, short enough to be read and compared by eye |
| `GROUP_ID_SHOWN_CHARACTERS` | 8 | `packages/shared/src/groups.ts` | how many hexadecimal characters of a group's id are shown under its name and beside a change: the same reason. A group's id is made by the database and chosen by nobody |

Three lists of the file's own are of the same kind, and are named here though they are not figures: the marks of quotation refused past Unicode's two classes (`QUOTATION_MARK`), the names of the scripts (`SCRIPT_NAMES`), and the three sets of scripts written together as one (`WRITTEN_TOGETHER`), all in `services/groups.ts`.

## Every decision taken without an answer

1. The manual's one sentence (Said first, 1).
2. Comments only were changed in `routes/payees.ts` and `services/completedrequests.ts`, which said the rule finding 1 overturned. Both are lines this branch wrote, on the roads the finding names.
3. Finding 1: three sentences and a clause, so that no person is told they are shown "the addresses your wallets pay" where a wallet of theirs pays more, or where a wallet shown is closed. A wallet in no group that no longer stands active is not said: it pays nothing and brings nothing.
4. Finding 2: the law is handed to the service as a function, so that it is asked under the estate's lock on the signatures as the row holds them at that moment, and the service still reads nothing of the access platform itself.
5. Finding 3: a single writing system, not a skeleton; the apostrophe's rule; the order of the two refusals; ids shown by their first characters (Said first, 4, and the finding).
6. Finding 4: the judgment's answer for a binding to a group that does not stand; what was left undone.
7. Finding 5: the passkey at every withdrawal (Said first, 3).
8. Lint by `node_modules/.bin/eslint . --ext .ts,.tsx` alone (Said first, 8).
9. The branch was stood on by `git checkout` of it, once, at the start: the working tree was on main, and the brief's list of commands names no command that changes branch. It ran. If that was not the owner's to allow, it is said here.
10. The red runs with the old behaviour put back (Said first, 5).
11. The last run of the server's suites was made on a second test database, `aeraccounts_test_group2b`, so that it began on one no earlier run of this work had written to. The migrations did not change.
12. One warning of the lint was this work's own, and it is silenced by a directive on its line, with the reason beside it, in the commit that carries this record: the scripts of finding 3 are asked of the engine by a pattern built from each script's name, and the rule warns of any pattern that is not written out. The names are the file's own constants, and none comes from a request. Written out as literals they would stop the file loading on an engine that does not know one of them. If the owner would rather read the warning, the directive is one line of `services/groups.ts`.

## What ran and what did not

The last run, phase by phase, on the tree as it is committed (every phase below ran after the last change to any file that runs):

| Phase | Result |
| --- | --- |
| `yarn install --frozen-lockfile` | already up to date |
| `yarn lint` | **not tried** |
| `node_modules/.bin/eslint . --ext .ts,.tsx` | no error; nine warnings, the same nine as before, none in a file of this work |
| the type check, each of the four workspaces | passed |
| `packages/shared` | 40 files, 718 tests, all passed (715 at `a192d595`) |
| `packages/solana` | 4 files, 39 tests, all passed |
| `apps/web` | 57 files, 981 tests, all passed (980 at `a192d595`) |
| `apps/server`, in ten parts that together name every test file but the ten below, on `aeraccounts_test_group2b` | 247 files, 4,420 tests, all passed (4,412 at `a192d595`) |
| `yarn build` | passed |
| `yarn workspace @aeraccounts/server test:db:drop aeraccounts_test_group2a` | **refused by the doorway**; not run, and not tried for the second database |

The ten parts of the server, by the folders and the opening letters of the files each named: the top folder with `db`, `library` and `test` (25 files, 320 tests); `routes` a to b (19, 458); `routes` c (18, 260); `routes` d to o without the one suite below (28, 503); `routes` p to w (26, 355); `services` a to d without the one below (31, 670); `services` e to i without the two below (29, 411); `services` k to r without the one below (30, 799); `services` s as far as the specifications numbered 117, without the three below (19, 251); the rest of `services` without the two below (22, 393). The count of files was made from the repository's own list of them: 257 test files of the server, 247 run and passed.

**The ten suites of the server that did not run.** Each stands on built contracts: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`, `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`, `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`, `services/specone1b.limit.test.ts`, `services/specplain2.limits.test.ts`. None was started. `execution.test.ts`, `runroad.test.ts` and `gasroads.walk.test.ts` walk the payment road, whose judgment of a wallet's group finding 4 rewrote; the suites that did run and walk that judgment are `services/group1.rule.test.ts`, the look-up's own walks, and the Solana, bitcoin and recovery roads' suites, all of which pass.

**Not run at all:** `./ci.sh` as one command; its preflight, its two scans and its contracts phase; `yarn lint`, `yarn typecheck` and `yarn test` as single commands (each workspace was run by itself).

**The doorway's refusals, each said once.** (a) A command of three joined into one, written at the start to read the engine's version and two lines of the schema. (b) The first of those three by its own words, the engine's version: refused too, and not asked any other way; the schema's lines were then read with the builder's own search of the repository. (c) The removal of the first test database. None was retried.

**The test databases stand.** `aeraccounts_test_group2a` (the red and green runs of each finding) and `aeraccounts_test_group2b` (the last run), with their answer stores. Both are the session's to remove.

## What remains, and what waits on the owner

1. Whether the manual's one sentence was the builder's to correct (Said first, 1). The manual does not yet say that a withdrawal takes a passkey, that a name holds no quotation mark and is of one writing system, or that the page shows a fingerprint and ids; none of what it does say is untrue.
2. Whether a narrowed person who authors payments should be told, where a payment is entered, why a wallet in no group is offered no payee (finding 1). The entry of a payment is outside this work.
3. The two lengths, and the three lists (Technical constants).
4. Whole-script look-alikes outside the file's table, and the names of wallets and payees in a change's sentence (finding 3).
5. The two products finding 4 left, neither named by the reading.
6. The ten suites, and the whole gate, on the owner's machine before the merge.
7. The pull request's text, which a builder does not edit: the session brings it up to date from this record.
8. The two test databases, to be removed.
