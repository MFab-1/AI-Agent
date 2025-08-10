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
