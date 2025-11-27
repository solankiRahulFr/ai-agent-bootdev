import os

def write_file(working_directory, file_path, content):
    try:
        # Determine absolute path to project root using THIS file
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # Construct absolute working directory
        abs_working = os.path.abspath(os.path.join(project_root, working_directory))

        # Construct absolute path for target file
        abs_target = os.path.abspath(os.path.join(abs_working, file_path))

        # Boundary check
        if not abs_target.startswith(abs_working):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        # Ensure parent directories exist
        parent = os.path.dirname(abs_target)
        try:
            os.makedirs(parent, exist_ok=True)
        except Exception as e:
            return f"Error: {str(e)}"

        # Try writing the file
        try:
            with open(abs_target, "w", encoding="utf-8") as f:
                f.write(content)
        except Exception as e:
            return f"Error: {str(e)}"

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {str(e)}"
