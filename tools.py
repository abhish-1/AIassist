from datetime import datetime
import json
import requests
from Utilities.utilities import log

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_temperature(city):
    url = f"https://wttr.in/{city}?format=2"
    response = requests.get(url, timeout=15)
    response.raise_for_status()  # Raise an error for bad responses
    return response.text

def getUserCity():
    return "Hyderabad"

def run_tool(tool_call):
    func_name  = tool_call.function.name
    try:
        func_args = json.loads(tool_call.function.arguments or "{}")
        log(f"Running tool: {func_name} with arguments: {func_args}")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP.get(func_name)
        
        result = fn(**func_args)
    except Exception as e:
        log(f"Error running tool {func_name}: {e}")
        result = f"Error: {str(e)}"
    log(f"Tool {func_name} returned: {result}")
    return result
                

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
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP ={
    "get_current_time": get_current_time,
    "get_city_temperature": get_city_temperature,
    "getUserCity": getUserCity
}