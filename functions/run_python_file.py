def run_python_file(working_directory, file_path, args=None):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
    if valid_target_dir is False:
        return f'    Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if os.path.isfile(target_dir) is False:
        return f'    Error: "{file_path}" does not exist or is not a regular file'
    if file_path.endswith('.py'):
        return f'    Error: "{file_path}" is not a Python file'
