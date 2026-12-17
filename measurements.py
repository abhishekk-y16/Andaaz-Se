"""
Measurement conversions for Indian cooking terms across languages.
"""

MEASUREMENTS = {
    # Bengali
    'এক মুঠো': {'english': 'a handful', 'value': 30, 'unit': 'g', 'note': '10g for salt'},
    'ek mutho': {'english': 'a handful', 'value': 30, 'unit': 'g', 'note': '10g for salt'},
    
    'এক চিমটি': {'english': 'a pinch', 'value': 1, 'unit': 'g', 'note': ''},
    'ek chimti': {'english': 'a pinch', 'value': 1, 'unit': 'g', 'note': ''},
    
    'এক চা-চামচ': {'english': '1 teaspoon', 'value': 5, 'unit': 'g', 'note': ''},
    'ek cha-chamach': {'english': '1 teaspoon', 'value': 5, 'unit': 'g', 'note': ''},
    
    'এক ডেসার্ট চামচ': {'english': '1 tablespoon', 'value': 15, 'unit': 'g', 'note': ''},
    'ek dessert chamach': {'english': '1 tablespoon', 'value': 15, 'unit': 'g', 'note': ''},
    
    'এক বাটি': {'english': 'a small bowl', 'value': 150, 'unit': 'ml', 'note': ''},
    'ek bati': {'english': 'a small bowl', 'value': 150, 'unit': 'ml', 'note': ''},
    
    'এক কাপ': {'english': '1 cup', 'value': 240, 'unit': 'ml', 'note': ''},
    'ek cup': {'english': '1 cup', 'value': 240, 'unit': 'ml', 'note': ''},
    
    'একটু': {'english': 'a little', 'value': 5, 'unit': 'g', 'note': 'estimated, could be 5ml'},
    'ektu': {'english': 'a little', 'value': 5, 'unit': 'g', 'note': 'estimated, could be 5ml'},
    
    # Hindi
    'एक मुट्ठी': {'english': 'a handful', 'value': 30, 'unit': 'g', 'note': '10g for salt'},
    'ek mutthi': {'english': 'a handful', 'value': 30, 'unit': 'g', 'note': '10g for salt'},
    
    'एक चुटकी': {'english': 'a pinch', 'value': 1, 'unit': 'g', 'note': ''},
    'ek chutki': {'english': 'a pinch', 'value': 1, 'unit': 'g', 'note': ''},
    
    'एक चम्मच': {'english': '1 tablespoon', 'value': 15, 'unit': 'g', 'note': ''},
    'ek chamach': {'english': '1 tablespoon', 'value': 15, 'unit': 'g', 'note': ''},
    
    'एक कप': {'english': '1 cup', 'value': 240, 'unit': 'ml', 'note': ''},
    'ek kup': {'english': '1 cup', 'value': 240, 'unit': 'ml', 'note': ''},
    
    # Tamil
    'ஒரு பிடி': {'english': 'a handful', 'value': 30, 'unit': 'g', 'note': '10g for salt'},
    'oru pidi': {'english': 'a handful', 'value': 30, 'unit': 'g', 'note': '10g for salt'},
    
    'ஒரு சிட்டிகை': {'english': 'a pinch', 'value': 1, 'unit': 'g', 'note': ''},
    'oru sitikai': {'english': 'a pinch', 'value': 1, 'unit': 'g', 'note': ''},
    
    'ஒரு கைப்பூண்டு': {'english': '1 tablespoon', 'value': 15, 'unit': 'g', 'note': ''},
    'oru kaippoodu': {'english': '1 tablespoon', 'value': 15, 'unit': 'g', 'note': ''},
    
    'ஒரு கப்': {'english': '1 cup', 'value': 240, 'unit': 'ml', 'note': ''},
    'oru kap': {'english': '1 cup', 'value': 240, 'unit': 'ml', 'note': ''},
}


def measurement_table_text():
    """
    Return a formatted plain text table of measurements for the Bedrock prompt.
    """
    lines = [
        "Measurement conversions:",
        "- एक मुट्ठी (ek mutthi), a handful: about 30 g for dry ingredients, 10 g for salt",
        "- एक चुटकी (ek chutki), a pinch: about 1 g",
        "- एक चम्मच (ek chamach), 1 tablespoon: about 15 g",
        "- एक कप (ek kup), 1 cup: about 240 ml",
        "- এক মুঠো (ek mutho), a handful: about 30 g for dry ingredients, 10 g for salt",
        "- এক চিমটি (ek chimti), a pinch: about 1 g",
        "- এক চা-চামচ (ek cha-chamach), 1 teaspoon: about 5 g",
        "- এক ডেসার্ট চামচ (ek dessert chamach), 1 tablespoon: about 15 g",
        "- এক বাটি (ek bati), a small bowl: about 150 ml",
        "- এক কাপ (ek cup), 1 cup: about 240 ml",
        "- একটু (ektu), a little: about 5 g or 5 ml, marked estimated",
        "- ஒரு பிடி (oru pidi), a handful: about 30 g for dry ingredients, 10 g for salt",
        "- ஒரு சிட்டிகை (oru sitikai), a pinch: about 1 g",
        "- ஒரு கைப்பூண்டு (oru kaippoodu), 1 tablespoon: about 15 g",
        "- ஒரு கப் (oru kap), 1 cup: about 240 ml",
    ]
    return "\n".join(lines)
