from agents import (
    set_default_openai_client,
    set_default_openai_api,
    set_tracing_disabled,
    Agent,
    Runner,
    OpenAIChatCompletionsModel,
)
from agents.mcp import MCPServerStreamableHttp,MCPServer
from dotenv import load_dotenv
from openai import AsyncOpenAI
import os
import asyncio
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

mcp_client="http://127.0.0.1:8000/mcp"

client=AsyncOpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url=os.environ["BASE_URL"] 
)

set_default_openai_client(client, use_for_tracing=False)
set_default_openai_api("chat_completions")
set_tracing_disabled(True)

model = OpenAIChatCompletionsModel(
    model="deepseek/deepseek-chat-v3.1:free" ,   # <- pick a model available on your OpenRouter account
    openai_client=client,
)

async def weather_agent(mcp_server:MCPServer,user_input:str):
    agent1 = Agent(
        name="Weather Assistant",
        instructions="You are an assisstant that gives weather details from weather tool",
        model=model,
        mcp_servers=[mcp_server]
    )

    result = await Runner.run(starting_agent=agent1, input=user_input)
    print(result.final_output)

async def client_app(server_url):
    print("Connectin to MCP Server....")
    async with MCPServerStreamableHttp(
        name="weather mcp server",
        params={
            "url":server_url
        },
        cache_tools_list=True
    )as server:
        await asyncio.sleep(3)
        print("Connected to MCP Server")

        tools_list:list=await server.list_tools()
        for tool in tools_list:
            print(f"  - {tool.name}: {tool.description}\n ")

        city:str=await asyncio.to_thread(input,"Which city do you need the weather for? ") 
        await weather_agent(mcp_server=server,user_input=f"Weather in {city}")

if(__name__=="__main__"):
    asyncio.run(client_app(mcp_client))