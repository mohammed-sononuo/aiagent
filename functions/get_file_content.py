import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the contents of a file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file relative to working directory"
            )
        },
        required=["file_path"]
    ),
)

def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        
        if os.path.commonpath([working_dir_abs, target_file]) != working_dir_abs:
            return f"Error: Cannot read \"{file_path}\" as it is outside the permitted working directory"
            
        if not os.path.isfile(target_file):
            return f"Error: File not found or is not a regular file: \"{file_path}\""
            
        max_chars = 10000
        
        with open(target_file, "r", encoding="utf-8") as f:
            content = f.read(max_chars)
            if f.read(1):
                content += f"\n...file \"{file_path}\" truncated at {max_chars} characters"
                
        return content
        
    except Exception as e:
        return f"Error: {str(e)}"