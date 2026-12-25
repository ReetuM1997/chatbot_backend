import os
from groq import Groq
from .prompts import SYSTEM_PROMPT


def generate_ai_response(conversation_messages):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("Groq API key is not configured.")

    client = Groq(api_key=api_key)

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    messages.extend(conversation_messages)

    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL"),
        messages=messages
    )

    return response.choices[0].message.content


def generate_conversation_title(first_message):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("Groq API key is not configured.")

    client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL"),
        messages=[
            {
                "role": "system",
                "content": (
                    "Generate a short, meaningful title for a chatbot "
                    "conversation based on the user's first message. "
                    "Use 3 to 6 words. Return only the title, "
                    "without quotation marks or explanation."
                )
            },
            {
                "role": "user",
                "content": first_message
            }
        ]
    )

    title = response.choices[0].message.content

    if not title or not title.strip():
        raise ValueError("AI returned an empty conversation title.")

    return title.strip().strip('"')
