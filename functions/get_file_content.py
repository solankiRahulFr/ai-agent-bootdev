import os
MAX_FILE_CONTENT_CHARS = 10000

def get_file_content(working_directory, file_path):
    try:
        # Determine the absolute path to the project root using THIS file's location
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # working_directory is inside project_root
        abs_working = os.path.abspath(os.path.join(project_root, working_directory))

        # file_path is inside working_directory
        abs_target = os.path.abspath(os.path.join(abs_working, file_path))

        # Check boundary
        if not abs_target.startswith(abs_working):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        # Check file exists
        if not os.path.isfile(abs_target):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        # Read file
        try:
            with open(abs_target, "r", encoding="utf-8", errors="replace") as f:
                contents = f.read()
        except Exception as e:
            return f"Error: {str(e)}"

        # Truncate if needed
        if len(contents) > MAX_FILE_CONTENT_CHARS:
            contents = (
                contents[:MAX_FILE_CONTENT_CHARS]
                + f'[...File "{file_path}" truncated at {MAX_FILE_CONTENT_CHARS} characters]'
            )

        return contents

    except Exception as e:
        return f"Error: {str(e)}"