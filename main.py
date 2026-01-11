import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import call_function
from prompts import system_prompt

from functions.get_file_content import schema_get_file_content
from functions.get_files_info import schema_get_files_info
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file


available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)


def main():
    parser = argparse.ArgumentParser(description="AI Code Assistant")
    parser.add_argument("user_prompt", type=str, help="Prompt to send to Gemini")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    client = genai.Client(api_key=api_key)

    messages = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")

    generate_content(client, messages, args.verbose)


def generate_content(client, messages, verbose):
    MAX_ITERATIONS = 20

    for _ in range(MAX_ITERATIONS):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
            ),
        )

        if not response.candidates:
            raise RuntimeError("No candidates returned from model")

        for candidate in response.candidates:
            if candidate.content:
                messages.append(candidate.content)

        if not response.function_calls:
            print("Final response:")
            print(response.text)
            return

        function_responses = []

        for function_call_obj in response.function_calls:
            function_call_result = call_function(
                function_call_obj, verbose=verbose
            )

            if not function_call_result.parts:
                raise RuntimeError("Function call returned no parts")

            function_response = function_call_result.parts[0].function_response
            if function_response is None or function_response.response is None:
                raise RuntimeError("Malformed function response")

            function_responses.append(function_call_result.parts[0])

            if verbose:
                print(f"-> {function_response.response}")

        messages.append(
            types.Content(
                role="user",
                parts=function_responses,
            )
        )

    print("Agent failed to complete task within iteration limit.")
    raise SystemExit(1)

    if not response.usage_metadata:
        raise RuntimeError("Gemini API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    if not response.function_calls:
        print("Response:")
        print(response.text)
        return

    function_results = []

    for function_call_obj in response.function_calls:
        function_call_result = call_function(function_call_obj, verbose=verbose)

        if not function_call_result.parts:
            raise RuntimeError("Function call returned no parts")

        function_response = function_call_result.parts[0].function_response
        if function_response is None:
            raise RuntimeError("Missing function response")

        if function_response.response is None:
            raise RuntimeError("Missing response payload")

        function_results.append(function_call_result.parts[0])

        if verbose:
            print(f"-> {function_response.response}")


if __name__ == "__main__":
    main()