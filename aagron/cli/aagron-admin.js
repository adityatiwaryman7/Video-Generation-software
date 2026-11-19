#!/usr/bin/env node
const fs = require('fs');
const path = require('path');
const { AagronCatalog } = require('../engine/db/catalog');
const { LessonValidator } = require('../engine/validator/lesson-validator');
const { AagronExporter } = require('../engine/renderer/exporter');

const catalog = new AagronCatalog();
const validator = new LessonValidator(path.resolve(__dirname, '../..'));
const exporter = new AagronExporter();

function printHelp() {
  console.log(`
🎓 AAGRON ADMIN — CONTENT-PREPARATION & WORKSPACE TOOL
Usage:
  node aagron/cli/aagron-admin.js import <path/to/lesson.json>
  node aagron/cli/aagron-admin.js validate <path/to/lesson.json>
  node aagron/cli/aagron-admin.js list
  node aagron/cli/aagron-admin.js render <topicId>
  node aagron/cli/aagron-admin.js batch-render
`);
}

async function main() {
  const [,, cmd, arg1] = process.argv;

  if (!cmd || cmd === 'help' || cmd === '--help') {
    printHelp();
    return;
  }

  if (cmd === 'validate') {
    if (!arg1) { console.error('Please specify a lesson JSON path to validate.'); process.exit(1); }
    const spec = JSON.parse(fs.readFileSync(path.resolve(arg1), 'utf8'));
    const result = validator.validate(spec);
    if (result.valid) {
      console.log(`✅ VALID: Lesson "${spec.topic}" (${spec.topicId}) passed all structural and asset integrity checks.`);
    } else {
      console.error(`❌ INVALID: Failed validation with ${result.errors.length} errors:`);
      result.errors.forEach(e => console.error(`   - ${e}`));
      process.exit(1);
    }
  } else if (cmd === 'import') {
    if (!arg1) { console.error('Please specify a lesson JSON path to import.'); process.exit(1); }
    const file = path.resolve(arg1);
    const spec = JSON.parse(fs.readFileSync(file, 'utf8'));
    const result = validator.validate(spec);
    if (!result.valid) {
      console.error(`❌ Import rejected: Validation failed:`);
      result.errors.forEach(e => console.error(`   - ${e}`));
      process.exit(1);
    }
    catalog.registerLesson(spec);
    console.log(`✅ Successfully imported and registered: [${spec.board} Class ${spec.class} ${spec.subject}] "${spec.topic}" (ID: ${spec.topicId})`);
  } else if (cmd === 'list') {
    const list = catalog.listLessons();
    console.log('\n========================================================================================');
    console.log('📋 AAGRON REGISTERED CURRICULUM LESSON PACKAGES');
    console.log('========================================================================================');
    if (list.length === 0) {
      console.log('No lessons registered in catalog yet.');
    } else {
      console.log(
        'TOPIC ID'.padEnd(32) +
        'BOARD/CLASS'.padEnd(16) +
        'SUBJECT'.padEnd(14) +
        'STATUS'.padEnd(12) +
        'CACHED MP4'
      );
      console.log('-'.repeat(88));
      for (const item of list) {
        const boardClass = `${item.board} Cl-${item.classLevel}`;
        const cached = item.isRendered ? `✅ (${item.duration.toFixed(1)}s)` : '❌ Not Rendered';
        console.log(
          item.topicId.padEnd(32) +
          boardClass.padEnd(16) +
          item.subject.padEnd(14) +
          item.status.padEnd(12) +
          cached
        );
      }
    }
    console.log('');
  } else if (cmd === 'render') {
    if (!arg1) { console.error('Please specify a topicId to render.'); process.exit(1); }
    const item = catalog.getLesson(arg1);
    if (!item) {
      console.error(`❌ Topic not found in catalog: ${arg1}`);
      process.exit(1);
    }
    const renderRes = await exporter.renderLesson(item.spec);
    const specHash = catalog.computeHash(item.spec);
    catalog.saveRenderCache(item.topicId, specHash, renderRes.mp4Path, renderRes.duration);
    console.log(`\n🎉 Success! Lesson MP4 is ready and cached at:\n   ${renderRes.mp4Path}`);
  } else if (cmd === 'batch-render') {
    const list = catalog.listLessons();
    console.log(`\n🚀 Starting batch render of ${list.length} cataloged lessons...`);
    for (const item of list) {
      const full = catalog.getLesson(item.topicId);
      const renderRes = await exporter.renderLesson(full.spec);
      const specHash = catalog.computeHash(full.spec);
      catalog.saveRenderCache(item.topicId, specHash, renderRes.mp4Path, renderRes.duration);
    }
    console.log(`\n✅ All lessons successfully batch-rendered and cached!`);
  } else {
    console.error(`Unknown command: ${cmd}`);
    printHelp();
  }
}

main().catch(err => {
  console.error('\n❌ Admin Error:', err.message);
  process.exit(1);
});
