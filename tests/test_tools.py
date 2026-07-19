from __future__ import annotations

import unittest
from unittest.mock import patch

from tools import add_luggage, create_escalation, lookup_booking, luggage_options


class ToolTests(unittest.TestCase):
    @patch("tools.post")
    def test_lookup_booking(self, post):
        post.return_value = {"bookingReference": "LH123456"}
        result = lookup_booking("LH123456")
        self.assertEqual(result["bookingReference"], "LH123456")

    @patch("tools.post")
    def test_luggage_options(self, post):
        post.return_value = {"ancillaryServices": []}
        result = luggage_options("LH123456")
        self.assertEqual(result, {"ancillaryServices": []})

    @patch("tools.post")
    def test_add_luggage_uses_booking_and_option_data(self, post):
        post.side_effect = [
            {
                "passengers": [{"passengerId": "P-1"}],
                "flightSegments": [{"flightSegmentId": "S-1"}],
            },
            {
                "ancillaryServices": [
                    {
                        "ancillaryServiceId": "ANC-BAG26",
                        "serviceDefinitionRefId": "BAG26",
                        "unitPrice": 45,
                        "currency": "GBP",
                    }
                ]
            },
            {"success": True},
        ]

        result = add_luggage("LH123456")
        request_body = post.call_args.args[1]

        self.assertTrue(result["success"])
        self.assertEqual(request_body["items"][0]["passengerRefIds"], ["P-1"])
        self.assertEqual(request_body["items"][0]["flightSegmentRefIds"], ["S-1"])

    def test_escalation_requires_reason(self):
        with self.assertRaisesRegex(RuntimeError, "reason is required"):
            create_escalation("   ")


if __name__ == "__main__":
    unittest.main()
