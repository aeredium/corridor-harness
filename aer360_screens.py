"""
THE SCREENS, AS THE BROWSER LEG READS THEM (Spec HRW-1 §2, the Optimiser: "one new module and one new table file for selectors").

Every route the browser leg opens, every heading it reads, every control it presses — by the accessible name a person's screen
reader announces and Playwright's get_by_role computes — every label it types into, and every sentence it expects to read, pinned
here byte for byte from the AER 360 web application at aeredium/AERAccounts main, commit 9d347790 (25 December 2026, version 0.203;
Spec HRW-3), each with the file it was read from beside it. Paths: `web/` is apps/web/src/, `shared/` is packages/shared/src/ (the
@aeraccounts/shared package the screens import), `server/` is apps/server/src/. Nothing here is composed by the harness: a sentence the
estate composes is pinned with the function that composes it, and the browser leg reads the rest off the page.

WHETHER IT IS STILL TRUE IS ASKED BY ONE COMMAND. `python3 aer360_out_of_date.py --estate <a checkout of AER 360>` holds each word below
against the file named beside it and names each that is there no more; `--where` prints the line. No line is written here, because a line is
out of date at the next merge. Until 26 December 2026 this table stood on the pages of 8 October with nothing to say so, and the leg could
not walk past R3. A word the estate composes from its own records, or its stylesheet's name for a thing, says so beside itself ("composed"):
no file holds it, and the walk alone does.

THE ACCESSIBLE NAME. Where a control carries an aria-label, that is its name; where it carries a visually-hidden span, the span's
words are part of its name ("Send again" + " — the same invitation, to Ben Signatory"); a radio or a box is named by its label (a
standing's radio by its aria-labelledby, the standing's name alone). A label that wraps hidden text (the interview's money field) is
matched on its opening words, never exactly; a control whose hidden words the estate composes from a record the harness does not
hold (a seat's `{seat.name || seat.email}`) is matched on its visible word, within its own row.

THE MANUAL'S WORDS (MANUAL_WORDS) are the Client Manual's, for R8's Customer Support comparison: first as the product's own library
carries the manual (apps/server/src/library/articles/manual/, kept in step with the screens by pull request), then the owner's edition,
v8 of 20 September 2026 (the Filing Cabinet, Client Manual drawer), where the two differ. The manual names few controls by label; where it
names one, the page must offer it, and where it says a sentence the founder will read, the page must say it. The library's quotations were
held against the manual's chapters at 9d347790: every one stands, word for word (its references are chapter 17 there, 15 in October). One has changed
since, and stands here as edition 0.48 says it (Spec HRW-7).
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

SOURCE = "aeredium/AERAccounts main at 9d347790 (25 December 2026, version 0.203; Spec HRW-3)"
# THE PAGES AS THEY STOOD WHEN THEY WERE LAST WALKED: git's own id of each file of apps/web/src the browser leg goes through, at the commit above, over which
# the whole leg passed on 26 December 2026. A page can keep every word and be walked another way (the network was typed, and is chosen from a list), so
# aer360_out_of_date.py names each page that has changed since. After a walk of a later commit has passed, its ids are written here.
# The last id of each page that holds more than one is the page in the website's own look, with the seven corrections that ship with it (Specs AER360-MIDNIGHT-1
# and AER360-SEVEN-1), over which the whole leg passed on 27 December 2026, twice over one company, before it shipped (Spec HRW-5). Four pages stand under
# one id again, as Spec AER360-PASSKEY-1 leaves them, walked twice over one company before it shipped (Spec HRW-6): App, Invite, Runs and SignIn. The leg
# reads the company's name, the invitation page and the sign-in page where that spec puts them, and no longer walks those pages as they were before it.
# Nine pages as Spec AER360-LIST-1 leaves them, walked twice over one company before it shipped (Spec HRW-7), on 28 December 2026: the last id of each. Runs
# stands under that one alone: a payment is said to be paid there, and the leg no longer looks for the word that stood before it.
# Eight pages as Spec AER360-ELEVEN-1 leaves them, walked twice over one company before it shipped (Spec HRW-8), on 30 December 2026: the last id of each.
# PayeeRegistry and People stand under that one alone: the form that adds to each opens by its button there, and the leg presses it.
# Three pages as Specs AER360-PAYEE-NET-1 and AER360-TOLD-1 leave them, walked twice over one company before they shipped (Spec HRW-9), on 30 December 2026:
# Onboarding, PayeeRegistry and PaymentEntry, the last id of each.
# Three pages as Spec AER360-SENT-BACK-1 leaves them, walked twice over one company before it shipped (Spec HRW-12), on 31 December 2026 and 1 January 2027: ApproverInbox,
# PaymentEntry and Runs, the last id of each.
WALKED_PAGES = {
    "App.tsx": ("8a0cf29bc26f4d12fc45057ca8bc7fec25fdad54", "5bb39b23e2eeceecbb19ed46e6ea81701e621002", "18b55797792e0a2bc7ab8e37b65208faaf8485c4", "4f47c0c0ca82bdd3b3c4d037c43bcaf68cf4a340", "3e38d49f1635e82a47e10bd571c681edf1bf6846"),
    "components/ChainSelect.tsx": "9f045de9ce6cfe308ad92d60896a7691de755015",
    "components/Journey.tsx": "9229c4653a7b8d6b41863430ff9558d6acb9bc33",
    "components/Ledger.tsx": ("426a0a86a480626c8a204598ceaa7a8e8326079e", "39b92b87548ab4e06e103702bfda55e06a4ed27e", "be728299196381128aa8d50f801a9c7516feb569"),
    "components/Refusals.tsx": "a97199b82f95a40dc94edb6d483831e7a7ec4260",
    "components/ui.tsx": ("dfbefbb531e1216b12cddd99ebc0a33723bd7b7b", "f977d0f8013b9834cc928d02172a898ef585ead1", "3b2ff7ddf9a15560c16b7506bd66681ef3c1f36b", "2eb3fd14a8c9d8a1682cd08423a78f18b622dd13"),
    "screens/Aer360.tsx": ("be41118df46116b825686e0ebf4f2a620b760fce", "a16bcdbc7f865fe0cb1c109d3abfbbc05b86cd95", "35d027ebeb2d13e37112b83555eab1ac262dadc4", "59f856849746f81a52627470054822b43dad72cd"),
    "screens/ApproverInbox.tsx": ("9ac7d4ee8f8e07e6aff7c8677d0ac2e2c28e819c", "16a880a47fd1f16906ae9cf620c8a41befcec7e2", "2d618155d97b86522c20ad67d6a54f88377ec86e", "e324a903cab0fe060ef68d9a3820b19cdab5b2e2", "f7c9b57251789280ad059ba184534a28c9d0cf1b", "50e3d23dc63460dd6e23efb12aa659a5d83270fb"),  # the third as Spec AER360-WALK-1 leaves it, walked before it shipped
    "screens/Invite.tsx": "66dc4ba9205733201956ad7883722a1bedfef290",
    "screens/Onboarding.tsx": ("2ed9edc84271714b0e561a66150a1a09af543d33", "abced52e78ff8e49056dafe8d710e884c057003e", "98b8a7f65e98448a4a7d6c977e4821023d404ae3", "14b643fd77d0de5b9d3e0a1eac665cd1a8ec9090"),
    "screens/PayeeRegistry.tsx": ("e99cd1f1809341e3b4145656064ec2f390ab157f", "b3faf166595a1358663cece51f6e1732f6c1c5cf"),
    "screens/PaymentEntry.tsx": ("3e281ab739c0e370048cca2f37d34322a16a5507", "1e9c68058e0e23f4a80f91ddf4f07d6b48da902d", "1e5738e2577d969866388ef152d4e28c5915ee97", "5b1d62bacf249dcd66d02efb24b3cab7e84464a5", "834d9cb4d81f7253c0d8f2b941d4c5cc710f4a02", "d89df56491a6c8291be40dd0d9f4f856091c92a0", "5369c430e4618afdd8dfb160d551588aa4504564", "12d422401045eb1debbea766dc2c27db955037cc"),  # the third as Spec AER360-WALK-1 leaves it, four words fewer, walked before it shipped
    "screens/People.tsx": ("a1e17ad0c31304feac93ce7e8ef99dcf6e0950e1", "935f398fb1506e45d4ff377d478838618cc7f143", "f70cc9dd6e6e34b8df8905ea16aa103a345f3e1e"),
    "screens/Runs.tsx": ("550201b60628f8aaf83f2ba82a83612b0e81de30", "ef55e65f43b84d86ee7f3947e071fa6535247869", "cb5b77a1353a07cc3d0a6ac3a9bb425debebd516"),
    "screens/SignIn.tsx": ("b3e8ad07fd501211dd819b2707ace885a63c1392", "5bd85bb8f7c2e255cdec7706d0c6cd4e44f8702a"),
    "screens/WalletPrincipal.tsx": ("755bd45f9c92b5d1d849c9d13b5c4aa022010d2b", "43ccf2692bb7e1be550d28237ed5babf4f8b9935"),
    "screens/Wallets.tsx": ("9dfdee200453f0749b8b9e407d5aaf2c93091f87", "b8654324204b72bf1830ac87bbe0132a226881df", "1159e8d9d79e8fd5b26c8b96484d40ea7e2f3482", "e977ec63dbff0a87ba4a529f559310b1ff505a38"),
}

# ---------------------------------------------------------------------------
# The people the browser leg seats, and the estate's own words for its seats and entries.
# ---------------------------------------------------------------------------
APPROVERS = ("ada", "ben")                         # R4 and R6: the two approvers, each in a browser context of their own (Spec HRW-1 R6)
ESTATE_ENTRY = "aer-accounts"                      # server/services/charterceilings.ts, isEstateOwnSigningEntry: the entry provisioning births
AUTHOR_ENTRY_SUFFIX = " (author)"                  # server/services/charterceilings.ts — the founder's entry, f"{first} (author)", drawn up by the birth script (group100_invite.sh)
PRODUCTION_GROUP = "group-100"                     # composed by the access platform, not the estate: the one signing group a client account stands on (Spec 113; the Group 100 brief)
# invite.mjs's one line where the birth gave no --email (Spec AER360-SEAT-CASE §3.2), read from the birth printout
NO_EMAIL_LINE = "no --email given: this founder's presses will carry no name until one is recorded"  # server/invite.ts

# ---------------------------------------------------------------------------
# The estate's roads the browser leg reads the store through (as the API leg reads it), and the platform's one read road.
# ---------------------------------------------------------------------------
SESSION_ROUTE = "/v1/auth/session"                 # server/routes/auth.ts — the session the passkey opened: credentialId, workspace, roles
INVITES_ROUTE = "/v1/invites"                      # server/routes/invites.ts — the register: email (invitee_email), state, redeemedAt, credentialId
INTERVIEWS_ROUTE = "/v1/onboarding/interviews"     # server/routes/onboarding.ts — begin: {interview, page}
CHARTER_ROUTE = "/v1/onboarding/charter"           # server/routes/onboarding.ts — {standsWritten, inForceSince}
APPROVER_SEATS_ROUTE = "/v1/approver-seats"        # server/routes/approverseats.ts — {charterStands, seats: [{name, email, state, onRoster, …}], summary}
WALLETS_REGISTER_ROUTE = "/v1/aer360/wallets"      # server/routes/aer360.ts — {register: {wallets: [{walletId, walletNumber, address, keyed, chains, level, …}]}}
PLAN_ROUTE = "/v1/aer360/plan"                     # server/routes/aer360.ts — {signingGroup: {accountId, assigned, standing, sentence}}, read live from the platform
PAYEES_ROUTE_API = "/v1/payees"                    # server/routes/payees.ts — {payees: [{displayName, addresses: [{id, chain, address, whitelistStatus}]}]}
GUIDE_ROUTE_API = "/v1/guide"                      # web/components/Guide.tsx — asked every second and a half for as long as a page stands (GUIDE_POLL_MS): never waited on
SETS_ROUTE_API = "/v1/sets"                        # server/routes/sets.ts — the runs register: {sets: [{id, reference, status, instructions: [{invoiceRef, …}]}]} (R7s-2 reads it for a run the belt must not have dialled)
SET_ROUTE = "/v1/sets/%s"                          # server/routes/sets.ts — {set: {status, approval, instructions: [{status, txHash, failureReason, …}], trail}}
ADMIN_POLICIES_ROUTE = "/v1/admin/accounts/%s/policies"  # the platform's admin read of an account's entries (server/services/aapclient.ts, listPolicyEntriesAsAdmin)

# ---------------------------------------------------------------------------
# The shell (web/App.tsx).
# ---------------------------------------------------------------------------
SIDEBAR_NAME = "Sections"                          # web/App.tsx — nav[aria-label="Sections"]
CSS_ESTATE_NAME = "header[role='banner'] .brand-banner-company"  # a selector, composed — web/components/Brand.tsx: visually-hidden "Company: " then the workspace's name,
# the first thing of the page since Spec AER360-PASSKEY-1; until then nav[aria-label='Sections'] .brand, "Estate: ", at the head of the sections
ESTATE_PREFIX = "Company: "                        # web/components/Brand.tsx — the hidden word before the company's name
JOURNEY_NAME = "Your journey"                      # shared/journey.ts JOURNEY_BAR_LABEL — the bar under the banner, "Step n of 7 — …" and Continue
CSS_CARD = "section.card"                          # a selector, composed — web/components/ui.tsx, Card: section.card, its title an h2 in div.card-head
CSS_REFUSAL = ".refusal"                           # a selector, composed — web/components/Refusals.tsx, RefusalNotice: role alert, or status where acknowledgeable
CSS_LEGEND = "legend"                              # web/screens/Onboarding.tsx — the question's prompt
CSS_READ_BACK_LINE = "dl > div"                    # a selector, composed — web/screens/Onboarding.tsx, each line: dt prompt, dd spoken

# ---------------------------------------------------------------------------
# R1 — the invitation page (web/screens/Invite.tsx), outside the shell.
# ---------------------------------------------------------------------------
INVITE_ROUTE = "/invite"                           # web/App.tsx — the invitation link owns its route absolutely (spec 64, count 1): no shell there
ENROLMENT_CREATE_ACTION = "Create my key now"      # shared/enrolment.ts — the one button; until Spec AER360-PASSKEY-1 the page asked the device by itself first
PASSKEY_NAME_LABEL = "The name your device shows when you sign in"  # shared/passkeys.ts — the field above it, holding the company's name
PASSKEY_NAME_KEEP_OR_WRITE = "Keep the company’s name, or write your own. It cannot be changed later."  # shared/passkeys.ts
INVITE_DEAD_HEADING = "This invitation could not be opened"  # web/screens/Invite.tsx — then the estate's refusal (INVITE_INVALID, its cause in the detail)
ENROLMENT_KEY_EXISTS = "Your key exists, and you are signed in."  # shared/enrolment.ts
ENROLMENT_KEY_AND_SEAT_GRANTED = "Your key exists and your seat is granted — you can approve now."  # shared/enrolment.ts
ENROLMENT_KEY_EXISTS_SEAT_PENDING = ("Your key exists, and you are signed in. Your charter names you an approver and your seat could not be recorded yet — "
                                     "your estate’s key holder can grant it in the People room with one press.")  # shared/enrolment.ts
# enrolmentCompletedSentence (shared/enrolment.ts): the completing heading is one of the three, from what the estate confirmed of the seat
ENROLMENT_DONE_HEADINGS = (ENROLMENT_KEY_EXISTS, ENROLMENT_KEY_AND_SEAT_GRANTED, ENROLMENT_KEY_EXISTS_SEAT_PENDING)  # shared/enrolment.ts


def continue_label(estate: str) -> str:
    """web/screens/Invite.tsx — "Continue to {session.workspace.name}", the page's one next step once the key exists."""
    return "Continue to %s" % estate


# ---------------------------------------------------------------------------
# R2 — the sign-in page (web/screens/SignIn.tsx), and where a founder lands.
# ---------------------------------------------------------------------------
SIGN_IN_HEADING = "Sign in"                        # web/screens/SignIn.tsx — rendered for any URL with no session (web/App.tsx), no shell there
SIGN_IN_BUTTON = "Sign in with passkey"            # web/screens/SignIn.tsx (busy: "Waiting for your passkey…"), where this browser has opened no company yet
SIGN_IN_COMPANIES = "Companies opened on this browser"  # web/screens/SignIn.tsx — the list of them, one button for each, since Spec AER360-PASSKEY-1
SIGN_IN_ANOTHER = "Sign in with another passkey"   # web/screens/SignIn.tsx — the button above, where that list stands
SIGN_OUT = "Sign out"                              # web/App.tsx — at the foot of the sections


def sign_in_company(company: str, person: str) -> "re.Pattern[str]":
    """
    web/screens/SignIn.tsx — the button that opens a company this browser has opened: its name first, then who signs in and when they last did. Both names
    are held whole: "Harness Holdings Two" begins as "Harness Holdings" does, and only what follows the company's name tells the two apart.
    """
    return re.compile(r"^%s %s, last opened " % (re.escape(company), re.escape(person)))

LANDING_HEADING = "Consolidation"                  # web/screens/Aer360.tsx — `/`; the landing law sends a new estate to its journey's route instead

# ---------------------------------------------------------------------------
# R3 — the Policy Interview (web/screens/Onboarding.tsx), and the catalog's ceilings (server/services/questioncatalog.ts, since version 15).
# ---------------------------------------------------------------------------
ONBOARDING_ROUTE = "/onboarding"                   # web/App.tsx
ONBOARDING_HEADING = "Onboarding"                  # web/screens/Onboarding.tsx
POLICY_CARD = "The Policy Interview"               # web/screens/Onboarding.tsx
BEGIN_POLICY_INTERVIEW = "Begin the Policy Interview"  # web/screens/Onboarding.tsx
AMEND_THE_CHARTER_CONTROL = "Change the charter"   # shared/refusals.ts — the same button, where a charter stands written; read by this leg and never pressed
NEXT_BUTTON = "Next — commit this answer and continue"  # web/screens/Onboarding.tsx — aria-label of "Next →"
ADD_ENTRY = "Add another entry"                    # web/screens/Onboarding.tsx
TEXT_ANSWER_LABEL = "Your answer"                  # web/screens/Onboarding.tsx — a pull-down where the server sends the answers (the country, A4), typed otherwise
CHOOSE_OPTION = "Choose…"                          # shared/choices.ts CHOOSE — the first line of every pull-down: not an answer, and choosing it sends none
CURRENCY_LABEL = "Currency"                        # web/screens/Onboarding.tsx
MONEY_LABEL = "Amount in US dollars"               # web/screens/Onboarding.tsx — the figure's instruction, and more, stand inside the label: matched on these words
PERCENT_LABEL = "Percentage"                       # web/screens/Onboarding.tsx
# THE PEOPLE ALREADY NAMED ARE CHOSEN, NOT TYPED (Spec AER360-PLAIN-2, item 5): one pull-down a person, each option "{name} — {work email}"
# (shared/choices.ts personChoiceLabel); typed only where the server sends nobody to choose from.
ROSTER_SINGLE_LABEL = "One person, from the people you named"  # web/screens/Onboarding.tsx
ADD_A_PERSON_LABEL = "Add a person, from the people you named"  # web/screens/Onboarding.tsx — the empty pull-down after the last person chosen
ROSTER_SINGLE_TYPED_LABEL = "One email address, from the people you named"  # web/screens/Onboarding.tsx
ROSTER_MULTI_TYPED_LABEL = "Email addresses, comma separated, from the people you named"  # web/screens/Onboarding.tsx
DEFAULT_LIST_FIELDS: List[Dict[str, Any]] = [{"key": "label", "label": "Name"}, {"key": "address", "label": "Email or address"}]  # web/screens/Onboarding.tsx
READ_BACK_HEADING = "The read-back"                # web/screens/Onboarding.tsx
CONFIRM_CHARTER = "Confirm with my passkey — author this charter"  # web/screens/Onboarding.tsx
CHARTER_WRITTEN_HEADING = "The charter is written"  # web/screens/Onboarding.tsx — an h2 inside the receipt's card
INTERVIEW_AWAITING_APPROVALS = "awaiting_approvals"  # shared/wire.ts — a write that waits (the book's Policy Interview never does)
# Beside C2 and C3 stands one instruction and no note (catalog version 23, Spec AER360-SHORT-1): the question's `instruction`, said beside the figure.
CEILING_FIGURE_INSTRUCTION = "Required, and above zero."  # shared/interviewkinds.ts
CHARTER_CEILINGS_REQUIRED = ("The company ceiling (C2) and the daily total (C3) must each be a figure above zero: the signing platform refuses every "
                             "payment on an account whose ceilings are not set.")  # shared/explain.ts
# A zero typed at C2: ANSWER_INVALID, HTTP 400 (server/services/onboarding.ts; server/http.ts), its message shared/explain.ts
CEILING_ZERO_REFUSED = "This estate does not accept a zero here. %s Write the figure itself." % CHARTER_CEILINGS_REQUIRED  # composed — shared/explain.ts, around the sentence above


def list_field_label(label: str, index: int) -> str:
    """web/screens/Onboarding.tsx — a list entry's field: "{field.label} (entry {i + 1})"."""
    return "%s (entry %d)" % (label, index + 1)


def roster_person_label(index: int) -> str:
    """web/screens/Onboarding.tsx — a person chosen on a roster of several, and the first pull-down of an empty one: "Person {i + 1}, from the people you named"."""
    return "Person %d, from the people you named" % (index + 1)


def principal_of_label(wallet: str) -> str:
    """web/screens/Onboarding.tsx — the principals' chapter, a wallet whose birth recorded no principal: "Principal of {wallet}", a pull-down."""
    return "Principal of %s" % wallet


def successor_for_label(wallet: str) -> str:
    """web/screens/Onboarding.tsx — the same chapter, on every row: "Successor for {wallet}", a pull-down that arrives at "not yet decided"."""
    return "Successor for %s" % wallet


# ---------------------------------------------------------------------------
# R3 and R4 — People (web/screens/People.tsx).
# ---------------------------------------------------------------------------
PEOPLE_ROUTE = "/people"                           # web/App.tsx
APPROVER_SEATS_CARD = "Approver seats"             # web/screens/People.tsx
# A FORM THAT OPENS IN ITS PLACE (web/components/InPlace.tsx, Spec AER360-ELEVEN-1): People and Payees put the list first, and the form stands beneath
# the button that asks for it, in a group of the button's own name. It is folded, but where there is nothing on the list yet.
INVITE_OPENS = "Invite someone"                    # web/screens/People.tsx — the button, and the group the form stands in
INVITE_CARD = "Invite someone to a standing"       # web/screens/People.tsx
INVITE_NAME_LABEL = "Full name"                    # web/screens/People.tsx
INVITE_EMAIL_LABEL = "Email address"               # web/screens/People.tsx
# The standings the form mints (shared/standings.ts): Executive (wire author) and Overseer (wire viewer, the default). An approver is
# invited as an Executive, as the API leg mints `author` for Ada and Ben; the radio is named "Level 1 Executive" once /v1/visibility says level 1
# (standingName, shared/standings.ts), and the form asks the pen to be accepted before it will submit (web/screens/People.tsx).
EXECUTIVE_STANDING = "Executive"                   # shared/standings.ts
LEVEL_ONE_EXECUTIVE = "Level 1 Executive"          # composed — shared/standings.ts standingName
PEN_LABEL_WORDS = "should hold the pen"            # "Yes — {name} should hold the pen." (web/screens/People.tsx)
INVITE_SUBMIT = "Invite, and show me the link"     # web/screens/People.tsx
INVITE_SENDS = "Send the invitation"               # web/screens/People.tsx — the same button where the link goes to the person by email alone (Spec AER360-RULES-1)
INVITED_HEADING_WORDS = " has been invited as "    # web/screens/People.tsx — "{displayName} has been invited as {an Executive | a Level 1 Executive}"
INVITE_LINK_LABEL = "One-time invitation link"     # web/screens/People.tsx — shown once; the harness never screenshots a page showing it
HIDE_THE_LINK = "I have sent the link — hide it"   # web/screens/People.tsx
SEAT_WORDS = {"seated": "Seated", "enrolled_not_seated": "Enrolled, not seated", "invited": "Invited — awaiting their key",
              "not_enrolled": "Not yet enrolled"}  # shared/enrolment.ts SEAT_STATE_WORDS


# A seat's own controls carry, hidden, `{seat.name || seat.email}` — the charter's name for the person where it gives one, else the address as
# the charter wrote it — so the harness finds each within the seat's own row by the words a person sees, and never composes the hidden half.
SEAT_INVITE = re.compile(r"^Invite(?: |$)")        # web/screens/People.tsx — a seat not yet enrolled: it fills the form and mints nothing
SEAT_WITHDRAW = re.compile(r"^Withdraw it(?: |$)")  # web/screens/People.tsx — a seat whose invitation stands: withdrawn at once, no confirmation
SEAT_STATE_MEANING_SEATED = "your policy names their credential; they may approve"  # shared/enrolment.ts, hidden beside the pill

# The register (web/screens/People.tsx): every invitation the estate has issued, a pending one with its own Send again and Withdraw; the
# Withdraw asks once more in the row ("Withdraw the invitation to {name}? …") before it sends anything. A person the charter names at A8 and not at
# C11 (an approver of changes, not of payments) has no seat row, so the register is where the founder meets their invitation.
INVITATIONS_CARD = "Invitations"                   # web/screens/People.tsx
REGISTER_WORDS = {"pending": "Pending", "redeemed": "Redeemed", "revoked": "Revoked", "expired": "Expired"}  # composed — web/lib/format.ts statusPill, titleCase of the register's word


def withdraw_from_register_label(name: str) -> str:
    """web/screens/People.tsx — a pending invitation's "Withdraw" and, hidden, " the invitation to {displayName}"."""
    return "Withdraw the invitation to %s" % name


def confirm_withdraw_label(name: str) -> str:
    """web/screens/People.tsx — the row's second question answered: "Yes — withdraw {displayName}’s invitation" (POST /v1/invites/{id}/revoke)."""
    return "Yes — withdraw %s’s invitation" % name


# ---------------------------------------------------------------------------
# R5 — Wallets (web/screens/Wallets.tsx).
# ---------------------------------------------------------------------------
WALLETS_ROUTE = "/wallets"                         # web/App.tsx
WALLETS_HEADING = "Wallets"                        # web/screens/Wallets.tsx
FUNDING_WALLET_CARD = "Funding wallet"             # web/screens/Wallets.tsx — a fresh estate's card, the absence and the press
GIVE_FUNDING_WALLET = "Give this estate its funding wallet"  # web/screens/Wallets.tsx
FUNDING_WALLET_NOTE = "Funding wallet"             # web/screens/Wallets.tsx — role note: "Funding wallet: <address>, on <stack>."
FUND_THIS_ACCOUNT_NOTE = "Fund this account"       # web/screens/Wallets.tsx — "Fund this account with USDC on … Gas is bought separately, on the gas account."
NEW_WALLET_CARD = "A new wallet"                   # web/screens/Wallets.tsx — an author of root standing, once a funding wallet stands
CREATE_NEW_WALLET = "Create a new wallet"          # web/screens/Wallets.tsx
WHOSE_WALLET_LEGEND = "Whose wallet is this?"      # web/screens/Wallets.tsx — the press's second question: the network is asked first (NETWORK_LEGEND) and the principal after (PRINCIPAL_LEGEND)
THIS_ESTATE = "This estate"                        # web/screens/Wallets.tsx
BEFORE_WALLET_BORN_NOTE = "Before this wallet is born"  # web/screens/Wallets.tsx — "Level 1 — head office: …"
# THE PRINCIPAL IS BORN WITH THE WALLET (Spec AER360-PRINCIPAL-1; web/screens/WalletPrincipal.tsx): both presses that bear a wallet, the funding
# wallet's and a new one's, ask for one seated Level 1 person, chosen from a pull-down of "{name} ({work email})" and never typed; the successor is
# optional and arrives at "not yet decided". Without a principal the estate refuses the press (WALLET_PRINCIPAL_REQUIRED).
PRINCIPAL_LEGEND = "Who is the principal of this wallet?"  # web/screens/WalletPrincipal.tsx
PRINCIPAL_LABEL = "Principal"                      # web/screens/WalletPrincipal.tsx
SUCCESSOR_LABEL = "Who would replace the principal if something happened to them (optional)"  # web/screens/WalletPrincipal.tsx
CREATE_IT = "Create it"                            # web/screens/Wallets.tsx
PAY_FROM_THIS_WALLET = "Pay from this wallet"      # web/screens/Wallets.tsx — a link on every keyed wallet's card


def principal_note(number: str) -> str:
    """web/screens/WalletPrincipal.tsx — a wallet's card: role note named "Principal of wallet {n}": "Principal: {name} · successor: not yet decided"."""
    return "Principal of wallet %s" % number


def fund_wallet_note(number: str) -> str:
    """web/screens/Wallets.tsx — the born wallet's card: role note named "Fund wallet {n}", the estate's fund sentence."""
    return "Fund wallet %s" % number


# R5s — the network question the press asks first (Spec AER360-SOL-114 §3.3; web/screens/Wallets.tsx). A radio group, its legend the
# question, two radios named by their labels; the Ethereum-family networks are the standing answer and Solana the other; the press carries
# `chain: 'evm' | 'solana'` on both of its steps (createwallet.test.tsx). Nothing on the screen speaks of recovery, on either network.
NETWORK_LEGEND = "Which network does the wallet stand on?"  # web/screens/Wallets.tsx
EVM_NETWORK = "The Ethereum-family networks (EVM)"          # web/screens/Wallets.tsx
SOLANA_NETWORK = "Solana"                                   # web/screens/Wallets.tsx
RECOVERY_WORDS = re.compile(r"recover", re.IGNORECASE)      # the one word a Solana wallet's card and the wallet's routes must not say (the owner's ruling of 23 October 2026)


# ---------------------------------------------------------------------------
# R6 — Payees (web/screens/PayeeRegistry.tsx).
# ---------------------------------------------------------------------------
PAYEES_ROUTE = "/payees"                           # web/App.tsx
ADD_PAYEE_OPENS = "Add a payee"                    # web/screens/PayeeRegistry.tsx — the button at the head of "Payees — who you pay", and the group its form stands in (Spec AER360-ELEVEN-1); a card of its own until then
PAYEE_NAME_LABEL = "Name"                          # web/screens/PayeeRegistry.tsx
PAYEE_CHAIN_LABEL = "Chain"                        # web/components/ChainSelect.tsx — chosen, never typed (Spec AER360-CHAIN-SELECT-1): the estate's own networks by the names a person reads
PAYEE_ADDRESS_LABEL = "Address"                    # web/screens/PayeeRegistry.tsx — a trailing space is trimmed by the judgment, never refused (shared/payeeaddress.ts)
ADD_PAYEE = "Add payee"                            # web/screens/PayeeRegistry.tsx
PAYEES_CARD = "Payees — who you pay"               # web/screens/PayeeRegistry.tsx
SEND_FOR_APPROVAL = "Send for approval"            # web/screens/PayeeRegistry.tsx — the same name on every row: scoped by the row
APPROVE = "Approve"                                # web/screens/PayeeRegistry.tsx — likewise
PAYEE_BADGES = ("Approved payee", "One-off")        # web/components/ui.tsx, PayeeBadge — what stands beside a payee's name wherever a payment is listed
# An approved address is said "Approved" (Spec AER360-SEVEN-1); it was "Whitelisted" until then, in a row whose badge says "Approved payee", so the one word finds
# the row of either page (Spec HRW-5).
STATUS_WORDS = {"proposed": "Proposed", "pending_promotion": "Pending promotion", "whitelisted": "Approved",
                "rejected": "Rejected"}            # composed — web/lib/format.ts statusPill, titleCase of the register's word but for the approved
# R6s — beside a Solana address whose USDC token account does not stand, the room says so (web/screens/PayeeRegistry.tsx:
# `addr.solanaUsdcAccount === false`); null says nothing. The address field's own judgment refuses the three faults before anything is sent
# (PayeeRegistry.tsx, shared/payeeaddress.ts payeeAddressRefusal), in the server's own sentences.
HAS_NOT_RECEIVED_USDC = "has not received USDC yet"  # web/screens/PayeeRegistry.tsx

# ---------------------------------------------------------------------------
# R7 and R7b — Enter payments (web/screens/PaymentEntry.tsx), the run's page (web/screens/Runs.tsx), the Approver inbox (web/screens/ApproverInbox.tsx).
# ---------------------------------------------------------------------------
ENTRY_ROUTE = "/entry"                             # web/App.tsx
ENTRY_HEADING = "Enter payments"                   # web/screens/PaymentEntry.tsx
REFERENCE_LABEL = "Reference for this run"         # web/screens/PaymentEntry.tsx — left empty, the run is created as "Payment run"
DEFAULT_REFERENCE = "Payment run"                  # web/screens/PaymentEntry.tsx — `reference || 'Payment run'` (a sandbox estate stores it marked "S-")
PAY_FROM_LABEL = "Pay from"                        # web/screens/PaymentEntry.tsx — options "This estate’s funding wallet" and sourceWalletLabel(w)
FUNDING_WALLET_OPTION = "This estate’s funding wallet"  # web/screens/PaymentEntry.tsx — the Pay from option for the funding wallet (R7s-2 pays a SOL row from it, to meet the belt)
ADD_PAYMENT = "Add another payment"                # web/screens/PaymentEntry.tsx
ONE_OFF_LABEL = "This is a one-off payment to an address that is not on our approved list"  # web/screens/PaymentEntry.tsx
ONE_OFF_NAME_LABEL = "Who is being paid"           # web/screens/PaymentEntry.tsx
ONE_OFF_ADDRESS_LABEL = "Address"                  # web/screens/PaymentEntry.tsx
PAYEE_LABEL = "Payee"                              # web/screens/PaymentEntry.tsx
CHAIN_LABEL = "Chain"                              # web/components/ChainSelect.tsx — a pull-down of the estate's networks; a listed payee's address chooses its own (PaymentEntry.tsx choosePayeeAddress)
ASSET_LABEL = "Asset"                              # web/screens/PaymentEntry.tsx — a pull-down of what the chosen network carries, closed until a network is chosen
AMOUNT_LABEL = "Amount"                            # web/screens/PaymentEntry.tsx
INVOICE_LABEL = "Reference (inv #, description)"   # web/screens/PaymentEntry.tsx
CHECK_RUN = "Check this run"                       # web/screens/PaymentEntry.tsx
REVIEW_CARD = "What the checks found"              # web/screens/PaymentEntry.tsx
LEAVES_FROM_NOTE = "Leaves from"                   # web/screens/PaymentEntry.tsx
RUN_TOTAL_WORDS = "Run total:"                     # web/screens/PaymentEntry.tsx — "· needs N approval(s), and never yours", or "· … executes when you submit it"
# The founder's confirmation of a repeat (web/screens/PaymentEntry.tsx): "I have checked the possible repeat{s} above and want to continue"
ACKNOWLEDGE_REPEATS_WORDS = "I have checked the possible repeat"  # web/screens/PaymentEntry.tsx
CHECK_AGAIN = "Check again"                        # web/screens/PaymentEntry.tsx
SUBMIT_RUN = "Submit this run"                     # web/screens/PaymentEntry.tsx — POST /v1/sets then /v1/sets/{id}/submit, then /runs/{id}
IDEMPOTENCY_KEY_REUSED = "IDEMPOTENCY_KEY_REUSED"  # shared/refusals.ts; server/services/payoutsets.ts; HTTP 409
RUN_ROUTE = "/runs/%s"                             # web/App.tsx
SUBMISSION_NAME = "Your submission"                # web/screens/Runs.tsx — role status: submittedWords (shared/runs.ts)
RUN_STATUS_NAME = "Status of this run"             # web/screens/Runs.tsx — role status: runStatusWords (shared/runs.ts)
PAYMENTS_CARD = "Payments"                         # web/screens/Runs.tsx — each payment: payee, amount, asset, chain, status, transaction, reason
CANCEL_RUN = "Cancel"                              # web/screens/Runs.tsx — the author's own draft, waiting or approved run, not while it executes
INBOX_ROUTE = "/inbox"                             # web/App.tsx
APPROVE_WITH_PASSKEY = "Approve with passkey"      # web/screens/ApproverInbox.tsx — the same name on every run's card: scoped by the card
# For a payment the platform refused, the run's own page says one plain sentence of the estate's, what the refusal means and the thing to do (Specs
# AER360-116 and AER360-117): the server's, on the payment itself (`founderSaid`), so the leg quotes the one that payment carries. It stands first since
# Spec AER360-LIST-1, and the platform's own words behind it, under "The exact words"; they stood first until then. This is the one that stood before the
# rest, for a payment the platform refused because the charter states no ceilings.
ESTATE_PLAIN_SENTENCES = ("Your charter does not yet state the company ceiling and the daily total. Answer the two questions in the Onboarding room, "
                          "then make the payment again.",)  # shared/explain.ts


def payment_card(number: int) -> str:
    """web/screens/PaymentEntry.tsx — each payment's card: "Payment {index + 1}"."""
    return "Payment %d" % number


def payee_option(name: str, network: str, key: str, offered: List[str]) -> str:
    """
    web/screens/PaymentEntry.tsx — a listed payee in the Payee list once whitelisted: "{displayName} — {network} — approved". The network stands there by
    the name a person reads, "Arbitrum One", since Spec AER360-MIDNIGHT-1, and stood by the registry's key, "arbitrum", until then. The one the page offers
    is the one chosen; where it offers neither, the one asked for is the one by the name. A page that offers the same payee in both forms offers it twice,
    and which of the two is chosen is not the harness's to guess: it says so.
    """
    said, keyed = ("%s — %s — approved" % (name, one) for one in (network, key))
    if said != keyed and said in offered and keyed in offered:
        raise ValueError("the Payee list offers %s twice, by its network's name and by its key: %r and %r" % (name, said, keyed))
    return keyed if keyed in offered and said not in offered else said


# R7s-1 — the run's own page carries its trail (web/screens/Runs.tsx; server/routes/views.ts runViews, trail: true): a card
# titled Trail, an ordered list named "The trail of {reference}, oldest first", each item "<when> — <runTrailWords>: <said> · by <who> · <action>"
# (shared/runs.ts TRAIL_WORDS: "Payment 1 is being signed", "Payment 1 was sent to its network", "Payment 1 was paid", "Payment 1 failed").
TRAIL_CARD = "Trail"                                        # web/screens/Runs.tsx


def trail_list_label(reference: str) -> str:
    """web/screens/Runs.tsx — the trail list's accessible name: "The trail of {run.reference}, oldest first"."""
    return "The trail of %s, oldest first" % reference


TRAIL_WORDS = {"instruction.building": "is being built", "instruction.signing": "is being signed", "instruction.broadcasting": "was sent to its network",
               "instruction.confirmed": "was paid", "instruction.failed": "failed", "instruction.rejected": "was rejected"}  # shared/runs.ts, the payment's verbs

# R7s-3 — the Consolidation page (web/screens/Aer360.tsx) is where a wallet's holdings are read per asset: "Re-read every wallet now"
# (Aer360.tsx; busy: "Re-reading every wallet…") reads every wallet live (POST /v1/aer360/refresh); the section "Every wallet holder"
# (Aer360.tsx) lists each holder as a disclosure button whose panel is the holder's ledger (web/components/Ledger.tsx): a table with
# the columns Asset, Held and "In {currency}", one row group per wallet named "Wallet {n} · {name}" (aria-label), one row per asset held ("SOL",
# hidden " on solana"; the native amount; the value) — or one muted row with the wallet's absence sentence, never a zero standing in for unknown.
CONSOLIDATION_ROUTE = "/"                                    # web/App.tsx
REREAD_EVERY_WALLET = "Re-read every wallet now"            # web/screens/Aer360.tsx
EVERY_WALLET_HOLDER_HEADING = "Every wallet holder"         # web/screens/Aer360.tsx
REFRESH_ROUTE_API = "/v1/aer360/refresh"                    # server/routes/aer360.ts — POST (author): {holdings: {taken, skipped: [{holder, wallet, asset, reason}]}, …}
OVERVIEW_ROUTE_API = "/v1/aer360/overview"                  # server/routes/aer360.ts — {holders: [{name, wallets: [{walletNumber, name, absence, holdings: [{asset, chain, amountMinor, assetDecimals}]}]}]}
WALLET_NOT_READ_YET = "This wallet has not been read yet, so it shows no figure rather than a zero."  # server/services/consolidation.ts, the row's absence


def wallet_row_group(number: str, name: str) -> str:
    """web/components/Ledger.tsx — a wallet's row group in the holder's ledger: "Wallet {walletNumber} · {name}"."""
    return "Wallet %s · %s" % (number, name)


# ---------------------------------------------------------------------------
# THE MANUAL'S WORDS, station by station (R8, the Customer Support hat). `check`: "pressed" — the founder pressed a control beginning with
# `control`; "said" — the page said `words`; "duplicate" — met only where the duplicate screen spoke: the manual's word for the founder's
# confirmation is the refusal's own imperative, and the page's control is a box, which R8 says beside it as a note; "none" — the manual names
# no control here, and R8 sets its words beside the page's for the reader. `walked`: the request the step makes (method, path, and a field of
# its answer that must be set) — an item is held only where this run walked that step (a rerun on a charter, a wallet and payees that already
# stand walks none of them) and only at a station that passed (a failed station's own findings say what its page said).
# ---------------------------------------------------------------------------
LIBRARY = "the manual as the product's library carries it, apps/server/src/library/articles/manual/"
MANUAL_WORDS: Dict[str, List[Dict[str, Any]]] = {
    "R1": [{"source": LIBRARY + "03-getting-started.md; the same in v8, ch. 3 Getting started › The one step",
            "quote": "Open the invitation link. The page does exactly one thing: it creates your key. One confirmation on your device and you are enrolled — "
                     "the page tells you in plain words the moment it is done",
            "control": None, "check": "none", "walked": ("POST", r"^/v1/auth/invite/verify$")}],
    "R2": [{"source": LIBRARY + "11-claude-at-your-side.md; the same in v8, ch. 11 Claude at your side",
            "quote": "(The \"Sign in\" page is only for someone who already has a passkey; it cannot make one.)",
            "control": None, "words": SIGN_IN_HEADING, "check": "said", "walked": ("POST", r"^/v1/auth/login/verify$")}],
    "R3": [{"source": LIBRARY + "04-setting-your-companys-rules-the-policy-interview.md, since its edition 0.51 (before it a picture's caption: \"One question per "
                                "page. Next commits; leaving resumes here.\")",
            "quote": "There is one question on each page, and Next commits your answer.", "control": "Next", "check": "pressed",
            "walked": ("POST", r"^/v1/onboarding/interviews/[^/]+/answers$")},
           {"source": LIBRARY + "17-references.md (Spec AER360-115; not in v8, which has no C2 and calls a written zero a wall)",
            "quote": "Where a zero is written at C2 or C3: " + CEILING_ZERO_REFUSED, "control": None, "words": CEILING_ZERO_REFUSED, "check": "said",
            "walked": ("POST", r"^/v1/onboarding/interviews$")},
           {"source": LIBRARY + "04-setting-your-companys-rules-the-policy-interview.md; the same in v8, ch. 4 Part G",
            "quote": "The read-back: your whole charter is read back to you and nothing binds until you confirm it under your passkey.",
            "control": None, "check": "none", "walked": ("GET", r"^/v1/onboarding/interviews/[^/]+/readback$")}],
    "R4": [{"source": LIBRARY + "06-the-rooms-of-aer-360.md; v8, ch. 6 People, adds that every person holds a key of their own",
            "quote": "Invitations are sent, resent, and withdrawn here, and every person's true state is shown — including \"invited, awaiting their key.\"",
            "control": None, "check": "none", "walked": ("POST", r"^/v1/invites$")},
           {"source": LIBRARY + "03-getting-started.md; the same in v8, ch. 3",
            "quote": "if your role includes approving, your approver seat is granted at that same moment and the page says so.",
            "control": None, "words": "your seat is granted", "check": "said", "walked": ("POST", r"^/v1/auth/invite/verify$", "approverSeat.charterNamedThem")}],
    "R5": [{"source": LIBRARY + "06-the-rooms-of-aer-360.md (Spec 110a; not in v8)",
            "quote": "whose wallet it is, this estate's or a client's by name",
            "control": None, "words": WHOSE_WALLET_LEGEND, "check": "said", "walked": ("POST", r"^/v1/workspace/wallets/options$")},
           {"source": LIBRARY + "06-the-rooms-of-aer-360.md (Spec 110a; not in v8)",
            "quote": "A payment leaves the wallet it names: Pay from this wallet stands on every wallet the estate holds a key for.",
            "control": None, "words": PAY_FROM_THIS_WALLET, "check": "said", "walked": ("GET", r"^/v1/aer360/wallets$")}],
    "R6": [{"source": LIBRARY + "07-making-a-payment-end-to-end.md, edition 0.49 (Spec AER360-ELEVEN-1); v8, ch. 7 Step 1, has no button that opens the form",
            "quote": "Open the Payees room from the sidebar and press Add a payee. Its form opens in its place; where your estate has no payee yet, it is open "
                     "already. Enter their name, pick the network their address belongs to, paste the address, and press Add payee.", "control": ADD_PAYEE, "check": "pressed", "walked": ("POST", r"^/v1/payees$")},
           {"source": LIBRARY + "07-making-a-payment-end-to-end.md; the same in v8, ch. 7 Step 2",
            "quote": "If your rules require two or more, the address stays pending after the first press, and its row says so: how many approvals are "
                     "recorded, how many are still needed, and who may still approve.",
            "control": None, "words": "approvals recorded for this address", "check": "said",
            "walked": ("POST", r"^/v1/payees/addresses/[^/]+/approve$", "approvals")}],
    "R7": [{"source": LIBRARY + "07-making-a-payment-end-to-end.md, edition 0.52 (Spec AER360-FILE-RUN-1); v8, ch. 7 Step 3: \"When the run is complete, submit it.\"",
            "quote": "Then press Submit this run.", "control": "Submit this run", "check": "pressed", "walked": ("POST", r"^/v1/sets$")},
           {"source": LIBRARY + "17-references.md; the same in v8, ch. 15 Reference B › Duplicate (p. 53)",
            "quote": "DUPLICATE_UNACKNOWLEDGED: This looks like a payment that has already been made recently. Confirm it is intentional to continue.",
            "control": "Confirm it is intentional", "check": "duplicate", "when": "duplicate"},
           {"source": LIBRARY + "07-making-a-payment-end-to-end.md; the same in v8, ch. 7 Step 5",
            "quote": "Once the last required approval lands, the run executes. Each payment is signed and sent to its network. You do not need to do "
                     "anything; the run page shows each payment settle in turn.", "control": None, "words": "paid", "check": "said",
            "walked": ("POST", r"^/v1/sets$")}],
    "R7b": [{"source": LIBRARY + "07-making-a-payment-end-to-end.md, edition 0.52 (Spec AER360-FILE-RUN-1); v8, ch. 7 Step 3: \"When the run is complete, submit it.\"",
             "quote": "Then press Submit this run.", "control": "Submit this run", "check": "pressed", "walked": ("POST", r"^/v1/sets$")},
            {"source": LIBRARY + "17-references.md; the same in v8, ch. 15 Reference B › Duplicate (p. 53)",
             "quote": "DUPLICATE_UNACKNOWLEDGED: This looks like a payment that has already been made recently. Confirm it is intentional to continue.",
             "control": "Confirm it is intentional", "check": "duplicate", "when": "duplicate"},
            {"source": LIBRARY + "17-references.md (Spec AER360-RUN-ROAD); v8, ch. 15: \"A different payment run has already been submitted "
                       "under this reference.\", with no next step",
             "quote": "IDEMPOTENCY_KEY_REUSED: A different payment run already carries this reference. Open it, or change the reference.",
             "control": None, "check": "none", "walked": ("POST", r"^/v1/sets$")}],
    # Spec HRW-2: the Solana road's five, from the manual as the library carries it (chapter 13 and the references; v8 of 20 September predates the road)
    "R5s": [{"source": LIBRARY + "06-the-rooms-of-aer-360.md (Spec 110a; not in v8) — the screen asks the network first since Spec AER360-SOL-114, and the manual says so since Spec AER360-WALK-1",
             "quote": "whose wallet it is, this estate's or a client's by name", "control": None, "words": WHOSE_WALLET_LEGEND, "check": "said", "walked": ("POST", r"^/v1/workspace/wallets/options$")},
            {"source": LIBRARY + "13-the-two-doors-to-the-chain.md (Spec AER360-SOL-114; not in v8)",
             "quote": "Where the estate pays on Solana, the same law holds on the estate's own two sources: the estate names two endpoints of its own, broadcasts each "
                      "payment through the first and accepts its confirmation only when both have it, and reads the balance and the blockhash height from both before "
                      "any value depends on them.",
             "control": None, "check": "none", "walked": ("POST", r"^/v1/workspace/wallets$")}],
    "R6s": [{"source": LIBRARY + "07-making-a-payment-end-to-end.md, edition 0.49 (Spec AER360-ELEVEN-1); v8, ch. 7 Step 1, has no button that opens the form",
             "quote": "Open the Payees room from the sidebar and press Add a payee. Its form opens in its place; where your estate has no payee yet, it is open "
                      "already. Enter their name, pick the network their address belongs to, paste the address, and press Add payee.", "control": ADD_PAYEE, "check": "pressed", "walked": ("POST", r"^/v1/payees$")},
            {"source": LIBRARY + "17-references.md (Spec AER360-SOL-114; not in v8)",
             "quote": "“SOLANA_TOKEN_ACCOUNT_ABSENT”: This payee has not received USDC yet, so there is no USDC account on Solana to pay into. Nothing was sent. The "
                      "payee must receive USDC once before it can be paid here.", "control": None, "check": "none", "walked": ("GET", r"^/v1/payees$")}],
    "R7s-1": [{"source": LIBRARY + "07-making-a-payment-end-to-end.md, edition 0.52 (Spec AER360-FILE-RUN-1); v8, ch. 7 Step 3: \"When the run is complete, submit it.\"",
               "quote": "Then press Submit this run.", "control": "Submit this run", "check": "pressed", "walked": ("POST", r"^/v1/sets$")},
              {"source": LIBRARY + "13-the-two-doors-to-the-chain.md (Spec AER360-SOL-114; not in v8)",
               "quote": "Where the estate pays on Solana, the same law holds on the estate's own two sources: the estate names two endpoints of its own, broadcasts each "
                        "payment through the first and accepts its confirmation only when both have it, and reads the balance and the blockhash height from both before "
                        "any value depends on them.",
               "control": None, "check": "none", "walked": ("POST", r"^/v1/sets$")},
              {"source": LIBRARY + "17-references.md (Spec AER360-SOL-114; not in v8)",
               "quote": "“SOLANA_ROAD_CLOSED”: The Solana road is closed on this deployment, so nothing was read and nothing was sent. Send us the exact words and we "
                        "will tell you what to do.", "control": None, "check": "none", "walked": ("POST", r"^/v1/sets/review$")}],
    "R7s-2": [{"source": LIBRARY + "17-references.md (Spec AER360-SOL-114; not in v8)",
               "quote": "“WALLET_CURVE_MISMATCH”: This wallet’s key is not of the curve this payment’s network runs on — a wallet pays only on the network its key’s "
                        "curve belongs to, and nothing was sent. Make the payment again from a wallet of that network.",
               "control": None, "words": "This wallet’s key is not of the curve this payment’s network runs on", "check": "said", "walked": ("GET", r"^/v1/payees$")}],
    "R7s-3": [{"source": LIBRARY + "13-the-two-doors-to-the-chain.md; the same in v8, ch. 13 Two sources, or a stop",
               "quote": "Where AER 360 reads other chains, to settle a payment that arrives on Ethereum, Solana or another network, it reads two independent sources and "
                        "accepts the answer only when both agree on the chain's own facts: the block, the receipt, the balance.",
               "control": REREAD_EVERY_WALLET, "check": "pressed", "walked": ("POST", r"^/v1/aer360/refresh$")}],
}
