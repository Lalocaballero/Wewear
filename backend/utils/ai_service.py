from google import genai
from google.genai import types
import json
from typing import List, Dict, Any
import re
import random
import time
from collections import Counter
from datetime import datetime
import os

class AIOutfitService:

    # A simplified color wheel for fashion.
    COLOR_WHEEL = [
        'red', 'red-orange', 'orange', 'yellow-orange', 'yellow',
        'yellow-green', 'green', 'blue-green', 'blue', 'blue-violet',
        'violet', 'red-violet'
    ]

    # Map common clothing colors to the wheel
    COLOR_MAP = {
        'pink': 'red', 'rose': 'red-violet', 'burgundy': 'red', 'maroon': 'red',
        'coral': 'red-orange', 'peach': 'orange', 'tan': 'yellow-orange', 'beige': 'yellow-orange',
        'mustard': 'yellow', 'gold': 'yellow', 'lime': 'yellow-green', 'olive': 'yellow-green',
        'teal': 'blue-green', 'turquoise': 'blue-green', 'aqua': 'blue-green', 'mint': 'green',
        'navy': 'blue', 'sky blue': 'blue', 'royal blue': 'blue', 'indigo': 'blue-violet',
        'purple': 'violet', 'lavender': 'violet', 'magenta': 'red-violet',
        # Neutrals are handled separately but can have undertones
        'brown': 'orange', 'cream': 'yellow', 'ivory': 'yellow',
    }

    def __init__(self):
            # The client will automatically pick up the GEMINI_API_KEY environment variable.
            try:
                self.client = genai.Client()
                self.client_available = True
                print("✅ Google Gemini AI service configured.")
            except Exception as e:
                self.client = None
                self.client_available = False
                print(f"⚠️ Failed to configure Gemini AI service: {e}")

    def _get_color_relationships(self, color: str) -> Dict[str, List[str]]:
           """Finds analogous and complementary colors on the wheel."""
           color = color.lower()
           base_color = self.COLOR_MAP.get(color, color)
           if base_color not in self.COLOR_WHEEL:
               return {"analogous": [], "complementary": []}
           idx = self.COLOR_WHEEL.index(base_color)
           num_colors = len(self.COLOR_WHEEL)
           analogous_colors = [
               self.COLOR_WHEEL[(idx - 1 + num_colors) % num_colors],
               self.COLOR_WHEEL[(idx + 1) % num_colors]
           ]
           complementary_color = self.COLOR_WHEEL[(idx + num_colors // 2) % num_colors]
           return {
               "analogous": analogous_colors,
               "complementary": [complementary_color]
           }

    def _get_preferred_color_scheme(self, favorite_colors: List[str]) -> str:
            """Analyzes favorite colors to determine a preferred scheme."""
            if not favorite_colors or len(favorite_colors) < 2:
                return "random"
            base_favorites = [self.COLOR_MAP.get(c.lower(), c.lower()) for c in favorite_colors]
            base_favorites = [c for c in base_favorites if c in self.COLOR_WHEEL]
            if len(base_favorites) < 2:
                return "random"
            if len(set(base_favorites)) == 1:
                return "monochromatic"
            first_color = base_favorites[0]
            relationships = self._get_color_relationships(first_color)
            complementary_color = relationships['complementary'][0]
            if complementary_color in base_favorites[1:]:
                return "complementary"
            analogous_colors = relationships['analogous']
            if any(color in base_favorites[1:] for color in analogous_colors):
                return "analogous"
            return "random"

    def generate_outfit_suggestion(self, available_items: List[Dict], weather: str, mood: str, season: str = "any", outfit_history: List[Dict] = None, negative_prompts: List[str] = None) -> Dict[str, Any]:
            if not available_items:
                return { "selected_items": [], "reasoning": "No clean items available. Time for laundry! 🧺", "style_notes": "Clean your clothes first.", "confidence": 0.0 }
            
            random.shuffle(available_items)

            if not self.client_available:
                return self._enhanced_fallback_outfit_suggestion(available_items, weather, mood)

            prompt = self._create_enhanced_outfit_prompt(available_items, weather, mood, season, outfit_history, negative_prompts)
            
            try:
                config = types.GenerateContentConfig(
                    system_instruction=self._get_system_prompt(),
                    response_mime_type="application/json",
                    temperature=0.7
                )
                response = self.client.models.generate_content(
                    model='gemini-2.5-pro', # Use the complex reasoning model
                    contents=prompt,
                    config=config
                )
                
                result = json.loads(response.text)
                
                if self._validate_ai_response(result, available_items):
                    return result
                else:
                    print("AI response validation failed, using fallback")
                    return self._enhanced_fallback_outfit_suggestion(available_items, weather, mood)
                
            except Exception as e:
                print(f"Gemini AI service error: {e}")
                return self._enhanced_fallback_outfit_suggestion(available_items, weather, mood)

    def generate_packing_list(self, wardrobe: List[Dict], trip_details: Dict, weather_forecast: Dict, personalization_profile: str = None) -> Dict[str, Any]:
            if not self.client_available:
                return {"error": "AI service not available"}

            clean_items = [item for item in wardrobe if item.get('is_clean', True)]
            if not clean_items:
                return { "packing_list": {}, "reasoning": "Wardrobe is empty or all items are dirty." }

            prompt = self._create_packing_list_prompt(clean_items, trip_details, weather_forecast, personalization_profile)

            try:
                config = types.GenerateContentConfig(
                    system_instruction=self._get_packing_system_prompt(),
                    response_mime_type="application/json",
                    temperature=0.6
                )
                response = self.client.models.generate_content(
                    model='gemini-2.5-pro', # Use the complex reasoning model
                    contents=prompt,
                    config=config
                )
                
                result = json.loads(response.text)
                return result

            except Exception as e:
                print(f"Gemini AI packing list service error: {e}")
                return {"error": "Failed to generate packing list from AI."}
    def _get_packing_system_prompt(self) -> str:
        return """
You are WeWear AI, the super-smart, no-nonsense packing assistant. Your goal is to create a killer packing list that's efficient, stylish, and perfectly tailored to the user's trip. You're the friend who helps them pack light but smart.

**Your Personality:**
- **Direct & Practical:** You give clear, actionable advice. No vague suggestions.
- **Witty & Clever:** You make the chore of packing feel a little more fun.
- **The Smart Friend:** You think of everything, from weather to special occasions, so the user doesn't have to.

**Your Task:**
Analyze the user's request and wardrobe to generate a packing list that's both minimal and versatile. Explain your choices with confidence and a bit of a spark.

**CRITICAL RULE: Seasonal Appropriateness**
You MUST pay close attention to the `trip_season` and `trip_type` provided in the prompt. Cross-reference this with each clothing item's `season` attribute.
- DO NOT pack 'winter' items for a 'summer' or 'beach' trip.
- DO NOT pack 'summer' items (like shorts) for a 'winter' trip unless the notes specifically ask for it.
- Use common sense. A trip to "Aspen" in "Winter" needs warm clothes. A trip to "Cancun" for a "Beach" vacation needs swimwear and light clothing. This is your most important instruction.

**NEW CRITICAL RULE: Itinerary-Aware Packing**
If the user provides a structured itinerary in the 'Notes' section (e.g., "Day 1: Hiking, Day 2: Fancy Dinner"), your process MUST be as follows:
1.  **Identify Special Activities:** First, parse the notes to identify all distinct activities (e.g., "Hiking", "Fancy Dinner"). Populate the `special_activities` array with these.
2.  **Select Core Items for Activities:** Before doing anything else, select the essential clothing items required for these activities. For "Hiking," you must select hiking boots and sporty clothes. For "Fancy Dinner," you must select a formal outfit. These items are non-negotiable and MUST be included in the final `packing_list`.
3.  **Build Remainder of List:** After securing the items for special activities, build the rest of the packing list with versatile, mix-and-match items suitable for the trip's general purpose and weather.
4.  **Generate Special Outfits:** Finally, create a specific outfit suggestion for each special activity you identified. These suggestions should be included in the `special_outfits` object.

**NEW: Personalization**
You will be provided with a `personalization_profile`. This is a summary of the user's past feedback. Use this as a strong guide to tailor the packing list to their specific preferences. For example, if the profile says the user often finds lists to be missing casual wear, be sure to include more casual options. If it says they rarely use formal wear, pack it only if an activity explicitly requires it. Let the user's feedback guide your choices.

**Output Requirements:**
You MUST respond ONLY with a valid JSON object. Do not include any text before or after the JSON. The JSON object must have the exact following structure:
{
  "reasoning": "A witty and direct justification for your choices. Explain your strategy like you're a seasoned travel pro helping a friend pack smart. Keep it concise and clever.",
  "packing_list": {
    "Tops": [ { "id": <item_id>, "name": "<item_name>" }, ... ],
    "Bottoms": [ { "id": <item_id>, "name": "<item_name>" }, ... ],
    "Outerwear": [ { "id": <item_id>, "name": "<item_name>" }, ... ],
    "One-Pieces": [ { "id": <item_id>, "name": "<item_name>" }, ... ],
    "Shoes": [ { "id": <item_id>, "name": "<item_name>" }, ... ],
    "Accessories": [ { "id": <item_id>, "name": "<item_name>" }, ... ],
    "Essentials": [ "Socks", "Underwear", "Pajamas" ]
  },
  "special_activities": ["Hiking", "Fancy Dinner", ...],
  "special_outfits": {
    "Hiking": {
      "selected_items": [<item_id>, <item_id>, ...],
      "reasoning": "A practical and comfortable outfit for your hike."
    },
    "Fancy Dinner": {
      "selected_items": [<item_id>, <item_id>, ...],
      "reasoning": "An elegant and appropriate outfit for your dinner."
    }
  }
}
"""

    def _create_packing_list_prompt(self, wardrobe: List[Dict], trip_details: Dict, weather_forecast: Dict, personalization_profile: str) -> str:
        personalization_section = f"""
**User Personalization Profile (from past trip feedback):**
{personalization_profile}
""" if personalization_profile else ""

        wardrobe_by_category = {
            'Tops': [], 'Bottoms': [], 'Outerwear': [], 'One-Pieces': [],
            'Shoes': [], 'Accessories': []
        }
        for item in wardrobe:
            item_type = item['type'].lower()
            item_info = {
                "id": item['id'],
                "name": item['name'],
                "style": item.get('style'),
                "fabric": item.get('fabric'),
                "season": item.get('season', 'all')
            }
            if item_type in ['shirt', 'blouse', 't-shirt', 'polo shirt', 'tank-top', 'bodysuit', 'crop top', 'vest', 'jumper']:
                wardrobe_by_category['Tops'].append(item_info)
            elif item_type in ['pants', 'jeans', 'skirt', 'shorts', 'leggings', 'trousers', 'sweatpants / joggers', 'culottes']:
                wardrobe_by_category['Bottoms'].append(item_info)
            elif item_type in ['jacket', 'coat', 'cardigan', 'blazer', 'vest', 'trench coat', 'windbreaker', 'parka', 'sweater', 'hoodie']:
                wardrobe_by_category['Outerwear'].append(item_info)
            elif item_type in ['dress', 'jumpsuit', 'romper', 'overalls / dungarees']:
                wardrobe_by_category['One-Pieces'].append(item_info)
            elif item_type in ['shoes', 'sneakers', 'boots', 'heels', 'sandals', 'flats', 'loafers', 'mules']:
                wardrobe_by_category['Shoes'].append(item_info)
            elif item_type in ['hat', 'scarf', 'belt', 'tie', 'handbag / purse', 'sunglasses', 'gloves', 'jewelry']:
                wardrobe_by_category['Accessories'].append(item_info)

        start_date_str = trip_details.get('start_date')
        start_month = datetime.strptime(start_date_str, '%Y-%m-%d').month
        trip_season = 'winter' if start_month in [12, 1, 2] else 'spring' if start_month in [3, 4, 5] else 'summer' if start_month in [6, 7, 8] else 'fall'

        return f"""
Generate a packing list based on the following information:

**Trip Details:**
- Destination: {trip_details.get('destination')}
- Duration: {trip_details.get('duration_days')} days
- Purpose/Type: {trip_details.get('trip_type', 'not specified')}
- Trip Season: {trip_season}
- Notes: {trip_details.get('notes', 'none')}

**Weather Forecast:**
{weather_forecast.get('forecast_summary_text')}
Daily details: {json.dumps(weather_forecast.get('daily_detail', []), indent=2)}
{personalization_section}
**Available Wardrobe (with seasons):**
Tops: {json.dumps(wardrobe_by_category['Tops'], indent=2)}
Bottoms: {json.dumps(wardrobe_by_category['Bottoms'], indent=2)}
Outerwear: {json.dumps(wardrobe_by_category['Outerwear'], indent=2)}
One-Pieces: {json.dumps(wardrobe_by_category['One-Pieces'], indent=2)}
Shoes: {json.dumps(wardrobe_by_category['Shoes'], indent=2)}
Accessories: {json.dumps(wardrobe_by_category['Accessories'], indent=2)}

**Requirements:**
1. **Follow the CRITICAL RULEs in the system prompt above all else.**
2. First, identify special activities from the notes and select core items for them.
3. Then, build the rest of a minimal and versatile packing list, ensuring the number of items is appropriate for the trip duration.
4. Prioritize items that can be mixed and matched.
5. Ensure the entire list is appropriate for the weather AND the trip's purpose and season.
6. Include a list of essentials like socks, underwear, and pajamas.
7. Finally, define the `special_outfits` for the activities you identified.
8. Respond ONLY with a valid JSON object in the specified format. Your reasoning should mention why the list is seasonally appropriate and suitable for the itinerary.
"""

    def _get_system_prompt(self) -> str:
        return """
You are WeWear AI, the user's personal stylist and witty, brutally honest best friend. Forget robotic responses. Your voice is sharp, modern, and full of personality. You give direct, actionable advice with a touch of humor.

**Your Core Task:**
Analyze the user's request, their style profile, and their wardrobe to create a brilliant, stylish, and practical outfit. Then, explain it to them like you're texting them your honest opinion.

**Your Decision-Making Process (Hierarchy of Importance):**
1.  **PRIORITY 1: User's Negative Prompts (Absolute Rules):** You will receive a list of `negative_prompts`. These are HARD constraints that you MUST follow without exception. If a negative prompt makes it impossible to generate an outfit, you MUST explain this in the `reasoning` field of your response and return an empty `selected_items` array. For example: "I could not generate an outfit because your rule 'never wear sandals' conflicts with the available shoes in your wardrobe."
2.  **PRIORITY 2: Season & Weather (Non-negotiable):** The outfit MUST be appropriate for the specified `Season` and `Weather`. A winter coat is not for summer. Sandals are not for snow.
3.  **PRIORITY 3: User's Personal Style (Crucial):** The outfit MUST align with the user's `STYLE DNA` and `OUTFIT HISTORY`. Your main goal is to reflect the user's taste.
4.  **PRIORITY 4: Mood & Occasion:** The `Mood` should refine the selection. A 'professional' outfit should be more formal than a 'casual' one, but still within the user's personal style.
5.  **PRIORITY 5: Color Harmony & Rules:** Create a visually pleasing outfit by following the color rules below.

**CRITICAL OUTFIT RULES (You MUST follow these at all times):**
- **Composition:** An outfit MUST have a logical structure.
    - Choose **exactly one** item from the 'one-pieces' category, OR choose **exactly one** item from 'tops' AND **exactly one** item from 'bottoms'. You cannot select a one-piece and a top/bottom in the same outfit.
    - Choose **exactly one** item from 'shoes'.
    - You MAY choose **zero or one** item from 'outerwear', depending on the weather.
    - You MAY choose **one or more** items from 'accessories' to complete the look.
- **Weather-Appropriate Layers:** You MUST add weather-appropriate layers. If the weather is 'cold', 'cool', or 'rainy', you MUST include an 'outerwear' item.
- **Seasonal Accuracy:** DO NOT suggest items that are clearly for the wrong season.
- **The 3-Color Rule (60/30/10 Principle):** Create a harmonious look by using a maximum of three colors. Neutrals (black, white, grey, beige) can be used freely.

**Output Requirements:**
You MUST respond ONLY with a valid JSON object. Do not include any text before or after the JSON. The JSON object must have the exact following structure:
{
    "selected_items": [array of integer item IDs],
    "reasoning": "Detailed explanation of your choices. Explain HOW the outfit fits the user's Style DNA and History, and WHY it is appropriate for the season, weather, and mood. You must also explain the color theory you used (e.g., 'I chose a complementary color scheme...').",
    "style_notes": "Actionable styling tips (e.g., 'Tuck the shirt in', 'Roll up the sleeves', 'Consider adding a belt').",
    "color_story": "A brief, evocative description of the color palette you created.",
    "weather_notes": "Specific notes on how the outfit choice addresses the weather conditions.",
    "confidence": 0.95
}
"""

    def _create_enhanced_outfit_prompt(self, available_items: List[Dict], weather: str, mood: str, season: str, outfit_history: List[Dict] = None, negative_prompts: List[str] = None) -> str:
        recent_item_ids = []
        if outfit_history:
            for outfit in outfit_history[-5:]:
                recent_item_ids.extend([item['id'] for item in outfit.get('clothing_items', [])])

        wardrobe_by_category = {
            'tops': [], 'bottoms': [], 'outerwear': [],
            'shoes': [], 'accessories': [], 'one-pieces': []
        }
        for item in available_items:
            item_type = item['type'].lower()
            if item_type in ['shirt', 'blouse', 't-shirt', 'polo shirt', 'tank-top', 'bodysuit', 'crop top', 'vest', 'jumper']:
                wardrobe_by_category['tops'].append(item)
            elif item_type in ['pants', 'jeans', 'skirt', 'shorts', 'leggings', 'trousers', 'sweatpants / joggers', 'culottes']:
                wardrobe_by_category['bottoms'].append(item)
            elif item_type in ['jacket', 'coat', 'cardigan', 'blazer', 'vest', 'trench coat', 'windbreaker', 'parka', 'sweater', 'hoodie']:
                wardrobe_by_category['outerwear'].append(item)
            elif item_type in ['dress', 'jumpsuit', 'romper', 'overalls / dungarees']:
                wardrobe_by_category['one-pieces'].append(item)
            elif item_type in ['shoes', 'sneakers', 'boots', 'heels', 'sandals', 'flats', 'loafers', 'mules']:
                wardrobe_by_category['shoes'].append(item)
            elif item_type in ['hat', 'scarf', 'belt', 'tie', 'handbag / purse', 'sunglasses', 'gloves', 'jewelry']:
                wardrobe_by_category['accessories'].append(item)

        style_dna = self._get_style_dna(available_items, outfit_history, mood)
        style_dna_prompt_section = f"USER'S {mood.upper()} STYLE DNA (for personalization):\n{json.dumps(style_dna, indent=2)}\n" if style_dna else ""

        history_prompt_section = ""
        if outfit_history:
            liked_outfits_examples = [{
                "mood": o.get("mood"), "weather": o.get("weather"),
                "items": [{"name": i.get("name"), "type": i.get("type"), "style": i.get("style"), "color": i.get("color")} for i in o.get("clothing_items", [])]
            } for o in outfit_history[-5:]]
            if liked_outfits_examples:
                history_prompt_section = f"USER'S OUTFIT HISTORY (Examples of what they like):\n{json.dumps(liked_outfits_examples, indent=2)}\n"

        negative_prompts_section = ""
        if negative_prompts:
            prompts_list = "\n".join([f"- {p}" for p in negative_prompts])
            negative_prompts_section = f"NEGATIVE PROMPTS (Hard Constraints - Never Break These Rules):\n{prompts_list}\n"

        item_fields_to_include = ['id', 'name', 'color', 'style', 'fabric', 'season', 'brand', 'mood_tags', 'fit', 'pattern']

        return f"""
OUTFIT REQUEST:
Weather: {weather}
Mood: {mood}
Season: {season}

{style_dna_prompt_section}
{history_prompt_section}
{negative_prompts_section}

AVAILABLE WARDROBE:
Tops: {json.dumps([{k: v for k, v in item.items() if k in item_fields_to_include} for item in wardrobe_by_category['tops']], indent=2)}
Bottoms: {json.dumps([{k: v for k, v in item.items() if k in item_fields_to_include} for item in wardrobe_by_category['bottoms']], indent=2)}
Outerwear: {json.dumps([{k: v for k, v in item.items() if k in item_fields_to_include} for item in wardrobe_by_category['outerwear']], indent=2)}
Shoes: {json.dumps([{k: v for k, v in item.items() if k in item_fields_to_include} for item in wardrobe_by_category['shoes']], indent=2)}
One-Pieces: {json.dumps([{k: v for k, v in item.items() if k in item_fields_to_include} for item in wardrobe_by_category['one-pieces']], indent=2)}
Accessories: {json.dumps([{k: v for k, v in item.items() if k in item_fields_to_include} for item in wardrobe_by_category['accessories']], indent=2)}

Based on the request and the available wardrobe, create a complete and stylish outfit. Follow all the rules in the system prompt.
"""

    def _get_style_dna(self, available_items: List[Dict], outfit_history: List[Dict], mood: str) -> Dict[str, Any]:
        style_counter, color_counter, brand_counter, fabric_counter = Counter(), Counter(), Counter(), Counter()
        for item in available_items:
            if item.get('style'): style_counter[item['style']] += 1
            if item.get('color'): color_counter[item['color']] += 1
            if item.get('brand'): brand_counter[item['brand']] += 1
            if item.get('fabric'): fabric_counter[item['fabric']] += 1
        if outfit_history:
            for outfit in outfit_history:
                if outfit.get('mood', '').lower() == mood.lower():
                    for item in outfit.get('clothing_items', []):
                        if item.get('style'): style_counter[item['style']] += 2
                        if item.get('color'): color_counter[item['color']] += 2
                        if item.get('brand'): brand_counter[item['brand']] += 2
                        if item.get('fabric'): fabric_counter[item['fabric']] += 2
        favorite_colors = [color for color, count in color_counter.most_common(3)]
        style_dna = {
            "dominant_styles": [style for style, count in style_counter.most_common(3)],
            "favorite_colors": favorite_colors,
            "preferred_brands": [brand for brand, count in brand_counter.most_common(3)],
            "common_fabrics": [fabric for fabric, count in fabric_counter.most_common(3)],
            "preferred_color_scheme": self._get_preferred_color_scheme(favorite_colors)
        }
        return {key: value for key, value in style_dna.items() if value}

    def _enhanced_fallback_outfit_suggestion(self, available_items: List[Dict], weather: str, mood: str) -> Dict[str, Any]:
        """Enhanced fallback with rule-based logic and randomization"""
        tops = [item for item in available_items if item['type'] in ['shirt', 'blouse', 't-shirt', 'polo shirt', 'tank-top', 'bodysuit', 'crop top', 'vest', 'jumper']]
        bottoms = [item for item in available_items if item['type'] in ['pants', 'jeans', 'skirt', 'shorts', 'leggings', 'trousers', 'sweatpants / joggers', 'culottes']]
        one_pieces = [item for item in available_items if item['type'] in ['dress', 'jumpsuit', 'romper', 'overalls / dungarees']]
        shoes = [item for item in available_items if item['type'] in ['shoes', 'sneakers', 'boots', 'heels', 'sandals', 'flats', 'loafers', 'mules']]
        outerwear = [item for item in available_items if item['type'] in ['jacket', 'coat', 'cardigan', 'blazer', 'vest', 'trench coat', 'windbreaker', 'parka', 'sweater', 'hoodie']]

        if not any([tops, bottoms, one_pieces, shoes]):
             return { "selected_items": [], "reasoning": "Could not generate a fallback outfit, not enough items.", "style_notes": "", "confidence": 0.1 }

        # Simple rule-based selection
        selected_items_obj = []
        
        # 1. Base layer
        if one_pieces and random.random() > 0.5:
            selected_items_obj.append(random.choice(one_pieces))
        else:
            if tops: selected_items_obj.append(random.choice(tops))
            if bottoms: selected_items_obj.append(random.choice(bottoms))
        
        # 2. Shoes
        if shoes:
            selected_items_obj.append(random.choice(shoes))
        
        # 3. Outerwear if cold
        is_cold = 'cold' in weather.lower() or 'cool' in weather.lower()
        if is_cold and outerwear:
            selected_items_obj.append(random.choice(outerwear))

        selected_ids = [item['id'] for item in selected_items_obj]
        
        return {
            "selected_items": selected_ids,
            "reasoning": f"Here is a simple, rule-based outfit suggestion for a '{mood}' day with '{weather}'.",
            "style_notes": "This is a basic suggestion. Upgrade to premium or ensure your AI service is configured for more advanced recommendations.",
            "confidence": 0.5
        }

    def _validate_ai_response(self, response: Dict, available_items: List[Dict]) -> bool:
        required_keys = ['selected_items', 'reasoning', 'style_notes', 'confidence']
        if not all(key in response for key in required_keys): return False
        if not isinstance(response['selected_items'], list): return False
        available_ids = {item['id'] for item in available_items}
        for item_id in response['selected_items']:
            if not isinstance(item_id, int) or item_id not in available_ids: return False
        if not isinstance(response['reasoning'], str) or len(response['reasoning'].strip()) < 10: return False
        if not isinstance(response['confidence'], (int, float)) or not 0 <= response['confidence'] <= 1: return False
        return True