from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, run_tool, streamProcessor, helper
from os import getenv
from memory import list_chats
from memory import load_chat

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

chat_file_path = None  # path that stores current file
existing_chats=list_chats()

def show_chats(chat):
    chat_number = 1
    for chat in chats:
        print(f"{chat_number}.{chat['title']} ({len(chat['messages'])} messages)")
        chat_number+=1


if existing_chats:
    last_chat= existing_chats[0]
    answer=input(f"Do you want to continue the last chat titled '{last_chat['title']}'? (y/n): ")
    
    if answer.lower() == "y":
        data = load_chat(last_chat["path"])
        if data is not None:
            message.append(data["messages"])
            chat_file_path = last_chat["path"]
            print(f"Continuing chat from {chat_file_path}.")

while True:
    user_input = input("Enter your prompt: ")
    if user_input.lower() == "exit":
        break

    #Now user can also send command like /new, /chats, /resume, /NEW, /CHATS etc
    command = user_input.strip().lower()

    if command == "/new":
        message = []
        print("Started a new chat, the old one is still saved.")
        continue

    if command == "/chats": 
        chats = list_chats()
        if chats:
            show_chats(chats)
        else:
            print("No saved chats yet")
            continue       

    if command == "/resume":
        chats = list_chats()
        if not chats:
            print("No chats to resume.")
            continue

        show_chats(chats)
        choice = input("chat number to resume(enter to cancel)")
        choice = choice.strip()
        if not choice.isdigit() or not (1<= int(choice)<= len(chats)):
            print("Cancelled. Invalid")
            continue

        picked_chat = chats [int(choice)-1]
        data = load_chat(picked_chat["path"])
        if data is None:
            print("That chat couldnt be loaded.")
            continue

        messages = data["messages"]
        chat_file_path=picked_chat["path"]
        print("resumed")
        continue

    message.append({"role": "user", "content": user_input})

    stream = client.chat.completions.create(
        model=getenv("MODEL"),
        tools=TOOLS,
        messages=message,
        stream=True
    )
  
    chunkContent = "" # a string, immutable structure in python
    calls = {}
    finish_reason = None 
    # while streaming finish_reason comes at the end as a whole and not in parts

    # First stream -> the reason we have chunkcontent and  finishreason as return variables bocz both are 
    # string and strings are immutable in py, if we make changes inside the function they wont persist
    # better to return both of these.

    chunkContent, finish_reason = streamProcessor(
        stream, calls, chunkContent, finish_reason
    )
    
    calls_list = [] # store the tool calls in a list to be sent to the model in the next round

    helper(calls, calls_list, chunkContent, finish_reason, message)
    # iT JUST creates the call_list to list the tool required.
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