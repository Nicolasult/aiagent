import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    try:
        working_directory_abs = os.path.abspath(working_directory)
        target_path_abs = os.path.abspath(os.path.join(working_directory_abs, directory))

        common = os.path.commonpath([working_directory_abs, target_path_abs])
        if common != working_directory_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_path_abs):
            return f'Error: "{directory}" is not a directory'

        entries = []
        for entry in os.listdir(target_path_abs):
            full_entry_path = os.path.join(target_path_abs, entry)
            is_dir = os.path.isdir(full_entry_path)
            try:
                size = os.path.getsize(full_entry_path)
            except OSError as e:
                return f"Error: Could not access size of {entry}: {e}"
            entries.append(f'- {entry}: file_size={size} bytes, is_dir={is_dir}')

        return "\n".join(entries)

    except Exception as e:
        return f"Error: {e}"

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



