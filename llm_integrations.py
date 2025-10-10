import os
import requests
import json
import logging
from openai import OpenAI

# LLM clients initialization - handle missing API keys gracefully
openai_client = None
if os.environ.get("OPENAI_API_KEY"):
    openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Anthropic client
anthropic_client = None
try:
    import anthropic
    if os.environ.get("ANTHROPIC_API_KEY"):
        anthropic_client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
except ImportError:
    anthropic_client = None

# Gemini client  
gemini_client = None
try:
    from google import genai
    if os.environ.get("GEMINI_API_KEY"):
        gemini_client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
except ImportError:
    gemini_client = None

# Grok client (using OpenAI-compatible API)
grok_client = None
if os.environ.get("XAI_API_KEY"):
    grok_client = OpenAI(
        base_url="https://api.x.ai/v1",
        api_key=os.environ.get("XAI_API_KEY")
    )

# Groq client (using OpenAI-compatible API) - Ultra-fast LPU inference
groq_client = None
if os.environ.get("GROQ_API_KEY"):
    groq_client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=os.environ.get("GROQ_API_KEY")
    )

# Deepseek client (using OpenAI-compatible API)
deepseek_client = None
if os.environ.get("DEEPSEEK_API_KEY"):
    deepseek_client = OpenAI(
        base_url="https://api.deepseek.com",
        api_key=os.environ.get("DEEPSEEK_API_KEY")
    )

def query_openai(prompt):
    """Query OpenAI GPT-5"""
    if not openai_client:
        return {
            "success": False,
            "error": "OpenAI API key not configured",
            "model": "gpt-5"
        }
    
    try:
        response = openai_client.chat.completions.create(
            model="gpt-5",  # the newest OpenAI model is "gpt-5" which was released August 7, 2025. do not change this unless explicitly requested by the user
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000
        )
        return {
            "success": True,
            "response": response.choices[0].message.content,
            "model": "gpt-5"
        }
    except Exception as e:
        logging.error(f"OpenAI API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "gpt-5"
        }

def query_anthropic(prompt):
    """Query Anthropic Claude"""
    if not anthropic_client:
        return {"success": False, "error": "Anthropic API key not configured", "model": "claude"}
    
    try:
        # The newest Anthropic model is "claude-sonnet-4-20250514"
        response = anthropic_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        # Handle different response formats from Anthropic
        if hasattr(response, 'content') and response.content:
            if isinstance(response.content, list) and len(response.content) > 0:
                content_item = response.content[0]
                if hasattr(content_item, 'text'):
                    response_text = content_item.text
                else:
                    response_text = str(content_item)
            else:
                response_text = str(response.content)
        else:
            response_text = "No response generated"
            
        return {
            "success": True,
            "response": response_text,
            "model": "claude-sonnet-4-20250514"
        }
    except Exception as e:
        logging.error(f"Anthropic API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "claude"
        }

def query_gemini(prompt):
    """Query Google Gemini"""
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if not gemini_key:
        return {"success": False, "error": "Gemini API key not configured", "model": "gemini"}
    
    try:
        from google import genai
        client = genai.Client(api_key=gemini_key)
        
        logging.info(f"Querying Gemini with prompt: {prompt[:100]}...")
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        content = response.text or "No response generated"
        logging.info(f"Gemini response received: {len(content)} characters")
        return {
            "success": True,
            "response": content,
            "model": "gemini-2.5-flash"
        }
    except Exception as e:
        logging.error(f"Gemini API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "gemini"
        }

def query_groq(prompt):
    """Query Groq (Ultra-fast LPU inference)"""
    if not groq_client:
        return {
            "success": False,
            "error": "Groq API key not configured - Get free key at https://console.groq.com",
            "model": "groq"
        }
    
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # Free tier model with excellent performance
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0.7
        )
        return {
            "success": True,
            "response": response.choices[0].message.content,
            "model": "llama-3.3-70b-versatile"
        }
    except Exception as e:
        logging.error(f"Groq API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "groq"
        }

def query_grok(prompt):
    """Query xAI Grok"""
    if not grok_client:
        return {
            "success": False,
            "error": "Grok API key not configured",
            "model": "grok"
        }
    
    try:
        response = grok_client.chat.completions.create(
            model="grok-2-1212",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000
        )
        return {
            "success": True,
            "response": response.choices[0].message.content,
            "model": "grok-2-1212"
        }
    except Exception as e:
        logging.error(f"Grok API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "grok"
        }

def query_deepseek(prompt):
    """Query Deepseek LLM"""
    if not deepseek_client:
        return {
            "success": False,
            "error": "Deepseek API key not configured",
            "model": "deepseek"
        }
    
    try:
        response = deepseek_client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000
        )
        return {
            "success": True,
            "response": response.choices[0].message.content,
            "model": "deepseek-chat"
        }
    except Exception as e:
        logging.error(f"Deepseek API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "deepseek"
        }

def query_mistral(prompt):
    """Query Mistral AI"""
    if not os.environ.get('MISTRAL_API_KEY'):
        return {
            "success": False,
            "error": "Mistral API key not configured",
            "model": "mistral"
        }
    
    try:
        headers = {
            "Authorization": f"Bearer {os.environ.get('MISTRAL_API_KEY')}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "mistral-small-latest",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 1000,
            "temperature": 0.7
        }
        response = requests.post(
            "https://api.mistral.ai/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return {
                "success": True,
                "response": result["choices"][0]["message"]["content"],
                "model": "mistral-small-latest"
            }
        else:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {response.text}",
                "model": "mistral"
            }
    except Exception as e:
        logging.error(f"Mistral API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "mistral"
        }

def query_llama(prompt):
    """Query Llama 3 via Hugging Face or other provider"""
    if not os.environ.get('HUGGINGFACE_API_KEY'):
        return {
            "success": False,
            "error": "Hugging Face API key not configured",
            "model": "llama"
        }
    
    try:
        headers = {
            "Authorization": f"Bearer {os.environ.get('HUGGINGFACE_API_KEY')}",
            "Content-Type": "application/json"
        }
        data = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 1000,
                "temperature": 0.7
            }
        }
        response = requests.post(
            "https://api-inference.huggingface.co/models/meta-llama/Meta-Llama-3-70B-Instruct",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return {
                "success": True,
                "response": result[0]["generated_text"][len(prompt):].strip(),
                "model": "llama-3-70b"
            }
        else:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {response.text}",
                "model": "llama"
            }
    except Exception as e:
        logging.error(f"Llama API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "llama"
        }

# Engine mapping
LLM_ENGINES = {
    "openai": query_openai,
    "anthropic": query_anthropic,
    "gemini": query_gemini,
    "groq": query_groq,
    "grok": query_grok,
    "deepseek": query_deepseek,
    "mistral": query_mistral,
    "llama": query_llama
}

# Engine display names for UI
ENGINE_DISPLAY_NAMES = {
    "openai": "ChatGPT",
    "anthropic": "Claude",
    "gemini": "Gemini",
    "groq": "Groq Llama",
    "grok": "Grok",
    "deepseek": "DeepSeek",
    "mistral": "Mistral",
    "llama": "Llama"
}

def get_engine_display_name(engine_id):
    """Get display name for an engine ID"""
    return ENGINE_DISPLAY_NAMES.get(engine_id, engine_id.title())

def query_llm_engine(engine, prompt, api_key=None):
    """Query a specific LLM engine with optional API key"""
    if engine in LLM_ENGINES:
        return LLM_ENGINES[engine](prompt)
    else:
        return {
            "success": False,
            "error": f"Unknown engine: {engine}",
            "model": engine
        }

def get_available_engines():
    """Get list of available LLM engines"""
    return list(LLM_ENGINES.keys())
