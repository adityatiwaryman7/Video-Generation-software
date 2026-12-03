"""
Action Registry for Aagron Smart Board Engine
Defines concrete, validated Manim animation implementations for every board teaching action.
"""

from typing import Dict, Any, List, Optional
from manim import *
import numpy as np

class ActionRegistry:
    """
    Translates structured board actions into executable Manim mobjects and animations.
    """

    @staticmethod
    def create_text(text: str, theme, font_size: int = 32, color: Optional[str] = None, is_hindi: bool = False) -> Text:
        font = theme.hindi_font if is_hindi else theme.text_font
        col = color or theme.text_color
        return Text(text, font=font, font_size=font_size, color=col)

    @staticmethod
    def create_equation(expr: str, theme, font_size: int = 38, color: Optional[str] = None) -> Text:
        col = color or theme.text_color
        return Text(expr, font=theme.math_font, font_size=font_size, color=col)

    @staticmethod
    def write_text_action(scene: Scene, action: Dict[str, Any], theme, pos: np.ndarray, run_time: float, is_hindi: bool = False) -> Mobject:
        txt = action.get("text", "")
        font_size = action.get("font_size", 28)
        color = action.get("color")
        mobj = ActionRegistry.create_text(txt, theme, font_size=font_size, color=color, is_hindi=is_hindi)
        mobj.move_to(pos)
        mobj.align_to(np.array([-6.1, 0, 0]), LEFT)
        if mobj.width > 5.4:
            mobj.scale_to_fit_width(5.4)
        scene.play(Write(mobj), run_time=max(0.4, run_time))
        return mobj

    @staticmethod
    def write_equation_action(scene: Scene, action: Dict[str, Any], theme, pos: np.ndarray, run_time: float) -> Mobject:
        expr = action.get("expression", "")
        font_size = action.get("font_size", 34)
        color = action.get("color")
        mobj = ActionRegistry.create_equation(expr, theme, font_size=font_size, color=color)
        mobj.move_to(pos)
        mobj.align_to(np.array([-6.1, 0, 0]), LEFT)
        if mobj.width > 5.4:
            mobj.scale_to_fit_width(5.4)
        scene.play(Write(mobj), run_time=max(0.5, run_time))
        return mobj

    @staticmethod
    def transform_equation_action(scene: Scene, prev_mobj: Mobject, action: Dict[str, Any], theme, pos: np.ndarray, run_time: float) -> Mobject:
        expr = action.get("expression", "")
        font_size = action.get("font_size", 34)
        color = action.get("color") or theme.accent_color
        new_mobj = ActionRegistry.create_equation(expr, theme, font_size=font_size, color=color)
        new_mobj.move_to(pos)
        new_mobj.align_to(np.array([-6.1, 0, 0]), LEFT)
        if new_mobj.width > 5.4:
            new_mobj.scale_to_fit_width(5.4)
        if prev_mobj:
            scene.play(TransformFromCopy(prev_mobj, new_mobj), run_time=max(0.5, run_time))
        else:
            scene.play(Write(new_mobj), run_time=max(0.5, run_time))
        return new_mobj

    @staticmethod
    def box_final_answer_action(scene: Scene, target_mobj: Mobject, theme, run_time: float) -> Mobject:
        box = SurroundingRectangle(target_mobj, color=theme.box_color, buff=0.18, corner_radius=0.1, stroke_width=3)
        scene.play(Create(box), run_time=max(0.3, run_time))
        return box

    @staticmethod
    def highlight_action(scene: Scene, target_mobj: Mobject, theme, run_time: float) -> Mobject:
        bg_rect = BackgroundRectangle(target_mobj, color=theme.highlight_color, fill_opacity=0.3, buff=0.1)
        scene.play(FadeIn(bg_rect), run_time=max(0.3, run_time))
        return bg_rect

    @staticmethod
    def underline_action(scene: Scene, target_mobj: Mobject, theme, run_time: float) -> Mobject:
        line = Line(target_mobj.get_corner(DL) + DOWN * 0.05, target_mobj.get_corner(DR) + DOWN * 0.05, color=theme.accent_color, stroke_width=3)
        scene.play(Create(line), run_time=max(0.3, run_time))
        return line

    @staticmethod
    def draw_arrow_action(scene: Scene, start_pos: np.ndarray, end_pos: np.ndarray, theme, run_time: float) -> Mobject:
        arr = Arrow(start_pos, end_pos, color=theme.accent_color, buff=0.1, stroke_width=3)
        scene.play(GrowArrow(arr), run_time=max(0.4, run_time))
        return arr

    @staticmethod
    def draw_circuit_action(scene: Scene, center: np.ndarray, theme, params: Dict[str, Any], run_time: float) -> List[Mobject]:
        """
        Draws progressive electric circuit diagram: battery, loop, resistor, switch, and current flow.
        """
        v_val = params.get("voltage", "12 V")
        r_val = params.get("resistance", "4 Ω")
        i_val = params.get("current", "3 A")

        # Circuit loop rectangle
        loop = Rectangle(width=4.2, height=2.8, color=theme.accent_color, stroke_width=3).move_to(center)
        
        # Battery on bottom branch
        bat_pos = loop.get_bottom()
        bat_lbl = Text(f"Battery: {v_val}", font=theme.math_font, font_size=20, color=theme.box_color).next_to(bat_pos, DOWN, buff=0.15)
        
        # Resistor on top branch
        res_pos = loop.get_top()
        res_lbl = Text(f"Resistor: {r_val}", font=theme.math_font, font_size=20, color=theme.text_color).next_to(res_pos, UP, buff=0.15)

        # Current flow arrow on right branch
        cur_arr = Arrow(loop.get_right() + DOWN * 0.6, loop.get_right() + UP * 0.6, color="#38A169", stroke_width=4)
        cur_lbl = Text(f"Current I = {i_val}", font=theme.math_font, font_size=20, color="#38A169").next_to(cur_arr, RIGHT, buff=0.15)

        scene.play(Create(loop), run_time=run_time * 0.4)
        scene.play(Write(bat_lbl), Write(res_lbl), run_time=run_time * 0.3)
        scene.play(GrowArrow(cur_arr), Write(cur_lbl), run_time=run_time * 0.3)
        return [loop, bat_lbl, res_lbl, cur_arr, cur_lbl]

    @staticmethod
    def draw_digestive_flowchart(scene: Scene, center: np.ndarray, theme, run_time: float) -> List[Mobject]:
        """
        Progressively draws digestive system anatomical flow and organ journey.
        """
        organs = [
            ("Mouth & Teeth", "Chewing & Salivary Amylase"),
            ("Oesophagus", "Peristalsis Muscular Wave"),
            ("Stomach", "HCl & Pepsin Acid Bath"),
            ("Small Intestine", "Villi Nutrient Absorption")
        ]
        mobjects = []
        start_y = center[1] + 1.6
        step_dt = run_time / len(organs)

        prev_box = None
        for i, (name, role) in enumerate(organs):
            y = start_y - i * 1.05
            box = Rectangle(width=4.4, height=0.75, color=theme.accent_color, stroke_width=2.5, fill_color=theme.bg_color, fill_opacity=0.7).move_to(np.array([center[0], y, 0]))
            t1 = Text(name, font=theme.text_font, font_size=20, color=theme.box_color, weight=BOLD).move_to(box.get_center() + UP * 0.12)
            t2 = Text(role, font=theme.text_font, font_size=15, color=theme.secondary_text).move_to(box.get_center() + DOWN * 0.14)

            scene.play(Create(box), Write(t1), Write(t2), run_time=step_dt * 0.7)
            mobjects.extend([box, t1, t2])

            if prev_box:
                arr = Arrow(prev_box.get_bottom(), box.get_top(), color=theme.highlight_color, buff=0.05, stroke_width=3)
                scene.play(GrowArrow(arr), run_time=step_dt * 0.3)
                mobjects.append(arr)
            prev_box = box

        return mobjects

    @staticmethod
    def draw_doodle_action(scene: Scene, doodle_name: str, center: np.ndarray, theme, height: float = 4.8, run_time: float = 3.0) -> List[Mobject]:
        """
        Progressively draws Google Doodle style stroke-by-stroke hand-sketched SVG illustration.
        If a specific SVG is not on disk, automatically resolves via UniversalDoodleResolver or fallback.
        """
        import os
        svg_file = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), "doodles", f"{doodle_name}.svg"))
        if not os.path.exists(svg_file):
            try:
                from smart_board.universal_engine.doodle_resolver import UniversalDoodleResolver
                resolver = UniversalDoodleResolver()
                resolved_path = resolver.ensure_svg_doodle(doodle_name)
                if resolved_path and os.path.exists(resolved_path):
                    svg_file = resolved_path
            except Exception as e:
                print(f"[DoodleAction] Warning resolving '{doodle_name}': {e}")

        if not os.path.exists(svg_file):
            # Universal Procedural Fallback: Draws dynamic Concept Hub with 3 satellite nodes & arrows
            return ActionRegistry.draw_dynamic_concept_hub(scene, center, theme, run_time=run_time)

        try:
            svg_mobj = SVGMobject(svg_file)
            # Safe bounding box for right-half of screen
            if svg_mobj.height > 0:
                svg_mobj.scale_to_fit_height(min(height, 4.8))
            if svg_mobj.width > 5.2:
                svg_mobj.scale_to_fit_width(5.2)

            # Move to specified center
            svg_mobj.move_to(center)

            is_blackboard = (theme.name == "blackboard")
            stroke_color = theme.text_color if is_blackboard else "#1A365D"

            # Check if SVG already has vibrant multi-color accents (like question_hook, star_badge, etc.)
            has_rich_colors = False
            for subm in svg_mobj.family_members_with_points():
                col = subm.get_color()
                if col and str(col).lower() not in ["#2d3748", "#000000", "#ffffff", "none", "currentcolor", "color"]:
                    has_rich_colors = True
                    break

            for subm in svg_mobj.family_members_with_points():
                if not has_rich_colors:
                    subm.set_stroke(color=stroke_color, width=5.0)
                    subm.set_fill(opacity=0)
                else:
                    if is_blackboard and str(subm.get_stroke_color()).lower() in ["#000000", "#2d3748"]:
                        subm.set_stroke(color=theme.text_color, width=4.0)

            scene.play(Create(svg_mobj), run_time=max(0.8, run_time))
            return [svg_mobj]
        except Exception as e:
            print(f"[DoodleAction] Failed to render SVG '{svg_file}': {e}")
            return ActionRegistry.draw_dynamic_concept_hub(scene, center, theme, run_time=run_time)

    @staticmethod
    def draw_dynamic_concept_hub(scene: Scene, center: np.ndarray, theme, run_time: float = 3.0) -> List[Mobject]:
        """
        Universal Procedural Concept Hub:
        Generates an animated interactive Mind-Map with a central nucleus and 3 radiating satellite nodes.
        Guarantees that ANY topic in the world always has a rich, animated visual diagram.
        """
        safe_center = np.array([3.5, 0.0, 0.0])
        
        # Central Hub
        hub_circle = Circle(radius=0.95, color=theme.accent_color, stroke_width=4, fill_color=theme.bg_color, fill_opacity=0.9).move_to(safe_center)
        hub_inner = Circle(radius=0.75, color=theme.box_color, stroke_width=2).move_to(safe_center)
        hub_txt = Text("CORE", font=theme.text_font, font_size=18, color=theme.box_color, weight=BOLD).move_to(safe_center)

        # 3 Satellite Positions
        offsets = [
            np.array([0.0, 1.85, 0.0]),   # Top
            np.array([-1.75, -1.2, 0.0]), # Bottom Left
            np.array([1.75, -1.2, 0.0])   # Bottom Right
        ]
        node_labels = ["Phase 1", "Phase 2", "Phase 3"]

        mobjs = [hub_circle, hub_inner, hub_txt]
        scene.play(Create(hub_circle), Create(hub_inner), Write(hub_txt), run_time=run_time * 0.4)

        for off, lbl in zip(offsets, node_labels):
            pos = safe_center + off
            node = Circle(radius=0.6, color=theme.highlight_color, stroke_width=3, fill_color=theme.bg_color, fill_opacity=0.9).move_to(pos)
            txt = Text(lbl, font=theme.text_font, font_size=15, color=theme.text_color).move_to(pos)
            arr = Arrow(safe_center, pos, color=theme.accent_color, buff=1.0, stroke_width=3)
            scene.play(GrowArrow(arr), Create(node), Write(txt), run_time=run_time * 0.2)
            mobjs.extend([arr, node, txt])

        return mobjs


