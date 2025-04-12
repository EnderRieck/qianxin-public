from openai import OpenAI
VOLC_API_KEY = '0b37c855-9fc9-4a5c-af36-d3aead1ee279'
VOLC_URL = 'https://ark.cn-beijing.volces.com/api/v3/'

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
