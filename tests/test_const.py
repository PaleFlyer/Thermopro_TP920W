"""Probe role naming."""

import unittest

from _loader import load

const = load("const")


class ProbeNames(unittest.TestCase):
    def test_roles(self):
        self.assertEqual(const.probe_names("ambient_meat"), ("Ambient", "Meat"))
        self.assertEqual(const.probe_names("meat_ambient"), ("Meat", "Ambient"))
        self.assertEqual(const.probe_names("both_meat"), ("Meat 1", "Meat 2"))

    def test_unknown_falls_back_to_default(self):
        self.assertEqual(const.probe_names("nonsense"), ("Ambient", "Meat"))

    def test_every_role_has_names(self):
        for role in const.PROBE_ROLES:
            self.assertEqual(len(const.probe_names(role)), 2)


class Grills(unittest.TestCase):
    def test_parse_lines_and_commas(self):
        self.assertEqual(
            const.parse_grills("Smoker, Pit Boss\nNextGrill"),
            ["Smoker", "Pit Boss", "NextGrill"],
        )

    def test_parse_cleans_duplicates_and_blanks(self):
        self.assertEqual(const.parse_grills(" smoker ,,\nSMOKER\n  \nSmoker!"), ["smoker"])

    def test_parse_empty_and_none(self):
        self.assertEqual(const.parse_grills(""), [])
        self.assertEqual(const.parse_grills(None), [])

    def test_parse_accepts_list_and_caps(self):
        names = [f"Grill {n}" for n in range(20)]
        self.assertEqual(len(const.parse_grills(names)), const.MAX_GRILLS)

    def test_slug(self):
        self.assertEqual(const.grill_slug("Pit  Boss #2"), "pit_boss_2")


if __name__ == "__main__":
    unittest.main()
