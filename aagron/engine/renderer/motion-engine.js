const fs = require('fs');
const path = require('path');
const { generateStudioGradientsAndFilters, generateStudioCharacterSvg, generateStudioCutawaySvg, generateStudioMicroSvg } = require('./components/studio-art');
const { generateStudioScripts } = require('./components/studio-anim');
const { generateCharacterSvg, generateCharacterScripts } = require('./components/character-rig');
const { generateCutawaySvg, generateCutawayScripts } = require('./components/cutaway-rig');
const { generateProcessScripts } = require('./components/process-animation');
const { generateMicroMechanismSvg, generateMicroMechanismScripts } = require('./components/micro-mechanism');

class MotionEngine {
  constructor(options = {}) {
    this.width = options.width || 1920;
    this.height = options.height || 1080;
  }

  /**
   * Generates a fully autonomous, data-driven 2D animation HTML page from spec + audio segments
   */
  generateHtml(spec, processedAudio) {
    const totalDuration = processedAudio.reduce((sum, s) => sum + s.duration, 0);
    const segmentDurations = processedAudio.map(s => s.duration);

    // Map chapters to their durations
    const chapterDurations = {};
    const chapterSegments = {};
    for (const seg of processedAudio) {
      chapterDurations[seg.chapterId] = (chapterDurations[seg.chapterId] || 0) + seg.duration;
      if (!chapterSegments[seg.chapterId]) chapterSegments[seg.chapterId] = [];
      chapterSegments[seg.chapterId].push(seg);
    }

    // Embed SVG assets as <defs> symbols or inline markup
    let embeddedSvgDefs = '';
    const loadedAssets = {};
    if (Array.isArray(spec.assetReferences)) {
      for (const asset of spec.assetReferences) {
        if (fs.existsSync(asset.file)) {
          let content = fs.readFileSync(asset.file, 'utf8');
          // Strip xml headers if any
          content = content.replace(/<\?xml.*?\?>/i, '').replace(/<!DOCTYPE.*?>/i, '');
          embeddedSvgDefs += `<g id="asset_${asset.id}">${content}</g>\n`;
          loadedAssets[asset.id] = true;
        }
      }
    }

    // Build initial SVG visual objects
    let visualObjectsHtml = '';
    if (Array.isArray(spec.visualObjectParameters)) {
      for (const obj of spec.visualObjectParameters) {
        const init = obj.initialProps || {};
        const x = init.x || 0;
        const y = init.y || 0;
        const scale = init.scale !== undefined ? init.scale : 1;
        const opacity = init.opacity !== undefined ? init.opacity : 1;
        const rot = init.rotation || 0;
        const transform = `translate(${x}, ${y}) scale(${scale}) rotate(${rot})`;

        if (obj.type === 'character-rig') {
          visualObjectsHtml += generateStudioCharacterSvg(obj.id, init);
        } else if (obj.type === 'cutaway-rig') {
          visualObjectsHtml += generateStudioCutawaySvg(obj.id, init);
        } else if (obj.type === 'micro-mechanism') {
          visualObjectsHtml += generateStudioMicroSvg(obj.id, init);
        } else if (obj.type === 'vector-rig' && obj.assetRef) {
          visualObjectsHtml += `
            <g id="${obj.id}" class="anim-object" transform="${transform}" opacity="${opacity}">
              <use href="#asset_${obj.assetRef}" />
            </g>\n`;
        } else if (obj.type === 'shape') {
          const w = init.w || 100;
          const h = init.h || 100;
          const r = init.r || 0;
          const fill = init.fill || '#3b82f6';
          const stroke = init.stroke || 'none';
          const sw = init.strokeWidth || 0;
          if (init.shapeType === 'circle') {
            visualObjectsHtml += `
              <circle id="${obj.id}" class="anim-object" cx="${x}" cy="${y}" r="${init.radius || 40}" 
                      fill="${fill}" stroke="${stroke}" stroke-width="${sw}" opacity="${opacity}"/>\n`;
          } else {
            visualObjectsHtml += `
              <rect id="${obj.id}" class="anim-object" x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" 
                    fill="${fill}" stroke="${stroke}" stroke-width="${sw}" opacity="${opacity}"/>\n`;
          }
        } else if (obj.type === 'path') {
          const d = init.d || 'M 0 0 L 100 100';
          const stroke = init.stroke || '#06b6d4';
          const sw = init.strokeWidth || 4;
          visualObjectsHtml += `
            <path id="${obj.id}" class="anim-object" d="${d}" fill="${init.fill || 'none'}" 
                  stroke="${stroke}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" opacity="${opacity}"/>\n`;
        } else if (obj.type === 'text-label') {
          const text = init.text || '';
          const fs = init.fontSize || 24;
          const fill = init.fill || '#f8fafc';
          visualObjectsHtml += `
            <text id="${obj.id}" class="anim-object text-label" x="${x}" y="${y}" font-size="${fs}" 
                  fill="${fill}" font-weight="600" opacity="${opacity}" text-anchor="${init.anchor || 'start'}">${text}</text>\n`;
        } else if (obj.type === 'particle-emitter') {
          visualObjectsHtml += `
            <g id="${obj.id}" class="anim-object particle-emitter" data-type="${init.particleType || 'flow'}" 
               data-path="${init.flowPath || ''}" data-count="${init.count || 20}" data-color="${init.color || '#38bdf8'}" opacity="${opacity}">
            </g>\n`;
        }
      }
    }

    // Assemble client-side component animation functions
    const charObj = (spec.visualObjectParameters || []).find(o => o.type === 'character-rig');
    const cutawayObj = (spec.visualObjectParameters || []).find(o => o.type === 'cutaway-rig');
    const microObj = (spec.visualObjectParameters || []).find(o => o.type === 'micro-mechanism');

    let componentScripts = '';
    if (charObj || cutawayObj || microObj) {
      componentScripts = generateStudioScripts(
        charObj ? charObj.id : 'student_char',
        cutawayObj ? cutawayObj.id : 'anatomy_cutaway',
        microObj ? microObj.id : 'villi_micro'
      ) + '\n';
    }

    const html = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=${this.width}, height=${this.height}">
<title>${spec.board} ${spec.class} ${spec.subject}: ${spec.topic}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: ${this.width}px;
    height: ${this.height}px;
    background: #060914;
    color: #f8fafc;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    overflow: hidden;
    position: relative;
    user-select: none;
  }
  #viewport {
    width: 100%;
    height: 100%;
    position: absolute;
    inset: 0;
    background: radial-gradient(circle at 50% 40%, #0d1527 0%, #060914 90%);
  }
  svg#cinemaStage {
    width: 100%;
    height: 100%;
    display: block;
    overflow: hidden;
  }
  .hud-header {
    position: absolute;
    top: 36px;
    left: 48px;
    display: flex;
    align-items: center;
    gap: 14px;
    background: rgba(15, 23, 42, 0.75);
    border: 1px solid rgba(255, 255, 255, 0.15);
    backdrop-filter: blur(12px);
    padding: 8px 20px;
    border-radius: 30px;
    z-index: 100;
  }
  .hud-badge {
    background: linear-gradient(135deg, #10b981, #06b6d4);
    color: #fff;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    padding: 3px 8px;
    border-radius: 6px;
  }
  .hud-title {
    font-size: 15px;
    font-weight: 600;
    color: #f1f5f9;
    letter-spacing: -0.2px;
  }
  #subtitlesBox {
    position: absolute;
    bottom: 50px;
    left: 0;
    right: 0;
    display: flex;
    justify-content: center;
    pointer-events: none;
    z-index: 100;
  }
  #subtitleText {
    background: rgba(15, 23, 42, 0.88);
    border: 1px solid rgba(255, 255, 255, 0.18);
    backdrop-filter: blur(14px);
    padding: 14px 34px;
    border-radius: 40px;
    font-size: 24px;
    font-weight: 500;
    letter-spacing: -0.3px;
    color: #f8fafc;
    box-shadow: 0 16px 40px rgba(0,0,0,0.6);
    max-width: 1350px;
    text-align: center;
    transition: opacity 0.25s ease, transform 0.25s ease;
  }
  .vignette {
    position: absolute;
    inset: 0;
    box-shadow: inset 0 0 160px rgba(0,0,0,0.85);
    pointer-events: none;
    z-index: 50;
  }
</style>
</head>
<body>

  <div id="viewport">
    <div class="hud-header">
      <span class="hud-badge">${spec.board} CLASS ${spec.class}</span>
      <span class="hud-title" id="hudChapterTitle">${spec.subject}: ${spec.topic}</span>
    </div>

    <svg id="cinemaStage" viewBox="0 0 1920 1080">
      <defs>
        ${embeddedSvgDefs}
        ${generateStudioGradientsAndFilters()}
        <filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="5" result="blur"/>
          <feMerge>
            <feMergeNode in="blur"/>
            <feMergeNode in="SourceGraphic"/>
          </feMerge>
        </filter>
      </defs>

      <g id="world">
        ${visualObjectsHtml}
      </g>
    </svg>

    <div class="vignette"></div>

    <div id="subtitlesBox">
      <div id="subtitleText">Initializing educational lesson...</div>
    </div>
  </div>

<script>
  window.__TOTAL_DURATION = ${totalDuration};
  window.__SEGMENT_DURATIONS = ${JSON.stringify(segmentDurations)};

  const spec = ${JSON.stringify(spec)};
  const audioSegments = ${JSON.stringify(processedAudio)};
  const chapterDurations = ${JSON.stringify(chapterDurations)};

  const stage = document.getElementById('cinemaStage');
  const hudTitle = document.getElementById('hudChapterTitle');
  const subEl = document.getElementById('subtitleText');

  // Virtual Camera Controller
  const camera = { x: 0, y: 0, w: 1920, h: 1080 };
  function updateCamera() {
    stage.setAttribute('viewBox', \`\${camera.x} \${camera.y} \${camera.w} \${camera.h}\`);
  }

  function setSubtitle(text) {
    gsap.to(subEl, {
      opacity: 0,
      y: 6,
      duration: 0.18,
      onComplete: () => {
        subEl.textContent = text;
        gsap.to(subEl, { opacity: 1, y: 0, duration: 0.22 });
      }
    });
  }

  // Inject Reusable Modular Component Animation Scripts
  ${componentScripts}

  // Setup dynamic particle emitters if present
  document.querySelectorAll('.particle-emitter').forEach(emitter => {
    const count = parseInt(emitter.getAttribute('data-count')) || 15;
    const color = emitter.getAttribute('data-color') || '#38bdf8';
    const pathSelector = emitter.getAttribute('data-path');
    const pathElem = pathSelector ? document.querySelector(pathSelector) : null;
    
    for (let i = 0; i < count; i++) {
      const p = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      p.setAttribute('r', '5');
      p.setAttribute('fill', color);
      p.setAttribute('opacity', '0.85');
      p.setAttribute('filter', 'url(#softGlow)');
      emitter.appendChild(p);

      if (pathElem && pathElem.getTotalLength) {
        const len = pathElem.getTotalLength();
        const ptObj = { progress: i / count };
        gsap.to(ptObj, {
          progress: 1,
          duration: 3 + (i % 3),
          repeat: -1,
          ease: "none",
          onUpdate: () => {
            const pt = pathElem.getPointAtLength((ptObj.progress % 1) * len);
            p.setAttribute('cx', pt.x);
            p.setAttribute('cy', pt.y);
          }
        });
      }
    }
  });

  // Orchestrate master animation timeline driven strictly by narration
  async function runLesson() {
    const masterTl = gsap.timeline({
      onComplete: () => {
        window.__done = true;
      }
    });

    // Initialize character idle states
    ${(spec.visualObjectParameters || []).filter(o => o.type === 'character-rig').map(o => `if (typeof initCharacterIdle_${o.id} === 'function') initCharacterIdle_${o.id}();`).join('\n    ')}

    let currentTimelineTime = 0;

    for (let cIdx = 0; cIdx < spec.chapters.length; cIdx++) {
      const chapter = spec.chapters[cIdx];
      const chDuration = chapterDurations[chapter.id] || 5;

      // Update HUD Chapter Title
      masterTl.call(() => {
        hudTitle.textContent = \`\${cIdx + 1}. \${chapter.title}\`;
      }, null, currentTimelineTime);

      // Camera instruction for this chapter
      const cam = spec.cameraInstructions.find(ci => ci.chapterId === chapter.id) || 
                  { targetBox: { x: 0, y: 0, w: 1920, h: 1080 } };
      
      masterTl.to(camera, {
        x: cam.targetBox.x,
        y: cam.targetBox.y,
        w: cam.targetBox.w,
        h: cam.targetBox.h,
        duration: Math.min(2.0, chDuration * 0.4),
        ease: cam.easing || "power2.inOut",
        onUpdate: updateCamera
      }, currentTimelineTime);

      // Animation actions for this chapter
      const actions = spec.animationActions.filter(a => a.chapterId === chapter.id);
      for (const act of actions) {
        const startRatio = act.startOffsetRatio !== undefined ? act.startOffsetRatio : 0.1;
        const durRatio = act.durationRatio !== undefined ? act.durationRatio : 0.5;
        const actStartTime = currentTimelineTime + (chDuration * startRatio);
        const actDuration = Math.max(0.4, chDuration * durRatio);

        if (act.actionType === 'characterEat') {
          const fn = window['animateCharacterEat_' + act.targetId];
          if (typeof fn === 'function') fn(masterTl, actStartTime, actDuration);
        } else if (act.actionType === 'cutawayReveal') {
          const fn = window['animateCutawayReveal_' + act.targetId];
          if (typeof fn === 'function') fn(masterTl, actStartTime, actDuration);
        } else if (act.actionType === 'peristalsis') {
          const fn = window['animatePeristalsis_' + act.targetId];
          if (typeof fn === 'function') fn(masterTl, actStartTime, actDuration);
        } else if (act.actionType === 'gastricChurning') {
          const fn = window['animateGastricChurning_' + act.targetId];
          if (typeof fn === 'function') fn(masterTl, actStartTime, actDuration);
        } else if (act.actionType === 'microAbsorption') {
          const fn = window['animateMicroAbsorption_' + act.targetId];
          if (typeof fn === 'function') fn(masterTl, actStartTime, actDuration);
        } else {
          const el = document.getElementById(act.targetId);
          if (!el) continue;

          if (act.actionType === 'transform') {
            masterTl.to(el, {
              ...act.params,
              duration: actDuration,
              ease: act.easing || "power2.out"
            }, actStartTime);
          } else if (act.actionType === 'fadeIn') {
            masterTl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: actDuration }, actStartTime);
          } else if (act.actionType === 'fadeOut') {
            masterTl.to(el, { opacity: 0, duration: actDuration }, actStartTime);
          } else if (act.actionType === 'pulse') {
            masterTl.to(el, {
              scale: act.params && act.params.scale || 1.15,
              transformOrigin: "center center",
              duration: actDuration * 0.5,
              repeat: act.params && act.params.repeat || 3,
              yoyo: true,
              ease: "sine.inOut"
            }, actStartTime);
          } else if (act.actionType === 'rotate') {
            masterTl.to(el, {
              rotation: act.params && act.params.rotation || 360,
              transformOrigin: "center center",
              duration: actDuration,
              ease: act.easing || "none"
            }, actStartTime);
          }
        }
      }

      // Narration segments & subtitles for this chapter
      const segs = audioSegments.filter(s => s.chapterId === chapter.id);
      let segStartTime = currentTimelineTime;
      for (const seg of segs) {
        masterTl.call(() => {
          setSubtitle(seg.text);
        }, null, segStartTime);

        // Process synchronization cues
        if (Array.isArray(seg.synchronizationCues)) {
          for (const cue of seg.synchronizationCues) {
            const cueTime = segStartTime + (seg.duration * cue.relativeTimePercent);
            const cueAction = spec.animationActions.find(a => a.id === cue.triggerActionId);
            if (cueAction) {
              const cueDuration = Math.max(0.4, seg.duration * (cueAction.durationRatio || 0.4));
              if (cueAction.actionType === 'characterEat') {
                const fn = window['animateCharacterEat_' + cueAction.targetId];
                if (typeof fn === 'function') fn(masterTl, cueTime, cueDuration);
              } else if (cueAction.actionType === 'cutawayReveal') {
                const fn = window['animateCutawayReveal_' + cueAction.targetId];
                if (typeof fn === 'function') fn(masterTl, cueTime, cueDuration);
              } else if (cueAction.actionType === 'peristalsis') {
                const fn = window['animatePeristalsis_' + cueAction.targetId];
                if (typeof fn === 'function') fn(masterTl, cueTime, cueDuration);
              } else if (cueAction.actionType === 'gastricChurning') {
                const fn = window['animateGastricChurning_' + cueAction.targetId];
                if (typeof fn === 'function') fn(masterTl, cueTime, cueDuration);
              } else if (cueAction.actionType === 'microAbsorption') {
                const fn = window['animateMicroAbsorption_' + cueAction.targetId];
                if (typeof fn === 'function') fn(masterTl, cueTime, cueDuration);
              } else {
                const cueEl = document.getElementById(cueAction.targetId);
                if (cueEl) {
                  masterTl.to(cueEl, {
                    ...cueAction.params,
                    duration: cueDuration,
                    ease: cueAction.easing || "power2.out"
                  }, cueTime);
                }
              }
            }
          }
        }
        segStartTime += seg.duration;
      }

      currentTimelineTime += chDuration;
    }
  }

  window.addEventListener('load', () => setTimeout(runLesson, 200));
</script>
</body>
</html>`;

    return html;
  }
}

module.exports = { MotionEngine };
