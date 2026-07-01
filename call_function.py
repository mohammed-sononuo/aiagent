import json
from typing import Callable
from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python
from functions.write_file import schema_write_file, write_file


def _type_to_json_type(t):
    mapping = {
        types.Type.STRING: "string",
        types.Type.NUMBER: "number",
        types.Type.INTEGER: "integer",
        types.Type.BOOLEAN: "boolean",
        types.Type.ARRAY: "array",
        types.Type.OBJECT: "object",
    }
    return mapping.get(t, "string")


def _schema_to_dict(schema):
    """يحول google.genai.types.Schema إلى JSON schema عادي (صيغة OpenAI)."""
    if schema is None:
        return {"type": "object", "properties": {}}

    result = {}
    if getattr(schema, "type", None) is not None:
        result["type"] = _type_to_json_type(schema.type)
    if getattr(schema, "description", None):
        result["description"] = schema.description
    if getattr(schema, "enum", None):
        result["enum"] = schema.enum
    if getattr(schema, "properties", None):
        result["properties"] = {
            k: _schema_to_dict(v) for k, v in schema.properties.items()
        }
    if getattr(schema, "required", None):
        result["required"] = schema.required
    if getattr(schema, "items", None):
        result["items"] = _schema_to_dict(schema.items)

    return result


def _function_declaration_to_openai_tool(fd: types.FunctionDeclaration) -> dict:
    return {
        "type": "function",
        "function": {
            "name": fd.name,
            "description": fd.description or "",
            "parameters": _schema_to_dict(fd.parameters),
        },
    }


_schemas = [
    schema_get_files_info,
    schema_get_file_content,
    schema_run_python_file,
    schema_write_file,
]

# قائمة tools بصيغة OpenAI/OpenRouter
available_functions = [_function_declaration_to_openai_tool(fd) for fd in _schemas]

function_map: dict[str, Callable[..., str]] = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python,
}


def call_function(tool_call, verbose: bool = False) -> dict:
    """tool_call هو كائن من نوع openai ChatCompletionMessageToolCall"""
    function_name = tool_call.function.name or ""

    try:
        args = json.loads(tool_call.function.arguments) if tool_call.function.arguments else {}
    except json.JSONDecodeError:
        args = {}

    if verbose:
        print(f"Calling function: {function_name}({args})")
    else:
        print(f"Calling function: {function_name}")

    if function_name not in function_map:
        return {"error": f"Unknown function: {function_name}"}

    args["working_directory"] = "./calculator"

    try:
        function_to_call = function_map[function_name]
        function_result = function_to_call(**args)
        return {"result": function_result}
    except Exception as e:
        return {"error": f"Error executing function: {str(e)}"}