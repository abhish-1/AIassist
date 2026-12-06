from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, run_tool, streamProcessor, helper
from os import getenv

MAX_TOOL_ROUNDS = 10

load_dotenv()

client = OpenAI(
    base_url=getenv("BASE_URL"),
    api_key=getenv("API"),
)

message = [] 
message.append({
    "role": "system",
    "content": "You are a assistant and always respond in a straight forward way with a word limit of 100 words."
})

print("Welcome to the AI chat! Type your prompt and press Enter. Type 'exit' to quit.")

while True:
    user_input = input("Enter your prompt: ")
    if user_input.lower() == "exit":
        break

    message.append({"role": "user", "content": user_input})

    stream = client.chat.completions.create(
        model=getenv("MODEL"),
        tools=TOOLS,
        messages=message,
        stream=True
    )
  
    chunkContent = ""
    calls = {}
    finish_reason = None 
    # while streaming this value comes at the end as a whole and not in parts

    # First stream
    chunkContent, finish_reason = streamProcessor(
        stream, message, calls, chunkContent, finish_reason
    )
    
    calls_list = [] # store the tool calls in a list to be sent to the model in the next round

    helper(calls, calls_list, chunkContent, finish_reason, message)

    final_response = chunkContent
    tool_round = 0

    # Tool execution loop
    while finish_reason == "tool_calls" and tool_round < MAX_TOOL_ROUNDS:

        for tool_call in calls_list:
            result = run_tool(tool_call)

            message.append({
                "role": "tool",
                "tool_call_id": tool_call["id"],
                "content": str(result),
            })

        stream1 = client.chat.completions.create(
            model=getenv("MODEL"),
            tools=TOOLS,
            messages=message,
            stream=True
        )

        response = ""
        calls = {}
        finish_reason = None

        # Subsequent streams
        response, finish_reason = streamProcessor(
            stream1, message, calls, response, finish_reason
        )


        calls_list = []

        for key in sorted(calls):
            tool_call = calls[key]

            calls_list.append({
                "id": tool_call.id,
                "type": "function",
                "function": {
                    "name": tool_call.function.name,
                    "arguments": tool_call.function.arguments
                }
            })

        tool_round += 1
        final_response = response

        if finish_reason == "tool_calls":
            message.append({
                "role": "assistant",
                "content": response or None,
                "tool_calls": calls_list
            })
        else:
            message.append({
                "role": "assistant",
                "content": response or None
            })

    if finish_reason == "tool_calls":
        raise RuntimeError(
            f"Model exceeded the maximum of {MAX_TOOL_ROUNDS} tool rounds."
        )

    if finish_reason == "stop" and not final_response:
        raise RuntimeError("Model returned neither a tool call nor a text response.")

    print()