"""
Unit tests for Rock-Solid WordMatcher and Anti-Jump mechanics
"""

import sys
import unittest
from word_matcher import WordMatcher, normalize_turkish, levenshtein_similarity, COMMON_STOP_WORDS
from i18n import I18nManager
import stealth


class TestPrompterCore(unittest.TestCase):
    def test_turkish_normalization(self):
        self.assertEqual(normalize_turkish("Şemsiye"), "semsiye")
        self.assertEqual(normalize_turkish("Çiğdem"), "cigdem")
        self.assertEqual(normalize_turkish("Öğrenci"), "ogrenci")
        self.assertEqual(normalize_turkish("İstanbul!"), "istanbul")
        self.assertEqual(normalize_turkish("Isparta?"), "isparta")

    def test_anti_jump_protection(self):
        script = (
            "Bugün Ulusoy Digital stüdyolarında geliştirdiğimiz yeni nesil ses takipli teleprompter yazılımını inceliyoruz. "
            "Bu uygulamanın en büyük gücü ben konuştukça sesimi kelime kelime takip edip metni tam konuşma hızımda otomatik kaydırması. "
            "Üstelik şu anda ekran kaydı alırken bu prompter penceresi video kaydında kesinlikle görünmüyor. "
            "Otomatik olarak yeni içerikler için bizi takip edin."
        )
        matcher = WordMatcher(script)
        
        # Say first words
        idx = matcher.match_spoken_phrase("bugün ulusoy digital")
        self.assertEqual(idx, 2)  # Points to "digital"
        
        # Say next words
        idx = matcher.match_spoken_phrase("stüdyolarında geliştirdiğimiz")
        self.assertEqual(idx, 4)  # Points to "geliştirdiğimiz"
        
        # Saying "ses takipli teleprompter" matches index 9 ("teleprompter")
        idx = matcher.match_spoken_phrase("ses takipli teleprompter")
        self.assertEqual(idx, 9)
        
        # Saying "otomatik kaydırması" when reached near it (index 27) matches index 29 ("kaydırması")
        matcher.set_index(26)  # Near "konuşma"
        idx = matcher.match_spoken_phrase("otomatik kaydırması")
        self.assertEqual(idx, 29)  # Points cleanly to "kaydırması" at index 29, NOT index 43!

    def test_cursor_can_move_past_last_word(self):
        matcher = WordMatcher("bir iki")
        matcher.set_index(2)
        self.assertEqual(matcher.current_index, 2)

    def test_fast_growing_partial_phrase_uses_its_recent_words(self):
        matcher = WordMatcher("bir iki üç dört beş altı yedi sekiz")
        # First Vosk partial has advanced the cursor past "üç".
        self.assertEqual(matcher.match_spoken_phrase("bir iki üç"), 2)
        matcher.set_index(3)

        # A later partial includes old words and one imperfect recognition,
        # but its recent sequence must still advance to "altı".
        self.assertEqual(
            matcher.match_spoken_phrase("bir iki üç dört bes altı"), 5
        )

    def test_stop_words_are_normalized(self):
        for word in COMMON_STOP_WORDS:
            self.assertEqual(word, normalize_turkish(word))

    def test_stop_words_do_not_jump_ahead(self):
        tr_matcher = WordMatcher("merhaba arkadaslar bugun cok guzel bir gun")
        # "çok" is at index 3; saying it alone at cursor 0 must not jump ahead.
        self.assertIsNone(tr_matcher.match_spoken_phrase("çok"))
        self.assertEqual(tr_matcher.current_index, 0)
        # When cursor is right on "çok" (index 3), exact match should advance.
        tr_matcher.set_index(3)
        self.assertEqual(tr_matcher.match_spoken_phrase("çok"), 3)

        en_matcher = WordMatcher("hello everyone today the weather is great")
        self.assertIsNone(en_matcher.match_spoken_phrase("the"))
        self.assertEqual(en_matcher.current_index, 0)

    def test_i18n_voice_status_keys(self):
        required_keys = [
            "status_loading_model",
            "status_model_error",
            "status_mic_error",
            "status_mic_failed",
            "status_next_word",
        ]
        prev_lang = I18nManager.get_language()
        try:
            for lang in ("tr", "en"):
                I18nManager.set_language(lang)
                for key in required_keys:
                    val = I18nManager.t(key)
                    self.assertNotEqual(val, key)
                    self.assertTrue(len(val) > 0)
        finally:
            I18nManager.set_language(prev_lang)

    def test_stealth_support(self):
        supported = stealth.is_stealth_supported()
        print(f"\n[Test] Windows Stealth Display Affinity Supported: {supported}")
        if sys.platform == "win32":
            self.assertTrue(supported)


if __name__ == "__main__":
    unittest.main()
