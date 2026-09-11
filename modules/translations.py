"""
Clean Multilingual Dictionary for Silage & Feed Quality Scanner
"""

TRANSLATIONS = {
    "English": {
        "lang_code": "en",
        "app_title": "Silage & Feed Quality Scanner",
        "app_subtitle": "Fast local quality screening for livestock silage",
        
        # Navigation
        "nav_scan": "📷 Scan Feed",
        "nav_history": "📜 Scan History",
        "nav_field_tests": "🧪 Field Tests Guide",
        
        # Input
        "input_mode_label": "Input Mode",
        "mode_camera": "📷 Camera",
        "mode_upload": "📁 Upload File",
        "feed_type_label": "Feed Type",
        "upload_prompt": "Upload feed sample image",
        "camera_prompt": "Capture feed sample",
        "preview_caption": "Sample Preview",
        "btn_analyze": "🔍 Analyze Quality",
        "field_checks_expander": "⚙️ Field Checks (Optional Adulteration)",
        
        # Validation Alerts
        "alert_low_quality_title": "Image Quality Issue",
        "alert_low_quality_blur": "Image is blurry. Please hold steady and recapture.",
        "alert_low_quality_dark": "Image is too dark. Please take photo with better lighting.",
        "alert_low_quality_overexp": "Image is overexposed. Avoid direct glare.",
        "alert_low_quality_small": "Image resolution is too low.",
        "alert_tips": [
            "Keep camera 15–20 cm from sample.",
            "Fill the frame with feed.",
            "Avoid direct harsh reflections."
        ],
        "alert_not_silage_title": "Non-Silage Image Detected",
        "alert_not_silage_msg": "The uploaded image does not match fermented silage or livestock forage characteristics. Please upload a clear photo of silage.",
        
        # Results
        "results_title": "Quality Assessment",
        "grade_good": "Good Quality",
        "grade_avg": "Average Quality",
        "grade_poor": "Poor / Spoiled",
        "status_good_sub": "Sample shows healthy green/yellow forage characteristics.",
        "status_avg_sub": "Sample shows moderate weathering or partial color change.",
        "status_poor_sub": "Sample shows visible darkening or surface mold.",
        "confidence_label": "Model Confidence",
        "low_confidence_warning": "Low confidence (< 60%). Verify with another photo.",
        "mold_proxy_label": "Mold Proxy Score",
        "prob_dist_title": "Quality Class Probabilities",
        "visual_indicators_title": "Surface Indicators",
        "ind_leaf": "🌿 Green Material",
        "ind_grain": "🌽 Grain / Corn",
        "ind_browning": "🟤 Browning / Decay",
        "ind_mold": "🍄 Mold Surface",
        
        # Grad-CAM
        "gradcam_title": "Model Attention (Grad-CAM)",
        "gradcam_sub": "Highlights image regions that influenced the model prediction.",
        "orig_image_label": "Original Photo",
        "overlay_image_label": "Grad-CAM Heatmap",
        
        # Practical Guidelines
        "guidelines_header": "Farmer Handling Guidelines",
        "scientific_disclaimer": "Note: Visual screening tool. For exact lab values (protein, mycotoxins), send sample for lab testing.",
        
        # Field Tests
        "urea_test_title": "Urea Strip Test",
        "urea_neg": "Negative (Clean)",
        "urea_pos": "Positive (Urea Present)",
        "sand_test_title": "Sand / Sediment Depth (mm)",
        
        # History
        "history_title": "Scan History",
        "history_filter_all": "All",
        "history_filter_good": "Good",
        "history_filter_avg": "Average",
        "history_filter_poor": "Poor",
        "history_sort_newest": "Newest",
        "history_sort_oldest": "Oldest",
        "btn_compare": "Compare Two Scans",
        "btn_clear_all": "Clear History",
        "no_history_msg": "No past scans recorded.",
        "scan_saved_toast": "Saved scan #{} to history",
        
        # Compare
        "compare_title": "Scan Comparison",
        "compare_select_a": "Baseline Scan",
        "compare_select_b": "Recent Scan",
        "compare_trend_improved": "🟢 Visual quality improved compared to baseline.",
        "compare_trend_deteriorated": "🔴 Visual quality deteriorated compared to baseline.",
        "compare_trend_stable": "🟡 Visual quality is stable.",
        
        # Guide
        "field_title": "Field Adulteration Tests",
        "urea_title": "Urea Chemical Strip Test",
        "urea_principle": "Detects synthetic urea added to artificially inflate non-protein nitrogen.",
        "urea_steps": [
            "Mix 50g silage sample in 100ml clean water.",
            "Dip a urea test strip for 5 seconds.",
            "Observe color change against indicator chart within 60 seconds."
        ],
        "urea_interp": "Deep purple / blue color indicates positive urea presence.",
        "sand_title": "Sediment & Sand Test",
        "sand_principle": "Measures soil contamination accumulated during mechanical harvesting.",
        "sand_steps": [
            "Place 100g silage in a 500ml clear measuring cylinder with water.",
            "Shake vigorously and allow settling for 10 minutes.",
            "Measure the sediment layer at the bottom in millimeters."
        ],
        "sand_interp": "Under 2mm is acceptable. Greater than 4mm indicates high soil intake risk."
    },
    
    "தமிழ் (Tamil)": {
        "lang_code": "ta",
        "app_title": "சைலேஜ் தர பரிசோதனை",
        "app_subtitle": "கால்நடை தீவன தர பரிசோதனை கருவி",
        
        # Navigation
        "nav_scan": "📷 தீவன ஸ்கேன்",
        "nav_history": "📜 ஸ்கேன் வரலாறு",
        "nav_field_tests": "🧪 கள பரிசோதனை வழிகாட்டி",
        
        # Input
        "input_mode_label": "உள்ளீட்டு முறை",
        "mode_camera": "📷 கேமரா",
        "mode_upload": "📁 பதிவேற்றம்",
        "feed_type_label": "தீவன வகை",
        "upload_prompt": "தீவன புகைப்படத்தை பதிவேற்றவும்",
        "camera_prompt": "தீவனத்தை புகைப்படம் எடுக்கவும்",
        "preview_caption": "மாதிரி முன்னோட்டம்",
        "btn_analyze": "🔍 தரத்தை பரிசோதி",
        "field_checks_expander": "⚙️ கூடுதல் கள சோதனைகள் (யூரியா / மணல்)",
        
        # Validation Alerts
        "alert_low_quality_title": "படத்தின் தரம் குறைவு",
        "alert_low_quality_blur": "படம் மங்கலாக உள்ளது. நிலையாக பிடித்து மீண்டும் எடுக்கவும்.",
        "alert_low_quality_dark": "படம் மிகவும் இருட்டாக உள்ளது. வெளிச்சத்தில் எடுக்கவும்.",
        "alert_low_quality_overexp": "படத்தில் அதிக வெளிச்சம் உள்ளது.",
        "alert_low_quality_small": "படத்தின் அளவு மிகக் குறைவு.",
        "alert_tips": [
            "கேமராவை 15–20 செ.மீ தூரத்தில் வைக்கவும்.",
            "சட்டத்தை தீவனத்தால் நிரப்பவும்.",
            "நேரடி ஒளி பிரதிபலிப்பை தவிர்க்கவும்."
        ],
        "alert_not_silage_title": "சைலேஜ் அல்லாத படம்",
        "alert_not_silage_msg": "பதிவேற்றிய படம் சைலேஜ் அல்லது கால்நடை தீவனத்தை ஒத்திருக்கவில்லை. தெளிவான சைலேஜ் படத்தை பதிவேற்றவும்.",
        
        # Results
        "results_title": "தர அறிக்கை",
        "grade_good": "நல்ல தரம்",
        "grade_avg": "நடுத்தர தரம்",
        "grade_poor": "மோசமான தரம் / கெட்டுப்போனது",
        "status_good_sub": "பசுமை மற்றும் சரியான நொதித்தல் பண்புகளை கொண்டுள்ளது.",
        "status_avg_sub": "மிதமான நிறமாற்றம் அல்லது வானிலை பாதிப்பு தென்படுகிறது.",
        "status_poor_sub": "அதிகப்படியான நிறமாற்றம் அல்லது பூஞ்சை பாதிப்பு உள்ளது.",
        "confidence_label": "மாதிரி நம்பிக்கை",
        "low_confidence_warning": "குறைந்த நம்பிக்கை (< 60%). மற்றொரு புகைப்படத்தை சரிபார்க்கவும்.",
        "mold_proxy_label": "பூஞ்சை குறியீடு",
        "prob_dist_title": "வகுப்பு நிகழ்தகவு",
        "visual_indicators_title": "மேற்பரப்பு குறிகாட்டிகள்",
        "ind_leaf": "🌿 பசுந்தீவனம்",
        "ind_grain": "🌽 தானியம் / சோளம்",
        "ind_browning": "🟤 பழுப்பு / நிறமாற்றம்",
        "ind_mold": "🍄 பூஞ்சை பகுதி",
        
        # Grad-CAM
        "gradcam_title": "மாதிரி கவனம் (Grad-CAM)",
        "gradcam_sub": "கணிப்பை தீர்மானித்த முக்கிய பகுதிகளை காட்டுகிறது.",
        "orig_image_label": "அசல் புகைப்படம்",
        "overlay_image_label": "வெப்ப வரைபடம்",
        
        # Practical Guidelines
        "guidelines_header": "பயன்பாட்டு வழிகாட்டுதல்",
        "scientific_disclaimer": "குறிப்பு: இது ஒரு காட்சி திரையிடல் கருவி. துல்லியமான ஆய்வக அளவீடுகளுக்கு ஆய்வக சோதனைக்கு அனுப்பவும்.",
        
        # Field Tests
        "urea_test_title": "யூரியா சோதனை",
        "urea_neg": "கலப்படம் இல்லை (Clean)",
        "urea_pos": "யூரியா உள்ளது (Positive)",
        "sand_test_title": "மண் படிவு அளவு (மி.மீ)",
        
        # History
        "history_title": "ஸ்கேன் வரலாறு",
        "history_filter_all": "அனைத்தும்",
        "history_filter_good": "நல்ல தரம்",
        "history_filter_avg": "நடுத்தர தரம்",
        "history_filter_poor": "மோசமான தரம்",
        "history_sort_newest": "புதியவை",
        "history_sort_oldest": "பழையவை",
        "btn_compare": "இரண்டு ஸ்கேன்களை ஒப்பிடு",
        "btn_clear_all": "வரலாற்றை அழி",
        "no_history_msg": "முந்தைய ஸ்கேன் பதிவுகள் எதுவும் இல்லை.",
        "scan_saved_toast": "ஸ்கேன் #{} சேமிக்கப்பட்டது",
        
        # Compare
        "compare_title": "ஸ்கேன் ஒப்பீடு",
        "compare_select_a": "அடிப்படை ஸ்கேன்",
        "compare_select_b": "சமீபத்திய ஸ்கேன்",
        "compare_trend_improved": "🟢 தரம் மேம்பட்டுள்ளது.",
        "compare_trend_deteriorated": "🔴 தரம் குறைந்துள்ளது.",
        "compare_trend_stable": "🟡 தரம் சீராக உள்ளது.",
        
        # Guide
        "field_title": "கள பரிசோதனை முறைகள்",
        "urea_title": "யூரியா வேதியியல் சோதனை",
        "urea_principle": "செயற்கை யூரியா கலப்படத்தை கண்டறிய பயன்படுகிறது.",
        "urea_steps": [
            "50 கிராம் சைலேஜை 100 மி.லி தண்ணீரில் கலக்கவும்.",
            "யூரியா சோதனை பட்டையை 5 வினாடிகள் நனைக்கவும்.",
            "60 வினாடிகளுக்குள் நிற மாற்றத்தை சரிபார்க்கவும்."
        ],
        "urea_interp": "அடர் நீலம் அல்லது ஊதா நிறம் வந்தால் யூரியா கலப்படம் உள்ளது.",
        "sand_title": "மணல் மற்றும் படிவு சோதனை",
        "sand_principle": "அறுவடையின் போது சேர்ந்த மண் படிவுகளை கண்டறியும்.",
        "sand_steps": [
            "100 கிராம் சைலேஜை 500 மி.லி நீர் குடுவையில் போடவும்.",
            "நன்றாக குலுக்கி 10 நிமிடங்கள் வைக்கவும்.",
            "அடியில் படிந்த மணல் அளவை மி.மீ அளவில் அளவிடவும்."
        ],
        "sand_interp": "2 மி.மீ-க்கு குறைவாக இருப்பது நல்லது. 4 மி.மீ-க்கு மேல் இருந்தால் மண் மாசு அதிகம்."
    },
    
    "हिन्दी (Hindi)": {
        "lang_code": "hi",
        "app_title": "साइलेज गुणवत्ता परीक्षक",
        "app_subtitle": "पशु आहार गुणवत्ता परीक्षण उपकरण",
        
        # Navigation
        "nav_scan": "📷 चारा स्कैन",
        "nav_history": "📜 स्कैन इतिहास",
        "nav_field_tests": "🧪 फील्ड परीक्षण गाइड",
        
        # Input
        "input_mode_label": "इनपुट मोड",
        "mode_camera": "📷 कैमरा",
        "mode_upload": "📁 अपलोड",
        "feed_type_label": "चारे का प्रकार",
        "upload_prompt": "चारा फोटो अपलोड करें",
        "camera_prompt": "चारा फोटो खींचें",
        "preview_caption": "नमूना पूर्वावलोकन",
        "btn_analyze": "🔍 गुणवत्ता जांचें",
        "field_checks_expander": "⚙️ अतिरिक्त फील्ड जांच (यूरिया / रेत)",
        
        # Validation Alerts
        "alert_low_quality_title": "फोटो गुणवत्ता समस्या",
        "alert_low_quality_blur": "फोटो धुंधली है। कृपया स्थिर रखकर दोबारा लें।",
        "alert_low_quality_dark": "फोटो बहुत अंधेरी है। कृपया अच्छी रोशनी में लें।",
        "alert_low_quality_overexp": "फोटो में बहुत अधिक चमक है।",
        "alert_low_quality_small": "फोटो का आकार बहुत छोटा है।",
        "alert_tips": [
            "कैमरा 15-20 सेमी दूरी पर रखें।",
            "पूरे फ्रेम में चारा रखें।",
            "सीधी तेज रोशनी से बचें।"
        ],
        "alert_not_silage_title": "साइलेज नहीं है",
        "alert_not_silage_msg": "अपलोड की गई फोटो साइलेज या चारे से मेल नहीं खाती। कृपया स्पष्ट साइलेज फोटो अपलोड करें।",
        
        # Results
        "results_title": "गुणवत्ता रिपोर्ट",
        "grade_good": "उत्तम गुणवत्ता",
        "grade_avg": "मध्यम गुणवत्ता",
        "grade_poor": "खराब / खराब चारा",
        "status_good_sub": "उचित पोषण और सामान्य रंग लक्षण।",
        "status_avg_sub": "हल्का रंग परिवर्तन या मौसम का असर।",
        "status_poor_sub": "दिखाई देने वाला फफूंद या सड़न।",
        "confidence_label": "मॉडल विश्वास",
        "low_confidence_warning": "कम विश्वास (< 60%)। दूसरी फोटो से पुष्टि करें।",
        "mold_proxy_label": "फफूंद स्कोर",
        "prob_dist_title": "श्रेणी संभावना",
        "visual_indicators_title": "सतह संकेतक",
        "ind_leaf": "🌿 हरा चारा",
        "ind_grain": "🌽 दाना / मक्का",
        "ind_browning": "🟤 भूरापन / क्षय",
        "ind_mold": "🍄 फफूंद सतह",
        
        # Grad-CAM
        "gradcam_title": "मॉडल ध्यान (Grad-CAM)",
        "gradcam_sub": "निर्णय को प्रभावित करने वाले मुख्य क्षेत्रों को दिखाता है।",
        "orig_image_label": "मूल फोटो",
        "overlay_image_label": "हीटमैप",
        
        # Practical Guidelines
        "guidelines_header": "उपयोग संबंधी दिशानिर्देश",
        "scientific_disclaimer": "नोट: यह एक दृश्य स्क्रीनिंग उपकरण है। सटीक प्रयोगशाला परीक्षण के लिए नमूना लैब भेजें।",
        
        # Field Tests
        "urea_test_title": "यूरिया टेस्ट",
        "urea_neg": "मिलावट नहीं (Clean)",
        "urea_pos": "यूरिया उपस्थित (Positive)",
        "sand_test_title": "रेत / मिट्टी की मात्रा (मिमी)",
        
        # History
        "history_title": "स्कैन इतिहास",
        "history_filter_all": "सभी",
        "history_filter_good": "उत्तम",
        "history_filter_avg": "मध्यम",
        "history_filter_poor": "खराब",
        "history_sort_newest": "नवीनतम",
        "history_sort_oldest": "पुरातन",
        "btn_compare": "दो स्कैन की तुलना करें",
        "btn_clear_all": "इतिहास हटाएं",
        "no_history_msg": "कोई पिछला स्कैन दर्ज नहीं है।",
        "scan_saved_toast": "स्कैन #{} सहेजा गया",
        
        # Compare
        "compare_title": "स्कैन तुलना",
        "compare_select_a": "पहला स्कैन",
        "compare_select_b": "नया स्कैन",
        "compare_trend_improved": "🟢 गुणवत्ता में सुधार हुआ है।",
        "compare_trend_deteriorated": "🔴 गुणवत्ता में गिरावट आई है।",
        "compare_trend_stable": "🟡 गुणवत्ता स्थिर है।",
        
        # Guide
        "field_title": "फील्ड मिलावट परीक्षण",
        "urea_title": "यूरिया रासायनिक परीक्षण",
        "urea_principle": "अखाद्य कृत्रिम यूरिया मिलावट की पहचान करता है।",
        "urea_steps": [
            "50 ग्राम साइलेज को 100 मिली पानी में मिलाएं।",
            "यूरिया परीक्षण पट्टी को 5 सेकंड डुबोएं।",
            "60 सेकंड में रंग परिवर्तन की तुलना करें।"
        ],
        "urea_interp": "गहरा नीला या बैंगनी रंग यूरिया की उपस्थिति दर्शाता है।",
        "sand_title": "रेत और तलछट परीक्षण",
        "sand_principle": "कटाई के समय चारे में आई मिट्टी का पता लगाता है।",
        "sand_steps": [
            "100 ग्राम साइलेज को 500 मिली पानी के सिलेंडर में डालें।",
            "अच्छी तरह हिलाएं और 10 मिनट बैठने दें।",
            "नीचे जमी रेत की मोटाई मिमी में मापें।"
        ],
        "sand_interp": "2 मिमी से कम सामान्य है। 4 मिमी से अधिक अस्वास्थ्यकर है।"
    },
    
    "తెలుగు (Telugu)": {
        "lang_code": "te",
        "app_title": "సైలేజ్ నాణ్యత స్కానర్",
        "app_subtitle": "పశుగ్రాస నాణ్యత పరీక్ష సాధనం",
        
        # Navigation
        "nav_scan": "📷 గ్రాసం స్కాన్",
        "nav_history": "📜 స్కాన్ చరిత్ర",
        "nav_field_tests": "🧪 ఫీల్డ్ టెస్ట్ గైడ్",
        
        # Input
        "input_mode_label": "ఇన్‌పుట్ మోడ్",
        "mode_camera": "📷 కెమెరా",
        "mode_upload": "📁 అప్‌లోడ్",
        "feed_type_label": "మేత రకం",
        "upload_prompt": "మేత ఫోటో అప్‌లోడ్ చేయండి",
        "camera_prompt": "మేత ఫోటో తీయండి",
        "preview_caption": "నమూనా ప్రివ్యూ",
        "btn_analyze": "🔍 నాణ్యతను పరీక్షించు",
        "field_checks_expander": "⚙️ అదనపు పరీక్షలు (యూరియా / ఇసుక)",
        
        # Validation Alerts
        "alert_low_quality_title": "ఫోటో నాణ్యత సమస్య",
        "alert_low_quality_blur": "ఫోటో అస్పష్టంగా ఉంది. దయచేసి స్థిరంగా పట్టుకుని మళ్లీ తీయండి.",
        "alert_low_quality_dark": "ఫోటో చాలా చీకటిగా ఉంది.",
        "alert_low_quality_overexp": "ఫోటోలో అధిక వెలుతురు ఉంది.",
        "alert_low_quality_small": "ఫోటో పరిమాణం చాలా చిన్నది.",
        "alert_tips": [
            "కెమెరాను 15–20 సెం.మీ దూరంలో ఉంచండి.",
            "మేతతో ఫ్రేమ్‌ను నింపండి.",
            "ప్రత్యక్ష కాంతిని నివారించండి."
        ],
        "alert_not_silage_title": "సైలేజ్ కాని ఫోటో",
        "alert_not_silage_msg": "అప్‌లోడ్ చేసిన చిత్రం సైలేజ్ గ్రాసానికి సరిపోలడం లేదు. దయచేసి స్పష్టమైన సైలేజ్ చిత్రాన్ని అప్‌లోడ్ చేయండి.",
        
        # Results
        "results_title": "నాణ్యత నివేదిక",
        "grade_good": "మంచి నాణ్యత",
        "grade_avg": "మధ్యస్థ నాణ్యత",
        "grade_poor": "నాసిరకం / పాడైనది",
        "status_good_sub": "సరైన నిల్వ మరియు మంచి రంగు లక్షణాలు.",
        "status_avg_sub": "కొద్దిగా రంగు మారిన లక్షణాలు ఉన్నాయి.",
        "status_poor_sub": "బూజు లేదా పాడైన లక్షణాలు కనిపిస్తున్నాయి.",
        "confidence_label": "మోడల్ విశ్వసనీయత",
        "low_confidence_warning": "తక్కువ విశ్వసనీయత (< 60%). మరొక ఫోటోతో ధృవీకరించండి.",
        "mold_proxy_label": "బూజు స్కోరు",
        "prob_dist_title": "తరగతి సంభావ్యత",
        "visual_indicators_title": "ఉపరితల సూచికలు",
        "ind_leaf": "🌿 పచ్చి గ్రాసం",
        "ind_grain": "🌽 ధాన్యం / మొక్కజొన్న",
        "ind_browning": "🟤 బ్రౌనింగ్ / క్షీణత",
        "ind_mold": "🍄 బూజు ఉపరితలం",
        
        # Grad-CAM
        "gradcam_title": "మోడల్ శ్రద్ధ (Grad-CAM)",
        "gradcam_sub": "అంచనాకు కారణమైన కీలక ప్రాంతాలను చూపుతుంది.",
        "orig_image_label": "అసలు ఫోటో",
        "overlay_image_label": "హీట్‌మ్యాప్",
        
        # Practical Guidelines
        "guidelines_header": "రైతు వినియోగ మార్గదర్శకాలు",
        "scientific_disclaimer": "గమనిక: ఇది ప్రాథమిక తనిఖీ సాధనం. కచ్చితమైన వివరాల కోసం ల్యాబ్ పరీక్ష చేయించండి.",
        
        # Field Tests
        "urea_test_title": "యూరియా పరీక్ష",
        "urea_neg": "కల్తీ లేదు (Clean)",
        "urea_pos": "యూరియా ఉంది (Positive)",
        "sand_test_title": "ఇసుక / మట్టి పరిమాణం (మి.మీ)",
        
        # History
        "history_title": "స్కాన్ చరిత్ర",
        "history_filter_all": "అన్నీ",
        "history_filter_good": "మంచిది",
        "history_filter_avg": "మధ్యస్థం",
        "history_filter_poor": "నాసిరకం",
        "history_sort_newest": "కొత్తవి",
        "history_sort_oldest": "పాతవి",
        "btn_compare": "రెండు స్కాన్‌లను పోల్చండి",
        "btn_clear_all": "చరిత్రను తొలగించు",
        "no_history_msg": "గత స్కాన్ రికార్డులు ఏవీ లేవు.",
        "scan_saved_toast": "స్కాన్ #{} సేవ్ చేయబడింది",
        
        # Compare
        "compare_title": "స్కాన్ పోలిక",
        "compare_select_a": "పాత స్కాన్",
        "compare_select_b": "తాజా స్కాన్",
        "compare_trend_improved": "🟢 నాణ్యత మెరుగైంది.",
        "compare_trend_deteriorated": "🔴 నాణ్యత తగ్గింది.",
        "compare_trend_stable": "🟡 నాణ్యత స్థిరంగా ఉంది.",
        
        # Guide
        "field_title": "ఫీల్డ్ పరీక్షల మార్గదర్శకాలు",
        "urea_title": "యూరియా రసాయన పరీక్ష",
        "urea_principle": "కృత్రిమ యూరియా కల్తీని గుర్తించడానికి ఉపయోగిస్తారు.",
        "urea_steps": [
            "50 గ్రాముల సైలేజ్‌ను 100 మి.లీ నీటిలో కలపండి.",
            "యూరియా స్ట్రిప్‌ను 5 సెకన్ల పాటు ముంచండి.",
            "60 సెకన్లలో రంగు మార్పును గమనించండి."
        ],
        "urea_interp": "ముదురు నీలం లేదా ఊదా రంగు యూరియా ఉన్నట్లు సూచిస్తుంది.",
        "sand_title": "ఇసుక & అవక్షేప పరీక్ష",
        "sand_principle": "కోత సమయంలో చేరిన మట్టిని కొలుస్తుంది.",
        "sand_steps": [
            "100 గ్రాముల సైలేజ్‌ను 500 మి.లీ నీటిలో వేయండి.",
            "బాగా కదిలించి 10 నిమిషాలు ఉంచండి.",
            "అడుగున చేరిన ఇసుక మందాన్ని మి.మీలలో కొలవండి."
        ],
        "sand_interp": "2 మి.మీ కంటే తక్కువ సాధారణం. 4 మి.మీ దాటితే అధిక మట్టి కలిసినట్లు."
    }
}
