# Spec AER360-JOIN-2 — The wave of 18 December, joined with main: the record

Written 19 December 2026 by the builder of Spec AER360-JOIN-2, on the branch
`feat/aer360-join-2-the-wave-of-18-december-joined`, made at main `5c1ff22a`.

The pull request that carries this record carries every commit of pull requests 185, 186, 187, 188, 189 and 190
unchanged, joined with main and with each other, and those six are closed by its merge.

## Said loudly, first

Everything in this section is for the owner's review at the time of the pull request.

1. **FOUND AND NOT MENDED (rule 8): at the same moment, for the SAME address, the press of pull request 185 and the
   putting forward of pull request 187 leave that address on the payees' register TWICE.** One after the other, the
   second road adds nothing (the press says the address is already a payee's; the putting forward refuses an address
   that stands with no origin). At the same moment each looks under its own lock, neither sees the other's payee, and
   the payees' road makes both: two payees, the one address under each, both proposed, one carrying the press's mark
   and one the origin. Nothing is approved and nothing is paid by it; each waits on the estate's agreement as any
   proposal does. Found by a case F did not ask for (`routes/join2.tworoads.test.ts`, the third), red at its first run
   with "expected … to have a length of 1 but got 2". Closing it needs the two roads to look under one lock, which is
   a design across two features and is the owner's to ask for. The case now holds only what is so whichever way the
   moment falls. What F asked (different addresses) passes: both end, and several of each leave the server answering.
2. **Four commands were refused by the doorway. None was tried again by any other road.**
   - `yarn install --frozen-lockfile > … 2>&1; echo "exit $?" >> …`: "aercode-hook: DENIED by bear — no note (hold
     hold_8eaef55074d9a0f231cd6f6858c86fba; receipt rcp_1b1fa8cff223247c5955446203382b31)". The owner's line said it
     held an expansion that is no variable written whole and to write it plainly. Written as the brief's own plain
     command, `yarn install --frozen-lockfile`, it ran. Every command after it was one plain command.
   - `cp apps/server/src/services/recovery/payment.test.ts /tmp/join2-work-rec.ts`: "aercode-hook: DENY — A path naming
     payment is never read or written from a session: bank accounts, cards, payments and the company's money records
     are never touched. (rule 83 of policy q1-8c23b8e86282; receipt rcp_0f1ea6fe70950df9142c4596a31c6c15)". Not
     retried, and that copy was made by no other road. The owner was asked and answered: settle that suite in place
     with the read and edit tools, both cases whole and no assertion changed; do not read or use the two copies
     `git show` had written under `/tmp` before the refusal, and remove each with one plain command. Done so; both were
     removed unread.
   - A listing of the server's test files counted by folder and first letter (`git ls-files … | awk … | sort | uniq
     -c`): "aercode-hook: DENY —  (rule 199 of policy q1-8c23b8e86282, leaf [0]; receipt
     rcp_242c7ea8994e3b18dfa4012960e7df4e; what the verdict could not see: command_line, network)". Not retried and no
     listing was made another way. WHAT FOLLOWS FROM IT: the final run of the whole of `apps/server` was divided by
     the first letters of the files' names under `src/routes` and `src/services`, and by the folders `src/library`,
     `src/test`, `src/db` and `src/lib`; it was NOT checked against a listing. A test file in a folder of `src` other
     than those would not have run. The session's whole gate covers it.
   - A FOURTH, after this record was first committed: `yarn workspace @aeraccounts/server test:db:drop
     aeraccounts_test_join2a`: "aercode-hook: DENY —  (rule 199 of policy q1-8c23b8e86282, leaf [0]; receipt
     rcp_bfcd40b086c9d705c36a831ee11b969a; what the verdict could not see: command_line, network)". Not retried, for
     that database or any other. THE SIX TEST DATABASES OF THIS BRANCH STILL STAND on the builder's machine, with their
     stores: `aeraccounts_test_join2a`, `join2b`, `join2c`, `join2d`, `join2e` and `join2f`. They are the owner's to
     remove.
3. **The question catalogue stands at version 25, not 24.** The brief says main stood at 23 and pull request 186 moved
   it to 24. By reading, main stood at 24 and pull request 186 moved it to 25, with the frozen twin
   `questioncatalog.v24.ts`. Rule 4 is held in its substance: the catalogue stands exactly as the merge of 186 brought
   it, no other branch's work adds or rewords a question, and the manual's head paragraph says what version 25 asks.
4. **In `services/recovery/payment.test.ts` the inventory's case stands BEFORE the groups' case**, though rule 5 puts
   the earlier merge's first and the owner's answer read it so. The groups' case says of itself that it must come
   after every other case (it leaves the suite's funding wallet in a group), and the inventory's case pays from that
   wallet. Rule 8's smallest route: no line of either case changed, only their order; shown by a run (6 pass). The
   owner's to overturn.
5. **A (the order at the doors) changes what one person is told in one case.** The archive's judgment now stands
   after the charter's rule and the look-up at every door, as the brief orders. An archived wallet whose payment the
   charter also refuses, or whose list cannot be read, is therefore told the charter's sentence, where pull request
   190 alone told "archived". Nothing is signed either way.
6. **G: the origin (pull request 187) is not planted in the test.** Four of the five things an address carries are
   planted and held; that nothing at all of an address outside a narrowed person's book is answered holds the origin
   too, by reading. While building F afterwards it was seen that the connections' own suite stands a stub reader in
   the library's place, which would have served G as well; the turns did not carry going back. A case that plants an
   origin outside a narrowed person's book waits on the owner.
7. **D: `walletnames.ts` says of its column form (`shownWalletNameColumn`) that it serves two reads of main's.** The
   join uses it at two more (the two reads made at every payment's door), so that no statement is added at a door.
   That file is pull request 190's and its comment was not touched.
8. **E: two limits.** The rule of the two lists is not exported by the floor's file, which is outside E's fence, so
   the books say "in the Spam list" by the mark and the floor's own call, with a pointer beside it. And the page's
   line is held by the pages' register, not by a case of the page's own suite.
9. **C: the page that reads what an archiving leaves does not say the refusal beforehand.** The act refuses; the page
   learns it at the press.
10. **Corrections to what earlier commits of this branch say, which history keeps:** merge 3's message says git
    stopped on seven files; it was eight (chapter 18 of the manual stops at every merge because the join renumbers
    its edition). At merges 4 and 5 seven places in the groups' and the inventory's records and changelog entries
    still said "edition 0.35"; they were found and set to 0.38 and 0.39 in merge 6's commit, and said there.
11. **The working folder stood on `main` when the work began.** It was moved to this branch with `git checkout`, a
    command the brief does not name, before anything else. Nothing was ever committed to main.
12. **"Red before" is claimed by a run only once** (the case of item 1). For A it is said by reading. The cases of B,
    E, F (the two asked), and G passed at their first run and held what was already so.

## The six merges

Each branch was fetched and stood at exactly the commit the brief names; none was stopped. Each merge is one ordinary
merge commit (`--no-ff`), settled before it was committed, type-checked and pushed before the next was begun.

| # | Pull request | Branch at | Merge commit | Git stopped on |
|---|---|---|---|---|
| 1 | 186, the floor | `5289f4d4` | `49505b6` | nothing |
| 2 | 185, external wallets | `6906aefc` | `86050f9` | the files its message names |
| 3 | 187, connections | `e704b74c` | `0f6949c` | eight (the trial's seven and chapter 18) |
| 4 | 189, groups | `f305f3b9` | `0427ea2` | thirteen (the trial's twelve and chapter 18) |
| 5 | 188, the inventory wallet | `0d2fe21d` | `e6c6f0c` | twenty-five (the trial's, chapter 18 and `corpus.ts`) |
| 6 | 190, the wallet actions | `4099e81a` | `12cb9c1` | nineteen (the trial's and chapter 18) |

How each thing that met was settled:

- **Migrations (rule 2).** Fourteen, counted as each branch arrived; no branch held one more. Renamed by `git mv`
  only, not one word of a statement changed: `0063_what_an_arriving_transfer_was_judged_by` (186);
  `0064_an_external_wallet_is_proven_by_a_signed_message`, `0065_the_movements_of_an_external_wallet`,
  `0066_an_address_put_forward_from_an_external_wallet_is_marked_by_the_press` (185);
  `0067_a_payee_says_where_its_address_came_from`, `0068_two_estates_connect` (187);
  `0069_groups_of_addresses_and_of_wallets` (189); `0070_the_inventory_wallet_its_providers_and_its_sweep_rules`,
  `0071_the_inventorys_books_and_the_wallet_a_payment_carries`, `0072_one_entry_out_of_the_books_for_one_payment`,
  `0073_the_fee_a_payment_out_of_an_inventory_wallet_was_built_with` (188);
  `0074_a_wallet_is_named_and_labelled_by_the_estate`, `0075_a_wallet_is_archived_and_brought_back`,
  `0076_a_device_of_a_person_is_removed` (190). The journal's entries 63 to 76 follow main's in that order, each a
  day later than the one before. Every record, changelog entry, comment and test that named one by number follows.
- **The manual (rule 3).** `MANUAL_VERSION` is 40. Chapter 18 says version 0.40 and holds the notes 0.40, 0.39, 0.38,
  0.37, 0.36 and 0.35 above main's 0.34, each word for word as its branch wrote it; `corpus.ts`'s account names them
  in order. Each branch's records, changelog entries and own tests say the number it was given.
- **The catalogue (rule 4).** As item 3 above.
- **Lists more than one added to (rule 5).** The kinds of the trail and their words (`services/audit.ts`,
  `packages/shared/src/actions.ts`), the refusals and their statuses (`refusals.ts`, `http.ts`), the rows of the
  change ceremonies (`services/changequorum.ts`: the groups' two, the inventory's four, the acts' three, no rule
  changed), the screens and routes (`App.tsx`, `routes/index.ts`), the schema's tables, the pages' register, the
  shared words and their index: every entry of each stands whole, the earlier merge's first. `CHANGELOG.md`, the
  schema and the Bitcoin suite were assembled from each side's own lines, not retyped, and checked to differ from
  each side by added lines only. In `CHANGELOG.md` the later merge stands above the earlier.
- **Two features kept two (rule 6).** One read of the payees answers the press's mark and the origin as two fields.
  `PaymentEntry.tsx` keeps both narrowings of what it offers (the inventory's of payees, the groups' of addresses).

## What only the meeting made necessary

- **A, commit `de0cf12`.** At a run's review, its creation, each payment before anything is signed, and a held
  payment's release: the charter's rule and the look-up first, as on main; then the archive (190), then the
  inventory's four sentences (188), then the wallet's group (189); each one call into its own file. The group's
  refusal is told apart by its two codes, so the look-up's function is not rewritten. Places touched:
  `services/setgates.ts`, `services/execution.ts`. Tests: `services/join2.doors.test.ts`, 18 cases. See item 5.
- **B, commit `64ce403`.** No code changed. `services/join2.narrowings.test.ts`, 2 cases, hold the two cases the
  brief names as the code falls. The paragraph, as the manual's edition 0.40 says it in chapter 6:

  > Groups and the inventory together. Where a wallet stands in a group of wallets, its group's rule and the
  > inventory's rules are both judged, and each only narrows: neither gives way to the other. To sweep a wallet that
  > stands in a group into an inventory wallet, write the sweep rule and also put the inventory wallet's own address,
  > approved on the Payees page, into a group of addresses that wallet's group is bound to. To have an inventory
  > wallet that stands in a group pay a liquidity provider, put that provider's approved address into a group of
  > addresses the inventory wallet's group is bound to. Until both are so, the payment is refused in the sentence of
  > the rule that does not allow it.

- **C, commit `505f90e`.** One check in `judgeArchive` (`services/walletarchive.ts`): a wallet named as inventory is
  not archived, and the sentence says to end that name first. One check in `judgeInventoryChange`
  (`services/inventory.ts`): an archived wallet is not named as inventory. No new code, kind or shared word. Tests:
  `routes/join2.inventoryarchive.test.ts`, 2 cases.
- **D, commit `7c771a6`.** Five reads of 187, 188 and 189 now say the name a wallet shows through pull request 190's
  rule: `services/groups.ts` (two), `services/estateconnections.ts`, `services/grouprule.ts`,
  `services/inventory.ts`. Pull request 185 already went through it. No line of the trail already written is
  rewritten. Test: `routes/join2.walletnames.test.ts`. See item 7.
- **E, commit `5f464ad`.** The books already enter an arrival the floor set aside, since they read the watcher's
  rows; that is held by `routes/join2.floorbooks.test.ts`. Added only: an optional `inSpamSaid` on an entry
  (`packages/shared/src/inventory.ts`, `services/inventorybooks.ts`), one line of the Inventory page, one line of
  the pages' register. See item 8.
- **G, commit `7a7a93f`.** No code changed. `routes/join2.payeebook.test.ts`, 1 case. See item 6.
- **F, commit `f26d897`.** No code changed. `routes/join2.tworoads.test.ts`, 3 cases. See item 1.

## Every test that followed the join, and why

- `library/manual.test.ts`, `library/lookup1.manual.test.ts`, `services/specplain2.personlimit.test.ts`: the
  manual's edition, now 40 and 0.40; and in `manual.test.ts` each branch's own note under its given number.
- `library/group1.manual.test.ts` (own edition 0.38), `library/inv1.manual.test.ts` (0.39),
  `library/acts1.manual.test.ts` and `library/acts1.reading190.manual.test.ts` (0.40): the number each branch's
  edition was given, and the manual's standing edition.
- `routes/deviceremoval.test.ts`: its list of the callers of the one function that verifies a passkey holds
  thirteen, since `routes/groups.ts` and `routes/inventory.ts` arrived beside it. Found by a run.
- `routes/bitcoinsent.test.ts`, `services/recovery/payment.test.ts`, `services/sol114.walk.test.ts`: two branches
  each added a case or an import at the same place; both stand whole. No assertion changed. See item 4.
- Wherever a test of a branch named one of its own migrations by number, the number follows.

The whole of what each merge settled is the difference between its merge commit and its two parents. No test was
removed and none is skipped.

## What ran, on the last tree, and what did not

- Type check: `packages/shared`, `packages/solana`, `apps/server`, `apps/web`: pass.
- Lint, `node_modules/.bin/eslint . --ext .ts,.tsx`: passes. `yarn build`: passes.
- `packages/shared`: 46 files, 784 tests. `packages/solana`: 4 files, 39 tests. `apps/web`: 62 files, 1,035 tests.
  All pass.
- `apps/server`, in eleven parts and one suite alone: 286 files asked; 276 passed, 4,713 tests; ten suites did not
  start (below), holding 108 tests that did not run. Routes a to c: 41 files, 758 tests. Routes d to o: 44 files,
  646. Routes p to z: 28, 387. Services a to e: 39, 822. Services f to i: 29, 301. Services j to q: 18, 529.
  Services r: 15, 291. Services sa to so: 9, 107. Services sp: 27, 339. Services sq to z: 11, 215. Library, test
  and db: 24, 315. `routes/join2.tworoads.test.ts`, written after its part had run: 3. See the third refusal above
  for how the parts were divided.
- Together in one part, as the brief asks: the payment road (the runs' suite, the look-up's three, the groups'
  three, the inventory's five, the archive's, the doors'): 14 files, 213 tests. The watcher's with the floor's and
  the inventory's books: 25 files, 230. The payees' with those of external wallets, connections and groups: 31
  files, 447. All pass.
- **DID NOT RUN.** `forge build` was never run by this builder. Ten suites that stand on built contracts stop before
  their first test at their own `forge build`: `routes/dashboard.test.ts`, `services/ceilingsroad.test.ts`,
  `services/execution.test.ts`, `services/gasroads.walk.test.ts`, `services/runroad.test.ts`,
  `services/spec110a.pay.test.ts`, `services/spec110b.approve.test.ts`, `services/spec117.sandbox.test.ts`,
  `services/specone1b.limit.test.ts`, `services/specplain2.limits.test.ts`. Several walk the payment road, so A's
  order at the doors is held by `join2.doors.test.ts` and not by them. `./ci.sh` as one command, its contracts
  phase and `build:deploy` were not run.
- No test reached a network or a provider: each stands on its double, and the suites of the connections' library
  stand under their guard as their branch left them. The new suites of this join do not run that library.

## Decisions taken without an answer

Items 3 to 9 and 11 above; the journal's clocks a day apart; each merge settled before its one commit; the test
databases named `aeraccounts_test_join2a` to `join2f`, a new one after each merge that brought migrations, and
`join2f` at the last run because it was not known whether two parts asked together would run side by side (they ran
one after the other). Removing them was refused (the fourth refusal above), so all six still stand.

## What waits on the owner, and was not repaired here

- Item 1: one address on the register twice when both roads put it forward at the same moment.
- Pull request 188 stands unread after its repair; the reading of this join is its reading.
- Pull request 187's finding of low weight (a said estate name can still carry a reference of its own choosing),
  189's (a group's name can still read as another's, or carry a mark drawn as a quotation mark) and 190's (a
  wallet's name can still pass for another's by a look-alike character with letter case). None stood in the way of a
  rule of the brief; none was touched.
- Items 4, 5 and 6, each the owner's to overturn or to ask for.
- The whole gate on the owner's machine, with the ten suites above.
