#!/usr/bin/env python3
"""
IS THE HARNESS OUT OF DATE? (Spec HRW-3, 26 December 2026.)

The owner, 26 December 2026: "All that is out of date needs to be verified to be sure that it is not out of date, and if it is out of date, you
need to bring it up to date. Do it now."

Both legs of the estate harness are taught from AER 360's own code: the questions the book answers, the words the browser leg reads and presses,
the roads both legs ask, the sentences a refusal is held to, the words of the Actions page and the sentences of the Client Manual. AER 360 moves
nearly every day, and until this file nothing said that the harness had not: Harness Real World stood on October's pages for eleven weeks, its own
tests green the whole time, because its double stood on October's pages with it. This file holds every one of those facts against a checkout of
AER 360 and says, by name, each that has moved.

    python3 aer360_out_of_date.py --estate <a checkout of aeredium/AERAccounts>

It reads files and nothing else: no network, no estate, no key, no money. It exits 0 where nothing moved and no page has changed since it was last
walked; 1 where a fact moved (each named, with where the word stands now); 3 where every fact stands and a page has changed since it was walked, so
that a walk is owed; and 2 where the folder is no checkout of AER 360. `--where` prints, for every word held, the file and the line it stands at in
that checkout, which is why aer360_screens.py names the file each word was read from and no line: a line is out of date at the next merge, and a
file is held here.

WHAT IT DOES NOT SAY. A word that still stands in its file is not a page that is still walked the same way: of the eleven weeks' drift this spec
repaired, most kept its words — a network typed became a network chosen, under the same label. So each page of the browser leg is held by git's own
id of its file as well, at the commit a walk last passed over (aer360_screens.WALKED_PAGES), and a page that has changed is named. This is the
reading of a minute, before a run or after a merge of AER 360's; the proof stays the walk. A word the estate composes from its own records cannot
be held to a file, and the count of those is said.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import io
import os
import re
import sys
from typing import Any, Dict, Iterator, List, NamedTuple, Optional, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aer360_actions as AC  # noqa: E402  the reading of the estate's table of actions
import aer360_answers as A  # noqa: E402  the book: the questions, by id, kind and whether each is compulsory
import aer360_harness as E  # noqa: E402  the API leg, for the roads and the codes it holds
import aer360_screens as S  # noqa: E402  the browser leg's words
import aer360_tables as T  # noqa: E402  the tables both legs read

HERE = os.path.dirname(os.path.abspath(__file__))
# How aer360_screens.py names a file of the estate, and where it stands.
FOLDERS = {"web": "apps/web/src", "shared": "packages/shared/src", "server": "apps/server/src"}
CATALOG = "apps/server/src/services/questioncatalog.ts"
REFUSALS = "packages/shared/src/refusals.ts"
ACTIONS = "packages/shared/src/actions.ts"
MANUAL = "apps/server/src/library/articles/manual"
ROUTES = "apps/server/src/routes"
NAMED_FILE = re.compile(r"\b(web|shared|server)/([\w./-]+\.(?:tsx?|md))")
COMPOSED = "composed"  # the word beside a pin the estate puts together from its own records: said, counted, and held by the walk alone
LITERAL = re.compile(r"'((?:[^'\\]|\\.)*)'")


class Moved(NamedTuple):
    """One fact of the harness that the checkout does not carry any more."""

    part: str
    what: str
    said: str


class Read(NamedTuple):
    """What one part read: a sentence of what was held, each fact that moved, and each page that changed since it was walked."""

    said: str
    moved: List[Moved]
    changed: Tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# Reading the estate's files.
# ---------------------------------------------------------------------------
def flat(text: str) -> str:
    return " ".join(text.split())


def live(path: str, text: str) -> str:
    """A file's text as the estate runs it: its comments left out, a sentence broken over several strings read as one. The manual is read whole."""
    if path.endswith(".md"):
        return text
    text = re.sub(r"\{?/\*.*?\*/\}?", " ", text, flags=re.S)
    text = "\n".join("" if line.strip().startswith("//") else line for line in text.split("\n"))
    return re.sub(r"(['\"`])\s*\+\s*(['\"`])", "", text)


class Estate:
    """A checkout of AER 360: its files, each read once."""

    def __init__(self, root: str):
        self.root = root
        self._live: Dict[str, Optional[str]] = {}
        self._all: Optional[Dict[str, str]] = None

    def raw(self, path: str) -> Optional[str]:
        try:
            with io.open(os.path.join(self.root, *path.split("/")), "r", encoding="utf-8") as handle:
                return handle.read()
        except (OSError, UnicodeError):
            return None

    def words(self, path: str) -> Optional[str]:
        """The file's live text on one line, or None where there is no such file."""
        if path not in self._live:
            text = self.raw(path)
            self._live[path] = None if text is None else flat(live(path, text))
        return self._live[path]

    def everywhere(self) -> Dict[str, str]:
        """Every file of the pages, the shared words and the server, tests and frozen catalogs left out: where a word that moved is looked for."""
        if self._all is None:
            self._all = {}
            for folder in FOLDERS.values():
                for at, folders, names in os.walk(os.path.join(self.root, *folder.split("/"))):
                    folders[:] = sorted(f for f in folders if f not in ("node_modules", "dist", "test", "testing", "__snapshots__"))
                    for name in sorted(names):
                        if name.endswith((".ts", ".tsx", ".md")) and ".test." not in name and not re.match(r"questioncatalog\.v\d+\.ts$", name):
                            path = os.path.relpath(os.path.join(at, name), self.root).replace(os.sep, "/")
                            self._all[path] = self.words(path) or ""
        return self._all

    def line_of(self, path: str, word: str) -> Optional[int]:
        """The line a word stands at, read from the file as it is written: its first words, where the estate breaks it over lines."""
        text = self.raw(path) or ""
        start = word.split("%s")[0]
        for size in (len(start), 40, 20):
            for number, line in enumerate(text.split("\n"), 1):
                bare = line.strip()
                if start[:size] and start[:size] in line and not bare.startswith(("*", "/*", "//", "{/*")):
                    return number
        return None


# ---------------------------------------------------------------------------
# 1. The questions.
# ---------------------------------------------------------------------------
_QUESTION = re.compile(r"^    questionId: (?:'([A-Z0-9]+)'|([A-Z_]+)), part: .*?, kind: '([a-z_]+)'(.*)$", re.M)


def questions_of(estate: Estate) -> Optional[Dict[str, Tuple[str, bool]]]:
    """Every question of the two interviews as the estate's catalogue writes it, id → (kind, compulsory); an id written as a constant is read where the constant is."""
    text = estate.raw(CATALOG)
    if text is None:
        return None
    out: Dict[str, Tuple[str, bool]] = {}
    for literal, constant, kind, rest in _QUESTION.findall(text):
        qid = literal
        if constant:
            home = re.compile(r"\b%s\s*=\s*'([^']+)'" % re.escape(constant))
            found = home.search(text) or next((m for m in (home.search(estate.raw(p) or "") for p in _homes_of(estate, constant)) if m), None)
            if not found:
                continue
            qid = found.group(1)
        out[qid] = (kind, "required: true" in rest)
    return out


def _homes_of(estate: Estate, constant: str) -> Iterator[str]:
    for path, words in estate.everywhere().items():
        if constant in words and not path.startswith(FOLDERS["web"]):
            yield path


def the_questions(estate: Estate) -> Read:
    text = estate.raw(CATALOG) or ""
    version = re.search(r"^export const CATALOG_VERSION = (\d+);", text, re.M)
    if not version:
        return Read("the questions: %s states no CATALOG_VERSION" % CATALOG, [Moved("questions", "the version of the questions", "the catalogue states none")])
    serves = int(version.group(1))
    held = {q.id: (q.kind, bool(q.required)) for q in list(A.POLICY_CATALOG) + list(A.ACCOUNT_CATALOG)}
    asked = questions_of(estate) or {}
    moved: List[Moved] = []
    for qid, (kind, required) in asked.items():
        if qid not in held:
            moved.append(Moved("questions", qid, "the estate asks it (%s) and the book has no answer for it" % kind))
        elif held[qid] != (kind, required):
            moved.append(Moved("questions", qid, "the estate asks it as %s and the book answers %s" % (_asked_as(kind, required), _asked_as(*held[qid]))))
    for qid in held:
        if qid not in asked:
            moved.append(Moved("questions", qid, "the book answers it and the estate's catalogue does not ask it"))
    said = "the questions: the estate asks version %d and the book answers version %d; %d questions held by id, kind and whether each is compulsory" % (serves, A.CATALOG_VERSION_ANSWERED, len(asked))
    if serves != A.CATALOG_VERSION_ANSWERED:
        since = [one for one in A.CATALOG_SINCE if one["version"] <= serves]
        walked = bool(since) and [one["version"] for one in since] == list(range(A.CATALOG_VERSION_ANSWERED + 1, serves + 1))
        titles = re.findall(r"─── VERSION (\d+): (.*?) ─+", text)
        later = "; ".join("version %s, %s" % (n, title.strip().lower()) for n, title in titles if int(n) > A.CATALOG_VERSION_ANSWERED) or "read its own header in %s" % CATALOG
        if walked and not moved:
            said += "".join("; version %d was read and walked before it shipped, and changes %s" % (one["version"], one["changes"]) for one in since)
        else:
            moved.insert(0, Moved("questions", "the version of the questions", "the estate asks version %d and the book answers version %d: %s" % (serves, A.CATALOG_VERSION_ANSWERED, later)))
    return Read(said, moved)


def _asked_as(kind: str, required: bool) -> str:
    return "%s, %s" % (kind, "compulsory" if required else "not compulsory")


# ---------------------------------------------------------------------------
# 2. The words of the pages.
# ---------------------------------------------------------------------------
class Pin(NamedTuple):
    """One word of aer360_screens.py: its name, the word, the files its own line says it was read from, and whether that line says the estate composes it."""

    name: str
    word: Any
    files: Tuple[str, ...]
    composed: bool


def pins(source: Optional[str] = None, module: Any = S) -> List[Pin]:
    """Every constant of the browser leg's table, with the files named on the constant's own lines."""
    path = source or os.path.join(HERE, "aer360_screens.py")
    with io.open(path, "r", encoding="utf-8") as handle:
        text = handle.read()
    lines = text.split("\n")
    out: List[Pin] = []
    for node in ast.parse(text).body:
        target = node.targets[0] if isinstance(node, ast.Assign) else node.target if isinstance(node, ast.AnnAssign) else None
        name = getattr(target, "id", "")
        if not name.isupper():
            continue
        beside = " ".join(line.split("  # ", 1)[1] for line in lines[node.lineno - 1:node.end_lineno] if "  # " in line)
        files = tuple(dict.fromkeys("%s/%s" % (FOLDERS[where], rest) for where, rest in NAMED_FILE.findall(beside)))
        out.append(Pin(name, getattr(module, name), files, COMPOSED in beside))
    return out


def words_of(name: str, value: Any) -> Iterator[Tuple[str, str]]:
    """The strings of a pin, each under a name of its own."""
    if isinstance(value, str):
        yield name, value
    elif isinstance(value, dict):
        for key, inner in value.items():
            yield from words_of("%s.%s" % (name, key), inner)
    elif isinstance(value, (tuple, list)):
        for index, inner in enumerate(value):
            yield from words_of("%s[%d]" % (name, index), inner)


def stands_in(word: str, text: Optional[str]) -> bool:
    """Whether a word stands in a file's live text; `%s` is where the estate writes a value of its own, a route's `:id` among them."""
    if text is None:
        return False
    if "%s" not in word:
        return flat(word) in text
    pattern = r"(?:\$\{[^}]*\}|\{[^}]*\}|:\w+|[^'\"`]*?)".join(re.escape(part) for part in flat(word).split("%s"))
    return re.search(pattern, text) is not None


def the_words(estate: Estate, where: Optional[List[str]] = None) -> Read:
    moved: List[Moved] = []
    held = composed = 0
    for pin in pins():
        if pin.composed or not pin.files:
            composed += sum(1 for _ in words_of(pin.name, pin.word)) if pin.composed else 0
            continue
        for name, word in words_of(pin.name, pin.word):
            if name.endswith((".key", ".kind")):  # a field's own name on the wire, not a word of the page
                continue
            held += 1
            found = [f for f in pin.files if stands_in(word, estate.words(f))]
            if found:
                if where is not None:
                    where.append("%s — %s:%s" % (name, found[0], estate.line_of(found[0], word) or "?"))
                continue
            now = [f for f, text in estate.everywhere().items() if stands_in(word, text)][:3]
            moved.append(Moved("words", name, "%r is not in %s any more%s" % (word, " nor ".join(pin.files), ("; it stands in %s" % ", ".join(now)) if now else " and stands nowhere in the estate")))
    return Read("the pages' words: %d held against the file each was read in; %d composed by the estate from its own records, which the walk alone holds" % (held, composed), moved)


def git_id(raw: bytes) -> str:
    """git's own id of a file's bytes, as `git hash-object` gives it."""
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def the_pages(estate: Estate) -> Read:
    changed = []
    for page, walked in sorted(S.WALKED_PAGES.items()):
        path = os.path.join(estate.root, *("%s/%s" % (FOLDERS["web"], page)).split("/"))
        try:
            with io.open(path, "rb") as handle:
                now = git_id(handle.read())
        except OSError:
            now = "gone"
        if now not in (walked if isinstance(walked, tuple) else (walked,)):
            changed.append("%s%s" % (page, " (gone)" if now == "gone" else ""))
    return Read("the pages: %d of the %d the browser leg goes through stand as they stood when they were last walked, at %s" % (
        len(S.WALKED_PAGES) - len(changed), len(S.WALKED_PAGES), S.SOURCE), [], tuple(changed))


# ---------------------------------------------------------------------------
# 3. The roads.
# ---------------------------------------------------------------------------
def roads() -> Dict[str, str]:
    """Every road of the estate that a constant of either leg names, by the constant's name."""
    out: Dict[str, str] = {}
    for prefix, module in (("aer360_tables", T), ("aer360_harness", E), ("aer360_screens", S)):
        for name, value in sorted(vars(module).items()):
            if name.isupper() and "ROUTE" in name and isinstance(value, str) and value.startswith("/v1/"):
                out["%s.%s" % (prefix, name)] = value
    return out


def road_stands(estate: Estate, road: str) -> bool:
    """
    Whether the estate registers a road, in one of the three ways its code writes one: whole ('/v1/payees/addresses/:id/remove'); as the act a passkey signs,
    whose first half is the act's own road and "/options" (one helper registers both); or by a last piece the file lists apart ('/v1/export/:register' beside
    'audit', `/v1/wallets/:walletId/${word}` beside 'return').
    """
    pieces = [re.escape(part) for part in road.split("%s")]
    before, _, last = road.rpartition("/")
    for path, text in estate.everywhere().items():
        if not path.startswith(ROUTES + "/"):
            continue
        if re.search(r"['\"`]" + r":\w+".join(pieces) + r"['\"`]", text):
            return True
        if last == "options" and re.search(r"\bpath: ['\"`]" + r":\w+".join(re.escape(part) for part in before.split("%s")) + r"['\"`]", text):
            return True
        if last != "%s" and "'%s'" % last in text and re.search(r"['\"`]" + r":\w+".join(re.escape(part) for part in before.split("%s")) + r"/(?::\w+|\$\{\w+\})['\"`]", text):
            return True
    return False


def the_roads(estate: Estate) -> Read:
    moved: List[Moved] = []
    held = 0
    for name, road in roads().items():
        if road.startswith("/v1/admin/"):  # the access platform's own door, in another repository
            continue
        held += 1
        if not road_stands(estate, road):
            moved.append(Moved("roads", name, "%s is registered nowhere under %s" % (road, ROUTES)))
    return Read("the roads: %d held against the estate's own register of them" % held, moved)


# ---------------------------------------------------------------------------
# 4. The refusals' sentences, and 5. the words of the Actions page.
# ---------------------------------------------------------------------------
def sentence_in(text: str, code: str) -> Optional[str]:
    """A code's own sentence in a refusals.ts, as aer360_tables.refusal_sentence reads the record's."""
    start = text.find("export const REFUSAL_MESSAGES")
    found = re.search(r"\n  %s:((?:\s*'(?:[^'\\]|\\.)*'\s*\+?)+)," % re.escape(code), text[start:]) if start >= 0 else None
    return "".join(LITERAL.findall(found.group(1))).replace("\\'", "'") if found else None


def the_refusals(estate: Estate) -> Read:
    text = estate.raw(REFUSALS) or ""
    codes = sorted({value for module in (T, E, S) for name, value in vars(module).items() if name.isupper() and isinstance(value, str) and re.match(r"^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+$", value)})
    moved: List[Moved] = []
    held = 0
    for code in codes:
        taught = T.refusal_sentence(code)
        if taught is None:
            continue
        held += 1
        now = sentence_in(text, code)
        if now is None:
            moved.append(Moved("refusals", code, "the estate's table of refusals has no such code any more"))
        elif now != taught:
            moved.append(Moved("refusals", code, "the estate says %r where the harness was taught %r" % (now, taught)))
    return Read("the refusals: the sentences of %d codes held, as the record of %s taught them" % (held, T.DECEMBER_ESTATE_COMMIT), moved)


def the_actions(estate: Estate) -> Read:
    taught, why = AC.load()
    table, now = AC.read_table(estate.raw(ACTIONS) or "")
    if taught is None or table is None:
        return Read("the Actions page: not held", [Moved("actions", "the table of actions", why if taught is None else now)])
    moved = [Moved("actions", kind, "the estate's table has no such kind any more") for kind in taught if kind not in table]
    moved += [Moved("actions", kind, "the estate says %r where the harness was taught %r" % (table[kind], words)) for kind, words in taught.items() if kind in table and table[kind] != words]
    joined = [kind for kind in table if kind not in taught]
    moved += [Moved("actions", kind, "a kind the page shows and the harness was never taught: %r" % (table[kind],)) for kind in joined if AC.is_shown(table[kind])]
    return Read("the Actions page: %d kinds of act held; %d joined since, %d of them shown on the page" % (len(taught), len(joined), sum(1 for k in joined if AC.is_shown(table[k]))), moved)


# ---------------------------------------------------------------------------
# 6. The Client Manual.
# ---------------------------------------------------------------------------
def spoken(text: str) -> str:
    """A passage as it is read aloud: the marks of its form left out, its quotation marks and apostrophes made one."""
    text = re.sub(r"[*_`>]|^#+ ", "", text, flags=re.M)
    return flat(text.replace("“", '"').replace("”", '"').replace("’", "'"))


def the_manual(estate: Estate) -> Read:
    moved: List[Moved] = []
    held = 0
    for station, items in S.MANUAL_WORDS.items():
        for item in items:
            named = re.search(re.escape(S.LIBRARY.split(", ", 1)[1]) + r"([\w.-]+\.md)", item["source"])
            chapter = named.group(1) if named else None
            held += 1
            quote = spoken(item["quote"])
            if chapter and quote in spoken(estate.raw("%s/%s" % (MANUAL, chapter)) or ""):
                continue
            now = [path.rsplit("/", 1)[1] for path in estate.everywhere() if path.startswith(MANUAL + "/") and quote in spoken(estate.raw(path) or "")]
            moved.append(Moved("manual", "%s: %s" % (station, item["quote"][:60]), "not in %s any more%s" % (chapter or "a chapter the source names", ("; it stands in %s" % now[0]) if now else " and in no chapter")))
    return Read("the Client Manual: %d passages held against the chapter each was read in" % held, moved)


# ---------------------------------------------------------------------------
# 7. Bitcoin: what the estate says of it, which its doors compose and no table of refusals holds whole.
# ---------------------------------------------------------------------------
_HELD, _PAY = "packages/shared/src/bitcoinheld.ts", "packages/shared/src/bitcoinpay.ts"
BITCOIN_WORDS: Tuple[Tuple[str, str, str], ...] = (  # the word's name, the word (`%s` where the estate writes a value of its own), the file that says it
    ("the question", A.HOLD_BITCOIN_PROMPT, _HELD), ("the words beside the question", A.HOLD_BITCOIN_NOTE, _HELD), ("the read-back's heading beside a Yes", A.HOLD_BITCOIN_READBACK_PROMPT, _HELD),
    ("the read-back beside a Yes", A.HOLD_BITCOIN_READBACK_SENTENCE, _HELD), ("what bitcoin is for here", T.BITCOIN_PURPOSE_SENTENCE, _HELD),
    ("that it can be sent", T.BITCOIN_MOVING_SENTENCE.replace(" %d blocks" % T.BITCOIN_PAID_AT_BLOCKS, " %s blocks"), _PAY), ("that the gate has closed the road", T.BITCOIN_NOT_YET_PAID_OUT_LEAD, _PAY),
    ("the reading of a company that holds none", T.BITCOIN_NOT_HELD_READING_SENTENCE.replace(A.HOLD_BITCOIN_QUESTION_ID, "%s"), _HELD), ("a wallet with a Solana key", T.BITCOIN_SOLANA_KEY_SENTENCE, _HELD),
    ("a door asked by a company that holds none", T.BITCOIN_NOT_HELD_JUDGMENT, _PAY), ("the test network's row", T.BITCOIN_TEST_NETWORK_JUDGMENT, _PAY), ("a door that takes no bitcoin", T.BITCOIN_HELD_NOT_PAID_JUDGMENT, _HELD),
    ("what the payee door did not do", T.BITCOIN_DOOR_SAYS["payee"], _PAY), ("what the review did not do", T.BITCOIN_DOOR_SAYS["review"], _PAY), ("what the creation did not do", T.BITCOIN_DOOR_SAYS["creation"], _PAY),
    ("what the import did not do", T.BITCOIN_DOOR_SAYS["import"], _HELD), ("no one-off payment", T.BITCOIN_NO_ONE_OFF_WORDS, _PAY), ("no payee on the whitelist", T.BITCOIN_NO_PAYEE_WORDS, _PAY),
    ("a fee above the company's scale", T.BITCOIN_FEE_ABOVE_SCALE_WORDS, _PAY), ("the depth a payment is called paid at", "BITCOIN_PAID_DEPTH_BLOCKS = %d" % T.BITCOIN_PAID_AT_BLOCKS, _PAY),
)


def the_bitcoin(estate: Estate) -> Read:
    moved = []
    for name, word, path in BITCOIN_WORDS:
        if stands_in(word, estate.words(path)):
            continue
        now = [f for f, text in estate.everywhere().items() if stands_in(word, text)][:3]
        moved.append(Moved("bitcoin", name, "%r is not in %s any more%s" % (word, path, ("; it stands in %s" % ", ".join(now)) if now else " and stands nowhere in the estate")))
    return Read("bitcoin: %d of the estate's words held against the file that says each" % len(BITCOIN_WORDS), moved)


# ---------------------------------------------------------------------------
# The command line.
# ---------------------------------------------------------------------------
PARTS = (the_questions, the_words, the_pages, the_roads, the_refusals, the_actions, the_manual, the_bitcoin)


def check(root: str, where: Optional[List[str]] = None) -> List[Read]:
    estate = Estate(root)
    return [the_words(estate, where) if part is the_words else part(estate) for part in PARTS]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Hold what the estate harness was taught of AER 360 against a checkout of it, and name what has moved. Reads files and nothing else.")
    parser.add_argument("--estate", required=True, help="a checkout of aeredium/AERAccounts, at the commit the harness is to be held to")
    parser.add_argument("--where", action="store_true", help="print the file and the line each word of the pages stands at in that checkout")
    args = parser.parse_args(argv)
    root = os.path.expanduser(args.estate)
    if not os.path.isfile(os.path.join(root, *CATALOG.split("/"))):
        print("%s is no checkout of AER 360: it has no %s" % (args.estate, CATALOG))
        return 2
    where: List[str] = []
    reads = check(root, where)
    moved = [m for read in reads for m in read.moved]
    changed = [page for read in reads for page in read.changed]
    for read in reads:
        print(read.said + ".")
        for m in read.moved:
            print("  MOVED — %s: %s" % (m.what, m.said))
        for page in read.changed:
            print("  CHANGED SINCE IT WAS WALKED — %s" % page)
    if args.where:
        print("\n".join(where))
    if moved:
        print("THE HARNESS IS OUT OF DATE: %d of its facts moved%s." % (len(moved), "; and %d of its pages changed since they were walked" % len(changed) if changed else ""))
        return 1
    if changed:
        print("EVERY FACT STANDS, AND A WALK IS OWED: %d of its pages changed since they were walked." % len(changed))
        return 3
    print("THE HARNESS IS NOT OUT OF DATE.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
