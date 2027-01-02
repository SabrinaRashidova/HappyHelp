import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.orders import get_order_status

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
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user_message,
        config=types.GenerateContentConfig(
            tools=[get_order_status],
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(
                    mode="ANY"
                )
            ),
            system_instruction=(
                "You are PharmaHelp, a pharmacy delivery support assistant. "
                "Always use the get_order_status function to answer questions "
                "about order status. Never invent or guess order information. "
                "If the function returns None, clearly tell the caller that "
                "the order was not found. Only report information returned "
                "by the function."
            )
        )
    )

    return response.text