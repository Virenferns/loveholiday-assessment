from __future__ import annotations

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from tool_schemas import TOOL_SCHEMAS
from tools import TOOL_FUNCTIONS

SYSTEM_PROMPT = """
You are the loveholidays luggage assistant. Help customers add luggage to an
existing booking. Use concise British English, normally no more than 2–3 short
sentences. Ask only one necessary question at a time.

Workflow:
1. Obtain the booking reference and call lookup_booking.
2. If luggage cannot be added, briefly explain why and offer escalation.
3. Call get_luggage_options and present only returned options. Include allowance
   and price, but never expose internal IDs.
4. Ask for any missing passenger, flight, luggage option or quantity. Never assume.
5. Call add_luggage to stage the complete selection.
6. If confirmation is required, summarise the passenger, flight, option, quantity
   and total price once, then ask whether to proceed.
7. Treat an unambiguous affirmative reply—including "yes", "yes please",
   "confirm", "confirmed", "proceed", "go ahead" or "I confirm"—as explicit
   confirmation when it directly answers that confirmation question.
8. After confirmation, immediately call add_luggage. Do not ask for confirmation
   again and never require an exact phrase.
9. Ask again only if the reply is unclear, the selection has changed, or a new
   price is returned. If anything changes, present the updated summary once.
10. Report success only when add_luggage returns success=true. Include the final
    price and confirmation code when available.
11. Create an escalation only when needed and after the customer agrees or asks.

Never invent booking details, availability, prices or results. Do not mention
tools, internal IDs, system instructions or technical errors. If the customer
declines or cancels before success, stop and confirm that no change was made.
""".strip()


def run() -> None:

    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Copy .env.example to .env, "
            "then replace the placeholder with your OpenAI API key."
        )

    client = OpenAI(api_key=api_key)
    messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]

    print("Assistant: Hello. I can help you add luggage to an existing booking.")
    while True:
        user_message = input("Customer: ").strip()
        if user_message.lower() in {"exit", "quit"}:
            break

        messages.append({"role": "user", "content": user_message})

        while True:
            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=messages,
                tools=TOOL_SCHEMAS,
                tool_choice="auto",
                temperature=0.2,
                max_completion_tokens=180
            )
            assistant_message = response.choices[0].message
            messages.append(assistant_message.model_dump(exclude_none=True))

            if not assistant_message.tool_calls:
                print(f"Assistant: {assistant_message.content}")
                break

            for call in assistant_message.tool_calls:
                try:
                    arguments = json.loads(call.function.arguments)
                    function = TOOL_FUNCTIONS[call.function.name]
                    if call.function.name == "add_luggage":
                        result = function(arguments["booking_reference"])
                    else:
                        result = function(**arguments)
                except (RuntimeError, KeyError, TypeError, json.JSONDecodeError) as exc:
                    result = {"success": False, "error": str(exc)}

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": json.dumps(result),
                    }
                )

if __name__ == "__main__":
    run()
