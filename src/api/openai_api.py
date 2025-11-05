"""
OpenAI API Client for reasoning and natural language processing
"""
import os
from openai import OpenAI


class OpenAIClient:
    """Client for interacting with OpenAI API"""
    
    def __init__(self):
        """Initialize OpenAI client"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        self.client = OpenAI(api_key=api_key)
        self.model = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
    
    def get_completion(self, prompt: str, system_message: str = None, temperature: float = 0.7) -> str:
        """
        Get completion from OpenAI
        
        Args:
            prompt: The user prompt
            system_message: Optional system message to set context
            temperature: Temperature for response generation (0-1)
            
        Returns:
            Generated text response
        """
        messages = []
        
        if system_message:
            messages.append({
                "role": "system",
                "content": system_message
            })
        
        messages.append({
            "role": "user",
            "content": prompt
        })
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def parse_json_response(self, prompt: str, system_message: str = None) -> dict:
        """
        Get structured JSON response from OpenAI
        
        Args:
            prompt: The user prompt
            system_message: Optional system message
            
        Returns:
            Parsed JSON response as dictionary
        """
        import json
        
        if not system_message:
            system_message = "You are a helpful assistant that responds only in valid JSON format."
        
        response_text = self.get_completion(prompt, system_message, temperature=0.3)
        
        try:
            # Try to extract JSON if wrapped in markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON response: {str(e)}\nResponse: {response_text}")
