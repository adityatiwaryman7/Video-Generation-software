"""
Dynamic Smart Board Manim Scene
Renders progressive teaching steps, equations, diagrams, and highlighted working solutions.
"""

import os
from manim import *
import numpy as np
from typing import Dict, Any, List
from smart_board.themes.theme_manager import get_theme, BoardTheme
from smart_board.compiler.board_layout import BoardLayoutManager
from smart_board.actions.action_registry import ActionRegistry

class SmartBoardTeachingScene(Scene):
    def __init__(self, spec: Dict[str, Any], segments: List[Dict[str, Any]], theme_name: str = "whiteboard", **kwargs):
        self.spec = spec
        self.segments = segments
        self.theme: BoardTheme = get_theme(theme_name)
        self.lang = spec.get("language", "en").lower()
        self.is_hindi = (self.lang in ["hi", "hindi"])
        self.layout = BoardLayoutManager(mode="split")
        super().__init__(**kwargs)

    def construct(self):
        # 1. Setup Board Canvas
        self.camera.background_color = self.theme.bg_color

        # Subtle Board Border
        frame = Rectangle(width=14.0, height=7.8, color=self.theme.grid_color, stroke_width=2.5)
        self.add(frame)

        # Permanent Brand Watermark in Upper Right Corner (Small, sleek, unobtrusive)
        watermark_path = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "watermark_badge.png"))
        wm_left_bound = 5.2
        if os.path.exists(watermark_path):
            try:
                wm = ImageMobject(watermark_path)
                wm.scale_to_fit_height(0.42)
                wm.to_corner(UR, buff=0.35)
                self.add(wm)
                wm_left_bound = wm.get_left()[0] - 0.35
            except Exception as e:
                print(f"[Watermark Warning] Could not load watermark: {e}")

        # 2. Header: Title, Subject & Class
        topic_title = self.spec.get("topic", "Educational Lesson")
        subject = self.spec.get("subject", "")
        class_lvl = self.spec.get("class", "")

        if self.is_hindi:
            subj_map = {
                "geography & science": "भूगोल एवं विज्ञान",
                "science": "विज्ञान",
                "mathematics": "गणित",
                "math": "गणित",
                "biology": "जीव विज्ञान",
                "biology & health": "जीव विज्ञान एवं स्वास्थ्य",
                "physics": "भौतिक विज्ञान",
                "chemistry": "रसायन विज्ञान",
                "general science": "सामान्य विज्ञान",
                "general science & discovery": "सामान्य विज्ञान एवं अनुसंधान"
            }
            raw_subj = subject.lower().strip()
            subj_hi = self.spec.get("subject_hi") or subj_map.get(raw_subj, "विज्ञान")
            class_hi = f"कक्षा {class_lvl}" if class_lvl else ""
            hdr_txt = f"{subj_hi} {class_hi} — {topic_title}".strip(" —")
        else:
            hdr_txt = f"{subject} Class {class_lvl} — {topic_title}".strip(" —")

        header = ActionRegistry.create_text(
            hdr_txt, self.theme, font_size=26, color=self.theme.text_color, is_hindi=self.is_hindi
        )
        if header.width > 10.5:
            header.scale_to_fit_width(10.5)
        header.move_to(self.layout.get_header_position())
        # Ensure header never overlaps with watermark badge
        if header.get_right()[0] > wm_left_bound:
            header.shift(LEFT * (header.get_right()[0] - wm_left_bound))

        divider = Line(LEFT * 6.5, RIGHT * 6.5, color=self.theme.accent_color, stroke_width=2)
        divider.next_to(header, DOWN, buff=0.15)

        self.play(Write(header), Create(divider), run_time=1.0)


        # 3. Progressive Teaching Steps
        steps = self.spec.get("teaching_steps", [])
        active_mobjects: List[Mobject] = []
        last_eq_mobject = None
        last_text_or_eq_mobject = None

        for idx, step in enumerate(steps):
            # Fetch matching audio segment duration
            seg_info = self.segments[idx] if idx < len(self.segments) else {"duration": 4.0}
            step_dur = seg_info.get("duration", 4.0)
            actions = step.get("board_actions", [])
            action_count = max(1, len(actions))
            action_time_budget = min(2.0, max(0.9, (step_dur * 0.4) / action_count))

            spent_anim_time = 0.0

            for act in actions:
                atype = act.get("type", "WRITE_TEXT")

                if atype == "WRITE_EQUATION":
                    pos = self.layout.get_next_left_slot(font_size=40)
                    eq_mobj = ActionRegistry.write_equation_action(
                        self, act, self.theme, pos, run_time=action_time_budget
                    )
                    active_mobjects.append(eq_mobj)
                    last_eq_mobject = eq_mobj
                    last_text_or_eq_mobject = eq_mobj
                    spent_anim_time += action_time_budget

                elif atype == "TRANSFORM_EQUATION":
                    pos = self.layout.get_next_left_slot(font_size=40)
                    new_eq = ActionRegistry.transform_equation_action(
                        self, last_eq_mobject, act, self.theme, pos, run_time=action_time_budget
                    )
                    active_mobjects.append(new_eq)
                    last_eq_mobject = new_eq
                    last_text_or_eq_mobject = new_eq
                    spent_anim_time += action_time_budget

                elif atype == "BOX_FINAL_ANSWER":
                    target = last_text_or_eq_mobject or last_eq_mobject or (active_mobjects[-1] if active_mobjects else None)
                    if target:
                        box = ActionRegistry.box_final_answer_action(self, target, self.theme, run_time=action_time_budget)
                        active_mobjects.append(box)
                    spent_anim_time += action_time_budget

                elif atype == "WRITE_TEXT":
                    pos = self.layout.get_next_left_slot(font_size=28)
                    t_mobj = ActionRegistry.write_text_action(
                        self, act, self.theme, pos, run_time=action_time_budget, is_hindi=self.is_hindi
                    )
                    active_mobjects.append(t_mobj)
                    last_text_or_eq_mobject = t_mobj
                    spent_anim_time += action_time_budget

                elif atype == "DRAW_DIAGRAM":
                    diag_type = act.get("diagram_type", "circuit")
                    diag_center = self.layout.get_diagram_center()
                    if diag_type == "circuit":
                        mobjs = ActionRegistry.draw_circuit_action(
                            self, diag_center, self.theme, act.get("params", {}), run_time=action_time_budget
                        )
                        active_mobjects.extend(mobjs)
                    elif diag_type == "digestive":
                        mobjs = ActionRegistry.draw_digestive_flowchart(
                            self, diag_center, self.theme, run_time=action_time_budget
                        )
                        active_mobjects.extend(mobjs)
                    spent_anim_time += action_time_budget

                elif atype == "DRAW_DOODLE":
                    doodle_name = act.get("doodle", "full_digestive_tract")
                    pos = act.get("position", "right")
                    if pos == "top_right":
                        center = np.array([3.4, 1.35, 0.0])
                        height = act.get("height", 2.5)
                    elif pos == "bottom_right":
                        center = np.array([3.4, -1.5, 0.0])
                        height = act.get("height", 2.5)
                    elif pos == "center":
                        center = np.array([0.0, -0.2, 0.0])
                        height = act.get("height", 4.8)
                    else:  # right
                        center = self.layout.get_diagram_center()
                        height = act.get("height", 4.4)
                    mobjs = ActionRegistry.draw_doodle_action(
                        self, doodle_name, center, self.theme, height=height, run_time=action_time_budget
                    )
                    active_mobjects.extend(mobjs)
                    spent_anim_time += action_time_budget

                elif atype == "HIGHLIGHT":
                    target = last_text_or_eq_mobject or last_eq_mobject or (active_mobjects[-1] if active_mobjects else None)
                    if target:
                        h_mobj = ActionRegistry.highlight_action(self, target, self.theme, run_time=action_time_budget)
                        active_mobjects.append(h_mobj)
                    spent_anim_time += action_time_budget


                elif atype == "CLEAR_BOARD":
                    if active_mobjects:
                        self.play(*[FadeOut(m) for m in active_mobjects], run_time=0.6)
                        active_mobjects = []
                        last_eq_mobject = None
                        self.layout.reset_working_area()
                        spent_anim_time += 0.6

            # Fast settling pause for visual completeness (held statically by FFmpeg freeze-frame)
            remaining_pause = max(0.2, min(1.0, step_dur - spent_anim_time))
            self.wait(remaining_pause)
        
        self.wait(0.5)
