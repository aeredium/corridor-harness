# Spec AER360-CONNECT-2 (AERAccounts) — Connections, finished: the saved work brought onto main, and the one reader, over one library, that reads a provider's balances and can do nothing else

Branch `feat/aer360-connect-2-connections-read`, made at main `49c9a8c8` (17 December 2026, pull request 177). Three commits, one for each group of the brief; one pull request, never merged by the builder. This file records what was brought forward, the two libraries, what was verified in the library and how, the providers offered and left out, the build, where the code would not allow the brief as written, every refusal of the builder's doorway, every decision taken without an answer, what ran and what did not, and what waits on the owner. The brief is the law and this file is the record of how it was carried out.

## At the head: what the reader of this file must know first

1. **A TEST RUN REACHED A REAL PROVIDER, ONCE.** The brief rules: "No test and no command of yours reaches a real provider." While the builder was finding how the library's call to the network is replaced, one trial replaced it in a way the library does not honour, and the library's real call stood. Two requests left the building machine for `api.btcmarkets.net`: its public list of markets, and one balance request signed with an invented key (`AK7Q2M9XWZ4T8LBN3VDR`, the key the saved suites already use, with an invented secret). The provider answered `{"code":"InvalidAPIKey","message":"invalid api key"}`. No client's data, no real key and nothing of any estate was in either request. It was the builder's fault: the replacement was assumed to hold and was not held by anything. It cannot recur by the same road: every suite that runs the library's real code now stands under a guard that refuses, before a name is looked up or a packet is sent, every connection that would leave the machine (`apps/server/src/test/noOutboundNetwork.ts`), and each of those suites holds after every test that no such connection was tried. Every later trial of a replacement ended at that guard with nothing sent.
2. **THE BUILD IS NOT PROVEN.** The doorway refused `yarn workspace @aeraccounts/server build:deploy` (below). The banner of `build:deploy` gives its import a name of its own, as the brief prescribes from the session's own trial, and nothing else of that command is changed. But the builder built no bundle, started none from a bare folder, read through none, and measured no size, no start time and no memory. No suite holds the bundle, because none could be run once. Every figure of the bundle in the brief is the session's of 17 December and none is the builder's.
3. **THE LIBRARY WAS NOT READ BY THE SCRIPT THE BRIEF PRESCRIBES.** The doorway refused `node ask-the-library.mjs summary` (below). The owner's side ruled that the library be read only inside the suites the brief itself names, and that no test, test file or print be added whose purpose is to reproduce the script's summary. So there is no "script's output" in this file: what stands under "What was verified in the library" is what those suites assert over the installed library, and nothing else is claimed.
4. **LINT WAS NOT RUN.** The doorway refused `yarn lint` (below), and the owner's side ruled that the second spelling the brief names is the same work by other words and is not to be run.
5. **THE SECURITY READING OF `a7fb148` WAS ANSWERED ON THIS BRANCH, AND IT CHANGES SOME OF WHAT THIS FILE SAYS BELOW.** The last section of this file, "The security reading of `a7fb148`", says what became of each of its nine findings. Where the sections between here and there differ from it they are the record of the work as it was first built, and that last section is what the head holds: `protobufjs` is 7.6.6 and not 7.5.3; the room has twelve refusals and not eleven; a provider's words are told once, to the person who asked, and are kept and shown nowhere after; the Holdings page is answered whatever becomes of the connections; the server does not start on a database that lacks the table of connections.

## Every refusal of the doorway, in its own words

- `yarn install --frozen-lockfile > /tmp/c2-install0.txt 2>&1; echo "exit $?" >> …; tail …`: "aercode-hook: DENIED by bear — no note (hold hold_8a741c40dfe050b2ed19896e28d00eb2; receipt rcp_882bbf6c90173d61c02af70819af99b5)". The owner's line that followed: "The Fleet refused this call: it could not read the command with certainty, since it holds an expansion that is no variable written whole; write it again plainly, as the value written out." It was written again as the install alone, with no expansion, and ran. No command after it held an expansion or joined two commands.
- `yarn lint > /tmp/c2-g1-lint.txt 2>&1`: "aercode-hook: DENY —  (rule 199 of policy q1-8c23b8e86282, leaf [0]; receipt rcp_6e11c7efc7aa1aab5c0d4579918402b1; what the verdict could not see: command_line, network). The owner's policy refuses this call and it did not run". No reason given. The builder asked whether to run `node_modules/.bin/eslint . --ext .ts,.tsx`, which the brief names beside it, and was ruled: "Leave lint unrun … Do not run `node_modules/.bin/eslint . --ext .ts,.tsx`." **Lint did not run on any commit of this branch.**
- `node ask-the-library.mjs summary`: "aercode-hook: DENY —  (rule 197 of policy q1-8c23b8e86282; receipt rcp_b862107e8761daba37ff25c912e670b9; what the verdict could not see: cloud)". No reason given. The builder asked, and was ruled route (b): the library is read only inside the suites the brief requires, run by the brief's own `vitest run --root apps/server`. The script was removed from the working folder and was never run.
- `yarn workspace @aeraccounts/server build:deploy > /tmp/c2-build-before.txt 2>&1`: "aercode-hook: DENY —  (rule 199 of policy q1-8c23b8e86282, leaf [0]; receipt rcp_e3e582bc2fb2998c493923012742fed7; what the verdict could not see: command_line, network)". No reason given. It was not run another way: not by `esbuild` directly and not from inside a suite.
- `forge build` was not sent by the builder. Ten suites of the server start it for themselves and it failed there; they are named under "What ran".

## Group 1. What was brought forward, and what main's movement changed in it

The saved work of the builder aer360-connect-1 (`b88ed18539a5eeb45f07b193df63ebe92f407b84`, 28 files, above main `093929c`) was brought onto this branch by one `git cherry-pick`. Eleven files met, the eleven the brief names, and each keeps both sides' entries whole, main's first: `CHANGELOG.md`, the migrations' journal, `routes/aer360.ts`, `services/audit.ts`, `App.tsx`, `emblems.test.tsx`, `onthepage.register.ts`, and the shared package's `actions.ts`, `explain.ts`, `index.ts` and `wire.ts`. The commit of group 1 is the cherry-pick's own, so git names the session as its author and the saved commit's date; the builder is its committer.

What main's movement required, and nothing beside it:

- **The migration is `0061_an_estate_keeps_its_connections.sql`** (built on this branch as `0060_an_estate_keeps_its_connections.sql`, last in the journal after 0059's; joined with main by Spec AER360-JOIN-1 after Spec AER360-PAYEE-1's migration, which is 0060, it is 0061 and the journal's last entry, and wherever this record names it by its number it now says 0061), at the clock it had (`1797486400000`), which is after 0060's. Not one byte of its statements changed: the blob is the one the saved commit held as 0056. No test of the saved work named its number. **Left as it is, and said:** the migration's comment on `last_read_outcome` names the five outcomes the saved work had; the column holds text with no check, so the four outcomes group 2 adds need no migration, and the comment is not changed because its statements are not to change.
- **"At exchanges" stands beside the two groups of the close**, "Wallets of this estate" and "External wallets", as a member of the Holdings answer of its own (`atConnections`), inside neither. `readHoldings` and the file's road are as main has them. Comments that called it the page's second heading say what is now true.
- **Connections is the seventeenth room of the sidebar**, after External wallets, which is after Holdings; it wears the Wallets' mark.
- **The five kinds of the trail and their words** stand after main's own.

Tests of group 1: the saved work's four suites pass (`routes/connections.test.ts`, `routes/holdingsatconnections.test.ts`, shared `connections.test.ts`, web `screens/connections.test.tsx`), and one new suite, `routes/holdingsatconnections.beside.test.ts`, holds on the road's own answer, with an external wallet standing and read at a close, that both groups of the close and the file are byte for byte what they are without a connection and that "At exchanges" is inside neither.

## Group 2. The reader over the library

### The two libraries, their exact versions, and why

In `apps/server/package.json` alone, each at one exact version with no range, added by its one line and the plain `yarn install`, which wrote the lock file; no line of the lock file was changed by hand, and its change is additions only.

- **`ccxt` 4.5.97.** The version the session read on 17 December 2026 and the one the registry resolved.
- **`protobufjs` 7.5.3.** The lowest version of the range the first states for it (`^7.5.3`, as the brief gives it), and the one the session's trial of the bundle used.

**What the doorway did with the library's install script.** The plain `yarn install` was allowed and ran in four seconds. It printed "[5/5] Building fresh packages..." and "success Saved lockfile." and nothing of any package's script: yarn does not show a script's output when the script ends well. So the builder cannot say from what was printed whether the library's script ran or reached its host, only that the install was not refused and did not fail.

### What was verified in the library, and how

Read only inside the suites the brief names (`services/connectionlibrary.test.ts`, 25 tests; `routes/connectionsread.test.ts`, 14 tests), over the library as installed. What those suites assert, and so what is verified:

- **It names 105 providers, and every one says it can read balances** (`has.fetchBalance === true`), held over the whole list.
- **What each requires** (`requiredCredentials`), held over the whole list and tallied for the 88 offered: 72 a key and a secret; 11 those and a password; 2 a secret alone; 1 a key alone; 1 a key, a secret and a `uid`; 1 a secret and a `uid`.
- **Built with `number: String`, balances come back as exact decimal text**, tried through the library's real class for two providers with eighteen decimals, digit for digit.
- **Its family of errors has 41 classes**, and the suite holds, class by class, how a read that ends by each is told (below).
- **What the library does with an amount before the reader sees it**, found by the suite and said because the reader cannot tell that it happened: an exponent of the form `1e-7` is written out by the library as `0.0000001`, exactly; an amount a provider states as a JSON number and not as text is read by the library as a floating number first, so `123456789.12345678901` reaches the reader as `123456789.12345679`; and text the library cannot read as an amount (`1,5`, `NaN`) ends the read inside the library with an error of no class of its family.
- **One read is more than one request.** The library's one call first asks the provider's public lists (for the two providers tried: one request, and two), and then the balance. The library paces its own requests to a provider, so a read of the first provider tried took about one second.
- **The library sends its requests under a user-agent header of its own that names a browser.** Seen on every request the double kept. The reader sets no header and changes none.
- **Not verified, because the script was refused and no suite of the brief's needs it:** the package's licence statements, the constant the module carries for its version, the count of the abilities it names and of those that write, its default bound for a call, its test mode, its `verbose` switch and its settings for a proxy. The brief states each as the session read it. The reader's own suite holds, by reading the reader's source, that the reader names none of them.

### How the library's call to the network is replaced

Found by trial under the guard, and not by reading the library. Four replacements are NOT what the library's call passes through, and each trial ended at the guard with nothing sent (but the first, before the guard stood, which is the breach at the head of this file): a property set on the library's class; the process's own `fetch`; `node:https`; and the HTTP client's process-wide dispatcher. What holds: every provider is spoken to over TLS, and every TLS connection of a Node process is opened by `tls.connect`. `apps/server/src/test/providerNetworkDouble.ts` replaces that one function with one that opens a plain connection to a small HTTP server of its own on the same machine and says of it what a made TLS connection says. The library's own HTTP client then sends over it exactly the request it would have sent the provider. The library is given no address, no option and no mode for this: its object is built by the reader exactly as a deployment builds it.

**Where the canned answers' shapes were taken from.** Each was written from the provider's own published reference for the call as the builder knew it; none was copied from a live answer and none was looked up while building, since no command reaches a network. BTC Markets: "GET /v3/accounts/me/balances" (`assetName`, `balance`, `available`, `locked`) and "GET /v3/markets". Coinbase Exchange: "GET /accounts" (`currency`, `balance`, `hold`, `available`), "GET /products", "GET /currencies". What holds each shape is the library's own parser: an answer it did not find its fields in gives no balance in the suite. The error shape `{"code":"InvalidAPIKey","message":"invalid api key"}` is the one the real provider answered in the breach.

### The providers offered: 88 of 105, and each one left out

Offered: exactly those for which every thing the library says the provider requires is one of the seam's four fields, by one fixed table (`apiKey` to `key`, `secret` to `secret`, `password` to `passphrase`, `uid` to `account`), and that require at least one. The suite holds it over the whole installed list, and pins the seventeen left out, so that a change of the library's version that moves the list turns the suite red:

| Left out | What the library says it requires |
| --- | --- |
| `aster` | `privateKey` |
| `derive` | `privateKey`, `walletAddress` |
| `dydx` | nothing |
| `extended` | `apiKey`, `privateKey` |
| `grvt` | `privateKey` |
| `hibachi` | `apiKey`, `accountId`, `privateKey` |
| `hyperliquid` | `privateKey`, `walletAddress` |
| `interactivebrokers` | nothing |
| `lighter` | `privateKey` |
| `modetrade` | `apiKey`, `secret`, `accountId` |
| `nado` | `privateKey`, `walletAddress` |
| `ndax` | `apiKey`, `secret`, `uid`, `login`, `password` |
| `pacifica` | `privateKey` |
| `paradex` | `privateKey`, `walletAddress` |
| `polymarket` | `privateKey` |
| `revolutx` | `apiKey`, `privateKey` |
| `woofipro` | `apiKey`, `secret`, `accountId` |

Twelve require a wallet's private key. Two require an `accountId` beside a key and a secret, and one a `login`. Two require nothing and are left out because nothing could be asked of the client for them.

### What the reader is

`apps/server/src/services/connectionlibrary.ts`, an implementation of `ConnectionReader`, and the only file of the server that imports the library (held by a test that reads every source file of the server).

- **Loaded at the first need.** The library is imported by an awaited `import` inside the reader, when a provider is first listed or read. Only `index.ts` gives the application this reader; `seeddemo` and every other entry keep `NoConnectionReader`. A test holds that a server which is signed in to, and whose Overview, Holdings and Actions are read, has not asked for the library, and that opening Connections does.
- **A provider is named only as one of the reader's own list.** The identifier is matched whole in a table the reader made from the library's own list; it is never looked up on the library. Tests name `constructor`, `__proto__`, `toString`, `hasOwnProperty`, two providers that require a private key, and an offered one in another case or with a space: each is refused, at the reader and at the road, before anything is built.
- **Nothing but the mapped fields reaches the library.** A provider's object is built from exactly the fields it requires, `number: String`, and `timeout`. A test builds one beside a caller that carries addresses, a proxy, a mode, options, a private key and another key, and holds that what was built is what is built without them, and that the same requests went to the provider's own address.
- **The one call.** `fetchBalance()` with no argument, on an object built for the read and held by nothing after it. The source test holds that it is the only method of a provider's object the file calls, written by its name, and that the file reaches no method by a name held in a variable.
- **Two bounds, each below the seam's twenty seconds:** ten seconds for one call of the library, and fifteen for the whole read, at which the reader answers `timed_out` though the call never ends. **Said, because it is so:** when the reader's bound ends a read, the library's calls already under way run on until they end or their own bound ends them; their answer is heard by nobody.
- **What it does with an amount that is not exact decimal text:** by the seam's own law, nothing of the answer is taken. The read ends `failed`, with the words "The answer held an amount that is not exact decimal text, so nothing was taken from it." The same for an asset named by a code that is not plain text of at most 40 characters, and for an asset the provider states a part of and no total. A negative amount is not exact decimal text, so an account that holds a debt is not read at all; that waits on the owner.
- **The key is not checked.** The reader never answers `key_not_read_only`, and the suite holds that no class of the library's family makes it.

### How a read ends

Told by the library's own classes of error, never by words. The shared vocabulary has four new outcomes (`place_refused`, `not_reached`, `question_wrong`, `provider_error`) beside `refused`, `timed_out`, `failed` and `key_not_read_only`, each with its own sentence:

| Outcome | Its sentence | The library's classes |
| --- | --- | --- |
| `refused` | The provider refused this key, or what this key is allowed to do. | `AuthenticationError`, `PermissionDenied`, `AccountNotEnabled`, `AccountSuspended` |
| `place_refused` | The provider refused the place this request came from. | `RestrictedLocation` |
| `not_reached` | The provider could not be reached, or answered that it is not available. | `NetworkError`, `ExchangeNotAvailable`, `OnMaintenance` |
| `timed_out` | The provider did not answer in time. | `RequestTimeout`, and the reader's own bound |
| `question_wrong` | The provider found the request AER 360 sent wrong. | `BadRequest`, `BadSymbol`, `ArgumentsRequired`, `NotSupported` |
| `provider_error` | The provider answered with an error. | `ExchangeError` and every class under it not named above; and `DDoSProtection`, `RateLimitExceeded`, `InvalidNonce`, `ChecksumError` |
| `failed` | The read failed. | `BaseError`, `OperationFailed`, `BadResponse`, `NullResponse`, `CancelPending`, `UnsubscribeError`, and anything that is not of the library's family |

**Two things a class cannot tell, said loudly.**

- **A refusal of the place may be told as "could not be reached, or answered that it is not available".** By the library's real code, a provider's bare 400, 403, 404, 451, 500 or 503 is raised in the one class the library raises for a provider that is not available. The reader cannot tell a refusal at the provider's door (403, 451) from an outage by the class, and the brief forbids telling by words. So the sentence of `not_reached` says both, and the provider's own words, which carry the status, follow it. `place_refused` is answered only where the library itself raises its class for it.
- **A provider may refuse a key in an answer the library knows no narrower class for.** The first provider tried answers an invalid key with a body of its own that the library raises as its general error: that read is told "The provider answered with an error." and then the provider's words, "invalid api key".

The words that follow a sentence are said to be the provider's ("X said: …") only where the provider answered. Where it was not reached, did not answer in time or the read failed, they are what the reader reported, and are said as that ("What was reported: …").

### The secret in a provider's words

The service takes every supplied value out of a provider's words by value, and every run of six characters of one, before they are kept, said or thrown. **Verified for a key carried in an address and in a header, and a gap found and closed:** a value with a character an address writes otherwise (`+`, `/`, `=`) left pieces shorter than six characters standing where the library's words quote the address. The service now takes each value out in the forms it travels in as well: percent-encoded, in base 64 in both alphabets, and each two values joined by a colon in base 64. A signature or a digest made from a value is not the value and is not taken out.

**Said, because the suite does less than the brief asks here:** the key in an address is held through the roads by raising the library's own class, in the library's own form of words, at the library's own method. No real request of a provider that carries the key in its address was brought through the library: the one the builder knows requires lists of markets whose shapes the builder does not have. The key and the passphrase in a header are held through the library's real class.

### The build

`apps/server/package.json`: the banner of `build:deploy` reads `import { createRequire as aerCreateRequire } from 'node:module'; const require = aerCreateRequire(import.meta.url);`. Nothing else of that command changed. **Nothing of the build was run by the builder**, as the head of this file says. What the session must run before the merge, since the builder could not: `build:deploy`; the size of each of its nineteen entries before and after; the server's bundle started from a folder that holds no `node_modules`; a read through it; its start time and memory before the library is first needed and after.

### Where the code would not allow the brief as written

- **The seam's list of providers answered at once, and a library is loaded by a call that is awaited.** So `ConnectionReader.providers` may now answer a promise of the list, and the service awaits it. No stub of the saved suites changed for it.
- **The Holdings read asked the reader for its list on every opening, with or without a connection.** That would have loaded the library the first time anybody opened Holdings. It now asks the reader nothing where the estate has no connected connection.
- **The road trimmed the kind and the provider's identifier before they were matched.** An identifier with a space after it was read as the one without. Both are now matched as they were sent.
- **`CLAUDE.md` holds the Standing Law and nothing of refusals or of catches.** The brief cites it for "its own code and sentence" and for telling an ending by class. Both were taken from the brief's own words and from how main's newest work stands (the nine refusals of External wallets).
- **"One that is longer or is not text is not shown and the read says so."** A read that succeeds has no place to say anything: it is its balances. The smallest thing that keeps the ruling is built: nothing of such an answer is taken, and the read says why.

## Group 3. The page, the refusals, the manual

- **What is read, said truly**, in one sentence from the one list, on the form and under "At exchanges": "What is read is the main account as the exchange answers it; other accounts kept at the exchange are not shown."
- **The key is not checked, and nothing says it is.** The instruction stands as the instruction it is. Behind the page's help: "AER 360 cannot see what a key is allowed to do, so it does not check it." No sentence of the saved work said that the key was verified; the outcome `key_not_read_only` and its sentence are kept in the vocabulary for a reader that could tell, and the shared list says that no reader of this repository answers it.
- **A read's outcome in its own sentence**, on the Connections page's list and under "At exchanges", and then the words kept of it. As built both showed the kept words alone.
- **Eleven refusals, each in its own code and sentence.** As built the roads answered under `ANSWER_INVALID`, `INTERVIEW_NOT_FOUND`, `APPROVER_ALREADY_SIGNED` and `INTERNAL_AFFAIRS_NOT_SHARED`. Now: `CONNECTIONS_WHOLE_ESTATE` (403), `CONNECTION_NOT_FOUND` (404), `CONNECTION_KIND_UNKNOWN`, `CONNECTION_PROVIDER_NOT_OFFERED`, `CONNECTION_NAME_INVALID`, `CONNECTION_FIELDS_NOT_AS_ASKED`, `CONNECTION_CANNOT_BE_KEPT`, `CONNECTION_APPROVALS_NOT_READ`, `CONNECTION_NOT_READ`, `CONNECTION_NOT_WAITING` (400 each) and `CONNECTION_ALREADY_APPROVED` (409). Every status is the one the refusal was answered with before. One test answers all eleven and asserts each sentence. Two of them are the service's own belts and cannot be reached by the road as it stands (no sealing master: the road refuses earlier because it cannot read the charter; a number of approvals out of range: the road reads the charter's); they are asked of the service itself.
- **The Actions page** shows how a read that was not saved ended in that ending's own sentence (`ended` on the row), where it showed the stored name of the outcome.
- **The Client Manual, edition 0.32** (`MANUAL_VERSION = 32`), of 17 December 2026: chapter 6 has a section for the room Connections, Reference B carries the eleven refusals, chapter 18 the note. The questions did not move. (Built as edition 0.29, `MANUAL_VERSION = 29`, while 0.28 stood on main. Joined with main by Spec AER360-JOIN-1 after the editions of Specs AER360-PAYEE-1, 0.29, AER360-LOOKUP-1, 0.30, and AER360-SAID-1, 0.31, this one is the edition after them, and wherever this record names its own edition it now says 0.32.)

## Existing tests changed, each with why

- `apps/web/src/emblems.test.tsx`: seventeen rooms where main held sixteen and the saved work fifteen; six rooms share a mark.
- `apps/web/src/screens/connections.test.tsx` (the saved work's): Connections is the room after External wallets, where it held it directly after Holdings; the list's last-read cell holds the ending's own sentence before the kept words; the stub kinds carry `whatIsRead`.
- `apps/server/src/routes/connections.test.ts` (the saved work's): the sentence of `refused` is asked by its constant, since it now names the key; the bound of 300 is held on the provider's words between the quotation marks, where it held the whole message against 420; the second approval by one person answers `CONNECTION_ALREADY_APPROVED`; the row of `connection.not_added` carries `ended`; a read that failed says "What was reported:" where it said the stub's name.
- `apps/server/src/routes/holdingsatconnections.test.ts` (the saved work's): `notRead` is the ending's sentence and then the provider's words; its head says the heading is no longer the page's second.
- `apps/server/src/library/manual.test.ts`: the seven assertions that held 28, "0.28" and the sentence of the edition hold 29, "0.29" and the sentence with its day, and two tests are named for the edition (as built; 32 and "0.32" since the join by Spec AER360-JOIN-1).
- `apps/server/src/services/specplain2.personlimit.test.ts`: one assertion, "0.29" (as built; "0.32" since the join).

No test was removed or skipped.

## What ran, and what each printed

Each phase by itself, in the foreground, its output under `/tmp`. The server's suites ran in `aeraccounts_test_connect2a`; the migration did not change after the first run, so no second database was taken.

- `yarn install --frozen-lockfile`: "Done in 3.10s." And the plain `yarn install` for the two libraries: "success Saved lockfile. Done in 4.00s."
- `node_modules/.bin/tsc --noEmit -p` for `apps/server` and `apps/web`: nothing printed, after the last change of code; for `packages/shared` by itself in group 1, and since then by `yarn build`, which compiles it.
- `yarn build`: ended well, after the last change of code.
- `node_modules/.bin/vitest run --root packages/shared`: 37 files, 671 tests, all passed.
- `node_modules/.bin/vitest run --root apps/web`: 54 files, 905 tests, all passed (the whole workspace after the pages changed; the changed suite, the register's and the emblems' once more after the last change).
- `vitest run --root apps/server`, in four parts because the whole is longer than one command may run, after group 3's code: `src/routes/` 82 files, 81 passed, 1,419 tests passed; `src/services/` a to i, 59 files, 56 passed, 1,039 passed; m to s, 62 files, 56 passed, 1,107 passed; the rest (services t to w and their folders, `db`, `library`, `test`, the seven at the root), 37 files, 739 tests, all passed. `routes/connectionsread`, `routes/connections`, `routes/holdingsatconnections` and `library/manual` ran once more after the last change of a sentence and passed.
- **Ten suites did not run, on every run:** `routes/dashboard`, and `services/ceilingsroad`, `execution`, `gasroads.walk`, `runroad`, `spec110a.pay`, `spec110b.approve`, `spec117.sandbox`, `specone1b.limit` and `specplain2.limits`. Each builds the contracts for itself and `forge build` failed there.
- **Two suites failed once in a first run of group 1 and passed by themselves, and passed in every later run:** `routes/actions.test.ts`, one test, which found two acts of one moment in the other order; and `services/incomingwatch.heldbounded.test.ts`, nine tests, whose place read back empty. Neither is touched by this work; neither was changed.
- **Not run:** lint; `build:deploy` and everything of the bundle; `forge`; `packages/solana`'s own suite, which nothing here touches; `./ci.sh` as one command.

Red on the commit each was written against, BY WHAT EACH ASSERTS AND NOT BY A RUN: the builder may not move to an earlier commit, so no new test was run against the commit before it. The saved work's suites and the suite beside External wallets ask roads and a table main does not have. The reader's suite and the roads' suite ask a reader group 1 does not have: its deployment offers no provider. The refusals' test, the manual's test and the pages' new assertions ask codes, a chapter and sentences group 2 does not have: the four old codes, no section, no sentence. The pinned lists in the reader's suite (the seventeen left out, the 41 classes, the statuses) were each first run against an empty expectation and were red there.

## Decisions taken without an answer, each for review

- **Six endings, seven sentences.** The brief names four endings in one place and six in its tests. Six are built as outcomes of their own, and `failed` stands for what is none of them.
- **The sentence of `refused` was changed** from "The provider refused the read." to one that names the key, so that it is told apart from a refusal of the place.
- **Too many requests and a wrong count are told as an answer with an error**, though the library files them with the network's faults: the provider answered.
- **`protobufjs` at the lowest version of the range**, the one the session's trial used.
- **The statuses of the eleven refusals are the statuses they were answered with before.** Only the codes and, for `refused`, a sentence changed.
- **The canned answers were written from memory of the providers' references**, and the library's parser is what holds them.
- **No suite was written for the bundle**, since none could be run once, and a suite that builds the bundle itself would be the refused command carried through a script.
- **The guard and the double are test files of the server** (`src/test/`), beside the harness.
- **The record is in this one file**, named without the word the doorway refuses in a path. The CHANGELOG's entry of Spec AER360-CONNECT-1 still names the file that entry intended; that entry is the saved work's and is left as it was written.

## What waits on the owner

- **A key's permissions cannot be checked.** The library has no one form to say what a key may do. The form instructs; nothing verifies. A client who pastes a key that can withdraw has given AER 360 a key that can withdraw, sealed, and used only to read.
- **Only the main account is read.** A provider's other accounts (margin, futures, earning, sub-accounts) are not asked for.
- **Which people sign a connection.** As the saved work has it: the charter's number for a change of no family (C12), signed by those who stand as approvers. Left as it is.
- **Whether the read belongs at the asking or at the last approval.** As the saved work has it: once, at the asking, before anything is kept. Left as it is.
- **Limited mode.** Verified by reading the Connections roads, their service and the reader: none of them asks what mode an estate is in. By the record of Spec AER360-PLAIN-2, what limited mode holds back is a payment above the estate's limit for one transaction; the builder found nothing of it that holds back a read, and did not read every road of the product for it. So an estate in limited mode connects to a real provider and is shown its real balances there. Nothing was built for it.
- **Whether the Holdings file should carry these balances.** It does not.
- **A mark for Connections in the sidebar, and its place in the tour.** It wears the Wallets' mark, and is a stop on the guided tour because the navigation is one shared table.
- **The production deployment's own country is refused by some providers.** It is told at the first read, at the asking, in the provider's own words, and, as said above, a bare refusal at a provider's door is told under "could not be reached, or answered that it is not available", not under "refused the place".
- **Whether an install on the building machine should run a package's own script.** It was not refused here.
- **Amounts a provider states as numbers.** The library reads them as floating numbers before the reader sees them. Up to a floating number's digits they are the same amount; beyond, digits are lost and nothing can tell the reader. Which of the 88 state amounts so is not known to the builder.
- **An account that holds a debt** (a negative amount) is not read at all, by the seam's law.
- **The user-agent the library sends** names a browser. Whether AER 360 should say who it is to a provider is the owner's.
- **Time and memory.** A read is at least one request more than the balance, each time, since nothing is kept between reads; the library paces them. The session measured about 160 megabytes for a process holding the library; the builder measured nothing.
- **The whole build**, as the head of this file says.
- **Rule 197 and rule 199 of the doorway.** Neither gave a reason. What in the two commands they refused is the owner's to say.

## The security reading of `a7fb148`, and what became of each finding

The Fleet's security reading of pull request 182 at `a7fb1483` found nine things: none critical, none high, one medium, three low, five informational. They were answered on this same branch by Reader's repair 208, a builder other than the one that built the spec, on 17 December 2026. Five were fixed, each in a commit of its own that names its number and carries a test; four are not faults, and the reason of each is below. No pull request was opened and nothing was merged.

### At the head of the repair

1. **THE WHOLE SUITE DID NOT RUN, AND NEITHER DID LINT OR THE BUILD.** The doorway refused the first two forms of the test command (below). The foreman ruled that the forms this file records as having run for the builder before ("What ran") may be run, one named test file at a time, and the type check once for each of the server and the web. So each fix was shown red before and green after by its own test file, the suites the fixes touch were run, and the type check ran once on the head. Nothing else ran: not the rest of the server's test files, not the whole of the web's or the shared package's, not lint, not `yarn build`, not `build:deploy`, not `./ci.sh`. **The reviewing side runs the full gate before anything merges.**
2. **FIGURES WERE CHOSEN WITHOUT AN ANSWER**, because no document gave them, and each is for the owner's review: eight reads at one time in the deployment and two at one provider; a thousand assets from one answer; twenty askings in an hour for one person and forty for one estate. Each is a named constant of one file.
3. **THREE THINGS THE READING PROPOSED WERE NOT BUILT**, each said under its finding: a ceiling on how many connections an estate may hold; a refresh of the balances outside the page's own read; a process of its own for the reader.
4. **WHAT A VIEWER IS SHOWN OF A FAILED READ CHANGED** (finding 4): on Holdings and in the list of connections, a read that gave no figure is shown by how it ended, in that ending's own sentence, and no longer followed by what the exchange said. That is a change to what Spec AER360-CONNECT-2 built on purpose, made because the reading shows that those words tell a viewer what a short supplied value is.

### Every refusal of the doorway, in its own words

- `git remote show origin | head -20; gh pr view 182 …; gh api …` in one call: "aercode-hook: DENIED by bear — no note (hold hold_9353bff860f40385788ff2775e3e5278; receipt rcp_28e74c98e284229416cbf38dad45f8bd)", and the owner's line: "The Fleet refused this call: it could not read the command with certainty, since git remote is read as a listing; write it again plainly, as git remote -v." Written again as `git remote -v` alone; it ran.
- A call that listed the folder, printed two `package.json` files and the head of `.env.example`: "aercode-hook: DENY — A credential is never read from a session, whatever the brief says. (rule 47 of policy q1-8c23b8e86282; receipt rcp_4974baca518a02ca3336547109f14c44)". That file was not read, then or after, by any means.
- `cd apps/server && TEST_DATABASE_NAME=aeraccounts_test_repair208 yarn vitest run src/routes/holdingsatconnections.test.ts 2>&1 | tail -40`: "aercode-hook: DENY —  (rule 199 of policy q1-8c23b8e86282, leaf [0]; receipt rcp_de527b248892e04bdeb13cd3f501cf4b; what the verdict could not see: command_line, network)".
- `TEST_DATABASE_NAME=aeraccounts_test_repair208 yarn workspace @aeraccounts/server test src/routes/holdingsatconnections.test.ts`: the same rule 199, "receipt rcp_675a68e1b8d0018fd728c57ac4305e2d". The builder tried no further form and asked. The answer: a refusal under rule 199 is of the form of a command and not of the act (the owner's ruling R178), and the forms this file records may be run, one named test file at a time, the type check once for each of the server and the web, stopping for good at the first refusal. None of them was refused.
- A `python3` script, written into the command, that would have changed two files: "aercode-hook: DENY —  (rule 197 of policy q1-8c23b8e86282; receipt rcp_f3805447b6be55e5d1d2839f654ce9ac; what the verdict could not see: command_line, cloud)". Nothing was run in its place: the two files were changed with the builder's editing tool, which is what it is for.

### Finding 1 (medium), fixed in `f68b96b`: concurrent openings of Holdings each began a read of their own

**The fault.** The short memory was asked before a read and written only after it; nothing remembered a read under way. Every opening of Holdings that arrived while a provider was being read began a read of every connected connection.

**The fix** (`services/connections.ts`).

- **The read under way is kept in the memory** (`rememberedOrRead`), keyed by connection: every caller that arrives while it runs awaits that one read. A connection removed while it was being read is not remembered.
- **Reads take turns** (`takeTurn`, `readConnection`): at most `CONNECTION_READS_AT_ONCE`, 8, in the deployment, and at most `CONNECTION_READS_AT_ONCE_PER_PROVIDER`, 2, at one provider, the reads at the asking among them. A read beyond that waits its turn, in the order of asking, for at most as long as a read may take. One that gets no turn is NOT BEGUN: the provider is asked nothing, the read says "Too many reads were under way, so this one was not begun. It is read at the next opening.", the connection's row keeps how its last read ended, and nothing is remembered, so the next opening reads it.
- **An answer that names more than `CONNECTION_ASSETS_MAX`, 1,000, assets gives nothing**, and says why. By the seam's law a figure is never thrown away, so the answer is not cut to its first thousand.

**Said, because it is so.** With a turn to wait for, the longest the page can wait for one connection is twice a read's bound, where it was once. An estate with more connections at one provider than that provider's number has them read two at a time. The figures are constants of the file, as the bounds of time are, and are no rule about any estate: no client is refused anything by them.

**Not built.** (a) **A ceiling on how many connections an estate may hold.** The one precedent in this repository, the external wallets' register, rules that such a figure "is the owner's and is set on the deployment; no figure is made a rule in code", and closes the register where the setting is absent. Doing the same here would close Connections on every deployment until a setting is given, which is the owner's to decide and not a repair's. What the turns above bound is what one estate can cost the process and a provider at one time, however many connections it holds; what they do not give is fairness between estates, since an estate with very many connections can keep the deployment's turns busy and make others wait. (b) **A refresh outside the page's own read.** The spec reads a connection when the page is opened; changing that is a change of design.

**Tests** (`routes/holdingsatconnections.test.ts`, four new). Six openings by two people and two reads by the service, while the provider is held: one read is under way, and each is answered it. Red before the fix: nine reads where two were due. The turns at one provider and in the deployment, with the rest waiting and then read. A read that gets no turn: not begun, the provider not asked, the row unchanged, nothing remembered. The most assets taken, and one more.

### Finding 2 (low), fixed in `13ba667`: nothing bounded how often the asking read a provider

**The fault.** Every well-formed asking read a provider once, with whatever was typed, from the deployment's one address, and a failed one wrote a row to the trail, without end.

**The fix** (`services/connectionaskings.ts`, called by `askConnection`). One person may make `CONNECTION_ASKINGS_PER_PERSON`, 20, askings in an hour and the people of one estate together `CONNECTION_ASKINGS_PER_ESTATE`, 40. What is counted is an asking that reaches the read, whatever its ending, so a key that works buys no further tries; an asking refused before the read is not counted. Beyond the number the asking is refused before the provider is asked, in a code of its own, **`CONNECTION_ASKINGS_LIMITED`** (429): it reads nothing, saves nothing and writes no row to the trail, and says whose number was met and in how many minutes to ask again. Counted in the process's memory, as the limit on Bitcoin readings is (`services/bitcoin/limit.ts`). The ceiling on reads at one time is finding 1's, which the asking's read goes through.

**The refusal, exactly.** The vocabulary's sentence: "More connections were asked for than may be asked for in an hour, so this one was not asked for. Nothing was read and nothing was saved. Ask again later." What a person is told: "This connection was not asked for: you have asked for 20 connections in the last hour, which is as many as one person may ask for in an hour. Nothing was read and nothing was saved. Ask again in 60 minutes." And for an estate: "This connection was not asked for: 40 connections have been asked for in this estate in the last hour, which is as many as one estate may ask for in an hour. Nothing was read and nothing was saved. Ask again in 60 minutes." Reference B of the manual carries it, as the room's twelfth refusal; the edition is still 0.32 (0.29 as built), which is this pull request's own.

**That the asking answers whether the key worked** is the brief's own ruling ("the person is told why") and is not changed; what is changed is how many times it can be asked.

**Tests** (`routes/connections.test.ts`, two new). Twenty keys tried and refused by the provider, then the next: 429 in its own code and sentence, the provider not asked, no row in the trail, a key that would read refused the same, another estate untouched. Red before the fix: 400 where 429 was due. And the count itself on a clock of the test's own: a person's number, an estate's, another estate, and what is older than the hour forgotten.

### Finding 3 (low), fixed in `41cf1f3`: the Holdings page waited on, and failed with, the connections

**The fix, in three parts.**

- **The page is answered whatever becomes of the connections** (`routes/aer360.ts`). The estate's own holdings are read first and answered as they are. Where the read of the connections throws, the heading "At exchanges" says one sentence, `HOLDINGS_AT_CONNECTIONS_NOT_READ`: "What this estate holds at its connections could not be read just now. Nothing else on this page is changed by that. Open the page again in a moment." Nothing of what was thrown is told to the person. The cause is written to the deployment's log by its class and the database's own code where it has one, never by its words, which may quote a provider. The page (`Holdings.tsx`) says the sentence and does not say that the estate has no connection.
- **A character that is not shown is a space** (`withoutTheSecret`): every control character of a provider's words gives way to a space before they are kept. The reading understood that the database refuses a NUL and had not seen it; the test shows it: "invalid byte sequence for encoding "UTF8": 0x00".
- **Boot asks for the table** (`db/connectionsschema.ts`, called in `index.ts` beside the watcher's check): the table of connections and every column the code names, and the server does not start where one is not there, naming it and migration 0061.

**Not changed, and said.** The page still waits for a slow provider, up to a read's bound and, since finding 1, up to twice that where a read waits its turn. The reading names no closing for that way in beyond the refresh outside the read that finding 1 says was not built.

**Tests.** `routes/holdingsatconnections.fails.test.ts` (two): the reader's list throwing, and the table itself set aside for one request, each answered 200 with everything else of the page byte for byte what it is without a connection; and a provider's words that carry a NUL kept with a space in its place. Red before the fix: 500 where 200 was due, and the database's refusal. `db/connectionsschema.test.ts` (two), on databases of its own: a database that took every migration passes; one on which 0061 was passed over by the migrator is refused, naming the table and the migration; one whose table lacks a column is refused, naming the column. `screens/connections.test.tsx` (one): the page says the sentence. Red before the fix.

### Finding 4 (low), fixed in `937cb12`: forms a value travels in that were not taken out, and the taking-out as a tell

**The tell, closed as the reading proposes.** A value is taken out of words wherever it stands, and the library's words follow a pattern anybody can know: with a passphrase `mark`, a viewer was shown `btc[redacted]ets GET https://api.btc[redacted]ets.net/…`. So **what a provider or the library said of a connection that stands is kept on no row, remembered nowhere and shown to nobody**: such a read is kept, remembered and answered by how it ended, in that ending's own sentence, which is the library's own class for it (`readConnectedConnection`). **The words are told once, at the asking, to the person who typed the values**, with every part of what he typed taken out, as before. What the reader itself says in a sentence of its own quotes nothing and is still kept: the seam gains `ConnectionReader.ownWords`, the sentences a reader writes itself, and the service keeps the words of a standing connection's read only where they are, whole, one of them.

**The forms** (`withoutTheSecret`, `everyFormOf`). Beside the forms the spec built: the value as JSON writes it, with the slash as it is and escaped; as a form writes it; and in hexadecimal in either case, for a value of four characters or more. And the words are read as they stand and again with what writes a character otherwise undone, a layer at a time, to three layers: a character JSON writes after a backslash or by its number, and a character an address writes by its number in either case. Only whole values are taken out until the last layer is undone, because a part taken out of the middle of a value that is still escaped on either side leaves its two ends unmatched. Then the parts, of every form at once: one form's run no longer leaves the short end of another form's run standing.

**Not kept, and said.** The reading proposes keeping "the status and the library's class". The class is kept, as the outcome. **The provider's status is not kept**: only the words carry it, and the brief forbids telling by words. **Not taken out**, as before: a signature, a digest or a token made from a value. And where the kept words are shown to the person who asked, what wrote a character otherwise now reads as the character.

**Tests** (`routes/connectionwords.test.ts`, six). The forms: as JSON writes it in four ways, in hexadecimal, as a form writes it, as an address writes it with small letters. The tell: Holdings, the list and the row hold the ending's sentence and no mark, for another person who sees the whole estate; the reader's own sentence is still kept, and the same words from a reader that does not name them are not; the person who asked is told the words once and the trail holds none. Four were red before the fix.

### Finding 5 (informational), not a fault

The server refuses to start in production where `STEPUP_HMAC_SECRET` is not set (`config.ts`: "production requires SESSION_SECRET and STEPUP_HMAC_SECRET"), so the secret written in the source is reached only outside production. Both that fallback and the write of the challenge's time to the passkey's record are the form every passkey ceremony of main already has: the fallback stands in `routes/visibility.ts`, `routes/agents.ts`, `routes/agentcorner.ts`, `routes/onboarding.ts`, `routes/passkeysign.ts`, `routes/workspace.ts` and `services/approvals.ts`, and the write in the first six of those and at sign-in (`routes/auth.ts`). With the secret set, only a time the server issued verifies, as the reading itself says. This pull request copies that form and brings no fault of its own; changing it is a change to every ceremony, which the correction does not let a repair make. Read for this: `config.ts`, `services/stepup.ts` (`assertFresh` refuses a challenge older than 120 seconds and sets no bound on a later time, which only the fallback could reach).

### Finding 6 (informational), not a fault

`isKnownAsset` asks by own property (`Object.prototype.hasOwnProperty.call` over a frozen table, `packages/shared/src/money.ts`), and `assetDecimals` is reached only behind it, so `constructor`, `toString` and `__proto__` read as not known and are shown with the words "Not priced here". Nothing inherited is ever read as an asset, and `minorUnitsOf` is never given anything that is no number of decimals. That a code a provider gives which equals one the estate knows is priced as the estate's asset is the spec's own rule ("where the asset is one this estate knows and a current rate stands for it"). And since finding 3, anything thrown there would not fail the page.

### Finding 7 (informational), fixed in its one fault, in `1bc3983`

**`protobufjs` is named at 7.6.6**, the newest version of the range the reader's library asks for (`^7.5.3`). The reading could not check advisories; `yarn audit` could, and names fourteen that cover 7.5.3, the last of them closed in 7.6.6. One exact version still; the lock file was written by the plain `yarn install`, and its change is confined to that package's own entry and the ranges it states for what it depends on, of which it no longer asks for `@protobufjs/inquire`. A test reads the server's `package.json` and the package as installed (`services/connectionlibrary.versions.test.ts`, red before the fix at 7.5.3), and the reader's own suite of 25 passed over the library with it. **The bundle the session tried held 7.5.3**: the session's trial of the bundle is to be made again.

**Not changed, and said.**

- **Whether an install runs a package's own script** already waits on the owner (above). The plain install ran again for this fix and printed nothing of any script. The repository's package manager has no list of packages allowed by name, so turning scripts off is a change to how the whole repository installs.
- **`ws` 8.21.0**, which the library names at that exact version, is covered by one advisory that `yarn audit` names, closed in 8.23.0. The reader opens no socket of that kind: it calls one method, which reads over HTTP. Only a change of the library's version, or an override of what it names, moves it.
- **A process of its own for the reader**, which holds no sealing master. That the library runs in the process that opens the sealed keys, and that a key's permissions cannot be checked, is said above under what waits on the owner. It is a design of the deployment, and no repair of one finding.

### Finding 8 (informational), not a fault

The guard records by the estate's standing rule that a narrowed read lands a sight-refusal row (`routes/aer360.ts`, `scope`: "AUDITED WHENEVER A READ IS ACTUALLY NARROWED"). For the same person the Holdings read already writes one such row at each opening, as every read of that room does, and did before this pull request. So the row for the connections is that rule kept, and no new way to grow the trail: a person whose sight is of a part of the estate could write a row by opening any page of the room before this work. Whether a narrowed read should be recorded once and not at each opening is a question about that rule, for the whole room. Read for this: `mayDrawRegister` (`routes/exports.ts`), which records on this call as the reading supposed.

### Finding 9 (informational), not a fault

It is an account of what the reading could not read, and names no fault. Of what it lists, this repair read: `scrubKey` (it takes a value out whole, by value, wherever it stands, which is what finding 4's tell rests on); `mayDrawRegister` (finding 8); `assertFresh` and `deriveChallenge` (finding 5); `isKnownAsset` and `assetDecimals` (finding 6); the configuration's check of the two secrets (finding 5); and the watcher's check at boot, which finding 3's follows. Not read by this repair either: `requireScopedCaller`, `requireChangeSigner` and the forgery check behind `mutating`; `changeGovernanceFor` and `changeSignatureVerdict`; `sealCredential` and `openCredential`; `verifyAuthentication`; `fiatEquivalent`; the error handler; and the library itself. The road that asks holds no limit of its own in `routes/guards.ts`: the file names none.

### Existing tests changed by the repair, each with why

- `routes/connections.test.ts`: the walk of the room's refusals holds twelve codes where it held eleven, and answers the twelfth by the limit's own raise (finding 2); a read of a standing connection that was refused, and one that failed, is kept by the ending's sentence where it was kept by the provider's words (finding 4, two tests).
- `routes/holdingsatconnections.test.ts`: `notRead`, and the row's words, are the ending's sentence where the provider's words followed it (finding 4); its stub may have its bound set (finding 1).
- `routes/connectionsread.test.ts`: on a connection that stands, each of the six endings is shown by its own sentence and no longer matches what the provider or the library said; the row holds the sentence where it held the provider's echo with each value taken out (finding 4).
- `library/manual.test.ts`: Reference B's twelve refusals where it held eleven (finding 2).

No test was removed or skipped.

### What ran in the repair, and what each printed

One named test file at a time, by the forms this file records above; the server's in a database of the repair's own, `aeraccounts_test_repair208`.

- `yarn install --frozen-lockfile`: "Done in 4.80s." And the plain `yarn install` for finding 7: "success Saved lockfile. Done in 1.71s."
- `node_modules/.bin/tsc --noEmit -p apps/server` and `-p apps/web`, once each, on the head after the last change of code: nothing printed.
- `node_modules/.bin/vitest run --root apps/server`, each file after the last change that touches it: `routes/holdingsatconnections.test.ts` 10 passed; `routes/connections.test.ts` 23; `routes/connectionsread.test.ts` 14; `routes/connectionwords.test.ts` 6; `routes/holdingsatconnections.fails.test.ts` 2; `routes/holdingsatconnections.beside.test.ts` 1; `db/connectionsschema.test.ts` 2; `services/connectionlibrary.test.ts` 25; `services/connectionlibrary.versions.test.ts` 1; `services/mirrorstatus.test.ts` 12; `library/manual.test.ts` 46; `library/specplain2.words.test.ts` 6.
- `node_modules/.bin/vitest run --root apps/web`: `screens/connections.test.tsx` 13 passed; `screens/holdings.test.tsx` 15.
- `node_modules/.bin/vitest run --root packages/shared`: `plainwords.test.ts` 10 passed; `rung.test.ts` 7.
- **Red before each fix, by a run:** finding 1, nine reads where two were due; finding 2, 400 where 429 was due; finding 3, 500 where 200 was due, the database's refusal of a NUL, the page's sentence, and a check at boot that did not exist; finding 4, four tests; finding 7, 7.5.3 below 7.6.6.
- `yarn audit --groups dependencies`: 155 advisories over 233 packages, of the whole repository and not of this work. Read for `protobufjs` and for what this pull request added; the rest is main's and is not this repair's.
- **Not run:** every other test file of the server, the web and the shared package; lint; `yarn build`; `build:deploy`; `forge`; `./ci.sh`.

### What waits on the owner, from the repair

- **The four figures**: 8 and 2 reads at one time, 1,000 assets, 20 and 40 askings in an hour.
- **Whether an estate should be held to a number of connections**, and whether by a setting of the deployment as the external wallets are.
- **Whether the balances should be refreshed outside the page's read**, so that no opening of Holdings waits on a provider.
- **That a viewer is no longer shown what an exchange said of a failed read**, only how it ended; and that the status a provider answered with is kept nowhere.
- **Whether a narrowed read should be recorded at each opening** (finding 8), for the whole room.
- **The fallback of the step-up secret outside production** (finding 5), for every ceremony.
- **`ws` 8.21.0**, and the 155 advisories `yarn audit` names over the repository.
- **The bundle, again**, with `protobufjs` 7.6.6.

## Closed by Spec AER360-CONNECT-3 (18 December 2026): what this record said was left, and what is so now

The sixth item of the owner's list of 10 December had two parts. This record built the first as far as the balances. Spec AER360-CONNECT-3 builds what was left of both, and its own record is `docs/specs/aer360-connect-3-connections-finished.md`. What a reader of this file must now read otherwise:

- **"What the reader is": `fetchBalance` is no longer the only method the reader calls.** It calls two, each by its name and each a read: the second is `fetchDepositAddress`, asked only of a provider whose own table of abilities says `true` for it. The call that makes a deposit address is never made and is named nowhere. The reader's source test holds the file to those two members. What the library offers for the second was taken from that spec's brief and is held by the reader's double; it was not read in the library's files and not tried against a provider.
- **"How a read ends": a read of a deposit address has the same endings and one more**, that the provider or the key cannot answer deposit addresses, or holds none for that asset on that network. `key_not_read_only` is no ending of that read: where the reader's judgment of an error would give it, the read is told as one that failed.
- **The one list of what a connection may do holds two abilities**, `read_balances` and `read_deposit_address`.
- **The ceiling `AER360_CONNECTIONS_PER_ESTATE` counts both kinds of connection**: a connection to a provider, and this estate's own side of a connection with another estate that waits, has agreed or is connected. With the setting unset both roads are closed, in the one code and sentence.
- **The four steps a connection walks to be approved are four functions of `routes/connections.ts`**, which a connection between estates walks too. Nothing of them changed.
- **The bound on askings** (`services/connectionaskings.ts`) now also counts each read of a deposit address, and its class, with figures unchanged, bounds the tries at a word between estates, counted apart.
- **Still as this record says**: a key's permissions cannot be checked; only the main account is read; nothing is moved out of a provider, and no call that is not a read is made there.
