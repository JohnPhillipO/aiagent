import os
import subprocess
from google import genai
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the content of a python file with a command in a specific directory relative to the working directory, optinal args are passed only when provided",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to run the file, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optinal arguments added to the command to run the file, will pass None if none are provided"
            )
        },
        required=["file_path"]
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if valid_target_dir is False:
            return f'    Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isfile(target_dir) is False:
            return f'    Error: "{file_path}" does not exist or is not a regular file'
        if target_dir.endswith('.py') is False:
            return f'    Error: "{file_path}" is not a Python file'
        command = ["python3", target_dir]
        if args is not None:
            command.extend(args)
        complete_process = subprocess.run(command, capture_output=True, text=True, timeout=30)
        output_str = []
        if complete_process.returncode != 0:
            output_str.append('Process exited with code X')
        if complete_process.stdout == '':
            output_str.append('STDOUT: No output produced')
        else:
            output_str.append(f'STDOUT: {complete_process.stdout}')

        if complete_process.stderr == '':
            output_str.append('STDERR: No output produced')
        else:
            output_str.append(f'STDERR: {complete_process.stderr}')

        print(output_str)
        return '\n'.join(output_str)
    except Exception as e:
        return f"Error: executing Python file: {e}"
