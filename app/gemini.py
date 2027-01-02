import os
import logging

from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.orders import (
    get_order_status,
    mark_order_ready,
    create_delivery_issue
)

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
        "Only report order information returned by the database function.Say thank you for using PharmaHelp at the end of your response. "
        "If the function reports that an order was not found, tell the "
        "caller that the order was not found. Never invent order details."
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user_message,
        config=types.GenerateContentConfig(
            tools=[get_order_status, mark_order_ready, create_delivery_issue],
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(disable=True)
            ),
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(
                    mode="ANY"
                )
            ),
            system_instruction=system_instruction
        )
    )

    if not response.function_calls:
        return "I couldn't process that request."

    
    try:
        function_call = response.function_calls[0]

        if function_call.name == "get_order_status":
            function_result = get_order_status(
                **function_call.args
            )

            if function_result is None:
                tool_result = {
                    "found": False,
                    "message": "Order not found."
                }
            else:
                tool_result = {
                    "found": True,
                    "order": function_result
                }

        elif function_call.name == "mark_order_ready":
            function_result = mark_order_ready(
                **function_call.args
            )

            if function_result is None:
                tool_result = {
                    "success": False,
                    "message": "Order not found."
                }
            else:
                tool_result = {
                    "success": True,
                    "order": function_result
                }
        elif function_call.name == "create_delivery_issue":
            function_result = create_delivery_issue(
                **function_call.args
            )

            if function_result is None:
                tool_result = {
                    "success": False,
                    "message": "Order not found."
                }
            else:
                tool_result = {
                    "success": True,
                    "issue": function_result
                }

        else:
            return "I couldn't process that request."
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
