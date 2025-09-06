import sys
import os
from config import system_prompt
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function



def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    

    args = sys.argv[1:]
    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)

    # find first non-flag token (start of prompt)
    first_non_flag_idx = next((i for i, a in enumerate(args) if not a.startswith("--")), None)
    if first_non_flag_idx is None:
        print("Error: Please provide a prompt before flags.")
        sys.exit(1)

    # enforce: no flags before the prompt
    if any(a.startswith("--") for a in args[:first_non_flag_idx]):
        print("Error: --verbose must come after the prompt.")
        sys.exit(1)

    # verbose only allowed after the first prompt token
    verbose = any(a == "--verbose" for a in args[first_non_flag_idx + 1:])

    # prompt is all non-flag tokens (allows multi-word prompts)
    prompt_parts = [a for a in args if not a.startswith("--")]
    user_prompt = " ".join(prompt_parts)

    if verbose:
        print(f"User prompt: {user_prompt}")

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info, schema_get_file_content, schema_run_python_file, schema_write_file, 
        ]
    )

    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    max_iters = 20
    for _ in range(max_iters):

        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt),
            )

            for cand in response.candidates or []:
                if cand.content:
                    messages.append(cand.content)

            if verbose:
                print("Prompt tokens:", response.usage_metadata.prompt_token_count)
                print("Response tokens:", response.usage_metadata.candidates_token_count)
    
            if response.function_calls is not None and len(response.function_calls) > 0:

                for f in response.function_calls:
            
                    function_call_result = call_function(f, verbose)

            

                    if len(function_call_result.parts) > 0 and hasattr(function_call_result.parts[0], "function_response") and function_call_result.parts[0].function_response is not None and function_call_result.parts[0].function_response.response is not None:

                        if verbose:
                            print(f"-> {function_call_result.parts[0].function_response.response}")

                        messages.append(
                        types.Content(
                            role="user",
                            parts=function_call_result.parts,  # this should already be Parts with function_response
                        )
                    )                                      

                    else:
                        raise Exception("Fatal Error: No Response")
            
            is_done = (not response.function_calls) and bool(getattr(response, "text", None))
            if is_done:
                print("Final response:")
                print(response.text)
                break

        except Exception as e:
            if verbose:
                print(f"Error: {e}")
        # decide: continue or break; usually continue to let agent recover
            continue 
        
            
    else:
        print("Response:")
        print(response.text)


if __name__ == "__main__":
    main()
