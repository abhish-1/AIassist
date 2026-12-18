from pathlib import Path
from fastmcp import Client
import asyncio
SERVER = "mcp-server/utility_server.py"

async def main():
    async with Client(Path(SERVER)) as client:
        tools= await client.list_tools()
        print(f"{SERVER} has {len(tools)} tool(s)")


        for tool in tools:
            print( "tool :", tool.name)
            print("description:", tool.description)
            print("Inputs :", tool.input_schema)

            result = await client.call_tool(tool.name)
            print("Result ", (result))
            print()

asyncio.run(main())