"""
THE ESTATE'S ACTIONS, IN WORDS (Spec T35, 13 December 2026): the table the Actions page of AER 360 says every kind of act by, for the estate
harness's station S7t-1 to hold the page against.

THE TABLE IS READ, NEVER TYPED. The estate keeps one table of words for every kind of act its trail can hold (aeredium/AERAccounts
packages/shared/src/actions.ts, ACTION_WORDS; Spec AER360-TRAIL-1, with the kinds Spec AER360-PLAIN-2 and its repairs added): 201 kinds at main
096ae1c9 (12 December 2026, version 0.170), 142 of them shown on the page and 59 the machinery's own. The session copied that file, byte for
byte, to reference/estate-at-096ae1c9/, the dated record of what the harness was taught from. A second copy typed here by hand would be 201
chances to move a word, so this module carries none: it reads the record itself, where it stands in this repository, and answers the words of
a kind as that file gives them. The file's own form makes the reading plain: every row of the table opens a line with its kind in single
quotes, and either the word MACHINERY or the call act('group', 'part', 'label', 'sentence', on[, 'subject'][, fields]), its arguments on that
line or, since a row of 21 December 2026, each on a line of its own (Spec HRW-6); no string of the table holds a single quote (the apostrophes are typographic), and the nouns written once above the
table (THE_ESTATE, A_RUN and the rest) are plain constants. A test holds the reading to the rows counted in the record and to rows read by
eye (tests/test_the_estate_harness_walks_todays_estate.py): 201 rows, 59 of them the machinery's own, in the record of 096ae1c9; and, since
Spec T38 (20 December 2026), 255 rows, 60 of them the machinery's own, in the record of f4201382; and, since Spec HRW-6 (27 December 2026), 260
rows, 63 of them the machinery's own, in the record of 498edcb4; and, since Spec HRW-12 (1 January 2027), 265 rows, 67 of them the machinery's
own, in the record of AER 360 with the four repairs of that day, which is the one the stations read today. The rows read are counted against the
lines that open a row: a row this reading cannot read is said, and the table is not used without it.

A row is one of two things, as in the estate's file: None, the machinery's own, a row the platform writes of its own working, kept on the
trail and not shown on the page; or the six things the page says of a shown kind, in this order: its group, where the act stands in its
request (asked, signed, ended, refused or step), its plain label, its sentence for a person, the noun of what it is about, and what its
subject is. The fields of a row's detail that the page may show are not read: the station holds the words and prints the estate's fields as
it answered them. Where the record cannot be read (a checkout without the reference folder), `load` answers None and why, and the station
says so as a missing prerequisite: it never judges the page against a table it does not hold.
"""
from __future__ import annotations

import io
import os
import re
from typing import Dict, Optional, Tuple

# SPEC T38 (20 December 2026): THE TABLE IS READ AT f4201382. The estate's table has grown with what versions 0.171 to 0.191 added — the kinds of
# the incoming transfers' two marks, of an address's removal, of the groups, of the three acts on what an estate holds, of the inventory, of the
# external wallets and of the connections — and one row's words moved (a run "ended" where it "settled"). So the reader reads the record of 20
# December, reference/estate-at-f4201382/: 255 kinds, 60 of them the machinery's own. What Spec T35 read, 201 kinds and 59 at 096ae1c9, stays on
# record below and in reference/estate-at-096ae1c9/, which is not touched; `load(reference=ACTIONS_FILE_AT_096AE1C9)` still reads it.
# SPEC HRW-6 (27 December 2026): THE TABLE IS READ AT 498edcb4 (version 0.208). Five kinds have joined it: an agent whose role was refused and a
# connection that waits for this estate's approval again, both shown on the page, and three of the machinery's own. The record of 20 December stays
# on file, and `load(reference=ACTIONS_FILE_AT_F4201382)` still reads it.
# SPEC HRW-12 (1 January 2027): THE TABLE IS READ AS THE FOUR REPAIRS OF THAT DAY LEAVE IT (Specs AER360-SENT-BACK-1, AER360-SENT-1, AER360-RENEW-1 and
# AER360-BSC-1), copied before that version shipped and named by git's own id of the file. Five kinds have joined it: a run that was sent back to be
# changed, shown on the page, and four of the machinery's own: two letters, a key that was renewed, and the end of a stop of Solana. The record
# of 498edcb4 stays on file, and `load(reference=ACTIONS_FILE_AT_498EDCB4)` still reads it.
ACTIONS_BLOB = "d9a5df79389b68583d323f8106292ac1e56a5e38"
ACTIONS_FILE = os.path.join("reference", "estate-with-four-repairs", "packages", "shared", "src", "actions.ts")
ACTIONS_SOURCE = "aeredium/AERAccounts packages/shared/src/actions.ts, git's own id %s (ACTION_WORDS), as copied to reference/estate-with-four-repairs/" % ACTIONS_BLOB[:8]
ACTIONS_FILE_AT_498EDCB4 = os.path.join("reference", "estate-at-498edcb4", "packages", "shared", "src", "actions.ts")
KINDS_AT_498EDCB4 = 260      # what Spec HRW-6 counted in the record at 498edcb4
MACHINERY_AT_498EDCB4 = 63
ACTIONS_FILE_AT_F4201382 = os.path.join("reference", "estate-at-f4201382", "packages", "shared", "src", "actions.ts")
KINDS_AT_F4201382 = 255      # what Spec T38 counted in the record at f4201382
MACHINERY_AT_F4201382 = 60
ACTIONS_FILE_AT_096AE1C9 = os.path.join("reference", "estate-at-096ae1c9", "packages", "shared", "src", "actions.ts")
KINDS_AT_096AE1C9 = 201      # what Spec T35 counted in the record at 096ae1c9
MACHINERY_AT_096AE1C9 = 59
ACTION_GROUPS = ("people", "charter", "payees", "wallets", "agents", "recovery", "payments", "billing")  # actions.ts ACTION_GROUPS, in the page's order
ACTION_PARTS = ("asked", "signed", "ended", "refused", "step")  # actions.ts ACTION_PARTS
ACTIONS_READ_AT_THE_ROOT = "The estate’s record of actions is read at the root of the estate."  # actions.ts: what a person below the root is told
ACTION_BY_NOBODY = "no person: the platform’s own act"  # actions.ts: who did it, where the row names nobody
ACTIONS_PAGE_DEFAULT = 25  # actions.ts ACTIONS_PAGE_DEFAULT: a page of the read holds at most this many requests where none is asked for
KINDS_AT_THE_COMMIT = 265  # counted in the record the stations read: every line of the table that opens with a kind (260 at 498edcb4, 255 at f4201382, 201 at 096ae1c9)
MACHINERY_AT_THE_COMMIT = 67  # of them, the lines that say MACHINERY (63 at 498edcb4, 60 at f4201382, 59 at 096ae1c9)

Words = Optional[Tuple[str, str, str, str, str, str]]  # None: the machinery's own; else (group, part, label, sentence, on, subject)

_TABLE_OPENS = "export const ACTION_WORDS"
_TABLE_CLOSES = "\n});"
_CONSTANT = re.compile(r"^const ([A-Z_]+) = '([^']*)';$", re.M)
_ROW = re.compile(
    r"^  '([a-z0-9_.]+)': (?:(MACHINERY),|act\(\s*'([a-z]+)',\s*'([a-z]+)',\s*'([^']*)',\s*'([^']*)',\s*(?:([A-Z_]+)|'([^']*)')(?:,\s*'([a-z_]+)')?\s*[,)])", re.M)
_ROW_OPENS = re.compile(r"^  '([a-z0-9_.]+)': ", re.M)
_cache: Dict[str, Tuple[Optional[Dict[str, Words]], str]] = {}


def actions_path(root: Optional[str] = None, reference: Optional[str] = None) -> str:
    """Where the record stands: under the folder this module is in, unless a test names another; the record of 27 December, unless an earlier one is named."""
    return os.path.join(root if root is not None else os.path.dirname(os.path.abspath(__file__)), reference if reference is not None else ACTIONS_FILE)


def read_table(text: str) -> Tuple[Optional[Dict[str, Words]], str]:
    """
    The table out of the file's text: every kind with its words, in the file's order; or None and why. A noun the table names by a constant
    is read from the constant's own line; a constant the file does not write is a fault of the reading and is said, never guessed.
    """
    start = text.find(_TABLE_OPENS)
    if start < 0:
        return None, "the file carries no %s" % _TABLE_OPENS
    end = text.find(_TABLE_CLOSES, start)
    if end < 0:
        return None, "the table that opens at %s does not close" % _TABLE_OPENS
    constants = dict(_CONSTANT.findall(text[:start]))
    table: Dict[str, Words] = {}
    for found in _ROW.finditer(text[start:end]):
        kind, machinery, group, part, label, sentence, constant, noun, subject = found.groups()
        if machinery:
            table[kind] = None
            continue
        if constant is not None:
            if constant not in constants:
                return None, "the row of %s names the constant %s, which the file does not write" % (kind, constant)
            noun = constants[constant]
        table[kind] = (group, part, label, sentence, str(noun), subject or "none")
    if not table:
        return None, "the table that opens at %s holds no row this reading knows" % _TABLE_OPENS
    unread = [kind for kind in _ROW_OPENS.findall(text[start:end]) if kind not in table]
    if unread:
        return None, "the table that opens at %s holds %d row(s) this reading cannot read: %s" % (_TABLE_OPENS, len(unread), ", ".join(unread))
    return table, "%d kinds, %d of them the machinery's own" % (len(table), sum(1 for words in table.values() if words is None))


def load(root: Optional[str] = None, reference: Optional[str] = None) -> Tuple[Optional[Dict[str, Words]], str]:
    """The table as the record gives it, read once and kept: (the table, what was read), or (None, why it could not be read)."""
    path = actions_path(root, reference)
    if path not in _cache:
        try:
            with io.open(path, "r", encoding="utf-8") as handle:
                text = handle.read()
        except (OSError, UnicodeError) as err:
            _cache[path] = (None, "%s could not be read: %s" % (ACTIONS_FILE, err))
        else:
            table, said = read_table(text)
            _cache[path] = (table, said if table is not None else "%s: %s" % (ACTIONS_FILE, said))
    return _cache[path]


def is_shown(words: Words) -> bool:
    """Whether a kind's row is one the page shows."""
    return words is not None
