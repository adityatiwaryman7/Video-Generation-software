const fs = require('fs');
const path = require('path');

class LessonValidator {
  constructor(baseDir) {
    this.baseDir = baseDir || path.resolve(__dirname, '../../..');
  }

  validate(spec) {
    const errors = [];
    const warnings = [];

    // 1. Mandatory core metadata
    if (!spec.topicId || typeof spec.topicId !== 'string') errors.push('Missing or invalid topicId');
    if (!spec.board) errors.push('Missing curriculum board');
    if (!spec.class) errors.push('Missing class level');
    if (!spec.subject) errors.push('Missing subject');
    if (!spec.topic) errors.push('Missing topic title');

    // 2. Learning objectives and outcomes
    if (!Array.isArray(spec.learningObjectives) || spec.learningObjectives.length === 0) {
      errors.push('learningObjectives must be a non-empty array');
    }
    if (!Array.isArray(spec.expectedEducationalOutcomes) || spec.expectedEducationalOutcomes.length === 0) {
      errors.push('expectedEducationalOutcomes must be a non-empty array');
    }

    // 3. Script & Chapters
    if (!spec.script || spec.script.trim().length < 20) {
      errors.push('Missing or inadequate explanation script');
    }
    if (!Array.isArray(spec.chapters) || spec.chapters.length === 0) {
      errors.push('chapters must be a non-empty array');
    }
    const chapterIds = new Set((spec.chapters || []).map(c => c.id));

    // 4. Narration segments & audio
    if (!Array.isArray(spec.narrationSegments) || spec.narrationSegments.length === 0) {
      errors.push('narrationSegments must be a non-empty array');
    } else {
      spec.narrationSegments.forEach((seg, idx) => {
        if (!seg.id) errors.push(`narrationSegments[${idx}] missing id`);
        if (!seg.chapterId || !chapterIds.has(seg.chapterId)) {
          errors.push(`narrationSegments[${idx}] references non-existent chapterId: ${seg.chapterId}`);
        }
        if (!seg.text || seg.text.trim().length === 0) {
          errors.push(`narrationSegments[${idx}] text is empty`);
        }
        if (seg.audioFile) {
          const resolvedAudio = path.isAbsolute(seg.audioFile)
            ? seg.audioFile
            : path.resolve(this.baseDir, seg.audioFile);
          if (!fs.existsSync(resolvedAudio)) {
            errors.push(`narrationSegments[${idx}] audioFile does not exist: ${seg.audioFile}`);
          }
        }
      });
    }

    // 5. Asset references verification on disk
    const assetIds = new Set();
    if (Array.isArray(spec.assetReferences)) {
      spec.assetReferences.forEach((asset, idx) => {
        if (!asset.id) errors.push(`assetReferences[${idx}] missing id`);
        else assetIds.add(asset.id);

        if (!asset.file) {
          errors.push(`assetReferences[${idx}] missing file path`);
        } else {
          const resolvedAsset = path.isAbsolute(asset.file)
            ? asset.file
            : path.resolve(this.baseDir, asset.file);
          if (!fs.existsSync(resolvedAsset)) {
            errors.push(`assetReferences[${idx}] file does not exist on disk: ${asset.file}`);
          }
        }
      });
    }

    // 6. Visual object parameters
    const objectIds = new Set();
    if (!Array.isArray(spec.visualObjectParameters) || spec.visualObjectParameters.length === 0) {
      errors.push('visualObjectParameters must be a non-empty array');
    } else {
      spec.visualObjectParameters.forEach((obj, idx) => {
        if (!obj.id) errors.push(`visualObjectParameters[${idx}] missing id`);
        else objectIds.add(obj.id);

        if (obj.assetRef && !assetIds.has(obj.assetRef)) {
          errors.push(`visualObjectParameters[${idx}] (${obj.id}) references unknown assetRef: ${obj.assetRef}`);
        }
      });
    }

    // 7. Animation actions
    if (!Array.isArray(spec.animationActions) || spec.animationActions.length === 0) {
      errors.push('animationActions must be a non-empty array');
    } else {
      spec.animationActions.forEach((act, idx) => {
        if (!act.id) errors.push(`animationActions[${idx}] missing id`);
        if (!act.targetId || !objectIds.has(act.targetId)) {
          errors.push(`animationActions[${idx}] references unknown targetId: ${act.targetId}`);
        }
        if (act.chapterId && !chapterIds.has(act.chapterId)) {
          errors.push(`animationActions[${idx}] references unknown chapterId: ${act.chapterId}`);
        }
      });
    }

    // 8. Camera instructions
    if (!Array.isArray(spec.cameraInstructions) || spec.cameraInstructions.length === 0) {
      errors.push('cameraInstructions must be a non-empty array');
    } else {
      spec.cameraInstructions.forEach((cam, idx) => {
        if (!cam.id) errors.push(`cameraInstructions[${idx}] missing id`);
        if (!cam.targetBox || typeof cam.targetBox.x !== 'number' || typeof cam.targetBox.y !== 'number' || !cam.targetBox.w || !cam.targetBox.h) {
          errors.push(`cameraInstructions[${idx}] targetBox must have numeric x, y, w, h`);
        }
      });
    }

    return {
      valid: errors.length === 0,
      errors,
      warnings
    };
  }
}

module.exports = { LessonValidator };
