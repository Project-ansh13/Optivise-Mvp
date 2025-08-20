"""
AI Engine Integrations for AEO Optimizer Platform
=================================================

This module handles integrations with multiple AI/LLM services:
- OpenAI GPT-4o
- Anthropic Claude
- Google Gemini
- xAI Grok
- Mistral AI
- Meta Llama (via Hugging Face)

Author: AEO Team
Date: August 2024
"""

import os
import logging
import requests
from typing import Dict, Any, Optional
from openai import OpenAI
from anthropic import Anthropic
from google import genai


# Configure logging
logger = logging.getLogger(__name__)

# Initialize AI clients with environment variables
openai_client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))
anthropic_client = Anthropic(api_key=os.environ.get('ANTHROPIC_API_KEY'))
gemini_client = genai.Client(api_key=os.environ.get('GEMINI_API_KEY'))

# Initialize Grok client (xAI) using OpenAI-compatible interface
try:
    grok_client = OpenAI(
        base_url="https://api.x.ai/v1", 
        api_key=os.environ.get('XAI_API_KEY')
    )
except Exception:
    grok_client = None


def query_openai(prompt: str) -> Dict[str, Any]:
    """
    Query OpenAI GPT-4o model with the given prompt.
    
    This function sends a prompt to OpenAI's GPT-4o model and returns
    the response with metadata about success/failure.
    
    Args:
        prompt (str): The text prompt to send to the AI model
        
    Returns:
        dict: Response containing success status, response text, and model info
              Format: {
                  'success': bool,
                  'response': str,
                  'model': str,
                  'error': str (if failed)
              }
    """
    if not openai_client:
        return {
            "success": False,
            "error": "OpenAI API key not configured",
            "model": "openai"
        }
    
    try:
        # Note: GPT-4o is the newest OpenAI model as of May 2024
        # Do not change this unless explicitly requested by the user
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
            temperature=0.7
        )
        
        return {
            "success": True,
            "response": response.choices[0].message.content,
            "model": "gpt-4o"
        }
        
    except Exception as e:
        logger.error(f"OpenAI API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "openai"
        }


def query_anthropic(prompt: str) -> Dict[str, Any]:
    """
    Query Anthropic Claude model with the given prompt.
    
    This function sends a prompt to Anthropic's Claude model and returns
    the response with metadata about success/failure.
    
    Args:
        prompt (str): The text prompt to send to Claude
        
    Returns:
        dict: Response containing success status, response text, and model info
    """
    if not anthropic_client:
        return {
            "success": False,
            "error": "Anthropic API key not configured",
            "model": "anthropic"
        }
    
    try:
        # Note: Claude Sonnet 4.0 is the newest model as of August 2024
        # Do not change this unless explicitly requested by the user
        response = anthropic_client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return {
            "success": True,
            "response": response.content[0].text,
            "model": "claude-sonnet-4-20250514"
        }
        
    except Exception as e:
        logger.error(f"Anthropic API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "anthropic"
        }


def query_gemini(prompt: str) -> Dict[str, Any]:
    """
    Query Google Gemini model with the given prompt.
    
    This function sends a prompt to Google's Gemini model and returns
    the response with metadata about success/failure.
    
    Args:
        prompt (str): The text prompt to send to Gemini
        
    Returns:
        dict: Response containing success status, response text, and model info
    """
    if not gemini_client:
        return {
            "success": False,
            "error": "Gemini API key not configured",
            "model": "gemini"
        }
    
    try:
        # Note: Gemini 2.5 Flash is the newest model series
        # Do not change this unless explicitly requested by the user
        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                max_output_tokens=1500,
                temperature=0.7
            )
        )
        
        if response.text:
            return {
                "success": True,
                "response": response.text,
                "model": "gemini-2.5-flash"
            }
        else:
            return {
                "success": False,
                "error": "Empty response from Gemini",
                "model": "gemini"
            }
            
    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "gemini"
        }


def query_grok(prompt: str) -> Dict[str, Any]:
    """
    Query xAI Grok model with the given prompt.
    
    This function sends a prompt to xAI's Grok model using the OpenAI-compatible
    API interface and returns the response with metadata.
    
    Args:
        prompt (str): The text prompt to send to Grok
        
    Returns:
        dict: Response containing success status, response text, and model info
    """
    if not grok_client:
        return {
            "success": False,
            "error": "Grok API key not configured",
            "model": "grok"
        }
    
    try:
        # Using Grok 2.0 model with vision capabilities
        response = grok_client.chat.completions.create(
            model="grok-2-1212",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
            temperature=0.7
        )
        
        return {
            "success": True,
            "response": response.choices[0].message.content,
            "model": "grok-2-1212"
        }
        
    except Exception as e:
        logger.error(f"Grok API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "grok"
        }


def query_mistral(prompt: str) -> Dict[str, Any]:
    """
    Query Mistral AI model with the given prompt.
    
    This function sends a prompt to Mistral's AI model via their REST API
    and returns the response with metadata about success/failure.
    
    Args:
        prompt (str): The text prompt to send to Mistral
        
    Returns:
        dict: Response containing success status, response text, and model info
    """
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
        
        # Using Mistral Small model to avoid capacity issues
        data = {
            "model": "mistral-small-latest",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 1500,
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
        logger.error(f"Mistral API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "mistral"
        }


def query_llama(prompt: str) -> Dict[str, Any]:
    """
    Query Meta's Llama model via Hugging Face Inference API.
    
    This function sends a prompt to Llama 3 model through Hugging Face's
    inference API and returns the response with metadata.
    
    Args:
        prompt (str): The text prompt to send to Llama
        
    Returns:
        dict: Response containing success status, response text, and model info
    """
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
                "max_new_tokens": 1500,
                "temperature": 0.7,
                "return_full_text": False
            }
        }
        
        # Using Llama 3 70B model for high-quality responses
        response = requests.post(
            "https://api-inference.huggingface.co/models/meta-llama/Meta-Llama-3-70B-Instruct",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            # Handle different response formats from Hugging Face
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get("generated_text", "")
                # Remove the original prompt from the response if included
                if generated_text.startswith(prompt):
                    generated_text = generated_text[len(prompt):].strip()
                
                return {
                    "success": True,
                    "response": generated_text,
                    "model": "llama-3-70b"
                }
            else:
                return {
                    "success": False,
                    "error": "Unexpected response format from Hugging Face",
                    "model": "llama"
                }
        else:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {response.text}",
                "model": "llama"
            }
            
    except Exception as e:
        logger.error(f"Llama API error: {e}")
        return {
            "success": False,
            "error": str(e),
            "model": "llama"
        }


# Engine mapping for easy access
LLM_ENGINES = {
    "openai": query_openai,
    "anthropic": query_anthropic,
    "gemini": query_gemini,
    "grok": query_grok,
    "mistral": query_mistral,
    "llama": query_llama
}


def query_llm_engine(engine: str, prompt: str, api_key: Optional[str] = None) -> Dict[str, Any]:
    """
    Query a specific LLM engine with the given prompt.
    
    This is the main entry point for querying any supported AI engine.
    It handles routing to the appropriate engine function and error handling.
    
    Args:
        engine (str): Engine name ('openai', 'anthropic', 'gemini', etc.)
        prompt (str): The text prompt to send to the AI model
        api_key (str, optional): API key override (currently not implemented)
        
    Returns:
        dict: Response containing success status, response text, and metadata
    """
    if engine not in LLM_ENGINES:
        return {
            "success": False,
            "error": f"Unknown engine: {engine}. Available: {list(LLM_ENGINES.keys())}",
            "model": engine
        }
    
    try:
        # Get the appropriate query function and call it
        query_function = LLM_ENGINES[engine]
        return query_function(prompt)
        
    except Exception as e:
        logger.error(f"Error querying {engine}: {e}")
        return {
            "success": False,
            "error": f"Engine error: {str(e)}",
            "model": engine
        }


def get_available_engines() -> list:
    """
    Get list of all available AI engines.
    
    Returns:
        list: List of engine names that can be used with query_llm_engine
    """
    return list(LLM_ENGINES.keys())


def test_engine_connectivity() -> Dict[str, Dict[str, Any]]:
    """
    Test connectivity to all AI engines with a simple prompt.
    
    This function is useful for debugging and verifying that all engines
    are properly configured and responding.
    
    Returns:
        dict: Dictionary mapping engine names to test results
    """
    test_prompt = "Hello, please respond with 'Connection successful' to confirm you're working."
    results = {}
    
    for engine_name in get_available_engines():
        logger.info(f"Testing connectivity to {engine_name}...")
        
        try:
            result = query_llm_engine(engine_name, test_prompt)
            results[engine_name] = {
                'status': 'success' if result.get('success') else 'failed',
                'response_length': len(result.get('response', '')),
                'model': result.get('model', 'unknown'),
                'error': result.get('error')
            }
        except Exception as e:
            results[engine_name] = {
                'status': 'error',
                'error': str(e),
                'model': 'unknown'
            }
    
    return results


def create_enhanced_prompt(base_prompt: str, request_sources: bool = True, 
                         country: str = "India") -> str:
    """
    Create an enhanced prompt that requests source URLs and citations.
    
    This function enhances user prompts to ensure AI responses include
    proper source citations and URLs for authenticity.
    
    Args:
        base_prompt (str): The original user prompt
        request_sources (bool): Whether to request source URLs
        country (str): Country context for localized results
        
    Returns:
        str: Enhanced prompt with source citation requests
    """
    enhanced = base_prompt
    
    if country and country != "India":
        enhanced += f" Focus on {country} market and context."
    
    if request_sources:
        enhanced += (" Please provide detailed source URLs and citations for your "
                    "recommendations and analysis. Include specific website URLs "
                    "where possible to verify the information provided.")
    
    return enhanced