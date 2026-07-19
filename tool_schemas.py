"""OpenAI function schemas, kept separate from the tool implementation."""


def tool(name: str, description: str, properties: dict, required: list[str]) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False,
            },
        },
    }


reference = {"booking_reference": {"type": "string"}}

luggage_item = {
    "type": "object",
    "properties": {
        "serviceDefinitionId": {"type": "string"},
        "ancillaryServiceId": {"type": "string"},
        "passengerRefIds": {"type": "array", "items": {"type": "string"}},
        "flightSegmentRefIds": {"type": "array", "items": {"type": "string"}},
        "quantity": {"type": "integer", "minimum": 1, "maximum": 9},
    },
    "required": [
        "serviceDefinitionId",
        "ancillaryServiceId",
        "passengerRefIds",
        "flightSegmentRefIds",
        "quantity",
    ],
    "additionalProperties": False,
}


TOOL_SCHEMAS = [
    tool("lookup_booking", "Look up a booking.", reference, ["booking_reference"]),
    tool(
        "luggage_options",
        "Get luggage options for a verified booking.",
        reference,
        ["booking_reference"],
    ),
    tool(
        "add_luggage",
        (
            "Add confirmed luggage. Use serviceDefinitionId and ancillaryServiceId "
            "from get_luggage_options, and passengerRefIds and flightSegmentRefIds "
            "from lookup_booking. The API calculates the final price."
        ),
        {
            **reference,
            "items": {"type": "array", "minItems": 1, "items": luggage_item},
        },
        ["booking_reference", "items"],
    ),
    tool(
        "create_escalation",
        "Create a human-support ticket.",
        {
            "reason": {"type": "string"},
            "customer_message": {"type": ["string", "null"]},
            "booking_reference": {"type": ["string", "null"]},
        },
        ["reason", "customer_message", "booking_reference"],
    ),
]
