import os
from google.genai import types
from functions.config import MAX_FILE_CHARACTERS

def get_file_content(working_directory, file_path):
    try:
        working_directory_abs = os.path.abspath(working_directory)
        target_path_abs = os.path.abspath(os.path.join(working_directory_abs, file_path))

        common = os.path.commonpath([working_directory_abs, target_path_abs])
        
        if common != working_directory_abs:
            return f"Error: Cannot read '{file_path}' as it is outside the permitted working directory"
        
        if not os.path.isfile(target_path_abs):
            return f"Error: File not found or is not a regular file: {file_path}"
        
        with open(target_path_abs, "r", encoding = "utf-8", errors = "replace") as f:
            content = f.read()

        if len(content) > MAX_FILE_CHARACTERS:
            truncated = content[:MAX_FILE_CHARACTERS]
            truncated += f"\n[...File '{file_path}' truncated at {MAX_FILE_CHARACTERS} characters]"
            return truncated
        
        return content
    
    except Exception as e:
        return f"Error: {e}"
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the contents of the given file within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file to read."
            )
        }
    )
)
        