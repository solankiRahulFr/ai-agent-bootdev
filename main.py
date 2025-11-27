import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types
from functions.get_files_info import schema_get_files_info, schema_get_file_content, schema_write_file, schema_run_python_file
from functions.call_function import call_function

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file
    ]
)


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
    verbose = "--verbose" in sys.argv

    pos_arg = [arg for arg in sys.argv[1:] if not arg.startswith("--")]
    # Ensure a prompt was provided
    if len(pos_arg) == 0:
        print("Error: No prompt provided.\nUsage: uv run main.py \"your prompt here\" [--verbose]")
        sys.exit(1)

    # Join all following args into a single prompt string
    prompt = " ".join(sys.argv[1:])
    
    # Load variables from .env
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables.")

    # Initialize Gemini client
    client = genai.Client(api_key=api_key)

    messages = [
        types.Content(
            role="user",
            parts=[types.Part(text=prompt)]
        )
    ]

    # Agentic loop with max 20 iterations
    max_iterations = 20
    
    for iteration in range(max_iterations):
        try:
            # Generate content with full message history
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt
                )
            )

            # Add each candidate's content to messages
            for candidate in response.candidates:
                messages.append(candidate.content)

            # Check if we're done (no function calls and has text response)
            has_function_calls = any(
                candidate.content.parts and 
                any(hasattr(part, 'function_call') and part.function_call for part in candidate.content.parts)
                for candidate in response.candidates
            )
            
            if not has_function_calls and response.text:
                print("Final response:")
                print(response.text)
                break

            # Process function calls if any
            if response.function_calls:
                function_responses = []
                
                for fn_call in response.function_calls:
                    # Call the helper
                    result_content = call_function(fn_call, verbose=verbose)
                    
                    # Ensure the result is valid
                    if not hasattr(result_content.parts[0], "function_response") or not result_content.parts[0].function_response.response:
                        raise RuntimeError("Fatal: function call did not return a valid response")
                    
                    # Store for later
                    function_responses.append(result_content.parts[0])
                
                # Convert function responses to a user message and append
                function_message = types.Content(
                    role="user",
                    parts=function_responses
                )
                messages.append(function_message)

            # If verbose mode, print details
            if verbose:
                usage = response.usage_metadata
                print(f"Iteration {iteration + 1}:")
                print(f"Prompt tokens: {usage.prompt_token_count}")
                print(f"Response tokens: {usage.candidates_token_count}")
                print()

        except Exception as e:
            print(f"Error during iteration {iteration + 1}: {e}")
            sys.exit(1)
    
    else:
        # This runs if we exhausted all iterations without breaking
        print(f"Warning: Reached maximum iterations ({max_iterations}) without completing the task.")


if __name__ == "__main__":
    main()