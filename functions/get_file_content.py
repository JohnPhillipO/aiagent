import os
from google import genai
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Displays the content of a file in a specific directory relative to the working directory, truncated if file has 10000 characters",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to display the files content, relative to the working directory (default is the working directory itself)",
            ),
        },
        required=["file_path"]
    ),
)

MAX_CHARS = 10000

def get_file_content(working_directory, file_path):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if valid_target_dir is False:
            return f'    Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if os.path.isfile(target_dir) is False:
            return f'    Error: File not found or is not a regular file: "{file_path}"'

        # Read the file and return its content strings
        with open(target_dir, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            # Truncation happens:
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return file_content_string

    except Exception as e:
        return "    Error: Something went wrong"
