import httpx
import asyncio
from typing import Any
from fastmcp import FastMCP

mcp=FastMCP(
    name="weather mcp server",
)

NWS_API_BASE = "https://wttr.in"

async def make_weather_request(url: str) -> str:
    """Make a request to the weather API with p"""

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, timeout=30)
            response.raise_for_status()
            return response.text
        except Exception as e:
            return f"Error occured during api call : {str(e)}"

@mcp.tool()
async def get_weather_forecst(city_name:str) -> str:
    """Get weather forecast for a location.

    Args:
        city_name: name of the city to check weather forcaste
    """

    request_url = f"{NWS_API_BASE}/{city_name}"
    response = await make_weather_request(request_url)

    if not response:
        return "Unable to fetch forecast data for this location."

    return response if response else "unable to perform weather forcaste request"

if __name__=="__main__":
    mcp.run(transport='streamable-http')
