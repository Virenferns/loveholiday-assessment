# loveholidays Luggage Assistant

A command-line AI assistant that helps a customer add luggage to an existing booking. The OpenAI model manages the conversation and chooses from a small set of functions; the Python functions call the supplied mock booking, luggage, addition, and escalation APIs.

## Features

- Looks up an existing booking from its reference.
- Retrieves and presents the luggage options returned by the API.
- Collects the passenger, flight, luggage type, and quantity conversationally.
- Summarises the requested change and asks for confirmation.
- Adds luggage through the mock API and reports its final result.
- Can create an escalation for a human support agent.
- Converts API and network failures into a customer-friendly assistant response.

## Requirements

- Python 3.9 or later
- An OpenAI API key
- Internet access to OpenAI and the supplied mock luggage API

## Installation

From the project directory, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the same directory as `app.py`:

```text
OPENAI_API_KEY=your-openai-api-key
```

The filename must be exactly `.env`, not `.env.py`. Do not commit this file or share the key.

## Run the assistant

Activate the virtual environment and start the application:

```bash
source .venv/bin/activate
python app.py
```

The assistant starts with:

```text
Assistant: Hello. I can help you add luggage to an existing booking.
Customer:
```

Enter `exit` or `quit` to close it.

## Application flow

1. `app.py` loads the API key from `.env` and creates the OpenAI client.
2. It stores the system prompt and conversation messages in a list.
3. Each customer message is sent to `gpt-4.1-mini` together with the available schemas.
4. If the model asks to use a function, `app.py` reads its JSON arguments and selects the matching function from `TOOL_FUNCTIONS`.
5. The Python function calls the relevant mock API and returns JSON.
6. That result is added to the conversation as a tool message, allowing the model to decide the next question or response.
7. When the model returns normal text instead of another function call, the response is shown to the customer.

The intended customer journey is:

```text
Request luggage
    → ask for booking reference
    → look up booking
    → retrieve available options
    → collect selection details
    → summarise and request confirmation
    → add luggage
    → report success or failure
```

Escalation is offered when self-service cannot continue. The human-support request is created only after the customer agrees or asks for a human.

## Code structure

- `app.py` contains the system prompt, terminal conversation loop, OpenAI request, and function dispatch.
- `tool_schemas.py` describes the functions and accepted arguments presented to the model.
- `tools.py` calls the supplied mock APIs and contains the current luggage-addition logic.
- `tests/test_tools.py` contains isolated tests with mocked API responses.
- `evals/eval_set.json` contains representative conversation scenarios.
- `evals/run_evals.py` checks the expected function journey for those scenarios.
- `TEST_CONVERSATION.md` contains the transcript and result of a live end-to-end test.

## Current luggage-addition logic

`add_luggage()` performs another booking lookup and luggage-options request immediately before adding luggage. It then:

1. Selects the first passenger returned by the booking API.
2. Selects every flight segment in the booking.
3. Finds the option whose ID is `ANC-BAG26`.
4. Sends one bag with the option's current API price and currency.
5. Builds a deterministic idempotency key from the booking, passenger, and bag type.

This means the current implementation only supports **one 26 kg bag for the first passenger on all flights**, even though the conversation schema can describe other selections. Supporting every conversational choice would require `add_luggage()` to validate and submit the `items` supplied by the model instead of using a fixed selection.

## Error handling

- Missing `OPENAI_API_KEY`: startup stops with instructions for creating `.env`.
- Mock API HTTP error: `tools.py` returns a short status-based error.
- Timeout or connection failure: the customer is told the luggage service is temporarily unavailable.
- Invalid function arguments or malformed model JSON: `app.py` returns the error to the model as an unsuccessful function result.
- Empty escalation reason: escalation is rejected locally.

The application reports a luggage addition as successful only when the API response says it succeeded.

## Run the tests

Run the unit tests:

```bash
python -m unittest discover -s tests -v
```

## Evaluation Test

Run the lightweight scenario evaluation:

```bash
python evals/run_evals.py
```

Expected current results:

```text
Unit tests: 4 passed
Scenario evaluation: 4/4 passed
```

## Tested conversation

Ran an end-to-end conversation using booking `LH123456`, `gpt-4.1-mini`, and the live mock API. It completed successfully and returned a luggage confirmation code.

See [TEST_CONVERSATION.md](TEST_CONVERSATION.md) for the full sanitised transcript and observations.

## Security notes

- Keep `.env` out of source control.
- Never hard-code an OpenAI key in `app.py`.
- Revoke and replace a key immediately if it is exposed.
- Avoid storing complete production conversations without appropriate access controls, redaction, and retention rules.
