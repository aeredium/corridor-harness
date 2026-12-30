"""
THE ESTATE OF 20 DECEMBER 2026, IN MEMORY (Spec T38): what versions 0.171 to 0.191 of AER 360 added, as a part of the estate's double.

Written to the reference files the session copied to reference/estate-at-f4201382/ (aeredium/AERAccounts main f4201382), road by road from
the head of each route file, and never to the harness's own reading of them: the incoming transfers in two lists and a person's mark
(routes/incomingtransfers.ts), an approved address removed under the charter's count (routes/payees.ts), groups of addresses and of wallets
(routes/groups.ts), a wallet's name, labels and archiving and a passkey's removal (routes/estateacts.ts), the inventory (routes/inventory.ts),
external wallets and their proof by a signed message (routes/externalwallets.ts), and connections to a provider and between two estates
(routes/connections.ts, routes/estateconnections.ts).

ONE CEREMONY FOR EVERY CHANGE, as the estate has one quorum for a change (services/changequorum.ts): the press that asks only asks; an
agreement is two steps — the challenge derived from the digest kept on the change's row, the moment, the person and the ceremony, and then
the person's own passkey over it — strictly newer than that passkey's last use on the two roads whose files hold it so (the acts on what an
estate holds, the inventory), and whatever that last use was on the three whose files write the mark unheld (the groups, the removal of an
address, the connections): `MARK_HELD_FORWARD`, road by road as the reference files are; the agreement that meets the charter's count carries the
change out. The count is the charter's C12 as the double's compile wrote it. Who may sign is a person who may prepare a change here (the
census and the founder), and whether the one who asked counts is the charter's C15, unless a test's dial says otherwise.

The withdrawing roads are served too, so that a test can hold that NO STATION EVER WALKS ONE (`withdrawals`).
"""
import re
import secrets
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

import aer360_answers as A
import aer360_passkey as PK
import aer360_tables as T

UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")

# The statuses of the codes this part of the double raises (apps/server/src/http.ts is not among the reference files; each is the status the
# estate's records give the code where they give one, and 409 or 422 as its kin have otherwise).
STATUSES = {
    "INCOMING_TRANSFER_NOT_FOUND": 404, "ADDRESS_REMOVAL_NOT_WAITING": 409, "ADDRESS_REMOVAL_ALREADY_AGREED": 409, "ADDRESS_NOT_REMOVABLE": 409,
    "GROUP_NOT_FOUND": 404, "GROUP_CHANGE_NOT_POSSIBLE": 409, "GROUP_CHANGE_NOT_WAITING": 409, "GROUP_CHANGE_ALREADY_AGREED": 409,
    "WALLET_GROUP_DOES_NOT_HOLD_ADDRESS": 422, "ESTATE_CHANGE_NOT_WAITING": 409, "ESTATE_CHANGE_ALREADY_WAITING": 409, "ESTATE_CHANGE_ALREADY_AGREED": 409,
    "WALLET_ARCHIVED": 422, "WALLET_ARCHIVE_REFUSED": 409, "WALLET_NAME_REFUSED": 422, "PASSKEY_REMOVED": 403, "PASSKEY_REMOVAL_REFUSED": 409,
    "INVENTORY_CHANGE_REFUSED": 409, "INVENTORY_CHANGE_NOT_WAITING": 409, "INVENTORY_CHANGE_ALREADY_AGREED": 409, "INVENTORY_RULE_REFUSED": 422,
    "EXTERNAL_WALLET_NOT_FOUND": 404, "EXTERNAL_WALLET_ALREADY_STANDS": 409, "EXTERNAL_WALLET_PROOF_NOT_ASKED": 409, "EXTERNAL_WALLET_PROOF_NOT_A_SIGNATURE": 422,
    "EXTERNAL_WALLET_PROOF_OTHER_ADDRESS": 422, "EXTERNAL_WALLET_NAME_INVALID": 422, "CONNECTION_KIND_UNKNOWN": 422, "CONNECTION_PROVIDER_NOT_OFFERED": 422,
    "CONNECTION_NOT_FOUND": 404, "CONNECTION_NOT_WAITING": 409, "CONNECTION_ALREADY_APPROVED": 409, "ESTATE_CONNECTION_WORD_NOT_ACCEPTED": 422,
    "CHANGE_SIGNER_NOT_ON_ROSTER": 403, "CHANGE_QUORUM_NOT_YOURS_TO_SET": 422, "SUBMITTER_MAY_NOT_APPROVE": 403, "STEP_UP_STALE": 401,
}
# The two kinds a person's mark leaves on the trail, typed from packages/shared/src/actions.ts row by row — independently of aer360_actions.py,
# which reads the same file: (group, part, label, sentence).
MARK_WORDS = {
    "incoming_transfer.marked_spam": ("payees", "ended", "Incoming transfer marked spam", "A person moved an incoming transfer to the Spam list. No balance and no figure was changed."),
    "incoming_transfer.marked_not_spam": ("payees", "ended", "Incoming transfer marked not spam", "A person moved an incoming transfer out of the Spam list. No balance and no figure was changed."),
}
RECORDED_AS_TRANSFER_IN_SAID = "It is recorded as a transfer in."  # incomingtransfers.ts
UNLISTED_IN_SPAM_SAID = "It is in no balance and is valued nowhere, and it is never offered for sending."
TRANSFER_IN_MARKED_SPAM_SAID = ("A person marked it spam, so it stands in Spam and its transfer in is left out of the list on the Payees page. The transfer in itself is untouched: its record, "
                                "its valuation and every balance and total that counts it stand as they were, because the chain holds those digital assets whatever the transfer is called.")
HOLDINGS_EXTERNAL_STATEMENT = ("AER 360 does not hold the keys of these wallets. It reads them and can never pay from them. Nobody has proven to AER 360 who controls them. "
                               "They are counted in no total of this estate.")  # wire.ts HOLDINGS_EXTERNAL_WALLETS_STATEMENT
EXTERNAL_MOVEMENTS_STATEMENT = "These are the movements AER 360 read of this wallet. It reads them and can never pay from it."  # the double's own words: the constant's text is not matched by the harness
GROUPS_HELD_BY = "This rule is your own estate’s, held by AER 360; the access platform does not hold it."
INVENTORY_RULES_SAID = "These rules are this estate’s own, held by AER 360."
INVENTORY_NOTHING_MOVES_SAID = "Nothing moves by itself: a sweep is a payment a person enters and the charter's count approves."


def uuid4() -> str:
    raw = secrets.token_hex(16)
    return "%s-%s-%s-%s-%s" % (raw[:8], raw[8:12], raw[12:16], raw[16:20], raw[20:])


class DecemberEstate:
    """The roads the estate gained between 0.171 and 0.191, served for one EstateDouble (`estate`), which holds the sessions, the passkeys, the payees, the wallets and the trail."""

    def __init__(self, estate: Any, refusal: Any, malformed: Any, incoming: Optional[str] = "one", asker_counts: Optional[bool] = None,
                 group_refusal_missing: bool = False, archive_not_enforced: bool = False, removal_not_recorded: bool = False, return_refused: bool = False,
                 group_end_refused: bool = False, removed_passkey_signs: bool = False, inventory_not_enforced: bool = False, other_key_proves: bool = False,
                 provider_not_refused: bool = False, mark_not_on_actions: bool = False, external_closed: bool = False, removed_address_passes: bool = False,
                 removed_address_counted_approved: bool = False, other_key_said_plainly: bool = False):
        self.e = estate
        self.other_key_said_plainly = other_key_said_plainly    # a proof by another key refused in the table's own entry, which names neither address (Spec HRW-3)

        def refused(code: str, message: Optional[str] = None, detail: Optional[Dict[str, Any]] = None, **extra: Any) -> Any:
            """A refusal in the estate's own default sentence, read from the record of refusals.ts, where the raise gives none of its own."""
            try:
                return refusal(code, message or T.refusal_sentence(code), detail, **extra)
            except KeyError:
                return refusal(code, "The estate refused this request (%s). Nothing was changed." % code, detail, **extra)

        self.Refusal, self.Malformed = refused, malformed
        # the faults a test turns on, one each: a station must say each as a finding, and still put back what it changed
        self.asker_counts = asker_counts
        self.group_refusal_missing = group_refusal_missing      # a wallet in a group pays an address outside its bound group
        self.archive_not_enforced = archive_not_enforced        # a review from an archived wallet is not refused
        self.removal_not_recorded = removal_not_recorded        # the removal's last agreement answers removed and the register still reads approved
        self.return_refused = return_refused                    # an archived wallet cannot be brought back: what cannot be put back
        self.group_end_refused = group_end_refused              # a group cannot be ended: what cannot be put back
        self.removed_passkey_signs = removed_passkey_signs      # a removed passkey still signs in
        self.inventory_not_enforced = inventory_not_enforced    # the inventory's four sentences refuse nothing
        self.other_key_proves = other_key_proves                # a proof signed by another key is accepted
        self.provider_not_refused = provider_not_refused        # a connection with a provider not offered is saved
        self.mark_not_on_actions = mark_not_on_actions          # a mark is not shown on the Actions page
        self.external_closed = external_closed                  # the register of external wallets is closed on this deployment
        self.removed_address_passes = removed_address_passes    # a removed address is judged as one on the approved list
        # the same fault on an estate whose review states an approval count for every run: the destination gate counts a removed address as one
        # on the approved list, and the count is still stated — an approval count alone cannot tell it from an approved address
        self.removed_address_counted_approved = removed_address_counted_approved
        self.withdrawals: List[str] = []                        # every withdrawing road that was asked: no station ever asks one (law 4)
        self.clock_ms = 0
        self.transfers: List[Dict[str, Any]] = []
        self.incoming_seed = incoming
        self.changes: Dict[str, Dict[str, Any]] = {}            # every change that was asked, by id, whatever its family
        self.removals: Dict[str, str] = {}                      # payee address id → the id of the removal that waits for it
        self.address_groups: Dict[str, Dict[str, Any]] = {}
        self.wallet_groups: Dict[str, Dict[str, Any]] = {}
        self.wallet_marks: Dict[str, Dict[str, Any]] = {}       # wallet id → {labels, names, archived}
        self.inventory_wallets: Dict[str, Dict[str, Any]] = {}
        self.providers: Dict[str, Dict[str, Any]] = {}
        self.external: Dict[str, Dict[str, Any]] = {}
        self.connections: Dict[str, Dict[str, Any]] = {}
        self.sides: Dict[str, Dict[str, Any]] = {}              # this estate's own sides of its connections with other estates

    # -- the ceremony every change walks ------------------------------------------------------------------------------------------------------
    def now_ms(self) -> int:
        """The moment of a challenge: the clock's, and strictly after the last one this double gave, so that two presses in one millisecond are two moments."""
        self.clock_ms = max(int(time.time() * 1000), self.clock_ms + 1)
        return self.clock_ms

    def count(self) -> int:
        """How many must agree: the charter's C12, as the double's compile wrote it for every family while C12A answers No."""
        return int(self.e.change_threshold or self.e.whitelist_threshold or 1)

    def name_of(self, credential_id: Any) -> str:
        for row in self.e.passkeys.values():
            if row["credentialId"] == credential_id:
                return str(row.get("label") or credential_id)
        return str(credential_id)

    def signer(self, headers: Dict[str, str]) -> Dict[str, Any]:
        """requireChangeSigner: a session of this estate, on a write, of a person the change governance names — here, a person who may prepare a change."""
        session = self.e.require_session(headers)
        if headers.get("x-csrf-token") != session["csrfToken"]:
            raise self.Refusal("NOT_AUTHENTICATED", detail={"cause": "missing or incorrect CSRF token"})
        roles = self.e.roles_of(session["credentialId"])
        if "author" not in roles:
            raise self.Refusal("CHANGE_SIGNER_NOT_ON_ROSTER", T.refusal_sentence("CHANGE_SIGNER_NOT_ON_ROSTER"), {"credentialId": session["credentialId"]})
        return dict(session, roles=roles)

    def asker_may_count(self) -> bool:
        if self.asker_counts is not None:
            return self.asker_counts
        charter = self.e.newest_written_policy_charter() or {}
        return charter.get("requesterCountsAsSigner") is not False

    def refuse_a_count(self, body: Any) -> None:
        """assertQuorumNotRequested: a request that sends a number of its own is refused, at every change ceremony."""
        if isinstance(body, dict) and any(key in body for key in ("approvalsRequired", "quorum", "threshold")):
            raise self.Refusal("CHANGE_QUORUM_NOT_YOURS_TO_SET", T.refusal_sentence("CHANGE_QUORUM_NOT_YOURS_TO_SET"))

    def open_change(self, family: str, kind: str, what: str, caller: Dict[str, Any], carry: Callable[[], Any], subject: Any = None) -> Dict[str, Any]:
        change = {"id": uuid4(), "family": family, "kind": kind, "what": what, "state": "waiting", "askedBy": caller["credentialId"], "askedAt": self.e._now_iso(),
                  "approvalsRequired": self.count(), "agreed": [], "digest": "0x" + secrets.token_hex(32), "carry": carry, "subject": subject, "endedAt": None, "withdrawnBy": None}
        self.changes[change["id"]] = change
        return change

    def waiting_change(self, change_id: Any, family: str, not_waiting: str) -> Dict[str, Any]:
        change = self.changes.get(str(change_id))
        if change is None or change["family"] != family or change["state"] != "waiting":
            raise self.Refusal(not_waiting, T.refusal_sentence(not_waiting), {"changeId": str(change_id)})
        return change

    def admit(self, headers: Dict[str, str], change: Dict[str, Any], already: str) -> Dict[str, Any]:
        caller = self.signer(headers)
        if caller["credentialId"] in [a["by"] for a in change["agreed"]]:
            raise self.Refusal(already, T.refusal_sentence(already))
        if caller["credentialId"] == change["askedBy"] and not self.asker_may_count():
            raise self.Refusal("SUBMITTER_MAY_NOT_APPROVE", "Your charter’s answer requires another approver: this change needs an approver who did not ask for it.", {"cause": "charter_answered_no"})
        return caller

    def challenge_of(self, change: Dict[str, Any], credential_id: str, issued: int, purpose: str) -> str:
        return self.e.challenge(purpose, "%s:%s|%s" % (change["digest"], issued, credential_id), issued)

    def options(self, headers: Dict[str, str], change: Dict[str, Any], already: str, purpose: str) -> Tuple[int, Any]:
        caller = self.admit(headers, change, already)
        issued = self.now_ms()
        own = [w for w, row in self.e.passkeys.items() if row["credentialId"] == caller["credentialId"]]
        return 200, {"options": {"challenge": self.challenge_of(change, caller["credentialId"], issued, purpose), "rpId": self.e.rp_id, "timeout": 60000, "userVerification": "required",
                                 "allowCredentials": [{"id": w, "type": "public-key", "transports": ["internal"]} for w in own]}, "issuedAtMs": issued, "digest": change["digest"]}

    # THE MARK OF A PASSKEY'S LAST USE, ROAD BY ROAD, AS THE REFERENCE FILES WRITE IT (the security reading of pull request 38, finding 5). Two of
    # the agreeing roads hold the mark forward: routes/estateacts.ts and routes/inventory.ts refuse STEP_UP_STALE, "challenge already used",
    # where the challenge's moment is not newer than the passkey's last use (`if (issuedAt <= stored.lastAuthAtMs) throw used()`), and write
    # the mark by an update that asks the same. The other three do not, at f4201382: routes/groups.ts (`verifyOwnPasskey`), routes/payees.ts
    # (`…/remove/agree`) and routes/connections.ts (`verifyConnectionSignature`, which routes/estateconnections.ts signs by) hold the moment
    # to the freshness window alone and write `lastAuthAtMs: BigInt(body.issuedAtMs)` whatever stands, so an older challenge that is still
    # fresh is taken and moves the mark BACKWARDS. The double is each road as its file is, and no stricter: the estate's own account of that
    # shape (inventory.ts, at its repair) is that an assertion already used is then no longer refused as used. It is the estate's to repair,
    # and when it does these three join the two. The harness never meets the difference: it asks one challenge for a passkey and answers it
    # before the next is asked (Spec T38, law 5). services/webauthn.ts (`verifyAuthentication`) is not among the reference files.
    MARK_HELD_FORWARD = ("estate.act", "inventory.change")
    MARK_WRITTEN_WHATEVER_STANDS = ("groups.change", "payees.address_removal", "connections.add")

    def agree(self, headers: Dict[str, str], change: Dict[str, Any], body: Any, already: str, purpose: str) -> bool:
        """One agreement, verified and counted; True where it met the count and the change was carried out."""
        caller = self.admit(headers, change, already)
        body = body or {}
        issued = body.get("issuedAtMs")
        if not isinstance(issued, int) or issued <= 0 or not isinstance(body.get("response"), dict):
            raise self.Malformed("issuedAtMs: Required")
        response = body["response"]
        stored = self.e.passkeys.get(str(response.get("id")))
        if not stored or stored["credentialId"] != caller["credentialId"]:
            raise self.Refusal("STEP_UP_INVALID", detail={"cause": "the asserting passkey is not the signing credential"})
        if stored.get("removedAt"):
            raise self.Refusal("PASSKEY_REMOVED", self.passkey_removed_sentence(stored))
        if purpose in self.MARK_HELD_FORWARD and issued <= stored["lastAuthAtMs"]:
            raise self.Refusal("STEP_UP_STALE", detail={"cause": "challenge already used"})
        try:
            stored["signCount"] = PK.verify_assertion(response, self.challenge_of(change, caller["credentialId"], issued, purpose), self.e.origin, self.e.rp_id, stored["publicKey"], stored["signCount"])
        except PK.PasskeyRefused as err:
            raise self.Refusal("STEP_UP_INVALID", detail={"cause": str(err)[:200]})
        stored["lastAuthAtMs"] = issued
        change["agreed"].append({"by": caller["credentialId"], "at": self.e._now_iso()})
        if len(change["agreed"]) < change["approvalsRequired"]:
            return False
        change["carry"]()
        change["state"], change["endedAt"] = "carried_out", self.e._now_iso()
        return True

    def change_view(self, change: Dict[str, Any], said_key: str = "said") -> Dict[str, Any]:
        remaining = max(change["approvalsRequired"] - len(change["agreed"]), 0) if change["state"] == "waiting" else 0
        standing = ("It waits on the agreement of %d more." % remaining) if change["state"] == "waiting" else "It was %s." % change["state"].replace("_", " ")
        view = {"id": change["id"], "kind": change["kind"], "family": change["family"], "state": change["state"], "askedBy": self.name_of(change["askedBy"]), "askedAt": change["askedAt"],
                "approvalsRequired": change["approvalsRequired"], "agreed": [{"by": self.name_of(a["by"]), "at": a["at"]} for a in change["agreed"]], "remaining": remaining,
                "endedAt": change["endedAt"], "withdrawnBy": change["withdrawnBy"]}
        view.update({"said": change["what"], "standing": standing, "asks": change["what"], "what": change["what"]})
        if said_key != "said":
            view["said"] = standing
        return view

    # -- the incoming transfers, in two lists (routes/incomingtransfers.ts; incomingtransfers.ts) ---------------------------------------------------
    def seed_transfers(self) -> None:
        """What the watcher recorded for this estate: by default one arrival of a listed token at the funding wallet, recorded as a transfer in, and one of a token the estate does not list, in Spam by the rule."""
        if self.incoming_seed is None or not self.e.source_account:
            return
        seed, self.incoming_seed = self.incoming_seed, None
        if seed == "none":
            return
        base = {"minedAt": self.e._now_iso(), "network": T.PAYEE_CHAIN, "fromAddress": T.derive_address("the double's sender of an arrival"), "toAddress": self.e.source_account,
                "toWallet": "Funding wallet", "mark": None, "imitation": None, "floor": None}
        self.transfers.append(dict(base, id=uuid4(), txHash="0x" + secrets.token_hex(32), depositId="dep-" + secrets.token_hex(4),
                                   token={"listed": True, "name": T.PAYMENT_ASSET, "contract": T.derive_address("the double's USDC contract")},
                                   amount={"raw": False, "minor": "10000", "decimals": 6, "asset": T.PAYMENT_ASSET}))
        self.transfers.append(dict(base, id=uuid4(), txHash="0x" + secrets.token_hex(32), depositId=None,
                                   token={"listed": False, "name": T.TOKEN_NOT_LISTED, "contract": T.derive_address("the double's token nobody lists")},
                                   amount={"raw": True, "figure": "5000000000000000000", "said": T.RAW_FIGURE_SAID}))

    def list_of(self, row: Dict[str, Any]) -> str:
        if row["mark"] is not None:
            return "spam" if row["mark"]["mark"] == "spam" else "arrived"
        return "arrived" if row["token"]["listed"] else "spam"

    def transfer_view(self, row: Dict[str, Any]) -> Dict[str, Any]:
        where = self.list_of(row)
        if not row["token"]["listed"]:
            says = [UNLISTED_IN_SPAM_SAID] if where == "spam" else ["A person marked it not spam, so it stands in Arrived. It is still in no balance and still valued nowhere, and it is never offered for sending: this estate does not list its token."]
        else:
            says = [TRANSFER_IN_MARKED_SPAM_SAID] if where == "spam" else [RECORDED_AS_TRANSFER_IN_SAID]
        return dict(row, list=where, says=says)

    def spam_count(self) -> Dict[str, Any]:
        count = sum(1 for row in self.transfers if self.list_of(row) == "spam")
        return {"count": count, "more": False, "ceiling": T.SPAM_COUNT_CEILING, "said": "{:,}".format(count)}

    def read_transfers(self, headers: Dict[str, str]) -> Tuple[int, Any]:
        self.e.require_caller(headers, "viewer")
        self.seed_transfers()
        which = (self.e._query.get("list") or ["arrived"])[0]
        if which not in T.INCOMING_LISTS:
            raise self.Malformed("list: Invalid enum value. Expected 'arrived' | 'spam'")
        rows = [self.transfer_view(row) for row in reversed(self.transfers) if self.list_of(row) == which]
        return 200, {"list": which, "rows": rows, "nextCursor": None, "spam": self.spam_count(), "floor": {"known": True, "set": False, "sentence": T.NO_FLOOR_SET_SAID}}

    def mark_transfer(self, headers: Dict[str, str], transfer_id: str, body: Any) -> Tuple[int, Any]:
        caller = self.e.require_caller(headers, "author", mutating=True)
        mark = (body or {}).get("mark")
        if mark not in T.INCOMING_MARKS:
            raise self.Malformed("mark: Invalid enum value. Expected 'spam' | 'not_spam'")
        row = next((r for r in self.transfers if r["id"] == transfer_id), None)
        if row is None:
            raise self.Refusal("INCOMING_TRANSFER_NOT_FOUND", T.refusal_sentence("INCOMING_TRANSFER_NOT_FOUND"))
        into = "spam" if mark == "spam" else "arrived"
        if self.list_of(row) == into:
            return 200, {"row": self.transfer_view(row), "changed": False, "sentence": T.mark_stands_sentence(into), "spam": self.spam_count()}
        row["mark"] = {"mark": mark, "by": caller["displayName"], "at": self.e._now_iso()}
        if not self.mark_not_on_actions:
            self.e.append_trail(T.INCOMING_MARK_KINDS[mark], caller["credentialId"], {"transferId": transfer_id}, subject_id=transfer_id)
        return 200, {"row": self.transfer_view(row), "changed": True, "sentence": T.marked_sentence(mark), "spam": self.spam_count()}

    # -- an approved address removed, under the charter's count (routes/payees.ts; Specs AER360-PAYEE-1, AER360-COUNT-1) -------------------------------
    def address_of(self, address_id: str) -> Dict[str, Any]:
        row = self.e.addresses.get(address_id)
        if row is None:
            raise self.Refusal("ADDRESS_NOT_WHITELISTED", detail={"cause": "no such address"})
        return row

    def removal_answer(self, row: Dict[str, Any], sentence: str, change: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        answer = {"whitelistStatus": row["whitelistStatus"], "removed": row.get("removed") or {"at": None, "by": None}, "runsWaiting": [], "sentence": sentence}
        if change is not None and change["state"] == "waiting":
            answer["removalWaiting"] = {"askedBy": self.name_of(change["askedBy"]), "approvalsRequired": change["approvalsRequired"], "agreed": [self.name_of(a["by"]) for a in change["agreed"]]}
        if change is not None and change["state"] == "carried_out":
            answer["removedByAgreement"] = {"askedBy": self.name_of(change["askedBy"]), "agreed": [self.name_of(a["by"]) for a in change["agreed"]]}
        return answer

    def carry_removal(self, row: Dict[str, Any], change: Optional[Dict[str, Any]], by: str) -> None:
        self.removals.pop(row["id"], None)
        if self.removal_not_recorded:
            return
        # the platform's entry is deactivated and the estate's row follows: proposing the address again starts its approvals from nought
        row.update(whitelistStatus="removed", ceremony=None, platformEntryStatus=None, promotedAt=None,
                   removed={"at": self.e._now_iso(), "by": None if change is not None and change["approvalsRequired"] > 1 else self.name_of(by)})

    def ask_removal(self, headers: Dict[str, str], address_id: str, body: Any) -> Tuple[int, Any]:
        caller = self.e.require_caller(headers, "author", mutating=True)
        self.refuse_a_count(body)
        row = self.address_of(address_id)
        if row["whitelistStatus"] == "removed":
            return 200, self.removal_answer(row, "This address already stands removed from the approved list.")
        if row["whitelistStatus"] != "whitelisted":
            raise self.Refusal("ADDRESS_NOT_REMOVABLE", "Only an address that stands approved can be removed, and this one stands %s." % row["whitelistStatus"])
        if address_id in self.removals:
            change = self.changes[self.removals[address_id]]
            return 200, self.removal_answer(row, "A removal of this address already waits on agreement.", change)
        if self.count() <= 1:
            self.carry_removal(row, None, caller["credentialId"])
            return 200, self.removal_answer(row, "The address is removed from the approved list.")
        change = self.open_change("removal", "payee.address.removal", "the removal of %s from the approved list" % row["address"], caller, lambda: self.carry_removal(row, change, caller["credentialId"]), address_id)
        self.removals[address_id] = change["id"]
        return 200, self.removal_answer(row, "The removal was asked and waits on the agreement of %d people. The address stays approved until they have agreed." % change["approvalsRequired"], change)

    def removal_change(self, address_id: str) -> Dict[str, Any]:
        self.address_of(address_id)
        return self.waiting_change(self.removals.get(address_id), "removal", "ADDRESS_REMOVAL_NOT_WAITING")

    # -- groups of addresses and of wallets (routes/groups.ts; groups.ts) ---------------------------------------------------------------------------
    def group_named(self, groups: Dict[str, Dict[str, Any]], group_id: Any) -> Dict[str, Any]:
        group = groups.get(str(group_id))
        if group is None:
            raise self.Refusal("GROUP_NOT_FOUND", T.refusal_sentence("GROUP_NOT_FOUND"))
        return group

    def not_possible(self, reason: str, sentence: str) -> Any:
        return self.Refusal("GROUP_CHANGE_NOT_POSSIBLE", sentence + " Nothing was changed.", {"reason": reason})

    def wallet_row(self, wallet_id: Any) -> Optional[Dict[str, Any]]:
        return self.e.pressed_wallets.get(str(wallet_id))

    def ask_group_change(self, headers: Dict[str, str], body: Any) -> Tuple[int, Any]:
        caller = self.e.require_caller(headers, "author", mutating=True)
        self.refuse_a_count(body)
        body = body or {}
        kind = body.get("kind")
        if kind not in ("address_group.make", "wallet_group.make", "address_group.end", "wallet_group.end", "address_group.put_address", "address_group.take_address",
                        "wallet_group.put_wallet", "wallet_group.take_wallet", "binding.make", "binding.end"):
            raise self.Malformed("kind: Invalid discriminator value")
        addresses, wallets = self.address_groups, self.wallet_groups
        if kind in ("address_group.make", "wallet_group.make"):
            name = " ".join(str(body.get("name") or "").split())
            groups = addresses if kind.startswith("address") else wallets
            if not name or len(name) > 60:
                raise self.Malformed("name: String must contain at least 1 character(s)")
            if not T.PLAIN_NAME.match(name):
                raise self.not_possible("name_not_plain", "A group’s name is read in every sentence a person agrees to, so it holds only characters a person can see.")
            if any(g["name"] == name for g in groups.values()):
                raise self.not_possible("name_taken", "A group named “%s” already stands on this estate." % name)
            what = "A group of %s named “%s” is made." % ("addresses" if groups is addresses else "wallets", name)
            carry = lambda: groups.__setitem__(new_id, {"id": new_id, "name": name, "members": [], "pays": [], "since": self.e._now_iso()})  # noqa: E731
            new_id = uuid4()
        elif kind in ("address_group.end", "wallet_group.end"):
            groups = addresses if kind.startswith("address") else wallets
            group = self.group_named(groups, body.get("groupId"))
            if self.group_end_refused:
                raise self.not_possible("no_longer_as_asked", "This group cannot be ended as the estate’s record stands.")
            what = "The group “%s” is ended, with its %d member(s)." % (group["name"], len(group["members"]))

            def carry() -> None:
                groups.pop(group["id"], None)
                for other in wallets.values():
                    other["pays"] = [g for g in other["pays"] if g != group["id"]]
        elif kind in ("address_group.put_address", "address_group.take_address"):
            group = self.group_named(addresses, body.get("groupId"))
            row = self.address_of(str(body.get("payeeAddressId")))
            putting = kind.endswith("put_address")
            if putting and row["whitelistStatus"] != "whitelisted":
                raise self.not_possible("address_not_approved", "Only an address that stands approved can be put in a group of addresses, and this one stands %s in the estate’s record." % row["whitelistStatus"])
            if putting == (row["id"] in group["members"]):
                raise self.not_possible("address_already_in_group" if putting else "address_not_in_group", "This address %s the group of addresses “%s”." % ("already stands in" if putting else "does not stand in", group["name"]))
            what = "The address %s is %s the group of addresses “%s”." % (row["address"], "put in" if putting else "taken out of", group["name"])
            carry = (lambda: group["members"].append(row["id"])) if putting else (lambda: group["members"].remove(row["id"]))
        elif kind in ("wallet_group.put_wallet", "wallet_group.take_wallet"):
            group = self.group_named(wallets, body.get("groupId"))
            wallet = self.wallet_row(body.get("walletId"))
            putting = kind.endswith("put_wallet")
            if wallet is None:
                raise self.not_possible("wallet_not_of_the_estate", "A group of wallets holds the estate’s own wallets as its register holds them active, and this is not one.")
            if putting and any(wallet["walletId"] in g["members"] for g in wallets.values()):
                raise self.not_possible("wallet_already_in_a_group", "A wallet stands in one group of wallets or in none.")
            if not putting and wallet["walletId"] not in group["members"]:
                raise self.not_possible("wallet_not_in_group", "This wallet does not stand in the group of wallets “%s”, so there is nothing to take out." % group["name"])
            what = "Wallet %s is %s the group of wallets “%s”." % (wallet["walletNumber"], "put in" if putting else "taken out of", group["name"])
            carry = (lambda: group["members"].append(wallet["walletId"])) if putting else (lambda: group["members"].remove(wallet["walletId"]))
        else:
            group = self.group_named(wallets, body.get("walletGroupId"))
            bound = self.group_named(addresses, body.get("addressGroupId"))
            making = kind == "binding.make"
            if making == (bound["id"] in group["pays"]):
                raise self.not_possible("binding_stands" if making else "binding_not_standing", "The group of wallets “%s” is %s bound to the group of addresses “%s”." % (group["name"], "already" if making else "not", bound["name"]))
            what = "The group of wallets “%s” is %s the group of addresses “%s”." % (group["name"], "bound to" if making else "no longer bound to", bound["name"])
            carry = (lambda: group["pays"].append(bound["id"])) if making else (lambda: group["pays"].remove(bound["id"]))
        if any(c["state"] == "waiting" and c["family"] == "groups" and c["what"] == what for c in self.changes.values()):
            raise self.not_possible("same_change_waits", "The same change was already asked and is waiting on agreement. Agree to it or withdraw it on the Groups page.")
        change = self.open_change("groups", kind, what, caller, carry)
        return 200, self.group_answer(change, False)

    def group_answer(self, change: Dict[str, Any], carried_out: bool) -> Dict[str, Any]:
        view = dict(self.change_view(change), family="approved_lists" if change["kind"].startswith("address_group") else "money_rules", groupIds=[], fingerprint=change["digest"][2:14],
                    runs={"saying": "none", "runs": [], "said": "No approved run is undone by it."}, signedSaid="What your passkey signs: %s." % change["digest"][2:14])
        return {"change": view, "carriedOut": carried_out, "sentence": "The change was carried out." if carried_out else view["standing"]}

    def groups_view(self, headers: Dict[str, str]) -> Tuple[int, Any]:
        self.e.require_caller(headers, "viewer")
        names = lambda groups, ids: [{"id": i, "name": groups[i]["name"]} for i in ids if i in groups]  # noqa: E731
        address_groups = []
        for group in self.address_groups.values():
            members = [{"payeeAddressId": i, "payee": self.e.payees[self.e.addresses[i]["payeeId"]]["displayName"], "chain": self.e.addresses[i]["chain"], "address": self.e.addresses[i]["address"],
                        "whitelistStatus": self.e.addresses[i]["whitelistStatus"], "notPaidSaid": None if self.e.addresses[i]["whitelistStatus"] == "whitelisted" else "It no longer stands approved, so no rule of a group pays it.",
                        "since": group["since"]} for i in group["members"] if i in self.e.addresses]
            address_groups.append({"id": group["id"], "name": group["name"], "members": members, "since": group["since"],
                                   "boundBy": [{"id": w["id"], "name": w["name"]} for w in self.wallet_groups.values() if group["id"] in w["pays"]]})
        wallet_groups = []
        for group in self.wallet_groups.values():
            pays = names(self.address_groups, group["pays"])
            wallet_groups.append({"id": group["id"], "name": group["name"], "since": group["since"], "pays": pays,
                                  "members": [{"walletId": i, "wallet": "wallet %s" % self.e.pressed_wallets[i]["walletNumber"], "since": group["since"]} for i in group["members"] if i in self.e.pressed_wallets],
                                  "paysSaid": ("Its wallets pay only the approved addresses of %s." % ", ".join("“%s”" % p["name"] for p in pays)) if pays else "It is bound to no group of addresses, so its wallets pay nothing."})
        wallets = []
        for wallet in self.e.every_wallet():
            group = next((g for g in self.wallet_groups.values() if wallet["walletId"] in g["members"]), None)
            wallets.append({"walletId": wallet["walletId"], "wallet": "wallet %s" % wallet["walletNumber"], "group": {"id": group["id"], "name": group["name"]} if group else None,
                            "pays": names(self.address_groups, group["pays"]) if group else [], "said": "It stands in a group." if group else "It stands in no group, and pays the estate's whole book."})
        count = {"approvalsRequired": self.count(), "said": "This takes the agreement of %d people, each by their own passkey." % self.count(), "notRead": False}
        waiting = [self.group_answer(c, False)["change"] for c in self.changes.values() if c["family"] == "groups" and c["state"] == "waiting"]
        return 200, {"addressGroups": address_groups, "walletGroups": wallet_groups, "waiting": waiting, "counts": {"approved_lists": dict(count), "money_rules": dict(count)},
                     "wallets": wallets, "addresses": [{"payeeAddressId": a["id"], "payee": self.e.payees[a["payeeId"]]["displayName"], "chain": a["chain"], "address": a["address"]}
                                                       for a in self.e.addresses.values() if a["whitelistStatus"] == "whitelisted"], "heldBy": GROUPS_HELD_BY, "narrowedSaid": None}

    # -- three acts on what an estate holds (routes/estateacts.ts; estateacts.ts) ---------------------------------------------------------------------
    def marks_of(self, wallet: Dict[str, Any]) -> Dict[str, Any]:
        return self.wallet_marks.setdefault(wallet["walletId"], {"labels": [], "archived": None, "names": [
            {"name": wallet["name"], "from": wallet.get("bornAt") or self.e._now_iso(), "until": None, "askedBy": None, "agreed": [], "approvalsRequired": None}]})

    def standing_wallet(self, wallet_id: str) -> Dict[str, Any]:
        wallet = self.wallet_row(wallet_id)
        if wallet is None:
            raise self.Refusal("WALLET_NOT_FOUND", detail={"walletId": wallet_id})
        return wallet

    def acts_answer(self, change: Dict[str, Any], sentence: Optional[str] = None) -> Dict[str, Any]:
        view = self.change_view(change, "acts")
        return {"change": view, "sentence": sentence or view["said"]}

    def acts_count(self, question: str) -> Dict[str, Any]:
        return {"approvalsRequired": self.count(), "question": question, "said": "This takes the agreement of %d people, each by their own passkey. The first press only asks." % self.count()}

    def ask_act(self, headers: Dict[str, str], wallet_id: str, road: str, body: Any) -> Tuple[int, Any]:
        caller = self.e.require_caller(headers, "author", mutating=True)
        self.refuse_a_count(body)
        wallet = self.standing_wallet(wallet_id)
        marks = self.marks_of(wallet)
        body = body or {}
        number = wallet["walletNumber"]
        if any(c["state"] == "waiting" and c["family"] == "acts" and c["subject"] == (wallet_id, road) for c in self.changes.values()):
            raise self.Refusal("ESTATE_CHANGE_ALREADY_WAITING", "A change of this kind is already waiting on agreement, so this press added nothing.")
        if road == "name":
            name = " ".join(str(body.get("name") or "").split())
            if not name:
                raise self.Refusal("WALLET_NAME_REFUSED", "A wallet’s name is asked. Nothing was changed.")
            if name == wallet["name"]:
                raise self.Refusal("WALLET_NAME_REFUSED", "Wallet %s already shows “%s”, so there is nothing to change. Nothing was asked." % (number, name))
            what = "Wallet %s, shown as “%s”, to be renamed “%s”." % (number, wallet["name"], name)

            def carry() -> None:
                now = self.e._now_iso()
                marks["names"][-1]["until"] = now
                marks["names"].append({"name": name, "from": now, "until": None, "askedBy": self.name_of(change["askedBy"]), "approvalsRequired": change["approvalsRequired"],
                                       "agreed": [{"by": self.name_of(a["by"]), "at": a["at"]} for a in change["agreed"]]})
                wallet["name"] = name
            kind = "wallet.name"
        elif road == "labels":
            labels = body.get("labels")
            if not isinstance(labels, list) or not all(isinstance(label, str) for label in labels):
                raise self.Malformed("labels: Expected array")
            if labels == marks["labels"]:
                raise self.Refusal("WALLET_LABELS_REFUSED", "These are the labels this wallet already carries, so there is nothing to change. Nothing was asked.")
            what = "The labels of wallet %s, “%s”, to be changed." % (number, wallet["name"])
            carry = lambda: marks.__setitem__("labels", list(labels))  # noqa: E731
            kind = "wallet.labels"
        elif road == "archive":
            if marks["archived"]:
                raise self.Refusal("WALLET_ARCHIVE_REFUSED", "Wallet %s is archived already. Nothing was changed." % number)
            what = "Wallet %s, “%s”, to be archived." % (number, wallet["name"])
            carry = lambda: marks.__setitem__("archived", {"since": self.e._now_iso(), "askedBy": self.name_of(change["askedBy"]), "agreed": [{"by": self.name_of(a["by"]), "at": a["at"]} for a in change["agreed"]],  # noqa: E731
                                                           "said": "Archived since %s. Asked by %s." % (self.e._now_iso(), self.name_of(change["askedBy"]))})
            kind = "wallet.archive"
        else:
            if not marks["archived"]:
                raise self.Refusal("WALLET_ARCHIVE_REFUSED", "Wallet %s is not archived, so there is nothing to bring back. Nothing was changed." % number)
            if self.return_refused:
                raise self.Refusal("WALLET_ARCHIVE_REFUSED", "Wallet %s cannot be brought back as the estate’s record stands. Nothing was changed." % number)
            what = "Wallet %s, “%s”, to be brought back." % (number, wallet["name"])
            carry = lambda: marks.__setitem__("archived", None)  # noqa: E731
            kind = "wallet.return"
        change = self.open_change("acts", kind, what, caller, carry, (wallet_id, road))
        return 200, self.acts_answer(change)

    def wallet_acts_view(self, headers: Dict[str, str]) -> Tuple[int, Any]:
        self.e.require_caller(headers, "viewer")
        wallets = []
        for wallet in self.e.pressed_wallets.values():
            marks = self.marks_of(wallet)
            waiting = [self.change_view(c, "acts") for c in self.changes.values() if c["family"] == "acts" and c["state"] == "waiting" and isinstance(c["subject"], tuple) and c["subject"][0] == wallet["walletId"]]
            wallets.append({"walletId": wallet["walletId"], "walletNumber": wallet["walletNumber"], "name": wallet["name"], "labels": list(marks["labels"]), "names": [dict(n) for n in marks["names"]],
                            "waiting": waiting, "archived": dict(marks["archived"]) if marks["archived"] else None, "neverArchived": None})
        return 200, {"wallets": wallets, "nameCount": self.acts_count("C12"), "labelsRule": "No rule reads a label.", "archiveCount": self.acts_count("C12B")}

    def archived_sentence(self, wallet: Dict[str, Any]) -> str:
        """`walletArchivedSentence` (estateacts.ts), at a review."""
        since = self.marks_of(wallet)["archived"]["since"]
        return ("Wallet %s, “%s”, is archived since %s, so no payment run can leave it, and this one was not reviewed further. AER 360 itself holds this rule. "
                "It can be brought back on the Wallets page, with Bring back: a person who may prepare or sign that change asks, and it takes the agreement your charter set for "
                "change the money rules." % (wallet["walletNumber"], wallet["name"], since))

    def assert_source_pays(self, wallet_id: Any) -> None:
        """The review's first judgment (services/walletarchive.ts assertSourcePays): the whole review of a run that leaves an archived wallet is refused, in the sentence."""
        wallet = self.wallet_row(wallet_id) if wallet_id not in (None, "") else None
        if wallet is not None and self.marks_of(wallet)["archived"] and not self.archive_not_enforced:
            raise self.Refusal("WALLET_ARCHIVED", self.archived_sentence(wallet), {"walletId": wallet["walletId"], "door": "review"})

    def dress_register(self, rows: List[Dict[str, Any]]) -> None:
        """routes/aer360.ts withArchivedStanding: the register's row of an archived wallet reads keyed false — no form offers it."""
        for row in rows:
            marks = self.wallet_marks.get(row.get("walletId"))
            if marks and marks["archived"]:
                row["keyed"] = False
                row["archived"] = {"since": marks["archived"]["since"]}

    # a passkey removed (group 3): the people and their passkeys, read with no key and no credential's id in the answer
    def passkey_row_id(self, row: Dict[str, Any]) -> str:
        if "rowId" not in row:
            row["rowId"] = uuid4()
            row.setdefault("registeredAt", self.e._now_iso())
        return row["rowId"]

    def passkey_removed_sentence(self, row: Dict[str, Any]) -> str:
        """`passkeyRemovedSentence` (estateacts.ts)."""
        return ("This passkey (“%s”) was removed from this estate on %s, so it signs nothing here: no sign-in, no approval and no signature. Nothing was signed. "
                "A removed passkey is not brought back. To be given a new one, ask a person of your estate who invites people to invite you again." % (row.get("label"), row["removedAt"]))

    def refuse_a_removed_passkey(self, row: Dict[str, Any]) -> None:
        """Where every assertion is verified (services/webauthn.ts verifyAuthentication): a removed passkey is refused before the assertion is looked at."""
        if row.get("removedAt") and not self.removed_passkey_signs:
            raise self.Refusal("PASSKEY_REMOVED", self.passkey_removed_sentence(row))

    def people_passkeys_view(self, headers: Dict[str, str]) -> Tuple[int, Any]:
        caller = self.e.require_caller(headers, "author")
        people: Dict[str, Dict[str, Any]] = {}
        for row in self.e.passkeys.values():
            person = people.setdefault(row["credentialId"], {"person": self.name_of(row["credentialId"]), "yours": row["credentialId"] == caller["credentialId"], "passkeys": []})
            waiting = next((self.change_view(c, "acts") for c in self.changes.values() if c["family"] == "acts" and c["state"] == "waiting" and c["subject"] == ("passkey", self.passkey_row_id(row))), None)
            person["passkeys"].append({"id": self.passkey_row_id(row), "label": row.get("label"), "registeredAt": row["registeredAt"], "lastUsedAt": None, "waiting": waiting,
                                       "removed": {"at": row["removedAt"], "askedBy": "", "agreed": [], "said": "Removed %s." % row["removedAt"]} if row.get("removedAt") else None})
        return 200, {"people": list(people.values()), "count": self.acts_count("C12C")}

    def ask_passkey_removal(self, headers: Dict[str, str], passkey_id: str, body: Any) -> Tuple[int, Any]:
        caller = self.signer(headers)
        self.refuse_a_count(body)
        row = next((r for r in self.e.passkeys.values() if self.passkey_row_id(r) == passkey_id), None)
        if row is None:
            raise self.Refusal("ESTATE_CHANGE_NOT_WAITING", T.refusal_sentence("ESTATE_CHANGE_NOT_WAITING"))
        if row.get("removedAt"):
            raise self.Refusal("PASSKEY_REMOVAL_REFUSED", "The passkey “%s” was removed already. Nothing was changed." % row.get("label"))
        others = [r for r in self.e.passkeys.values() if r["credentialId"] == row["credentialId"] and r is not row and not r.get("removedAt")]
        if not others and "author" in self.e.roles_of(row["credentialId"]):
            raise self.Refusal("PASSKEY_REMOVAL_REFUSED", "This passkey is the last one this person holds, and without it they can sign nothing. A removal never leaves a count of the charter that cannot be met.")

        def carry() -> None:
            row["removedAt"] = self.e._now_iso()
            for session_id in [s for s, session in self.e.sessions.items() if session["credentialId"] == row["credentialId"]]:
                del self.e.sessions[session_id]  # every session of that person in the estate is ended, in the same write
        change = self.open_change("acts", "passkey.remove", "The passkey of %s, “%s”, to be removed." % (self.name_of(row["credentialId"]), row.get("label")), caller, carry, ("passkey", passkey_id))
        return 200, self.acts_answer(change)

    # -- the inventory (routes/inventory.ts; inventory.ts) ---------------------------------------------------------------------------------------
    def ask_inventory_change(self, headers: Dict[str, str], body: Any) -> Tuple[int, Any]:
        caller = self.e.require_caller(headers, "author", mutating=True)
        self.refuse_a_count(body)
        body = body or {}
        kind = body.get("kind")

        def refuse(sentence: str) -> Any:
            return self.Refusal("INVENTORY_CHANGE_REFUSED", sentence + " Nothing was changed.")

        if kind in ("inventory_named", "inventory_name_ended"):
            wallet = self.wallet_row(body.get("walletId"))
            if wallet is None:
                raise refuse("The wallet is the estate’s funding wallet, or no wallet with a key of its own stands under that id: it is never named as inventory.")
            standing = wallet["walletId"] in self.inventory_wallets
            if standing == (kind == "inventory_named"):
                raise refuse("The wallet “%s” is %s named as inventory." % (wallet["name"], "already" if standing else "not"))
            what = "the wallet “%s” %s" % (wallet["name"], "named as inventory" if kind == "inventory_named" else "no longer named as inventory")
            carry = (lambda: self.inventory_wallets.__setitem__(wallet["walletId"], {"namedAt": self.e._now_iso()})) if kind == "inventory_named" else (lambda: self.inventory_wallets.pop(wallet["walletId"], None))
        elif kind in ("provider_mark_put", "provider_mark_taken_off"):
            payee = self.e.payees.get(str(body.get("payeeId")))
            if payee is None:
                raise refuse("No such payee stands in this estate.")
            standing = payee["id"] in self.providers
            if standing == (kind == "provider_mark_put"):
                raise refuse("The payee “%s” %s the mark of a liquidity provider." % (payee["displayName"], "already carries" if standing else "does not carry"))
            what = "the mark of a liquidity provider %s the payee “%s”" % ("put on" if kind == "provider_mark_put" else "taken off", payee["displayName"])
            carry = (lambda: self.providers.__setitem__(payee["id"], {"markedAt": self.e._now_iso()})) if kind == "provider_mark_put" else (lambda: self.providers.pop(payee["id"], None))
        else:
            raise self.Malformed("kind: Invalid discriminator value")
        change = self.open_change("inventory", kind, what, caller, carry)
        return 202, {"change": self.inventory_change_view(change)}

    def inventory_change_view(self, change: Dict[str, Any]) -> Dict[str, Any]:
        return dict(self.change_view(change, "inventory"), family="approved_lists" if change["kind"].startswith("provider") else "money_rules", undoes=None, endedBy=None, askedByYou=False)

    def inventory_view(self, headers: Dict[str, str]) -> Tuple[int, Any]:
        self.e.require_caller(headers, "viewer")
        named = lambda w: {"walletId": w["walletId"], "walletNumber": w["walletNumber"], "name": w["name"], "level": 1, "beneficiary": None}  # noqa: E731
        return 200, {
            "wallets": [dict(named(self.e.pressed_wallets[i]), address=self.e.pressed_wallets[i]["address"], namedAt=row["namedAt"], endedAt=None) for i, row in self.inventory_wallets.items()],
            "providers": [{"payeeId": i, "displayName": self.e.payees[i]["displayName"], "markedAt": row["markedAt"], "takenOffAt": None,
                           "addresses": [{"chain": a["chain"], "address": a["address"], "whitelistStatus": a["whitelistStatus"]} for a in self.e.addresses.values() if a["payeeId"] == i]} for i, row in self.providers.items()],
            "sweepRules": [], "waiting": [self.inventory_change_view(c) for c in self.changes.values() if c["family"] == "inventory" and c["state"] == "waiting"],
            "counts": [{"family": family, "approvalsRequired": self.count(), "notRead": None} for family in ("approved_lists", "money_rules")], "wholeEstate": True,
            "said": {"rules": INVENTORY_RULES_SAID, "nothingMovesByItself": INVENTORY_NOTHING_MOVES_SAID}}

    def inventory_books(self, headers: Dict[str, str]) -> Tuple[int, Any]:
        self.e.require_caller(headers, "viewer")
        wallets = [{"wallet": {"walletId": i, "walletNumber": self.e.pressed_wallets[i]["walletNumber"], "name": self.e.pressed_wallets[i]["name"], "level": 1, "beneficiary": None},
                    "address": self.e.pressed_wallets[i]["address"], "lines": []} for i in self.inventory_wallets]
        return 200, {"wallets": wallets, "wholeEstate": True, "said": {"books": "The books say whose money an inventory wallet holds.", "doNotAdjust": "The books are corrected by an entry, never adjusted.",
                                                                       "rules": INVENTORY_RULES_SAID, "nothingMovesByItself": INVENTORY_NOTHING_MOVES_SAID}}

    def inventory_sentence(self, which: int, what: str, how: str) -> str:
        """`inventoryRuleSentence` (inventory.ts), at a review."""
        return "AER 360 refused this payment by the inventory’s rule %d: %s %s So this payment is refused, and nothing was created. %s" % (which, T.INVENTORY_SENTENCES[which], what, how)

    # -- what a review is judged by beside the charter (services/setgates.ts: the groups' rule and the inventory's four) -----------------------------
    def judge_rows(self, review: Dict[str, Any], source: Dict[str, Any]) -> None:
        payload = review["payload"]
        wallet_id = source.get("walletId")
        wallet = self.wallet_row(wallet_id) if wallet_id else None
        group = next((g for g in self.wallet_groups.values() if wallet is not None and wallet["walletId"] in g["members"]), None)
        refusals: List[Dict[str, Any]] = []
        for out, row in zip(review["resolved"], payload["rows"]):
            address = str(out.get("address") or "")
            provider = next((self.e.payees[a["payeeId"]] for a in self.e.addresses.values() if a["address"].lower() == address.lower() and a["payeeId"] in self.providers), None)
            refusal = None
            if group is not None and not self.group_refusal_missing:
                held = [i for bound in group["pays"] for i in self.address_groups.get(bound, {}).get("members", [])]
                if not any(self.e.addresses[i]["address"].lower() == address.lower() for i in held if i in self.e.addresses):
                    bound_names = [self.address_groups[b]["name"] for b in group["pays"] if b in self.address_groups]
                    refusal = {"code": "WALLET_GROUP_DOES_NOT_HOLD_ADDRESS", "rowIndex": out["index"], "detail": {"reason": "address_outside", "door": "review"},
                               "message": "wallet %s%s" % (wallet["walletNumber"], T.wallet_group_refusal_tail(group["name"], bound_names, address, T.network_name(out.get("chain"))))}
            if refusal is None and not self.inventory_not_enforced:
                inventory = wallet is not None and wallet["walletId"] in self.inventory_wallets
                if provider is not None and not inventory:
                    refusal = {"code": "INVENTORY_RULE_REFUSED", "rowIndex": out["index"], "detail": {"which": "1", "cause": "provider_from_other_wallet", "door": "review"},
                               "message": self.inventory_sentence(1, "This payment pays %s on %s, an address held by the payee “%s”, which carries the mark of a liquidity provider, and it leaves from the wallet this payment leaves from, which is not an inventory wallet." % (
                                   address, out.get("chain"), provider["displayName"]), "To pay it, enter the payment from an inventory wallet.")}
                elif inventory and provider is None:
                    refusal = {"code": "INVENTORY_RULE_REFUSED", "rowIndex": out["index"], "detail": {"which": "2", "cause": "inventory_pays_elsewhere", "door": "review"},
                               "message": self.inventory_sentence(2, "This payment leaves from the inventory wallet “%s” and pays %s on %s, which is not an address of a payee that carries the mark of a liquidity provider." % (
                                   wallet["name"], address, out.get("chain")), "To pay it, enter the payment from a wallet that is not inventory.")}
            if refusal is not None:
                row["refusals"].append(refusal)
                refusals.append(refusal)
        if refusals:
            payload["gates"].append({"gate": "estate_rules", "passed": False, "refusals": refusals, "evidence": "%d payment(s) refused by a rule of this estate's own" % len(refusals)})
            payload["acceptable"] = False
        elif self.removed_address_passes and any(a["whitelistStatus"] == "removed" and a["address"].lower() == str(out.get("address") or "").lower()
                                                   for out in review["resolved"] for a in self.e.addresses.values()):
            # the fault: a removed address judged as one on the approved list — nothing waits and nothing is asked
            payload.get("approval", {}).update(approvalsRequired=0)
        if self.removed_address_counted_approved and not refusals:
            # the same fault where every review states a count: the destination gate says of a removed address what it says of an approved one
            # ("N on the approved list, M one-off", the removed counted among the N), and the run's ordinary count of one is stated all the same
            removed = [out for out in review["resolved"] if any(a["whitelistStatus"] == "removed" and a["address"].lower() == str(out.get("address") or "").lower() for a in self.e.addresses.values())]
            gate = next((g for g in payload["gates"] if g["gate"] == T.DESTINATION_GATE), None)
            if gate is not None and removed and not gate["refusals"]:
                gate["evidence"] = "%d on the approved list, %d one-off" % (sum(1 for out in review["resolved"] if out["standing"] == "whitelisted") + len(removed),
                                                                           sum(1 for out in review["resolved"] if out["isOneOff"]))
            approval = payload.get("approval") or {}
            approval.update(approvalsRequired=max(int(approval.get("approvalsRequired") or 0), 1))

    # -- external wallets, and their proof by a signed message (routes/externalwallets.ts; wire.ts) ------------------------------------------------
    def external_view(self, caller: Dict[str, Any]) -> Dict[str, Any]:
        wallets = []
        for row in self.external.values():
            proof = row.get("proof")
            wallets.append({"id": row["id"], "network": row["network"], "networkName": T.C9_NETWORK_CHOICE, "address": row["address"], "name": row["name"], "addedBy": row["addedBy"], "addedAt": row["addedAt"],
                            "lastReading": None, "nowOwn": None, "proof": dict(proof) if proof else None, "proofAsking": dict(row["asking"]) if row.get("asking") else None, "cannotBeProven": None, "payee": None,
                            "control": ("Control of it was proven on %s (UTC), by a signed message, and the proof was brought by %s. That says the holder of its key signed on that date, and nothing about any later day." % (
                                proof["provenAt"][:10], proof["provenBy"])) if proof else T.EXTERNAL_WALLET_CONTROL_NOT_PROVEN})
        closed = "The register of external wallets is closed on this deployment." if self.external_closed else None
        return {"wallets": wallets, "networks": [{"id": T.PAYEE_CHAIN, "name": T.C9_NETWORK_CHOICE, "addressForm": "0x and forty hexadecimal characters"}], "limit": None if closed else 10,
                "room": None if closed else 10 - len(wallets), "closed": closed, "full": None, "mayChange": "author" in caller["roles"], "mayPropose": "author" in caller["roles"]}

    def standing_external(self, wallet_id: str) -> Dict[str, Any]:
        row = self.external.get(wallet_id)
        if row is None:
            raise self.Refusal("EXTERNAL_WALLET_NOT_FOUND", T.refusal_sentence("EXTERNAL_WALLET_NOT_FOUND"))
        return row

    def external_road(self, method: str, rest: str, headers: Dict[str, str], body: Any) -> Tuple[int, Any]:
        if method == "GET" and rest == "":
            return 200, self.external_view(self.e.require_caller(headers, "viewer"))
        found = re.match(r"^/([^/]+)/movements$", rest)
        if method == "GET" and found:
            self.e.require_caller(headers, "viewer")
            row = self.standing_external(found.group(1))
            view = next(w for w in self.external_view({"roles": []})["wallets"] if w["id"] == row["id"])
            return 200, {"wallet": {k: view[k] for k in ("id", "name", "network", "networkName", "address", "control")}, "statement": EXTERNAL_MOVEMENTS_STATEMENT, "shown": "The coin and the listed tokens of its network.",
                         "sendersSaid": None, "movements": [], "older": None, "nextCursor": None, "readSaid": None, "notRead": ["No round has come to this wallet yet: nothing of it has been read."]}
        caller = self.e.require_caller(headers, "author", mutating=True)
        body = body or {}
        if rest == "":
            if self.external_closed:
                raise self.Refusal("EXTERNAL_WALLETS_REGISTER_CLOSED", T.refusal_sentence("EXTERNAL_WALLETS_REGISTER_CLOSED"))
            name = str(body.get("name") or "")
            if not (1 <= len(name) <= 60):
                raise self.Refusal("EXTERNAL_WALLET_NAME_INVALID", T.refusal_sentence("EXTERNAL_WALLET_NAME_INVALID"))
            if any(r["address"].lower() == str(body.get("address")).lower() and r["network"] == body.get("network") for r in self.external.values()):
                raise self.Refusal("EXTERNAL_WALLET_ALREADY_STANDS", T.refusal_sentence("EXTERNAL_WALLET_ALREADY_STANDS"))
            row = {"id": uuid4(), "network": str(body.get("network")), "address": str(body.get("address")), "name": name, "addedBy": caller["displayName"], "addedAt": self.e._now_iso(), "proof": None, "asking": None}
            self.external[row["id"]] = row
            return 200, self.external_view(caller)
        found = re.match(r"^/([^/]+)/(remove|proof/message|proof)$", rest)
        if not found:
            return 404, None
        row = self.standing_external(found.group(1))
        if found.group(2) == "remove":
            del self.external[row["id"]]
        elif found.group(2) == "proof/message":
            row["asking"] = {"message": "AER 360 asks the holder of %s to sign this message to prove control of it: %s" % (row["address"], secrets.token_hex(16)), "askedAt": self.e._now_iso(),
                             "askedBy": caller["displayName"], "signatureForm": "the wallet's own signature of the message, 65 bytes in hexadecimal"}
        else:
            if not row.get("asking"):
                raise self.Refusal("EXTERNAL_WALLET_PROOF_NOT_ASKED", T.refusal_sentence("EXTERNAL_WALLET_PROOF_NOT_ASKED"))
            signer = T.signer_of_message(row["asking"]["message"], body.get("signature"))
            if signer is None:
                raise self.Refusal("EXTERNAL_WALLET_PROOF_NOT_A_SIGNATURE", T.refusal_sentence("EXTERNAL_WALLET_PROOF_NOT_A_SIGNATURE"))
            if signer.lower() != row["address"].lower() and not self.other_key_proves:
                raise self.Refusal("EXTERNAL_WALLET_PROOF_OTHER_ADDRESS", None if self.other_key_said_plainly else T.external_wallet_other_address_sentence(row["address"], signer))
            row["proof"] = {"provenAt": self.e._now_iso(), "provenBy": caller["displayName"], "message": row["asking"]["message"]}
            row["asking"] = None
        return 200, self.external_view(caller)

    # -- connections: to a provider, and between two estates (routes/connections.ts, routes/estateconnections.ts) ---------------------------------------
    KINDS = [{"id": "exchange", "label": "An exchange", "providerLabel": "Exchange", "instruction": "Supply a key that reads and nothing else.", "whatIsRead": "The balances of the account.",
              "abilities": [{"id": "read_balances", "label": "Read balances"}], "providers": [{"id": "double-exchange", "name": "The double's exchange", "fields": ["key", "secret"]}]}]

    def registry(self) -> Dict[str, Any]:
        """The words open between estates, kept where both estates of the sandbox can reach them: beside the platform the two workspaces share."""
        if not hasattr(self.e.platform, "estate_words"):
            self.e.platform.estate_words = {}
        return self.e.platform.estate_words

    def side_view(self, side: Dict[str, Any]) -> Dict[str, Any]:
        other = side.get("other")
        connected = side["state"] == "connected"
        return {"id": side["id"], "name": side["name"], "side": side["side"], "state": side["state"], "stateLabel": side["state"], "said": "The connection is %s." % side["state"],
                "approvalsRequired": side["approvalsRequired"], "approvalsGiven": len(side["agreed"]), "askedAt": side["askedAt"], "wordOpen": side["side"] == "opened" and other is None and side["state"] == "waiting",
                "otherEstate": other[0].e.workspace["name"] if connected and other else None, "otherEstateReference": ("ref-" + other[0].e.workspace["id"][:8]) if other else None,
                "ownReference": "ref-" + self.e.workspace["id"][:8], "mayBeApproved": other is not None and side["state"] == "waiting", "connectedAt": side.get("connectedAt"), "endedAt": side.get("endedAt"),
                "given": [], "received": []}

    def connections_view(self, headers: Dict[str, str]) -> Tuple[int, Any]:
        self.e.require_caller(headers, "viewer")
        return 200, {"kinds": self.KINDS, "connections": [dict(c) for c in self.connections.values()], "limit": 10, "room": 10 - len(self.connections) - len(self.sides), "closed": None, "full": None,
                     "putForward": [], "betweenEstates": {"connections": [self.side_view(s) for s in self.sides.values()], "ownAddresses": [], "cut": None}}

    def ask_connection(self, headers: Dict[str, str], body: Any) -> Tuple[int, Any]:
        caller = self.e.require_caller(headers, "author", mutating=True)
        self.refuse_a_count(body)
        body = body or {}
        kind = next((k for k in self.KINDS if k["id"] == body.get("kind")), None)
        if kind is None:
            raise self.Refusal("CONNECTION_KIND_UNKNOWN", T.refusal_sentence("CONNECTION_KIND_UNKNOWN"))
        if not any(p["id"] == body.get("providerId") for p in kind["providers"]) and not self.provider_not_refused:
            raise self.Refusal("CONNECTION_PROVIDER_NOT_OFFERED", T.refusal_sentence("CONNECTION_PROVIDER_NOT_OFFERED"))
        row = {"id": uuid4(), "kind": kind["id"], "kindLabel": kind["label"], "providerId": str(body.get("providerId")), "providerName": str(body.get("providerId")), "name": str(body.get("name")),
               "state": "waiting", "stateLabel": "Waiting for approval", "approvalsRequired": self.count(), "approvalsGiven": 0, "askedAt": self.e._now_iso(), "connectedAt": None, "lastReadAt": None,
               "lastReadOutcome": None, "lastReadWords": None, "askedBy": caller["credentialId"]}
        self.connections[row["id"]] = row
        return 200, {"connection": dict(row)}

    def estate_road(self, rest: str, headers: Dict[str, str], body: Any) -> Tuple[int, Any]:
        body = body or {}
        if rest in ("", "/enter"):
            caller = self.e.require_caller(headers, "author", mutating=True)
            self.refuse_a_count(body)
            side = {"id": uuid4(), "name": str(body.get("name")), "side": "opened" if rest == "" else "entered", "state": "waiting", "approvalsRequired": self.count(), "agreed": [], "askedBy": caller["credentialId"],
                    "askedAt": self.e._now_iso(), "other": None, "digest": "0x" + secrets.token_hex(32), "family": "connection", "kind": "estate_connection", "what": "a connection with another estate"}
            if rest == "":
                word = secrets.token_urlsafe(18)
                self.registry()[word] = (self, side)
                self.sides[side["id"]] = side
                return 200, {"connection": self.side_view(side), "word": word, "wordSaid": "This is the word for the other estate. It is shown this once and AER 360 keeps no copy of it."}
            opened = self.registry().pop(str(body.get("word")), None)
            if opened is None or opened[0] is self or opened[1]["state"] != "waiting":
                raise self.Refusal("ESTATE_CONNECTION_WORD_NOT_ACCEPTED", T.refusal_sentence("ESTATE_CONNECTION_WORD_NOT_ACCEPTED"))
            side["other"], opened[1]["other"] = opened, (self, side)
            self.sides[side["id"]] = side
            return 200, {"connection": self.side_view(side)}
        found = re.match(r"^/([^/]+)/(sign/options|sign|end|withdraw)$", rest)
        side = self.sides.get(found.group(1)) if found else None
        if side is None:
            raise self.Refusal("CONNECTION_NOT_FOUND", "No such connection.")
        if found.group(2) == "withdraw":
            self.withdrawals.append("POST /v1/estate-connections%s" % rest)
            self.e.require_caller(headers, "author", mutating=True)
            side["state"] = "withdrawn"
        elif found.group(2) == "end":
            self.e.require_caller(headers, "author", mutating=True)
            for one in [side] + ([side["other"][1]] if side["other"] else []):
                one["state"], one["endedAt"] = "ended", self.e._now_iso()
        else:
            if side["state"] != "waiting" or side["other"] is None:
                raise self.Refusal("CONNECTION_NOT_WAITING", "This estate’s approval is not asked for now. Nothing was approved.")
            change = dict(side, agreed=[{"by": c} for c in side["agreed"]], carry=lambda: None)
            if found.group(2) == "sign/options":
                return self.options(headers, change, "CONNECTION_ALREADY_APPROVED", "connections.add")
            self.agree(headers, change, body, "CONNECTION_ALREADY_APPROVED", "connections.add")
            side["agreed"] = [a["by"] for a in change["agreed"]]
            if len(side["agreed"]) >= side["approvalsRequired"]:
                theirs = side["other"][1]
                side["state"] = "agreed"
                if theirs["state"] == "agreed":
                    for one in (side, theirs):
                        one["state"], one["connectedAt"] = "connected", self.e._now_iso()
        return 200, {"connection": self.side_view(side)}

    # -- the roads, by their paths ----------------------------------------------------------------------------------------------------------------
    def withdrawn(self, method: str, path: str) -> None:
        self.withdrawals.append("%s %s" % (method, path))
        raise self.Refusal("STEP_UP_INVALID", detail={"cause": "a change is withdrawn under the person's own passkey, and no station of the harness withdraws one"})

    def dispatch(self, method: str, path: str, headers: Dict[str, str], body: Any) -> Optional[Tuple[int, Any]]:
        """One request of the roads of 20 December, answered; None where the path is none of them."""
        if "/withdraw" in path and method == "POST" and not path.startswith(T.ESTATE_CONNECTIONS_ROUTE):
            self.withdrawn(method, path)
        route = "%s %s" % (method, path)
        if route == "GET %s" % T.INCOMING_TRANSFERS_ROUTE:
            return self.read_transfers(headers)
        found = re.match(r"^/v1/incoming-transfers/([^/]+)/mark$", path)
        if found and method == "POST":
            return self.mark_transfer(headers, found.group(1), body)
        found = re.match(r"^/v1/payees/addresses/([^/]+)/remove(/agree/options|/agree)?$", path)
        if found and method == "POST":
            if not found.group(2):
                return self.ask_removal(headers, found.group(1), body)
            change = self.removal_change(found.group(1))
            if found.group(2) == "/agree/options":
                return self.options(headers, change, "ADDRESS_REMOVAL_ALREADY_AGREED", "payees.address_removal")
            self.agree(headers, change, body, "ADDRESS_REMOVAL_ALREADY_AGREED", "payees.address_removal")
            row = self.address_of(found.group(1))
            removed = change["state"] == "carried_out"
            answer = self.removal_answer(row, "The removal was agreed and carried out." if removed else "Your agreement is recorded; the removal still waits.", change)
            return 200, dict(answer, whitelistStatus="removed") if removed else answer
        if route == "GET %s" % T.GROUPS_ROUTE:
            return self.groups_view(headers)
        if route == "POST %s" % T.GROUP_CHANGES_ROUTE:
            return self.ask_group_change(headers, body)
        for prefix, family, not_waiting, already, purpose, answer in (
                ("/v1/groups/changes/", "groups", "GROUP_CHANGE_NOT_WAITING", "GROUP_CHANGE_ALREADY_AGREED", "groups.change", lambda c, done: self.group_answer(c, done)),
                ("/v1/estate-changes/", "acts", "ESTATE_CHANGE_NOT_WAITING", "ESTATE_CHANGE_ALREADY_AGREED", "estate.act", lambda c, done: self.acts_answer(c, "The change was carried out." if done else None)),
                ("/v1/inventory/changes/", "inventory", "INVENTORY_CHANGE_NOT_WAITING", "INVENTORY_CHANGE_ALREADY_AGREED", "inventory.change", lambda c, done: {"change": self.inventory_change_view(c)})):
            found = re.match(r"^%s([^/]+)/agree(/options)?$" % re.escape(prefix), path)
            if found and method == "POST":
                change = self.waiting_change(found.group(1), family, not_waiting)
                if found.group(2):
                    return self.options(headers, change, already, purpose)
                return 200, answer(change, self.agree(headers, change, body, already, purpose))
        if route == "GET %s" % T.WALLET_ACTS_ROUTE:
            return self.wallet_acts_view(headers)
        found = re.match(r"^/v1/wallets/([^/]+)/(name|labels|archive|return)$", path)
        if found and method == "POST":
            return self.ask_act(headers, found.group(1), found.group(2), body)
        if route == "GET %s" % T.PEOPLE_PASSKEYS_ROUTE:
            return self.people_passkeys_view(headers)
        found = re.match(r"^/v1/people/passkeys/([^/]+)/remove$", path)
        if found and method == "POST":
            return self.ask_passkey_removal(headers, found.group(1), body)
        if route == "GET %s" % T.INVENTORY_ROUTE:
            return self.inventory_view(headers)
        if route == "GET %s" % T.INVENTORY_BOOKS_ROUTE:
            return self.inventory_books(headers)
        if route == "POST %s" % T.INVENTORY_CHANGES_ROUTE:
            return self.ask_inventory_change(headers, body)
        if path == T.EXTERNAL_WALLETS_ROUTE or path.startswith(T.EXTERNAL_WALLETS_ROUTE + "/"):
            answered = self.external_road(method, path[len(T.EXTERNAL_WALLETS_ROUTE):], headers, body)
            return answered if answered[1] is not None else None
        if route == "GET %s" % T.CONNECTIONS_ROUTE:
            return self.connections_view(headers)
        if route == "POST %s" % T.CONNECTIONS_ROUTE:
            return self.ask_connection(headers, body)
        if method == "POST" and (path == T.ESTATE_CONNECTIONS_ROUTE or path.startswith(T.ESTATE_CONNECTIONS_ROUTE + "/")):
            return self.estate_road(path[len(T.ESTATE_CONNECTIONS_ROUTE):], headers, body)
        return None
