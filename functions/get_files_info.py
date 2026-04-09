import os
from google import genai
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        # Will be True or False
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        # print(f"Results for {"current" if directory == "." else f"'{directory}'" } directory:")
        if valid_target_dir is False:
            return f'    Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if os.path.isdir(target_dir) is False:
            return f'    Error: "{directory}" is not a directory'
        file_list = []
        for file in os.listdir(target_dir):
            filePath = target_dir + '/' + file
            file_list.append(f"  - {file}: file_size={os.path.getsize(filePath)} bytes, is_dir={os.path.isdir(filePath)}")
        return "\n".join(file_list)
    except Exception as e:
        return "    Error: Something went wrong"
