import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

def main():
    if len(sys.argv) < 2:
        print("Error: You must provide a prompt as a command-line argument.")
        print("Usage: uv run main.py \"Your prompt here\"")
        sys.exit(1)

    verbose = False
    args = sys.argv[1:]

    if "--verbose" in args:
        verbose = True
        args.remove("--verbose")
    
    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}")

    messages = [types.Content(role = "user", parts = [types.Part(text = user_prompt)])]

    print("Hello from aiagent!")

    max_iterations = 20
    working_directory = "calculator"

    for _ in range(max_iterations):
        response = client.models.generate_content(
            model="gemini-2.0-flash-001",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt
            )
        )
    
        for candidate in response.candidates:
            messages.append(candidate.content)

        if response.function_calls:
            for function_call_part in response.function_calls:
                function_call_result = call_function(function_call_part, verbose=verbose)

                if not (
                    function_call_result.parts
                    and function_call_result.parts[0].function_response
                    and function_call_result.parts[0].function_response.response
                ):
                    raise RuntimeError("Invalid function call result structure")
                
                messages.append(function_call_result)
                
                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
        
        elif response.text:
            print("Final response:")
            print(response.text)
            break

        else:
            print(response.text)

    usage = response.usage_metadata
    if verbose and usage:
        print(f"Prompt tokens: {usage.prompt_token_count}")
        print(f"Response tokens: {usage.candidates_token_count}")

def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    args = function_call_part.args or {}

    if verbose:
        print(f"Calling function: {function_name}({args})")
    else:
        print(f" - Calling function: {function_name}")
    
    args["working_directory"] = "calculator"

    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "write_file": write_file,
        "run_python_file": run_python_file
    }

    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name = function_name,
                    response = {"error": f"Unknow function: {function_name}"},
                )
            ],
        )

    try:
        result = function_map[function_name](**args)
    
    except Exception as e:
        result = f"Error: Exception while executing function: {e}"

    return types.Content(
        role = "tool",
        parts = [types.Part.from_function_response(
            name = function_name,
            response = {"result": result},
        )
        ],
    )

if __name__ == "__main__":
    main()
