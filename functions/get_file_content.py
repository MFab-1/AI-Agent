import os
from .config import MAX_CHAR
from google.genai import types

def get_file_content(working_directory, file_path):
    #Creating the path
    path_limit = os.path.abspath(working_directory)
    joined = os.path.join(working_directory, file_path)
    absolute = os.path.abspath(joined)

    #Checking if the fikleis within the limit and if it is a file
    if not absolute.startswith(path_limit):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(absolute):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    try:
        with open(absolute, "r") as f:
            file_content_string = f.read()
            if len(file_content_string) > MAX_CHAR:
                file_content_string = file_content_string[:MAX_CHAR] + f'[...File "{file_path}" truncated at 10000 characters]'
        return file_content_string

    except Exception as e:
        return f"Error listing the file {e}"
    

#Creating a schema to teach the LLM how to use the function
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Lists the content of a file to a limit of 10000 characters, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file from which we want to extract the data.",
            ),
        },
    ),
)