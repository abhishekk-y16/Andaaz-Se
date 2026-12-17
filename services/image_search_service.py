"""
SerpAPI service for finding dish photos.
"""

import requests
import re
from config import SERPAPI_KEY


class ImageSearchService:
    def __init__(self):
        self.api_key = SERPAPI_KEY
        self.base_url = "https://serpapi.com/search"
        print(f"[ImageSearchService] Initialized with API key: {'***' + (SERPAPI_KEY[-4:] if SERPAPI_KEY else 'NONE')}")
    
    def clean_dish_name(self, dish_name):
        """
        Clean the dish name from the recipe JSON.
        Removes language codes, extra text, and special characters.
        
        Args:
            dish_name: Raw dish name from recipe (e.g., "পায়েস (Payesh) Bengali")
        
        Returns:
            Cleaned dish name (e.g., "Payesh")
        """
        if not dish_name:
            return ""
        
        # Remove language names in parentheses and extract English text
        # Look for English text in parentheses first (e.g., "(Payesh)")
        paren_match = re.search(r'\(([A-Za-z\s]+)\)', dish_name)
        if paren_match:
            english_text = paren_match.group(1).strip()
            if english_text:
                return english_text
        
        # Remove language names in brackets
        dish_name = re.sub(r'\s*\[[^\]]*\]\s*', ' ', dish_name)
        
        # Remove language names at the end (e.g., " Bengali", " Hindi")
        dish_name = re.sub(r'\s*(Bengali|Hindi|Tamil|Telugu|Kannada|Marathi|Gujarati|Malayalam|English)\s*$', '', dish_name, flags=re.IGNORECASE)
        
        # Extract only English letters and numbers (remove non-Latin scripts and special chars)
        english_only = re.findall(r'[A-Za-z0-9\s]+', dish_name)
        dish_name = ' '.join(english_only)
        
        # Remove extra whitespace
        dish_name = ' '.join(dish_name.split())
        
        return dish_name.strip()
    
    def search_dish_photo(self, dish_name, num_results=3):
        """
        Search for a dish photo using SerpAPI.
        
        Args:
            dish_name: Name of the dish to search for
            num_results: Number of image results to return (default 3)
        
        Returns:
            List of image URLs or empty list if no results
        """
        if not self.api_key:
            print("WARNING: SERPAPI_KEY not configured")
            return []
        
        # Clean the dish name
        clean_name = self.clean_dish_name(dish_name)
        
        if not clean_name:
            print(f"Could not extract dish name from: {dish_name}")
            return []
        
        try:
            params = {
                "q": clean_name,
                "tbm": "isch",
                "api_key": self.api_key,
                "num": num_results,
            }
            
            print(f"Searching SerpAPI for: '{clean_name}' (from raw: '{dish_name}')")
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Check for API errors
            if 'error' in data:
                print(f"SerpAPI error: {data['error']}")
                return []
            
            images_results = data.get('images_results', [])
            
            # Extract image URLs
            image_urls = []
            for result in images_results[:num_results]:
                if 'original' in result:
                    image_urls.append(result['original'])
            
            print(f"Found {len(image_urls)} images for '{clean_name}'")
            return image_urls
        
        except requests.exceptions.Timeout:
            print(f"SerpAPI request timed out for '{clean_name}'")
            return []
        except requests.exceptions.RequestException as e:
            print(f"SerpAPI request error: {str(e)}")
            return []
        except Exception as e:
            print(f"Image search error: {str(e)}")
            return []
    
    def get_first_dish_photo(self, dish_name):
        """
        Get the first dish photo.
        
        Args:
            dish_name: Name of the dish
        
        Returns:
            URL of the first image or None
        """
        print(f"[get_first_dish_photo] Called with dish_name='{dish_name}'")
        images = self.search_dish_photo(dish_name, num_results=1)
        result = images[0] if images else None
        print(f"[get_first_dish_photo] Returning: {result}")
        return result
