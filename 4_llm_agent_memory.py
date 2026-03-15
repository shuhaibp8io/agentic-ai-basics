import os
from anthropic import Anthropic
from dotenv import load_dotenv
import json
from datetime import datetime
import re 
# Load environment variables from .env file
load_dotenv()

# Access the variables
anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')

client = Anthropic(
    api_key=anthropic_api_key
)

def calculate_expression(expression):
    """Calculate the result of a mathematical expression."""
    try:
        save_expression = expression.sub(r'^0-9+\-*/(). ],', '')
        if save_expression == '':
            return None
        return eval(expression)
    except Exception as e:
        return f"Error: {e}"

def get_weather(city):
    """Get the weather for a given city. mocked implementation.""" 
    cities = {
        "india":" 37°C",
        "usa":" 20°C",
        "uk":" 10°C",
        "canada":" 15°C",
        "australia":" 25°C",
        "new zealand":" 22°C",
        "france":" 18°C",
        "germany":" 16°C",
        "italy":" 14°C",
    }
    if city.lower() not in cities:
        return "Unknown city"
    return f"The weather in {city} is {cities[city.lower()]}"


def get_date():
    """Get the current date. mocked implementation."""
    return datetime.now().strftime("%Y-%m-%d")
def get_time():
    """Get the current time"""
    return datetime.now().strftime("%H:%M:%S")


def call_llm(user_message, system_message , conversation_history, model="claude-haiku-4-5-20251001"):
    response = client.messages.create(
        model="claude-haiku-4-5-20251001", # Use the desired model
        max_tokens=1024, 
       system=[{
            "type": "text",
            "text": system_message,
        }],
        messages=[*conversation_history, {"role": "user", "content": user_message}]
    )
    return response.content[0].text
 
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

def query_claude(user_input, conversation_history):
    # System message for tool selection and general conversation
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
    
    # Single LLM call
    print("🤖 System call")
    content = call_llm(user_input, system_message, conversation_history)
    if content is None:
        return "Error: Could not connect to the LLM."
    
    # Try to extract JSON from response (if a tool is needed)
    tool = None
    tool_input = None
    
    try:
        tool_call = json.loads(content)
        tool = tool_call.get("tool")
        tool_input = tool_call.get("input")
    except:
        # Try to extract JSON if it's wrapped in markdown or other text
        json_match = re.search(r'\{[^}]+\}', content)
        if json_match:
            try:
                tool_call = json.loads(json_match.group())
                tool = tool_call.get("tool")
                tool_input = tool_call.get("input")
            except:
                pass
    
    # Execute tools if a tool was selected
    if tool: 
        response = call_tool(tool, tool_input)
    else:
        # No tool needed - return the LLM's natural language response
        response = content
    conversation_history_memory(user_input, response, conversation_history)
    return response


def conversation_history_memory(user_input, agent_response, conversation_history=[]):
    conversation_history.append({
        "role": "user",
        "content": user_input
    })
    conversation_history.append({
        "role": "assistant",
        "content": agent_response
    })
    return conversation_history


conversation_history = []
print("Welcome! I'm your personal assistant. I can tell you the current date, time, and weather. I can also calculate mathematical expressions. Type 'quit' to stop.")
while True:
    user_input = input("👤 You: ")
    if user_input.lower() == "quit":
        print("Agent: Goodbye!")
        break
    print("Agent:", query_claude(user_input, conversation_history))