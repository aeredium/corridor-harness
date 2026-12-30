"""
THE ORDER OF THE CHANGE LOG, HELD IN ONE PLACE (Spec HRW-10): the newest entry first, by the day each title says and, on one day, by its number.

Two suites held it by titles written out by hand, the newest among them, so an entry that was added without both lists being touched left them red: Spec HRW-9's
did, on main, for a day. Nothing is written here by hand but the shape of a title.
"""
from __future__ import annotations

import datetime
import re
from typing import List

TITLE = re.compile(r"Spec ([A-Z]+)-?(\d+)\w*(?: and HRW-2)? — .+ \((?:.*\b)?(\d{1,2} [A-Z][a-z]+ \d{4})\)")


def out_of_order(text: str) -> List[str]:
    """What is not as it should be, in words; nothing where every title can be read and each stands beneath the one that came after it."""
    titles = re.findall(r"^## (.+)$", text, re.M)
    said = [(title, TITLE.fullmatch(title)) for title in titles]
    wrong = ["%s: this title names no spec and no day" % title for title, found in said if not found]
    read = [(title, found.group(1), int(found.group(2)), datetime.datetime.strptime(found.group(3), "%d %B %Y")) for title, found in said if found]
    if not read:
        wrong.append("the change log holds no entry")
    for (above, family, number, day), (below, its_family, its_number, its_day) in zip(read, read[1:]):
        if day < its_day or (day == its_day and family == its_family and number < its_number):
            wrong.append("%s stands above %s" % (above[:60], below[:60]))
    return wrong
