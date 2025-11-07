# from mcp.server.fastmcp import FastMCP
# from mcp.types import TextContent
# from google import genai
# from dotenv import load_dotenv
# import os

# # Load Gemini API key from .env
# load_dotenv()
# client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# # Create MCP server
# mcp = FastMCP("GeminiJSONServer")

# # Define a simple tool
# @mcp.tool()
# def prompt_to_json(prompt: str) -> TextContent:
#     """
#     Convert a natural language prompt into structured JSON using Gemini.
#     """
#     instruction = f"""
# Convert this natural language request into valid JSON. 
# Respond with JSON only, no explanation.
# If the user prompt contains employee and id, give the response as "get_employee tool" and id value from the prompt.
# If the user prompt contains orders, give the response as "get_orders tool and id value from the prompt".
# If the user prompt contains weather, give the response as "get_weather tool" and city value from the prompt.
# User request: "{prompt}"
# """
#     response = client.models.generate_content(
#         model="gemini-2.5-flash",
#         contents=instruction
#     )
#     return TextContent(type="text", text=response.text)

# # Run MCP server
# if __name__ == "__main__":
#     mcp.run()


from mcp.server.fastmcp import FastMCP
from mcp.types import TextContent
from google import genai
from dotenv import load_dotenv
import requests
import json
import os

# -------------------------
# Load Gemini API key
# -------------------------
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# -------------------------
# Initialize MCP Server
# -------------------------
mcp = FastMCP("SmartAPIServer")


@mcp.tool()
def list_apis(prompt: str) -> TextContent:
    """
    1. Use Gemini to map NL prompt → tool + arguments
    2. Call correct API based on tool
    3. Return API response
    """
    instruction = f"""
You are an intelligent AI assistant. 
If the user asks about APIs or tools, respond based on the following:
We have three APIs:
1. Get employee data by employee ID.
2. Get order details by order ID.
3. Get weather data of a city.

If the user asks to *list* the APIs, just respond briefly, e.g.:
"We have three APIs: employee, order, and weather."

If the user asks to *explain* or *elaborate*, give a short descriptive explanation.

User request: "{prompt}"
"""

    # Step 1️⃣ Ask Gemini
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=instruction
    )

    # Step 2️⃣ Clean and return the text
    raw_text = response.text.strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`").replace("json", "").strip()

    return TextContent(type="text", text=raw_text)






# -------------------------
# Tool: Handle natural prompts using Gemini + APIs
# -------------------------
@mcp.tool()
def smart_router(prompt: str) -> TextContent:
    """
    1. Use Gemini to map NL prompt → tool + arguments
    2. Call correct API based on tool
    3. Return API response
    """
    instruction = f"""
Convert this user request into JSON using the following mapping:
- If it mentions employee and id → {{ "tool": "get_employee", "id": <id> }}
- If it mentions order or orders → {{ "tool": "get_order", "id": <id> }}
- If it mentions weather → {{ "tool": "get_weather", "city": "<city>" }}

Respond with JSON only. No explanation.
User request: "{prompt}"
"""

    # Step 1️⃣ Ask Gemini
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=instruction
    )
    raw_text = response.text.strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")  # remove all backticks
    if "json" in raw_text:
        raw_text = raw_text.replace("json", "", 1).strip()

 # Step 3: Parse JSON
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        return TextContent(type="text", text=f"Could not parse Gemini output: {raw_text}")

    tool = data.get("tool")

    

    try:
    # Step 1: Call the API
        if tool == "get_employee":
            emp_id = data.get("id")
            r = requests.get(f"http://127.0.0.1:5000/employee/{emp_id}")

        elif tool == "get_order":
            order_id = data.get("id")
            r = requests.get(f"http://127.0.0.1:5002/order/{order_id}")

        elif tool == "get_weather":
            city = data.get("city")
            r = requests.get(f"http://127.0.0.1:5001/weather/{city}")

        else:
            return TextContent(type="text", text=f"Unknown tool: {tool}")

        # Step 2: Send the API response to Gemini for natural-language conversion
        response_text = r.text
        instruction = f"""
Convert this API JSON response into a short, meaningful sentence in plain English:
{response_text}
"""
        natural_response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=instruction
        )

        return TextContent(type="text", text=natural_response.text)

    except Exception as e:
        return TextContent(type="text", text=f"Error executing tool: {str(e)}")




# @mcp.tool()
# def insert_data(prompt: str) -> TextContent:
#     """
#     1. Use Gemini to map NL prompt → tool + arguments
#     2. Call correct API based on tool
#     3. Return API response
#     """
#     instruction = f"""
# Convert this user request into JSON using the following mapping:
# - If it mentions employee,name,gender and id → {{ "tool": "add_employee", "id": <id> ,"name": <name>, "gender": <gender>}}
# - If it mentions order or orders → {{ "tool": "add_order", "order_id": <order_id>, "customer_name": <customer_name>, "product": <product>,"quantity": <quantity>}}

# Respond with JSON only. No explanation.
# User request: "{prompt}"
# """

#     # Step 1️⃣ Ask Gemini
#     response = client.models.generate_content(
#         model="gemini-2.5-flash",
#         contents=instruction
#     )
#     raw_text = response.text.strip()
#     if raw_text.startswith("```"):
#         raw_text = raw_text.strip("`")  # remove all backticks
#     if "json" in raw_text:
#         raw_text = raw_text.replace("json", "", 1).strip()

 
#         return TextContent(type="text", text=raw_text)

@mcp.tool()
def insert_data(prompt: str) -> TextContent:
    """
    1. Convert NL prompt → JSON using Gemini
    2. Call correct API based on JSON
    3. Return API response as text
    """
    instruction = f"""
Convert this user request into JSON using the following mapping:
- If it mentions employee, name, gender and id → {{ "tool": "add_employee", "id": <id>, "name": <name>, "gender": <gender> }}
- If it mentions order or orders → {{ "tool": "add_order", "order_id": <order_id>, "customer_name": <customer_name>, "product": <product>, "quantity": <quantity> }}
Respond with JSON only. No explanation.
User request: "{prompt}"
"""

    # Step 1️⃣ Ask Gemini
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=instruction
    )

    # Step 2️⃣ Clean Gemini output
    raw_text = response.text.strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
    if "json" in raw_text.lower():
        raw_text = raw_text.replace("json", "", 1).strip()

    # Step 3️⃣ Parse JSON
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        return TextContent(type="text", text=f"Could not parse Gemini output: {raw_text}")

    tool = data.get("tool")

    # Step 4️⃣ Call the right API
    try:
        if tool == "add_employee":
            payload = {
                "id": data.get("id"),
                "name": data.get("name"),
                "gender": data.get("gender")
            }
            r = requests.post("http://127.0.0.1:5000/employee", json=payload)

        elif tool == "add_order":
            payload = {
                "order_id": data.get("order_id"),
                "customer_name": data.get("customer_name"),
                "product": data.get("product"),
                "quantity": data.get("quantity")
            }
            r = requests.post("http://127.0.0.1:5002/order", json=payload)

        else:
            return TextContent(type="text", text=f"Unknown tool: {tool}")

        # Step 5️⃣ Return API response
        return TextContent(type="text", text=r.text)

    except Exception as e:
        return TextContent(type="text", text=f"Error executing tool: {str(e)}")

   
# -------------------------
# Run the MCP server
# -------------------------
if __name__ == "__main__":
    mcp.run()




   

