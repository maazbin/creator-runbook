import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/creator-runbook/scripts"))
from record_take import select_voice


class VoiceCastingTest(unittest.TestCase):
    catalog = [
        {"ShortName": "en-IN-NeerjaNeural", "Locale": "en-IN"},
        {"ShortName": "en-GB-RyanNeural", "Locale": "en-GB"},
        {"ShortName": "en-US-AndrewNeural", "Locale": "en-US"},
    ]

    def test_default_is_independent_of_catalog_order(self):
        self.assertEqual(select_voice(self.catalog)["Locale"], "en-US")

    def test_creator_can_choose_locale_or_speaker(self):
        self.assertEqual(select_voice(self.catalog, "en-gb")["ShortName"], "en-GB-RyanNeural")
        self.assertEqual(select_voice(self.catalog, speaker="en-IN-NeerjaNeural")["Locale"], "en-IN")

    def test_wrong_locale_or_unavailable_voice_needs_another_take(self):
        for locale, speaker in [("en-GB", "en-US-AndrewNeural"), ("en-AU", None),
                                ("en-US", "missing"), ("en-IN", None)]:
            with self.subTest(locale=locale, speaker=speaker), self.assertRaises(ValueError):
                select_voice(self.catalog, locale, speaker)
