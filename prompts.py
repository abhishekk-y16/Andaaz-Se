
"""
Prompts for Bedrock API calls.
"""

from measurements import measurement_table_text


def get_recipe_extraction_prompt(transcript, language_name):
    """
    Generate the prompt for extracting recipe from transcript.
    
    Args:
        transcript: The transcribed text from the user's audio
        language_name: The name of the language (e.g., "Bengali", "Hindi")
    
    Returns:
        The prompt string to send to Bedrock
    """
    measurement_table = measurement_table_text()
    
    prompt = f"""The following is a {language_name} cooking conversation. Some words may be transcription errors, and some lines are not about cooking. Ignore the non-cooking lines. Do not repeat any step. Do not name the fish species unless the speaker says it clearly; write 'fish' and flag the name in check.

Extract the dish name, the ingredients with estimated quantities in grams or ml, and the cooking steps in order. Convert vague amounts using this table:

{measurement_table}

Mark every quantity as estimated. Where a word looks wrong, add it to the check list with the most likely correct word in brackets. Flag any word where you chose a different meaning from the most common reading.

Return the answer in English, with a short {language_name} title.

Return only JSON with keys: dish, ingredients, steps, check.

Each ingredient has keys: item, quantity, unit, note.

Transcript:

{transcript}"""
    
    return prompt
