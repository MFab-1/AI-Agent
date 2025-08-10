import os
from google.genai import types

def write_file(working_directory, file_path, content):
    #Creating the path
    path_limit = os.path.abspath(working_directory)
    joined = os.path.join(working_directory, file_path)
    absolute = os.path.abspath(joined)

    #Checking if we are inside the limit
    if not absolute.startswith(path_limit):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    
    #Checking if the file exists
    if not os.path.exists(absolute):
        #If not, create it if we can
        try:
            os.makedirs(os.path.dirname(absolute), exist_ok=True)
        except Exception as e:
            return f"Error: creating directory: {e}"
    #Check if the file_path is not a directory
    if os.path.exists(absolute) and os.path.isdir(absolute):
        return f'Error: "{file_path}" is a directory, not a file'
       
    try:
        with open(absolute, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error creating/writing files {e}"
    
#Creating a schema to teach the LLM how to use the function
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrite a file with the content we want to add, creating a directory and the file if needed while working in the allowed directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file in which we want to write.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content we want to write in the file",
            )
        },
        required=["file_path", "content"]
    ), 
)