/**
 * Reusable Cutaway & Cross-Section Viewer
 * Supports:
 * - Outer shell / skin layer with smooth cutaway reveal
 * - Internal layered cross-section with organ / component highlighting
 * - Dynamic SVG clipping masks and boundary contours
 */

function generateCutawaySvg(id = 'cutaway_main', options = {}) {
  const x = options.x || 850;
  const y = options.y || 120;
  const scale = options.scale || 1.0;

  return `
    <g id="${id}" class="anim-cutaway" transform="translate(${x}, ${y}) scale(${scale})">
      <!-- Outer Body Silhouette / Skin (Smoothly fades / slides into cutaway) -->
      <g id="${id}_skin_layer" opacity="0.85">
        <!-- Translucent Human Torso Outline -->
        <path d="M 120 40 C 90 20, 60 20, 30 50 C 10 70, 0 110, 0 160 L -10 260 C -15 320, -10 400, 0 520 C 15 650, 40 760, 60 820 L 260 820 C 280 760, 305 650, 320 520 C 330 400, 335 320, 330 260 L 320 160 C 320 110, 310 70, 290 50 C 260 20, 230 20, 200 40 Z" 
              fill="url(#skinCutawayGrad)" stroke="#64748b" stroke-width="3" stroke-dasharray="8 6"/>
        <text x="160" y="80" text-anchor="middle" fill="#94a3b8" font-size="16" font-weight="600" letter-spacing="2">CORONAL SECTION</text>
      </g>

      <!-- Gradient Defs for Cutaway -->
      <defs>
        <linearGradient id="skinCutawayGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#1e293b" stop-opacity="0.7"/>
          <stop offset="100%" stop-color="#0f172a" stop-opacity="0.95"/>
        </linearGradient>
        <radialGradient id="acidGrad" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#a3e635" stop-opacity="0.8"/>
          <stop offset="100%" stop-color="#65a30d" stop-opacity="0.4"/>
        </radialGradient>
      </defs>

      <!-- Internal Digestive System Cross-Section Layer -->
      <g id="${id}_organs_layer">
        <!-- 1. Oral Cavity & Pharynx -->
        <g id="${id}_mouth_pharynx">
          <path d="M 120 100 C 140 100, 160 115, 160 140 L 160 180" fill="none" stroke="#f43f5e" stroke-width="26" stroke-linecap="round"/>
        </g>

        <!-- 2. Oesophagus Tube (Segmented for peristalsis contraction) -->
        <g id="${id}_oesophagus">
          <!-- Guide Path for Peristalsis & Bolus Movement -->
          <path id="${id}_oesophagus_path" d="M 160 180 C 160 240, 155 310, 150 370" fill="none" stroke="#fb7185" stroke-width="24" stroke-linecap="round"/>
          <path d="M 160 180 C 160 240, 155 310, 150 370" fill="none" stroke="#fda4af" stroke-width="12" stroke-linecap="round"/>
        </g>

        <!-- 3. Stomach Organ with Muscular Rugae & Churning Gastric Cavity -->
        <g id="${id}_stomach_group" transform-origin="150 430">
          <!-- Outer Muscular Layer (Contracts rhythmically) -->
          <path id="${id}_stomach_wall" 
                d="M 150 370 C 110 375, 70 410, 75 470 C 80 530, 140 550, 200 530 C 235 520, 250 470, 220 440 C 190 410, 165 410, 150 370 Z" 
                fill="#f43f5e" stroke="#be123c" stroke-width="5"/>
          
          <!-- Gastric Fluid / Acid Pool with Churning Waves -->
          <path id="${id}_gastric_juice" 
                d="M 85 470 Q 135 485 185 470 C 195 510, 140 535, 95 505 Z" 
                fill="url(#acidGrad)" opacity="0.85"/>

          <!-- Dissolving Food Particles inside Stomach -->
          <g id="${id}_stomach_particles">
            <circle cx="120" cy="480" r="6" fill="#fbbf24"/>
            <circle cx="145" cy="495" r="5" fill="#f59e0b"/>
            <circle cx="165" cy="485" r="4.5" fill="#d97706"/>
          </g>
        </g>

        <!-- 4. Duodenum & Small Intestinal Coils -->
        <g id="${id}_small_intestine">
          <path id="${id}_small_intestine_path" 
                d="M 220 450 C 250 470, 240 520, 210 540 C 170 560, 110 560, 110 600 C 110 640, 210 630, 210 670 C 210 700, 140 710, 150 740" 
                fill="none" stroke="#fb923c" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M 220 450 C 250 470, 240 520, 210 540 C 170 560, 110 560, 110 600 C 110 640, 210 630, 210 670 C 210 700, 140 710, 150 740" 
                fill="none" stroke="#fdba74" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
        </g>

        <!-- 5. Large Intestine (Colon Framework) -->
        <g id="${id}_large_intestine" opacity="0.6">
          <path d="M 70 700 L 70 520 C 70 500, 100 480, 140 480 L 250 480 C 280 480, 290 510, 290 530 L 290 730" 
                fill="none" stroke="#a855f7" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="16 10"/>
        </g>

        <!-- Moving Bolus / Food Mass -->
        <g id="${id}_bolus" transform="translate(160, 180)" opacity="0">
          <circle cx="0" cy="0" r="14" fill="#f59e0b" filter="url(#softGlow)"/>
          <circle cx="3" cy="-3" r="10" fill="#fbbf24"/>
          <circle cx="-2" cy="4" r="3" fill="#d97706"/>
        </g>
      </g>
    </g>
  `;
}

function generateCutawayScripts(id = 'cutaway_main') {
  return `
    // Cutaway Reveal Animation: Fades outer silhouette to reveal internal anatomical cross-section
    function animateCutawayReveal_${id}(tl, startTime, duration = 2.0) {
      tl.to('#${id}_skin_layer', {
        opacity: 0.25,
        duration: duration,
        ease: 'power2.inOut'
      }, startTime);

      tl.fromTo('#${id}_organs_layer', {
        opacity: 0,
        scale: 0.95,
        transformOrigin: '160 400'
      }, {
        opacity: 1,
        scale: 1.0,
        duration: duration,
        ease: 'power2.out'
      }, startTime + 0.3);
    }
  `;
}

module.exports = {
  generateCutawaySvg,
  generateCutawayScripts
};
