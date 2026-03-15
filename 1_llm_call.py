import os
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Access the variables
anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')

client = Anthropic(
    api_key=anthropic_api_key
)
input_text = input("Enter the text to be reversed: ")
reponse = client.messages.create(
    model="claude-haiku-4-5-20251001", # Use the desired model
    max_tokens=1024,
    messages=[
        {"role": "user", "content": input_text}
    ]
)

print(reponse.content[0].text)

