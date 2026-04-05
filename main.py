import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

# -- Get AI Response using User Prompt -- #
def generate_content(client, messages):
    return client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages
    )

# -- Get API key for GEMINI AI in .env file -- #
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key == None:
    raise RuntimeError('API Key was not found')

# -- Get User Prompt -- #
parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

# -- Get AI Response using User Prompt -- #
client = genai.Client(api_key=api_key)
# change role to user
messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
response = generate_content(client, messages)

# -- Check if response was good -- #
if response.usage_metadata == None:
    raise RuntimeError("Invalid Response")

## Print output
if args.verbose:
    print(f"User prompt: {"Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."}")
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
print("Response:")
print(response.text)
