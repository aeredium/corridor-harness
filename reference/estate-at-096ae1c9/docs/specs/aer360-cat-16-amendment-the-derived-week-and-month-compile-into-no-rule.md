# Spec AER360-CAT-16, amendment of 30 October 2026: the derived week and month are shown and recorded and compile into no rule

The owner's builder brief of 30 October 2026, carried out as the second commit of pull request 144 on `feat/aer360-cat-16-the-figures-of-a-policy`. It amends `aer360-the-figures-of-a-policy-under-the-rulings-of-29-october.md` beside it: section 4's compile of the derived figures into `weekly_volume` and `monthly_volume` rules is struck; everything else of that spec stands as built. Nothing in the user interface changes beyond what the first commit changed.

## 0. Why, in the owner's words and the facts

The owner, 30 October 2026: "This is dangerous. I would prefer to rectify everything with the builder now before merging."

The fact, read in api_bis3 at 24a4191 (`internal/gateway/days_amount.go`, `evaluation_facts.go`, `the_gateway_asserts_the_days_amount_test.go`, `docs/enclave-envelope-source.md`): on Group 100 the gateway asserts the day's amount only (Spec VF1: "Do not assert weekly or monthly figures"), `weekly_usd` and `monthly_usd` travel empty, and the enclaves refuse a `weekly_volume` or `monthly_volume` rule fail-closed when no fact stands behind it. The platform lifts such rules out of what the engine reads on its admin road alone (`internal/access/admin_policy_dollars.go`); the estate writes its charter's policy through the account's own road, which lifts nothing. So the two derived rules the first commit compiled beside every daily rule would reach the cluster, and every signing of an estate whose charter compiled under version 16 would be refused on Group 100 as "policy evaluation on party 0 rejected the request: denied", the refusal a client company met on 29 October for another cause.

## 1. What changes

The derived weekly and monthly figures stay exactly as the first commit built them everywhere they are shown or recorded: the read-back's line beside every daily figure, the confirm page's confirmation of it, the capacity reader's derived measures, `derivedUsdCents` on the charter, the explain door's words, the library articles and every sentence. They compile into no rule: `onboardingcompiler.ts` writes the daily rule alone, as version 15 wrote it, and no `weekly_volume` or `monthly_volume` rule is emitted for C3, O1, X2 or AG3 or anywhere else. The sub-estate comparison of the week and the month stays on the derived figures of both sides, as built. The strike's sentence for C3W and C4 says the week and the month are derived from the day and shown, and that their enforcement waits on the gateway asserting them.

Every test that expected the two derived rules in the compiled policy is amended to assert their absence and the daily rule's presence; every test of the derived figures on the read-back, the confirm, the capacity reader and the charter stands. The pull request body gains one paragraph at its head saying what this amendment does and why, in the words of section 0, and that enforcement waits on a gateway spec that asserts the week and the month (a Group 100 change, on the owner's word). The CHANGELOG line says the derived figures are shown and recorded and not yet enforced.

## 2. Proof

The suites that run where the builder builds; the ones that need the contracts phase run on the Studio's gate. A mutation check with the daily rule removed, red and restored, and one with a derived rule re-added, red and restored.

## 3. The push

One commit on the same branch, pushed; the pull request's body amended; said on the pull request in a comment naming the commit. Never merged by the builder.
