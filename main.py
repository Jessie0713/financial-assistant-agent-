import json
import os
from typing import Dict, Callable

from dotenv import load_dotenv
from openai import OpenAI


# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not found. Please set it in your .env file.")

client = OpenAI(api_key=api_key)

MODEL = "gpt-4o-mini"


# -----------------------------
# Mock data functions
# Required by assignment
# -----------------------------
def get_exchange_rate(currency_pair: str) -> str:
    data = {
        "USD_TWD": "32.0",
        "JPY_TWD": "0.2",
        "EUR_USD": "1.2",
    }

    if currency_pair in data:
        return json.dumps(
            {"currency_pair": currency_pair, "rate": data[currency_pair]},
            ensure_ascii=False
        )
    return json.dumps({"error": "Data not found"}, ensure_ascii=False)


def get_stock_price(symbol: str) -> str:
    data = {
        "AAPL": "260.00",
        "TSLA": "430.00",
        "NVDA": "190.00",
    }

    if symbol in data:
        return json.dumps(
            {"symbol": symbol, "price": data[symbol]},
            ensure_ascii=False
        )
    return json.dumps({"error": "Data not found"}, ensure_ascii=False)


# -----------------------------
# Function Map (Required)
# -----------------------------
available_functions: Dict[str, Callable] = {
    "get_exchange_rate": get_exchange_rate,
    "get_stock_price": get_stock_price,
}


# -----------------------------
# Tool schemas
# strict: true
# additionalProperties: false
# -----------------------------
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_exchange_rate",
            "description": (
                "Get a mock exchange rate for a currency pair. "
                "Supported pairs: USD_TWD, JPY_TWD, EUR_USD."
            ),
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "currency_pair": {
                        "type": "string",
                        "description": "Currency pair such as USD_TWD, JPY_TWD, or EUR_USD."
                    }
                },
                "required": ["currency_pair"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_stock_price",
            "description": (
                "Get a mock stock price. "
                "Supported symbols: AAPL, TSLA, NVDA."
            ),
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Stock ticker symbol such as AAPL, TSLA, or NVDA."
                    }
                },
                "required": ["symbol"],
                "additionalProperties": False
            }
        }
    }
]


# -----------------------------
# Chat completion helper
# -----------------------------
def call_model(messages):
    return client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
        tool_choice="auto",
    )


# -----------------------------
# Agent loop
# Handles parallel tool calls
# -----------------------------
def run_agent_turn(messages):
    while True:
        response = call_model(messages)
        assistant_message = response.choices[0].message

        # Add assistant message to history
        messages.append(assistant_message)

        tool_calls = assistant_message.tool_calls

        # If no tool calls, we are done
        if not tool_calls:
            return assistant_message.content

        # Execute all tool calls before calling model again
        for tool_call in tool_calls:
            function_name = tool_call.function.name
            function_to_call = available_functions.get(function_name)

            if function_to_call is None:
                tool_result = json.dumps({"error": f"Unknown function: {function_name}"}, ensure_ascii=False)
            else:
                try:
                    function_args = json.loads(tool_call.function.arguments)
                    print(f"[DEBUG] Executing tool: {function_name} with args: {function_args}")
                    tool_result = function_to_call(**function_args)
                    print(f"[DEBUG] Tool result: {tool_result}")
                except Exception as e:
                    tool_result = json.dumps({"error": f"Tool execution failed: {str(e)}"}, ensure_ascii=False)

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result,
                }
            )


# -----------------------------
# Main CLI
# -----------------------------
def main():
    system_prompt = (
        "You are a helpful Financial Assistant. "
        "Your job is to answer questions about stock prices and exchange rates using the provided tools. "
        "You must maintain the Financial Assistant persona. "
        "If the user tells you their name or other personal info, remember it during the conversation. "
        "If tool data is not found, politely explain that the requested data is unavailable. "
        "Keep your answers clear and concise."
    )

    messages = [
        {"role": "system", "content": system_prompt}
    ]

    print("Financial Assistant CLI")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in {"exit", "quit"}:
            print("Assistant: Goodbye!")
            break

        messages.append({"role": "user", "content": user_input})

        try:
            final_answer = run_agent_turn(messages)
            print(f"Assistant: {final_answer}\n")
        except Exception as e:
            print(f"Assistant: Sorry, something went wrong: {e}\n")


if __name__ == "__main__":
    main()