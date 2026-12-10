import os
import json
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

CHAT_FOLDER = os.getenv("CHAT_FOLDER")

def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []

    chats=[]
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue
        path = os.path.join(CHAT_FOLDER, chat_file_name)
        if os.path.getsize(path) == 0:
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
            path = os.path.join(CHAT_FOLDER, f"chat_{timestamp}.json")
            os.rename(os.path.join(CHAT_FOLDER, chat_file_name), path)
            save_chat(path, [])

        data = load_chat(path)
        if data is None:
            print("skipped chat file due to error:", path)
            continue
        chats.append({
            "path": path,
            "title": data.get("title"),
            "updated": data.get("updated"),
            "count": len(data.get("messages", []))
        })
    chats.sort(key=lambda chat: chat["updated"], reverse=True)
    return chats

def load_chat(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data

def save_chat(path, messages): #path is a string containg the address of the file.
    os.makedirs(CHAT_FOLDER, exist_ok=True) #make a chain of directory at required location if it doesn't exist already

    if path is None:
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        path = os.path.join(CHAT_FOLDER, f"chat_{timestamp}.json")
        # creates teh file path chatfolder is location to get the current location of the folder.

    data = {
        "title": messages[0]["content"] if messages else "Untitled",
        "updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages": messages
    }
    tmp_path = path + ".tmp" #a new extension (.tmp), it is actually a new file a;togerther used for this very readm replace stuff, both these files coexist
    with open(tmp_path, "w", encoding="utf-8") as f:  #w will overwrite the file if it already exists
        json.dump(data, f, ensure_ascii=False, indent=4)
    os.replace(tmp_path, path)
    # Why replace and not dump? because if the program crashes while writing, we don't want to corrupt the existing chat file. Using a temporary file and then replacing it ensures that the original file remains intact until the new data is fully written.

    return path

