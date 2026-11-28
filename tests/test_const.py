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


if __name__ == "__main__":
    unittest.main()
