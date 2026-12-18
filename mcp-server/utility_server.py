from fastmcp import FastMCP
from datetime import datetime
mcp = FastMCP("utility Server")

@mcp.tool(timeout=30.20)
def get_current_time():
    """returns the current date and time"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

mcp.run(show_banner=True)