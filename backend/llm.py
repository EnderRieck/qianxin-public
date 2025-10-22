from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

VOLC_API_KEY = os.environ.get('VOLC_API_KEY')
VOLC_URL = os.environ.get('VOLC_URL')

def deepseek_v3_no_stream(message):
    client = OpenAI(
        api_key=VOLC_API_KEY,
        base_url=VOLC_URL,
    )

    result = client.chat.completions.create(
        model="deepseek-v3-241226",
        messages=message,
        temperature=0.1,
        stream=False,
    )

    return result.choices[0].message.content

def doubao_vision_no_stream(message):
    client = OpenAI(
        api_key=VOLC_API_KEY,
        base_url=VOLC_URL,
    )
    
    result = client.chat.completions.create(
        model="doubao-1.5-vision-pro-32k-250115",
        messages=message,
        temperature=0.1,
        stream=False,
    )
    
    return result.choices[0].message.content
