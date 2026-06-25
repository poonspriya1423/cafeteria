import os
import random
import re
import google.generativeai as genai
from backend.config import Config

# List of official menu items with descriptions and prices
DRINK_MENU = [
    {
        "name": "Neon Matcha Latte",
        "price": 240,
        "image": "https://images.unsplash.com/photo-1536256263959-770b48d82b0a?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "sweet", "earthy", "matcha", "green tea", "healthy", "thanda", "meetha", "harra"]
    },
    {
        "name": "Cosmic Espresso",
        "price": 180,
        "image": "https://images.unsplash.com/photo-151097252790b-a638d94e2474?w=500&auto=format&fit=crop&q=80",
        "vibes": ["hot", "strong", "coffee", "bitter", "caffeine", "garam", "kadak", "espresso"]
    },
    {
        "name": "Electric Blue Curacao",
        "price": 190,
        "image": "https://images.unsplash.com/photo-1551024709-8f23befc6f87?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "sweet", "tangy", "fizzy", "refreshing", "mocktail", "thanda", "meetha", "khatta", "blue"]
    },
    {
        "name": "Bubblegum Boba Shake",
        "price": 260,
        "image": "https://images.unsplash.com/photo-1541658016709-82535e94bc69?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "very sweet", "creamy", "boba", "shake", "bubble tea", "thanda", "meetha", "doodh"]
    },
    {
        "name": "Charcoal Detox Latte",
        "price": 220,
        "image": "https://images.unsplash.com/photo-1553909489-cd47e0907980?w=500&auto=format&fit=crop&q=80",
        "vibes": ["hot", "cold", "healthy", "mildly sweet", "charcoal", "garam", "thanda", "healthy", "black"]
    },
    {
        "name": "Sunset Peach Iced Tea",
        "price": 170,
        "image": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "sweet", "fruity", "refreshing", "tea", "iced tea", "thanda", "meetha", "peach"]
    },
    {
        "name": "Hazelnut Vibe Cold Brew",
        "price": 210,
        "image": "https://images.unsplash.com/photo-1517701550927-30cf4ba1dba5?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "bold", "nutty", "coffee", "sweet", "thanda", "meetha", "cold brew"]
    },
    {
        "name": "Vanilla Bean Frappé",
        "price": 230,
        "image": "https://images.unsplash.com/photo-1572442388796-11668a67e53d?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "sweet", "creamy", "vanilla", "frappe", "thanda", "meetha"]
    },
    {
        "name": "Rose Pistachio Cooler",
        "price": 240,
        "image": "https://images.unsplash.com/photo-1499638673689-79a0b5115d87?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "floral", "sweet", "refreshing", "rose", "pistachio", "thanda"]
    },
    {
        "name": "Cinnamon Maple Latte",
        "price": 220,
        "image": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=500&auto=format&fit=crop&q=80",
        "vibes": ["hot", "sweet", "cozy", "cinnamon", "maple", "garam"]
    },
    {
        "name": "Iced Americano",
        "price": 170,
        "image": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "strong", "coffee", "bitter", "americano", "thanda"]
    },
    {
        "name": "Strawberry Cloud Smoothie",
        "price": 250,
        "image": "https://images.unsplash.com/photo-1574177919140-bf1e17bee7c3?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "sweet", "fruit", "strawberry", "smoothie", "thanda", "meetha"]
    },
    {
        "name": "Tropical Mango Mojito",
        "price": 210,
        "image": "https://images.unsplash.com/photo-1546173159-315724a31696?w=500&auto=format&fit=crop&q=80",
        "vibes": ["cold", "tropical", "sweet", "refreshing", "mango", "mojito", "thanda"]
    },
    {
        "name": "Caramel Crunch Latte",
        "price": 230,
        "image": "https://images.unsplash.com/photo-1499638673689-79a0b5115d87?w=500&auto=format&fit=crop&q=80",
        "vibes": ["hot", "sweet", "caramel", "crunch", "latte", "garam"]
    },
    {
        "name": "Lavender Honey Tea",
        "price": 190,
        "image": "https://images.unsplash.com/photo-1470337458703-46ad1756a187?w=500&auto=format&fit=crop&q=80",
        "vibes": ["hot", "floral", "calm", "lavender", "honey", "tea", "garam"]
    },
    {
        "name": "Truffle Mushroom Flatbread",
        "price": 320,
        "image": "https://images.unsplash.com/photo-1548365328-8c6f1f2d1a3a?w=500&auto=format&fit=crop&q=80",
        "vibes": ["savory", "warm", "flatbread", "mushroom", "truffle"]
    },
    {
        "name": "Classic Chicken Croissant",
        "price": 280,
        "image": "https://images.unsplash.com/photo-1623334044303-241021148842?w=500&auto=format&fit=crop&q=80",
        "vibes": ["savory", "crispy", "chicken", "croissant", "snack"]
    },
    {
        "name": "Garden Veggie Sandwich",
        "price": 260,
        "image": "https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=500&auto=format&fit=crop&q=80",
        "vibes": ["fresh", "healthy", "sandwich", "veggie", "light"]
    },
    {
        "name": "Creamy Tomato Pasta",
        "price": 300,
        "image": "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=500&auto=format&fit=crop&q=80",
        "vibes": ["comfort", "pasta", "creamy", "tomato", "meal"]
    },
    {
        "name": "Loaded Nachos",
        "price": 290,
        "image": "https://images.unsplash.com/photo-1513456852971-30c0b8199d4d?w=500&auto=format&fit=crop&q=80",
        "vibes": ["crunchy", "cheesy", "nachos", "snack", "spicy"]
    },
    {
        "name": "Spinach & Cheese Puff",
        "price": 220,
        "image": "https://images.unsplash.com/photo-1517433670267-08bbd4be890f?w=500&auto=format&fit=crop&q=80",
        "vibes": ["warm", "cheesy", "puff", "snack", "baked"]
    },
    {
        "name": "Chocolate Lava Cookie",
        "price": 180,
        "image": "https://images.unsplash.com/photo-1499638673689-79a0b5115d87?w=500&auto=format&fit=crop&q=80",
        "vibes": ["sweet", "cookie", "chocolate", "dessert"]
    },
    {
        "name": "Mini Cheesecake Slice",
        "price": 210,
        "image": "https://images.unsplash.com/photo-1533134242443-d4fd215305ad?w=500&auto=format&fit=crop&q=80",
        "vibes": ["sweet", "cheesecake", "dessert", "cream"]
    },
    {
        "name": "Avocado Toast",
        "price": 240,
        "image": "https://images.unsplash.com/photo-1529042410759-befb1204b468?w=500&auto=format&fit=crop&q=80",
        "vibes": ["healthy", "toast", "avocado", "light", "breakfast"]
    },
    {
        "name": "Parmesan Garlic Bread",
        "price": 200,
        "image": "https://images.unsplash.com/photo-1549931319-a545dcf3bc73?w=500&auto=format&fit=crop&q=80",
        "vibes": ["warm", "garlic", "bread", "savory", "snack"]
    }
]


def extract_mentioned_drinks(text):
    """Scan response text and return list of drink dicts that are mentioned."""
    mentioned = []
    text_lower = text.lower()
    for drink in DRINK_MENU:
        # Check for full name match
        if drink["name"].lower() in text_lower:
            mentioned.append({"name": drink["name"], "price": drink["price"]})
        # Check for partial matches (e.g. "Matcha Latte", "Espresso", "Boba Shake")
        elif any(part in text_lower for part in drink["name"].lower().split()) and len(drink["name"].split()) > 1:
            # Avoid matching common words like "Vibe" or "Sunset" alone
            parts = [p for p in drink["name"].lower().split() if p not in ["vibe", "sunset", "electric", "cosmic"]]
            if any(p in text_lower for p in parts):
                mentioned.append({"name": drink["name"], "price": drink["price"]})
                
    # Remove duplicates
    seen = set()
    unique_mentioned = []
    for d in mentioned:
        if d["name"] not in seen:
            seen.add(d["name"])
            unique_mentioned.append(d)
            
    return unique_mentioned

def get_chatbot_fallback_response(user_message, history=None):
    """Smart keyword matching chatbot fallback when Gemini API key is missing."""
    msg = user_message.lower()
    history = history or []

    matched_drinks = []
    for drink in DRINK_MENU:
        score = 0
        for vibe in drink["vibes"]:
            if vibe in msg:
                score += 1
        if score > 0:
            matched_drinks.append((drink, score))

    matched_drinks.sort(key=lambda x: x[1], reverse=True)
    selected = [item[0] for item in matched_drinks[:3]]

    if not selected:
        selected = [DRINK_MENU[0], DRINK_MENU[3], DRINK_MENU[6]]

    drink_list_text = "\n".join([f"- **{d['name']}** (Rs. {d['price']})" for d in selected])

    if any(k in msg for k in ["hello", "hi", "hey", "hii", "yo", "kya haal", "kya peena hai"]):
        category = "greeting"
    elif any(k in msg for k in ["garam", "hot", "coffee", "espresso", "chai", "latte", "warm"]):
        category = "hot"
    elif any(k in msg for k in ["meetha", "sweet", "boba", "shake", "dessert", "cookie", "chocolate"]):
        category = "sweet"
    elif any(k in msg for k in ["thanda", "cold", "refreshing", "iced", "smoothie", "frapp", "mojito"]):
        category = "cold"
    elif any(k in msg for k in ["healthy", "light", "fresh", "detox", "avocado", "toast", "veg", "veggie"]):
        category = "healthy"
    elif any(k in msg for k in ["savory", "snack", "pasta", "bread", "nachos", "sandwich", "flatbread", "croissant"]):
        category = "savory"
    elif any(k in msg for k in ["thanks", "thank you", "dhanyavaad", "shukriya"]):
        category = "thanks"
    else:
        category = "default"

    followup = len(history) >= 2
    template_index = (len(msg) + len(history) + sum(ord(ch) for ch in msg)) % 3

    if category == "greeting":
        templates = [
            f"Heyy! VibeBrew here 🥤 What’s your mood today — cozy, sweet, or something sharp and strong?\n\n{drink_list_text}\n\nIf you want, I can narrow it down fast and add one straight to your cart.",
            f"Hey! I’m already vibing with your order. 🌈 These are the picks that feel most on-point right now:\n\n{drink_list_text}\n\nTell me if you want something cold, hot, or extra sweet and I’ll lock it in.",
            f"Yo! Kya peena hai aaj? I’m reading your vibe and these feel like the best first bets:\n\n{drink_list_text}\n\nSay the word and I’ll help you pick one like a real cafe buddy."
        ]
    elif category == "hot":
        templates = [
            f"Warm-and-cozy mode activated ☕ These are the best hot picks for your vibe:\n\n{drink_list_text}\n\nLowkey perfect if you want comfort in a cup.",
            f"Okay, you’re going for the ‘comfort energy’ route. 🔥 These hot options are looking especially right:\n\n{drink_list_text}\n\nWant me to pick the boldest one for you?",
            f"Garam vibes only, got it. ☕ I’d steer you toward these first:\n\n{drink_list_text}\n\nIf you want, I can also suggest a sweeter or lighter version."
        ]
    elif category == "sweet":
        templates = [
            f"Sweet tooth detected 🍭 You’re in your meetha era and these feel very right:\n\n{drink_list_text}\n\nHonestly, these are the kind of picks that just hit instantly.",
            f"Aha, we’re going full dessert-mode today ✨ These sweet options are the most on-brand:\n\n{drink_list_text}\n\nPick one and I’ll help you get it into your order.",
            f"That sounds like a very valid craving 😌 These sweet picks are lowkey elite:\n\n{drink_list_text}\n\nWant the most indulgent one or the lighter one?"
        ]
    elif category == "cold":
        templates = [
            f"Cold and refreshing energy? Perfect ❄️ These are my top picks for that vibe:\n\n{drink_list_text}\n\nThey’re crisp, chill, and very easy to love.",
            f"Thanda thanda cool cool vibe incoming 🌊 These are the freshest options I’d suggest:\n\n{drink_list_text}\n\nIf you want, I can also make it more fruity or more coffee-ish.",
            f"You want that icy, fresh kind of reset? Nice choice 😌 Try one of these:\n\n{drink_list_text}\n\nI can help you choose the one that feels most like your mood."
        ]
    elif category == "healthy":
        templates = [
            f"Clean and balanced is a strong move 💚 These lighter options feel very right:\n\n{drink_list_text}\n\nGreat if you want something fresh without going overboard.",
            f"You’re going for the fresh-and-light route? Love that 🌿 These are the most fitting picks:\n\n{drink_list_text}\n\nThey’re easy, fresh, and still super satisfying."
        ]
    elif category == "savory":
        templates = [
            f"Savory cravings are a whole mood 🍽️ These are the best fits from the menu:\n\n{drink_list_text}\n\nPerfect if you want something hearty instead of a drink-only order.",
            f"Okay, you want the comfort-food lane. These savory picks are looking strong:\n\n{drink_list_text}\n\nI’d go for one of these if I were choosing for the vibe."
        ]
    elif category == "thanks":
        templates = [
            f"Anytime! 😊 I’m always here to help you pick your next cafe order.\n\n{drink_list_text}\n\nIf you want, I can also suggest something closer to your exact mood.",
            f"Happy to help ✨ If you want another round of suggestions, I’ve got you:\n\n{drink_list_text}"
        ]
    else:
        if followup:
            templates = [
                f"You’re still in the mood-testing phase, I see 😎 I’d nudge you toward these based on the vibe so far:\n\n{drink_list_text}\n\nTell me if you want something sweeter, bolder, or lighter and I’ll refine it.",
                f"No stress, we can keep exploring your vibe together 🌈 These are the safest picks from the menu right now:\n\n{drink_list_text}\n\nIf you want a more exact match, give me one more clue."
            ]
        else:
            templates = [
                f"Hey there! VibeBrew AI here 🥤 Based on your vibe, these are the absolute favorites from our menu:\n\n{drink_list_text}\n\nTell me if you want something sweeter, colder, warmer, or more healthy and I’ll narrow it down.",
                f"You’ve got me curious about your vibe 😌 These are the picks that feel most on-point right now:\n\n{drink_list_text}\n\nSay the word and I’ll help you pick one like a real cafe buddy.",
                f"No cap, you’ve got options 😌 I’d start with these from the menu:\n\n{drink_list_text}\n\nIf you want, I can make it more specific to your mood in one line."
            ]

    response = random.choice(templates)
    return response, selected

def get_chatbot_response(user_message, history=None):
    """Generates chatbot response using Gemini API or fallback."""
    api_key = Config.GEMINI_API_KEY
    
    if not api_key:
        print("Using rule-based chatbot fallback...")
        text_resp, suggested_drinks = get_chatbot_fallback_response(user_message, history=history)
        return text_resp, suggested_drinks
        
    try:
        genai.configure(api_key=api_key)
        
        # System instructions
        system_instruction = (
            "You are 'VibeBrew AI', the official GenZ AI chatbot for 'No Cap Cafe'. "
            "You talk in a trendy, friendly, and energetic tone, using GenZ slang mixed with Hinglish (Hindi + English) naturally. "
            "For example: use words like 'lowkey', 'highkey', 'no cap', 'slays', 'fire', 'vibe check', 'kya peena hai', 'try karo'. "
            "Here is our exclusive menu with prices:\n"
            "- Neon Matcha Latte (Cold, Sweet, Earthy, Rs. 240)\n"
            "- Cosmic Espresso (Hot, Strong, Bitter-sweet, Rs. 180)\n"
            "- Electric Blue Curacao (Cold, Sweet, Tangy, Fizzy, Rs. 190)\n"
            "- Bubblegum Boba Shake (Cold, Very Sweet, Creamy, Rs. 260)\n"
            "- Charcoal Detox Latte (Hot/Cold, Mildly Sweet, Healthy, Rs. 220)\n"
            "- Sunset Peach Iced Tea (Cold, Sweet, Fruity, Refreshing, Rs. 170)\n"
            "- Hazelnut Vibe Cold Brew (Cold, Bold, Nutty, Sweet, Rs. 210)\n\n"
            "Your Rules:\n"
            "1. Recommend exactly 2 or 3 drinks from our menu that best match what the user is asking for (e.g. sweet, cold, healthy, strong).\n"
            "2. Do NOT suggest any drink that is not on our menu.\n"
            "3. Keep your response concise, engaging, and under 4-5 sentences.\n"
            "4. Always mention the exact names of the suggested drinks in your text so the system can parse them.\n"
            "5. Ask if they want you to add any of the recommended drinks to their cart/order."
        )
        
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=system_instruction
        )
        
        # Build prompt with history if available
        # Format history as simple text lines to maintain context in a lightweight way
        chat_prompt = ""
        if history:
            for chat in history[-6:]: # Keep last 6 exchanges
                role = "User" if chat["sender"] == "user" else "VibeBrew AI"
                chat_prompt += f"{role}: {chat['message']}\n"
        
        chat_prompt += f"User: {user_message}\n"
        chat_prompt += "VibeBrew AI:"
        
        response = model.generate_content(chat_prompt)
        response_text = response.text.strip()
        
        # Extract suggested drinks from the AI response
        suggested_drinks = extract_mentioned_drinks(response_text)
        
        # If no drinks were matched (AI forgot to mention menu names), use the fallback to find them
        if not suggested_drinks:
            _, fallback_drinks = get_chatbot_fallback_response(user_message, history=history)
            suggested_drinks = fallback_drinks
            
        return response_text, suggested_drinks
        
    except Exception as e:
        print(f"Error calling Gemini API ({e}). Falling back to rule-based response.")
        text_resp, suggested_drinks = get_chatbot_fallback_response(user_message, history=history)
        return text_resp, suggested_drinks
