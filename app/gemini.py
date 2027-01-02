import os
import logging

from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.orders import get_verified_order_status
import time

logger = logging.getLogger(__name__)

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is not configured.")

client = genai.Client(api_key=GEMINI_API_KEY)


def test_gemini_connection():
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Introduce yourself in one short sentence."
    )

    return response.text


def ask_pharmahelp(user_message: str):
    system_instruction = (
        "You are PharmaHelp, a pharmacy delivery support assistant. "
        "You help patients with pharmacy delivery orders. "
        "Before retrieving an order, you must obtain both the order ID "
        "and the full name of the patient associated with that order. "
        "If either detail is missing, politely ask the caller for it. "
        "Never invent either detail. "
        "Use get_verified_order_status to retrieve order information. "
        "If verification fails, politely explain that you could not "
        "verify the order. Do not reveal any order information. "
        "Only report information returned by the function."
    )

    start_time = time.perf_counter()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user_message,
        config=types.GenerateContentConfig(
            tools=[get_verified_order_status],
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(disable=True)
            ),
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(
                    mode="AUTO"
                )
            ),
            system_instruction=system_instruction
        )
    )

    elapsed_time = time.perf_counter() - start_time
    print(f"Gemini first response time: {elapsed_time:.2f} seconds")

    if not response.function_calls:
     return response.text or "Could you provide your order number and the patient's full name?"


    try:
        function_call = response.function_calls[0]

        if function_call.name != "get_verified_order_status":
            return "I couldn't process that request."

        tool_result = get_verified_order_status(
            **function_call.args
     )

    except Exception:
        logger.exception("Failed to execute PharmaHelp function")
        return "I'm sorry, I couldn't complete that request. Please try again."


    function_response_part = types.Part.from_function_response(
        name=function_call.name,
        response={"result": tool_result}
    )

    function_response_content = types.Content(
        role="user",
        parts=[function_response_part]
    )

    try:
        final_response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=user_message)]
                ),
                response.candidates[0].content,
                function_response_content
            ],
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )

        return final_response.text

    except Exception:
        logger.exception("Failed to generate final Gemini response")
        return "I'm sorry, I'm having trouble responding right now. Please try again."
