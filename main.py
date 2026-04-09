import os
import argparse
import sys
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

def main():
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

    list_function_calls = []
    function_results_lists = []
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    num_of_iterations = 0

    for _ in range(20):
        # Get response from AI
        response = generate_content(client, messages)
        if len(response.candidates) > 0:
            for candidates in response.candidates:
                messages.append(candidates.content)

        # -- Check if response was good -- #
        if response.usage_metadata == None:
            raise RuntimeError("Invalid Response")

        ## Print output
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        # print("Response:")
        # print(response.text)
        num_of_iterations += 1
        if num_of_iterations >= 20:
            print("Max number of iterations reached, and didn't get final response...")
            sys.exit(1)

        if response.function_calls:
            if len(response.function_calls) > 1:
                for funciton in response.function_calls:
                    # Alreay printing this in call_function()
                    # list_function_calls.append(f"- Calling function: {response.function.name}({response.function.args})")
                    # Call function invdividually
                    function_result = call_function(function, args.verbose)
                    if len(function_result.parts) == 0:
                        raise Exception("call_function().parts was empty")
                    if function_result.parts[0].function_response is None:
                        raise Exception("Function response was None, should return FunctionResponse obj")
                    if function_result.parts[0].function_response.response is None:
                        raise Exception("The actual function response when calling was None")
                    function_result.append(function_result.parts[0])
                    messages.append(types.Content(role="user", parts=function_results_lists))
                    # if args.verbose:
                    #     print(f"-> {function_result.parts[0].function_response.response}")
                # print("\n".join(list_function_calls))
            else:
                # print(f"Calling function: {response.function_calls[0].name}({response.function_calls[0].args if response.function_calls[0].args else "{'directory': '.'}"})")
                function_result = call_function(response.function_calls[0], args.verbose)
                if len(function_result.parts) == 0:
                    raise Exception("call_function().parts was empty")
                if function_result.parts[0].function_response is None:
                    raise Exception("Function response was None, should return FunctionResponse obj")
                if function_result.parts[0].function_response.response is None:
                    raise Exception("The actual function response when calling was None")
                # Saving the function result for later
                function_results_lists.append(function_result.parts[0])
                messages.append(types.Content(role="user", parts=function_results_lists))
                # if args.verbose:
                #     print(f"-> {function_result.parts[0].function_response.response}")
        else:
            # Assume Done running functions:
            # NOTE: ASK IN PROMPT TO GIVE A SUMMARY OF FINAL RESULT.
            print(f"Final Response:\n{response.text}")
            break
main()
