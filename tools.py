"""Tools used by the loveholidays luggage assistant."""

from __future__ import annotations

import json
import socket
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


API_URL = "https://adrian-thompson-loveholidays-ccai-luggage-mock-api.hf.space"


def post(path: str, body: dict[str, Any]) -> dict[str, Any]:
    request = Request(
        API_URL + path,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=10) as response:
            return json.load(response)
    except HTTPError as error:
        raise RuntimeError(
            f"Request failed with status {error.code}."
        ) from error
    except (URLError, TimeoutError, socket.timeout) as error:
        raise RuntimeError(
            "The luggage service is temporarily unavailable."
        ) from error


def lookup_booking(booking_reference: str) -> dict[str, Any]:
    return post(
        "/booking/lookup",
        {"bookingReference": booking_reference},
    )


def luggage_options(booking_reference: str) -> dict[str, Any]:
    return post(
        "/booking/luggage-options",
        {"bookingReference": booking_reference},
    )


def add_luggage(booking_reference: str) -> dict[str, Any]:
    booking = lookup_booking(booking_reference)
    options = luggage_options(booking_reference)

    passenger_ref_ids = [
        booking["passengers"][0]["passengerId"]
    ]

    flight_segment_ref_ids = [
        segment["flightSegmentId"]
        for segment in booking["flightSegments"]
    ]

    luggage = next(
        item
        for item in options["ancillaryServices"]
        if item["ancillaryServiceId"] == "ANC-BAG26"
    )

    passenger_key = passenger_ref_ids[0].replace("-", "")

    return post(
        "/booking/add-luggage",
        {
            "bookingReference": booking_reference,
            "idempotencyKey": (
                f"add-luggage-{booking_reference}-"
                f"{passenger_key}-BAG26"
            ),
            "items": [
                {
                    "ancillaryServiceId": luggage["ancillaryServiceId"],
                    "expectedPrice": {
                        "amount": luggage["unitPrice"],
                        "currency": luggage["currency"],
                    },
                    "flightSegmentRefIds": flight_segment_ref_ids,
                    "passengerRefIds": passenger_ref_ids,
                    "quantity": 1,
                    "serviceDefinitionId": (
                        luggage["serviceDefinitionRefId"]
                    ),
                }
            ],
        },
    )


def create_escalation(reason: str, customer_message: str | None = None,
                     booking_reference: str | None = None) -> dict[str, Any]:

    reason = reason.strip()

    if not reason:
        raise RuntimeError("An escalation reason is required.")

    return post(
        "/escalations",
        {
            "bookingReference": booking_reference,
            "reason": reason,
            "customerMessage": customer_message,
        },
    )


TOOL_FUNCTIONS = {
    "lookup_booking": lookup_booking,
    "luggage_options": luggage_options,
    "add_luggage": add_luggage,
    "create_escalation": create_escalation,
}


if __name__ == "__main__":
    booking_reference = "LH123456"

    print(f"Lookup API = {lookup_booking(booking_reference)}")
    print(f"Luggage options = {luggage_options(booking_reference)}")
    print(f"Add luggage = {add_luggage(booking_reference)}")
