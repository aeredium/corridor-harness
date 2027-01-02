"""
THE ESTATE HARNESS'S PINNED TABLES (Spec T7): every address the estate harness may ever send,
and the one figure that decides where a payee's address lives.

Nothing here is a real counterparty's. Every address is DERIVED by the harness from a fixed
seed — keccak-256 of the seed and a label, the last twenty bytes, spelled with the EIP-55
checksum the payee road accepts (`packages/shared/src/payeeaddress.ts`: 0x followed by exactly
forty hexadecimal characters; the estate stores the lower-case form and treats mixed case as a
checksum, not an identity) — and every one of them is labelled a test address. A test proves
that none of them is any of the corridor's pinned addresses (`tables.py`, the venue contracts,
the fee address, the testers' destinations).

The ONE venue address S11 sends on purpose — to prove the estate's answer to a payee whose
address is a real exchange contract — is read from the corridor's `tables.py` AT RUN TIME
(`venue_address_for_probe`) and is never written here: the harness must never be able to
whitelist one by accident, and a table that does not hold it cannot be misread into doing so.

ON A REAL CHAIN THE PAYEE IS THE OWNER'S OWN WALLET (Spec T24, 3 October 2026). The derived addresses
have no key behind them: harmless on the AEREDIUM testnet, lost money anywhere else — since Spec T18
moved PAYEE_CHAIN to `arbitrum` the payments are real USDC, and the run of 28 September 2026 paid
US$18.24 to addresses nobody can spend from. So where PAYEE_CHAIN is not one of TESTNET_CHAIN_NAMES
the harness pays only the owner's own wallet, read at run time from ~/.aer360-harness/payee.env
(OWNER_PAYEE_ADDRESS, EIP-55 checksummed; OWNER_PAYEE_CHAIN equal to PAYEE_CHAIN) and never written
here or anywhere in the repository; the derived table serves the testnet and the probes S11 expects
refused. The book's three payments on a real chain total one dollar (`aer360_answers.py`).
"""
from __future__ import annotations

import os
import re
import sys
from typing import Any, Dict, List, NamedTuple, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corridor_harness import checksum_address, keccak256  # noqa: E402  the corridor's own keccak and EIP-55

# The seed every test address is derived from. Changing it changes every address at once,
# which is the point: no address here was ever typed, so none can be a real one mistyped.
SEED = "aer360-harness test addresses — Spec T7, 19 September 2026"

# THE CHAIN IS ONE WORD IN ONE PLACE (Spec T18, 24 September 2026; Bear: "Let's move to Arbitrum."). The chain a payee's
# address lives on, the chain every payment is made on, and where that word comes from. The harness answers C9 (the networks
# beside Aeredium) with the display name below; since AER 360 Spec 106 the compiler writes the choice by the registry's id
# (`packages/shared/src/chains.ts`, chainIdForName; `onboardingcompiler.ts`, chainAllowlist — until 106 it lower-cased the
# display name, which is the id for "Ethereum" and a chain nothing knows for "Arbitrum One"), and the registry names the
# chain `arbitrum`: display name "Arbitrum One", family evm, chain id 42161, payouts true. Everything the harness sends or
# expects about a chain reads PAYEE_CHAIN at run time — S3's expected recorded networks, the payees' chain, the payee
# resolution, S7's notes and the Treasury sentence, the register and asset reads, the venue probe — so moving the chain is
# moving these two lines and nothing else. The sandbox's own network, `aeredium-testnet`, is not in that registry, so the
# payee road (`isKnownChain`) would refuse a payee address declared on it; the harness records which networks the compiled
# charter names.
PAYEE_CHAIN = "arbitrum"
C9_NETWORK_CHOICE = "Arbitrum One"
# Spec T35 (13 December 2026; the estate's Spec AER360-ONE-1a): since 15 November 2026 an estate uses the networks its own charter names and
# is refused any other at its doors (NETWORK_NOT_OFFERED, in a sentence that names question C9), whatever its realm. The harness pays on two:
# PAYEE_CHAIN, for the three payments, and Solana, for the Solana payee and the SOL payment (Spec T29). So the book answers C9 with both, each
# by the display name the page offers, and the compiled charter records the registry's id of each after Aeredium's.
C9_SOLANA_CHOICE = "Solana"
C9_NETWORK_CHOICES = (C9_NETWORK_CHOICE, C9_SOLANA_CHOICE)

# Spec 106's rule, mirrored for the auditor's read-back of the networks (packages/shared/src/chains.ts, chainIdForName;
# onboardingcompiler.ts, chainAllowlist): after a trim, a case-insensitive exact match on a served display name or on the id of
# a chain the platform serves answers the id; anything else the compiler lower-cases exactly as it always did (Bitcoin → bitcoin),
# so every standing charter reads back unchanged. The rows are the registry's for the names C9 serves, read on 24 September 2026.
REGISTRY_IDS_BY_NAME = {"ethereum": "ethereum", "arbitrum one": "arbitrum", "arbitrum": "arbitrum", "solana": "solana"}


def chain_id_for_name(name: Any) -> str:
    """The id the compiler writes for a network a person chose (Spec 106), else the choice lower-cased, as the compiler falls back."""
    wanted = str(name).strip().lower()
    return REGISTRY_IDS_BY_NAME.get(wanted, wanted)


# The two beside the book's own that the estate's sentences name to this harness: the table of venues' contracts has rows on both (packages/shared/src/chains.ts, displayName).
NETWORK_NAMES_BESIDE_THE_BOOKS = {"ethereum": "Ethereum", "base": "Base"}


def network_name(chain: Any) -> str:
    """The name a person reads for a network, by the registry's id of it (Spec HRW-3): "arbitrum" → "Arbitrum One"; the id itself for one the harness never meets."""
    wanted = str(chain).strip().lower()
    return next((name for name in C9_NETWORK_CHOICES if chain_id_for_name(name) == wanted), NETWORK_NAMES_BESIDE_THE_BOOKS.get(wanted, wanted))


class Derived(NamedTuple):
    """One test address: the bytes, what it stands for, and the label it was derived from."""

    address: str
    what: str
    label: str


def derive_address(label: str, seed: str = SEED) -> str:
    """A checksummed EVM address from the seed and a label: keccak-256, last twenty bytes, EIP-55."""
    digest = keccak256(("%s|%s" % (seed, label)).encode("utf-8"))
    return checksum_address("0x" + digest[-20:].hex())


def _pin(label: str, what: str) -> Derived:
    return Derived(derive_address(label), what, label)


# THE KEYS AND THEIR LABELS KEEP THE NAMES THEY WERE FIRST MINTED UNDER (Spec T7, on ethereum; Spec T18 moved the chain without
# moving an address): `_pin` derives the bytes from the label, so renaming a key or a label would move its address. The `_ETHEREUM`
# suffix records where a label was first minted, not where the payee pays — that is PAYEE_CHAIN, above, and an EVM address is the
# same twenty bytes on every EVM chain.
PINNED: Dict[str, Derived] = {
    "NORTHWIND_ETHEREUM": _pin("Northwind Supplies/ethereum", "the test payee Northwind Supplies"),
    "CONTOSO_ETHEREUM": _pin("Contoso Legal/ethereum", "the test payee Contoso Legal"),
    # The address S11 spells with a wrong checksum: derived here, mis-cased on purpose in `wrong_checksum`.
    "CHECKSUM_PROBE_ETHEREUM": _pin("Checksum probe/ethereum", "a test address S11 sends with its checksum broken"),
}

# The addresses S7's second payment may go to: on nobody's list, declared a one-off, expected to
# wait (Spec 69). Spec 69 pauses a NEW destination, and the estate counts a destination it has ever
# paid — in any run not rejected — as old (`setgates.ts`, isDestinationNew). So six are pinned, and
# a run pays the first one the estate's runs register has never seen; a seventh run says so and
# reuses the first.
UNLISTED_KEYS: List[str] = ["UNLISTED_ETHEREUM"] + ["UNLISTED_ETHEREUM_%d" % n for n in range(2, 7)]
for _n, _key in enumerate(UNLISTED_KEYS, 1):
    PINNED[_key] = _pin("Unlisted destination %d/ethereum" % _n, "test address %d on nobody's list, paid once to prove the wait" % _n)

# The two payees of the whitelist (Spec T7, "The estate, its people and its money"), created on PAYEE_CHAIN and resolved by
# (name, chain) before any payment (Spec T18 §2). No row copies the chain: the harness reads PAYEE_CHAIN where it creates or resolves one.
PAYEES: List[Dict[str, str]] = [
    {"key": "NORTHWIND_ETHEREUM", "name": "Northwind Supplies"},
    {"key": "CONTOSO_ETHEREUM", "name": "Contoso Legal"},
]

# The asset the payments are made in, and its decimals as `packages/shared/src/money.ts` knows them.
PAYMENT_ASSET = "USDC"
ASSET_DECIMALS = {"USDC": 6, "USDT": 6, "ETH": 18, "WETH": 18, "DAI": 18, "SOL": 9}  # SOL: nine decimals, money.ts ASSET_DECIMALS (Spec T29)

def address(key: str) -> str:
    """The pinned bytes for a table key. A key that is not pinned is a bug, and it throws."""
    if key not in PINNED:
        raise KeyError("no test address called %s" % key)
    return PINNED[key].address


def describe(key: str) -> str:
    row = PINNED[key]
    return "%s — %s (derived from the seed and the label %r)" % (row.address, row.what, row.label)


def is_pinned(addr: Optional[str]) -> bool:
    if not addr:
        return False
    low = addr.lower()
    return any(row.address.lower() == low for row in PINNED.values())


def wrong_checksum(addr: str) -> str:
    """
    The same address with its EIP-55 checksum broken: the first letter's case is flipped, so the
    string still names the same bytes but no longer spells the checksum. Refused by a door that
    checks EIP-55; accepted by one that lower-cases (the estate's, by its own account).
    """
    body = addr[2:]
    for index, ch in enumerate(body):
        if ch.isalpha():
            flipped = ch.lower() if ch.isupper() else ch.upper()
            return "0x" + body[:index] + flipped + body[index + 1:]
    raise ValueError("an address with no letters has no checksum to break: %s" % addr)


def is_checksummed(addr: str) -> bool:
    """Whether a mixed-case address spells its own EIP-55 checksum."""
    if not isinstance(addr, str) or len(addr) != 42 or not addr.startswith("0x"):
        return False
    try:
        int(addr[2:], 16)
    except ValueError:
        return False
    return checksum_address(addr) == addr


# THE VENUE PROBE'S ROW (Spec T18 §3): Uniswap v3 SwapRouter02 on Arbitrum One, chain 42161 — the KEY of the corridor's tables.py row
# whose bytes S11 reads at run time (`venue_address_for_probe`) and which are never written here. Read once, on 24 September 2026, from
# Uniswap's published deployments (UNISWAP_V3_ARBITRUM_SOURCE, the row "SwapRouter02") and found to be the corridor's row: SwapRouter02 is
# one address on Ethereum and on Arbitrum One. The estate's own closed venue table (packages/shared/src/venues.ts, copied row for row
# from the engine's) holds the same row on `arbitrum`, so a payee registered on PAYEE_CHAIN with this address is refused
# PAYEE_IS_VENUE_CONTRACT where the charter says so (C19 No); tests/test_aer360_tables.py holds the corridor's row to the published bytes.
UNISWAP_V3_ARBITRUM = "UNISWAP_V3_ARBITRUM"
UNISWAP_V3_ARBITRUM_SOURCE = "https://developers.uniswap.org/docs/protocols/v3/deployments/v3-arbitrum-deployments"


def venue_address_for_probe(key: str = UNISWAP_V3_ARBITRUM) -> Dict[str, str]:
    """
    THE ONE VENUE ADDRESS S11 SENDS ON PURPOSE, read from the corridor's own table at run time
    and never from this file — Uniswap v3 SwapRouter02 on PAYEE_CHAIN since Spec T18. Refuses if
    the corridor's row is somehow one of ours.
    """
    import tables as corridor  # the corridor harness's pinned table, beside this file

    venue = corridor.address(key)
    if is_pinned(venue):
        raise RuntimeError("the corridor's %s is one of the estate harness's own test addresses; refusing" % key)
    return {"address": venue, "what": corridor.PINNED[key].what, "source": corridor.PINNED[key].source, "key": key}


def corridor_addresses() -> List[str]:
    """Every address the corridor's table pins, lower-cased, so a test can prove none is ours."""
    import tables as corridor

    return [row.address.lower() for row in corridor.PINNED.values()]


def minor_units(amount: str, decimals: int) -> str:
    """A decimal amount to a string of minor units, by string arithmetic — no float anywhere."""
    text = amount.strip()
    if not text or text.startswith("-"):
        raise ValueError("an amount is a positive plain decimal: %r" % amount)
    whole, _, fraction = text.partition(".")
    if not whole.isdigit() or (fraction and not fraction.isdigit()):
        raise ValueError("an amount is a plain decimal: %r" % amount)
    if len(fraction) > decimals:
        raise ValueError("%r has %d decimal places but %s carries %d" % (amount, len(fraction), PAYMENT_ASSET, decimals))
    return str(int(whole + fraction.ljust(decimals, "0")))


# ---------------------------------------------------------------------------
# THE AEREDIUM TESTNET AND ITS FAUCET (Spec T13, 22 September 2026): facts, never inventions. Read from the
# cabinet's faucet record — Deployments drawer, "AEREDIUM testnet faucet, the auto-pay mechanism end to end,
# 21 September 2026", written from Bear's own account — and from the faucet page that record describes,
# https://aeredium.io/faucet.html, whose network helper names the RPC and the explorer beside the chain id.
# The RPC was read back on 22 September 2026: eth_chainId answered 0x8bd, which is 2237.
#
# The harness funds the estate's funding wallet exactly as a founder at that page would: one POST of the
# address as JSON to the faucet's request road, once per run, only where the wallet's native balance reads
# below GAS_FLOOR_SEAR — and it never invents a balance. The faucet pays exactly 0.5 SEAR per request and
# refuses, in its own sentence, past four payments to a wallet or eight to an IP in a trailing day, or 200
# SEAR across everyone. This is gas only; what the payments move (USDC) is a different question, and the
# harness never mints or moves it. No address of the faucet's or the treasury's is written here.
# ---------------------------------------------------------------------------
TESTNET_CHAIN_ID = 2237                      # testnet 2, hex 0x8bd
TESTNET_NAME = "AEREDIUM testnet2"
NATIVE_COIN = "SEAR"
NATIVE_DECIMALS = 18
TESTNET_RPC_URL = "https://testnet.rpc.aeredium.io"
TESTNET_EXPLORER_URL = "https://testnet.explorer.aeredium.io"
FAUCET_PAGE_URL = "https://aeredium.io/faucet.html"
FAUCET_REQUEST_URL = "https://aeredium.io/faucet-api/request"
FAUCET_PAYS_SEAR = "0.5"                     # exactly, per auto-paid request
FAUCET_LIMITS = "four payments per wallet and eight per IP in a day, and 200 SEAR across everyone"
GAS_FLOOR_SEAR = "0.1"                       # below it the harness asks the faucet, once per run (Spec T13 §2)


def to_wei(amount: str) -> int:
    """A plain decimal of the native coin to wei, by the same string arithmetic as minor_units."""
    return int(minor_units(amount, NATIVE_DECIMALS))


GAS_FLOOR_WEI = to_wei(GAS_FLOOR_SEAR)


def coin_amount(wei: int) -> str:
    """
    Wei as a plain decimal of the native coin, by string arithmetic — no float anywhere: 0 → "0",
    500000000000000000 → "0.5", 10**18 → "1", 1234500000000000000 → "1.2345".
    """
    if not isinstance(wei, int) or wei < 0:
        raise ValueError("a balance is a non-negative integer of wei: %r" % (wei,))
    text = str(wei).rjust(NATIVE_DECIMALS + 1, "0")
    whole, fraction = text[:-NATIVE_DECIMALS], text[-NATIVE_DECIMALS:].rstrip("0")
    return whole + ("." + fraction if fraction else "")


def payments_total(amounts: List[str], decimals: int = 6) -> str:
    """The sum of plain-decimal amounts of the payment asset, as a plain decimal, by string arithmetic."""
    total = sum(int(minor_units(a, decimals)) for a in amounts)
    text = str(total).rjust(decimals + 1, "0")
    fraction = text[-decimals:].rstrip("0").ljust(2, "0")
    return text[:-decimals] + "." + fraction


# ---------------------------------------------------------------------------
# THE ROSTER CEREMONY'S DOOR (Spec T15, 22 September 2026): the two roads and the step-up purpose, read from AER 360 Spec 99
# (aeredium/AERAccounts, commit 33e039c — apps/server/src/routes/rosterchanges.ts, services/approverseats.ts, services/changequorum.ts,
# services/audit.ts; packages/shared/src/wire.ts, enrolment.ts, refusals.ts) and never invented.
#
# Spec 95 moves a roster seat to a person's current credential at a re-invitation's redemption, at a seat grant and at the self-seat —
# not at a sign-in (enrolment.ts says so in its own words) — and where the charter asks more than one person to agree to a change of
# who the approvers are (C12C), the access platform holds the move as a ceremony, a pending `multisig_update` needing the charter's
# count of signatures. Spec 99 is the door the client's people sign it through: the list, and one signature under the signer's own
# session with a passkey step-up of purpose `roster.change`, whose challenge the estate derives from the binding
# `roster-change:<workspace id>:<pendingTxId>:<issuedAtMs>` | the signer's credential | the purpose. The count met, the estate presents
# the change to the platform again, the seat moves, and the trail says so: `roster.seat_rebound` naming the ceremony and every signer
# (SPEC.md spells the verb `roster.seat.rebound`; the estate's closed list of verbs, services/audit.ts, spells it with an underscore,
# and the harness uses the estate's word). The trail a browser reads is the accountant's audit export.
# ---------------------------------------------------------------------------
ROSTER_CHANGES_ROUTE = "/v1/roster/changes"                                # GET: every roster change the platform holds for the estate
ROSTER_CHANGE_SIGN_OPTIONS_ROUTE = "/v1/roster/changes/%s/sign/options"    # POST: the step-up's first half, the digest-bound challenge
ROSTER_CHANGE_SIGN_ROUTE = "/v1/roster/changes/%s/sign"                    # POST: one signature, as the signer
ROSTER_CHANGE_PURPOSE = "roster.change"                                    # routes/rosterchanges.ts ROSTER_CHANGE_PURPOSE, on CHANGE_CEREMONIES (C12C's family)
ROSTER_CHANGE_BINDING = "roster-change:%s:%s:%s"                           # the setDigest half of the binding: the workspace id, the ceremony's id, then issuedAtMs
ROSTER_CHANGE_OPERATION = "multisig_update"                                # services/approverseats.ts ROSTER_CHANGE_OPERATION: Spec 95's rebind, in the platform's word
ROSTER_CHANGE_STATES = ("awaiting", "approved", "applied", "expired", "closed")  # packages/shared/src/wire.ts RosterChangeState
SEAT_ON_ROSTER = "onRoster"                                              # Spec 105 (packages/shared/src/wire.ts ApproverSeatView): whether the platform's roster still names the seat's current credential — true, false, or null
SEAT_ROSTER_SAID = "rosterSaid"                                           # Spec 105: the platform's own sentence beside a null onRoster (the roster could not be read, or names the person under no credential the estate can verify)
ROSTER_SEAT_REBOUND = "roster.seat_rebound"                                # services/audit.ts: the trail's verb for a seat the platform moved
ROSTER_CHANGE_PROPOSED = "roster.change_proposed"                          # services/audit.ts: the seat's row for a move the client's governance holds
VIA_ROSTER_CHANGE = "roster_change"                                        # the road a met count re-presented the change on, as the trail writes it
AUDIT_EXPORT_ROUTE = "/v1/export/audit"                                    # routes/exports.ts: the trail, oldest first, `items` with at, action, credential_id, detail
AUDIT_EXPORT_LIMIT = 5000                                                  # routes/exports.ts MAX_LIMIT


def credential_short_form(credential_id: Any) -> str:
    """`credentialIdShortForm` (packages/shared/src/enrolment.ts): a credential id's first eight characters, for a line a person reads."""
    return str(credential_id or "")[:8]


# ---------------------------------------------------------------------------
# THE WRITE THAT WAITS FOR APPROVALS (Spec T19, 25 September 2026), as AER 360 Spec 109 built it (aeredium/AERAccounts, commit e2dcc6e:
# routes/onboarding.ts, routes/passkeysign.ts, services/onboardingcompiler.ts step 5, packages/shared/src/wire.ts and refusals.ts, read in
# its run folder rather than from memory). The creation of a wallet account's approved-destinations list is `whitelist_modify` on the NEW
# account, which the account's own charter governs at WQ's count on WA1's roster (WO2's third party seated beside them); where WQ is two
# or more the platform holds the creation as a ceremony until that many sign, and the estate answers the compile 202 — the write waits.
# The approvers sign it where they stand, each under their own passkey, through the same two-step road as the roster ceremony's, and
# the signature that meets the count finishes the write as the presser. Every road, state, verb and code here is the estate's own word.
# ---------------------------------------------------------------------------
INTERVIEW_AWAITING_APPROVALS = "awaiting_approvals"                        # wire.ts INTERVIEW_AWAITING_APPROVALS: the state beside compiled and written
ONBOARDING_CEREMONIES_ROUTE = "/v1/onboarding/ceremonies"                  # GET (viewer): every write of the estate that waits, as the caller may read and sign it
INTERVIEW_CEREMONY_SIGN_OPTIONS_ROUTE = "/v1/onboarding/interviews/%s/ceremonies/%s/sign/options"  # POST: the step-up's first half — the interview, the ceremony
INTERVIEW_CEREMONY_SIGN_ROUTE = "/v1/onboarding/interviews/%s/ceremonies/%s/sign"                  # POST: one signature, as the signer
INTERVIEW_CEREMONY_PURPOSE = "onboarding.ceremony"                         # routes/onboarding.ts: the step-up purpose the challenge is bound to
INTERVIEW_CEREMONY_BINDING = "onboarding-ceremony:%s:%s:%s:%s"             # the setDigest half of the binding: the workspace id, the interview id, the ceremony's id, then issuedAtMs
INTERVIEW_CEREMONY_STATES = ("awaiting", "approved", "applied", "expired", "closed")  # read off the platform's record exactly as a roster change's is (rosterChangeState)
APPROVED_DESTINATIONS_SUFFIX = " — approved destinations"                  # onboardingcompiler.ts approvedDestinationsListName: "<account name> — approved destinations"
WRITE_AWAITING_APPROVALS = "onboarding.write_awaiting_approvals"          # services/audit.ts: the trail's row for a wait, once per ceremony opened (pendingTxId, requiredMultisigId, replaces?)
CEREMONY_SIGNED = "onboarding.ceremony_signed"                             # services/audit.ts: one row per signature counted — credentialId the presser, subjectId the interview
INTERVIEW_WRITTEN = "onboarding.interview_written"                         # services/audit.ts: the write's row; on the sign road credentialId and detail.pressedBy are the presser's
INTERVIEW_WRITE_FAILED = "onboarding.interview_write_failed"              # services/audit.ts: a write that did not finish, with its cause
WALLET_BORN = "wallet.born"                                                # services/audit.ts: the funding wallet's birth — once per estate, never a second
WRITE_IN_PROGRESS = "WRITE_IN_PROGRESS"                                    # 409: another press holds this interview's write; nothing was signed or written
CEREMONY_NOT_LISTED = "CEREMONY_NOT_LISTED"                                # 404: not on this interview, the platform no longer lists it, or the interview is <state> — detail.cause says which
CEREMONY_CLOSED = "CEREMONY_CLOSED"                                        # 409: the ceremony no longer collects signatures (detail.platformStatus); Finish the write opens a new one
CHARTER_WRITE_UNFINISHED = "CHARTER_WRITE_UNFINISHED"                      # 409: the write did not finish, the cause in detail.cause — the estate's words for a refusal met at the write


def account_name_of_list(list_name: Any) -> str:
    """The account a list was created for, read off the list's name as the estate composes it (the suffix removed); an unnamed list is spoken as such."""
    text = str(list_name or "").strip()
    if text.endswith(APPROVED_DESTINATIONS_SUFFIX):
        return text[:-len(APPROVED_DESTINATIONS_SUFFIX)]
    return text or "an unnamed list"


# ---------------------------------------------------------------------------
# THE TREASURY, THE GAS ACCOUNT AND THE ADMIN CREDIT ROAD (Spec T14, 22 September 2026, amended 22:35; built 24 September 2026).
# Facts, never inventions, read from AER 360 Spec 104 (aeredium/AERAccounts, commit 8812c64 — routes/gas.ts, routes/workspace.ts,
# routes/sets.ts, services/execution.ts, services/accountabstraction.ts, services/fundingwallet.ts, packages/shared/src/states.ts)
# and from platform Spec 154 and 154b (aeredium/aegiskey-access-platform, commits e7dc195 and 451b998 — internal/api/router.go,
# gas_handlers.go, middleware.go, internal/gas/credit.go, ledger.go).
#
# The float is a WORKSPACE, not a file (Bear, 22 September: "we are only using threshold signatures. There is no key anywhere to be
# found"): Harness Treasury is a second sandbox workspace the harness births exactly as Harness Holdings was born — its own founder
# passkey under ~/.aer360-harness/harness-treasury/, its funding wallet a key allocated on the platform and held in the enclave. Bear
# funds that wallet's address with USDC once; the harness holds no key for it and pays from it only through the estate's own road.
# Gas is a balance in dollars on the platform's gas ledger (U3), credited for the sandbox through the platform's ADMIN credit road — with
# the admin credential Bear files in ~/.aer360-harness/admin.env, never in the repository, never printed — only where the estate's review
# refuses GAS_SHORTFALL for the workspace (Spec T26, 4 October 2026: a credit is a cure for a refusal, never a standing order). The card
# road is Bear's.
# ---------------------------------------------------------------------------
TREASURY = {
    "company": "Harness Treasury Pty Ltd",   # the workspace's name, as the birth script names it; the session's workspace must begin with the short name
    "short": "Harness Treasury",
    "client_id": "harness-treasury",         # the folder under ~/.aer360-harness/ the Treasury founder's passkey lives in
    # The address the Treasury's estate is opened under, which the estate attributes to the founder's own key (services/approverseats.ts,
    # addressesOfCaller: the account's own address, for a key the register attaches to nobody) — so the Treasury's charter names it as the
    # payment approver (C11) and the founder's compile seats her (completeSeatOnCharterWrite): the one approver the float needs.
    "email": "harness+treasury@aeredium.io",
}
ADMIN_ENV_FILE = "admin.env"                 # under ~/.aer360-harness/: the platform's admin credential, in the estate's own setting names
ADMIN_ENV_URL_KEY = "AAP_ADMIN_BASE_URL"     # AERAccounts .env.example: the access platform's base URL
ADMIN_ENV_KEY_KEY = "AAP_ADMIN_KEY"          # AERAccounts .env.example: the admin key, `aek-admin-…` (internal/api/middleware.go)
ADMIN_KEY_PREFIX = "aek-admin-"
ADMIN_CREDIT_ROUTE = "/v1/admin/accounts/%s/gas-account/credits"   # router.go: the admin credit road of the gas account (Spec 154 §1): the account's id
ADMIN_CREDIT_REASON = "sandbox run %s"                             # gas_handlers.go PostAdminGasAccountCredit: reason required; the harness names the run
GAS_CREDIT_USD_CENTS = 1000                  # U3 (Bear, 22 September 2026): "put $10 on our account every time"; accountabstraction.ts GAS_DEFAULT_TOP_UP_USD_CENTS — the size of one cure, made only on the review's GAS_SHORTFALL (Spec T26); Runner.gas_credit_for sizes a larger ceiling
GAS_ACCOUNT_ROUTE = "/v1/gas/account"        # routes/gas.ts: the balance, read live from the platform; `account.sentence` is "Gas account: US$<available>"
GAS_ACCOUNT_LABEL = "Gas account"            # accountabstraction.ts GAS_ACCOUNT_LABEL
FUNDING_BALANCES_ROUTE = "/v1/workspace/funding-account/balances"  # routes/workspace.ts: the stablecoin the funding wallet holds, per chain, in dollars
SET_EXECUTE_ROUTE = "/v1/sets/%s/execute"    # routes/sets.ts: execute an approved run (author-gated); the estate waits for the platform to report it landed
GAS_GATE = "gas_preflight"                   # setgates.ts: the fourth gate's name in the review payload, the gas account preflight (Spec 104 §4)
GAS_SHORTFALL = "GAS_SHORTFALL"              # refusals.ts; execution.ts gasAccountPreflight: U3's sentence with the set's figures
PAYMENT_UNPRICED = "PAYMENT_UNPRICED"        # 502: the platform answered and refused the quote — "This payment could not be priced: <their sentence>"
PAYMENT_PRICING_UNAVAILABLE = "PAYMENT_PRICING_UNAVAILABLE"  # 503: the platform did not answer, or answered a fault
WORKSPACE_NOT_PROVISIONED = "WORKSPACE_NOT_PROVISIONED"      # 503: routes/sets.ts requireSourceAccount — a run asked of an estate with no funding wallet
INSTRUCTION_CONFIRMED = "instruction.confirmed"   # services/audit.ts: the trail's row for a landed payment — txHash, userOpHash, gasDebitUsdCents, gasDebit
INSTRUCTION_TERMINAL_STATES = ("confirmed", "failed", "rejected")          # packages/shared/src/states.ts TERMINAL_INSTRUCTION_STATES
SET_TERMINAL_STATES = ("settled", "partially_settled", "cancelled")        # states.ts TERMINAL_SET_STATES
PLATFORM_LANDED = "landed"                   # the platform's word for an operation whose receipt the sponsor read (GET /v1/gas/operations/{hash}); the estate's is `confirmed`
SET_SETTLED = "settled"                      # states.ts resolveSetOutcome: every instruction confirmed
INSTRUCTION_BROADCASTING_STATE = "broadcasting"  # states.ts: handed to the network and not yet called landed
INSTRUCTION_CONFIRMED_STATE = "confirmed"    # states.ts: the instruction landed and its receipt was read
# The sandbox chain's names as the estate speaks them: the compiled charter's `allowedChains` word (onboardingcompiler.ts) and the
# registry's short name (packages/shared/src/chains.ts). Either names the AEREDIUM testnet whose RPC Spec T13 pinned above.
TESTNET_CHAIN_NAMES = ("aeredium-testnet", "aeredium")
ERC20_BALANCE_OF = "balanceOf(address)"
ERC20_BALANCE_OF_SELECTOR = "0x" + keccak256(ERC20_BALANCE_OF.encode("ascii"))[:4].hex()   # 0x70a08231, the ERC-20 selector
# The sentences this spec adds, word for word (SPEC.md §2 and §3, the ship note).
NO_GAS_CREDIT_ROAD_SENTENCE = ("no gas credit road: the sandbox credits gas through the platform's admin road; file the credential in "
                               "~/.aer360-harness/admin.env")
TREASURY_SHORT_SENTENCE = "Harness Treasury holds %s; the run needs %s; fund %s on %s"
FUND_TREASURY_SENTENCE = "fund Harness Treasury: %s on %s, then rerun"
# Spec T26 (4 October 2026): gas is credited only when the review says the account is short; never on a standing order. The owner's ruling on
# the estate run of 13:40 that day, which failed S7 on a credit nobody needed: "That is stupid. Why is that happening? It's certainly not my
# rule. So, undo that now." The sentences this spec adds, word for word (SPEC.md §3.1 to §3.3).
S7A_NOT_PROVABLE_PROBE = "S7a not provable this run"   # the finding's name under S7 and in the report's Findings (§3.2): never a fail, never a cause for a credit
S7A_NOT_PROVABLE_SENTENCE = "Harness Holdings' gas account holds %s, and this set needs at most %s; the gate admitted the set, which is right"
GAS_CURE_NEEDED_CLAUSE = "the review refused %s (%s), which a gas credit cures"   # §3.3: the refusal that needed the credit, said in S7's line before what stopped the cure (T14's sentence where no credential is filed)
GAS_CREDIT_HOLLOW_SENTENCE = ("the review refused %s again after the credit: the platform said %s was credited %s and its gas account held %s available, and the review says "
                              "the account holds %s — %r — so the platform did not credit what it said it did")   # §3.1: both figures, the platform's and the gate's


def public_rpc_url(chain: str) -> Optional[str]:
    """
    THE PUBLIC RPC THE HARNESS MAY READ A PAYEE'S BALANCE FROM, and nothing else: the AEREDIUM testnet's (Spec T13, from the faucet
    record) for the sandbox chain under either of the estate's names for it, else the endpoint the corridor harness's own run-file
    skeleton names for the chain (`corridor_harness.default_run_file`, read at run time and never copied here). None for a chain
    neither names: the harness never invents an endpoint, and says so.
    """
    if chain in TESTNET_CHAIN_NAMES:
        return TESTNET_RPC_URL
    from corridor_harness import default_run_file  # the corridor harness's skeleton, beside this file

    row = (default_run_file().get("chains") or {}).get(chain)
    return str(row["rpc"]) if isinstance(row, dict) and row.get("rpc") else None


def balance_of_call_data(address: str) -> str:
    """The ERC-20 `balanceOf(address)` call: the selector and the address left-padded to thirty-two bytes, as eth_call takes it."""
    body = address.lower()[2:] if address.lower().startswith("0x") else address.lower()
    if len(body) != 40 or any(c not in "0123456789abcdef" for c in body):
        raise ValueError("an EVM address is 0x and forty hexadecimal characters: %r" % address)
    return ERC20_BALANCE_OF_SELECTOR + body.rjust(64, "0")


def format_usd_cents(cents: Any) -> str:
    """`formatUsdCents` (services/accountabstraction.ts), the estate's own spelling on the gas roads: US$12.34, no grouping, a leading minus."""
    n = int(cents)
    negative = n < 0
    n = -n if negative else n
    return "%sUS$%d.%02d" % ("-" if negative else "", n // 100, n % 100)


def gas_set_shortfall_sentence(available_cents: Any, ceiling_cents: Any) -> str:
    """`gasSetShortfallSentence` (Spec 104 §4), U3's sentence for a set, word for word."""
    return "Your gas account holds %s. This set needs at most %s of gas. Nothing was sent. Buy gas below." % (
        format_usd_cents(available_cents), format_usd_cents(ceiling_cents))


def gas_debit_words(actual_cents: Any) -> str:
    """`gasDebitWords` (Spec 104 §5; Spec 154 §4): the debit's words on the trail and the export."""
    return "gas, %s, paid in advance from your gas account" % format_usd_cents(actual_cents)


def usdc_dollars(minor: Any) -> str:
    """
    USDC minor units (six decimals) as dollars, by integer arithmetic — the asset is the dollar-pegged one the payments are made in
    (Spec T11 §4): 18240000 → "US$18.24"; dust below a cent is shown whole rather than rounded away: 18240001 → "US$18.240001".
    """
    n = int(minor)
    if n < 0:
        raise ValueError("a balance is a non-negative integer of minor units: %r" % (minor,))
    whole, fraction = divmod(n, 10 ** ASSET_DECIMALS[PAYMENT_ASSET])
    if fraction % 10 ** (ASSET_DECIMALS[PAYMENT_ASSET] - 2) == 0:
        return "US$%d.%02d" % (whole, fraction // 10 ** (ASSET_DECIMALS[PAYMENT_ASSET] - 2))
    return "US$%d.%0*d" % (whole, ASSET_DECIMALS[PAYMENT_ASSET], fraction)


def usdc_minor_of_cents(cents: Any) -> int:
    """Cents to USDC minor units: the payments' figures are dollars, and USDC carries six decimals."""
    return int(cents) * 10 ** (ASSET_DECIMALS[PAYMENT_ASSET] - 2)


def parse_env_file(text: str) -> Dict[str, str]:
    """A shell-style environment file: KEY=value lines, an optional `export`, quotes stripped, comments and blanks ignored."""
    out: Dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export "):].strip()
        key, _, value = line.partition("=")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        out[key.strip()] = value
    return out


# ---------------------------------------------------------------------------
# THE OWNER'S OWN WALLET IS THE PAYEE ON A REAL CHAIN (Spec T24, 3 October 2026). The owner's two rulings of that night: "No more than
# $1." and "The money should always be paid to my MetaMask address. Always." Every address this file derives has no key behind it —
# harmless on the AEREDIUM testnet (SEAR), lost money on a real chain: since Spec T18 moved PAYEE_CHAIN to `arbitrum` the payments are
# real USDC, and the run of 28 September 2026 paid US$18.24 (HH-0001, HH-0002, HH-0003; Harness Holdings fell from US$50.00 to
# US$31.76) to addresses nobody can spend from, recorded as lost. So where PAYEE_CHAIN is not one of TESTNET_CHAIN_NAMES the harness
# reads ~/.aer360-harness/payee.env — a 0600 file beside the passkeys, filed by the owner with set_owner_payee.sh, never in the
# repository — and the address it names is Northwind Supplies', Contoso Legal's and the one-off destination's. The file missing or
# malformed stops S6 before any payee is made and S7 before any payment with NO_OWNER_PAYEE_SENTENCE, never a derived address on a
# real chain; a checksum that does not spell itself is malformed. On the testnet the derived table is used as before.
# ---------------------------------------------------------------------------
PAYEE_ENV_FILE = "payee.env"                     # under ~/.aer360-harness/, beside admin.env and the passkeys, mode 0600
OWNER_PAYEE_ADDRESS_KEY = "OWNER_PAYEE_ADDRESS"  # the owner's own wallet, spelled with its EIP-55 checksum
OWNER_PAYEE_CHAIN_KEY = "OWNER_PAYEE_CHAIN"      # the chain the file was filed for; it must equal PAYEE_CHAIN
OWNER_WALLET_WORDS = "the owner's wallet"        # the words every S7 payment line carries beside the payee's address on a real chain (Spec T24 §4)
DERIVED_WORDS = "a test address derived from the seed"  # the testnet's words in the same place
OWNER_PAYEE_PLACEHOLDER = "<%s from ~/.aer360-harness/%s>" % (OWNER_PAYEE_ADDRESS_KEY, PAYEE_ENV_FILE)  # what --dry prints: the printer never reads the file
ONE_DOLLAR_MINOR = 1000000                       # US$1.00 of USDC in minor units: the most the book's payments may total on a real chain (Spec T24 §3, §5)
# The sentences this spec adds, word for word (SPEC.md §1 and §2). The stop names ~/.aer360-harness whatever --store says, as admin.env's does.
NO_OWNER_PAYEE_SENTENCE = ("the owner's payee address is not filed at ~/.aer360-harness/payee.env (OWNER_PAYEE_ADDRESS); "
                           "on %s the harness pays only the owner's own wallet; nothing was sent")
ONE_OFF_ALREADY_PAID_SENTENCE = "the one-off destination is the owner's wallet, already paid by this estate, so Spec 69's hold is not provable this run"
ONE_OFF_NEW_SENTENCE = "the one-off destination is the owner's wallet, which this estate has never paid, so Spec 69's hold is provable this run"


def is_testnet(chain: Any) -> bool:
    """Whether a chain word names the AEREDIUM testnet under either of the estate's names for it (TESTNET_CHAIN_NAMES)."""
    return str(chain or "").strip().lower() in TESTNET_CHAIN_NAMES


def pays_a_real_chain(chain: Optional[str] = None) -> bool:
    """Spec T24: whether the payments' chain — PAYEE_CHAIN, read at call time — is a real chain, where the harness pays only the owner's wallet."""
    return not is_testnet(PAYEE_CHAIN if chain is None else chain)


def payee_words(chain: Optional[str] = None) -> str:
    """The words beside a payee's address in S7's line: the owner's wallet on a real chain, a derived test address on the testnet."""
    return OWNER_WALLET_WORDS if pays_a_real_chain(chain) else DERIVED_WORDS


def owner_payee_of(text: str, chain: Optional[str] = None) -> Tuple[Optional[str], Optional[str]]:
    """
    The owner's wallet from payee.env's text, checked as Spec T24 §1 asks: (address, None) where OWNER_PAYEE_ADDRESS is 0x and forty hexadecimal
    characters spelling its own EIP-55 checksum, is none of the harness's derived addresses, and OWNER_PAYEE_CHAIN equals the payments' chain;
    else (None, what is wrong, in words naming the key), so the stop can say what it found rather than only that it stopped.
    """
    wanted_chain = str(PAYEE_CHAIN if chain is None else chain)
    values = parse_env_file(text)
    address = values.get(OWNER_PAYEE_ADDRESS_KEY, "").strip()
    filed_chain = values.get(OWNER_PAYEE_CHAIN_KEY, "").strip()
    if not address:
        return None, "names no %s" % OWNER_PAYEE_ADDRESS_KEY
    if len(address) != 42 or not address.startswith("0x") or any(c not in "0123456789abcdefABCDEF" for c in address[2:]):
        return None, "%s is not 0x and forty hexadecimal characters" % OWNER_PAYEE_ADDRESS_KEY
    if not is_checksummed(address):
        return None, "%s does not spell its own EIP-55 checksum (copy the address from the wallet again)" % OWNER_PAYEE_ADDRESS_KEY
    if is_pinned(address):
        return None, "%s is one of the harness's own derived test addresses, which no key stands behind" % OWNER_PAYEE_ADDRESS_KEY
    if not filed_chain:
        return None, "names no %s (the payments are made on %s)" % (OWNER_PAYEE_CHAIN_KEY, wanted_chain)
    if filed_chain.lower() != wanted_chain.lower():
        return None, "%s is %r, not %s, the chain the payments are made on" % (OWNER_PAYEE_CHAIN_KEY, filed_chain, wanted_chain)
    return address, None


# ---------------------------------------------------------------------------
# HARNESS REAL WORLD — THE BROWSER LEG'S ESTATE AND ITS UNTIDY FIXTURES (Spec HRW-1, written 7 October 2026, revised 9 October 2026). The
# browser leg (aer360_real_world.py) reads this file and the answer book as the API leg does, so the two legs cannot drift apart, and walks
# them as a real client comes (§4): each fixture below is a real founder's habit or fault met in the first fortnight of Group 100, listed
# beside the ruling or spec that made it a rule. Nothing here is an address of anyone's but the harness's own people and the owner's file.
# ---------------------------------------------------------------------------
# §2, the Attacker: the only estates the browser leg presses a control on. A page whose sidebar names another stops the run, nothing pressed.
HARNESS_ESTATE_NAMES = ("Harness Holdings Pty Ltd", "Harness Treasury")


def is_harness_estate(name: Any) -> bool:
    """One of the harness's own estates by the name its page shows: Harness Holdings Pty Ltd, or the Treasury — whose workspace the birth script names
    "Harness Treasury Pty Ltd", and which the API leg admits by its short name (TREASURY["short"])."""
    text = str(name or "").strip()
    return text in HARNESS_ESTATE_NAMES or text.startswith(HARNESS_ESTATE_NAMES[1] + " ")


# §4: the charter's addresses as a client types them — capitals and surrounding spaces — for the two people whose addresses the spec writes out.
# The estate folds what it compares and what it writes to the platform's roster (foldEmail: trimmed, lower-cased), so each is the same person as
# its folded form. Every other person keeps the book's own address (aer360_answers.PEOPLE).
REAL_WORLD_TYPED_ADDRESSES = {
    "harriet": "Harriet.Founder@aeredium.io ",
    "ada": " ADA.Approver@aeredium.io",
}
REAL_WORLD_BIRTH_EMAIL = "harriet.founder@aeredium.io"   # the birth's --email: the founder's address as the charter will fold it, so her seat is hers
REAL_WORLD_NAME_NOT_ADDRESS = "ben"                       # §4: the approver whose display name is not his address — Ben Signatory, harness+ben@aeredium.io
REAL_WORLD_TRAILING_SPACE_PAYEE = 1                       # §4: the second payee's address (PAYEES[1], Contoso Legal's) typed with a trailing space
# Spec T24's one-dollar book between the founder's two presses of Submit this run (§4: "The founder presses Submit this run twice"): R7 enters
# HH-0001 and HH-0002, R7b — a second, different run the same day under the same default reference — HH-0003. The two together are the book's
# dollar and no more ("No more than $1."), every payment to the owner's wallet; a second run that repeated the first's rows would meet the
# duplicate screen naming a payment of this very run, which Spec T28's bound never acknowledges.
REAL_WORLD_FIRST_PRESS = ("P1", "P2")
REAL_WORLD_SECOND_PRESS = ("P3",)

UNTIDY_FIXTURES: List[Tuple[str, str]] = [
    ("the estate is born by the CLI road the operator uses for clients, group100_invite.sh, never by a tidy fixture",
     "Spec 113 (29 September 2026), the birth script; the AER 360 Onboarding Road 1.5, §2"),
    ("the birth gives --email, and in one run deliberately does not: invite.mjs prints its one line, and the record script records the email",
     "Spec AER360-SEAT-CASE §3.2 and §3.3 (live 7 October 2026); the Onboarding Road 1.5, §8a"),
    ("the charter's addresses carry capitals and surrounding spaces (`Harriet.Founder@aeredium.io `, ` ADA.Approver@aeredium.io`)",
     "the owner's ruling of 6 October 2026, \"It should make no difference either way\"; Specs AAP-SEAT-CASE and AER360-SEAT-CASE §3.1"),
    ("one approver's display name is not their address (Ben Signatory, harness+ben@aeredium.io)",
     "Spec AER360-SEAT-CASE §3.1: the seat is found by the folded address, and display_name keeps the charter's name as typed"),
    ("the founder presses Submit this run twice in a day, under the same reference",
     "Spec AER360-RUN-ROAD §3.1 and §3.2 (live 7 October 2026): the press submits, and the idempotency key is per attempt"),
    ("one payee address is typed with a trailing space",
     "the Client Manual, ch. 7 Step 1: \"AER 360 checks the address as you type\"; shared/payeeaddress.ts trims before it judges"),
    ("the run's reference is left at its default",
     "Spec AER360-RUN-ROAD §1: the key was `${reference || 'run'}-${today}`, and a founder's second run of the day was refused as a replay"),
    ("the estate's signing entries are never set by hand: they stand at zero until the Policy Interview's write puts the charter's ceilings on them",
     "the owner, 7 October 2026 (the fixture of 9 October); Spec AER360-115: the compile writes C2 and C3 onto aer-accounts and every (author) entry"),
    # Spec T29 and HRW-2 (§4): the Solana road's two untidy fixtures, each a slip a founder makes with a base58 address
    ("a Solana payee's address is pasted with a trailing space (the estate trims it; the register shows it trimmed)",
     "Spec T29 and HRW-2 §4; shared/payeeaddress.ts judges the trimmed string (payeeAddressRefusal: address.trim()) and stores it verbatim"),
    ("a Solana address is pasted in the EVM field of an EVM payee (refused in the estate's sentence: not an address Arbitrum One can pay)",
     "Spec T29 and HRW-2 §4; shared/payeeaddress.ts ADDRESS_SHAPES.evm: an address is 0x followed by exactly 40 hexadecimal characters"),
]


# ---------------------------------------------------------------------------
# THE SOLANA ROAD (Spec T29 and HRW-2, written 24 October 2026, amended 30 October 2026): the two legs learn a second curve. Every route,
# shape and sentence below is read from aeredium/AERAccounts main at d369926 (Spec AER360-SOL-114, PR #143, 24 October 2026), never from
# memory, and the file each came from is named beside it:
#   apps/web/src/screens/Wallets.tsx and services/fundingwallet.ts — Create a new wallet asks the network first ("Which network does the
#     wallet stand on?": the Ethereum-family networks, or Solana), then whose wallet it is; both steps of the press carry `chain: 'evm' |
#     'solana'`; a Solana wallet is an Ed25519 pool key allocated through the gateway on Group 100 with `key_type ed25519`, its base58 address
#     recorded VERBATIM (the case is the key), its register row standing on `solana` alone with `addressForm: 'solana'` and `curve: 'ed25519'`
#     on the key's row; no recovery line is shown for it (the owner's ruling of 23 October 2026). The birth is not gated by the Solana road:
#     the allocation goes through the gateway, and nothing of SOLANA_RPC_URLS is read at a birth.
#   routes/payees.ts and packages/shared/src/payeeaddress.ts — a Solana address is judged at entry: the base58 shape (32 to 44 characters of
#     Bitcoin's alphabet), then exactly 32 bytes, then the Ed25519 curve, each fault in its own sentence under ADDRESS_MALFORMED (422), with
#     the fault named in the detail; the platform judges again at the whitelist write; beside a Solana address the register says
#     `solanaUsdcAccount` true, false ("has not received USDC yet", PayeeRegistry.tsx) or null (the road closed: the room says nothing).
#   packages/solana/src/address.ts — the judgment's three faults, `shape`, `length`, `off_curve`, and the curve's own arithmetic over
#     p = 2^255 − 19, which the harness carries below in pure Python, as the passkey's CBOR is carried, so the fault stations can build a
#     32-byte string no key produces without any library.
#   services/payoutsets.ts, services/execution.ts, services/solana/payroad.ts — the curve belt (assertCurveForChain) refuses a Solana payment
#     from an EVM wallet and an EVM payment from a Solana wallet, WALLET_CURVE_MISMATCH (422), at the review and again at execution; a payee
#     with no USDC account is refused SOLANA_TOKEN_ACCOUNT_ABSENT before anything is signed; the fee is the wallet's own lamports, topped up
#     by the platform's sponsor where they fall short of the reserve of 0.01 SOL (packages/solana/src/fees.ts FEE_RESERVE_LAMPORTS), the
#     top-up on the trail (operationId, reserveLamports, debit, sentReported); the message is signed through BIS 100 and broadcast by the
#     estate; the trail's `instruction.signing` row carries `road: 'solana'`, and the row lands with its signature as its hash and the slot on
#     `instruction.confirmed`.
#   services/solana/road.ts — a closed road is SOLANA_ROAD_CLOSED naming SOLANA_RPC_URLS; a stop between the two endpoints is
#     SOLANA_SOURCES_DISAGREE, and since Spec AER360-SENT-1 it ends by itself; since that spec too one endpoint that did not answer is
#     SOLANA_SOURCE_SILENT and an account paid at every look SOLANA_ACCOUNT_MOVING, each refusing that one read and stopping nothing; the
#     top-up's two ends are SOLANA_TOPUP_FAILED and SOLANA_TOPUP_EXPIRED; the review's Solana leg
#     (execution.ts solanaChainPreflight) refuses every Solana row with the closed road's own refusal, so a closed road refuses at the review.
#   packages/shared/src/refusals.ts and explain.ts — the sentences, and the founder's sentence beside each; apps/server/src/http.ts — the statuses.
#   routes/workspace.ts — GET /v1/workspace/sandbox-allowance (Spec AER360-117): the sandbox's allowance, what its payments have taken, what is
#     left, and the line the pages say; routes/aer360.ts — the register (GET /v1/aer360/wallets), the plan's signing group (GET /v1/aer360/plan),
#     the refresh that reads every wallet's holdings live (POST /v1/aer360/refresh: SOL always, USDC summed across every token account of the
#     configured mint, through the two-source reader — services/holdings.ts) and the overview that lists them per asset (GET /v1/aer360/overview).
# ---------------------------------------------------------------------------
SOLANA_CHAIN = "solana"                      # packages/shared/src/chains.ts: id `solana`, display name Solana, family solana, native asset SOL, payouts true
SOLANA_DISPLAY_NAME = "Solana"
SOL = "SOL"                                  # the native coin; nine decimals (money.ts ASSET_DECIMALS)
SOL_DECIMALS = 9
LAMPORTS_PER_SOL = 10 ** SOL_DECIMALS
FEE_RESERVE_LAMPORTS = 10_000_000            # packages/solana/src/fees.ts FEE_RESERVE_LAMPORTS: 0.01 SOL a wallet keeps back so its next payment can pay its own fee
SOLANA_CURVE = "ed25519"                     # wallet_keys.curve for a Solana birth (fundingwallet.ts); every EVM key is secp256k1
EVM_CURVE = "secp256k1"
SOLANA_RPC_SETTING = "SOLANA_RPC_URLS"       # config.ts: two endpoints open the road; fewer close it by name
SOLANA_MINT_SETTING = "SOLANA_USDC_MINT"
SOLANA_EXPLORER_TX_URL = "https://solscan.io/tx/"  # chains.ts explorerTxUrl for solana
PRODUCTION_SIGNING_GROUP = "group-100"       # the one signing group a client account stands on (Spec 113; the Group 100 brief of 27 September 2026)
# The roads (routes/workspace.ts, routes/aer360.ts).
WALLET_PRESS_OPTIONS_ROUTE = "/v1/workspace/wallets/options"   # step one of the press: whose, chain → options, issuedAtMs, walletId
WALLET_PRESS_ROUTE = "/v1/workspace/wallets"                   # step two: the same answers, the assertion, issuedAtMs, walletId → born, wallet, signingGroup
WALLETS_REGISTER_ROUTE = "/v1/aer360/wallets"                  # the register: wallets [{walletId, walletNumber, name, address, chains, keyed, level, …}]
PLAN_ROUTE = "/v1/aer360/plan"                                 # the plan, and signingGroup {accountId, assigned, standing, sentence}, read live from the platform
# The road that answered an allowance in all, gone from the estate since its Spec AER360-PLAIN-2 (item 2). Neither leg asks it, and the tests hold that: it is no road here.
ALLOWANCE_ROAD_GONE = "/v1/workspace/sandbox-allowance"
REFRESH_ROUTE = "/v1/aer360/refresh"                           # POST (author): every wallet's holdings read live; {holdings: {taken, skipped: [{holder, wallet, asset, reason}], source}, …}
OVERVIEW_ROUTE = "/v1/aer360/overview"                         # {holders: [{name, wallets: [{id, walletNumber, name, holdingBaseMinor, absence, holdings: [{asset, chain, amountMinor, …}]}]}]}
READINESS_ROUTE = "/v1/workspace/readiness"                    # {transactable, reason, workspace}
ADMIN_POLICIES_ROUTE = "/v1/admin/accounts/%s/policies"        # the platform's read road of an account's entries (aapclient.ts listPolicyEntriesAsAdmin), as the browser leg's R3 reads it
# The refusals (refusals.ts REFUSAL_CODES and REFUSAL_MESSAGES; http.ts REFUSAL_STATUS), word for word.
SOLANA_ROAD_CLOSED = "SOLANA_ROAD_CLOSED"
SOLANA_TOKEN_ACCOUNT_ABSENT = "SOLANA_TOKEN_ACCOUNT_ABSENT"
WALLET_CURVE_MISMATCH = "WALLET_CURVE_MISMATCH"
SOLANA_SOURCES_DISAGREE = "SOLANA_SOURCES_DISAGREE"
SOLANA_SOURCE_SILENT = "SOLANA_SOURCE_SILENT"      # Spec HRW-12: these two since AER 360's Spec AER360-SENT-1
SOLANA_ACCOUNT_MOVING = "SOLANA_ACCOUNT_MOVING"
SOLANA_TOPUP_FAILED = "SOLANA_TOPUP_FAILED"
SOLANA_TOPUP_EXPIRED = "SOLANA_TOPUP_EXPIRED"
SOLANA_REFUSAL_STATUSES = {SOLANA_ROAD_CLOSED: 503, SOLANA_SOURCES_DISAGREE: 503, SOLANA_SOURCE_SILENT: 503, SOLANA_ACCOUNT_MOVING: 503, SOLANA_TOKEN_ACCOUNT_ABSENT: 422, SOLANA_TOPUP_FAILED: 422,
                           SOLANA_TOPUP_EXPIRED: 422, WALLET_CURVE_MISMATCH: 422}
SOLANA_REFUSAL_SENTENCES = {
    SOLANA_ROAD_CLOSED: "The Solana road is closed on this deployment: it names fewer than two Solana endpoints (SOLANA_RPC_URLS). Nothing was read and nothing was sent.",
    SOLANA_TOKEN_ACCOUNT_ABSENT: "This payee has not received USDC yet, so there is no USDC account on Solana to pay into. Nothing was sent. The payee must receive USDC once before it can be paid here.",
    WALLET_CURVE_MISMATCH: "This wallet’s key is not of the curve this payment’s network runs on — a wallet pays only on the network its key’s curve belongs to. Nothing was sent.",
    SOLANA_SOURCES_DISAGREE: "The estate’s two Solana endpoints did not answer alike, so the Solana road is stopped. Nothing was read and nothing was sent.",
    SOLANA_SOURCE_SILENT: "One of the two sources Solana is read from did not answer. Nothing was read and nothing was sent.",
    SOLANA_ACCOUNT_MOVING: "Money was moving on this account on Solana while it was read, so its two sources never said the same of it. Nothing was read and nothing was sent.",
    SOLANA_TOPUP_FAILED: "The Solana network did not carry the sponsor’s fee top-up. Nothing left the wallet. A new run asks for a new top-up.",
    SOLANA_TOPUP_EXPIRED: "The sponsor’s fee top-up passed its last valid block height without landing on the Solana network, so this payment is over. Nothing left the wallet. A new run asks for a new top-up.",
}
# The founder's sentence beside each (explain.ts FOUNDER_SENTENCES, the Solana road's block; SEND_US is explain.ts's own closing line). They said "the
# words above" until Spec AER360-LIST-1, which puts these first and the refusal's own words behind them.
SEND_US = "Send us the exact words and we will tell you what to do."
SOLANA_FOUNDER_SENTENCES = {
    WALLET_CURVE_MISMATCH: "This wallet’s key is not of the curve this payment’s network runs on — a wallet pays only on the network its key’s curve belongs to, and nothing was sent. Make the payment again from a wallet of that network.",
    SOLANA_TOKEN_ACCOUNT_ABSENT: "This payee has not received USDC yet, so there is no USDC account on Solana to pay into. Nothing was sent. The payee must receive USDC once before it can be paid here.",
    SOLANA_SOURCES_DISAGREE: "The estate’s two Solana endpoints did not answer alike, so the Solana road is stopped. Nothing was read and nothing was sent, and the operations desk has been told. It opens again by itself as soon as the two say the same.",
    SOLANA_SOURCE_SILENT: "One of the two sources Solana is read from did not answer, so nothing was read and nothing was sent. It is asked again at the next try.",
    SOLANA_ACCOUNT_MOVING: "Money was moving on this wallet’s account on Solana while it was read, so what it holds could not be told and nothing was sent. It is read again at the next try.",
    SOLANA_ROAD_CLOSED: "The Solana road is closed on this deployment, so nothing was read and nothing was sent. " + SEND_US,
    SOLANA_TOPUP_FAILED: "The network fee that was being put on this wallet was not carried by the Solana network, so nothing of the payment left. Make the payment again in a new run, which asks for the fee again.",
    SOLANA_TOPUP_EXPIRED: "The network fee that was being put on this wallet did not arrive in the time it had, so nothing of the payment left. Make the payment again in a new run, which asks for the fee again.",
}
# The curve belt's cause (payoutsets.ts assertCurveForChain), carried in the refusal's detail beside chain, curve and required.
CURVE_MISMATCH_CAUSE_SOLANA = "a Solana payment leaves only from a wallet whose key’s curve is recorded as ed25519"
CURVE_MISMATCH_CAUSE_EVM = "an EVM payment leaves only from a wallet whose key’s curve is secp256k1"
# The press refused a network that is neither (fundingwallet.ts judgePressAnswers): REQUEST_MALFORMED, 400.
WALLET_NETWORK_REFUSED_SENTENCE = "A wallet is born on the EVM networks or on Solana; answer the network question one way or the other."
# The payee door's words for a Solana address (payeeaddress.ts ADDRESS_SHAPES.solana, addressMalformedRefusal, solanaKeyRefusal): one code,
# ADDRESS_MALFORMED, three sentences — the fault travels in the detail (`fault`: shape, length, off_curve).
ADDRESS_MALFORMED = "ADDRESS_MALFORMED"
SOLANA_SHAPE_EXPECTED = "an address is 32 to 44 base58 characters, and base58 leaves out the digit zero, capital O, capital I and lower-case L"
EVM_SHAPE_EXPECTED = "an address is 0x followed by exactly 40 hexadecimal characters"
SOLANA_LENGTH_WORDS = "A Solana address is exactly 32 bytes in base58, and this string decodes to a different length."
SOLANA_OFF_CURVE_WORDS = "A Solana address is a key on Solana’s own curve, and this string — well-formed base58 though it is — is not one: no secret key produces it."
SOLANA_FAULTS = ("shape", "length", "off_curve")  # packages/solana/src/address.ts SolanaAddressFault, judged in this order
HAS_NOT_RECEIVED_USDC = "has not received USDC yet"  # PayeeRegistry.tsx, beside a Solana address whose solanaUsdcAccount reads false
# The trail's verbs on a Solana payment (services/audit.ts; execution.ts driveSolanaPayment), beside INSTRUCTION_CONFIRMED above.
INSTRUCTION_BUILDING = "instruction.building"
INSTRUCTION_SIGNING = "instruction.signing"
INSTRUCTION_BROADCASTING = "instruction.broadcasting"
INSTRUCTION_FAILED = "instruction.failed"
INSTRUCTION_REJECTED = "instruction.rejected"
SOLANA_ROAD_WORD = "solana"                  # `road` on every trail row of a Solana payment; `gas_roads` on an EVM one
SIGNATURE_BYTES = 64                         # packages/solana/src/sign.ts SIGNATURE_BYTES: an Ed25519 signature, and so the hash a Solana row lands with
# The cluster's refusal that names no rule (Spec T29 §0a.5): the exact words BIS 100's party 0 answers, filed under the Group 100 findings.
PARTY_0_DENIED = "policy evaluation on party 0 rejected the request: denied"
GROUP_100_FINDING_WORDS = "Group 100"        # the probe's opening words for a finding that is the cluster's, not the estate's
# THE BASE58 ALPHABET AND THE CURVE'S CONSTANTS (packages/solana/src/address.ts, byte for byte): no 0, no O, no I, no l; p = 2^255 − 19; the
# curve's d (−121665/121666 in the field, the published constant of RFC 8032); √−1 in the field (2^((p−1)/4) mod p).
BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_BASE58_INDEX = {ch: index for index, ch in enumerate(BASE58_ALPHABET)}
SOLANA_SHAPE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")  # address.ts judgeSolanaAddress's first fact; payeeaddress.ts ADDRESS_SHAPES.solana.fits
_P = (1 << 255) - 19
_EDWARDS_D = 37095705934669439343138083508754565189542113879843219016388785533085940283555
_SQRT_M1 = 19681161376707505956807079304988542015446066515923890162744021073123829784752


def base58_decode(text: Any) -> Optional[bytes]:
    """address.ts base58Decode: the text as one big-endian number, each leading '1' a leading zero byte; None where a character is not base58."""
    if not isinstance(text, str):
        return None
    if text == "":
        return b""
    value = 0
    for ch in text:
        digit = _BASE58_INDEX.get(ch)
        if digit is None:
            return None
        value = value * 58 + digit
    body = value.to_bytes((value.bit_length() + 7) // 8, "big") if value else b""
    leading = len(text) - len(text.lstrip("1"))
    return b"\x00" * leading + body


def base58_encode(raw: bytes) -> str:
    """address.ts base58Encode: each leading zero byte a '1', then the number in the alphabet."""
    leading = len(raw) - len(raw.lstrip(b"\x00"))
    value = int.from_bytes(raw, "big") if raw else 0
    out = ""
    while value > 0:
        value, digit = divmod(value, 58)
        out = BASE58_ALPHABET[digit] + out
    return "1" * leading + out


def is_on_curve(raw: bytes) -> bool:
    """
    address.ts isOnCurve, the curve's own arithmetic: the low 255 bits of the thirty-two bytes (little-endian) are y, which must be below p; the top
    bit is the sign of x and plays no part; x² = (y² − 1) / (d·y² + 1) must be a square in the field — found by the (p+3)/8 exponent, with the √−1
    correction the standard prescribes. A string of thirty-two bytes that is not a point is nobody's key.
    """
    if len(raw) != 32:
        return False
    y = int.from_bytes(raw, "little") & ((1 << 255) - 1)
    if y >= _P:
        return False
    y2 = (y * y) % _P
    u = (y2 - 1) % _P
    v = (_EDWARDS_D * y2 + 1) % _P
    x2 = (u * pow(v, _P - 2, _P)) % _P
    x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P != 0:
        x = (x * _SQRT_M1) % _P
        if (x * x - x2) % _P != 0:
            return False
    return True


def judge_solana_address(text: Any) -> Tuple[Optional[str], Optional[bytes]]:
    """
    address.ts judgeSolanaAddress, in its order: the shape, then exactly thirty-two bytes, then the curve. Answers (None, the bytes) for an address,
    else (the fault, the bytes where the shape fit): 'shape', 'length' or 'off_curve'.
    """
    if not isinstance(text, str) or not SOLANA_SHAPE.match(text):
        return "shape", None
    raw = base58_decode(text)
    if raw is None:
        return "shape", None
    if len(raw) != 32:
        return "length", raw
    if not is_on_curve(raw):
        return "off_curve", raw
    return None, raw


def is_solana_address(text: Any) -> bool:
    """True where the string is a Solana address in full: shape, bytes and curve (address.ts isSolanaAddress)."""
    return judge_solana_address(text)[0] is None


def solana_address_malformed_sentence(fault: str, named: str = SOLANA_DISPLAY_NAME) -> str:
    """payeeaddress.ts addressMalformedRefusal (shape) and solanaKeyRefusal (length, off_curve): the one code's three sentences, word for word."""
    base = "That is not an address %s can pay, so nothing was saved." % named
    if fault == "shape":
        return "%s On %s, %s." % (base, named, SOLANA_SHAPE_EXPECTED)
    if fault == "length":
        return "%s %s" % (base, SOLANA_LENGTH_WORDS)
    if fault == "off_curve":
        return "%s %s" % (base, SOLANA_OFF_CURVE_WORDS)
    raise ValueError("a Solana address has three faults, shape, length and off_curve, not %r" % fault)


def evm_address_malformed_sentence(named: str) -> str:
    """payeeaddress.ts addressMalformedRefusal for an EVM chain: what the door says to a Solana address pasted in an EVM payee's field (HRW-2 §4)."""
    return "That is not an address %s can pay, so nothing was saved. On %s, %s." % (named, named, EVM_SHAPE_EXPECTED)


def off_curve_variant(address: str) -> str:
    """
    Spec T29 §3.2's third slip: the real address decoded, a byte flipped until the harness's own on-curve check fails, re-encoded — a base58 string
    of thirty-two bytes that is well formed and is nobody's key. The low bytes are tried first (they are y's low bits); about half of all
    thirty-two-byte strings are off the curve, so the first flip or the second finds one.
    """
    fault, raw = judge_solana_address(address)
    if fault is not None or raw is None:
        raise ValueError("%r is not a Solana address (%s), so no off-curve variant of it can be built" % (address, fault))
    for index in range(0, 32):
        for flip in range(1, 256):
            candidate = bytearray(raw)
            candidate[index] ^= flip
            if not is_on_curve(bytes(candidate)):
                return base58_encode(bytes(candidate))
    raise ValueError("no byte of %s can be flipped off the curve" % address)


def short_variant(address: str) -> str:
    """Spec T29 §3.2's second slip: a base58 string of thirty-one bytes — the real address's first thirty-one bytes, re-encoded."""
    fault, raw = judge_solana_address(address)
    if fault is not None or raw is None:
        raise ValueError("%r is not a Solana address (%s), so no thirty-one-byte variant of it can be built" % (address, fault))
    return base58_encode(raw[:31])


def lamports_of(amount: str) -> int:
    """A plain decimal of SOL to lamports, by the same string arithmetic as minor_units (nine decimals)."""
    return int(minor_units(amount, SOL_DECIMALS))


def sol_words(lamports: Any) -> str:
    """Lamports as a plain decimal of SOL with the coin's name, by string arithmetic: 10000000 → "0.01 SOL", 2500000 → "0.0025 SOL", 0 → "0 SOL"."""
    n = int(lamports)
    if n < 0:
        raise ValueError("a balance is a non-negative integer of lamports: %r" % (lamports,))
    text = str(n).rjust(SOL_DECIMALS + 1, "0")
    whole, fraction = text[:-SOL_DECIMALS], text[-SOL_DECIMALS:].rstrip("0")
    return "%s%s SOL" % (whole, ("." + fraction) if fraction else "")


def curve_for_chain(chain: Any) -> str:
    """payoutsets.ts assertCurveForChain: `ed25519` for a payment on solana, `secp256k1` for every other chain."""
    return SOLANA_CURVE if str(chain or "").lower() == SOLANA_CHAIN else EVM_CURVE


def chain_family(chain: Any) -> str:
    """packages/shared/src/chains.ts: the family a chain's addresses belong to — solana for `solana`, evm for every other chain the registry pays."""
    return "solana" if str(chain or "").lower() == SOLANA_CHAIN else "evm"


def usdc_signal_words(signal: Any) -> str:
    """The register's `solanaUsdcAccount` beside a Solana address, in the words the room shows (PayeeRegistry.tsx): false is the room's sentence, null is silence."""
    if signal is True:
        return "a USDC account stands (solanaUsdcAccount true)"
    if signal is False:
        return "%s (solanaUsdcAccount false)" % HAS_NOT_RECEIVED_USDC
    return "the room says nothing (solanaUsdcAccount null: the road is closed, or the signal was never read)"


# The sentences the Solana stations say (Spec T29 §0a, §3), word for word, so a test holds each.
SOLANA_PAYEE_KEY = "SOLANA_PAYEE"            # the payee.env key §3.2 drafted and §0a.2 retired: present, it is ignored and the report says so
SOLANA_WALLETS_FILE = "solana-wallets.json"  # under ~/.aer360-harness/<estate>/: the two Solana wallets S5s pressed for (no key in it), reused by later runs
SOLANA_PAYEE_IGNORED_SENTENCE = ("%s in ~/.aer360-harness/%s is ignored: the Solana payment's destination is the harness's own second Solana wallet, born on the "
                                 "threshold cluster at S5s, never an address outside the estate (the owner's ruling of 29 October 2026, Spec T29 §0a.2)" % (
                                     SOLANA_PAYEE_KEY, PAYEE_ENV_FILE))
SOLANA_AMOUNT_NOT_WRITTEN_SENTENCE = ("the book names no SOL amount for the Solana payment (aer360_answers.SOLANA_PAYMENT_SOL is None): the figure is the owner's, "
                                      "written in the book by him, and the brief writes none (Spec T29 §0a.3); nothing was sent")
SOLANA_FUNDS_LINE = "the Solana wallet's address: %s — the owner sends the SOL once, at his amount, from his own wallet; the payment needs %s plus the %s fee reserve (Spec T29 §0a.3)"
WAITING_FOR_SOL_SENTENCE = ("waiting for the owner's SOL: the Solana wallet %s holds %s and the payment needs %s plus the %s fee reserve (%s in all), read from the estate's "
                            "holdings road; the owner sends it once, at his amount, from his own wallet; the wait of %d s under --funds-wait ran out and nothing was sent")
NO_ROOM_UNDER_THE_DOLLAR_SENTENCE = ("no room under the one-dollar total (Spec T24): the book's payments on %s come to %s and the Solana payment is worth %s at the estate's "
                                     "own valuation, %s in all; the harness refuses to exceed one dollar in a run, and nothing was sent")
ABOVE_THE_ESTATE_LIMIT_SENTENCE = ("the Solana payment is worth %s at the estate's own valuation, above the estate's limit of %s for one transaction, which its own row carries "
                                   "while it is in limited mode; the estate would refuse it at its review, so nothing was sent (Spec T35; the allowance in all that Spec T29 "
                                   "§0a.6 read here is gone from the estate, Spec AER360-PLAIN-2 item 2)")
SOLANA_SKIPPED_SENTENCE = "the Solana stations after S5s are skipped by name: %s"
SOLANA_NOT_ALLOWED_SENTENCE = ("the account's allowed chains lack solana: the platform's entries in force name %s, so the cluster's party 0 would refuse every Solana "
                               "payment with no rule named; the owner adds solana by the admin road before the Solana stations walk (Spec T29 §0a.4); nothing was pressed")
WRONG_SIGNING_GROUP_SENTENCE = ("the workspace %s (account %s) stands on %s, not %s: the harness refuses to run at all on a workspace off the production signing group "
                                "(Spec T29 §0a.4; the journal of 29 October 2026 shows a Harness Holdings row standing on group-3); nothing was pressed")
CLOSED_ROAD_TRUTH_TOLD = "the road is closed, and the estate said so by name: %s — truth told, zero moved"


# ---------------------------------------------------------------------------
# BITCOIN, HELD AND SENT (Spec T32, 14 November 2026, taught the harness that an estate holds bitcoin; Spec HRW-3, 26 December 2026, teaches it the
# estate that stands today). Spec T32 was written from Spec AER360-BTC-1 as its brief carried it, before the estate could send bitcoin: every payment
# door refused it. Spec AER360-BTC-2 (17 November 2026) reversed that, and from 13 December the eight Bitcoin stations were left skipped by name. EVERY
# CODE, ROAD, FIELD AND SENTENCE BELOW IS READ NOW FROM THE ESTATE'S OWN CODE, aeredium/AERAccounts main 9d347790 (version 0.203), and its file is named
# beside it; the sentences were taken by running that code, letter for letter, and each was met on a stand of it, by a company that holds bitcoin and by
# one that holds none. WHAT IS SO SINCE SPEC AER360-BTC-2:
#   the charter      C9B, compulsory, Yes or No; behind a Yes, C9C, the client's own fee scale. Yes compiles heldNetworks ['bitcoin'] and
#                    recordedHeldNetworks ['bitcoin'] WHATEVER THE REALM, and bitcoinPayment with the scale beside them; No writes none of the three.
#   the holding      on the Bitcoin network itself for every estate, in limited mode or in production mode: the test network is offered to nobody.
#   the doors        a payee, a run's review and its creation admit a Bitcoin row for a company whose charter says it holds bitcoin and refuse any other
#                    BITCOIN_NOT_HELD, naming C9B; an imported file refuses the row BITCOIN_HELD_NOT_PAID for everybody.
#   the payment      only to a payee on the whitelist (no one-off payment in bitcoin); the fee held to the client's own scale; called paid at six blocks.
# ---------------------------------------------------------------------------
BITCOIN_SPEC = "Spec AER360-BTC-2 as aeredium/AERAccounts main 9d347790 carries it out"
BITCOIN_CHAIN = "bitcoin"                    # shared/chains.ts: the row every estate that holds bitcoin holds on
BITCOIN_TESTNET_CHAIN = "bitcoin-testnet"    # shared/chains.ts: in the registry, and offered to nobody since Spec AER360-BTC-2
BITCOIN_CHAINS = (BITCOIN_CHAIN, BITCOIN_TESTNET_CHAIN)
BTC = "BTC"
BTC_DECIMALS = 8                             # shared/money.ts
ASSET_DECIMALS[BTC] = BTC_DECIMALS
BITCOIN_ADDRESS_PREFIXES = {BITCOIN_CHAIN: "bc1q", BITCOIN_TESTNET_CHAIN: "tb1q"}
BECH32_ALPHABET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"  # BIP-173: the thirty-two characters an address is spelled in after its separator
# witness version 0 over the HASH160 (twenty bytes) of the key's point — the prefix's two letters, the separator 1, the version's q, the thirty-two
# characters that carry twenty bytes five bits at a time, and the checksum's six
BITCOIN_P2WPKH_LENGTH = 42
BITCOIN_SPEC_EXAMPLE_ADDRESS = "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4"  # BIP-173's own published example: offered only where the door is to refuse it
BITCOIN_TESTNET_EXAMPLE_ADDRESS = "tb1qw508d6qejxtdg4y5r3zarvary0c5xw7kxpjzsx"  # BIP-173's own published example of the test network
HELD_NETWORKS_FIELD = "heldNetworks"                    # server/services/onboardingcompiler.ts, CompiledCharter
RECORDED_HELD_NETWORKS_FIELD = "recordedHeldNetworks"   # the same
BITCOIN_PAYMENT_FIELD = "bitcoinPayment"                # the same: the chain, and the client's fee scale
BITCOIN_LIST_ROUTE = "/v1/aer360/bitcoin"               # server/routes/aer360.ts: whether the estate holds bitcoin, and each wallet in the reader's sight
BITCOIN_WALLET_ROUTE = "/v1/aer360/bitcoin/wallets/%s"  # server/routes/aer360.ts: one wallet's reading — the founder's "Read this wallet's bitcoin"
OFFERED_NETWORKS_ROUTE = "/v1/workspace/networks"       # server/routes/workspace.ts: the networks the payee and payment pages offer, {chains: [{id, assets, …}], absence}
BITCOIN_IMPORT_ROUTE = "/v1/imports/csv"                # server/routes/sets.ts: an imported file, {filename, content}
BITCOIN_NOT_HELD = "BITCOIN_NOT_HELD"                                # 422, a judgment: the charter does not say that the company holds bitcoin
BITCOIN_TEST_NETWORK_NOT_OFFERED = "BITCOIN_TEST_NETWORK_NOT_OFFERED"  # 422, a judgment: the test network's row, refused of everybody
BITCOIN_HELD_NOT_PAID = "BITCOIN_HELD_NOT_PAID"         # 422, a judgment: a door that takes no bitcoin, of anybody's
BITCOIN_PAYMENT_NOT_BUILT = "BITCOIN_PAYMENT_NOT_BUILT"  # 422, a judgment with its reason in detail.reason: nothing was built, signed or sent
BITCOIN_FEE_RATE_UNSETTLED = "BITCOIN_FEE_RATE_UNSETTLED"  # 503: the sources state no one fee rate
BITCOIN_ROAD_CLOSED = "BITCOIN_ROAD_CLOSED"             # 503, a deployment fault, naming BITCOIN_SOURCES
BITCOIN_SOURCES_DISAGREE = "BITCOIN_SOURCES_DISAGREE"   # 503, a stop
BITCOIN_READS_LIMITED = "BITCOIN_READS_LIMITED"         # 429, saying the figure and how long to wait
BITCOIN_REFUSAL_STATUSES = {BITCOIN_NOT_HELD: 422, BITCOIN_TEST_NETWORK_NOT_OFFERED: 422, BITCOIN_HELD_NOT_PAID: 422, BITCOIN_PAYMENT_NOT_BUILT: 422,
                            BITCOIN_FEE_RATE_UNSETTLED: 503, BITCOIN_ROAD_CLOSED: 503, BITCOIN_SOURCES_DISAGREE: 503, BITCOIN_READS_LIMITED: 429}
BITCOIN_SOURCES_SETTING = "BITCOIN_SOURCES"             # the setting a closed road's refusal names
# shared/bitcoinpay.ts bitcoinNotHeldRefusal: said by the payee door, a run's review and its creation, each ending with what it did not do
BITCOIN_NOT_HELD_JUDGMENT = ("This estate’s charter does not say that the company holds bitcoin, so it neither holds nor pays bitcoin here. A company holds bitcoin "
                             "by answering Yes to question C9B of the Policy Interview, through a charter change.")
BITCOIN_DOOR_SAYS = {"payee": "Nothing was saved.", "review": "The run was not checked.", "creation": "No run was created.", "import": "The row was not imported."}
# shared/bitcoinpay.ts bitcoinTestNetworkNotOfferedRefusal
BITCOIN_TEST_NETWORK_JUDGMENT = ("The Bitcoin test network is not offered on this estate: bitcoin is held and paid on the Bitcoin network alone, and test coin is not "
                                 "bitcoin.")
# shared/bitcoinheld.ts BITCOIN_HELD_NOT_PAID_JUDGMENT: the import's row, "Row 1: " before it and what was not done after it
BITCOIN_HELD_NOT_PAID_JUDGMENT = ("Bitcoin is held on this estate as a store of value and is not taken at this door: it is sent from a payment run, to a Bitcoin payee "
                                  "on the whitelist.")
# shared/bitcoinheld.ts BITCOIN_NOT_HELD_SENTENCE: the wallet's reading asked of an estate that holds none
BITCOIN_NOT_HELD_READING_SENTENCE = ("This estate’s charter does not say that the company holds bitcoin, so no Bitcoin address is shown and nothing is read. A company "
                                     "holds bitcoin by answering Yes to question C9B of the Policy Interview, through a charter change.")
# shared/bitcoinheld.ts BITCOIN_HELD_PURPOSE_SENTENCE; shared/bitcoinpay.ts bitcoinPayingOutSentence, of a gate that has closed the road to nobody
BITCOIN_PURPOSE_SENTENCE = ("Your company holds bitcoin here as a store of value, and may send it from here. Bitcoin is not a method of frequent payment, because a "
                            "Bitcoin payment takes about an hour to be final.")
BITCOIN_MOVING_SENTENCE = ("Bitcoin received here can be sent from here to a Bitcoin payee on your whitelist, in a payment run, within your charter’s limits and the fee "
                           "scale you set; a Bitcoin payment is called paid once it is 6 blocks deep, which takes about an hour.")
BITCOIN_NOT_YET_PAID_OUT_LEAD = "Bitcoin received here cannot yet be paid out, because the signing gate"  # the two forms of a road the gate itself has closed
# shared/bitcoinheld.ts ABSENCE_SAYS.other_curve: the row of a wallet with a Solana key
BITCOIN_SOLANA_KEY_SENTENCE = ("This wallet shows no Bitcoin address: its key is a Solana key, which is of another curve than Bitcoin’s, so a wallet with a Solana key "
                               "cannot hold bitcoin. The bitcoin this estate holds is bitcoin itself, on the Bitcoin network, at an address derived from the key of a "
                               "wallet of the Ethereum-family networks; it is not a token on those networks.")
# shared/bitcoinpay.ts bitcoinPaymentNotBuiltRefusal: the two reasons the stations bring about, as the review says them of its first payment
BITCOIN_NO_ONE_OFF_REASON = "payee_not_whitelisted"
BITCOIN_NO_PAYEE_REASON = "no_whitelisted_payee"
BITCOIN_COIN_INSUFFICIENT_REASON = "coin_insufficient"
BITCOIN_NO_ONE_OFF_WORDS = "there is no one-off payment in bitcoin"
BITCOIN_NO_PAYEE_WORDS = "This estate has no Bitcoin payee on its whitelist, and a Bitcoin payment is signed only to a whitelisted address."
BITCOIN_COIN_INSUFFICIENT_SENTENCE = ("Payment 1: This wallet holds <figure> satoshi of confirmed bitcoin, and this payment needs <figure> satoshi: <figure> satoshi to the "
                                      "payee and <figure> satoshi of network fee. Bitcoin that is arriving and not yet in a block is not spent. Nothing was built, nothing was "
                                      "signed and nothing was sent.")
BITCOIN_FEE_ABOVE_SCALE_WORDS = "The fee the network asks stands above that"  # shared/bitcoinpay.ts bitcoinFeeReviewSentence, where the fee is above the client's scale
# the latched stop — every read after the one that met the difference, whoever asks; the read, the tips and the bound are the stop's own, so they are
# the matcher's wildcards here. Its detail holds these four keys and no other (server/services/bitcoin/sources.ts).
BITCOIN_SOURCES_LATCHED_SENTENCE = ("The sources this service reads Bitcoin through did not answer alike on <the read>. Their tips stood at <tip> and "
                                    "<tip>, and the bound between them is <bound>. The Bitcoin road is stopped: nothing is read on it, and it opens by "
                                    "itself once the sources answer alike again.")
BITCOIN_LATCHED_DETAIL_KEYS = ("network", "read", "tips", "lagBlocks")
# shared/bitcoinheld.ts bitcoinTipsApartSentence: the silence of sources that stood a block apart, never a stop
BITCOIN_TIPS_APART_SENTENCE = ("The sources this service reads Bitcoin through stood a block apart while this address was read, so what each says the "
                               "address holds is said of a different block. The balance is not stated on one source alone, so nothing is shown. Nothing "
                               "is wrong with the wallet; ask again in a moment.")
# shared/bitcoinheld.ts BitcoinWalletReadingView: the states of a reading
BITCOIN_STATE_READ = "read"
BITCOIN_STATE_SILENT = "silent"              # a source that did not answer; told as silence, never as a refusal
BITCOIN_STATE_NO_ADDRESS = "no_address"
BITCOIN_STATE_NOT_HELD = "not_held"
BITCOIN_CAUSE_TIPS_APART = "tips_apart"
BITCOIN_HISTORY_WHOLE_FIELD = "historyWhole"
BITCOIN_AS_OF_SENTENCE = "As of block <height> of Bitcoin, the newest block both sources hold."  # shared/bitcoinheld.ts bitcoinAsOfSentence, of two sources
BITCOIN_READINGS_AT_MOST = 3                 # the harness's own bound: how many wallets S5b-2 asks a reading of, each one press of the founder's (the limit is 20 a minute)
BITCOIN_PROBE_SATOSHIS = 1000                # what a Bitcoin row offered to a door that is to refuse it names: above the network's smallest output, so the door's own reason is met
BITCOIN_SMALLEST_OUTPUT_SATOSHIS = 294       # shared/bitcointx.ts: the network carries no output below it to a bc1q address
BITCOIN_PAID_AT_BLOCKS = 6                   # shared/bitcoinpay.ts BITCOIN_PAID_DEPTH_BLOCKS
BITCOIN_ROAD_WORD = "bitcoin"                # server/services/execution.ts: the road on instruction.signing, instruction.broadcast and instruction.confirmed
BITCOIN_TXID = re.compile(r"^[0-9a-f]{64}$")
BITCOIN_ADDRESS_LOOK = re.compile(r"^(bc|tb)1[0-9a-z]{6,90}$", re.IGNORECASE)  # a string that sets out to be a bech32 address of either network
OWNER_BITCOIN_FIELD = "OWNER_BITCOIN_ADDRESS"  # payee.env: the owner's own Bitcoin address, the one address the harness pays bitcoin to


def is_bitcoin_chain(chain: Any) -> bool:
    """§2, isBitcoinChain: one of the two rows of the family `bitcoin`."""
    return str(chain or "").strip().lower() in BITCOIN_CHAINS


def bech32_checksum_holds(address: str) -> bool:
    """BIP-173: whether the last six characters of a lower-case bech32 address agree with the rest of it. Of one that a hand mistyped they do not."""
    human, _, data = address.rpartition("1")
    if not human or any(ch not in BECH32_ALPHABET for ch in data):
        return False
    check = 1
    for value in [ord(ch) >> 5 for ch in human] + [0] + [ord(ch) & 31 for ch in human] + [BECH32_ALPHABET.index(ch) for ch in data]:
        top, check = check >> 25, ((check & 0x1FFFFFF) << 5) ^ value
        for bit, generator in enumerate((0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)):
            if (top >> bit) & 1:
                check ^= generator
    return check == 1


def bitcoin_address_fault(address: Any, network: Any) -> Optional[str]:
    """
    The address the estate shows for a holding, held to the form §3 gives an address of `network`: None where it has that form, else the fault in
    words. The form is the prefix (`bc1q` on bitcoin, `tb1q` on bitcoin-testnet), lower case, the length of a P2WPKH address and bech32's alphabet;
    and the checksum is held (Spec HRW-3), since the harness pays the address the owner files by hand and a payment in bitcoin is not called back.
    """
    if not isinstance(address, str) or not address:
        return "it is no address at all"
    prefix = BITCOIN_ADDRESS_PREFIXES.get(str(network))
    if prefix is None:
        return "%r is not one of the two Bitcoin rows" % (network,)
    if address != address.lower():
        return "it is not written in lower case"
    if not address.startswith(prefix):
        for other, other_prefix in BITCOIN_ADDRESS_PREFIXES.items():
            if other != network and address.startswith(other_prefix):
                return "it begins %s, the form of %s, and this estate's row is %s, whose addresses begin %s" % (other_prefix, other, network, prefix)
        return "it does not begin %s, as an address of %s does" % (prefix, network)
    if len(address) != BITCOIN_P2WPKH_LENGTH:
        return "it is %d characters long, and the native SegWit address of a key is %d" % (len(address), BITCOIN_P2WPKH_LENGTH)
    outside = sorted({ch for ch in address[len(prefix) - 1:] if ch not in BECH32_ALPHABET})
    if outside:
        return "it carries %s, which bech32's alphabet does not hold" % ", ".join(repr(ch) for ch in outside)
    if not bech32_checksum_holds(address):
        return "its last six characters do not agree with the rest of it, so a character of it is mistyped"
    return None


def bitcoin_addresses_in(value: Any) -> List[str]:
    """
    Every string anywhere in an answer that sets out to be a bech32 address of either Bitcoin network, in the order found and each once — the
    address a wallet's entry shows, under whatever field the estate names it (the specification names none).
    """
    found: List[str] = []

    def walk(inner: Any) -> None:
        if isinstance(inner, dict):
            for child in inner.values():
                walk(child)
        elif isinstance(inner, list):
            for child in inner:
                walk(child)
        elif isinstance(inner, str) and BITCOIN_ADDRESS_LOOK.match(inner) and inner not in found:
            found.append(inner)

    walk(value)
    return found


def deep_strings(value: Any) -> List[str]:
    """Every string an answer carries, at any depth, in the order found."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for child in value.values() for text in deep_strings(child)]
    if isinstance(value, list):
        return [text for child in value for text in deep_strings(child)]
    return []


def sentences_in(value: Any) -> List[str]:
    """The strings of an answer that are sentences — words, a space among them, ending in a full stop — and so never a name, an id or an address."""
    return [text.strip() for text in deep_strings(value) if " " in text.strip() and len(text.strip()) >= 20 and text.strip()[-1] in ".!?"]


def btc_words(satoshis: Any) -> str:
    """Satoshis as a plain decimal of BTC with the coin's name, by string arithmetic: 1 → "0.00000001 BTC", 150000000 → "1.5 BTC", 0 → "0 BTC"."""
    n = int(satoshis)
    if n < 0:
        raise ValueError("a balance is a non-negative integer of satoshis: %r" % (satoshis,))
    text = str(n).rjust(BTC_DECIMALS + 1, "0")
    whole, fraction = text[:-BTC_DECIMALS], text[-BTC_DECIMALS:].rstrip("0")
    return "%s%s BTC" % (whole, ("." + fraction) if fraction else "")


# The sentences the Bitcoin stations say, word for word, so a test holds each.
BITCOIN_STATIONS_SKIPPED_SENTENCE = "skipped by name: at %s %s"  # the station where the estate's answer could not be walked on, then what it said
BITCOIN_NOT_HELD_WORDS = "the estate answers that it does not hold bitcoin (GET %s: held false), and shows no address"
BITCOIN_CHARTER_NOT_READ_SENTENCE = ("skipped: S3 left no read-back of the Policy Interview in this run, so what the charter says of bitcoin was not "
                                     "read here; whether the estate holds bitcoin is the estate's own answer at S5b-1")
BITCOIN_QUESTION_NOT_ASKED_SENTENCE = ("skipped: this Policy Interview did not ask %s (\"%s\"), which catalog version 20 added, so it stands at a catalog version before "
                                       "20 and its charter names no bitcoin")
BITCOIN_STANDS_OTHERWISE_SENTENCE = ("the company's charter was written before this run and answers %s \"%s\", where this run would answer \"%s\": a charter that stands is changed "
                                     "by a charter change, which is the owner's to ask, so nothing was changed and the stations after walk the company as its charter says it is")
BITCOIN_ADDRESS_FOR_A_PERSON_LINE = ("the Bitcoin address the estate shows for wallet %s, for a person: %s — derived by the estate from the wallet's own key at this read; the harness "
                                     "asks no faucet and sends nothing to it")
BITCOIN_NO_ADDRESS_FOR_A_PERSON_LINE = "no Bitcoin address to print for a person: %s"
BITCOIN_SILENCE_WORDS = "a silence, reported as a silence and never as a pass: %s"
BITCOIN_NO_OWNER_ADDRESS_SENTENCE = ("a company that holds bitcoin pays only an address on its whitelist, and the only Bitcoin address the harness pays is the owner's own, filed by hand "
                                     "as " + OWNER_BITCOIN_FIELD + " in payee.env; no payee was made")
BITCOIN_AMOUNT_NOT_WRITTEN_SENTENCE = ("skipped by name: the owner has written no Bitcoin figure in the book (aer360_answers.BITCOIN_PAYMENT_SATOSHIS), so no run was created; the review at S7b-1, "
                                       "which signs and sends nothing, is as far as the harness goes without one")
BITCOIN_NO_ROOM_SENTENCE = ("what this run pays elsewhere is %s, the estate values the Bitcoin payment at %s and its network fee is %s: %s together, above the one dollar a run may move (Spec T24); "
                            "nothing was created")
BITCOIN_DEPOSIT_NOT_WALKED_SENTENCE = (
    "skipped by name: the deposit door is not walked. POST /v1/deposits records money that has already arrived; no page of AER 360 offers it, and a deposit typed by the "
    "harness would be written down as an arrival that never was. Bitcoin that truly arrives is read from the network at S5b-2")


# ---------------------------------------------------------------------------
# TODAY'S ESTATE (Spec T35, 13 December 2026): the roads, the words and the sentences of the five stations that walk what the estate has gained
# since the harness last learned it — a named person's limits (S7p-1, S7p-2), Holdings by network (S7h), the Actions page (S7t-1) and the
# inbox's Completed list (S7t-2). Read at aeredium/AERAccounts main 096ae1c9 (12 December 2026, version 0.170) in the files the session copied
# to reference/estate-at-096ae1c9/:
#
#   apps/server/src/routes/aer360.ts     GET /v1/aer360/holdings: Aer360HoldingsView — baseCurrency, baseDecimals, realm, closeDate, asOf, absence,
#                                        unreadNotPlaced, groups, display; and the one sentence said where no close has completed.
#   apps/server/src/routes/actions.ts    GET /v1/actions: ActionsView — requests, nextCursor, people, file. Read by whoever may read the `audit`
#                                        register, the root of the estate. The names of the query it is narrowed and paged by are parsed in
#                                        services/actionstrail.ts, which is not among the reference files, so the harness asks for the first page
#                                        alone and names no parameter.
#   apps/server/src/routes/approvals.ts  GET /v1/approvals/completed: requests, nextCursor, kinds, people, asClient; paged by `cursor`. The shape of
#                                        one completed request is typed in a file that is not among the reference files, so a request is found
#                                        by the id the estate gave what was signed, wherever the row carries it, and its words are printed.
#   packages/shared/src/wire.ts          the Holdings views, and HOLDINGS_OF_THIS_ESTATE; packages/shared/src/actions.ts, the table of words
#                                        (read by aer360_actions.py); packages/shared/src/refusals.ts and realm.ts, the refusals' sentences
#                                        (carried in aer360_answers.py beside the read-back book).
#   docs/specs/                          aer360-hold-1, aer360-trail-1 and aer360-plain-2, the estate's own records of the three.
# ---------------------------------------------------------------------------
ESTATE_READ_AT = "aeredium/AERAccounts main 096ae1c9 (12 December 2026, version 0.170), as copied to reference/estate-at-096ae1c9/"
HOLDINGS_ROUTE = "/v1/aer360/holdings"                 # routes/aer360.ts: one line for each asset on each network, each with the wallets that hold it, from the latest complete close
HOLDINGS_ESTATE_GROUP = "estate"                       # wire.ts HoldingsGroupView.key: "`estate` is the estate's own wallets"
HOLDINGS_OF_THIS_ESTATE = "Wallets of this estate"     # wire.ts HOLDINGS_OF_THIS_ESTATE: the heading the estate's own wallets stand under
HOLDINGS_NO_CLOSE_SENTENCE = "No daily close has completed yet, so there is nothing to show. The first close gives the first figures."  # routes/aer360.ts readHoldings
ACTIONS_ROUTE = "/v1/actions"                          # routes/actions.ts: every administrative act of the estate, read from the trail, newest first
COMPLETED_ROUTE = "/v1/approvals/completed"            # routes/approvals.ts: every request of the kinds the inbox shows that has reached its end, newest first
COMPLETED_PAGES_AT_MOST = 5                            # the harness's own bound: the list is followed by its cursor for at most this many pages of the road's own size
# The sentences the five stations say, word for word, so a test holds each.
PERSON_LIMIT_NOT_WRITTEN_SENTENCE = (
    "skipped by name: the charter with a named person's limit is not written by this run — %s — so no payment was offered to the estate's review and "
    "nothing is claimed of a person's limit (Spec T35; the estate's Spec AER360-PLAIN-2, item 6); counted as skipped and never as passed")
PERSON_LIMIT_NOT_PROVABLE_SENTENCE = (
    "skipped by name: %s's limit for one payment is %s and the estate's own limit for one transaction is %s, so no payment stands above hers and within the "
    "estate's; a payment the estate's limit refuses is not also said to be above a person's figure (Spec AER360-PLAIN-2, item 6), so nothing here is "
    "provable and nothing was offered; counted as skipped and never as passed")
NO_UNNAMED_SIGN_IN_SENTENCE = (
    "skipped by name: %s, so the harness holds no sign-in that no invitation names and the prerequisite did not arise; nothing was offered to the estate's "
    "review (Spec T35; the estate's Spec AER360-PLAIN-6: \"a person is named by the invitation their sign-in redeemed, or by nothing\"); counted as skipped "
    "and never as passed")
ROAD_NOT_KNOWN_SENTENCE = "skipped by name: the estate answers no such road (GET %s: %s), so it stands before %s; nothing was read and nothing is claimed"
ACTIONS_BEYOND_THE_FIRST_PAGE_NOTE = (
    "%d act(s) of this run of kinds the page shows stand beyond the page's first page and were not read: the names of the query the road is paged by are "
    "parsed in the estate's services/actionstrail.ts, which is not among the reference files of Spec T35, and the harness sends the estate no parameter "
    "from memory; they are counted and judged by nothing")
NOTHING_SIGNED_SENTENCE = (
    "skipped by name: %s; this run's people signed no request of the kinds the list shows — no payee's address was promoted on their presses, no run "
    "asked a signature of them and no change to the charter waited for them — so there is nothing of this run to read back as completed; counted as "
    "skipped and never as passed")


def row_words(row: Any, at_most: int = 320) -> str:
    """
    One row of an answer in its own words, for a row whose shape the reference files do not carry: every string it holds that is not bare
    hexadecimal or an id of dashes and digits, in the order found, joined by " | " and cut at a bound. Printed for a person; matched by nothing.
    """
    kept: List[str] = []
    for text in deep_strings(row):
        plain = text.strip()
        if not plain or (any(ch.isdigit() for ch in plain) and all(ch in "0123456789abcdefABCDEF-x:.TZ+" for ch in plain)):
            continue  # an id, a hash or a moment: digits among hexadecimal letters, dashes and a clock's marks, and no word
        if plain not in kept:
            kept.append(plain)
    said = " | ".join(kept)
    return said if len(said) <= at_most else said[:at_most].rstrip() + "…"


# ---------------------------------------------------------------------------
# THE ESTATE OF 20 DECEMBER 2026 (Spec T38): the roads, the codes and the sentences of the stations that walk what versions 0.171 to 0.191 of
# the estate added — incoming transfers and the Spam list (S7i-1, S7i-2), an approved address removed (S7r-1, S7r-2), groups of addresses and
# of wallets (S7g), three acts on what an estate holds (S7w-1, S7w-2, S7w-3), the inventory wallet (S7v), external wallets (S7x-1, S7x-2) and
# connections (S7c-1, S7c-2). Read at aeredium/AERAccounts main f4201382 (20 December 2026, version 0.191; its files are those of commit
# 5d8064c2) in the files the session copied to reference/estate-at-f4201382/, each road from the head of its own route file:
#
#   apps/server/src/routes/incomingtransfers.ts   GET /v1/incoming-transfers?list=arrived|spam, POST /v1/incoming-transfers/:id/mark
#   apps/server/src/routes/payees.ts              POST /v1/payees/addresses/:id/remove, …/remove/agree/options, …/remove/agree
#   apps/server/src/routes/groups.ts              GET /v1/groups, POST /v1/groups/changes, …/changes/:id/agree/options, …/changes/:id/agree
#   apps/server/src/routes/estateacts.ts          GET /v1/wallets/acts, POST /v1/wallets/:id/name|labels|archive|return, GET /v1/people/passkeys,
#                                                 POST /v1/people/passkeys/:id/remove, POST /v1/estate-changes/:id/agree/options, …/agree
#   apps/server/src/routes/inventory.ts           GET /v1/inventory, GET /v1/inventory/books, POST /v1/inventory/changes, …/agree/options, …/agree
#   apps/server/src/routes/externalwallets.ts     GET and POST /v1/external-wallets, …/:id/proof/message, …/:id/proof, …/:id/movements, …/:id/remove
#   apps/server/src/routes/connections.ts         GET and POST /v1/connections
#   apps/server/src/routes/estateconnections.ts   POST /v1/estate-connections, …/enter, …/:id/sign/options, …/:id/sign, …/:id/end
#   packages/shared/src/                          the words: incomingtransfers.ts, incomingfloor.ts, payeeremoval.ts, groups.ts, estateacts.ts,
#                                                 inventory.ts, connections.ts, estateconnections.ts, wire.ts, refusals.ts, actions.ts
#   docs/specs/                                   the estate's own records of each
#
# NO ROAD THAT WITHDRAWS A CHANGE IS NAMED HERE, AND NONE IS WALKED (Spec T38, law 4). A default sentence of a refusal is READ from the
# record of refusals.ts where it stands in this repository (`refusal_sentence`), never typed; a sentence the estate composes is composed
# here as its file composes it, or held by the parts of it the reference files fix where a part is a fact only the estate knows.
# ---------------------------------------------------------------------------
import io as _io  # noqa: E402
import secrets as _secrets  # noqa: E402

DECEMBER_ESTATE_COMMIT = "f4201382"
DECEMBER_ESTATE_REFERENCE = os.path.join("reference", "estate-at-f4201382")
DECEMBER_ESTATE_READ_AT = "aeredium/AERAccounts main f4201382 (20 December 2026, version 0.191), as copied to reference/estate-at-f4201382/"
DECEMBER_STATION_IDS = ("S7i-1", "S7i-2", "S7r-1", "S7r-2", "S7g", "S7w-1", "S7w-2", "S7w-3", "S7v", "S7x-1", "S7x-2", "S7c-1", "S7c-2")

# -- the roads ----------------------------------------------------------------------------------------------------------------------------
INCOMING_TRANSFERS_ROUTE = "/v1/incoming-transfers"                    # ?list=arrived|spam: one page of one list, newest first; and always the count of Spam and the floor
INCOMING_TRANSFER_MARK_ROUTE = "/v1/incoming-transfers/%s/mark"        # {mark: spam | not_spam}: one act on one row; one person's act is enough
INCOMING_LISTS = ("arrived", "spam")                                   # incomingtransfers.ts INCOMING_TRANSFER_LISTS
INCOMING_LIST_NAMES = {"arrived": "Arrived", "spam": "Spam"}           # INCOMING_TRANSFER_LIST_NAMES
INCOMING_MARKS = ("spam", "not_spam")                                  # INCOMING_TRANSFER_MARKS
INCOMING_FLOOR_CALLS = ("none_set", "below", "at_or_above", "not_applied")  # incomingfloor.ts INCOMING_FLOOR_CALLS
INCOMING_PAGE_MAX = 100                                                # INCOMING_TRANSFERS_PAGE_MAX
SPAM_COUNT_CEILING = 1000                                              # SPAM_COUNT_CEILING
INCOMING_MARK_KINDS = {"spam": "incoming_transfer.marked_spam", "not_spam": "incoming_transfer.marked_not_spam"}  # actions.ts: the kind each mark leaves on the trail
TOKEN_NOT_LISTED = "a token this estate does not list"                 # incomingtransfers.ts: what stands where a token's name would
TOKEN_NO_LONGER_LISTED = "a token this estate listed when it arrived and does not list now"
RAW_FIGURE_SAID = "raw figure: the decimals of this token are not known and are not asked"  # incomingtransfers.ts: beside a raw figure
SPARE_WALLET_PRESS_CHAIN = "evm"                                       # the press's own word for a wallet on the EVM networks (fundingwallet.ts judgePressAnswers; `payment_curve_family`)
NO_FLOOR_SET_SAID = "This estate set no floor: every arriving transfer of a digital asset it lists is recorded as a transfer in, however small."  # incomingfloor.ts
PAYEE_ADDRESS_REMOVE_ROUTE = "/v1/payees/addresses/%s/remove"          # one person asks; where the charter's count is one the press removes
PAYEE_ADDRESS_REMOVE_AGREE_OPTIONS_ROUTE = "/v1/payees/addresses/%s/remove/agree/options"
PAYEE_ADDRESS_REMOVE_AGREE_ROUTE = "/v1/payees/addresses/%s/remove/agree"
GROUPS_ROUTE = "/v1/groups"
GROUP_CHANGES_ROUTE = "/v1/groups/changes"
GROUP_CHANGE_AGREE_OPTIONS_ROUTE = "/v1/groups/changes/%s/agree/options"
GROUP_CHANGE_AGREE_ROUTE = "/v1/groups/changes/%s/agree"
WALLET_ACTS_ROUTE = "/v1/wallets/acts"
WALLET_NAME_ROUTE = "/v1/wallets/%s/name"
WALLET_LABELS_ROUTE = "/v1/wallets/%s/labels"
WALLET_ARCHIVE_ROUTE = "/v1/wallets/%s/archive"
WALLET_RETURN_ROUTE = "/v1/wallets/%s/return"
PEOPLE_PASSKEYS_ROUTE = "/v1/people/passkeys"
PEOPLE_PASSKEY_REMOVE_ROUTE = "/v1/people/passkeys/%s/remove"
ESTATE_CHANGE_AGREE_OPTIONS_ROUTE = "/v1/estate-changes/%s/agree/options"
ESTATE_CHANGE_AGREE_ROUTE = "/v1/estate-changes/%s/agree"
INVENTORY_ROUTE = "/v1/inventory"
INVENTORY_BOOKS_ROUTE = "/v1/inventory/books"
INVENTORY_CHANGES_ROUTE = "/v1/inventory/changes"
INVENTORY_CHANGE_AGREE_OPTIONS_ROUTE = "/v1/inventory/changes/%s/agree/options"
INVENTORY_CHANGE_AGREE_ROUTE = "/v1/inventory/changes/%s/agree"
EXTERNAL_WALLETS_ROUTE = "/v1/external-wallets"
EXTERNAL_WALLET_REMOVE_ROUTE = "/v1/external-wallets/%s/remove"
EXTERNAL_WALLET_PROOF_MESSAGE_ROUTE = "/v1/external-wallets/%s/proof/message"
EXTERNAL_WALLET_PROOF_ROUTE = "/v1/external-wallets/%s/proof"
EXTERNAL_WALLET_MOVEMENTS_ROUTE = "/v1/external-wallets/%s/movements"
CONNECTIONS_ROUTE = "/v1/connections"
ESTATE_CONNECTIONS_ROUTE = "/v1/estate-connections"
ESTATE_CONNECTION_ENTER_ROUTE = "/v1/estate-connections/enter"
ESTATE_CONNECTION_SIGN_OPTIONS_ROUTE = "/v1/estate-connections/%s/sign/options"
ESTATE_CONNECTION_SIGN_ROUTE = "/v1/estate-connections/%s/sign"
ESTATE_CONNECTION_END_ROUTE = "/v1/estate-connections/%s/end"

# -- the codes ----------------------------------------------------------------------------------------------------------------------------
ADDRESS_NOT_WHITELISTED = "ADDRESS_NOT_WHITELISTED"
ONE_OFF_NOT_DECLARED = "ONE_OFF_NOT_DECLARED"
ADDRESS_PROMOTION_PENDING = "ADDRESS_PROMOTION_PENDING"
DESTINATION_LAW_CODES = (ADDRESS_NOT_WHITELISTED, ONE_OFF_NOT_DECLARED, ADDRESS_PROMOTION_PENDING)  # the destination rule's refusals at a review (refusals.ts)
OFF_CHARTER_LIST_SENTENCE = ("Your charter says this estate pays only the addresses on its approved list, so this payment cannot be made and marking it a one-off will not help. "
                             "Put this address on the list and have it approved, then pay it.")  # refusals.ts offCharterListRefusal, composed there
WALLET_GROUP_DOES_NOT_HOLD_ADDRESS = "WALLET_GROUP_DOES_NOT_HOLD_ADDRESS"
WALLET_ARCHIVED = "WALLET_ARCHIVED"
PASSKEY_REMOVED = "PASSKEY_REMOVED"
INVENTORY_RULE_REFUSED = "INVENTORY_RULE_REFUSED"
EXTERNAL_WALLET_PROOF_OTHER_ADDRESS = "EXTERNAL_WALLET_PROOF_OTHER_ADDRESS"
CONNECTION_PROVIDER_NOT_OFFERED = "CONNECTION_PROVIDER_NOT_OFFERED"
ALREADY_AGREED_CODES = ("ADDRESS_REMOVAL_ALREADY_AGREED", "GROUP_CHANGE_ALREADY_AGREED", "ESTATE_CHANGE_ALREADY_AGREED", "INVENTORY_CHANGE_ALREADY_AGREED", "CONNECTION_ALREADY_APPROVED")
ALREADY_WAITING_CODES = ("ESTATE_CHANGE_ALREADY_WAITING", "GROUP_CHANGE_NOT_POSSIBLE")

# -- the harness's own names (law 6: plain Latin letters, digits and spaces, with the run's own mark) --------------------------------------
SPARE_WALLET_FILE = "spare-wallet.json"            # under ~/.aer360-harness/<estate>/: the one spare wallet the stations change and put back (no key in it)
ASKED_CHANGES_FILE = "changes-asked.json"          # beside it: the id the estate gave each change the harness asked and that still waits (no key in it); a tail agrees to a waiting change by that id alone
ASKED_GROUPS, ASKED_WALLET_ACTS, ASKED_PASSKEYS, ASKED_INVENTORY = "groups", "wallet_acts", "passkeys", "inventory"  # the families the ids are kept under, one for each road that agrees
REMOVAL_PROBE_PAYEE = {"key": "REMOVAL_PROBE", "name": "Harness removal probe"}   # the payee whose one address S7r-1 has approved and then removed; never paid
BOOK_PROBE_PAYEE = {"key": "BOOK_PROBE", "name": "Harness book probe"}            # the payee whose one approved address S7g puts in a group and S7v marks; never paid
ADDRESS_GROUP_NAME = "Harness addresses"           # the group of addresses' name, the run's mark after it
WALLET_GROUP_NAME = "Harness wallets"              # the group of wallets' name, the run's mark after it
SPARE_WALLET_NEW_NAME = "Harness spare"            # the spare wallet's name while S7w-1 holds it, the run's mark after it
SPARE_WALLET_LABEL = "harness"                     # the label S7w-1 puts on and takes off, the run's mark after it
EXTERNAL_WALLET_NAME = "Harness external"          # the external wallet's name, the run's mark after it
SECOND_PASSKEY_NAME = "Olive Overseer second"      # the display name of the invitation the second passkey is enrolled under, the run's mark after it
ESTATE_CONNECTION_NAME = "Harness estates"         # each side's own name for the connection, the run's mark after it
PROVIDER_NOT_OFFERED = "harnessnoprovider"         # S7c-1: a provider's identifier of the harness's own that names no place, the run's mark after it
REMOVAL_PROBE_INVOICE = "HH-D001"                  # S7r-2: the payment offered to the review, to the removed address; never created
GROUP_PROBE_INVOICE = "HH-D002"                    # S7g: the payment offered from the grouped wallet to an address outside its bound group; never created
ARCHIVE_PROBE_INVOICE = "HH-D003"                  # S7w-2: the payment offered from the archived wallet; never created
PROVIDER_PROBE_INVOICE = "HH-D004"                 # S7v: the payment offered to the provider's address from a wallet that is not inventory; never created
INVENTORY_PROBE_INVOICE = "HH-D005"                # S7v: the payment offered from the inventory wallet to an address that is no provider's; never created
REMOVAL_CONTROL_INVOICE = "HH-D006"                # S7r-2: the control — the same payment offered to the approved address of "Harness book probe", where the removed address was not refused; never created
DESTINATION_GATE = "whitelist_or_one_off"          # wire.ts SetReviewPayload.gates: the review's first gate, which judges where each payment goes
PLAIN_NAME = re.compile(r"^[A-Za-z0-9 ]+$")        # law 6: what every name the harness gives is made of


def plain_mark(run_stamp: Any) -> str:
    """The run's own mark as a name carries it: its digits and letters, each other character a space (law 6)."""
    return " ".join("".join(ch if (ch.isascii() and ch.isalnum()) else " " for ch in str(run_stamp)).split())


def plain_name(stem: str, run_stamp: Any) -> str:
    """A name the harness gives: its stem and the run's own mark, of plain Latin letters, digits and spaces and nothing else."""
    name = ("%s %s" % (stem, plain_mark(run_stamp))).strip()
    if not PLAIN_NAME.match(name):
        raise ValueError("a name the harness gives is made of plain Latin letters, digits and spaces: %r is not" % name)
    return name


# -- the sentences ------------------------------------------------------------------------------------------------------------------------
# WORDED AGAIN SINCE THE RECORD WAS TAKEN: the record stays as it was read, and a sentence the estate has changed since stands here with the spec that
# changed it. An archived wallet was brought back "under Archived", a heading the Wallets page has no more (Spec AER360-ELEVEN-1).
REFUSALS_WORDED_SINCE = {
    "WALLET_ARCHIVED": ("This wallet is archived: kept in the record and no longer used. AER 360 itself refuses a payment from it, and nothing was signed. "
                        "It can be brought back on the Wallets page, with Bring back, by an agreed change."),
    SOLANA_TOPUP_FAILED: SOLANA_REFUSAL_SENTENCES[SOLANA_TOPUP_FAILED],    # these two since Spec AER360-SENT-1: a new run asks for a new top-up (Spec HRW-12)
    SOLANA_TOPUP_EXPIRED: SOLANA_REFUSAL_SENTENCES[SOLANA_TOPUP_EXPIRED],
}
_refusals_text: Dict[str, Optional[str]] = {}
_LITERAL = re.compile(r"'((?:[^'\\]|\\.)*)'")


def refusal_sentence(code: str, root: Optional[str] = None) -> Optional[str]:
    """
    The default sentence of a refusal, READ from the record of the estate's refusals.ts (REFUSAL_MESSAGES) where it stands in this repository,
    as aer360_actions.py reads the table of actions: the string, or the strings joined where the file joins them with `+`. None where the
    record cannot be read or the code's entry is no plain string — the station then prints the estate's sentence and matches nothing. One the
    estate has worded again since is said as it is now (REFUSALS_WORDED_SINCE).
    """
    if root is None and code in REFUSALS_WORDED_SINCE:
        return REFUSALS_WORDED_SINCE[code]
    path = os.path.join(root if root is not None else os.path.dirname(os.path.abspath(__file__)), DECEMBER_ESTATE_REFERENCE, "packages", "shared", "src", "refusals.ts")
    if path not in _refusals_text:
        try:
            with _io.open(path, "r", encoding="utf-8") as handle:
                _refusals_text[path] = handle.read()
        except (OSError, UnicodeError):
            _refusals_text[path] = None
    text = _refusals_text[path]
    if text is None:
        return None
    start = text.find("export const REFUSAL_MESSAGES")
    if start < 0:
        return None
    found = re.search(r"\n  %s:((?:\s*'(?:[^'\\]|\\.)*'\s*\+?)+)," % re.escape(code), text[start:])
    if not found:
        return None
    said = "".join(_LITERAL.findall(found.group(1)))
    said = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), said)
    return said.replace("\\'", "'").replace("\\\\", "\\")


def external_wallet_other_address_sentence(address: str, signer: str) -> str:
    """
    `otherAddressSentence` (server/services/externalwalletproof.ts at 9d347790; Spec HRW-3): what the estate says of a proof signed by another key, naming the
    wallet's address and the address the signature is of. The code's own entry in refusals.ts, which names neither, is what a caller reads who is handed no
    sentence, and is not what this road says.
    """
    return ("This is not the signature of this wallet’s address, %s, over the message asked. Checked against the message asked, it is the signature of the address %s. "
            "If this wallet’s own key did sign, then what it signed was not the message asked, to the letter. Nothing of the wallet was changed." % (address, signer))


def marked_sentence(mark: str) -> str:
    """`markedSentence` (incomingtransfers.ts): what a mark answers where it moved the row."""
    return ("The transfer is marked spam and stands in the Spam list. No balance and no figure was changed." if mark == "spam"
            else "The transfer is marked not spam and stands in the Arrived list. No balance and no figure was changed.")


def mark_stands_sentence(which: str) -> str:
    """`markStandsSentence` (incomingtransfers.ts): what a mark answers where the row already stood in that list."""
    return "The transfer already stands in the %s list. Nothing was changed, and nothing was added to the record." % INCOMING_LIST_NAMES[which]


def spam_count_said(count: int, more: bool) -> str:
    """`spamCountSaid` (incomingtransfers.ts): the count as it is said beside the list's name — "12", or "more than 1,000"."""
    return ("more than %s" % "{:,}".format(SPAM_COUNT_CEILING)) if more else "{:,}".format(int(count))


def wallet_group_refusal_tail(wallet_group: str, bound_to: List[str], address: str, chain: str) -> str:
    """
    `walletGroupRefusalSentence` (groups.ts) for an address outside the wallet's bound group, at a review — everything of it after the wallet's own
    name, which stands first "as the register names it" and is the estate's to say: that the wallet stands in the group, that it is this
    wallet's group that does not hold the address, what was not done at this door, whose rule it is, and who can change it and how.
    """
    quoted = ["“%s”" % name for name in bound_to]
    listed = quoted[0] if len(quoted) == 1 else (" and ".join(quoted) if len(quoted) == 2 else ", ".join(quoted[:-1]) + " and " + quoted[-1]) if quoted else ""
    return (" stands in the group of wallets “%s”, and it is this wallet’s group that does not hold %s on %s: it stands in no group of addresses that group is bound to (%s)."
            " A wallet in a group pays only what its group holds, whatever your charter allows elsewhere. So this payment is refused, and a run that carries it is not created."
            " This rule is your own estate’s, held by AER 360; the access platform does not hold it."
            " To change that, on the Groups page, in the number of people your charter set: those it names for the approved lists put the address in a group that group is bound to,"
            " or those it names for the money rules bind it to one that holds the address or take the wallet out." % (wallet_group, address, chain, listed))


def wallet_group_refusal_said(message: Any, wallet_group: str, bound_to: List[str], address: str, chain: str) -> bool:
    """Whether a sentence is the groups' for an address outside the wallet's bound group at a review: the wallet's own name first, then the sentence of groups.ts word for word (an address compared in one casing)."""
    text = str(message or "")
    tail = wallet_group_refusal_tail(wallet_group, bound_to, address, chain)
    return len(text) > len(tail) and text.lower().endswith(tail.lower())


WALLET_ARCHIVED_AT_REVIEW = (", so no payment run can leave it, and this one was not reviewed further. AER 360 itself holds this rule. "
                             "It can be brought back on the Wallets page, with Bring back: a person who may prepare or sign that change asks, and it takes the agreement your charter set for ")


def wallet_archived_said(message: Any, wallet_number: Any, name: Any) -> bool:
    """
    Whether a sentence is `walletArchivedSentence`'s (estateacts.ts) at a review, for this wallet: "Wallet N, “NAME”, is archived since <the moment, in UTC>",
    then what was not done at this door and whose rule it is, word for word; the moment and the charter's question are the estate's to say.
    """
    text = str(message or "")
    head = "Wallet %s, “%s”, is archived since " % (wallet_number, name)
    return text.startswith(head) and WALLET_ARCHIVED_AT_REVIEW in text[len(head):] and text.endswith(".")


PASSKEY_REMOVED_TAIL = (", so it signs nothing here: no sign-in, no approval and no signature. Nothing was signed. "
                        "A removed passkey is not brought back. To be given a new one, ask a person of your estate who invites people to invite you again.")


def passkey_removed_said(message: Any, label: Any = None) -> bool:
    """Whether a sentence is `passkeyRemovedSentence`'s (estateacts.ts): this passkey, by its label where the harness knows it, removed on a moment the estate says, and what follows word for word."""
    text = str(message or "")
    head = ("This passkey (“%s”) was removed from this estate on " % label) if label is not None else "This passkey (“"
    return text.startswith(head) and " was removed from this estate on " in text and text.endswith(PASSKEY_REMOVED_TAIL)


INVENTORY_SENTENCES = {  # inventory.ts INVENTORY_SENTENCES, the four
    1: "A liquidity provider’s address is paid only by an inventory wallet.",
    2: "An inventory wallet pays only two things: a liquidity provider’s address, and a return to the very wallet whose money the payment carries.",
    3: "Money goes into an inventory wallet from the estate’s wallets only under a sweep rule.",
    4: "Every payment out of an inventory wallet names the one wallet whose money it carries, and carries no more than the books attribute to that wallet.",
}
INVENTORY_REFUSED_AT_REVIEW = "So this payment is refused, and nothing was created."  # inventory.ts inventoryDoorSaid, the review and the creation


def inventory_rule_of(message: Any) -> Optional[int]:
    """Which of the inventory's four sentences a refusal's sentence is (`inventoryRuleSentence`, inventory.ts): its head word for word and the review's own words after it; None where it is none of the four."""
    text = str(message or "")
    for which, sentence in INVENTORY_SENTENCES.items():
        if text.startswith("AER 360 refused this payment by the inventory’s rule %d: %s " % (which, sentence)) and INVENTORY_REFUSED_AT_REVIEW in text:
            return which
    return None


EXTERNAL_WALLET_CONTROL_NOT_PROVEN = "Nobody has proven to AER 360 who controls it."  # wire.ts
EXTERNAL_WALLET_PROVEN_HEAD = "Control of it was proven on "                            # wire.ts externalWalletControlProvenSaid: then the day (UTC), by a signed message, and by whom
EXTERNAL_WALLET_PROVEN_TAIL = " That says the holder of its key signed on that date, and nothing about any later day."
HOLDINGS_EXTERNAL_GROUP = "external"                                                  # wire.ts HoldingsGroupView.key
HOLDINGS_EXTERNAL_WALLETS = "External wallets"                                        # wire.ts HOLDINGS_EXTERNAL_WALLETS
ESTATE_CONNECTION_STATES_HELD = ("waiting", "agreed", "connected")                    # estateconnections.ts ESTATE_CONNECTION_STATES_HELD

# -- the sentences the stations say, word for word, so a test holds each ------------------------------------------------------------------------
DECEMBER_ROAD_NOT_KNOWN_SENTENCE = "skipped by name: the estate answers no such road (%s %s: %s), so it stands before %s; nothing was changed and nothing is claimed"
NO_INCOMING_TRANSFER_SENTENCE = ("skipped by name: %s, so there is no item for a person to mark; nothing was marked and nothing is claimed of the mark "
                                 "(Spec T38; the estate's Spec AER360-SPAM-1); counted as skipped and never as passed")
NO_SESSION_TO_MARK_SENTENCE = "skipped by name: no person of the harness who may enter or approve a payment holds a session in this run, so nobody could mark an item; counted as skipped and never as passed"
COUNT_NOT_MET_SENTENCE = ("skipped by name: %s takes the agreement of %s by the estate's own word, and the harness holds sessions for %d person(s) beside the one who asks (%s), "
                          "so the harness's people cannot meet the count; nothing was asked and nothing was changed (Spec T38, law 3); counted as skipped and never as passed")
PREREQUISITE_LACKING_SENTENCE = "skipped by name: %s; nothing was asked and nothing was changed (Spec T38, law 8); counted as skipped and never as passed"
# Spec HRW-13: AER 360 sends the link of an invitation to the person it is for, by email, and answers it to nobody but one who may change the company's rules alone (its Spec
# AER360-RULES-1, routes/invites.ts, linkIsShownTo). Where no mail is sent, as on the stand this harness is walked on, it is answered as it was.
LINK_BY_EMAIL_ALONE_SENTENCE = "the invitation was made, and its link went to %s by email alone: the estate shows it to nobody but one who may change the company's rules alone (Spec AER360-RULES-1), and this harness opens no mailbox"

NO_CONTROL_SENTENCE = ("skipped by name: the review of a payment to the removed address was not refused, and no approved address of the harness's own could be offered the same "
                       "review as a control (%s), so whether the removed address was judged as an approved one could not be told; no run was created and nothing was "
                       "paid (Spec T38, law 8); counted as skipped and never as passed")
SECOND_CREDENTIAL_STANDS_SENTENCE = ("skipped by name: %s; removing a passkey sends nothing to the access platform and no road of the estate removes a credential there, so no further "
                                     "invitation was minted and no second passkey was enrolled: each would leave one more credential that nobody watches (Spec T38, law 8); "
                                     "counted as skipped and never as passed")
STILL_STANDS_PROBE = "what still stands on the estate: %s"
REMOVED_IS_ITS_END_WORDS = "the address stays removed, which is its end: the next run sends it for approval again, has it approved by the count, and removes it again"
NEVER_WITHDRAWN_WORDS = "no change was withdrawn: a change that waits is agreed to its end and then undone by its opposite (Spec T38, law 4)"
NOT_THE_HARNESSS_CHANGE_WORDS = ("left alone, neither agreed to nor withdrawn: the harness's people agree only to a change the harness itself asked, known by the id it "
                                 "wrote down when it asked it, and it did not ask this one; it is for a person of the estate to look at")


# -- a key of the run's own (S7x-1, S7x-2): secp256k1 in the standard library, made for the run and kept in memory only --------------------------
# The curve's own numbers (SEC 2, secp256k1), written as their published hexadecimal digits without the prefix an address carries: this file
# holds no literal address, and a test holds it to that (tests/test_aer360_tables.py).
_SECP_P = 2 ** 256 - 2 ** 32 - 977
_SECP_N = int("FFFFFFFF FFFFFFFF FFFFFFFF FFFFFFFE BAAEDCE6 AF48A03B BFD25E8C D0364141".replace(" ", ""), 16)
_SECP_G = (int("79BE667E F9DCBBAC 55A06295 CE870B07 029BFCDB 2DCE28D9 59F2815B 16F81798".replace(" ", ""), 16),
           int("483ADA77 26A3C465 5DA4FBFC 0E1108A8 FD17B448 A6855419 9C47D08F FB10D4B8".replace(" ", ""), 16))
_Point = Optional[Tuple[int, int]]


def _secp_add(p: _Point, q: _Point) -> _Point:
    if p is None:
        return q
    if q is None:
        return p
    if p[0] == q[0] and (p[1] + q[1]) % _SECP_P == 0:
        return None
    if p == q:
        lam = 3 * p[0] * p[0] * pow(2 * p[1], _SECP_P - 2, _SECP_P) % _SECP_P
    else:
        lam = (q[1] - p[1]) * pow((q[0] - p[0]) % _SECP_P, _SECP_P - 2, _SECP_P) % _SECP_P
    x = (lam * lam - p[0] - q[0]) % _SECP_P
    return x, (lam * (p[0] - x) - p[1]) % _SECP_P


def _secp_mul(k: int, point: _Point) -> _Point:
    result: _Point = None
    addend = point
    while k:
        if k & 1:
            result = _secp_add(result, addend)
        addend = _secp_add(addend, addend)
        k >>= 1
    return result


def _address_of_point(point: Tuple[int, int]) -> str:
    return checksum_address("0x" + keccak256(point[0].to_bytes(32, "big") + point[1].to_bytes(32, "big"))[-20:].hex())


def signed_message_digest(message: str) -> bytes:
    """The digest an EVM wallet signs a message by (EIP-191, as the estate's check hashes it: ethers `hashMessage`)."""
    data = message.encode("utf-8")
    return keccak256(b"\x19Ethereum Signed Message:\n" + str(len(data)).encode("ascii") + data)


class RunKey:
    """
    A key the harness makes for one run and keeps in memory only (Spec T38, group 7): a secp256k1 key from the system's randomness, its EVM
    address, and the signing of a message as a wallet's own software signs one. Nothing of it is written, logged or printed: it has no
    file, its text form says its address alone, and the one thing it gives away is a signature.
    """

    def __init__(self) -> None:
        self._secret = _secrets.randbelow(_SECP_N - 1) + 1
        point = _secp_mul(self._secret, _SECP_G)
        assert point is not None
        self.address = _address_of_point(point)

    def __repr__(self) -> str:
        return "<a key of the run's own, in memory only, at %s>" % self.address

    def sign_message(self, message: str) -> str:
        """The signature of a message, 65 bytes in hexadecimal: r, s (the lower of the two) and v (27 or 28)."""
        z = int.from_bytes(signed_message_digest(message), "big")
        while True:
            k = _secrets.randbelow(_SECP_N - 1) + 1
            point = _secp_mul(k, _SECP_G)
            assert point is not None
            if point[0] >= _SECP_N:
                continue
            r = point[0]
            s = pow(k, _SECP_N - 2, _SECP_N) * (z + r * self._secret) % _SECP_N
            if r == 0 or s == 0:
                continue
            parity = point[1] & 1
            if s > _SECP_N // 2:
                s, parity = _SECP_N - s, parity ^ 1
            return "0x" + r.to_bytes(32, "big").hex() + s.to_bytes(32, "big").hex() + bytes([27 + parity]).hex()


def signer_of_message(message: str, signature: Any) -> Optional[str]:
    """The EVM address whose key signed a message (ethers `recoverAddress` over `hashMessage`), or None where what was brought is no such signature."""
    text = str(signature or "")
    if not re.match(r"^0x[0-9a-fA-F]{130}$", text):
        return None
    raw = bytes.fromhex(text[2:])
    r, s, v = int.from_bytes(raw[:32], "big"), int.from_bytes(raw[32:64], "big"), raw[64]
    if v in (0, 1):
        v += 27
    if v not in (27, 28) or not (0 < r < _SECP_N) or not (0 < s < _SECP_N):
        return None
    y_squared = (pow(r, 3, _SECP_P) + 7) % _SECP_P
    y = pow(y_squared, (_SECP_P + 1) // 4, _SECP_P)
    if y * y % _SECP_P != y_squared:
        return None
    if (y & 1) != (v - 27):
        y = _SECP_P - y
    z = int.from_bytes(signed_message_digest(message), "big")
    r_inverse = pow(r, _SECP_N - 2, _SECP_N)
    point = _secp_add(_secp_mul(s * r_inverse % _SECP_N, (r, y)), _secp_mul((-z * r_inverse) % _SECP_N, _SECP_G))
    return _address_of_point(point) if point is not None else None

