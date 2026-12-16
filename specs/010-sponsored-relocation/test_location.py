"""Offline acceptance tests for spec 010; run from repo root with Python."""
import sys
import unittest
from pathlib import Path

sys.argv = ["test_location"]
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import lead_hunter_pro as bot  # noqa: E402


class SponsoredRelocationTests(unittest.TestCase):
    def test_sponsored_london_office_passes(self):
        text = (
            "Founding Engineer. London, UK, in the office 5 days a week. "
            "Visa sponsorship and relocation support available."
        )
        self.assertTrue(bot.passes_location("London, UK", text))

    def test_office_without_sponsorship_stays_blocked(self):
        self.assertFalse(bot.passes_location("London, UK", "London office 5 days a week."))

    def test_explicit_sponsorship_refusal_wins(self):
        text = "We do not offer visa sponsorship. Relocation package available."
        self.assertFalse(bot.passes_location("London, UK", text))

    def test_visa_without_relocation_is_not_enough(self):
        self.assertFalse(bot.passes_location(
            "Berlin, Germany", "We offer visa sponsorship for this office role."
        ))

    def test_locked_remote_country_stays_blocked(self):
        text = "Remote role. Visa sponsorship and relocation support available."
        self.assertFalse(bot.passes_location("Remote - Japan", text))

    def test_generic_remote_stays_allowed(self):
        self.assertTrue(bot.passes_location("Remote - APAC", "Remote role."))

    def test_home_location_stays_allowed(self):
        self.assertTrue(bot.passes_location("Bangkok, Thailand", "Onsite."))

    def test_sponsored_hybrid_passes(self):
        text = "Hybrid. We can sponsor your visa and help you relocate."
        self.assertTrue(bot.passes_location("New York, NY", text))


if __name__ == "__main__":
    unittest.main(verbosity=2)
