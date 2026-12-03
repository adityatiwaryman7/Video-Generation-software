"""
Two-Pass AI Director & Scene Writer
Implements:
  Rule 1: Never generate 10 minutes in one single prompt (Two-Pass architecture)
  Rule 4: Visual variety cycling across chapters (Hook -> Curious Kid -> Doodle Diagram -> Fact vs Myth -> Star Summary)
  Child-friendly pedagogical tone (warm, engaging, zero overwhelming adult jargon)
  Bilingual support (English and Hindi)
"""

import os
import sys
from typing import Dict, Any, List, Optional

# Ensure UTF-8 output on Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

class TwoPassDirector:
    """
    Pass 1: Master Director creates high-level chapter outlines with assigned visual archetypes.
    Pass 2: Scene Writer writes each 1-minute chapter (narration + board actions) independently.
    """

    VISUAL_ARCHETYPES = [
        {"type": "HOOK", "doodle": "question_hook", "name": "Curiosity Hook"},
        {"type": "CURIOUS_CHARACTER", "doodle": "kid_curious_stickman", "name": "Curious Kid Character"},
        {"type": "SCIENTIFIC_DIAGRAM", "doodle": "scientific", "name": "Scientific Vector Diagram"},
        {"type": "FACT_VS_MYTH", "doodle": "fact_vs_myth", "name": "Fact vs. Myth Comparison"},
        {"type": "STEP_SUMMARY", "doodle": "star_badge_summary", "name": "Step-by-Step Star Summary"}
    ]

    TOPIC_KNOWLEDGE_BASE = {
        "water cycle": {
            "title_en": "The Wonderful Journey of Water",
            "title_hi": "जल चक्र की अनोखी यात्रा",
            "subject": "Geography & Science",
            "class": "6-8",
            "scientific_doodle": "water_cycle",
            "hook_q_en": "Where does rain really come from, and where does it go?",
            "hook_q_hi": "बारिश की बूंदें कहाँ से आती हैं और कहाँ गायब हो जाती हैं?",
            "chapters": [
                {
                    "title_en": "The Great Water Mystery",
                    "title_hi": "पानी का अनोखा रहस्य",
                    "points_en": ["Water covers 71% of Earth", "Never disappears, constantly recycled", "Ancient water dinosaurs drank!"],
                    "points_hi": ["पृथ्वी पर 71% भाग पानी है", "पानी कभी खत्म नहीं होता, घूमता रहता है", "वही पानी जो डायनासोर पीते थे!"],
                    "myth_en": ("Clouds are made of cotton candy or solid sponge.", "Clouds are billions of tiny floating water droplets!"),
                    "myth_hi": ("बादल रुई या स्पंज की तरह होते हैं।", "बादल पानी की नन्हीं-नन्हीं तैरती बूंदों से बनते हैं!")
                },
                {
                    "title_en": "Evaporation: Water's Sky Elevator",
                    "title_hi": "वाष्पीकरण: पानी की आसमानी लिफ्ट",
                    "points_en": ["Sun heat warms ocean water", "Liquid turns into invisible vapor", "Hot vapor rises high into sky"],
                    "points_hi": ["सूरज की धूप पानी को गर्म करती है", "तरल पानी अदृश्य भाप बन जाता है", "हल्की भाप ऊपर आसमान में उठती है"],
                    "myth_en": ("Boiling water is required for evaporation.", "Puddles evaporate gently at normal sunny temperatures."),
                    "myth_hi": ("वाष्पीकरण के लिए पानी उबलना जरूरी है।", "धूप में रखी कटोरी या गड्ढे का पानी सामान्य तापमान पर भी उड़ जाता है।")
                },
                {
                    "title_en": "Condensation: Making Fluffy Clouds",
                    "title_hi": "संघनन: बादलों का निर्माण",
                    "points_en": ["High up in the sky, it's freezing cold", "Water vapor cools and groups together", "Forms giant floating clouds"],
                    "points_hi": ["ऊंचाई पर हवा बहुत ठंडी होती है", "भाप ठंडी होकर पास-पास आ जाती है", "लाखों नन्हीं बूंदें मिलकर बादल बनाती हैं"],
                    "myth_en": ("Clouds hold buckets of water.", "Droplets merge until they become too heavy for the wind to hold."),
                    "myth_hi": ("बादल में पानी की बाल्टी भरी होती है।", "बूंदें जुड़कर भारी हो जाती हैं और हवा उन्हें रोक नहीं पाती।")
                },
                {
                    "title_en": "Precipitation & Runoff: Rain Returns!",
                    "title_hi": "वर्षण और बहाव: बारिश का धरती पर लौटना",
                    "points_en": ["Heavy drops fall as Rain or Snow", "Flows through rivers and mountains", "Returns back to ocean"],
                    "points_hi": ["भारी बूंदें बारिश या बर्फ बनकर गिरती हैं", "पहाड़ों और नदियों से बहकर समुद्र में जाती हैं", "और चक्र दोबारा शुरू होता है"],
                    "myth_en": ("Raindrops are tear-shaped like cartoon drops.", "Fast-falling raindrops are actually shaped like tiny hamburger buns!"),
                    "myth_hi": ("बारिश की बूंदें आंसू जैसी नुकीली होती हैं।", "हवा के दबाव से बूंदें नन्हें बर्गर जैसी चपटी हो जाती हैं!")
                },
                {
                    "title_en": "The Never-Ending Cycle & Master Star",
                    "title_hi": "अटूट चक्र और मास्टर स्टार सारांश",
                    "points_en": ["Step 1: Evaporation (Sun heats)", "Step 2: Condensation (Clouds form)", "Step 3: Precipitation (Rain falls)", "Step 4: Collection (Rivers flow)"],
                    "points_hi": ["चरण 1: वाष्पीकरण (सूरज की गर्मी)", "चरण 2: संघनन (बादलों का बनना)", "चरण 3: वर्षण (बारिश का गिरना)", "चरण 4: संचयन (नदियों का बहाव)"],
                    "myth_en": ("Earth gets new water from space every day.", "Every drop of water on Earth has been cycling for 4.5 billion years!"),
                    "myth_hi": ("पृथ्वी पर अंतरिक्ष से रोज नया पानी आता है।", "पृथ्वी का सारा पानी 4.5 अरब सालों से घूम रहा है!")
                }
            ]
        },
        "digestive system": {
            "title_en": "The Incredible Journey of Food",
            "title_hi": "भोजन की जादुई पाचन यात्रा",
            "subject": "Biology & Health",
            "class": "7-9",
            "scientific_doodle": "full_digestive_tract",
            "hook_q_en": "What happens to the pizza you swallow inside your tummy?",
            "hook_q_hi": "जो खाना आप खाते हैं, पेट के अंदर उसका क्या होता है?",
            "chapters": [
                {
                    "title_en": "The Mouth & Teeth: Crushing Food",
                    "title_hi": "मुख और दांत: भोजन की शुरुआत",
                    "points_en": ["Teeth cut and chew into bolus", "Salivary amylase breaks starch", "Tongue pushes food down throat"],
                    "points_hi": ["दांत भोजन को छोटे-छोटे टुकड़ों में चबाते हैं", "लार में मौजूद एमाइलेज स्टार्च को तोड़ता है", "जीभ भोजन को आगे धकेलती है"],
                    "myth_en": ("Digestion only starts in the stomach.", "Digestion begins the moment saliva mixes with food in the mouth!"),
                    "myth_hi": ("पाचन केवल पेट में जाकर शुरू होता है।", "पाचन मुंह में लार मिलते ही तुरंत शुरू हो जाता है!")
                },
                {
                    "title_en": "The Oesophagus: The Food Rollercoaster",
                    "title_hi": "ग्रासनली: भोजन की सवारी",
                    "points_en": ["Muscular tube connects to stomach", "Peristalsis wave squeezes food", "Works even if you stand upside down!"],
                    "points_hi": ["मांसपेशियों की नली पेट तक जोड़ती है", "क्रमाकुंचन तरंगें भोजन को दबाकर भेजती हैं", "सिर के बल उल्टे खड़े होने पर भी खाना पेट में जाता है!"],
                    "myth_en": ("Gravity pulls food into your stomach.", "Muscular peristaltic waves squeeze food down effortlessly."),
                    "myth_hi": ("गुरुत्वाकर्षण भोजन को पेट में गिराता है।", "मांसपेशियां खुद सिकुड़कर खाने को आगे बढ़ाती हैं।")
                },
                {
                    "title_en": "The Stomach Acid Cauldron",
                    "title_hi": "आमाशय: तेज़ाबी और पाचक भट्टी",
                    "points_en": ["Hydrochloric acid (pH 1.5 - 2)", "Pepsin digests complex proteins", "Mucus protects the stomach wall"],
                    "points_hi": ["हाइड्रोक्लोरिक एसिड (pH 1.5 - 2)", "पेप्सिन एंजाइम प्रोटीन को पचाता है", "म्यूकस दीवार को सुरक्षित रखता है"],
                    "myth_en": ("Stomach acid can dissolve through your body.", "The thick protective mucus layer renews every few days."),
                    "myth_hi": ("पेट का एसिड पेट की दीवार को जला देता है।", "म्यूकस की मोटी परत पेट की पूरी रक्षा करती है।")
                },
                {
                    "title_en": "Small Intestine & Villi Absorption",
                    "title_hi": "छोटी आंत: पोषक तत्वों का अवशोषण",
                    "points_en": ["6 meters long folded tube", "Millions of tiny villi fingers", "Nutrients absorb directly into blood"],
                    "points_hi": ["6 मीटर लंबी घुमावदार नली", "लाखों नन्हे उंगली जैसे विलाई", "पोषक तत्व सीधे खून में चले जाते हैं"],
                    "myth_en": ("Small intestine is small in length.", "It is called small only because it is narrow; it is over 20 feet long!"),
                    "myth_hi": ("छोटी आंत लंबाई में छोटी होती है।", "यह सिर्फ पतली होती है, लेकिन 20 फीट लंबी होती है!")
                },
                {
                    "title_en": "Body Energy & Super Learner Star",
                    "title_hi": "शरीर की ऊर्जा और स्टार सारांश",
                    "points_en": ["Step 1: Ingestion in Mouth", "Step 2: Digestion in Stomach", "Step 3: Absorption in Villi", "Step 4: Energy for Brain & Muscles!"],
                    "points_hi": ["चरण 1: मुंह में अंतर्ग्रहण", "चरण 2: आमाशय में पाचन", "चरण 3: विलाई में अवशोषण", "चरण 4: खेलने और सोचने की पूरी ऊर्जा!"],
                    "myth_en": ("Food gives energy instantly while chewing.", "Nutrients must reach cells via blood after full digestion."),
                    "myth_hi": ("चबाते ही तुरंत ऊर्जा मिल जाती है।", "पाचन पूरा होने के बाद खून से कोशिकाओं तक पहुंचकर ऊर्जा मिलती है।")
                }
            ]
        },
        "history": {
            "title_en": "The Indus Valley Civilization: Secrets of Harappa",
            "title_hi": "सिंधु घाटी सभ्यता: हड़प्पा और मोहनजोदड़ो का रहस्य",
            "subject": "Social Science & History",
            "class": "6-9",
            "scientific_doodle": "castle",
            "hook_q_en": "How did ancient engineers build modern cities 4,500 years ago?",
            "hook_q_hi": "4,500 साल पहले प्राचीन इंजीनियरों ने आधुनिक शहर कैसे बनाए?",
            "chapters": [
                {
                    "title_en": "The 1921 Archaeological Discovery",
                    "title_hi": "1921 की ऐतिहासिक पुरातात्विक खोज",
                    "points_en": ["Railway workers found baked bricks", "Daya Ram Sahni excavated Harappa", "Over 4,500 years old Bronze Age era"],
                    "points_hi": ["रेलवे पटरी बिछाते समय मिली पक्की ईंटें", "दयाराम साहनी ने हड़प्पा की खुदाई की", "4,500 वर्ष पुरानी कांस्य युग की सभ्यता"],
                    "myth_en": ("Ancient humans lived only in primitive huts.", "Indus engineers built advanced two-story brick mansions!"),
                    "myth_hi": ("प्राचीन मनुष्य केवल कच्ची झोपड़ियों में रहते थे।", "सिंधु सभ्यता में पक्की ईंटों के दो मंजिला पक्के मकान बने थे!"),
                    "doodle_primary": "shovel",
                    "doodle_secondary": "question_hook"
                },
                {
                    "title_en": "The World's First Grid City Plan",
                    "title_hi": "विश्व का पहला ग्रिड योजनाबद्ध नगर",
                    "points_en": ["Streets cut at 90-degree right angles", "Standardized baked ratio 4:2:1 bricks", "Citadel upper town & lower housing"],
                    "points_hi": ["सड़कें समकोण 90 डिग्री पर एक-दूसरे को काटती थीं", "4:2:1 के निश्चित अनुपात वाली पक्की ईंटें", "ऊपरी दुर्ग और निचला आवासीय नगर"],
                    "myth_en": ("Grid street planning was invented in modern Europe.", "Harappans mastered perfect grid city planning 2,500 BCE!"),
                    "myth_hi": ("सड़कों की ग्रिड प्रणाली आधुनिक यूरोप की खोज है।", "हड़प्पावासियों ने 2,500 ईसा पूर्व ही सटीक ग्रिड शहर बना लिए थे!"),
                    "doodle_primary": "castle",
                    "doodle_secondary": "house"
                },
                {
                    "title_en": "The Engineering Wonder: Great Bath",
                    "title_hi": "अभियांत्रिकी का चमत्कार: विशाल स्नानागार",
                    "points_en": ["Mohenjo-Daro watertight public bath", "Lined with natural bitumen asphalt", "Flight of stairs on north and south"],
                    "points_hi": ["मोहनजोदड़ो का जल-रोधी विशाल स्नानागार", "प्राकृतिक कोलतार (डामर) से वाटरप्रूफिंग", "उत्तर और दक्षिण दोनों तरफ उतरने के लिए सीढ़ियां"],
                    "myth_en": ("Waterproofing is a 20th century chemical discovery.", "Indus builders used natural bitumen tar for 100% leak proofing!"),
                    "myth_hi": ("वाटरप्रूफिंग 20वीं सदी का आधुनिक रासायनिक आविष्कार है।", "सिंधु घाटी के लोगों ने प्राकृतिक डामर से जल-रोधी तकनीक खोजी थी!"),
                    "doodle_primary": "bath",
                    "doodle_secondary": "waves"
                },
                {
                    "title_en": "The Underground Drainage Marvel",
                    "title_hi": "भूमिगत जल निकासी: स्वच्छता की मिसाल",
                    "points_en": ["Covered drains along every street", "Inspection holes for regular cleaning", "Every house had a private bathroom"],
                    "points_hi": ["हर सड़क के किनारे ढकी हुई पक्की नालियां", "नियमित सफाई के लिए मेनहोल बनाए गए थे", "हर घर में पक्के फर्श का निजी स्नानघर"],
                    "myth_en": ("Ancient cities were filthy and unhygienic.", "Harappa had the cleanest municipal hygiene system on Earth!"),
                    "myth_hi": ("प्राचीन शहर गंदगी और कचरे से भरे होते थे।", "हड़प्पा दुनिया की सबसे स्वच्छ और वैज्ञानिक नगर प्रणाली थी!"),
                    "doodle_primary": "bridge",
                    "doodle_secondary": "droplets"
                },
                {
                    "title_en": "Steatite Seals & The Mystery Script",
                    "title_hi": "सेलखड़ी की मुहरें और अनसुलझी लिपि",
                    "points_en": ["Over 2,000 carved soapstone seals", "Humped bull and unicorn motifs", "Undeciphered boustrophedon script"],
                    "points_hi": ["2,000 से अधिक सेलखड़ी की नक्काशीदार मुहरें", "कूबड़ वाले बैल और एक-सींग वाले पशु का अंकन", "दाएं से बाएं लिखी जाने वाली रहस्यमयी लिपि"],
                    "myth_en": ("Seals were used as coins for shopping.", "Seals were official trade stamps to seal clay merchandise packs!"),
                    "myth_hi": ("मुहरों का उपयोग बाजार में सिक्के की तरह होता था।", "मुहरें व्यापारिक सामान के बंडलों पर पहचान छाप लगाने के लिए थीं!"),
                    "doodle_primary": "stamp",
                    "doodle_secondary": "scroll_text"
                },
                {
                    "title_en": "Daily Life, Terracotta Toys & Art",
                    "title_hi": "दैनिक जीवन, मिट्टी के खिलौने और कला",
                    "points_en": ["Terracotta rolling bullock carts", "Lost-wax cast Bronze Dancing Girl", "Bead jewellery and cotton garments"],
                    "points_hi": ["पहिएदार मिट्टी की खिलौना गाड़ियां", "मोम तकनीक से ढाली गई कांस्य नर्तकी प्रतिमा", "मनके के आभूषण और सूती वस्त्रों का निर्माण"],
                    "myth_en": ("Bronze metallurgy was crude and primitive.", "Their lost-wax casting technique is still used in fine jewelry today!"),
                    "myth_hi": ("कांस्य ढलाई कला बहुत खुरदरी और साधारण थी।", "उनकी 'लॉस्ट-वैक्स' तकनीक आज भी आधुनिक आभूषण उद्योग में उपयोग होती है!"),
                    "doodle_primary": "gem",
                    "doodle_secondary": "palette"
                },
                {
                    "title_en": "Granaries & The Tidal Port of Lothal",
                    "title_hi": "विशाल अन्नागार और लोथल का गोदीबाड़ा",
                    "points_en": ["Massive air-duct grain storage", "World's earliest known tidal dockyard", "Connected Sabarmati river to Arabian Sea"],
                    "points_hi": ["हवादार चबूतरों पर बने विशाल अनाज के भंडार", "विश्व का सबसे पहला ज्ञात ज्वारीय गोदीबाड़ा (डॉकयार्ड)", "साबरमती नदी से अरब सागर तक जहाजों का आवागमन"],
                    "myth_en": ("Ancient Indians never engaged in ocean sailing.", "Harappan ocean galleys sailed thousands of miles across open seas!"),
                    "myth_hi": ("प्राचीन भारतीय कभी समुद्री व्यापार नहीं करते थे।", "लोथल के विशाल बंदरगाह से खुले समुद्र में बड़े जहाज चलते थे!"),
                    "doodle_primary": "sailboat",
                    "doodle_secondary": "warehouse"
                },
                {
                    "title_en": "Global Trade Routes to Mesopotamia",
                    "title_hi": "मेसोपोटामिया तक अंतर्राष्ट्रीय व्यापार",
                    "points_en": ["Called 'Meluhha' in Sumerian tablets", "Exported carnelian, lapis lazuli & timber", "Cubic chert standardized stone weights"],
                    "points_hi": ["सुमेरियन अभिलेखों में इसे 'मेलुहा' कहा गया", "गोमेद, लाजवर्त, तांबा और इमारती लकड़ी का निर्यात", "चर्ट पत्थर के सटीक घनाकार मानक बाट-माप"],
                    "myth_en": ("Trade was based on random guesswork.", "Indus weights followed strict mathematical binary and decimal systems!"),
                    "myth_hi": ("व्यापार मनमाने अंदाज और बिना माप-तौल के होता था।", "हड़प्पा के बाट 1, 2, 4, 8, 16 के सटीक बाइनरी और दशमलव प्रणाली पर थे!"),
                    "doodle_primary": "globe",
                    "doodle_secondary": "compass"
                },
                {
                    "title_en": "The Mystery of the Sudden Decline",
                    "title_hi": "सभ्यता के पतन का ऐतिहासिक रहस्य",
                    "points_en": ["Drying of the ancient Saraswati river", "Shifting monsoon and prolonged drought", "Peaceful migration toward Gangetic plains"],
                    "points_hi": ["प्राचीन सरस्वती नदी का सूखना और मार्ग बदलना", "मानसून चक्र में बदलाव और लंबा सूखा", "गंगा-यमुना के मैदानों की ओर शांतिपूर्ण पलायन"],
                    "myth_en": ("The civilization was wiped out in a massive war.", "No army barracks, weapons of war, or mass battle traces exist!"),
                    "myth_hi": ("सभ्यता का अंत किसी बड़े विदेशी युद्ध में हुआ था।", "हड़प्पा में कोई सेना, बैरक या युद्ध के विनाशकारी अवशेष नहीं मिले!"),
                    "doodle_primary": "flame",
                    "doodle_secondary": "swords"
                },
                {
                    "title_en": "The Living Legacy & Super Historian Star",
                    "title_hi": "अमर विरासत और सुपर इतिहासकार स्टार",
                    "points_en": ["Urban planning and sanitation roots", "Namaste gesture & yogic postures", "Craftsman traditions continue today"],
                    "points_hi": ["नगर नियोजन और स्वच्छता की वैज्ञानिक नींव", "नमस्ते की मुद्रा और योग आसनों की प्राचीन जड़ें", "धातु और मिट्टी कला की परंपरा आज भी जीवित"],
                    "myth_en": ("The Harappan culture vanished completely.", "Its cultural DNA, pottery, and crafts live on in Indian civilization!"),
                    "myth_hi": ("हड़प्पा संस्कृति पूरी तरह मिटकर नष्ट हो गई।", "इसके रीति-रिवाज, योग और हस्तशिल्प आज भी हमारी संस्कृति में जीवित हैं!"),
                    "doodle_primary": "star_badge_summary",
                    "doodle_secondary": "crown"
                }
            ]
        }
    }

    # Aliases
    TOPIC_KNOWLEDGE_BASE["indus"] = TOPIC_KNOWLEDGE_BASE["history"]
    TOPIC_KNOWLEDGE_BASE["harappa"] = TOPIC_KNOWLEDGE_BASE["history"]

    @classmethod
    def run_pass_1_director(
        cls,
        topic: str,
        duration_minutes: int,
        lang: str = "en",
        grade: str = "Kids / Middle School",
        llm_provider: Optional[str] = None,
        api_key: Optional[str] = None,
        llm_model: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Pass 1: Master Director outlines N chapters with assigned visual archetypes.
        Supports live LLM API generation (Gemini / OpenAI / OpenAI-compatible) for ANY topic,
        with built-in Knowledge Base and universal template fallback when offline.
        """
        from smart_board.planner.llm_client import LLMClient

        topic_lower = topic.lower().strip()
        matched_data = None
        source_mode = "template"

        llm = LLMClient(provider=llm_provider, api_key=api_key, model=llm_model, base_url=base_url)
        explicit_llm = bool(api_key or (llm_provider and llm_provider.lower() not in ("auto", "none", "offline")))

        # Check built-in Knowledge Base first unless user explicitly forced LLM generation
        if not explicit_llm:
            for k, v in cls.TOPIC_KNOWLEDGE_BASE.items():
                if k in topic_lower or topic_lower in k:
                    matched_data = v
                    source_mode = "built-in-kb"
                    break

        # Use configured LLM API for any topic not in KB (or when explicitly requested)
        if not matched_data and llm.is_configured():
            try:
                print(f"🤖 [PASS 1 - LLM API] Generating bespoke {duration_minutes}-chapter curriculum via {llm.provider.upper()} ({llm.model})...")
                matched_data = llm.generate_curriculum_plan(topic=topic, duration_minutes=duration_minutes, lang=lang)
                source_mode = f"llm:{llm.provider}/{llm.model}"
                print(f"   ✅ LLM curriculum generated: '{matched_data.get('title_en', topic)}' ({len(matched_data.get('chapters', []))} chapters)")
            except Exception as e:
                print(f"   ⚠️ [LLM Warning] API call failed ({e}). Falling back to local curriculum engine...")

        # Fallback to built-in KB if explicit LLM failed on a known topic
        if not matched_data:
            for k, v in cls.TOPIC_KNOWLEDGE_BASE.items():
                if k in topic_lower or topic_lower in k:
                    matched_data = v
                    source_mode = "built-in-kb"
                    break

        # Final fallback to universal offline template generator
        if not matched_data:
            matched_data = cls._generate_universal_topic_plan(topic, lang)
            source_mode = "offline-template"

        is_hindi = (lang.lower() in ["hi", "hindi"])
        title = matched_data["title_hi"] if is_hindi else matched_data["title_en"]
        subject = matched_data.get("subject", "General Science")
        class_lvl = matched_data.get("class", grade)
        scientific_doodle = matched_data.get("scientific_doodle", "water_cycle")

        num_chapters = max(1, duration_minutes)
        raw_chapters = matched_data.get("chapters", [])
        
        # Build chapters outline
        chapters_outline = []
        for i in range(num_chapters):
            arch = cls.VISUAL_ARCHETYPES[i % len(cls.VISUAL_ARCHETYPES)]
            
            # Select or cycle chapter content
            ch_data = raw_chapters[i % len(raw_chapters)] if raw_chapters else {}
            ch_title = ch_data.get("title_hi" if is_hindi else "title_en", f"Chapter {i+1}")
            points = ch_data.get("points_hi" if is_hindi else "points_en", ["Key concept 1", "Key concept 2", "Key concept 3"])
            myth_pair = ch_data.get("myth_hi" if is_hindi else "myth_en", ("Common myth", "Factual truth"))
            
            # Custom doodle assignment
            doodle_to_use = ch_data.get("doodle_primary") or arch["doodle"]
            if doodle_to_use == "scientific":
                doodle_to_use = scientific_doodle
            doodle_sec = ch_data.get("doodle_secondary")

            ch_prefix = f"अध्याय {i+1}: " if is_hindi else f"Chapter {i+1}: "
            chapters_outline.append({
                "chapter_index": i + 1,
                "title": f"{ch_prefix}{ch_title}",
                "visual_archetype": arch["type"],
                "archetype_name": arch["name"],
                "doodle": doodle_to_use,
                "doodle_secondary": doodle_sec,
                "key_points": points,
                "myth_pair": myth_pair
            })

        director_plan = {
            "topic": topic,
            "title": title,
            "subject": subject,
            "class": class_lvl,
            "language": lang,
            "target_duration_minutes": duration_minutes,
            "total_chapters": num_chapters,
            "chapters": chapters_outline
        }

        print(f"\n🎬 [PASS 1 - THE DIRECTOR] Master Plan Created:")
        print(f"   Topic: {title} ({subject} - Class {class_lvl})")
        print(f"   Duration: {duration_minutes} Minutes | Chapters: {num_chapters} | Language: {lang.upper()}")
        for ch in chapters_outline:
            print(f"   • {ch['title']} [{ch['archetype_name']} -> {ch['doodle']}]")

        return director_plan

    @classmethod
    def run_pass_2_scene_writer(cls, director_plan: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Pass 2: The Scene Writer generates rich, detailed, deep pedagogical narration (~140-170 words)
        and safe-bounded board actions for each chapter independently.
        """
        is_hindi = (director_plan.get("language", "en").lower() in ["hi", "hindi"])
        chapters = director_plan.get("chapters", [])
        master_scenes = []

        print(f"\n✍️ [PASS 2 - THE SCENE WRITER] Writing individual chapter scenes with deep conceptual clarity...")

        for ch in chapters:
            c_idx = ch["chapter_index"]
            arch = ch["visual_archetype"]
            c_title = ch["title"]
            points = ch["key_points"]
            doodle_name = ch["doodle"]

            topic_title = director_plan.get("title", "")
            if is_hindi:
                narration, actions = cls._write_hindi_scene(c_idx, arch, c_title, points, doodle_name, ch, topic_name=topic_title)
            else:
                narration, actions = cls._write_english_scene(c_idx, arch, c_title, points, doodle_name, ch, topic_name=topic_title)

            scene_spec = {
                "chapter_index": c_idx,
                "chapter_id": f"scene_ch_{c_idx:02d}",
                "topic": director_plan["title"],
                "subject": director_plan["subject"],
                "class": director_plan["class"],
                "language": director_plan["language"],
                "chapter_title": c_title,
                "teaching_steps": [
                    {
                        "step_id": f"ch_{c_idx:02d}_action",
                        "narration": narration,
                        "board_actions": actions
                    }
                ]
            }
            master_scenes.append(scene_spec)
            print(f"   ✅ Chapter {c_idx:02d} written: {len(narration.split())} words, {len(actions)} board actions.")

        return master_scenes

    @classmethod
    def _write_english_scene(cls, idx: int, arch: str, title: str, points: List[str], doodle: str, ch_data: Dict[str, Any], topic_name: str = ""):
        actions = []

        # 1. Action: Title (Clean Canvas at top left)
        actions.append({
            "type": "WRITE_TEXT",
            "text": title,
            "font_size": 26,
            "color": "#1A365D"
        })

        is_water = "water" in topic_name.lower()
        is_digest = "digest" in topic_name.lower() or "food" in topic_name.lower()
        is_history = any(k in topic_name.lower() for k in ["history", "indus", "harappa", "ancient", "civilization"])
        doodle_sec = ch_data.get("doodle_secondary")

        if arch == "HOOK":
            if is_history:
                narration = (
                    f"Welcome young historians and explorers to our masterclass on ancient civilizations! "
                    f"Today we embark on an awe-inspiring archaeological journey to investigate: {title}. "
                    f"Imagine traveling back over four thousand five hundred years ago to a magnificent urban world that was completely lost to the sands of time. "
                    f"Long before the Roman Colosseum was built or the Great Pyramids were completed, thriving cities with planned streets and peaceful citizens flourished along the fertile Indus river. "
                    f"Take note of these essential historical milestones on our smart board: first, {points[0]}. "
                    f"Second, {points[1]}. "
                    f"And remarkably, {points[2]}. "
                    f"Keep your eyes glued to our board and visual doodles as we reconstruct this ancient golden age together!"
                )
            elif is_water:
                narration = (
                    f"Hello curious students! Welcome to our discovery class. "
                    f"Today we dive deep into a truly fascinating mystery: {title}. "
                    f"Have you ever looked at the sky and wondered where the water goes when a puddle dries up in the hot sun? "
                    f"Water is not being created or destroyed; instead, our entire planet is a closed recycling laboratory. "
                    f"Notice these fundamental facts on our smart board: first, {points[0]}. Second, {points[1]}. "
                    f"And remarkably, {points[2]}. Keep your eyes glued to our board as we explore every scientific mechanism together!"
                )
            elif is_digest:
                narration = (
                    f"Hello curious students! Welcome to our discovery class. "
                    f"Today we dive deep into a truly fascinating mystery: {title}. "
                    f"Have you ever wondered what actually happens to the delicious food you swallow inside your body? "
                    f"The incredible journey begins the very second food enters your mouth with chewing and saliva. "
                    f"Notice these fundamental facts on our smart board: first, {points[0]}. Second, {points[1]}. "
                    f"And remarkably, {points[2]}. Keep your eyes glued to our board as we explore every scientific mechanism together!"
                )
            else:
                narration = (
                    f"Hello curious students! Welcome to our discovery class. "
                    f"Today we dive deep into a truly fascinating mystery: {title}. "
                    f"Have you ever wondered how nature and science work behind this phenomenon in our everyday world? "
                    f"Everything around us follows remarkable, orderly physical laws waiting to be discovered. "
                    f"Notice these fundamental facts on our smart board: first, {points[0]}. Second, {points[1]}. "
                    f"And remarkably, {points[2]}. Keep your eyes glued to our board as we explore every scientific mechanism together!"
                )
            actions.append({"type": "WRITE_TEXT", "text": f"• {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"• {points[1]}", "font_size": 22})
            if doodle_sec:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "top_right", "height": 2.5})
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle_sec, "position": "bottom_right", "height": 2.5})
            else:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "HIGHLIGHT"})

        elif arch == "CURIOUS_CHARACTER":
            if is_history:
                narration = (
                    f"Meet our curious student archaeologist! Just like all of us, our explorer is fascinated by how ancient humans built such sophisticated cities. "
                    f"How could people living forty-five centuries ago construct two-story brick mansions, perfect right-angled streets, and standardized building blocks without modern computers or machinery? "
                    f"The secret lay in their rigorous craftsmanship, geometric discipline, and collective municipal planning across vast urban districts. "
                    f"Observe the foundational urban engineering principles documented on our smart board: first, {points[0]}. "
                    f"Next comes the extraordinary structural feature: {points[1]}. "
                    f"And finally, {points[2]}. "
                    f"Notice how each visual illustration on the right side of our board captures these ancient marvels. "
                    f"Studying history becomes truly thrilling when you realize the scientific brilliance of our ancient ancestors!"
                )
            elif is_water:
                narration = (
                    f"Meet our curious friend! Just like you and me, our character is scratching their head wondering how nature works its magic. "
                    f"When thermal energy from the sun hits liquid water, molecules absorb heat and begin moving faster and faster until they break free. "
                    f"This invisible vapor is lighter than dense air, so it naturally ascends into the atmosphere. "
                    f"Look at the essential working steps on the board: {points[0]}. This is followed by the next stage: {points[1]}. "
                    f"And finally, {points[2]}. Science becomes exciting and memorable when you understand the physical cause behind every effect!"
                )
            elif is_digest:
                narration = (
                    f"Meet our curious friend! Just like you and me, our character is scratching their head wondering how food travels down into the stomach. "
                    f"Does gravity pull food down? Not at all! "
                    f"Special muscular waves called peristalsis gently squeeze and push the food bolus down the oesophagus even if you are lying down. "
                    f"Look at the essential working steps on the board: {points[0]}. This is followed by the next stage: {points[1]}. "
                    f"And finally, {points[2]}. Science becomes exciting and memorable when you understand the physical cause behind every effect!"
                )
            else:
                narration = (
                    f"Meet our curious friend! Just like you and me, our character is scratching their head wondering how this system functions. "
                    f"When we investigate the scientific principles, each piece connects smoothly like a well-designed puzzle. "
                    f"Look at the essential working steps on the board: {points[0]}. This is followed by the next stage: {points[1]}. "
                    f"And finally, {points[2]}. Science becomes exciting and memorable when you understand the physical cause behind every effect!"
                )
            actions.append({"type": "WRITE_TEXT", "text": f"Key Step 1: {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"Key Step 2: {points[1]}", "font_size": 22})
            if doodle_sec:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "top_right", "height": 2.5})
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle_sec, "position": "bottom_right", "height": 2.5})
            else:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "BOX_FINAL_ANSWER"})

        elif arch == "SCIENTIFIC_DIAGRAM":
            if is_history:
                narration = (
                    f"Now let us examine the detailed architectural and structural evidence illustrated directly on our smart board. "
                    f"Notice the meticulous planning and innovative sanitation and construction techniques that made Harappan cities world-famous. "
                    f"From hydraulic engineering to massive granaries and tidal docks, their public infrastructure surpassed even classical Greece and Rome centuries later. "
                    f"Every brick was baked in kilns to exact standard ratios, ensuring buildings stood strong for thousands of years. "
                    f"Let us analyze each historical discovery on the board: first, {points[0]}. "
                    f"Furthermore, archaeological excavations reveal: {points[1]}. "
                    f"And this connects directly with: {points[2]}. "
                    f"These remarkable achievements demonstrate why the Indus Valley civilization was one of the greatest engineering superpowers of the ancient world!"
                )
            elif is_water:
                narration = (
                    f"Now let us examine the detailed scientific diagram drawn directly on our virtual teaching board. "
                    f"Notice the precise arrows showing movement and energy flow. "
                    f"As warm water vapor ascends into the high atmosphere where temperatures drop below freezing, it condenses into billions of microscopic droplets around dust particles. "
                    f"Let us trace each step on the board: first, {points[0]}. Then, the continuous process carries on: {points[1]}. "
                    f"And this leads directly to: {points[2]}. These exact labeled components explain how nature sustains life on Earth!"
                )
            elif is_digest:
                narration = (
                    f"Now let us examine the detailed scientific diagram drawn directly on our virtual teaching board. "
                    f"Notice each organ working in perfect harmony: the stomach churns food in a powerful acidic bath with digestive enzymes to break down complex proteins. "
                    f"Let us trace each step on the board: first, {points[0]}. Then, the continuous process carries on: {points[1]}. "
                    f"And this leads directly to: {points[2]}. These exact labeled components explain how our body extracts life-giving fuel and energy from food!"
                )
            else:
                narration = (
                    f"Now let us examine the detailed scientific diagram drawn directly on our virtual teaching board. "
                    f"Notice the precise layout and directional arrows showing scientific interactions and mechanisms. "
                    f"Let us trace each step on the board: first, {points[0]}. Then, the continuous process carries on: {points[1]}. "
                    f"And this leads directly to: {points[2]}. These exact labeled components explain how nature and science work together!"
                )
            actions.append({"type": "WRITE_TEXT", "text": f"1. {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"2. {points[1]}", "font_size": 22})
            if doodle_sec:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "top_right", "height": 2.5})
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle_sec, "position": "bottom_right", "height": 2.5})
            else:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "HIGHLIGHT"})

        elif arch == "FACT_VS_MYTH":
            myth_txt, fact_txt = ch_data.get("myth_pair", ("Common myth", "Scientific fact"))
            if is_history:
                narration = (
                    f"It is time for our thrilling Historical Fact versus Myth investigation! "
                    f"Many popular textbooks and storytellers mistakenly assume that {myth_txt} "
                    f"However, modern archaeological carbon dating and rigorous excavations have proven that idea completely wrong! "
                    f"Here is the verified historical truth: {fact_txt} "
                    f"True historians examine empirical artifacts, stratigraphy, and pottery rather than outdated legends and rumors. "
                    f"Harappan culture was based on civil cooperation, peaceful civic order, and scientific sanitation rather than military conquest. "
                    f"Always lock these two golden insights into your memory: first, {points[0]}, and second, {points[1]}. "
                    f"Never be misled by common historical misconceptions again!"
                )
            else:
                narration = (
                    f"Time for our exciting Fact versus Myth challenge! "
                    f"Many people mistakenly believe that {myth_txt} But that is completely unscientific! "
                    f"Here is the proven scientific fact: {fact_txt} "
                    f"As true young scientists, we must always look at experimental evidence rather than assumptions. "
                    f"Always remember these two cornerstones: {points[0]}, and {points[1]}. Never get tricked by outdated myths again!"
                )
            actions.append({"type": "WRITE_TEXT", "text": "MYTH: " + myth_txt[:35] + "...", "font_size": 20, "color": "#E53E3E"})
            actions.append({"type": "WRITE_TEXT", "text": "FACT: " + fact_txt[:35] + "...", "font_size": 20, "color": "#38A169"})
            if doodle_sec:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "top_right", "height": 2.5})
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle_sec, "position": "bottom_right", "height": 2.5})
            else:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.5})
            actions.append({"type": "BOX_FINAL_ANSWER"})

        else: # STEP_SUMMARY
            if is_history:
                narration = (
                    f"Outstanding work, young historians! Let us celebrate our grand historical expedition with our golden star of achievement. "
                    f"You have journeyed from the earliest 1921 railway discoveries through urban grid planning, hydraulic baths, global maritime trade, and cultural evolution. "
                    f"By looking at the artifacts and historical symbols on our smart board, we can reconstruct the everyday lives of these brilliant ancient citizens. "
                    f"Here are the timeless lessons of the Indus Valley civilization to treasure forever: "
                    f"First, {points[0]}. "
                    f"Second, {points[1]}. "
                    f"And third, {points[2]}. "
                    f"You have mastered this entire historical chapter with flying colors. Give yourselves a huge round of applause for becoming certified history experts!"
                )
            else:
                narration = (
                    f"Outstanding work young scientists! Let us celebrate our learning with our master summary trophy on the board. "
                    f"You have explored the complete process from foundational concepts to advanced scientific mechanisms. "
                    f"Here are the core golden rules to remember forever: "
                    f"First, {points[0]}. Second, {points[1]}. "
                    f"And third, {points[2]}. You have mastered this entire chapter with flying colors. Give yourselves a big round of applause!"
                )
            for p in points[:3]:
                actions.append({"type": "WRITE_TEXT", "text": f"★ {p}", "font_size": 21, "color": "#D69E2E"})
            if doodle_sec:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "top_right", "height": 2.5})
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle_sec, "position": "bottom_right", "height": 2.5})
            else:
                actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "HIGHLIGHT"})

        return narration, actions

    @classmethod
    def _write_hindi_scene(cls, idx: int, arch: str, title: str, points: List[str], doodle: str, ch_data: Dict[str, Any], topic_name: str = ""):
        actions = []

        # 1. Action: Title in 100% Pure Hindi
        actions.append({
            "type": "WRITE_TEXT",
            "text": title,
            "font_size": 26,
            "color": "#1A365D"
        })

        is_water = "जल" in topic_name or "पानी" in topic_name or "water" in topic_name.lower()
        is_digest = "पाचन" in topic_name or "भोजन" in topic_name or "digest" in topic_name.lower()

        if arch == "HOOK":
            if is_water:
                narration = (
                    f"नमस्ते प्यारे बच्चों! आज की हमारी इस विशेष विज्ञान कक्षा में आप सभी का बहुत-बहुत स्वागत है। "
                    f"आज हम जिस अद्भुत और गहरे विषय को समझने जा रहे हैं, वह है: {title}। "
                    f"क्या आपने कभी आसमान की तरफ देखकर यह सोचा है कि जब सूरज तेज चमकता है, तो ज़मीन और गड्ढों का पानी अचानक कहाँ गायब हो जाता है? "
                    f"और फिर वही पानी बादलों से ठंडी-ठंडी बारिश बनकर दोबारा कैसे बरसने लगता है? "
                    f"यह कोई जादू या चमत्कार नहीं, बल्कि प्रकृति का एक निरंतर चलने वाला वैज्ञानिक चक्र है। "
                    f"बोर्ड पर लिखे इन मूल तथ्यों को ध्यान से देखिए: पहला तथ्य है कि {points[0]}। "
                    f"दूसरा महत्वपूर्ण तथ्य, {points[1]}। और सबसे खास बात यह है कि {points[2]}। "
                    f"आइए अपनी जिज्ञासा के साथ इस पूरे वैज्ञानिक रहस्य को गहराई से सीखते हैं!"
                )
            elif is_digest:
                narration = (
                    f"नमस्ते प्यारे बच्चों! आज की हमारी इस विशेष विज्ञान कक्षा में आप सभी का बहुत-बहुत स्वागत है। "
                    f"आज हम जिस अद्भुत और गहरे विषय को समझने जा रहे हैं, वह है: {title}। "
                    f"क्या आपने कभी सोचा है कि जब आप स्वादिष्ट खाना खाते हैं या सेब चबाते हैं, तो शरीर के अंदर उसका क्या होता है? "
                    f"पाचन की यह अद्भुत प्रक्रिया मुख में दांतों और लार के मिश्रण से ही तुरंत शुरू हो जाती है। "
                    f"बोर्ड पर लिखे इन मूल तथ्यों को ध्यान से देखिए: पहला तथ्य है कि {points[0]}। "
                    f"दूसरा महत्वपूर्ण तथ्य, {points[1]}। और सबसे खास बात यह है कि {points[2]}। "
                    f"आइए अपनी पूरी जिज्ञासा के साथ इस पूरे वैज्ञानिक रहस्य को गहराई से सीखते हैं!"
                )
            else:
                narration = (
                    f"नमस्ते प्यारे बच्चों! आज की हमारी इस विशेष विज्ञान कक्षा में आप सभी का बहुत-बहुत स्वागत है। "
                    f"आज हम जिस अद्भुत और गहरे विषय को समझने जा रहे हैं, वह है: {title}। "
                    f"क्या आपने कभी सोचा है कि हमारे दैनिक जीवन में यह वैज्ञानिक प्रक्रिया कैसे कार्य करती है? "
                    f"यह कोई जादू या चमत्कार नहीं, बल्कि प्रकृति और विज्ञान का एक सुव्यवस्थित नियम है। "
                    f"बोर्ड पर लिखे इन मूल तथ्यों को ध्यान से देखिए: पहला तथ्य है कि {points[0]}। "
                    f"दूसरा महत्वपूर्ण तथ्य, {points[1]}। और सबसे खास बात यह है कि {points[2]}। "
                    f"आइए अपनी पूरी जिज्ञासा के साथ इस पूरे वैज्ञानिक रहस्य को गहराई से सीखते हैं!"
                )
            actions.append({"type": "WRITE_TEXT", "text": f"• {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"• {points[1]}", "font_size": 22})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "HIGHLIGHT"})

        elif arch == "CURIOUS_CHARACTER":
            if is_water:
                narration = (
                    f"अब मिलिए हमारे नन्हे जिज्ञासु मित्र से! आपकी ही तरह इसके मन में भी ढेरों प्रश्न उठ रहे हैं कि आखिर सूरज की अदृश्य गर्मी इतना बड़ा काम कैसे कर देती है। "
                    f"बच्चों, जब सूरज की किरणें समुद्र या जमीन पर गिरती हैं, तो पानी के अणु गर्म होकर तेजी से कंपन करने लगते हैं। "
                    f"जैसे गर्म चाय से भाप निकलती है, वैसे ही पानी अदृश्य भाप बनकर ऊपर आकाश में उठने लगता है क्योंकि गर्म हवा हल्की होती है। "
                    f"बोर्ड पर दिए गए इन मुख्य चरणों को अपनी कॉपी में नोट कीजिए: पहला मुख्य चरण है कि {points[0]}। "
                    f"दूसरा चरण, {points[1]}। और इसके बाद {points[2]}। "
                    f"देखा आपने, जब हम किसी भी प्रक्रिया को कारण सहित समझते हैं, तो विज्ञान कितना सरल और आनंददायक बन जाता है!"
                )
            elif is_digest:
                narration = (
                    f"अब मिलिए हमारे नन्हे जिज्ञासु मित्र से! इसके मन में यह गहरा सवाल है कि खाना गले से नीचे पेट तक कैसे पहुँचता है। "
                    f"क्या गुरुत्वाकर्षण खाने को नीचे गिराता है? बिल्कुल नहीं! "
                    f"ग्रासनली की मांसपेशियां एक विशेष लयबद्ध तरंग बनाती हैं जिसे क्रमाकुंचन कहते हैं। यह तरंग भोजन को दबाते हुए सीधे आमाशय तक पहुंचाती है। "
                    f"बोर्ड पर दिए गए इन मुख्य चरणों को अपनी कॉपी में नोट कीजिए: पहला मुख्य चरण है कि {points[0]}। "
                    f"दूसरा चरण, {points[1]}। और इसके बाद {points[2]}। "
                    f"देखा आपने, जब हम वैज्ञानिक कारणों को समझते हैं, तो हर एक क्रिया जादुई लगने लगती है!"
                )
            else:
                narration = (
                    f"अब मिलिए हमारे नन्हे जिज्ञासु मित्र से! आपकी ही तरह इसके मन में भी ढेरों प्रश्न उठ रहे हैं कि आखिर {title} का वास्तविक वैज्ञानिक कारण क्या है। "
                    f"बच्चों, जब हम किसी भी प्रक्रिया की गहराई में जाते हैं, तो सब कुछ बेहद रोचक और तार्किक लगने लगता है। "
                    f"बोर्ड पर दिए गए इन मुख्य चरणों को अपनी कॉपी में नोट कीजिए: पहला मुख्य चरण है कि {points[0]}। "
                    f"दूसरा चरण, {points[1]}। और इसके बाद {points[2]}। "
                    f"देखा आपने, जब हम किसी भी प्रक्रिया को कारण सहित समझते हैं, तो विज्ञान कितना सरल और आनंददायक बन जाता है!"
                )
            actions.append({"type": "WRITE_TEXT", "text": f"मुख्य बिंदु 1: {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"मुख्य बिंदु 2: {points[1]}", "font_size": 22})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "BOX_FINAL_ANSWER"})

        elif arch == "SCIENTIFIC_DIAGRAM":
            if is_water:
                narration = (
                    f"अब बोर्ड के दाईं ओर बने इस सुंदर वैज्ञानिक आरेख पर अपनी नज़र डालिए। "
                    f"इसमें प्रकृति के इस संपूर्ण चक्र को रेखाचित्रों और तीरों द्वारा दर्शाया गया है। "
                    f"नीचे जो आप जलाशय देख रहे हैं, वहाँ से ऊपर उठते हुए तीर वाष्पीकरण को दर्शाते हैं। "
                    f"इसके बाद जब भाप ठंडे आसमान में पहुँचती है, तो वह धूल के नन्हे कणों के चारों ओर संघनित होकर बादलों का रूप ले लेती है। "
                    f"बोर्ड पर लिखे इन वैज्ञानिक चरणों को देखिए: पहला चरण है कि {points[0]}। "
                    f"दूसरा चरण, {points[1]}। और तीसरा चरण है कि {points[2]}। "
                    f"जब ये नन्हीं बूंदें आपस में जुड़कर भारी हो जाती हैं, तो हवा उन्हें संभाल नहीं पाती और वे बारिश बनकर पुनः धरती पर लौट आती हैं!"
                )
            elif is_digest:
                narration = (
                    f"अब बोर्ड के दाईं ओर बने इस विस्तृत पाचन तंत्र के आरेख पर अपनी नज़र डालिए। "
                    f"इसमें भोजन के मुख से लेकर आमाशय और आंतों तक के पूरे मार्ग को रेखाचित्रों द्वारा दर्शाया गया है। "
                    f"आमाशय एक शक्तिशाली पाचक भट्टी है जहाँ हाइड्रोक्लोरिक एसिड और पेप्सिन एंजाइम भोजन के प्रोटीनों को छोटे टुकड़ों में तोड़ते हैं। "
                    f"बोर्ड पर लिखे इन वैज्ञानिक चरणों को देखिए: पहला चरण है कि {points[0]}। "
                    f"दूसरा चरण, {points[1]}। और तीसरा चरण है कि {points[2]}। "
                    f"यह संपूर्ण आरेख समझाता है कि हमारा पाचन तंत्र एक बेहद कुशल रासायनिक कारखाने की तरह काम करता है!"
                )
            else:
                narration = (
                    f"अब बोर्ड के दाईं ओर बने इस सुंदर वैज्ञानिक आरेख पर अपनी नज़र डालिए। "
                    f"इसमें इस संपूर्ण वैज्ञानिक प्रक्रिया को रेखाचित्रों और तीरों द्वारा विस्तार से दर्शाया गया है। "
                    f"आइए बोर्ड पर लिखे इन वैज्ञानिक चरणों को क्रम से समझें: पहला चरण है कि {points[0]}। "
                    f"दूसरा चरण, {points[1]}। और तीसरा चरण है कि {points[2]}। "
                    f"यह संपूर्ण आरेख स्पष्ट करता है कि प्रकृति में हर एक अंग और तत्व अपने निश्चित वैज्ञानिक नियम के अनुसार काम करता है!"
                )
            actions.append({"type": "WRITE_TEXT", "text": f"चरण 1: {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"चरण 2: {points[1]}", "font_size": 22})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "HIGHLIGHT"})

        elif arch == "FACT_VS_MYTH":
            myth_txt, fact_txt = ch_data.get("myth_pair", ("अक्सर लोग गलत समझते हैं", "वैज्ञानिक सच्चाई"))
            narration = (
                f"अब समय है हमारे सबसे मजेदार सच बनाम भ्रम राउंड का! "
                f"अक्सर लोग बिना सोचे-समझे कई गलत धारणाएं बना लेते हैं। "
                f"उदाहरण के लिए, बहुत से लोग यह सोचते हैं कि {myth_txt} परंतु यह बात वैज्ञानिक रूप से पूर्णतः गलत और निराधार है! "
                f"इसकी असली वैज्ञानिक सच्चाई यह है कि {fact_txt}। "
                f"इसलिए एक सच्चे बाल वैज्ञानिक की तरह आपको हमेशा प्रमाण और तर्क पर विश्वास करना चाहिए। "
                f"याद रखिए कि {points[0]}, और साथ ही {points[1]}। अब आप कभी भी किसी गलतफहमी में नहीं पड़ेंगे!"
            )
            actions.append({"type": "WRITE_TEXT", "text": "भ्रम (मिथक): " + myth_txt[:30] + "...", "font_size": 20, "color": "#E53E3E"})
            actions.append({"type": "WRITE_TEXT", "text": "सत्य (तथ्य): " + fact_txt[:30] + "...", "font_size": 20, "color": "#38A169"})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.5})
            actions.append({"type": "BOX_FINAL_ANSWER"})

        else: # STEP_SUMMARY
            narration = (
                f"शाबाश प्यारे बच्चों! आपने आज के इस पूरे अध्याय को बहुत ही लगन, एकाग्रता और समझदारी से पूरा किया है। "
                f"आपकी इसी उत्कृष्ट सीख के सम्मान में बोर्ड पर हमारा सुनहरा स्टार बैज चमक रहा है! "
                f"आइए एक बार पूरे पाठ के मुख्य निष्कर्षों को दोहरा लें: "
                f"पहला नियम है कि {points[0]}। "
                f"दूसरा नियम, {points[1]}। "
                f"और तीसरा नियम, {points[2]}। "
                f"आप सभी ने इस कठिन विषय को चुटकियों में समझकर अपनी कक्षा में सबसे आगे रहने की तैयारी कर ली है। बहुत-बहुत बधाई और शाबाश!"
            )
            for p in points[:3]:
                actions.append({"type": "WRITE_TEXT", "text": f"★ {p}", "font_size": 21, "color": "#D69E2E"})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "HIGHLIGHT"})

        return narration, actions


    @classmethod
    def _generate_universal_topic_plan(cls, topic: str, lang: str) -> Dict[str, Any]:
        """
        Universal fallback generator for any educational topic entered by user anywhere in the world.
        """
        is_hindi = (lang.lower() in ["hi", "hindi"])
        clean_topic = topic.title()
        
        return {
            "title_en": f"Exploring {clean_topic}",
            "title_hi": f"{clean_topic} की खोज और समझ",
            "subject": "General Science & Discovery",
            "class": "6-10",
            "scientific_doodle": "water_cycle",
            "hook_q_en": f"How does {clean_topic} actually work in real life?",
            "hook_q_hi": f"वास्तविक जीवन में {clean_topic} कैसे काम करता है?",
            "chapters": [
                {
                    "title_en": f"Introduction to {clean_topic}",
                    "title_hi": f"{clean_topic} का सरल परिचय",
                    "points_en": [f"Basic foundational concept of {clean_topic}", "Why it matters in daily life", "Key observations made by scientists"],
                    "points_hi": [f"{clean_topic} की बुनियादी अवधारणा", "दैनिक जीवन में इसका महत्व", "वैज्ञानिकों के मुख्य प्रेक्षण"],
                    "myth_en": (f"{clean_topic} is too difficult to understand.", f"{clean_topic} is simple and logical when visualized step-by-step."),
                    "myth_hi": (f"{clean_topic} समझना बहुत कठिन है।", f"चित्रों और चरणों में समझने पर {clean_topic} बहुत सरल है।")
                },
                {
                    "title_en": f"The Core Principles of {clean_topic}",
                    "title_hi": f"{clean_topic} के मुख्य सिद्धांत",
                    "points_en": ["Fundamental working rule", "Key forces and reactions involved", "Measurable outputs and results"],
                    "points_hi": ["कार्य करने का बुनियादी नियम", "शामिल बल और क्रियाएं", "सटीक परिणाम और प्रभाव"],
                    "myth_en": ("This works randomly without fixed laws.", "Every single reaction follows strict universal scientific laws."),
                    "myth_hi": ("यह बिना किसी नियम के अचानक होता है।", "प्रत्येक क्रिया प्रकृति के निश्चित नियमों का पालन करती है।")
                },
                {
                    "title_en": f"Step-by-Step Mechanism",
                    "title_hi": f"चरण-दर-चरण कार्यप्रणाली",
                    "points_en": ["Stage 1: Primary trigger & initiation", "Stage 2: Core processing mechanism", "Stage 3: Final product or reaction"],
                    "points_hi": ["पहला चरण: शुरुआत और क्रिया", "दूसरा चरण: मुख्य प्रक्रिया", "तीसरा चरण: अंतिम उत्पाद या प्रभाव"],
                    "myth_en": ("All steps occur in zero time.", "Each phase requires dedicated physical energy and sequence."),
                    "myth_hi": ("सभी चरण बिना किसी समय के हो जाते हैं।", "प्रत्येक चरण में निश्चित ऊर्जा और समय लगता है।")
                },
                {
                    "title_en": f"Real World Applications",
                    "title_hi": f"वास्तविक दुनिया में अनुप्रयोग",
                    "points_en": ["Modern engineering and technological use", "Impact on environment and society", "Inspiring future discoveries"],
                    "points_hi": ["आधुनिक तकनीक और इंजीनियरिंग में उपयोग", "पर्यावरण और समाज पर गहरा असर", "भविष्य के नए अनुसंधानों की प्रेरणा"],
                    "myth_en": ("This is only theory inside books.", "Modern technology uses this every single day!"),
                    "myth_hi": ("यह सिर्फ किताबों की बात है।", "आज की आधुनिक तकनीक में इसका रोज उपयोग होता है!")
                },
                {
                    "title_en": f"Summary & Ultimate Mastery",
                    "title_hi": f"अंतिम सारांश और पूर्ण ज्ञान",
                    "points_en": ["Rule 1: Clear definition", "Rule 2: Accurate mechanism", "Rule 3: Real world significance"],
                    "points_hi": ["नियम 1: स्पष्ट परिभाषा", "नियम 2: सटीक कार्यप्रणाली", "नियम 3: वास्तविक उपयोग"],
                    "myth_en": ("You need to memorize without understanding.", "Understanding the concept makes you remember it forever!"),
                    "myth_hi": ("इसे केवल रटना पड़ता है।", "समझने के बाद इसे कभी रटने की जरूरत नहीं पड़ती!")
                }
            ]
        }
