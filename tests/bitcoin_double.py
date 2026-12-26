"""
WHAT TODAY'S AER 360 DOES OF BITCOIN (Spec T32, 14 November 2026; written again by Spec HRW-3, 26 December 2026): the part of the estate double of
tests/test_aer360_double.py that answers the Bitcoin roads and doors, as tests/december_double.py is the part that answers December's.

Until Spec HRW-3 this file stood in for an estate at Spec AER360-BTC-1, where bitcoin was held and never paid, and its words were partly its own, because the
estate's code was not read. No such estate stands any more. This one restates the code of aeredium/AERAccounts at 9d347790 (version 0.203):

  routes/aer360.ts                 GET /v1/aer360/bitcoin and GET /v1/aer360/bitcoin/wallets/:walletId
  services/networks.ts             GET /v1/workspace/networks, with Bitcoin where the charter says that the company holds it
  routes/payees.ts                 the payee door: BITCOIN_NOT_HELD, BITCOIN_TEST_NETWORK_NOT_OFFERED
  services/runroad.ts, setgates.ts a run's review and its creation; services/execution.ts bitcoinChainPreflight, driveBitcoinPayment
  services/csvimport.ts            POST /v1/imports/csv: a row in bitcoin, BITCOIN_HELD_NOT_PAID
  services/onboardingcompiler.ts, onboarding.ts   what C9B and C9C compile to, and what the read-back says beside a Yes

EVERY SENTENCE IT SAYS IS THE ESTATE'S OWN, read from tests/fixtures/aer360-bitcoin-2026-12-26.json, which was made by running that code; none is read from
the harness's tables, so a wrong word there is a word this double does not say. WHAT WAS WALKED FIRST AND WRITTEN SECOND: the stations passed over the estate's
own server, by a company that holds bitcoin and by one that holds none, before this double was written to answer as that server answered.

The dials, each an attribute of `estate.bitcoin` or one of `bitcoin_dials`:
  held            None reads the newest written policy charter, as the estate does; True or False says it outright, for a test that walks no interview
  sats            what the funding wallet holds, in satoshi
  road            "open", "closed" (BITCOIN_SOURCES names fewer than two), "stopped" (the latched refusal) or "met" (the stop as its own caller hears it)
  limited         the caller is past the readings one person may take in a minute, on both roads
  gate_closed     the estate says that its signing gate has closed the Bitcoin road for everybody
  fee_above_scale the network's fee stands above the company's own scale, and the review says so
  blocks_a_press  how many blocks have come between two presses of a sent payment
  review_reads_the_account   version 0.203's own fault: a review asks the newest charter of EITHER interview, which after a Wallet Account is written names no bitcoin
  fault           one departure at a time, for the tests that prove a finding (named beside each `if` below)
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import secrets
from typing import Any, Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
with io.open(os.path.join(HERE, "fixtures", "aer360-bitcoin-2026-12-26.json"), encoding="utf-8") as _handle:
    SAID: Dict[str, Any] = json.load(_handle)

BECH32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
USD_CENTS_PER_BITCOIN = 6_400_000
LATCHED = ("The sources this service reads Bitcoin through did not answer alike on the movements of an address. Their tips stood at 1,002 and 1,002, and the bound "
           "between them is 1 block. The Bitcoin road is stopped: nothing is read on it, and it opens by itself once the sources answer alike again.")
MET = "The two sources this service reads Bitcoin through did not answer alike on the movements of this address: the first says 3 and the second 4."
ROAD_CLOSED = "The Bitcoin road is closed on this deployment: it names fewer than two sources to read this Bitcoin network through (BITCOIN_SOURCES). Nothing was read."
READS_LIMITED = "More Bitcoin readings were asked for than one person may ask for in a minute, which is 20, so this one was not taken. Nothing was read. Ask again in 42 seconds."
SILENT = "The first source did not answer within 15 seconds, so nothing is shown on one source's word."


def checksum_of(text: str) -> str:
    """The six characters BIP-173 ends an address with, for `bc1` and what follows it."""
    human, data = text.split("1", 1)
    polymod = 1
    for value in [ord(c) >> 5 for c in human] + [0] + [ord(c) & 31 for c in human] + [BECH32.index(c) for c in data] + [0] * 6:
        carried = polymod >> 25
        polymod = (polymod & 0x1FFFFFF) << 5 ^ value
        for i, g in enumerate([0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]):
            polymod ^= g if carried >> i & 1 else 0
    polymod ^= 1
    return "".join(BECH32[polymod >> 5 * (5 - i) & 31] for i in range(6))


def address_for_tests(label: str) -> str:
    """A native SegWit address made from a label for the tests alone, its checksum true: no key is behind it, and nothing is ever sent to it."""
    body = "bc1q" + "".join(BECH32[b % 32] for b in hashlib.sha256(label.encode("utf-8")).digest())
    return body + checksum_of(body)


def true_address(address: str) -> bool:
    """An address as the payee door reads one (shared/bitcoin.ts): its form, and its checksum."""
    return re.match(r"^bc1q[%s]{38}$" % BECH32, address) is not None and checksum_of(address[:-6]) == address[-6:]


OWNERS_ADDRESS = address_for_tests("the owner's own wallet")


def named(chain: Any) -> bool:
    return str(chain or "").strip().lower() in ("bitcoin", "bitcoin-testnet")


class BitcoinToday:
    """The estate's Bitcoin roads and doors, held by the estate double as `estate.bitcoin`."""

    def __init__(self, estate: Any, refusal: Any, malformed: Any, held: Optional[bool] = None, sats: int = 0, road: str = "open", limited: bool = False, gate_closed: bool = False,
                 fee_above_scale: bool = False, blocks_a_press: int = 3, review_reads_the_account: bool = False, fault: Optional[str] = None):
        self.estate, self.refusal, self.malformed = estate, refusal, malformed
        self.held, self.sats, self.road, self.limited, self.gate_closed = held, sats, road, limited, gate_closed
        self.fee_above_scale, self.blocks_a_press, self.review_reads_the_account, self.fault = fee_above_scale, blocks_a_press, review_reads_the_account, fault
        self.reads: List[str] = []      # each reading of a wallet taken, by its wallet
        self.sent: List[Dict[str, Any]] = []   # each transaction handed to the network
        self.height = 975000

    # -- the charter ---------------------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def dress(question: Dict[str, Any], catalog_version: int) -> None:
        """questioncatalog.ts: version 21 amended the words beside C9B, and since version 23 a question's further words are its help."""
        if question.get("questionId") == "C9B" and catalog_version >= 21:
            question.update(note=None, help=SAID["question"]["help"])

    def compile(self, charter: Dict[str, Any], latest: Dict[str, Dict[str, Any]]) -> None:
        """onboardingcompiler.ts heldNetworksOfCharter: a Yes writes the three fields whatever the realm; a No, or never asked, writes none."""
        if (latest.get("C9B") or {}).get("choice") != "Yes":
            return
        bands = (latest.get("C9C") or {}).get("scale")
        charter["heldNetworks"] = ["bitcoin-testnet"] if self.fault == "the charter names the test network" else ["bitcoin"]
        charter["recordedHeldNetworks"] = ["bitcoin"]
        charter["bitcoinPayment"] = {"chain": "bitcoin", "feeScale": None if not bands else [
            dict({"max_fee_bps": int(round(float(b["percent"]) * 100))}, **({"below_usd": int(b["belowUsd"])} if b["belowUsd"] else {})) for b in bands]}

    def beside(self, line: Dict[str, Any]) -> List[Dict[str, Any]]:
        """onboarding.ts: the one line that stands beside a Yes at C9B, saying what holding bitcoin means here."""
        if line.get("questionId") != "C9B" or line.get("synthetic") or line.get("spoken") != "Yes" or self.fault == "nothing beside the Yes":
            return []
        spoken = "Bitcoin is held here." if self.fault == "other words beside the Yes" else SAID["readback"]["spoken"]
        return [{"questionId": "C9B_HELD", "prompt": SAID["readback"]["prompt"], "spoken": spoken, "synthetic": True}]

    @staticmethod
    def speak_the_scale(value: Dict[str, Any]) -> str:
        bands = value.get("scale")
        if not bands:
            return SAID["feeScale"]["notSet"]
        typed = [{"belowUsd": "10", "percent": "30"}, {"belowUsd": "250", "percent": "20"}, {"belowUsd": "5000", "percent": "5"}, {"belowUsd": "100000", "percent": "1"},
                 {"belowUsd": "", "percent": "0.1"}]
        return SAID["feeScale"]["spoken"] if bands == typed else "Band 1: %s percent of the amount sent." % bands[0].get("percent")

    def holds(self) -> bool:
        """services/bitcoin/held.ts: the newest written POLICY Interview's charter, and no other."""
        return bool(self.held) if self.held is not None else bool((self.estate.newest_written_policy_charter() or {}).get("heldNetworks"))

    # -- the two reads and the offered networks ----------------------------------------------------------------------------------------------------------
    def wallets(self) -> List[Dict[str, Any]]:
        out = []
        for row in self.estate.register()["wallets"]:
            solana = str(row.get("address") or "")[:2] != "0x"
            address = None if solana else address_for_tests("%s/%s" % (row["walletId"], row["address"]))
            absence = SAID["absence"]["other_curve"] if solana else None
            if self.fault == "a wallet says nothing" and solana:
                absence = None
            if self.fault == "an address of the test network" and address:
                address = "tb1q" + address[4:]
            out.append({"walletId": row["walletId"], "walletNumber": row["walletNumber"], "name": row.get("name"), "address": address, "absence": absence})
        return out

    def list(self, headers: Dict[str, str]) -> Tuple[int, Any]:
        self.estate.require_caller(headers, "viewer")
        nothing = {"held": False, "open": False, "network": None, "networkName": None, "purposeSentence": None, "movingSentence": None, "waitingSentence": None, "wallets": []}
        if self.fault == "the list says neither":
            return 200, {"wallets": []}
        if not self.holds():
            return 200, dict(nothing, wallets=self.wallets()) if self.fault == "none held and an address shown" else nothing
        if self.limited:
            raise self.refusal("BITCOIN_READS_LIMITED", READS_LIMITED, {"limit": 20, "retryAfterSeconds": 42})
        if self.fault == "the row is closed":
            return 200, dict(nothing, held=True, network="bitcoin", networkName="Bitcoin", waitingSentence="No Bitcoin address is shown yet.")
        return 200, {"held": True, "open": True, "network": "bitcoin", "networkName": "Bitcoin", "waitingSentence": None,
                     "purposeSentence": "Bitcoin is held here." if self.fault == "other words of its purpose" else SAID["purpose"],
                     "movingSentence": "Moving bitcoin out is not built yet." if self.fault == "other words of its sending" else SAID["movingRoadsClosed" if self.gate_closed else "moving"],
                     "gateSaid": "both Bitcoin roads of this gateway are closed" if self.gate_closed else None, "wallets": self.wallets()}

    def reading(self, headers: Dict[str, str], wallet_id: str) -> Tuple[int, Any]:
        self.estate.require_caller(headers, "viewer")
        if not self.holds():
            return 200, {"state": "not_held", "walletId": wallet_id, "sentence": "None is held." if self.fault == "other words of holding none" else SAID["notHeldReading"]}
        wallet = next((w for w in self.wallets() if w["walletId"] == wallet_id), None)
        if wallet is None:
            raise self.refusal("WALLET_NOT_FOUND", detail={"walletId": wallet_id}, provenance={"source": "wallets"})
        stop = {"network": "bitcoin", "read": "the movements of an address", "tips": [1002, 1002], "lagBlocks": 1}
        if self.road == "closed":
            raise self.refusal("BITCOIN_ROAD_CLOSED", ROAD_CLOSED, {"network": "bitcoin", "setting": "BITCOIN_SOURCES", "sources": "1"})
        if self.road == "stopped":
            raise self.refusal("BITCOIN_SOURCES_DISAGREE", LATCHED, dict(stop, address=address_for_tests("another estate's wallet")) if self.fault == "the stop names a wallet" else stop)
        if self.road == "met":
            raise self.refusal("BITCOIN_SOURCES_DISAGREE", MET, dict(stop, address=wallet["address"], first=3, second=4))
        if self.limited:
            raise self.refusal("BITCOIN_READS_LIMITED", READS_LIMITED, {"limit": 20, "retryAfterSeconds": 42})
        self.reads.append(wallet_id)
        base = {"walletId": wallet_id, "network": "bitcoin"}
        if wallet["address"] is None:
            return 200, dict(base, state="no_address", sentence=wallet["absence"])
        base["address"] = address_for_tests("another wallet") if self.fault == "a reading of another address" else wallet["address"]
        if self.fault == "a silence":
            return 200, dict(base, state="silent", cause="source_silent", sentence=SILENT)
        if self.fault in ("tips apart", "tips apart in other words"):
            return 200, dict(base, state="silent", cause="tips_apart", sentence=SAID["tipsApart"] if self.fault == "tips apart" else SILENT)
        held = self.sats if str(wallet["walletNumber"]) == "1" else 0
        as_of = {"blockHeight": self.height, "blockHash": "a" * 64, "readAt": self.estate._now_iso(),
                 "sentence": "As of block 975,000 of Bitcoin, as one source holds it." if self.fault == "one source" else SAID["asOf"].replace("975,000", "{:,}".format(self.height))}
        return 200, dict(base, state="read", asOf=as_of, balance={"amountSats": str(held), "said": "%d.%08d BTC" % divmod(held, 10 ** 8)},
                         translated=None if self.fault == "one column alone" else {"currency": "USD", "decimals": 2, "amountBaseMinor": str(held * USD_CENTS_PER_BITCOIN // 10 ** 8), "rateSource": "double",
                                                                                   "rateObservedAt": self.estate._now_iso()},
                         untranslated=None, arriving={"amountSats": "0", "said": "0.00000000 BTC"}, leaving={"amountSats": "0", "said": "0.00000000 BTC"}, movements=[], historyWhole=True)

    def offered(self, chains: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """services/networks.ts withBitcoinWhereHeld: Bitcoin added where the charter says that the company holds it, carrying bitcoin and no other asset."""
        if not self.holds() and self.fault != "Bitcoin offered to a company that holds none":
            return chains
        return chains + [{"id": "bitcoin", "displayName": "Bitcoin", "nativeAsset": "BTC", "family": "bitcoin", "assets": ["BTC"], "decimals": {"BTC": 8}}]

    def dispatch(self, method: str, path: str, headers: Dict[str, str], body: Any) -> Optional[Tuple[int, Any]]:
        if (method, path) == ("GET", "/v1/aer360/bitcoin"):
            return self.list(headers)
        m = re.match(r"^/v1/aer360/bitcoin/wallets/([^/]+)$", path)
        if m and method == "GET":
            return self.reading(headers, m.group(1))
        if (method, path) == ("GET", "/v1/workspace/networks"):
            self.estate.require_caller(headers, "viewer")
            recorded = [str(c) for c in (self.estate.newest_written_policy_charter() or {}).get("recordedChains") or []]
            chains = [{"id": c, "displayName": c, "assets": ["SOL", "USDC"] if c == "solana" else ["ETH", "USDC", "USDT"]} for c in recorded]
            return 200, {"chains": self.offered(chains), "absence": None}
        if (method, path) == ("POST", "/v1/imports/csv"):
            return self.import_csv(headers, body)
        return None

    # -- the doors ------------------------------------------------------------------------------------------------------------------------------------------
    def refuse(self, code: str, door: str) -> Any:
        said = SAID["refusals"][code][door]
        message = "Not yet." if self.fault == "the door says other words" else said["message"]
        code = "BITCOIN_HELD_NOT_PAID" if self.fault == "the door names another code" else code
        return self.refusal(code, message, said.get("detail"), provenance=said.get("provenance"), **({"rowIndex": said["rowIndex"]} if "rowIndex" in said else {}))

    def judge(self, chain: Any, door: str) -> None:
        """shared/bitcoinpay.ts bitcoinPayingDoorRefusal: the test network refused of everybody; the Bitcoin network of a company that holds none."""
        if not named(chain) or self.fault == "every door takes bitcoin":
            return
        if str(chain).strip().lower() != "bitcoin":
            raise self.refuse("BITCOIN_TEST_NETWORK_NOT_OFFERED", "payee")
        if not self.holds():
            raise self.refuse("BITCOIN_NOT_HELD", door)

    def judge_payee(self, body: Any) -> None:
        payee = body if isinstance(body, dict) else {}
        if self.fault == "refused, and written all the same" and named(payee.get("defaultChain")):
            self.estate.hold_payee(str(payee.get("displayName")), str(payee["defaultChain"]), str(payee["addresses"][0]["address"]), "proposed")
        for chain in [payee.get("defaultChain")] + [a.get("chain") for a in (payee.get("addresses") or []) if isinstance(a, dict)]:
            self.judge(chain, "payee")

    def import_csv(self, headers: Dict[str, str], body: Any) -> Tuple[int, Any]:
        self.estate.require_caller(headers, "author", mutating=True)
        if not isinstance(body, dict) or not body.get("filename") or not isinstance(body.get("content"), str):
            raise self.malformed("filename, content: Required")
        rows = []
        for index, raw in enumerate(csv.DictReader(io.StringIO(body["content"]))):
            refused = named(raw.get("chain")) and self.fault != "the import takes the row"
            rows.append({"index": index, "raw": dict(raw), "parsed": None if refused else {"asset": raw.get("asset")}, "refusals": [SAID["refusals"]["BITCOIN_HELD_NOT_PAID"]["import"]] if refused else []})
        bad = sum(1 for r in rows if r["refusals"])
        return 201, {"importId": "import-" + secrets.token_hex(6), "filename": body["filename"], "runReference": None, "columns": [], "rows": rows, "validRows": len(rows) - bad, "invalidRows": bad}

    # -- a run in bitcoin -------------------------------------------------------------------------------------------------------------------------------------
    def review_or_create(self, headers: Dict[str, str], body: Any, create: bool) -> Optional[Tuple[int, Any]]:
        """A run whose rows are in bitcoin, reviewed and created here; None for every other run, which the estate double takes as it did."""
        pays = [p for p in ((body or {}).get("pays") or []) if isinstance(p, dict)] if isinstance(body, dict) else []
        if not any(named(p.get("chain")) for p in pays):
            return None
        caller = self.estate.require_caller(headers, "author", mutating=True)
        if self.fault == "refused, and written all the same":
            self.stand(caller, {"reference": "written all the same", "idempotencyKey": secrets.token_hex(8)}, pays[0], {"payeeId": None, "address": (pays[0].get("oneOff") or {}).get("address")}, None, None)
        for p in pays:
            self.judge(p.get("chain"), "creation" if create else "review")
        review = self.review(pays[0], body.get("duplicatesAcknowledged") is True)
        if not create:
            return 200, dict(review, wallet=None)
        refusals = [r for g in review["gates"] if not g["passed"] for r in g["refusals"]]  # payoutsets.ts createSet: an acknowledged warning stays on a gate that passed
        if refusals:
            raise self.refusal(refusals[0]["code"], refusals[0]["message"], refusals[0].get("detail"))
        found = self.estate.addresses[pays[0]["payeeAddressId"]]
        written = self.stand(caller, body, pays[0], found, self.estate.payees[found["payeeId"]]["displayName"], review)
        return 201, {"set": self.estate.set_view(written, caller), "alreadyExisted": False, "review": review, "wallet": None}

    def stand(self, caller: Dict[str, Any], body: Dict[str, Any], row: Dict[str, Any], found: Dict[str, Any], name: Optional[str], review: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """A run of one payment in bitcoin written into the register, as services/payoutsets.ts writes one."""
        set_id = "set-" + secrets.token_hex(6)
        value = review["rows"][0]["value"] if review else {"amountUsdMinor": "0"}
        cents = value["amountUsdMinor"]
        instruction = {"id": "ins-" + secrets.token_hex(6), "setId": set_id, "sequence": 0, "payeeId": found["payeeId"], "payeeName": name, "chain": "bitcoin",
                       "address": found["address"], "isOneOff": False, "asset": "BTC", "amountMinor": str(row["amountMinor"]), "invoiceRef": row.get("invoiceRef"), "memo": None, "glCode": None,
                       "status": "queued", "clientRequestId": "req-" + secrets.token_hex(4), "txHash": None, "failureReason": None, "holdId": None, "heldReason": None, "heldWaitSentence": None,
                       "entryValue": value, "executionValue": None, "gasValue": None, "feeAccrual": None, "lockedValue": None}
        self.estate.sets[set_id] = {"id": set_id, "reference": "S-" + str(body["reference"]), "realm": "sandbox", "idempotencyKey": body["idempotencyKey"], "status": "draft", "sourceAccount": self.estate.source_account,
                                    "walletId": None, "sourceCurve": "secp256k1", "authorCredentialId": caller["credentialId"], "setDigest": "0x" + secrets.token_hex(32), "aggregateBaseMinor": cents,
                                    "aggregateUsdMinor": cents, "approvalsRequired": 0, "bandThresholdBaseMinor": "0", "createdAt": self.estate._run_stamp(), "submittedAt": None, "approvedAt": None,
                                    "executedAt": None, "instructions": [instruction], "review": review}
        self.estate.approvals[set_id] = []
        return self.estate.sets[set_id]

    def review(self, row: Dict[str, Any], acknowledged: bool) -> Dict[str, Any]:
        """The gates of a run of one payment in bitcoin: the whitelist's, the chain's own (bitcoinChainPreflight) and the duplicate screen."""
        sats = int(row.get("amountMinor") or 0)
        found = self.estate.addresses.get(row.get("payeeAddressId") or "")
        listed = [a for a in self.estate.addresses.values() if a["chain"] == "bitcoin" and a["whitelistStatus"] == "whitelisted"]
        not_built = SAID["refusals"]["BITCOIN_PAYMENT_NOT_BUILT"]
        door: List[Dict[str, Any]] = []
        chain: List[Dict[str, Any]] = []
        evidence = "nothing to price"
        fee = 282 if self.fee_above_scale else 141
        if self.review_reads_the_account and (self.estate.newest_written_charter() or {}).get("interviewType") != "policy":
            door = [dict(SAID["refusals"]["BITCOIN_NOT_HELD"]["review"])]   # version 0.203, services/setgates.ts:850
        elif found is None or found["whitelistStatus"] != "whitelisted":
            chain = [dict(not_built["payee_not_whitelisted" if listed else "no_whitelisted_payee"])]
        elif sats + fee > self.sats:
            figures = {"heldSats": str(self.sats), "neededSats": str(sats + fee), "amountSats": str(sats), "feeSats": str(fee)}
            message = "Payment 1: This wallet holds {:,} satoshi of confirmed bitcoin, and this payment needs {:,} satoshi: {:,} satoshi to the payee and {:,} satoshi of network fee.".format(
                self.sats, sats + fee, sats, fee) + str(not_built["coin_insufficient"]["message"]).split("of network fee.", 1)[1]
            chain = [dict(not_built["coin_insufficient"], message=message, detail=dict(not_built["coin_insufficient"]["detail"], **figures))]
        else:
            evidence = "bitcoin: " + (SAID["feeOf400AboveTheScale"] if self.fee_above_scale else SAID["feeOf470"])
            if self.fault == "the review says no fee":
                evidence = "bitcoin: planned"
        # setgates.ts duplicateScreen, as the estate double holds it for every other payment: the same payee, amount and reference in a run made before
        name = self.estate.payees[found["payeeId"]]["displayName"] if found else None
        gate = self.estate.duplicate_screen([{"index": 0, "address": found["address"], "chain": "bitcoin", "asset": "BTC", "amountMinor": sats, "invoiceRef": row.get("invoiceRef"), "payeeName": name,
                                              "refusals": []}] if found else [], acknowledged)
        cents = str(sats * USD_CENTS_PER_BITCOIN // 10 ** 8)
        value = {"asset": "BTC", "assetDecimals": 8, "amountAssetMinor": str(sats), "baseCurrency": "USD", "baseDecimals": 2, "amountBaseMinor": cents, "amountUsdMinor": cents,
                 "rate": {"source": "double", "base": "BTC", "quote": "USD", "rateE8": str(USD_CENTS_PER_BITCOIN * 10 ** 6), "observedAt": self.estate._now_iso()}, "kind": "entry"}
        gates = [{"gate": "whitelist_or_one_off", "passed": not door, "refusals": door, "evidence": "1 on the approved list, 0 one-off"},
                 {"gate": "gas_preflight", "passed": not chain, "refusals": chain, "evidence": evidence},
                 gate]
        return {"rows": [{"index": 0, "payeeName": name, "chain": "bitcoin", "address": (found or {}).get("address") or ((row.get("oneOff") or {}).get("address")), "isOneOff": found is None, "asset": "BTC",
                          "amountMinor": str(sats), "value": value, "refusals": door + chain}], "gates": gates, "aggregate": value, "acceptable": all(g["passed"] for g in gates), "acknowledgeable": list(gate["refusals"]),
                "approval": {"approvalsRequired": 0}}

    def drive(self, caller: Dict[str, Any], instruction: Dict[str, Any]) -> None:
        """driveBitcoinPayment: signed, handed to the network and standing there; read again at each press, never sent again; paid at six blocks deep."""
        estate, trail = self.estate, self.estate.append_trail
        if instruction["status"] == "queued":
            trail("instruction.signing", caller["credentialId"], {"payloadKind": "transaction", "road": "gas" if self.fault == "signed on another road" else "bitcoin", "input": 1, "of": 1}, subject_id=instruction["id"])
            txid = secrets.token_hex(32)
            self.sent.append({"txid": txid, "sats": int(instruction["amountMinor"]), "to": instruction["address"], "depth": 0})
            self.sats -= int(instruction["amountMinor"]) + 141
            instruction.update(status="broadcasting", txHash=txid, failureReason="Sent." if self.fault == "the run does not say where it stands" else SAID["standing"]["sent"].replace("<txid>", txid))
            if self.fault != "no broadcast on the trail":
                trail("instruction.broadcasting", caller["credentialId"], {"txid": txid, "payloadKind": "transaction", "road": "bitcoin", "feeSats": "141"}, subject_id=instruction["id"])
            return
        sent = next(s for s in self.sent if s["txid"] == instruction["txHash"])
        sent["depth"] += self.blocks_a_press
        self.height += self.blocks_a_press
        if self.fault == "sent again as another transaction":
            sent["txid"] = instruction["txHash"] = secrets.token_hex(32)
        if self.fault == "the run does not say where it stands":
            return
        if sent["depth"] < 6:
            if sent["depth"]:
                instruction["failureReason"] = "The Bitcoin transaction %s is in block %s, %d blocks deep. This estate calls a Bitcoin payment paid at 6 blocks deep." % (sent["txid"], "{:,}".format(self.height), sent["depth"])
            return
        instruction.update(status="confirmed", failureReason=None)
        trail("instruction.confirmed", caller["credentialId"], {"txHash": sent["txid"], "payloadKind": "transaction", "road": "bitcoin", "blockHeight": str(self.height - sent["depth"] + 1),
                                                                "depth": "2" if self.fault == "called paid too soon" else str(sent["depth"]), "paidAtDepth": "6", "feeSats": "141", "feeAsset": "BTC"}, subject_id=instruction["id"])
