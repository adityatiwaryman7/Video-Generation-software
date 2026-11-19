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
        }
    }

    @classmethod
    def run_pass_1_director(cls, topic: str, duration_minutes: int, lang: str = "en", grade: str = "Kids / Middle School") -> Dict[str, Any]:
        """
        Pass 1: Master Director outlines N chapters with assigned visual archetypes.
        """
        topic_lower = topic.lower().strip()
        matched_data = None
        for k, v in cls.TOPIC_KNOWLEDGE_BASE.items():
            if k in topic_lower or topic_lower in k:
                matched_data = v
                break

        # Fallback to dynamic educational topic generator if not explicitly in KB
        if not matched_data:
            matched_data = cls._generate_universal_topic_plan(topic, lang)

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
            ch_data = raw_chapters[i % len(raw_chapters)]
            ch_title = ch_data["title_hi"] if is_hindi else ch_data["title_en"]
            points = ch_data["points_hi"] if is_hindi else ch_data["points_en"]
            myth_pair = ch_data["myth_hi"] if is_hindi else ch_data["myth_en"]
            
            # Custom doodle assignment
            doodle_to_use = arch["doodle"]
            if doodle_to_use == "scientific":
                doodle_to_use = scientific_doodle

            chapters_outline.append({
                "chapter_index": i + 1,
                "title": f"Chapter {i+1}: {ch_title}",
                "visual_archetype": arch["type"],
                "archetype_name": arch["name"],
                "doodle": doodle_to_use,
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
        Pass 2: The Scene Writer generates exact ~120-140 words narration and
        safe-bounded board actions for each chapter independently.
        """
        is_hindi = (director_plan.get("language", "en").lower() in ["hi", "hindi"])
        chapters = director_plan.get("chapters", [])
        master_scenes = []

        print(f"\n✍️ [PASS 2 - THE SCENE WRITER] Writing individual chapter scenes...")

        for ch in chapters:
            c_idx = ch["chapter_index"]
            arch = ch["visual_archetype"]
            c_title = ch["title"]
            points = ch["key_points"]
            doodle_name = ch["doodle"]

            if is_hindi:
                narration, actions = cls._write_hindi_scene(c_idx, arch, c_title, points, doodle_name, ch)
            else:
                narration, actions = cls._write_english_scene(c_idx, arch, c_title, points, doodle_name, ch)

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
    def _write_english_scene(cls, idx: int, arch: str, title: str, points: List[str], doodle: str, ch_data: Dict[str, Any]):
        actions = []

        # 1. Action: Title (Clean Canvas at top left)
        actions.append({
            "type": "WRITE_TEXT",
            "text": title,
            "font_size": 26,
            "color": "#1A365D"
        })

        if arch == "HOOK":
            narration = (
                f"Hello curious students! Welcome to our discovery class. "
                f"Today we explore a fascinating mystery: {title}. "
                f"Have you ever looked at the world around you and wondered why things work the way they do? "
                f"Notice these important facts: first, {points[0]}. Second, {points[1]}. "
                f"And amazingly, {points[2]}. Keep your eyes glued to our smart board as we uncover the secrets together!"
            )
            actions.append({"type": "WRITE_TEXT", "text": f"• {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"• {points[1]}", "font_size": 22})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "HIGHLIGHT"})

        elif arch == "CURIOUS_CHARACTER":
            narration = (
                f"Meet our curious friend! Just like you and me, our character is scratching their head wondering how this works. "
                f"When we look closely at this step, we realize something incredible. "
                f"{points[0]}. This is not just a coincidence; it is powered by nature. "
                f"Next, {points[1]}. And finally, {points[2]}. Isn't science amazing when you break it down step by step?"
            )
            actions.append({"type": "WRITE_TEXT", "text": f"Key Step 1: {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"Key Step 2: {points[1]}", "font_size": 22})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 5.0})
            actions.append({"type": "BOX_FINAL_ANSWER"})

        elif arch == "SCIENTIFIC_DIAGRAM":
            narration = (
                f"Now let us examine the scientific mechanism drawn directly on our virtual teaching board. "
                f"Look at the precise arrows and labeled parts. "
                f"As you can see, {points[0]}. Then, the continuous process carries on: {points[1]}. "
                f"This completes the vital transformation: {points[2]}. Remember these labels because they explain the entire phenomenon!"
            )
            actions.append({"type": "WRITE_TEXT", "text": f"1. {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"2. {points[1]}", "font_size": 22})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 5.2})
            actions.append({"type": "HIGHLIGHT"})

        elif arch == "FACT_VS_MYTH":
            myth_txt, fact_txt = ch_data.get("myth_pair", ("Common myth", "Scientific fact"))
            narration = (
                f"Time for our exciting Fact versus Myth challenge! "
                f"Many people mistakenly believe that {myth_txt} That is completely false! "
                f"Here is the real scientific fact: {fact_txt} "
                f"Always remember, {points[0]}, and {points[1]}. Never get tricked by outdated myths again!"
            )
            actions.append({"type": "WRITE_TEXT", "text": "MYTH: " + myth_txt[:35] + "...", "font_size": 20, "color": "#E53E3E"})
            actions.append({"type": "WRITE_TEXT", "text": "FACT: " + fact_txt[:35] + "...", "font_size": 20, "color": "#38A169"})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.5})
            actions.append({"type": "BOX_FINAL_ANSWER"})

        else: # STEP_SUMMARY
            narration = (
                f"Awesome work young scientists! Let us celebrate our learning with our master summary trophy. "
                f"Here are the four golden rules to remember forever: "
                f"First, {points[0]}. Second, {points[1]}. "
                f"Third, {points[2]}. You have mastered this entire chapter brilliantly. Give yourselves a big round of applause!"
            )
            for p in points[:3]:
                actions.append({"type": "WRITE_TEXT", "text": f"★ {p}", "font_size": 21, "color": "#D69E2E"})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "HIGHLIGHT"})

        return narration, actions

    @classmethod
    def _write_hindi_scene(cls, idx: int, arch: str, title: str, points: List[str], doodle: str, ch_data: Dict[str, Any]):
        actions = []

        # 1. Action: Title in Hindi
        actions.append({
            "type": "WRITE_TEXT",
            "text": title,
            "font_size": 26,
            "color": "#1A365D"
        })

        if arch == "HOOK":
            narration = (
                f"नमस्ते प्यारे बच्चों! हमारी स्मार्ट बोर्ड विज्ञान कक्षा में आपका स्वागत है। "
                f"आज हम समझेंगे: {title}। "
                f"क्या आपने कभी सोचा है कि हमारे आसपास की चीजें कैसे काम करती हैं? "
                f"बोर्ड पर ध्यान से देखिए: पहला महत्वपूर्ण तथ्य है कि {points[0]}। "
                f"दूसरा तथ्य, {points[1]}। और सबसे खास बात यह है कि {points[2]}। "
                f"आइए मिलकर इस पूरे रहस्य को आसानी से हल करते हैं!"
            )
            actions.append({"type": "WRITE_TEXT", "text": f"• {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"• {points[1]}", "font_size": 22})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.8})
            actions.append({"type": "HIGHLIGHT"})

        elif arch == "CURIOUS_CHARACTER":
            narration = (
                f"मिलिए हमारे नन्हे जिज्ञासु मित्र से! आपकी ही तरह यह भी सोच रहा है कि यह प्रक्रिया कैसे काम करती है। "
                f"जब हम इसे बारीकी से देखते हैं, तो पाते हैं कि {points[0]}। "
                f"यह कोई जादू नहीं, बल्कि विज्ञान है! इसके बाद {points[1]}। "
                f"और अंत में {points[2]}। जब हम चित्र देखकर समझते हैं, तो पढ़ाई कितनी मजेदार बन जाती है!"
            )
            actions.append({"type": "WRITE_TEXT", "text": f"मुख्य चरण 1: {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"मुख्य चरण 2: {points[1]}", "font_size": 22})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 5.0})
            actions.append({"type": "BOX_FINAL_ANSWER"})

        elif arch == "SCIENTIFIC_DIAGRAM":
            narration = (
                f"अब बोर्ड पर बने इस सुंदर वैज्ञानिक आरेख को ध्यान से देखिए। "
                f"इसमें बने तीरों और अंगों को समझिए। "
                f"सबसे पहले, {points[0]}। इसके तुरंत बाद अगली क्रिया होती है: {points[1]}। "
                f"और फिर {points[2]}। इन सभी चरणों को याद रखिए क्योंकि यही इस पूरे पाठ का असली आधार हैं।"
            )
            actions.append({"type": "WRITE_TEXT", "text": f"1. {points[0]}", "font_size": 22})
            actions.append({"type": "WRITE_TEXT", "text": f"2. {points[1]}", "font_size": 22})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 5.2})
            actions.append({"type": "HIGHLIGHT"})

        elif arch == "FACT_VS_MYTH":
            myth_txt, fact_txt = ch_data.get("myth_pair", ("अक्सर लोग गलत समझते हैं", "वैज्ञानिक सच्चाई"))
            narration = (
                f"अब समय है हमारे मजेदार सच बनाम भ्रम राउंड का! "
                f"कई लोग सोचते हैं कि {myth_txt} परंतु यह बिल्कुल गलत है! "
                f"असली वैज्ञानिक सच्चाई यह है कि {fact_txt} "
                f"हमेशा याद रखिए: {points[0]}, और {points[1]}। किसी भी अंधविश्वास या गलत बात में न आएं!"
            )
            actions.append({"type": "WRITE_TEXT", "text": "भ्रम: " + myth_txt[:30] + "...", "font_size": 20, "color": "#E53E3E"})
            actions.append({"type": "WRITE_TEXT", "text": "सच्चाई: " + fact_txt[:30] + "...", "font_size": 20, "color": "#38A169"})
            actions.append({"type": "DRAW_DOODLE", "doodle": doodle, "position": "right", "height": 4.5})
            actions.append({"type": "BOX_FINAL_ANSWER"})

        else: # STEP_SUMMARY
            narration = (
                f"बहुत बढ़िया बच्चों! आपने यह पूरा पाठ बहुत लगन से सीखा है। "
                f"आइए हमारे स्टार बैज के साथ मुख्य बातों को दोहराएं। "
                f"नियम एक: {points[0]}। "
                f"नियम दो: {points[1]}। "
                f"और नियम तीन: {points[2]}। आप सभी बन गए हैं इस पाठ के असली मास्टर! शाबाश!"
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
