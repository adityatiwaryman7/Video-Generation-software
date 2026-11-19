/**
 * Reusable Microscopic Internal Mechanism Component
 * Demonstrates:
 * - Microscopic cellular / structural zoom views (Villi, Capillaries, Epithelial cells)
 * - Micro-villi undulating finger-like projections
 * - Active absorption / diffusion: nutrient molecules crossing cell membranes into blood vessels
 */

function generateMicroMechanismSvg(id = 'micro_villi', options = {}) {
  const x = options.x || 1500;
  const y = options.y || 200;
  const scale = options.scale || 1.0;

  return `
    <g id="${id}" class="anim-micro-view" transform="translate(${x}, ${y}) scale(${scale})" opacity="0">
      <!-- Microscopic Viewport Container Frame -->
      <rect x="-300" y="-180" width="600" height="380" rx="24" fill="#090d1a" stroke="#06b6d4" stroke-width="4" filter="url(#softGlow)"/>
      <text x="0" y="-140" text-anchor="middle" fill="#38bdf8" font-size="18" font-weight="700" letter-spacing="2">MICROSCOPIC CROSS-SECTION (500x ZOOM)</text>
      <text x="0" y="-115" text-anchor="middle" fill="#94a3b8" font-size="14">Intestinal Villi &amp; Capillary Absorption</text>

      <!-- Intestinal Lumen Cavity (Top area where digested chyme flows) -->
      <path d="M -280 -90 L 280 -90" stroke="#334155" stroke-width="2" stroke-dasharray="6 6"/>
      <text x="-260" y="-70" fill="#cbd5e1" font-size="12" font-style="italic">Intestinal Lumen (Nutrient Pool)</text>

      <!-- 3 Finger-like Villi Projections -->
      <!-- Villus 1 (Left) -->
      <path id="${id}_villus_1" d="M -200 160 C -200 40, -220 -40, -180 -40 C -140 -40, -150 40, -150 160" 
            fill="#f43f5e" stroke="#e11d48" stroke-width="3" opacity="0.9"/>
      <!-- Villus 2 (Center - Main Focal Point) -->
      <path id="${id}_villus_2" d="M -80 160 C -80 20, -100 -50, -40 -50 C 20 -50, 0 20, 0 160" 
            fill="#f43f5e" stroke="#e11d48" stroke-width="4" opacity="0.95"/>
      <!-- Villus 3 (Right) -->
      <path id="${id}_villus_3" d="M 70 160 C 70 40, 50 -40, 90 -40 C 130 -40, 120 40, 120 160" 
            fill="#f43f5e" stroke="#e11d48" stroke-width="3" opacity="0.9"/>

      <!-- Capillary Loops inside Center Villus (Bloodstream) -->
      <g id="${id}_capillaries">
        <!-- Arteriole (Oxygenated Red) -->
        <path d="M -60 160 C -60 30, -70 -20, -40 -20" fill="none" stroke="#ef4444" stroke-width="6" stroke-linecap="round"/>
        <!-- Venule / Capillary Loop (Blue returning) -->
        <path d="M -40 -20 C -10 -20, -20 30, -20 160" fill="none" stroke="#3b82f6" stroke-width="6" stroke-linecap="round"/>
        <!-- Capillary Bed Mesh -->
        <line x1="-55" y1="20" x2="-25" y2="20" stroke="#a855f7" stroke-width="4"/>
        <line x1="-50" y1="60" x2="-30" y2="60" stroke="#a855f7" stroke-width="4"/>
        <line x1="-52" y1="100" x2="-28" y2="100" stroke="#a855f7" stroke-width="4"/>
      </g>

      <!-- Bloodstream Red Blood Cells Flowing Up and Down inside Capillary -->
      <g id="${id}_rbc_flow">
        <circle id="${id}_rbc1" cx="-58" cy="120" r="4.5" fill="#f87171"/>
        <circle id="${id}_rbc2" cx="-55" cy="50" r="4.5" fill="#f87171"/>
        <circle id="${id}_rbc3" cx="-22" cy="70" r="4.5" fill="#60a5fa"/>
        <circle id="${id}_rbc4" cx="-20" cy="140" r="4.5" fill="#60a5fa"/>
      </g>

      <!-- Nutrient Molecules (Glucose & Amino Acids) Diffusing Across Wall -->
      <g id="${id}_nutrients">
        <circle id="${id}_nut1" cx="-70" cy="-70" r="5" fill="#fbbf24" filter="url(#softGlow)"/>
        <circle id="${id}_nut2" cx="-40" cy="-65" r="5.5" fill="#34d399" filter="url(#softGlow)"/>
        <circle id="${id}_nut3" cx="-10" cy="-75" r="4.5" fill="#fbbf24" filter="url(#softGlow)"/>
        <circle id="${id}_nut4" cx="40" cy="-60" r="5" fill="#34d399" filter="url(#softGlow)"/>
      </g>

      <!-- Epithelial Membrane Label -->
      <text x="-40" y="175" text-anchor="middle" fill="#f87171" font-size="13" font-weight="600">Capillary Blood Flow</text>
    </g>
  `;
}

function generateMicroMechanismScripts(id = 'micro_villi') {
  return `
    // Microscopic Zoom & Active Nutrient Diffusion Animation
    function animateMicroAbsorption_${id}(tl, startTime, duration = 6.0) {
      const microGroup = document.querySelector('#${id}');
      if (!microGroup) return;

      // 1. Reveal Microscopic Viewport
      tl.to(microGroup, {
        opacity: 1,
        duration: 1.0,
        ease: 'power2.out'
      }, startTime);

      // 2. Villi undulating gently in intestinal flow
      tl.to('#${id}_villus_1, #${id}_villus_2, #${id}_villus_3', {
        rotation: 3,
        transformOrigin: 'bottom center',
        duration: 1.2,
        repeat: Math.floor(duration / 1.2),
        yoyo: true,
        ease: 'sine.inOut'
      }, startTime);

      // 3. Red blood cells continuous circulation through capillary loop
      tl.to('#${id}_rbc1', { cy: 30, duration: 1.5, repeat: 3, ease: 'linear' }, startTime);
      tl.to('#${id}_rbc2', { cy: -15, duration: 1.5, repeat: 3, ease: 'linear' }, startTime);
      tl.to('#${id}_rbc3', { cy: 150, duration: 1.5, repeat: 3, ease: 'linear' }, startTime);
      tl.to('#${id}_rbc4', { cy: 160, duration: 1.5, repeat: 3, ease: 'linear' }, startTime);

      // 4. Nutrient molecules migrate toward villus tip, permeate wall, and enter capillary
      tl.to('#${id}_nut1', {
        x: 15,
        y: 40,
        scale: 0.8,
        duration: 2.5,
        ease: 'power1.inOut'
      }, startTime + 0.8);

      tl.to('#${id}_nut2', {
        x: 0,
        y: 50,
        scale: 0.8,
        duration: 2.2,
        ease: 'power1.inOut'
      }, startTime + 1.2);

      tl.to('#${id}_nut3', {
        x: -25,
        y: 55,
        scale: 0.8,
        duration: 2.8,
        ease: 'power1.inOut'
      }, startTime + 1.5);

      // Nutrients swept into bloodstream
      tl.to('#${id}_nut1, #${id}_nut2, #${id}_nut3', {
        y: '+=80',
        opacity: 0.2,
        duration: 1.5,
        ease: 'power2.in'
      }, startTime + 3.8);
    }
  `;
}

module.exports = {
  generateMicroMechanismSvg,
  generateMicroMechanismScripts
};
