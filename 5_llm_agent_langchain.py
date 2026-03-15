import os
from anthropic import Anthropic
from dotenv import load_dotenv
import json
from datetime import datetime
import re 
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver  
from tools import calculate_expression, get_weather, get_date, get_time
# Load environment variables from .env file
load_dotenv()

# Access the variables
anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')

memory = InMemorySaver()
system_message = (
        "You're a helpful personal assistant. Based on the user's message, "
        "decide if you need to use a tool or respond directly.\n\n"
        "If you need a tool, respond ONLY with a JSON object:\n"
        "{ \"tool\": \"calculator\", \"input\": \"5 * (4 + 3)\" }\n"
        "or\n"
        "{ \"tool\": \"get_weather\", \"input\": \"india\" }\n"
        "or\n"
        "{ \"tool\": \"get_date\", \"input\": \"\" }\n"
        "or\n"
        "{ \"tool\": \"get_time\", \"input\": \"\" }\n\n"
        "If no tool is needed, respond naturally with a helpful message (NOT JSON)."
    )

agent = create_agent(
    model="claude-haiku-4-5-20251001",
    tools=[calculate_expression, get_weather, get_date, get_time],
    system_prompt=system_message,
   
    checkpointer=memory, 
    
)


def call_llm(user_message ,is_stream):
 
    if is_stream:
        return agent.stream(
            {"messages": [{"role": "user", "content": user_message}]},
            {"configurable": {"thread_id": "1"}},
             stream_mode="messages",
             
        )
    else:
        return agent.invoke(
            {"messages": [{"role": "user", "content": user_message}]}
        )
 
def call_tool(tool_name, tool_input):
    """Execute a tool function based on tool name"""
    if tool_name == "calculator":
        print("🔧 ... ...Tool: calculator")
        result = calculate_expression(tool_input)
        return f"The result is: {result}" if result is not None else "I couldn't compute that."
    elif tool_name == "get_weather":
        print("🔧 ... ...Tool: get_weather")
        return get_weather(tool_input)
    elif tool_name == "get_date":
        print("🔧 ... ...Tool: get_date")
        return get_date()
    elif tool_name == "get_time":
        print("🔧 ... ...Tool: get_time")
        return get_time()
    else:
        return f"Unknown tool: {tool_name}"

def query_claude(user_input):
    # System message for tool selection and general conversation
   
    
    # Single LLM call
    print("🤖 System call")
    content = call_llm(user_input, True)
    tool=None
    tool_input_buffer=""
    for block, metadata in content:
        block = block.content[0] if len(block.content) > 0 else ""
        if isinstance(block, str):
            continue
         # TEXT STREAM
        if block.get("type") == "text":
            print(block.get("text", ""), end="", flush=True)

        # TOOL START
        elif block.get("type") == "tool_use":
            tool = block.get("name")

        # TOOL ARG STREAM
        elif block.get("type") == "input_json_delta":
            tool_input_buffer += block.get("partial_json", "")

    tool_input = None
    if tool_input_buffer:
        try:
            tool_input = json.loads(tool_input_buffer)
        except json.JSONDecodeError:
            print("⚠️ Failed to parse tool arguments:", tool_input_buffer)

    if tool:
        result = call_tool(tool, tool_input)
        print(result)

     
 
print("Welcome! I'm your personal assistant. I can tell you the current date, time, and weather. I can also calculate mathematical expressions. Type 'quit' to stop.")
while True:
    user_input = input("👤 You: ")
    if user_input.lower() == "quit":
        print("Agent: Goodbye!")
        break
    query_claude(user_input)