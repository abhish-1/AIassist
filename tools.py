from datetime import datetime
import json
import requests
from Utilities.utilities import log
from types import SimpleNamespace
import chromaDBTest
import rag

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_temperature(city):
    url = f"https://wttr.in/{city}?format=2"
    response = requests.get(url, timeout=15)
    response.raise_for_status()  # Raise an error for bad responses
    return response.text

def getUserCity():
    return "Hyderabad"

# take in the function name and the parameters and run the function and return the result but firstly break it into a function and uses it to fetch result and return it
def run_tool(tool_call):
    func_name = tool_call["function"]["name"]
    try:
        func_args = json.loads(tool_call["function"]["arguments"] or "{}")
        log(f"Running tool: {func_name} with arguments: {func_args}")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP.get(func_name)
        
        result = fn(**func_args)
    except Exception as e:
        log(f"Error running tool {func_name}: {e}")
        result = f"Error: {str(e)}"
    log(f"Tool {func_name} returned: {result}")
    return result

def getRelevantDocuments(query, top_k=3):
    # return rag.getRelevantDocuments(query)
    return chromaDBTest.getDetails(query)

def streamProcessor(stream,message,calls,chunkContent,finish_reason):
    for chunk in stream:
        if not chunk.choices:
            continue

        delta = chunk.choices[0].delta

        chunkContent += delta.content or ""
        if delta.content:
                print(delta.content, end="", flush=True)  #no printing here as it will be printed in the next stream after tool execution
        
        if chunk.choices[0].finish_reason:
            finish_reason = chunk.choices[0].finish_reason

        for tc in (delta.tool_calls or []):
            obj = calls.setdefault(
                tc.index,
                SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
            )

            if tc.id:
                obj.id = tc.id
            if tc.function and tc.function.name:
                obj.function.name += tc.function.name
            if tc.function and tc.function.arguments:
                obj.function.arguments += tc.function.arguments

    return chunkContent, finish_reason
                
def helper(calls, calls_list, chunkContent, finish_reason, message):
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

    if finish_reason == "tool_calls":
        message.append({
            "role": "assistant",
            "content": chunkContent or None,
            "tool_calls": calls_list
        })
    else:
        message.append({
            "role": "assistant",
            "content": chunkContent or None
        })
    

#Tools
TOOLS = [
    {
        "type" : "function",
        "function" :{
            "name" : "get_current_time",
            "description" : "Get the current date and time in the format YYYY-MM-DD HH:MM:SS",
            "parameters" :{
                "type" : "object",
                "properties":{} #can take no parameter islie required" wali list nahi hai as nothing's compulsory
            },
        }

    },

    {
        "type": "function",
        "function": {
            "name": "get_city_temperature",
            "description": "Retrieves current temperature for the given location.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City to get the temperature for."
                    },
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "getUserCity",
            "description": "Get the city of the user.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "getRelevantDocuments",
            "description": "Retrieves relevant documents based on the provided query related to leaves in the company.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The query to search for relevant documents."
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of top relevant documents to retrieve.",
                        "default": 3
                    }
                },
                "required": ["query"]
            }
        }

    }
]

FUNCTION_NAME_TO_FUNCTION_MAP ={
    "get_current_time": get_current_time,
    "get_city_temperature": get_city_temperature,
    "getUserCity": getUserCity,
    "getRelevantDocuments": getRelevantDocuments
}