import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional command-line arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Python file path relative to working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING
                ),
                description="Optional list of command-line arguments"
            ),
        },
        required=["file_path"]
    ),
)

def run_python(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        abs_working_dir = os.path.abspath(working_directory)
        
        combined_path = os.path.normpath(os.path.join(working_directory, file_path))
        abs_file_path = os.path.abspath(combined_path)

        if not abs_file_path.startswith(abs_working_dir):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", abs_file_path]
        if args:
            command.extend(args)

        result = subprocess.run(
            command,
            cwd=abs_working_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=30
        )

        output_lines = []
        
        if result.returncode != 0:
            output_lines.append(f"Process exited with code {result.returncode}")

        if not result.stdout and not result.stderr:
            output_lines.append("No output produced")
        else:
            if result.stdout:
                output_lines.append(f"STDOUT:\n{result.stdout.strip()}")
            if result.stderr:
                output_lines.append(f"STDERR:\n{result.stderr.strip()}")

        return "\n".join(output_lines)

    except Exception as e:
        return f"Error: executing Python file: {str(e)}"