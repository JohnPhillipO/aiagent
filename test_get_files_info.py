import os

def get_files_info(working_directory, directory="."):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        # Will be True or False
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        print(f"Results for {"current" if directory == "." else f"'{directory}'" } directory:")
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


print(get_files_info("calculator", "."))
print(get_files_info("calculator", "pkg"))
print(get_files_info("calculator", "/bin"))
print(get_files_info("calculator", "../"))
