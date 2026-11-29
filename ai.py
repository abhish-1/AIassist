import json

from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, FUNCTION_NAME_TO_FUNCTION_MAP
from os import getenv

MAX_TOOL_ROUNDS = 10

load_dotenv() #by default will look for .env file in the current directory

client = OpenAI(
    base_url=getenv("BASE_URL"),
    api_key=getenv("API"),
)
message = []
message.append(
    {
        "role": "system",
        "content": "You are a humourous assistant and always respond in a funny way with a word limit of 100 words."
    }
)
#gave them a (system PROMPT) personality, but yes this itoo costs some tokens, also it might happen that the model
#forgets the personality after a few prompt and again there maybe a case of prompt injection.


print("Welcome to the AI chat! Type your prompt and press Enter. Type 'exit' to quit.")

while True:
    user_input = input("Enter your prompt: ")
    if user_input.lower() == "exit":
        break
    message.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model=getenv("MODEL"),
        tools = TOOLS,
        messages=message 
    )

    # VIMP https://imgs.search.brave.com/ZiWh4dZo1EO7ZjztcyuYcApw5T4lfCZefo8-9zb6xiE/rs:fit:500:0:1:0/g:ce/aHR0cHM6Ly9jZG4u/b3BlbmFpLmNvbS9B/UEkvZG9jcy9pbWFn/ZXMvZnVuY3Rpb24t/Y2FsbGluZy1kaWFn/cmFtLXN0ZXBzLnBu/Zw

    #print(response.choices[0].message.content)

    # ChatCompletion(id='chatcmpl-616', choices=[
    #     Choice(finish_reason='stop', index=0, logprobs=None, 
    #            message=ChatCompletionMessage(
    #                content='Hey! Life’s a series of bad jokes with soggy cereal and existential dread… but hey, I’m here to fix it *before* you eat the last spoon. 😂 So… how’s your Tuesday? (P.S. I’m not judging your questionable life choices. Just… trying not to break your coffee cup.)', 
    #                refusal=None, 
    #                role='assistant', 
    #                annotations=None, 
    #                audio=None, 
    #                function_call=None, 
    #                tool_calls=None,    <--- this is where the tool calls will be present if any tool is called by the model ***********
    #                reasoning='Hmm, user just asked "hey there how is life" with a super casual vibe. Classic greeting! They probably want a quick, playful reply since they specified I\'m supposed to be humorous and under 100 words. \n\n*checks word count limit* Gotta keep it tight but fun. Should avoid overdoing the jokes though - user might just be testing if I\'m responsive. \n\nOoh I\'ll go with that "life is a series of bad jokes" bit because it\'s relatable and sets up the "but I\'m here to fix it" twist. Added "soggy cereal" for visual humor since everyone\'s been there. \n\n*counts words* 49 words! Perfect. Ending with "soggy cereal" feels like a punchy callback to the joke. Hope they smile!\n'
    #                ))], 
    #                created=1795964122, model='qwen3:4b', object='chat.completion', metadata=None, moderation=None, service_tier=None, system_fingerprint='fp_ollama', 
    #                usage=CompletionUsage(completion_tokens=237, prompt_tokens=44, total_tokens=281, completion_tokens_details=None, 
    #                                     prompt_tokens_details=PromptTokensDetails(audio_tokens=None, cache_write_tokens=None, cached_tokens=34, image_tokens=None, 
    #                                                                               text_tokens=None)))
    
    msg= response.choices[0].message

    tool_round = 0
    while msg.tool_calls and tool_round < MAX_TOOL_ROUNDS:
        message.append(msg)

        for tool_call in msg.tool_calls:
            func_name  = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments or "{}")

            fn = FUNCTION_NAME_TO_FUNCTION_MAP.get(func_name)
            if fn is None:
                raise ValueError(f"Unknown tool requested: {func_name}")

            result = fn(**func_args)
            message.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": func_name,
                "content": str(result),
            })

        response = client.chat.completions.create(
            model=getenv("MODEL"),
            tools=TOOLS,
            messages=message 
        )
        msg = response.choices[0].message
        tool_round += 1

    if msg.tool_calls:
        raise RuntimeError(f"Model exceeded the maximum of {MAX_TOOL_ROUNDS} tool rounds.")

    if msg.content is None:
        raise RuntimeError("Model returned neither a tool call nor a text response.")

    message.append({"role": "assistant", "content": msg.content})
    #https://developers.openai.com/api/docs/guides/function-calling?api-mode=responses



    print(msg.content)
    