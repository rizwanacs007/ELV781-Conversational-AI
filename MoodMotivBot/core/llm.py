# LLM wrapper for API calls
from typing import Optional
from openai import OpenAI
from config import OPENAI_API_KEY, API_PROVIDER
import httpx

# Initialize LLM client (OpenAI or Perplexity)
client = None
if OPENAI_API_KEY:
    try:
        http_client = httpx.Client(verify=False)  # SSL workaround for corporate proxies
        
        if API_PROVIDER == "perplexity":
            # Perplexity API
            client = OpenAI(
                api_key=OPENAI_API_KEY,
                base_url="https://api.perplexity.ai",
                http_client=http_client
            )
            print("INFO: Using Perplexity AI API")
        else:
            # OpenAI API
            client = OpenAI(api_key=OPENAI_API_KEY, http_client=http_client)
            print("INFO: Using OpenAI API")
    except Exception as e:
        print(f"WARNING: Failed to initialize LLM client: {e}")
else:
    print("WARNING: OPENAI_API_KEY not set. LLM features will not work.")

def get_llm(system_prompt: Optional[str] = None, model_name: str = None):
    # Returns a function to call the LLM with optional system prompt
    # Auto-select model based on provider
    if model_name is None:
        if API_PROVIDER == "perplexity":
            print("INFO: Using Perplexity AI API")
            model_name = "sonar"  # Perplexity 
        else:
            print("INFO: Using OpenAI API")
            model_name = "gpt-3.5-turbo"  # OpenAI 
    
    def call_llm(prompt: str, temperature: float = 0.3, max_output_tokens: int = 512) -> str:
        if not client:
            return ""
        
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_output_tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"LLM Error: {e}")
            return ""
    
    return call_llm


def quick_llm_call(prompt: str, temperature: float = 0.5) -> str:
    # Simple LLM call without system prompt
    llm = get_llm()
    return llm(prompt, temperature=temperature)
