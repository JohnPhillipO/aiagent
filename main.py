import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

# -- Get AI Response using User Prompt -- #
def generate_content(client, messages):
    return client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        )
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
    print(f"User prompt: {args.user_prompt}")
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
print("Response:")
# print(response.text)
list_function_calls = []
if response.function_calls:
    if len(response.function_calls) > 1:
        for funciton in response.function_calls:
            list_function_calls.append(f"Calling function: {response.function.name}({response.function.args})")
        print("\n".join(list_function_calls))
    else:
        # print(f"Calling function: {response.function_calls[0].name}({response.function_calls[0].args if response.function_calls[0].args else "{'directory': '.'}"})")
        call_function_result = call_function(response.function_calls[0], args.verbose)
        if len(call_function_result.parts) == 0:
            raise Exception("call_function().parts was empty")
        if call_function_result.parts[0].function_response is None:
            raise Exception("Function response was None, should return FunctionResponse obj")
        if call_function_result.parts[0].function_response.response is None:
            raise Exception("The actual function response when calling was None")
        # Saving the function result for later
        funciton_results_lists = []
        funciton_results_lists.append(call_function_result.parts[0])
        if args.verbose:
            print(f"-> {call_function_result.parts[0].function_response.response}")
