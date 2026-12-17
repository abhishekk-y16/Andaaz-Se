"""
AWS Bedrock service for recipe extraction using Claude.
"""

import json
import re
import boto3
from config import AWS_REGION, BEDROCK_MODEL_ID
from prompts import get_recipe_extraction_prompt


class BedrockService:
    def __init__(self):
        self.bedrock_client = boto3.client('bedrock-runtime', region_name=AWS_REGION)
    
    def extract_recipe(self, transcript, language_code, language_name):
        """
        Call Claude on Bedrock to extract recipe from transcript.
        
        Args:
            transcript: The (corrected) transcript text
            language_code: The language code (e.g., 'bn-IN')
            language_name: The language display name (e.g., 'Bengali')
        
        Returns:
            Tuple of (success: bool, recipe_json: dict or error_message: str)
        """
        prompt = get_recipe_extraction_prompt(transcript, language_name)
        
        try:
            # Use invoke_model API (compatible with older boto3 versions)
            response = self.bedrock_client.invoke_model(
                modelId=BEDROCK_MODEL_ID,
                contentType='application/json',
                accept='application/json',
                body=json.dumps({
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "max_tokens": 2048
                })
            )
            
            # Read and parse the response body
            response_body = json.loads(response['body'].read())
            
            # Check for stop reason issues (Bedrock native format)
            stop_reason = response_body.get('stopReason', 'unknown')
            if stop_reason in ['max_tokens', 'content_filtered']:
                return False, f"Bedrock stopped with reason: {stop_reason}"
            
            # Try to extract text from either response format
            response_text = None
            
            # Format 1: Bedrock native format with 'output' and 'message'
            if 'output' in response_body and 'message' in response_body['output']:
                try:
                    response_text = response_body['output']['message']['content'][0]['text']
                except (KeyError, IndexError, TypeError):
                    pass
            
            # Format 2: OpenAI chat completion format with 'choices'
            if response_text is None and 'choices' in response_body:
                try:
                    response_text = response_body['choices'][0]['message']['content']
                except (KeyError, IndexError, TypeError):
                    pass
            
            # If we couldn't extract text from either format, error
            if response_text is None:
                raw_response = json.dumps(response_body, indent=2, default=str)
                return False, f"Invalid Bedrock response structure. Could not extract text.\n\nRaw response:\n{raw_response}"
            
            # Strip markdown code fences if present
            response_text = self._strip_markdown_fences(response_text)
            
            # Parse the JSON
            recipe_json = json.loads(response_text)
            
            # Validate required keys
            required_keys = {'dish', 'ingredients', 'steps', 'check'}
            if not required_keys.issubset(recipe_json.keys()):
                missing_keys = required_keys - set(recipe_json.keys())
                return False, f"Recipe JSON missing required keys: {missing_keys}"
            
            return True, recipe_json
        
        except json.JSONDecodeError as e:
            return False, f"Failed to parse recipe JSON: {str(e)}\n\nRaw response:\n{response_text}"
        except Exception as e:
            return False, f"Bedrock API error: {str(e)}"
    
    def _strip_markdown_fences(self, text):
        """
        Remove markdown code fences (```json ... ``` or ``` ... ```) from text.
        """
        # Pattern to match ```<lang> ... ``` or ``` ... ```
        pattern = r'```(?:json)?\s*\n?(.*?)\n?```'
        match = re.search(pattern, text, re.DOTALL)
        
        if match:
            return match.group(1).strip()
        
        return text.strip()
