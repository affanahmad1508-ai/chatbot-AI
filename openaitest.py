
from openai import OpenAI
from config import api_key

# Initialize OpenAI client
client = OpenAI(api_key=api_key)

# Generate resignation email
response = client.responses.create(
    model="gpt-4.1-mini",

    instructions="You are a professional email writing assistant.",

    input="Write a professional resignation email to my boss. Keep it polite, respectful, and concise."
)

# Print generated response
print("\nGenerated Email:\n")
print(response.output_text)
