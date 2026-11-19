import os
import sys
from manim import *

class HealthCheckScene(Scene):
    def construct(self):
        # Configure Whiteboard theme
        self.camera.background_color = "#F8F9FA"

        title = Text("AAGRON SMART BOARD AI TEACHER", font="Segoe UI", font_size=36, color="#1A202C", weight=BOLD)
        title.to_edge(UP, buff=0.6)

        # Hindi Subtitle using Nirmala UI
        hindi_sub = Text("स्मार्ट बोर्ड शिक्षण मंच", font="Nirmala UI", font_size=28, color="#2B6CB0")
        hindi_sub.next_to(title, DOWN, buff=0.3)

        # Math equation using Cambria Math
        eq1 = Text("2x + 5 = 15", font="Cambria Math", font_size=42, color="#1A202C")
        eq1.move_to(LEFT * 2 + UP * 0.5)

        eq2 = Text("2x = 10", font="Cambria Math", font_size=42, color="#2B6CB0")
        eq2.move_to(LEFT * 2 + DOWN * 0.5)

        eq3 = Text("x = 5", font="Cambria Math", font_size=44, color="#C53030")
        eq3.move_to(LEFT * 2 + DOWN * 1.5)

        box = SurroundingRectangle(eq3, color="#C53030", buff=0.15, corner_radius=0.1)

        # Simple circuit / diagram on the right
        circuit_box = Rectangle(width=3.5, height=2.2, color="#2B6CB0").move_to(RIGHT * 3)
        resistor = Text("R = 5 Ω", font="Cambria Math", font_size=24, color="#1A202C").move_to(circuit_box.get_top() + DOWN * 0.4)
        battery = Text("V = 10 V", font="Cambria Math", font_size=24, color="#C53030").move_to(circuit_box.get_bottom() + UP * 0.4)
        current_arrow = Arrow(LEFT, RIGHT, color="#38A169").scale(0.8).move_to(circuit_box.get_center())
        current_text = Text("I = 2 A", font="Cambria Math", font_size=22, color="#38A169").next_to(current_arrow, UP, buff=0.1)

        # Progressive writing animations
        self.play(Write(title), run_time=0.8)
        self.play(Write(hindi_sub), run_time=0.6)
        self.play(Write(eq1), run_time=0.8)
        self.play(TransformFromCopy(eq1, eq2), run_time=0.8)
        self.play(TransformFromCopy(eq2, eq3), run_time=0.8)
        self.play(Create(box), run_time=0.4)

        self.play(Create(circuit_box), Write(resistor), Write(battery), run_time=0.8)
        self.play(GrowArrow(current_arrow), Write(current_text), run_time=0.6)
        self.wait(0.5)

if __name__ == "__main__":
    out_dir = os.path.abspath("smart_board/output")
    config.media_dir = out_dir
    config.pixel_width = 1920
    config.pixel_height = 1080
    config.frame_rate = 30
    config.verbosity = "WARNING"
    
    scene = HealthCheckScene()
    scene.render()
    print("Health check render finished successfully!")
