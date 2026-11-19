/**
 * AAGRON STUDIO ANIMATION CONTROLLER
 * Applies Disney / Pixar 12 Principles of Animation:
 * - Squash & Stretch, Anticipation, Staging, Secondary Action, Follow Through
 */

function generateStudioScripts(charId = 'student_char', cutawayId = 'anatomy_cutaway', microId = 'villi_micro') {
  return `
    // 1. Studio Character Idle (Breathing, Specular Blinks & Gaze Tracking)
    function initCharacterIdle_${charId}() {
      // Natural organic blinking
      gsap.timeline({ repeat: -1, repeatDelay: 3.2 })
        .to('#${charId}_eyelid_l, #${charId}_eyelid_r', { strokeWidth: 22, duration: 0.1, yoyo: true, repeat: 1, ease: 'power2.inOut' });

      // Breathing idle (Body gently squashes & stretches)
      gsap.to('#${charId}_body', { scaleY: 1.015, scaleX: 0.99, transformOrigin: 'bottom center', duration: 2.2, repeat: -1, yoyo: true, ease: 'sine.inOut' });
      gsap.to('#${charId}_head_group', { y: -4, rotation: 1.2, transformOrigin: '0 80', duration: 2.4, repeat: -1, yoyo: true, ease: 'sine.inOut' });
      
      // Pupils subtle gaze
      gsap.timeline({ repeat: -1, repeatDelay: 4.5 })
        .to('#${charId}_pupil_l, #${charId}_pupil_r, #${charId}_iris_l, #${charId}_iris_r', { x: 3, duration: 0.4, ease: 'power1.inOut' })
        .to('#${charId}_pupil_l, #${charId}_pupil_r, #${charId}_iris_l, #${charId}_iris_r', { x: 0, duration: 0.4, delay: 1.2, ease: 'power1.inOut' });
    }

    // 2. Character Mastication & Biting with Anticipation & Overshoot
    function animateCharacterEat_${charId}(tl, startTime, duration = 3.6) {
      // Step A: Arm raises food with anticipation
      tl.to('#${charId}_arm_right', {
        rotation: -42,
        x: -42,
        y: -125,
        duration: 1.1,
        ease: 'power3.out'
      }, startTime);

      // Step B: Head leans forward, mouth opens in excitement, eyebrows rise
      tl.to('#${charId}_mouth_line', { opacity: 0, duration: 0.18 }, startTime + 0.7);
      tl.to('#${charId}_mouth_open', { opacity: 1, scale: 1.25, duration: 0.35, ease: 'back.out(2.5)' }, startTime + 0.7);
      tl.to('#${charId}_brow_l, #${charId}_brow_r', { y: -9, duration: 0.35 }, startTime + 0.7);

      // Step C: Crisp Bite (Apple bite mark reveals pulp & seed)
      tl.to('#${charId}_apple_bite_mark', { opacity: 1, duration: 0.05 }, startTime + 1.25);
      // Apple squashes momentarily from bite force
      tl.to('#${charId}_apple_prop', { scale: 0.92, duration: 0.1, yoyo: true, repeat: 1 }, startTime + 1.25);

      // Step D: Arm lowers back down smoothly
      tl.to('#${charId}_arm_right', {
        rotation: 0,
        x: 0,
        y: 0,
        duration: 0.9,
        ease: 'power2.inOut'
      }, startTime + 1.45);

      // Step E: Chewing cycles with jaw oscillation & head squash/stretch
      const chewTl = gsap.timeline();
      for (let i = 0; i < 4; i++) {
        chewTl.to('#${charId}_head', { scaleY: 0.95, scaleX: 1.05, duration: 0.17, yoyo: true, repeat: 1, ease: 'sine.inOut' });
        chewTl.to('#${charId}_mouth_open', { scaleY: 0.5, scaleX: 1.15, duration: 0.17, yoyo: true, repeat: 1, ease: 'sine.inOut' }, '<');
      }
      tl.add(chewTl, startTime + 1.45);

      // Step F: Satisfied Swallow (Mouth closes to warm curve, eyebrows settle)
      tl.to('#${charId}_mouth_open', { opacity: 0, duration: 0.2 }, startTime + 3.0);
      tl.to('#${charId}_mouth_line', {
        opacity: 1,
        d: 'M -28 -2 Q 0 18 28 -2',
        duration: 0.3,
        ease: 'power2.out'
      }, startTime + 3.0);
      tl.to('#${charId}_brow_l, #${charId}_brow_r', { y: 0, duration: 0.3 }, startTime + 3.0);
    }

    // 3. Studio Cutaway Reveal Animation
    function animateCutawayReveal_${cutawayId}(tl, startTime, duration = 2.0) {
      tl.to('#${cutawayId}_torso_shell', {
        opacity: 0.35,
        duration: duration,
        ease: 'power2.inOut'
      }, startTime);

      tl.fromTo('#${cutawayId}_anatomy_layer', {
        opacity: 0,
        scale: 0.96,
        transformOrigin: '170 420'
      }, {
        opacity: 1,
        scale: 1.0,
        duration: duration,
        ease: 'power2.out'
      }, startTime + 0.2);
    }

    // 4. Studio Peristalsis Wave Contraction
    function animatePeristalsis_${cutawayId}(tl, startTime, duration = 4.2) {
      const bolus = document.querySelector('#${cutawayId}_bolus');
      const oesoGuide = document.querySelector('#${cutawayId}_oesophagus_guide');
      if (!bolus || !oesoGuide) return;

      const guideLength = oesoGuide.getTotalLength();
      const progressObj = { t: 0 };

      // Bolus enters pharynx
      tl.to(bolus, { opacity: 1, duration: 0.3 }, startTime);

      // Travel along curve
      tl.to(progressObj, {
        t: 1.0,
        duration: duration,
        ease: 'power1.inOut',
        onUpdate: () => {
          const pt = oesoGuide.getPointAtLength(progressObj.t * guideLength);
          bolus.setAttribute('transform', \`translate(\${pt.x}, \${pt.y})\`);
          
          // Organic squish along path
          const squish = 1 + 0.3 * Math.sin(progressObj.t * Math.PI * 8);
          bolus.setAttribute('transform', \`translate(\${pt.x}, \${pt.y}) scale(\${1/squish}, \${squish})\`);
        }
      }, startTime);

      // Sequential Muscular Contraction Rings Squeezing Behind Bolus
      const rings = ['#${cutawayId}_ring_1', '#${cutawayId}_ring_2', '#${cutawayId}_ring_3', '#${cutawayId}_ring_4'];
      rings.forEach((ringId, idx) => {
        const ringTime = startTime + (duration * (0.2 + idx * 0.2));
        tl.to(ringId, {
          rx: 9,
          stroke: '#f43f5e',
          opacity: 1,
          duration: 0.3,
          yoyo: true,
          repeat: 1,
          ease: 'sine.inOut'
        }, ringTime);
      });
    }

    // 5. Studio Gastric Muscular Churning & Chyme Dissolution
    function animateGastricChurning_${cutawayId}(tl, startTime, duration = 5.0) {
      const bolus = document.querySelector('#${cutawayId}_bolus');
      const stomachBody = document.querySelector('#${cutawayId}_stomach_body');
      const acidLiquid = document.querySelector('#${cutawayId}_acid_liquid');
      const chyme = document.querySelector('#${cutawayId}_chyme_particles');

      // Bolus plunges into acid pool and disintegrates
      if (bolus) {
        tl.to(bolus, {
          x: 145,
          y: 495,
          scale: 0.15,
          opacity: 0,
          duration: 1.1,
          ease: 'power2.in'
        }, startTime);
      }

      // Muscular gastric wall contracts with fluid churning
      if (stomachBody) {
        tl.to(stomachBody, {
          scaleX: 1.07,
          scaleY: 0.93,
          duration: 0.65,
          repeat: Math.floor(duration / 1.3),
          yoyo: true,
          ease: 'sine.inOut',
          transformOrigin: 'center center'
        }, startTime + 0.4);
      }

      // Acid sloshing wave
      if (acidLiquid) {
        tl.to(acidLiquid, {
          y: -14,
          duration: 0.55,
          repeat: Math.floor(duration / 1.1),
          yoyo: true,
          ease: 'power1.inOut'
        }, startTime + 0.4);
      }

      // Chyme particles swirling in vortex
      if (chyme) {
        tl.fromTo(chyme, { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1.25, duration: 0.7 }, startTime + 1.1);
        tl.to(chyme, {
          rotation: 360,
          transformOrigin: '145px 500px',
          duration: duration - 1.4,
          ease: 'none'
        }, startTime + 1.1);
      }
    }

    // 6. Studio Microscopic Villi & Active Nutrient Diffusion
    function animateMicroAbsorption_${microId}(tl, startTime, duration = 6.2) {
      const microGroup = document.querySelector('#${microId}');
      if (!microGroup) return;

      // Reveal 500x Viewport HUD
      tl.to(microGroup, {
        opacity: 1,
        duration: 1.0,
        ease: 'power2.out'
      }, startTime);

      // Villi gently undulating in nutrient flow
      tl.to('#${microId}_villus_l, #${microId}_villus_r, #${microId}_villus_center', {
        rotation: 2.8,
        duration: 1.3,
        repeat: Math.floor(duration / 1.3),
        yoyo: true,
        ease: 'sine.inOut'
      }, startTime);

      // Continuous Erythrocyte (RBC) Capillary Circulation
      tl.to('#${microId}_rbc1', { cy: 35, duration: 1.6, repeat: 3, ease: 'linear' }, startTime);
      tl.to('#${microId}_rbc2', { cy: -20, duration: 1.6, repeat: 3, ease: 'linear' }, startTime);
      tl.to('#${microId}_rbc3', { cy: 155, duration: 1.6, repeat: 3, ease: 'linear' }, startTime);
      tl.to('#${microId}_rbc4', { cy: 165, duration: 1.6, repeat: 3, ease: 'linear' }, startTime);

      // Active Nutrient Diffusion Across Epithelial Barrier
      // Glucose 1 diffuses into capillary
      tl.to('#${microId}_gluc1', {
        x: 18,
        y: 45,
        scale: 0.85,
        duration: 2.4,
        ease: 'power1.inOut'
      }, startTime + 0.6);

      // Amino Acid 1 diffuses
      tl.to('#${microId}_amino1', {
        x: -2,
        y: 52,
        scale: 0.85,
        duration: 2.2,
        ease: 'power1.inOut'
      }, startTime + 1.0);

      // Glucose 2 diffuses
      tl.to('#${microId}_gluc2', {
        x: -22,
        y: 58,
        scale: 0.85,
        duration: 2.6,
        ease: 'power1.inOut'
      }, startTime + 1.3);

      // Nutrients enter blood stream and sweep away
      tl.to('#${microId}_gluc1, #${microId}_amino1, #${microId}_gluc2', {
        y: '+=90',
        opacity: 0.2,
        duration: 1.4,
        ease: 'power2.in'
      }, startTime + 3.6);
    }
  `;
}

module.exports = {
  generateStudioScripts
};
