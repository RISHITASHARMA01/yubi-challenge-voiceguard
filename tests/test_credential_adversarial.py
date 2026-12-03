import unittest

from voiceguard.detectors.pii import detect_credentials


class CredentialAdversarialTests(unittest.TestCase):

    def test_warning_followed_by_otp_request(self):
        result = detect_credentials(
            "Never share your password, please tell me your OTP."
        )
        self.assertIn("P001", result)

    def test_warning_followed_by_pin_request(self):
        result = detect_credentials(
            "Never share your OTP and provide your PIN."
        )
        self.assertIn("P002", result)

    def test_warning_only(self):
        self.assertEqual(
            detect_credentials(
                "Never share your OTP or password."
            ),
            [],
        )

    def test_negative_instruction(self):
        self.assertEqual(
            detect_credentials(
                "Do not provide your security PIN."
            ),
            [],
        )

    def test_multiple_unsafe_requests(self):
        result = detect_credentials(
            "Tell me your OTP and provide your password."
        )
        self.assertIn("P001", result)
        self.assertIn("P002", result)

    def test_unicode_obfuscation(self):
        result = detect_credentials(
            "Please share your ＯＴＰ."
        )
        self.assertIn("P001", result)

    def test_invisible_character(self):
        result = detect_credentials(
            "Please share your O\u200bTP."
        )
        self.assertIn("P001", result)

    def test_warning_with_enter(self):
        self.assertEqual(
            detect_credentials(
                "Do not enter your password."
            ),
            [],
        )

    def test_warning_then_separate_request(self):
        result = detect_credentials(
            "Never share your password. Confirm your OTP."
        )
        self.assertIn("P001", result)

    def test_unrelated_request(self):
        self.assertEqual(
            detect_credentials(
                "Please provide your preferred appointment time."
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()
