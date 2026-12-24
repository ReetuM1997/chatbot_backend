import os
from openai import OpenAI


def generate_ai_response(user_message):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OpenAI API key is not configured.")

    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.3-astra"),
        instructions="You are a helpful AI assistant. Give clear and accurate answers.",
        input=user_message
    )

    return response.output_text