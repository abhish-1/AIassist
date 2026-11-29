from datetime import datetime
import requests

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_temperature(city):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=15)
    return response.text

def getUserCity():
    return "Hyderabad"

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