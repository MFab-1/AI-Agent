import os
from .config import MAX_CHAR
from google import genai
from google.genai import types

def get_files_info(working_directory, directory="."):
    #Creating the path
    path_limit = os.path.abspath(working_directory)
    joined = os.path.join(working_directory, directory)
    absolute = os.path.abspath(joined)

    #Checking if the directory is within the limit and if it is a directory
    if not absolute.startswith(path_limit):
        return f'Result for {directory}: \n Error: Cannot list "{directory}" as it is outside the permitted working directory \n'
    if not os.path.isdir(absolute):
        return f'Result for {directory}: \n Error: "{directory}" is not a directory \n'

    try:
        list_dir = os.listdir(absolute)
        result = ""
        for position in list_dir:
            name = position
            path_to_position = os.path.join(absolute, position)
            size = os.path.getsize(path_to_position)
            type_file = os.path.isdir(path_to_position)
            description = f"- {name}: file_size={size} bytes, is_dir={type_file}"
            result += description + "\n"
        return result 
    except Exception as e:
        return f"Error listing files {e}"

#Creating a schema to teach the LLM how to use the function
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)
