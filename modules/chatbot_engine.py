"""
Tamil & Multilingual AI Silage Advisory Chatbot & Voice Assistant Engine
Provides general advisory guidance while strictly adhering to veterinary safety boundaries.
"""

KNOWLEDGE_BANK = {
    "ta": {
        "can_feed": {
            "Good": "இந்த மாதிரி பார்வை மதிப்பீட்டில் 'நல்ல தரம்' (Good) வகையுடன் ஒத்துப்போகிறது. கால்நடைகளின் தினசரி தேவைக்கேற்ப தீவன முடிவுகளை எடுக்க ஏற்றது.",
            "Average": "இந்தப் படம் நடுத்தர தரமாகத் தெரிகிறது (Average). நிறம் மாறிய அல்லது காய்ந்த பகுதிகளை நீக்கிவிட்டு, பசுந்தீவனத்துடன் கலந்து கொடுப்பதை பரிசீலிக்கவும்.",
            "Poor": "🚨 எச்சரிக்கை: இந்த மாதிரியில் அதிகப்படியான பூஞ்சை அல்லது கெட்டுப்போன பார்வை அறிகுறிகள் தென்படுகின்றன (Poor). இத்தகைய தீவனத்தை பயன்படுத்துவதை தவிர்க்கவும்; சந்தேகம் இருந்தால் ஆய்வக பரிசோதனையை நாடவும்."
        },
        "milk_impact": {
            "Good": "முறையாக நொதித்த நல்ல தரமான சைலேஜ் கால்நடைகளின் செரிமானத்தை சீராக்கி, பால் உற்பத்தி திறனை பராமரிக்க உதவும்.",
            "Average": "நடுத்தர தரம் உள்ள போது தீவன சமநிலையை பராமரிக்க தேவையான தாதுக் கலவை மற்றும் சரிவிகித பசுந்தீவனம் வழங்க பரிசீலிக்கலாம்.",
            "Poor": "கெட்டுப்போன அல்லது பூஞ்சை பிடித்த தீவனம் கால்நடைகளில் செரிமான கோளாறுகளை ஏற்படுத்தி பால் உற்பத்தியை கணிசமாக குறைக்க வாய்ப்புள்ளது."
        },
        "pregnant_cows": {
            "Good": "சினை மாடுகளுக்கு சமச்சீரான தீவன திட்டத்தின் ஒரு பகுதியாக நல்ல தரமான சைலேஜை வழங்கலாம்.",
            "Average": "சினை மாடுகளுக்கு கொடுக்கும்போது கவனமாக இருக்கவும். பூஞ்சை இல்லாத நல்ல பகுதியை மட்டுமே பசுந்தீவனத்துடன் சேர்த்து வழங்கவும்.",
            "Poor": "🚨 எச்சரிக்கை: பார்வைக்கு அழுகிய அல்லது பூஞ்சை பிடித்த தீவனத்தை சினை மாடுகளுக்கு எக்காரணம் கொண்டும் கொடுக்க வேண்டாம்."
        },
        "mold_treatment": {
            "general": "சைலேஜில் பார்வைக்கு பூஞ்சை தென்பட்டால்:\n1. கெட்டுப்போன மேற்பகுதியை உடனடியாக அப்புறப்படுத்தி மற்ற தீவனத்தை பாதுகாக்கவும்.\n2. மீதமுள்ள பகுதியை உடனடியாக காற்று புகாதவாறு பாலித்தீன் தாள் கொண்டு மூடவும்.\n3. நச்சுத்தன்மை சந்தேகம் இருந்தால் மாதிரி எடுத்து ஆய்வக பரிசோதனை செய்யவும்."
        },
        "storage": {
            "general": "சைலேஜ் சேமிப்பு மேலாண்மை:\n1. குழியை பாலித்தீன் தாள் கொண்டு காற்று புகாதவாறு மூடி வைக்கவும்.\n2. தினமும் தீவனம் எடுத்த பிறகு முகப்பு பகுதியை உடனே மூடிவிடவும்.\n3. மழைநீர் மற்றும் காற்று உள்ளே செல்லாமல் கண்காணிக்கவும்."
        },
        "urea_test": {
            "general": "யூரியா ஸ்ட்ரிப் சோதனை என்பது தீவனத்தில் செயற்கை யூரியா கலக்கப்பட்டுள்ளதா என்பதை கண்டறியும் ஒரு கள சோதனையாகும்."
        },
        "vet_consult": {
            "general": "மாடு தீவனம் உண்ணாமல் தவிர்த்தாலோ, கடுமையான வயிற்றுப்போக்கு அல்லது சோர்வு காணப்பட்டாலோ, உடனே உங்கள் பகுதி அரசு கால்நடை மருத்துவரை அணுகவும்."
        },
        "default": {
            "Good": "இந்த மாதிரி முறையாக பாதுகாக்கப்பட்ட சைலேஜின் பார்வை அறிகுறிகளுடன் உள்ளது.",
            "Average": "இந்த மாதிரி நடுத்தர பார்வை தரத்தில் உள்ளது. சேமிப்பு நிலைகளை சரிபார்க்கவும்.",
            "Poor": "இந்த மாதிரியில் பூஞ்சை மற்றும் கெட்டுப்போன அறிகுறிகள் உள்ளன. பயன்பாட்டை தவிர்க்கவும்."
        }
    },
    
    "en": {
        "can_feed": {
            "Good": "Based on the visual assessment, this sample is consistent with Good Quality silage. It is suitable for further feeding decisions according to the animal's ration requirements.",
            "Average": "This sample shows Moderate / Average quality visual indicators. Consider blending with suitable fresh forage and review storage/fermentation conditions.",
            "Poor": "🚨 Precaution Alert: This sample shows severe visible spoilage patterns. Avoid using visibly spoiled material and seek professional or laboratory assessment if contamination is suspected."
        },
        "milk_impact": {
            "Good": "Properly fermented silage supports healthy rumen motility and helps sustain consistent milk yield.",
            "Average": "Moderate quality forage may require balancing with fresh green fodder and mineral supplementation to maintain optimal production.",
            "Poor": "Spoiled or moldy forage can cause digestive upset, feed refusal, and a sharp decline in daily milk production."
        },
        "pregnant_cows": {
            "Good": "Good quality silage can be safely integrated into balanced rations for pregnant stock alongside adequate minerals.",
            "Average": "Exercise caution with pregnant stock. Feed only clean, unweathered forage blended with fresh forage.",
            "Poor": "🚨 Severe Precaution: Visibly moldy or decayed silage should never be fed to pregnant animals due to reproductive and metabolic risks."
        },
        "mold_treatment": {
            "general": "If visible surface mold is observed:\n1. Segregate and discard the spoiled surface crust immediately.\n2. Re-compact and tightly reseal the silo face with UV-stabilized sheeting.\n3. Send suspect batches for definitive laboratory mycotoxin testing."
        },
        "storage": {
            "general": "Key silo storage practices:\n1. Maintain airtight anaerobic conditions with weighted covers.\n2. Minimize open face exposure after daily feed removal.\n3. Prevent rainwater seepage around bunker edges."
        },
        "urea_test": {
            "general": "The urea test strip check screens for illicit synthetic non-protein nitrogen (NPN) adulteration."
        },
        "vet_consult": {
            "general": "If animals exhibit signs of illness, bloat, or acute feed refusal, isolate the cattle and consult a licensed veterinarian immediately."
        },
        "default": {
            "Good": "This sample displays optimal visual characteristics. Continue proper airtight storage hygiene.",
            "Average": "This sample shows moderate visual characteristics. Ensure adequate compaction and blend as needed.",
            "Poor": "This sample shows visible spoilage patterns. Segregate the batch to protect herd health."
        }
    }
}


def query_advisory_assistant(user_prompt, scan_context=None, lang_code="ta"):
    """
    Processes user queries and returns context-aware general guidance.
    """
    lang = lang_code if lang_code in KNOWLEDGE_BANK else "en"
    kb = KNOWLEDGE_BANK[lang]
    
    current_grade = scan_context.get("quality_grade", "Average") if scan_context else "Average"
    mold_score = scan_context.get("mold_proxy_score", 2.5) if scan_context else 2.5
    
    prompt_lower = user_prompt.lower()
    
    # Intent Detection
    if any(w in prompt_lower for w in ["கொடுக்கலாமா", "feed", "சாப்பிட", "உணவளிக்க", "खिलाएं", "తినిపించ", "give"]):
        intent = "can_feed"
        resp = kb["can_feed"].get(current_grade, kb["default"][current_grade])
    elif any(w in prompt_lower for w in ["பால்", "milk", "yield", "दूध", "పాలు"]):
        intent = "milk_impact"
        resp = kb["milk_impact"].get(current_grade, kb["default"][current_grade])
    elif any(w in prompt_lower for w in ["சினை", "pregnant", "கர்ப்ப", "गाभिन", "చూడి"]):
        intent = "pregnant_cows"
        resp = kb["pregnant_cows"].get(current_grade, kb["default"][current_grade])
    elif any(w in prompt_lower for w in ["பூஞ்சை", "mold", "fungus", "फफूंद", "బూజు"]):
        intent = "mold_treatment"
        resp = kb["mold_treatment"]["general"]
    elif any(w in prompt_lower for w in ["சேமிப்பு", "storage", "silo", "भंडारण", "నిల్వ"]):
        intent = "storage"
        resp = kb["storage"]["general"]
    elif any(w in prompt_lower for w in ["யூரியா", "urea", "यूरिया", "యూరియా"]):
        intent = "urea_test"
        resp = kb["urea_test"]["general"]
    elif any(w in prompt_lower for w in ["டாக்டர்", "vet", "மருத்துவர்", "doctor", "चिकित्सक", "వైద్యుడు"]):
        intent = "vet_consult"
        resp = kb["vet_consult"]["general"]
    else:
        intent = "default"
        resp = kb["default"].get(current_grade, kb["default"]["Average"])
        
    if scan_context:
        if lang == "ta":
            ctx_prefix = f"[தற்போதைய ஸ்கேன்: {current_grade} தரம் | பூஞ்சை குறியீடு: {mold_score}/5.0]\n\n"
        else:
            ctx_prefix = f"[Active Scan: Grade = {current_grade} | Mold Proxy = {mold_score}/5.0]\n\n"
        full_response = ctx_prefix + resp
    else:
        full_response = resp
        
    return full_response
