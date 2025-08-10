import subprocess
import os
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    #Creating the path
    path_limit = os.path.abspath(working_directory)
    joined = os.path.join(working_directory, file_path)
    absolute = os.path.abspath(joined)

    if not absolute.startswith(path_limit):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(absolute):
        return f'Error: File "{file_path}" not found.'
    if not absolute.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'
    
    try:
        command = [os.sys.executable, absolute, *args]
        completed_process = subprocess.run(
            command,
            timeout=30,
            capture_output=True,
            text=True,
            cwd= path_limit)

        returned_string = ""
        if completed_process.stdout:
            returned_string += f"STDOUT: \n{completed_process.stdout} \n"
        if completed_process.stderr:
            returned_string += f"STDERR: \n{completed_process.stderr} \n"
        if completed_process.returncode != 0:
            returned_string += f"\nProcess exited with code {completed_process.returncode} \n"
        if not returned_string:
            return "No output produced."
        return returned_string

    except Exception as e:
        return f"Error: executing Python file: {e}"
    
#Creating a schema to teach the LLM how to use the function
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a pyhton file after checking if we are in the correct directory, as well as if the file is a python program.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file from which we want to run the program.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="A list that might contain strings we want to add before we run the program",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="A single argument to be passed to the program"
                )
            )
        },
        required=["file_path"]
    ), 
)