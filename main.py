import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from call_functions import available_functions
from call_functions import available_function_implementations
from system_prompt import system_prompt



def main():
    load_dotenv()

    #Checking the existence of verbose and getting ride of all arguments in the prompt
    verbose = "--verbose" in sys.argv
    args = [arg for arg in sys.argv[1:] if not arg.startswith("--")]

    #Checking if there are some inputs, if no return stoud 
    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)

    #Joining the inputs together and getting it into the LLM
    user_prompt = " ".join(args)
    messages = [
    types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    #Adding an extra line in case of verbose usage
    if verbose:
        print(f"User prompt : {user_prompt} \n")

    #Calling the answer from the model
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    generate_content(client, messages)






def call_function(function_call_part, verbose=False):
    try:
        working_directory = "./calculator"
        #Checking if verbose is True
        if verbose:
            print(f"Calling function: {function_call_part.name}({function_call_part.args})")
        else:
            print(f" - Calling function: {function_call_part.name}")

        #Adding the workind directory in the dictionnary and retrieving the function inside the avalaible ones
        function_call_part.args["working_directory"] = working_directory
        func = available_function_implementations.get(function_call_part.name)

        #Grettig result depending on the existence of the function
        if func == None:
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=function_call_part.name,
                        response={"error": f"Unknown function: {function_call_part.name}"},
                    )
                ],
            )
        else: 
            function_result = func(**function_call_part.args)
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=function_call_part.name,
                        response={"result": function_result},
                    )
                ],
            )
    #Raising an error as types.Content to keep the expected respeonse for the model
    except Exception as e:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Raised error {e}"},
                )
            ]
        )


def generate_content(client, messages):
    for i in range(1, 21):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], system_instruction=system_prompt
                )
            )

            # Add candidates to messages ALWAYS (not just in the else block)
            for candidate in response.candidates:
                messages.append(candidate.content)

            #Printing the answer and the tokens count
            verbose = '--verbose' in sys.argv
            if verbose:
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

            #Getting the answer 
            if response.function_calls:
                for func in response.function_calls:
                    #Calling the function we want
                    calling_func = call_function(func, verbose)
                    #Adding the called function in the list for the model to remember
                    messages.append(calling_func)

                    if not calling_func.parts[0].function_response.response:
                        print("Fatal error")
                        raise RuntimeError("Function response was missing.")
                    if calling_func.parts[0].function_response.response is not None and verbose:
                        print(f"-> {calling_func.parts[0].function_response.response}")
            elif response.text:
                print("The final response is :")
                print(response.text)
                break
                

        except Exception as e:
            print(f"Could not generate an answer from the model {e}") 


if __name__ == "__main__":
    main()
