import os
import subprocess

def run_python_file(working_directory, file_path, args=[]):
    try:
        # Compute absolute paths safely
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        abs_working = os.path.abspath(os.path.join(project_root, working_directory))
        abs_target = os.path.abspath(os.path.join(abs_working, file_path))

        # Ensure file is inside working directory
        if not abs_target.startswith(abs_working):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        # Check file existence
        if not os.path.isfile(abs_target):
            return f'Error: File "{file_path}" not found.'

        # Must be a .py file
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        # Build command: python <file> <args...>
        cmd = ["python", abs_target] + args

        try:
            completed = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=abs_working,
                timeout=30
            )
        except Exception as e:
            return f"Error: executing Python file: {e}"

        # If empty output
        if not completed.stdout and not completed.stderr:
            return "No output produced."

        output = ""

        # Add STDOUT
        if completed.stdout:
            output += f"STDOUT:\n{completed.stdout}"

        # Add STDERR
        if completed.stderr:
            if output:
                output += "\n"
            output += f"STDERR:\n{completed.stderr}"

        # Add non-zero exit code
        if completed.returncode != 0:
            if output:
                output += "\n"
            output += f"Process exited with code {completed.returncode}"

        return output.strip()

    except Exception as e:
        return f"Error: executing Python file: {e}"
