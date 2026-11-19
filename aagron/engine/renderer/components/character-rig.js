/**
 * Reusable 2D Cartoon Character Rig
 * Supports:
 * - Natural breathing & idle eye blinking
 * - Articulated jaw / mouth shapes (speaking, eating, chewing, smile)
 * - Articulated arm movements (eating food, holding props, pointing, gesturing)
 * - Multi-subject usage (student, teacher, scientist, doctor)
 */

function generateCharacterSvg(id = 'char_main', options = {}) {
  const skinColor = options.skinColor || '#f8c291';
  const hairColor = options.hairColor || '#2c3e50';
  const shirtColor = options.shirtColor || '#3498db';
  const x = options.x || 300;
  const y = options.y || 450;
  const scale = options.scale || 1.0;

  return `
    <g id="${id}" class="anim-character" transform="translate(${x}, ${y}) scale(${scale})">
      <!-- Shadow -->
      <ellipse cx="0" cy="380" rx="140" ry="24" fill="rgba(0,0,0,0.25)" filter="url(#softGlow)"/>

      <!-- Body / Torso -->
      <g id="${id}_body">
        <path d="M -70 200 C -70 140, -40 120, 0 120 C 40 120, 70 140, 70 200 L 80 370 C 80 380, -80 380, -80 370 Z" 
              fill="${shirtColor}" stroke="#1e293b" stroke-width="4"/>
        <!-- Collar -->
        <path d="M -30 120 L 0 160 L 30 120 Z" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>
        <path d="M -20 120 L 0 180 L 20 120" fill="none" stroke="#ef4444" stroke-width="3"/>
      </g>

      <!-- Left Arm (Resting / Gesturing) -->
      <g id="${id}_arm_left">
        <path d="M -70 145 C -110 190, -115 270, -85 330" fill="none" stroke="${shirtColor}" stroke-width="32" stroke-linecap="round"/>
        <circle cx="-85" cy="335" r="18" fill="${skinColor}" stroke="#1e293b" stroke-width="3"/>
      </g>

      <!-- Head & Neck -->
      <g id="${id}_head_group">
        <!-- Neck -->
        <rect x="-22" y="80" width="44" height="50" rx="8" fill="${skinColor}" stroke="#1e293b" stroke-width="3"/>
        
        <!-- Head Base -->
        <ellipse id="${id}_head" cx="0" cy="50" rx="75" ry="85" fill="${skinColor}" stroke="#1e293b" stroke-width="4"/>

        <!-- Hair Back / Top -->
        <path d="M -80 40 C -85 -30, -40 -60, 0 -60 C 45 -60, 85 -30, 80 40 C 65 -10, 40 -35, 0 -35 C -40 -35, -65 -10, -80 40 Z" 
              fill="${hairColor}"/>

        <!-- Ears -->
        <circle cx="-75" cy="50" r="16" fill="${skinColor}" stroke="#1e293b" stroke-width="3"/>
        <circle cx="75" cy="50" r="16" fill="${skinColor}" stroke="#1e293b" stroke-width="3"/>

        <!-- Eyes Group -->
        <g id="${id}_eyes">
          <!-- Left Eye -->
          <ellipse cx="-28" cy="35" rx="14" ry="18" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>
          <circle id="${id}_pupil_l" cx="-26" cy="35" r="7" fill="#1e293b"/>
          <circle cx="-23" cy="32" r="2.5" fill="#ffffff"/>
          <path id="${id}_eyelid_l" d="M -42 20 Q -28 20 -14 20" stroke="${skinColor}" stroke-width="0" fill="none"/>
          <!-- Eyebrow Left -->
          <path id="${id}_brow_l" d="M -42 12 Q -28 5 -14 12" fill="none" stroke="${hairColor}" stroke-width="4" stroke-linecap="round"/>

          <!-- Right Eye -->
          <ellipse cx="28" cy="35" rx="14" ry="18" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>
          <circle id="${id}_pupil_r" cx="30" cy="35" r="7" fill="#1e293b"/>
          <circle cx="33" cy="32" r="2.5" fill="#ffffff"/>
          <path id="${id}_eyelid_r" d="M 14 20 Q 28 20 42 20" stroke="${skinColor}" stroke-width="0" fill="none"/>
          <!-- Eyebrow Right -->
          <path id="${id}_brow_r" d="M 14 12 Q 28 5 42 12" fill="none" stroke="${hairColor}" stroke-width="4" stroke-linecap="round"/>
        </g>

        <!-- Nose -->
        <path d="M 0 42 Q 6 56 -2 60" fill="none" stroke="#d97706" stroke-width="3" stroke-linecap="round"/>

        <!-- Cheeks (Blushing) -->
        <circle cx="-42" cy="62" r="12" fill="#fca5a5" opacity="0.45"/>
        <circle cx="42" cy="62" r="12" fill="#fca5a5" opacity="0.45"/>

        <!-- Articulated Mouth / Jaw -->
        <g id="${id}_mouth_group" transform="translate(0, 85)">
          <!-- Mouth Smile / Neutral Path -->
          <path id="${id}_mouth_line" d="M -22 -6 Q 0 10 22 -6" fill="none" stroke="#991b1b" stroke-width="4" stroke-linecap="round"/>
          
          <!-- Mouth Open Cavity (Hidden by default, used for eating/speaking) -->
          <g id="${id}_mouth_open" opacity="0" transform="scale(0.8)">
            <path d="M -26 -10 Q 0 -14 26 -10 C 28 14, -28 14, -26 -10 Z" fill="#7f1d1d" stroke="#450a0a" stroke-width="2"/>
            <!-- Teeth Top -->
            <path d="M -18 -10 L -18 -4 L 18 -4 L 18 -10 Z" fill="#ffffff"/>
            <!-- Tongue -->
            <ellipse cx="0" cy="6" rx="14" ry="6" fill="#f87171"/>
          </g>
        </g>
      </g>

      <!-- Right Arm (Active: holds food, brings to mouth) -->
      <g id="${id}_arm_right" transform-origin="70 145">
        <!-- Upper Arm -->
        <path id="${id}_arm_segment" d="M 70 145 Q 120 210 135 270" fill="none" stroke="${shirtColor}" stroke-width="32" stroke-linecap="round"/>
        <!-- Hand -->
        <g id="${id}_hand" transform="translate(135, 270)">
          <circle cx="0" cy="0" r="18" fill="${skinColor}" stroke="#1e293b" stroke-width="3"/>
          
          <!-- Food Prop: Crispy Red Apple -->
          <g id="${id}_food_prop" transform="translate(10, -5)">
            <ellipse cx="0" cy="0" rx="20" ry="22" fill="#dc2626"/>
            <!-- Apple shine -->
            <ellipse cx="-6" cy="-8" rx="6" ry="10" fill="#f87171" opacity="0.6"/>
            <!-- Stem and Leaf -->
            <path d="M 0 -22 Q 4 -32 10 -36" fill="none" stroke="#78350f" stroke-width="3"/>
            <path d="M 4 -30 Q 14 -38 18 -30 Q 12 -24 4 -30" fill="#22c55e"/>
            <!-- Bite mark mask circle -->
            <circle id="${id}_apple_bite" cx="16" cy="-4" r="14" fill="#ffffff" opacity="0"/>
          </g>
        </g>
      </g>
    </g>
  `;
}

function generateCharacterScripts(id = 'char_main') {
  return `
    // Character Idle Breathing & Natural Blinking
    function initCharacterIdle_${id}() {
      // Natural eye blinking
      gsap.timeline({ repeat: -1, repeatDelay: 3.5 })
        .to('#${id}_eyelid_l, #${id}_eyelid_r', { strokeWidth: 16, duration: 0.1, yoyo: true, repeat: 1, ease: 'power1.inOut' });

      // Breathing idle
      gsap.to('#${id}_body', { y: -4, duration: 2.2, repeat: -1, yoyo: true, ease: 'sine.inOut' });
      gsap.to('#${id}_head_group', { y: -3, rotation: 1.5, transformOrigin: '0 120', duration: 2.5, repeat: -1, yoyo: true, ease: 'sine.inOut' });
    }

    // Action: Bring Food to Mouth, Bite, and Chew
    function animateCharacterEat_${id}(tl, startTime, duration = 3.5) {
      // 1. Arm lifts food to mouth
      tl.to('#${id}_arm_right', {
        rotation: -45,
        x: -45,
        y: -130,
        duration: 1.0,
        ease: 'power2.out'
      }, startTime);

      // 2. Head anticipates bite (mouth opens, eyebrows rise)
      tl.to('#${id}_mouth_line', { opacity: 0, duration: 0.2 }, startTime + 0.7);
      tl.to('#${id}_mouth_open', { opacity: 1, scale: 1.2, duration: 0.3, ease: 'back.out(2)' }, startTime + 0.7);
      tl.to('#${id}_brow_l, #${id}_brow_r', { y: -8, duration: 0.3 }, startTime + 0.7);

      // 3. Take bite (apple bite mark appears, sound cue trigger)
      tl.to('#${id}_apple_bite', { opacity: 1, duration: 0.05 }, startTime + 1.2);
      
      // 4. Arm moves back down
      tl.to('#${id}_arm_right', {
        rotation: 0,
        x: 0,
        y: 0,
        duration: 0.9,
        ease: 'power2.inOut'
      }, startTime + 1.4);

      // 5. Chewing motion (jaw oscillates up/down, cheeks expand)
      const chewTl = gsap.timeline();
      for (let i = 0; i < 4; i++) {
        chewTl.to('#${id}_head', { scaleY: 0.96, scaleX: 1.04, duration: 0.18, yoyo: true, repeat: 1, ease: 'sine.inOut' });
        chewTl.to('#${id}_mouth_open', { scaleY: 0.6, scaleX: 1.1, duration: 0.18, yoyo: true, repeat: 1, ease: 'sine.inOut' }, '<');
      }
      tl.add(chewTl, startTime + 1.4);

      // 6. Swallow (mouth closes to happy smile)
      tl.to('#${id}_mouth_open', { opacity: 0, duration: 0.2 }, startTime + 3.0);
      tl.to('#${id}_mouth_line', {
        opacity: 1,
        d: 'M -24 -2 Q 0 16 24 -2',
        duration: 0.3,
        ease: 'power2.out'
      }, startTime + 3.0);
      tl.to('#${id}_brow_l, #${id}_brow_r', { y: 0, duration: 0.3 }, startTime + 3.0);
    }
  `;
}

module.exports = {
  generateCharacterSvg,
  generateCharacterScripts
};
