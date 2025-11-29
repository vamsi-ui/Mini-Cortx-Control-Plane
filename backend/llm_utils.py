import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
load_dotenv(".env.local")

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("Warning: OPENAI_API_KEY not found in .env.local")

client = AsyncOpenAI(api_key=api_key)

async def get_completion(system_prompt: str, user_prompt: str, model: str = "gpt-3.5-turbo") -> str:
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI API Error: {e}")
        return "Error generating response."
