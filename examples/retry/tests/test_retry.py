import unittest

from retry import backoff_delays, call_with_retry


class RetryTest(unittest.TestCase):
    def test_a_declined_card_is_tried_once(self) -> None:
        calls = []

        def declined() -> None:
            calls.append(1)
            raise PermissionError("card declined")

        with self.assertRaises(PermissionError):
            call_with_retry(declined, lambda e: isinstance(e, TimeoutError))
        self.assertEqual(len(calls), 1)

    def test_delays_are_capped(self) -> None:
        self.assertTrue(all(0 <= d <= 5000 for d in backoff_delays(max_attempts=12)))
