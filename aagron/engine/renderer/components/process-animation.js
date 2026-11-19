/**
 * Reusable Physical & Biological Process Animation Component
 * Supports:
 * - Real Peristalsis: Progressive wave constriction squeezing food along tubular tracts
 * - Muscular Churning: Mechanical stomach wall contractions and enzymatic fluid mixing
 * - Continuous Particle Stream: Molecules and fluids navigating curves
 */

function generateProcessScripts(cutawayId = 'cutaway_main') {
  return `
    // 1. Biological Process: Peristalsis Wave Motion
    function animatePeristalsis_${cutawayId}(tl, startTime, duration = 4.0) {
      const bolus = document.querySelector('#${cutawayId}_bolus');
      const oesoPath = document.querySelector('#${cutawayId}_oesophagus_path');
      if (!bolus || !oesoPath) return;

      const pathLength = oesoPath.getTotalLength();
      const progressObj = { t: 0 };

      // Make bolus visible and enter the oesophagus
      tl.to(bolus, { opacity: 1, duration: 0.3 }, startTime);

      // Squeeze bolus through oesophagus with muscular peristaltic waves
      tl.to(progressObj, {
        t: 1.0,
        duration: duration,
        ease: 'power1.inOut',
        onUpdate: () => {
          const pt = oesoPath.getPointAtLength(progressObj.t * pathLength);
          bolus.setAttribute('transform', \`translate(\${pt.x}, \${pt.y})\`);
          
          // Radial wave deformation: Bolus deforms slightly under peristaltic squeeze
          const squishY = 1 + 0.25 * Math.sin(progressObj.t * Math.PI * 6);
          const squishX = 1 / squishY;
          const circle = bolus.querySelector('circle');
          if (circle) {
            circle.setAttribute('transform', \`scale(\${squishX}, \${squishY})\`);
          }
        }
      }, startTime);

      // Accompanying peristalsis contraction ripples along oesophagus tube
      const oesoGroup = document.querySelector('#${cutawayId}_oesophagus');
      if (oesoGroup) {
        tl.to(oesoGroup, {
          strokeWidth: 32,
          duration: 0.35,
          yoyo: true,
          repeat: 5,
          ease: 'sine.inOut'
        }, startTime + 0.2);
      }
    }

    // 2. Biological Process: Muscular Churning in Stomach
    function animateGastricChurning_${cutawayId}(tl, startTime, duration = 5.0) {
      const bolus = document.querySelector('#${cutawayId}_bolus');
      const stomachWall = document.querySelector('#${cutawayId}_stomach_wall');
      const juice = document.querySelector('#${cutawayId}_gastric_juice');
      const particles = document.querySelector('#${cutawayId}_stomach_particles');

      // Bolus enters stomach and dissolves into particles
      if (bolus) {
        tl.to(bolus, {
          x: 140,
          y: 480,
          scale: 0.2,
          opacity: 0,
          duration: 1.2,
          ease: 'power2.in'
        }, startTime);
      }

      // Stomach walls vigorously churn (contracting rhythmically)
      if (stomachWall) {
        tl.to(stomachWall, {
          scaleX: 1.08,
          scaleY: 0.92,
          duration: 0.6,
          repeat: Math.floor(duration / 1.2),
          yoyo: true,
          ease: 'sine.inOut',
          transformOrigin: 'center center'
        }, startTime + 0.5);
      }

      // Acid sloshing and bubbling
      if (juice) {
        tl.to(juice, {
          y: -12,
          duration: 0.5,
          repeat: Math.floor(duration / 1.0),
          yoyo: true,
          ease: 'power1.inOut'
        }, startTime + 0.5);
      }

      // Dissolved particles swirl and breakdown into chyme
      if (particles) {
        tl.fromTo(particles, { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1.2, duration: 0.8 }, startTime + 1.2);
        tl.to(particles, {
          rotation: 360,
          transformOrigin: '140px 490px',
          duration: duration - 1.5,
          ease: 'none'
        }, startTime + 1.2);
      }
    }
  `;
}

module.exports = {
  generateProcessScripts
};
