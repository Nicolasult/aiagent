import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    try:

        working_directory_abs = os.path.abspath(working_directory)
        target_path_abs = os.path.abspath(os.path.join(working_directory_abs, file_path))

        common = os.path.commonpath([working_directory_abs, target_path_abs])
        
        if common != working_directory_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.exists(target_path_abs):
            return f'Error: File "{file_path}" not found.'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'
        
        command = ["python", target_path_abs] + args

        result = subprocess.run(
            command,
            cwd=working_directory_abs,
            capture_output=True,
            text=True,
            timeout=30
        )

        output = []

        if result.stdout.strip():
            output.append("STDOUT:\n" + result.stdout.strip())
        if result.stderr.strip():
            output.append("STDERR:\n" + result.stderr.strip())
        
        if result.returncode != 0:
            output.append(f'Process exited with code {result.returncode}')
        
        if not output:
            return 'No output produced.'
        
        return "\n".join(output)
    
    except Exception as e:
        return f'Error: executing Python file: {e}'

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional command line arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the Python file to execute."
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of command-line arguments to pass to the Python file."
            ),
        },
    )
)
