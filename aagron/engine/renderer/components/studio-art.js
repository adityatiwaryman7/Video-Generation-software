/**
 * AAGRON STUDIO-GRADE 2D ILLUSTRATION & ANIMATION RIG
 * Standard: Modern YouTube Explainer (Kurzgesagt / TED-Ed / Vox aesthetic)
 * Features:
 * - Multi-layer cel-shaded cartoon character with natural facial proportions & articulated hand grip
 * - Volumetric anatomical cutaway with muscular striations, gastric rugae, and bubbling acid pool
 * - True peristaltic wave deformation with muscular constriction rings
 * - 500x Microscopic villi with brush borders, biconcave erythrocytes, and active molecular diffusion
 */

function generateStudioGradientsAndFilters() {
  return `
    <defs>
      <!-- Glow Filters -->
      <filter id="studioGlow" x="-50%" y="-50%" width="200%" height="200%">
        <feGaussianBlur in="SourceGraphic" stdDeviation="6" result="blur1"/>
        <feGaussianBlur in="SourceGraphic" stdDeviation="14" result="blur2"/>
        <feMerge>
          <feMergeNode in="blur2"/>
          <feMergeNode in="blur1"/>
          <feMergeNode in="SourceGraphic"/>
        </feMerge>
      </filter>

      <filter id="softShadow" x="-20%" y="-20%" width="140%" height="140%">
        <feDropShadow dx="0" dy="12" stdDeviation="16" flood-color="#000000" flood-opacity="0.45"/>
      </filter>

      <filter id="hologramRim" x="-30%" y="-30%" width="160%" height="160%">
        <feGaussianBlur in="SourceGraphic" stdDeviation="4" result="blur"/>
        <feColorMatrix type="matrix" values="0 0 0 0 0.22  0 0 0 0 0.74  0 0 0 0 0.97  0 0 0 1 0"/>
        <feMerge>
          <feMergeNode/>
          <feMergeNode in="SourceGraphic"/>
        </feMerge>
      </filter>

      <!-- Character Shading Gradients -->
      <linearGradient id="charSkinGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#ffd3b6"/>
        <stop offset="70%" stop-color="#fca378"/>
        <stop offset="100%" stop-color="#e28458"/>
      </linearGradient>

      <linearGradient id="charHairGrad" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#334155"/>
        <stop offset="60%" stop-color="#1e293b"/>
        <stop offset="100%" stop-color="#0f172a"/>
      </linearGradient>

      <linearGradient id="charJacketGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#0284c7"/>
        <stop offset="50%" stop-color="#0369a1"/>
        <stop offset="100%" stop-color="#075985"/>
      </linearGradient>

      <!-- Apple Gradients -->
      <radialGradient id="appleSkin" cx="35%" cy="30%" r="65%">
        <stop offset="0%" stop-color="#f87171"/>
        <stop offset="35%" stop-color="#ef4444"/>
        <stop offset="85%" stop-color="#b91c1c"/>
        <stop offset="100%" stop-color="#7f1d1d"/>
      </radialGradient>

      <linearGradient id="applePulp" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#fef9c3"/>
        <stop offset="100%" stop-color="#fef08a"/>
      </linearGradient>

      <!-- Stomach Volumetric Gradients -->
      <radialGradient id="stomachGrad" cx="40%" cy="35%" r="70%">
        <stop offset="0%" stop-color="#fb7185"/>
        <stop offset="60%" stop-color="#f43f5e"/>
        <stop offset="90%" stop-color="#e11d48"/>
        <stop offset="100%" stop-color="#9f1239"/>
      </radialGradient>

      <linearGradient id="acidLumenGrad" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#bef264" stop-opacity="0.9"/>
        <stop offset="40%" stop-color="#a3e635" stop-opacity="0.75"/>
        <stop offset="100%" stop-color="#4d7c0f" stop-opacity="0.95"/>
      </linearGradient>

      <!-- Villi Capillary Gradients -->
      <linearGradient id="villusTissueGrad" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#fda4af" stop-opacity="0.95"/>
        <stop offset="30%" stop-color="#f43f5e" stop-opacity="0.9"/>
        <stop offset="70%" stop-color="#e11d48" stop-opacity="0.9"/>
        <stop offset="100%" stop-color="#fda4af" stop-opacity="0.95"/>
      </linearGradient>

      <linearGradient id="arterioleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#f87171"/>
        <stop offset="50%" stop-color="#ef4444"/>
        <stop offset="100%" stop-color="#b91c1c"/>
      </linearGradient>

      <linearGradient id="venuleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#60a5fa"/>
        <stop offset="50%" stop-color="#3b82f6"/>
        <stop offset="100%" stop-color="#1d4ed8"/>
      </linearGradient>

      <!-- Nutrient Glow Gradients -->
      <radialGradient id="glucoseGrad" cx="35%" cy="35%" r="65%">
        <stop offset="0%" stop-color="#fef08a"/>
        <stop offset="40%" stop-color="#facc15"/>
        <stop offset="100%" stop-color="#ca8a04"/>
      </radialGradient>

      <radialGradient id="aminoGrad" cx="35%" cy="35%" r="65%">
        <stop offset="0%" stop-color="#a7f3d0"/>
        <stop offset="40%" stop-color="#34d399"/>
        <stop offset="100%" stop-color="#059669"/>
      </radialGradient>
    </defs>
  `;
}

function generateStudioCharacterSvg(id = 'studio_char', options = {}) {
  const x = options.x || 360;
  const y = options.y || 430;
  const scale = options.scale || 1.1;

  return `
    <g id="${id}" class="studio-character" transform="translate(${x}, ${y}) scale(${scale})" filter="url(#softShadow)">
      <!-- Soft Ground Ambient Occlusion -->
      <ellipse cx="0" cy="400" rx="160" ry="28" fill="rgba(0,0,0,0.4)" filter="url(#studioGlow)"/>

      <!-- Body / Jacket with Dynamic Folds -->
      <g id="${id}_body">
        <path d="M -85 210 C -85 130, -50 110, 0 110 C 50 110, 85 130, 85 210 L 95 390 C 95 405, -95 405, -95 390 Z" 
              fill="url(#charJacketGrad)" stroke="#0c4a6e" stroke-width="4"/>
        <!-- Inner Shirt / Tie -->
        <path d="M -35 110 L 0 165 L 35 110 Z" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
        <path d="M -18 110 L 0 200 L 18 110" fill="#f43f5e" stroke="#be123c" stroke-width="2"/>
        <!-- Jacket Zipper / Seam Line -->
        <path d="M 0 165 L 0 395" stroke="#0284c7" stroke-width="3" stroke-dasharray="4 2"/>
        <!-- Pocket Accents -->
        <path d="M -65 280 L -30 280" stroke="#075985" stroke-width="4" stroke-linecap="round"/>
        <path d="M 30 280 L 65 280" stroke="#075985" stroke-width="4" stroke-linecap="round"/>
      </g>

      <!-- Left Arm (Gesturing / Resting) -->
      <g id="${id}_arm_left">
        <path d="M -80 145 C -125 190, -135 280, -95 345" fill="none" stroke="url(#charJacketGrad)" stroke-width="36" stroke-linecap="round"/>
        <!-- Hand with Articulated Thumb -->
        <g transform="translate(-95, 350)">
          <circle cx="0" cy="0" r="19" fill="url(#charSkinGrad)" stroke="#c2410c" stroke-width="2"/>
          <path d="M 12 -6 C 22 -3, 22 10, 10 12" fill="none" stroke="#c2410c" stroke-width="3" stroke-linecap="round"/>
        </g>
      </g>

      <!-- Head Group -->
      <g id="${id}_head_group">
        <!-- Neck with Shadow -->
        <rect x="-24" y="70" width="48" height="55" rx="10" fill="#e28458"/>
        <rect x="-22" y="70" width="44" height="52" rx="10" fill="url(#charSkinGrad)"/>
        
        <!-- Head Base -->
        <ellipse id="${id}_head" cx="0" cy="35" rx="82" ry="92" fill="url(#charSkinGrad)" stroke="#c2410c" stroke-width="3"/>

        <!-- Hair Back & Volume -->
        <path d="M -90 20 C -98 -50, -45 -85, 0 -85 C 45 -85, 98 -50, 90 20 C 75 -35, 45 -65, 0 -65 C -45 -65, -75 -35, -90 20 Z" 
              fill="url(#charHairGrad)"/>
        <!-- Hair Fringe & Stylized Locks -->
        <path d="M -85 0 C -70 -50, -30 -65, 0 -55 C 25 -45, 60 -55, 80 -15 C 60 -25, 40 -20, 25 -10 C 10 0, -10 -5, -30 15 C -45 5, -65 10, -85 0 Z" 
              fill="url(#charHairGrad)"/>
        <!-- Specular Hair Highlight -->
        <path d="M -45 -60 C -15 -72, 25 -72, 50 -55" fill="none" stroke="#64748b" stroke-width="3" stroke-linecap="round" opacity="0.6"/>

        <!-- Ears with Concha Detail -->
        <g transform="translate(-82, 35)">
          <circle cx="0" cy="0" r="17" fill="url(#charSkinGrad)" stroke="#c2410c" stroke-width="2"/>
          <path d="M 4 -6 C -4 -4, -4 6, 2 8" fill="none" stroke="#ea580c" stroke-width="2.5" stroke-linecap="round"/>
        </g>
        <g transform="translate(82, 35)">
          <circle cx="0" cy="0" r="17" fill="url(#charSkinGrad)" stroke="#c2410c" stroke-width="2"/>
          <path d="M -4 -6 C 4 -4, 4 6, -2 8" fill="none" stroke="#ea580c" stroke-width="2.5" stroke-linecap="round"/>
        </g>

        <!-- Expressive Eyes with Specular Sparkles -->
        <g id="${id}_eyes">
          <!-- Left Eye -->
          <ellipse cx="-30" cy="22" rx="16" ry="21" fill="#ffffff" stroke="#1e293b" stroke-width="2.5"/>
          <circle id="${id}_iris_l" cx="-28" cy="22" r="10" fill="#0284c7"/>
          <circle id="${id}_pupil_l" cx="-28" cy="22" r="6" fill="#0f172a"/>
          <!-- Primary & Secondary Sparkles -->
          <circle cx="-25" cy="18" r="3.5" fill="#ffffff"/>
          <circle cx="-31" cy="25" r="1.8" fill="#ffffff"/>
          <path id="${id}_eyelid_l" d="M -46 2 Q -30 2 -14 2" stroke="#ea580c" stroke-width="0" fill="none"/>
          <!-- Eyebrow Left -->
          <path id="${id}_brow_l" d="M -46 0 Q -30 -10 -14 -2" fill="none" stroke="#1e293b" stroke-width="5" stroke-linecap="round"/>

          <!-- Right Eye -->
          <ellipse cx="30" cy="22" rx="16" ry="21" fill="#ffffff" stroke="#1e293b" stroke-width="2.5"/>
          <circle id="${id}_iris_r" cx="32" cy="22" r="10" fill="#0284c7"/>
          <circle id="${id}_pupil_r" cx="32" cy="22" r="6" fill="#0f172a"/>
          <!-- Primary & Secondary Sparkles -->
          <circle cx="35" cy="18" r="3.5" fill="#ffffff"/>
          <circle cx="29" cy="25" r="1.8" fill="#ffffff"/>
          <path id="${id}_eyelid_r" d="M 14 2 Q 30 2 46 2" stroke="#ea580c" stroke-width="0" fill="none"/>
          <!-- Eyebrow Right -->
          <path id="${id}_brow_r" d="M 14 -2 Q 30 -10 46 0" fill="none" stroke="#1e293b" stroke-width="5" stroke-linecap="round"/>
        </g>

        <!-- Nose -->
        <path d="M 0 30 Q 8 44 -2 48" fill="none" stroke="#ea580c" stroke-width="3.5" stroke-linecap="round"/>

        <!-- Cheek Rosy Blushes with Soft Blur -->
        <circle cx="-45" cy="52" r="14" fill="#fb7185" opacity="0.4" filter="url(#softGlow)"/>
        <circle cx="45" cy="52" r="14" fill="#fb7185" opacity="0.4" filter="url(#softGlow)"/>

        <!-- Articulated Mouth / Jaw Mechanism -->
        <g id="${id}_mouth_group" transform="translate(0, 75)">
          <!-- Closed / Smile Line -->
          <path id="${id}_mouth_line" d="M -26 -6 Q 0 14 26 -6" fill="none" stroke="#991b1b" stroke-width="4.5" stroke-linecap="round"/>
          
          <!-- Mouth Open Cavity (Chewing & Speaking) -->
          <g id="${id}_mouth_open" opacity="0" transform="scale(0.8)">
            <path d="M -30 -12 Q 0 -16 30 -12 C 34 20, -34 20, -30 -12 Z" fill="#881337" stroke="#4c0519" stroke-width="2.5"/>
            <!-- Pearly White Teeth Row -->
            <path d="M -22 -12 Q 0 -14 22 -12 L 20 -4 Q 0 -6 -20 -4 Z" fill="#ffffff"/>
            <!-- Glossy Tongue -->
            <ellipse cx="0" cy="8" rx="16" ry="8" fill="#fb7185"/>
          </g>
        </g>
      </g>

      <!-- Right Arm (Articulated Eating Rig) -->
      <g id="${id}_arm_right" transform-origin="80 145">
        <path id="${id}_arm_path" d="M 80 145 Q 135 220 150 280" fill="none" stroke="url(#charJacketGrad)" stroke-width="36" stroke-linecap="round"/>
        <!-- Hand Holding Apple -->
        <g id="${id}_hand" transform="translate(150, 280)">
          <!-- Hand Grip -->
          <circle cx="0" cy="0" r="20" fill="url(#charSkinGrad)" stroke="#c2410c" stroke-width="2.5"/>
          <!-- Fingers Wrapping Food -->
          <path d="M -12 -10 C -6 -16, 8 -16, 14 -8" fill="none" stroke="#ea580c" stroke-width="4" stroke-linecap="round"/>
          <path d="M -8 4 C -2 0, 12 0, 16 6" fill="none" stroke="#ea580c" stroke-width="4" stroke-linecap="round"/>

          <!-- High-End Red Apple with Shading, Stem & Leaf -->
          <g id="${id}_apple_prop" transform="translate(18, -10)">
            <!-- Apple Body -->
            <path d="M 0 -24 C -22 -24, -28 6, -18 24 C -8 38, 8 38, 18 24 C 28 6, 22 -24, 0 -24 Z" 
                  fill="url(#appleSkin)" stroke="#7f1d1d" stroke-width="2.5" filter="url(#softShadow)"/>
            <!-- Specular Highlight Curve -->
            <path d="M -12 -12 C -18 0, -14 12, -8 18" fill="none" stroke="#fca5a5" stroke-width="3.5" stroke-linecap="round" opacity="0.75"/>
            <!-- Wooden Stem -->
            <path d="M 0 -22 C 2 -34, 10 -40, 14 -42" fill="none" stroke="#78350f" stroke-width="3.5" stroke-linecap="round"/>
            <!-- Fresh Green Leaf with Vein -->
            <path d="M 6 -32 C 18 -42, 28 -34, 26 -26 C 24 -18, 14 -20, 6 -32 Z" fill="#22c55e" stroke="#15803d" stroke-width="1.5"/>
            <path d="M 8 -30 L 22 -28" stroke="#166534" stroke-width="1"/>
            
            <!-- Crisp Bitten Section (Reveals yellow pulp & seed) -->
            <g id="${id}_apple_bite_mark" opacity="0">
              <path d="M 12 -12 C 4 -12, 0 0, 4 12 C 10 20, 24 16, 22 2 C 20 -10, 18 -12, 12 -12 Z" fill="url(#applePulp)" stroke="#d97706" stroke-width="1.5"/>
              <!-- Tiny Apple Seed -->
              <ellipse cx="8" cy="2" rx="2" ry="3.5" fill="#451a03" transform="rotate(20 8 2)"/>
            </g>
          </g>
        </g>
      </g>
    </g>
  `;
}

function generateStudioCutawaySvg(id = 'studio_cutaway', options = {}) {
  const x = options.x || 930;
  const y = options.y || 110;
  const scale = options.scale || 1.05;

  return `
    <g id="${id}" class="studio-cutaway" transform="translate(${x}, ${y}) scale(${scale})" filter="url(#softShadow)">
      <!-- Outer Holographic Torso Silhouette (Translucent Cel-Shaded) -->
      <g id="${id}_torso_shell" opacity="0.85">
        <path d="M 130 30 C 95 10, 55 15, 25 50 C 5 75, -5 120, -5 180 L -15 280 C -20 350, -15 440, -5 560 C 15 700, 45 800, 70 850 L 270 850 C 295 800, 325 700, 345 560 C 355 440, 360 350, 355 280 L 345 180 C 345 120, 335 75, 315 50 C 285 15, 245 10, 210 30 Z" 
              fill="#091326" fill-opacity="0.8" stroke="#38bdf8" stroke-width="2.5" stroke-dasharray="10 8" filter="url(#hologramRim)"/>
        <text x="170" y="70" text-anchor="middle" fill="#38bdf8" font-size="14" font-weight="700" letter-spacing="3" opacity="0.9">CORONAL SECTION (ANATOMICAL CUTAWAY)</text>
      </g>

      <!-- Anatomical Digestive System -->
      <g id="${id}_anatomy_layer">
        <!-- 1. Oral Cavity, Epiglottis & Upper Pharynx -->
        <g id="${id}_oral_pharynx">
          <path d="M 130 95 C 155 95, 175 110, 175 135 L 175 175" fill="none" stroke="#f43f5e" stroke-width="28" stroke-linecap="round"/>
          <path d="M 130 95 C 155 95, 175 110, 175 135 L 175 175" fill="none" stroke="#fda4af" stroke-width="14" stroke-linecap="round"/>
        </g>

        <!-- 2. Oesophagus with Muscular Rings & Guide Path -->
        <g id="${id}_oesophagus_group">
          <!-- Guide Path for Bolus Travel -->
          <path id="${id}_oesophagus_guide" d="M 175 175 C 175 235, 168 305, 160 375" fill="none" stroke="none"/>
          
          <!-- Outer Muscular Layer (Adventitia & Circular Muscles) -->
          <path id="${id}_oesophagus_wall_outer" d="M 175 175 C 175 235, 168 305, 160 375" fill="none" stroke="#e11d48" stroke-width="26" stroke-linecap="round"/>
          <!-- Inner Mucosal Lumen -->
          <path id="${id}_oesophagus_lumen" d="M 175 175 C 175 235, 168 305, 160 375" fill="none" stroke="#fda4af" stroke-width="14" stroke-linecap="round"/>
          
          <!-- Muscular Peristaltic Contraction Rings (Animate radially) -->
          <ellipse id="${id}_ring_1" cx="174" cy="210" rx="15" ry="5" fill="none" stroke="#9f1239" stroke-width="3" opacity="0.5"/>
          <ellipse id="${id}_ring_2" cx="171" cy="260" rx="15" ry="5" fill="none" stroke="#9f1239" stroke-width="3" opacity="0.5"/>
          <ellipse id="${id}_ring_3" cx="167" cy="310" rx="15" ry="5" fill="none" stroke="#9f1239" stroke-width="3" opacity="0.5"/>
          <ellipse id="${id}_ring_4" cx="162" cy="355" rx="15" ry="5" fill="none" stroke="#9f1239" stroke-width="3" opacity="0.5"/>
        </g>

        <!-- 3. Volumetric J-Shaped Stomach with Rugae & Acid Pool -->
        <g id="${id}_stomach_group" transform-origin="160 440">
          <!-- Muscular Stomach Wall (Contracts during churning) -->
          <path id="${id}_stomach_body" 
                d="M 160 375 C 115 380, 70 415, 75 480 C 80 545, 145 570, 215 545 C 255 530, 275 475, 240 440 C 205 405, 175 410, 160 375 Z" 
                fill="url(#stomachGrad)" stroke="#881337" stroke-width="6" filter="url(#softShadow)"/>

          <!-- Internal Rugae (Mucosal Folds that flex) -->
          <g id="${id}_stomach_rugae" opacity="0.5" stroke="#9f1239" stroke-width="3.5" stroke-linecap="round" fill="none">
            <path d="M 95 440 C 95 470, 115 500, 125 530"/>
            <path d="M 125 430 C 130 465, 145 495, 160 535"/>
            <path d="M 165 425 C 175 455, 190 485, 205 520"/>
          </g>

          <!-- Churning Gastric Acid / Juice Pool with Wave Top -->
          <g id="${id}_acid_container">
            <path id="${id}_acid_liquid" 
                  d="M 85 475 Q 140 495 200 475 C 215 525, 150 555, 95 515 Z" 
                  fill="url(#acidLumenGrad)" opacity="0.9" filter="url(#studioGlow)"/>
            <!-- Surface Specular Light Ribbon -->
            <path id="${id}_acid_surface" d="M 88 476 Q 140 494 198 476" fill="none" stroke="#ecfccb" stroke-width="2.5" opacity="0.8"/>
          </g>

          <!-- Swirling Digested Food Particles in Acid -->
          <g id="${id}_chyme_particles">
            <circle cx="120" cy="485" r="7" fill="#fbbf24" filter="url(#studioGlow)"/>
            <circle cx="150" cy="505" r="6" fill="#f59e0b"/>
            <circle cx="170" cy="490" r="5" fill="#d97706"/>
            <circle cx="135" cy="520" r="4.5" fill="#fcd34d"/>
          </g>
        </g>

        <!-- 4. Coiled Small Intestine (Duodenum & Jejunum) -->
        <g id="${id}_small_intestine">
          <path id="${id}_si_path" 
                d="M 235 450 C 275 475, 265 535, 230 555 C 185 575, 115 575, 115 620 C 115 665, 230 650, 230 695 C 230 730, 150 740, 160 780" 
                fill="none" stroke="#ea580c" stroke-width="32" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M 235 450 C 275 475, 265 535, 230 555 C 185 575, 115 575, 115 620 C 115 665, 230 650, 230 695 C 230 730, 150 740, 160 780" 
                fill="none" stroke="#fed7aa" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
        </g>

        <!-- 5. Large Intestine Framework -->
        <g id="${id}_large_intestine" opacity="0.45">
          <path d="M 65 720 L 65 530 C 65 500, 100 480, 145 480 L 265 480 C 300 480, 310 510, 310 540 L 310 750" 
                fill="none" stroke="#9333ea" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="16 12"/>
        </g>

        <!-- Moving Bolus with Glowing Core -->
        <g id="${id}_bolus" transform="translate(175, 175)" opacity="0" filter="url(#studioGlow)">
          <ellipse cx="0" cy="0" rx="16" ry="14" fill="#f59e0b"/>
          <ellipse cx="4" cy="-3" rx="10" ry="8" fill="#fef08a"/>
          <circle cx="-3" cy="4" r="3" fill="#b45309"/>
        </g>
      </g>
    </g>
  `;
}

function generateStudioMicroSvg(id = 'studio_micro', options = {}) {
  const x = options.x || 1460;
  const y = options.y || 370;
  const scale = options.scale || 1.1;

  return `
    <g id="${id}" class="studio-micro-viewport" transform="translate(${x}, ${y}) scale(${scale})" opacity="0" filter="url(#softShadow)">
      <!-- High-Tech Microscopic Viewport HUD Frame -->
      <rect x="-310" y="-190" width="620" height="400" rx="28" fill="#060c18" stroke="#38bdf8" stroke-width="3.5" filter="url(#hologramRim)"/>
      
      <!-- Reticle Crosshairs & Scale Legend -->
      <circle cx="0" cy="0" r="160" fill="none" stroke="#1e293b" stroke-width="1.5" stroke-dasharray="6 6"/>
      <text x="0" y="-150" text-anchor="middle" fill="#38bdf8" font-size="16" font-weight="800" letter-spacing="3">500× MAGNIFICATION — INTESTINAL VILLI</text>
      <text x="0" y="-128" text-anchor="middle" fill="#94a3b8" font-size="13" font-weight="500">Active Diffusion into Capillary Network</text>
      <text x="260" y="-150" text-anchor="end" fill="#64748b" font-size="12" font-family="monospace">SCALE: 50 µm</text>

      <!-- Intestinal Lumen Fluid Pool -->
      <path d="M -290 -100 L 290 -100" stroke="#334155" stroke-width="2" stroke-dasharray="8 6"/>
      <text x="-270" y="-80" fill="#fef08a" font-size="12" font-style="italic" opacity="0.8">Lumen (Digested Nutrient Pool)</text>

      <!-- 3 Volumetric Villi Projections with Brush Borders -->
      <!-- Villus Left -->
      <g id="${id}_villus_l" transform-origin="-180 170">
        <path d="M -210 170 C -210 50, -230 -40, -180 -40 C -130 -40, -150 50, -150 170 Z" 
              fill="url(#villusTissueGrad)" stroke="#be123c" stroke-width="3" opacity="0.85"/>
      </g>

      <!-- Villus Right -->
      <g id="${id}_villus_r" transform-origin="100 170">
        <path d="M 60 170 C 60 50, 40 -40, 90 -40 C 140 -40, 130 50, 130 170 Z" 
              fill="url(#villusTissueGrad)" stroke="#be123c" stroke-width="3" opacity="0.85"/>
      </g>

      <!-- Center Main Focus Villus -->
      <g id="${id}_villus_center" transform-origin="-40 170">
        <!-- Epithelial Cellular Wall with Individual Brush Border Cilia -->
        <path d="M -90 170 C -90 30, -110 -55, -40 -55 C 30 -55, 10 30, 10 170 Z" 
              fill="url(#villusTissueGrad)" stroke="#9f1239" stroke-width="4"/>

        <!-- Microscopic Brush Border Fringe (Tiny Cilia Projections) -->
        <path d="M -90 170 C -90 30, -110 -55, -40 -55 C 30 -55, 10 30, 10 170" 
              fill="none" stroke="#fda4af" stroke-width="4" stroke-dasharray="3 3"/>

        <!-- Internal Capillary Network Loops -->
        <g id="${id}_capillary_network">
          <!-- Arteriole (Oxygenated Red) -->
          <path d="M -65 170 C -65 30, -75 -25, -40 -25" fill="none" stroke="url(#arterioleGrad)" stroke-width="8" stroke-linecap="round"/>
          <!-- Venule (Deoxygenated Blue) -->
          <path d="M -40 -25 C -5 -25, -15 30, -15 170" fill="none" stroke="url(#venuleGrad)" stroke-width="8" stroke-linecap="round"/>
          <!-- Capillary Micro-Mesh Connectors -->
          <line x1="-60" y1="20" x2="-20" y2="20" stroke="#c084fc" stroke-width="5" stroke-linecap="round"/>
          <line x1="-55" y1="65" x2="-25" y2="65" stroke="#c084fc" stroke-width="5" stroke-linecap="round"/>
          <line x1="-58" y1="110" x2="-22" y2="110" stroke="#c084fc" stroke-width="5" stroke-linecap="round"/>
        </g>

        <!-- Tumbling Biconcave Erythrocytes (Red Blood Cells) -->
        <g id="${id}_rbc_group">
          <!-- Flowing up arteriole -->
          <ellipse id="${id}_rbc1" cx="-64" cy="130" rx="5" ry="3.5" fill="#f87171" stroke="#991b1b" stroke-width="1"/>
          <ellipse id="${id}_rbc2" cx="-62" cy="55" rx="5" ry="3.5" fill="#f87171" stroke="#991b1b" stroke-width="1"/>
          <!-- Flowing down venule -->
          <ellipse id="${id}_rbc3" cx="-17" cy="80" rx="5" ry="3.5" fill="#60a5fa" stroke="#1e3a8a" stroke-width="1"/>
          <ellipse id="${id}_rbc4" cx="-16" cy="145" rx="5" ry="3.5" fill="#60a5fa" stroke="#1e3a8a" stroke-width="1"/>
        </g>
      </g>

      <!-- Nutrient Molecules Ready to Diffuse (Glowing Spheres) -->
      <g id="${id}_nutrients_cloud">
        <!-- Glucose Molecules (Golden Amber) -->
        <g id="${id}_gluc1" transform="translate(-75, -80)" filter="url(#studioGlow)">
          <circle cx="0" cy="0" r="7.5" fill="url(#glucoseGrad)"/>
          <circle cx="2" cy="-2" r="2.5" fill="#ffffff"/>
        </g>
        <g id="${id}_gluc2" transform="translate(-25, -85)" filter="url(#studioGlow)">
          <circle cx="0" cy="0" r="7" fill="url(#glucoseGrad)"/>
          <circle cx="2" cy="-2" r="2.2" fill="#ffffff"/>
        </g>

        <!-- Amino Acid Molecules (Emerald Teal) -->
        <g id="${id}_amino1" transform="translate(-50, -75)" filter="url(#studioGlow)">
          <circle cx="0" cy="0" r="7.5" fill="url(#aminoGrad)"/>
          <circle cx="2" cy="-2" r="2.5" fill="#ffffff"/>
        </g>
        <g id="${id}_amino2" transform="translate(15, -70)" filter="url(#studioGlow)">
          <circle cx="0" cy="0" r="6.5" fill="url(#aminoGrad)"/>
          <circle cx="2" cy="-2" r="2" fill="#ffffff"/>
        </g>
      </g>

      <!-- Legend Label at Bottom -->
      <text x="-40" y="188" text-anchor="middle" fill="#ef4444" font-size="13" font-weight="700">Capillary Blood Flow &amp; Nutrient Entry</text>
    </g>
  `;
}

module.exports = {
  generateStudioGradientsAndFilters,
  generateStudioCharacterSvg,
  generateStudioCutawaySvg,
  generateStudioMicroSvg
};
