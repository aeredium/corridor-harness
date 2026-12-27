"""
A listed payee in the Payee list is chosen by what the page offers (Spec HRW-5): the network by the name a person reads, since Spec AER360-MIDNIGHT-1 of
AER 360, and by the registry's key until then.
"""
import unittest

import aer360_screens as S
import aer360_tables as T

NAME = "Northwind Supplies"


class APayeeByItsNetwork(unittest.TestCase):
    def option(self, *offered: str) -> str:
        return S.payee_option(NAME, T.network_name("arbitrum"), "arbitrum", ["Choose a payee…", *offered])

    def test_by_the_name_a_person_reads(self) -> None:
        self.assertEqual(self.option(NAME + " — Arbitrum One — approved"), NAME + " — Arbitrum One — approved")

    def test_by_the_key_where_the_page_still_writes_it(self) -> None:
        self.assertEqual(self.option(NAME + " — arbitrum — approved"), NAME + " — arbitrum — approved")

    def test_where_the_page_offers_the_one_payee_in_both_forms_it_is_not_guessed_at(self) -> None:
        # until Spec HRW-6 the one by the name was taken and nothing said: a list that writes one payee twice was read as a list in order
        with self.assertRaisesRegex(ValueError, "offers Northwind Supplies twice, by its network's name and by its key"):
            self.option(NAME + " — arbitrum — approved", NAME + " — Arbitrum One — approved")

    def test_where_the_name_and_the_key_are_one_word_the_list_offers_it_once(self) -> None:
        self.assertEqual(S.payee_option(NAME, "Base", "Base", [NAME + " — Base — approved"]), NAME + " — Base — approved")

    def test_where_it_offers_neither_the_name_is_asked_for_and_the_station_says_so(self) -> None:
        self.assertEqual(self.option("Somebody else — Base — approved"), NAME + " — Arbitrum One — approved")


if __name__ == "__main__":
    unittest.main()
