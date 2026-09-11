"""
Farmer Advisory Engine
Provides scientifically defensible, general feeding and storage guidance across 4 languages
(English, Tamil, Hindi, Telugu).
"""

ADVISORY_DATA = {
    "en": {
        "Good": {
            "summary": "Visual characteristics are consistent with properly preserved silage. Low surface discoloration.",
            "feeding": "✅ **Feeding Guidance**: Suitable for further feeding decisions according to the animal’s ration requirements. Monitor routine intake and herd response.",
            "storage": "📦 **Storage & Silo Care**: Maintain airtight polythene covering on bunker/silo face. Re-seal promptly after daily extraction to prevent air exposure.",
            "health": "🩺 **Cattle Health & Safety**: Low visible mold risk. Ensure balanced mineral supplementation and routine veterinary care.",
            "adulteration_clean": "✅ No chemical adulterants or excessive sediment detected in field tests.",
        },
        "Average": {
            "summary": "Visual characteristics indicate moderate quality or partial weathering/aerobic exposure.",
            "feeding": "⚠️ **Feeding Guidance**: Consider blending with suitable fresh forage and review storage/fermentation conditions. Inspect for localized spoiled patches before use.",
            "storage": "📦 **Storage & Silo Care**: Remove and discard any dried or weathered surface crust. Ensure tight compaction and weight the plastic sheet to eliminate air pockets.",
            "health": "🩺 **Cattle Health & Safety**: Visible spoilage patterns may trigger a contamination-risk warning. Definitive mycotoxin detection requires laboratory testing. Monitor milk yield and intake.",
            "adulteration_clean": "✅ No chemical adulterants detected in field checks.",
        },
        "Poor": {
            "summary": "Visual characteristics indicate severe surface spoilage or mold growth.",
            "feeding": "🚨 **Feeding Precaution**: Avoid using visibly spoiled material and seek professional or laboratory assessment if contamination is suspected. Do not feed spoiled sections to lactating, pregnant, or young animals.",
            "storage": "📦 **Storage & Silo Care**: Segregate and remove the affected spoiled material from the bunker to prevent spread. Inspect seal integrity for tears or air leaks.",
            "health": "🩺 **Veterinary Notice**: Visible spoilage patterns may trigger a contamination-risk warning. Definitive mycotoxin detection requires laboratory testing. If cattle show signs of illness, consult a licensed veterinarian immediately.",
            "adulteration_clean": "⚠️ Discard visibly decayed portions.",
        }
    },
    
    "ta": {
        "Good": {
            "summary": "முறையாக பாதுகாக்கப்பட்ட சைலேஜின் பார்வை பண்புகளுடன் ஒத்துப்போகிறது. நிறமாற்றம் குறைவாக உள்ளது.",
            "feeding": "✅ **தீவன வழிகாட்டுதல்**: கால்நடைகளின் தினசரி தேவைக்கேற்ப தீவன முடிவுகளை எடுக்க ஏற்றது. வழக்கமான தீவன உட்கொள்ளலை கண்காணிக்கவும்.",
            "storage": "📦 **சேமிப்பு பராமரிப்பு**: சைலோ குழியை பாலித்தீன் தாள் கொண்டு காற்று புகாதவாறு மூடி வைக்கவும். தீவனம் எடுத்த பின் உடனே மூடவும்.",
            "health": "🩺 **கால்நடை ஆரோக்கியம்**: பார்வைக்கு பூஞ்சை பாதிப்பு குறைவாக உள்ளது. வழக்கமான தாது உப்புகள் மற்றும் மருத்துவ பராமரிப்பை தொடரவும்.",
            "adulteration_clean": "✅ கள சோதனைகளில் ரசாயன கலப்படம் அல்லது அதிகப்படியான மண் படிவு இல்லை.",
        },
        "Average": {
            "summary": "நடுத்தர தரம் அல்லது காற்று பட்டதற்கான பார்வை அறிகுறிகள் தென்படுகின்றன.",
            "feeding": "⚠️ **தீவன வழிகாட்டுதல்**: தகுந்த பசுந்தீவனத்துடன் கலந்து கொடுப்பதை பரிசீலிக்கவும்; சேமிப்பு மற்றும் நொதித்தல் நிலைகளை சரிபார்க்கவும். நிறம் மாறிய பகுதிகளை அப்புறப்படுத்தவும்.",
            "storage": "📦 **சேமிப்பு பராமரிப்பு**: மேற்பகுதியில் உள்ள காய்ந்த அல்லது நிறம் மாறிய பகுதியை நீக்கிவிட்டு, மீதமுள்ளவற்றை காற்று புகாமல் இறுக்கமாக மூடவும்.",
            "health": "🩺 **கால்நடை ஆரோக்கியம்**: கண்ணுக்கு தெரியும் கெட்டுப்போன பகுதிகள் நச்சு அபாய எச்சரிக்கையை குறிக்கலாம். துல்லியமான நச்சு உறுதிப்படுத்தலுக்கு ஆய்வக பரிசோதனை தேவை.",
            "adulteration_clean": "✅ யூரியா போன்ற ரசாயன கலப்படம் இல்லை.",
        },
        "Poor": {
            "summary": "மேற்பரப்பில் அதிகப்படியான பூஞ்சை அல்லது அழுகிய பார்வை அறிகுறிகள் தென்படுகின்றன.",
            "feeding": "🚨 **தீவன எச்சரிக்கை**: கண்ணுக்கு தெரியும் கெட்டுப்போன தீவனத்தை பயன்படுத்துவதை தவிர்க்கவும்; சந்தேகம் இருந்தால் ஆய்வக பரிசோதனையை நாடவும். கறவை மற்றும் சினை மாடுகளுக்கு கொடுக்க வேண்டாம்.",
            "storage": "📦 **சேமிப்பு பராமரிப்பு**: கெட்டுப்போன பகுதியை உடனடியாக பிரித்து அப்புறப்படுத்தவும். சைலோ உறையில் காற்று கசிவு உள்ளதா என சரிபார்க்கவும்.",
            "health": "🩺 **கால்நடை மருத்துவ எச்சரிக்கை**: கண்ணுக்கு தெரியும் கெட்டுப்போன பகுதிகள் நச்சு அபாய எச்சரிக்கையை குறிக்கலாம். துல்லியமான நச்சு உறுதிப்படுத்தலுக்கு ஆய்வக பரிசோதனை தேவை. மாடுகள் சோர்வடைந்தால் உடனடியாக கால்நடை மருத்துவரை அணுகவும்.",
            "adulteration_clean": "⚠️ அழுகிய பகுதிகளை அப்புறப்படுத்தவும்.",
        }
    },
    
    "hi": {
        "Good": {
            "summary": "उचित रूप से संरक्षित साइलेज के दृश्य लक्षणों के अनुरूप।",
            "feeding": "✅ **आहार सलाह**: पशु की राशन आवश्यकता के अनुसार आहार निर्णय लेने के लिए उपयुक्त। दैनिक आहार ग्रहण की निगरानी करें।",
            "storage": "📦 **साइलो सुरक्षा**: साइलो फेस को पॉलीथिन शीट से कसकर ढक कर रखें। दैनिक उपयोग के बाद तुरंत सील करें।",
            "health": "🩺 **पशु स्वास्थ्य**: दृश्य फफूंद का खतरा कम है। संतुलित खनिज मिश्रण और नियमित पशु चिकित्सा जारी रखें।",
            "adulteration_clean": "✅ कोई रासायनिक मिलावट या अत्यधिक मिट्टी नहीं पाई गई।",
        },
        "Average": {
            "summary": "मध्यम गुणवत्ता या हवा लगने के दृश्य लक्षण दिख रहे हैं।",
            "feeding": "⚠️ **आहार सलाह**: उपयुक्त हरे चारे के साथ मिलाने पर विचार करें और भंडारण/किण्वन स्थितियों की समीक्षा करें।",
            "storage": "📦 **साइलो सुरक्षा**: ऊपरी सूखी या रंग बदली परत को हटा दें और बाकी हिस्से को हवा रहित सील करें।",
            "health": "🩺 **पशु स्वास्थ्य**: दृश्य सड़न पैटर्न संदूषण जोखिम की चेतावनी दे सकते हैं। निश्चित मायकोटॉक्सिन पहचान के लिए प्रयोगशाला परीक्षण आवश्यक है।",
            "adulteration_clean": "✅ कोई रासायनिक मिलावट नहीं पाई गई।",
        },
        "Poor": {
            "summary": "सतह पर अत्यधिक फफूंद या सड़न के दृश्य लक्षण दिख रहे हैं।",
            "feeding": "🚨 **आहार चेतावनी**: स्पष्ट रूप से खराब सामग्री का उपयोग करने से बचें और संदूषण का संदेह होने पर पेशेवर या प्रयोगशाला मूल्यांकन करवाएं।",
            "storage": "📦 **साइलो सुरक्षा**: बाकी चारे को बचाने के लिए खराब हिस्से को तुरंत अलग करें और गड्ढे की जांच करें।",
            "health": "🩺 **पशु चिकित्सा नोटिस**: दृश्य सड़न पैटर्न संदूषण जोखिम की चेतावनी दे सकते हैं। निश्चित मायकोटॉक्सिन पहचान के लिए प्रयोगशाला परीक्षण आवश्यक है। तत्काल पशु चिकित्सक से संपर्क करें।",
            "adulteration_clean": "⚠️ खराब हिस्से का उपयोग न करें।",
        }
    },
    
    "te": {
        "Good": {
            "summary": "సక్రమంగా భద్రపరచబడిన సైలేజ్ విజువల్ లక్షణాలకు అనుగుణంగా ఉంది.",
            "feeding": "✅ **మేత మార్గదర్శకాలు**: పశువుల పోషణ అవసరాలకు అనుగుణంగా మేత నిర్ణయాలు తీసుకోవడానికి అనుకూలం.",
            "storage": "📦 **నిల్వ జాగ్రత్తలు**: సైలో గుంతను పాలిథిన్ కవర్‌తో గాలి చొరబడకుండా గట్టిగా కప్పి ఉంచండి.",
            "health": "🩺 **పశు ఆరోగ్యం**: విజువల్ ఫంగస్ ప్రమాదం తక్కువగా ఉంది. సాధారణ పశువైద్య సంరక్షణ కొనసాగించండి.",
            "adulteration_clean": "✅ ఎటువంటి రసాయన కల్తీ గుర్తించబడలేదు.",
        },
        "Average": {
            "summary": "మధ్యస్థ నాణ్యత లేదా గాలి తగిలిన విజువల్ లక్షణాలు కనిపిస్తున్నాయి.",
            "feeding": "⚠️ **మేత మార్గదర్శకాలు**: తాజా పచ్చి మేతతో కలపడాన్ని పరిశీలించండి మరియు నిల్వ/కిణ్వ ప్రక్రియ పరిస్థితులను సమీక్షించండి.",
            "storage": "📦 **నిల్వ జాగ్రత్తలు**: పైభాగంలోని ఎండిన పొరను తీసివేసి మిగిలిన దాన్ని గాలి చొరబడకుండా భద్రపరచండి.",
            "health": "🩺 **పశు ఆరోగ్యం**: విజువల్ స్పాయిలేజ్ నమూనాలు కలుషిత ప్రమాద హెచ్చరికను సూచించవచ్చు. ఖచ్చితమైన మైకోటాక్సిన్ నిర్ధారణకు ల్యాబ్ పరీక్ష అవసరం.",
            "adulteration_clean": "✅ ఎటువంటి రసాయన కల్తీ లేదు.",
        },
        "Poor": {
            "summary": "ఉపరితలంపై తీవ్రమైన బూజు లేదా కుళ్ళిన విజువల్ లక్షణాలు ఉన్నాయి.",
            "feeding": "🚨 **మేత హెచ్చరిక**: స్పష్టంగా పాడైపోయిన పదార్థాన్ని వాడవద్దు; అనుమానం ఉంటే ప్రయోగశాల పరీక్ష చేయించండి.",
            "storage": "📦 **నిల్వ జాగ్రత్తలు**: ఇతర మేతను కాపాడటానికి పాడైన భాగాన్ని వెంటనే తొలగించండి.",
            "health": "🩺 **పశువైద్య హెచ్చరిక**: విజువల్ స్పాయిలేజ్ నమూనాలు కలుషిత ప్రమాద హెచ్చరికను సూచించవచ్చు. ఖచ్చితమైన నిర్ధారణకు ల్యాబ్ పరీక్ష అవసరం. పశువు అస్వస్థతకు గురైతే వెంటనే పశువైద్యుడిని సంప్రదించండి.",
            "adulteration_clean": "⚠️ పాడైన భాగాన్ని తొలగించండి.",
        }
    }
}


def get_farmer_advisory(quality_grade, lang_code="en", urea_status="Negative", sand_mm=0.0):
    """
    Returns structured farmer advisory based on predicted quality category and field checks.
    """
    lang_key = lang_code if lang_code in ADVISORY_DATA else "en"
    grade_key = quality_grade if quality_grade in ["Good", "Average", "Poor"] else "Average"
    
    base_adv = ADVISORY_DATA[lang_key][grade_key]
    
    # Adulteration interpretation
    adulteration_notes = []
    if "positive" in urea_status.lower():
        if lang_key == "ta":
            adulteration_notes.append("🚨 **யூரியா கலப்பட எச்சரிக்கை**: செயற்கை யூரியா கலப்படம் சந்தேகிக்கப்படுகிறது. பயன்பாட்டை தவிர்க்கவும்.")
        elif lang_key == "hi":
            adulteration_notes.append("🚨 **यूरिया मिलावट चेतावनी**: सिंथेटिक यूरिया मिलावट संदिग्ध है। उपयोग से बचें।")
        elif lang_key == "te":
            adulteration_notes.append("🚨 **యూరియా కల్తీ హెచ్చరిక**: సింథటిక్ యూరియా కల్తీ అనుమానించబడింది. వాడకం ఆపండి.")
        else:
            adulteration_notes.append("🚨 **Urea Adulteration Alert**: Synthetic NPN adulteration suspected. Avoid feeding.")
            
    if sand_mm > 3.0:
        if lang_key == "ta":
            adulteration_notes.append(f"⚠️ **மண் படிவு ({sand_mm} மி.மீ)**: பாதுகாப்பான 3 மி.மீ அளவை விட அதிகம்.")
        elif lang_key == "hi":
            adulteration_notes.append(f"⚠️ **बालू/मिट्टी ({sand_mm} मिमी)**: 3 मिमी की सुरक्षित सीमा से अधिक है।")
        elif lang_key == "te":
            adulteration_notes.append(f"⚠️ **ఇసుక పరిమాణం ({sand_mm} మి.మీ)**: 3 మి.మీ సురక్షిత పరిమితి దాటింది.")
        else:
            adulteration_notes.append(f"⚠️ **Sand/Soil Sedimentation ({sand_mm} mm)**: Exceeds the 3.0 mm safe harvesting baseline.")
            
    adulteration_summary = "\n\n".join(adulteration_notes) if adulteration_notes else base_adv["adulteration_clean"]
    
    return {
        "summary": base_adv["summary"],
        "feeding": base_adv["feeding"],
        "storage": base_adv["storage"],
        "health": base_adv["health"],
        "adulteration": adulteration_summary
    }
