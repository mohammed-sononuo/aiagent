import os
import time
import json
from dotenv import load_dotenv
from openai import OpenAI
import openai
import argparse

from prompts import system_prompt
from call_function import available_functions, call_function

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

load_dotenv()

api_key = os.environ.get("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY not found in .env")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1",
)

openai.api_key = api_key
os.environ.setdefault("OPENAI_API_KEY", api_key)

MODEL = "llama-3.3-70b-versatile"

messages = [
    {
        "role": "system", 
        "content": system_prompt + "\n\nCRITICAL: You must ONLY respond with tool calls when a tool needs to be used. DO NOT provide any explanations, thoughts, introductory text, or markdown code blocks. If you need to write or modify a file, execute the tool immediately with clean arguments. Do not talk."
    },
    {"role": "user", "content": args.user_prompt},
]

def format_tools_for_openai(functions_dict):
    tools = []
    for func_name, func_obj in functions_dict.items():
        tools.append({
            "type": "function",
            "function": {
                "name": func_name,
                "description": getattr(func_obj, "__doc__", "") or f"Execute {func_name}",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        })
    return tools


openrouter_tools = (
    available_functions
    if isinstance(available_functions, list)
    else format_tools_for_openai(available_functions)
)

def generate_with_retry(model, messages, tools, max_retries=5, max_tokens=1024):
    for attempt in range(max_retries):
        try:
            return client.chat.completions.create(
                model=model,
                messages=messages,
                tools=tools if tools else None,
                temperature=0.0,
                max_tokens=max_tokens,
            )
        except openai.APIStatusError as e:
            status = getattr(e, "status_code", None)
            print(f"API error: status={status}, error={e}")

            if status == 429 and attempt < max_retries - 1:
                wait_time = 20 * (attempt + 1)
                print(f"Rate limited. Waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise

max_turns = 20

for turn in range(max_turns):
    time.sleep(1)

    response = generate_with_retry(MODEL, messages, openrouter_tools)

    if response.usage is None:
        raise RuntimeError("Usage metadata missing")

    choice = response.choices[0]
    message = choice.message

    messages.append(message)

    if message.tool_calls:
        for tool_call in message.tool_calls:
            print(f"Calling function: {tool_call.function.name}")

            function_call_result = call_function(
                tool_call,
                verbose=args.verbose
            )

            result_text = ""
            if "result" in function_call_result:
                result_text = str(function_call_result["result"])
            elif "error" in function_call_result:
                result_text = str(function_call_result["error"])

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": tool_call.function.name,
                "content": result_text,
            })

    else:
        print(message.content)
        break