const fs = require('fs');
const path = require('path');
const assert = require('assert');
const { AagronCatalog } = require('../engine/db/catalog');
const { LessonValidator } = require('../engine/validator/lesson-validator');
const { OfflineAudioEngine, ffprobeDuration } = require('../engine/audio/offline-tts');

console.log('\n======================================================');
console.log('🧪 AAGRON AUTOMATED SYSTEM VERIFICATION TEST SUITE');
console.log('======================================================\n');

const testDir = path.resolve(__dirname, '../..');
const catalog = new AagronCatalog(path.join(testDir, 'aagron/output/test_catalog.db'));
const validator = new LessonValidator(testDir);
const audioEngine = new OfflineAudioEngine(path.join(testDir, 'aagron/output/test_audio_cache'));

let passed = 0;
let total = 0;

function it(name, fn) {
  total++;
  try {
    fn();
    console.log(`  ✅ PASS: ${name}`);
    passed++;
  } catch (err) {
    console.error(`  ❌ FAIL: ${name}\n     ${err.message}`);
  }
}

async function itAsync(name, fn) {
  total++;
  try {
    await fn();
    console.log(`  ✅ PASS: ${name}`);
    passed++;
  } catch (err) {
    console.error(`  ❌ FAIL: ${name}\n     ${err.message}`);
  }
}

async function runTests() {
  console.log('--- 1. Validation & Schema Tests ---');
  
  it('Valid lesson package passes all integrity checks', () => {
    const spec = JSON.parse(fs.readFileSync(path.join(testDir, 'aagron/lessons/cbse-7-math-pythagoras.json'), 'utf8'));
    const res = validator.validate(spec);
    assert.strictEqual(res.valid, true, 'Spec should be valid');
    assert.strictEqual(res.errors.length, 0);
  });

  it('Master 4-Capability Lesson package passes all integrity checks', () => {
    const spec = JSON.parse(fs.readFileSync(path.join(testDir, 'aagron/lessons/cbse-7-science-digestive-master.json'), 'utf8'));
    const res = validator.validate(spec);
    assert.strictEqual(res.valid, true, 'Master Spec should be valid');
    assert.strictEqual(res.errors.length, 0);
  });

  it('Rejects package with missing mandatory metadata', () => {
    const invalidSpec = { topicId: 'bad_test' };
    const res = validator.validate(invalidSpec);
    assert.strictEqual(res.valid, false);
    assert(res.errors.some(e => e.includes('board')));
    assert(res.errors.some(e => e.includes('subject')));
  });

  it('Rejects package referencing non-existent asset files on disk', () => {
    const badAssetSpec = JSON.parse(fs.readFileSync(path.join(testDir, 'aagron/lessons/cbse-7-math-pythagoras.json'), 'utf8'));
    badAssetSpec.assetReferences = [{ id: 'ghost_asset', file: 'non_existent_folder/ghost.svg' }];
    badAssetSpec.visualObjectParameters[0].assetRef = 'ghost_asset';
    const res = validator.validate(badAssetSpec);
    assert.strictEqual(res.valid, false);
    assert(res.errors.some(e => e.includes('does not exist on disk')));
  });

  console.log('\n--- 2. Offline Audio Synthesis & Subtitles Tests ---');

  await itAsync('Synthesizes offline speech using Windows SAPI (Zero Cloud AI)', async () => {
    const outMp3 = path.join(testDir, 'aagron/output/test_sapi_sample.mp3');
    await audioEngine.synthesizeSAPI({
      text: 'Aagron educational offline speech test.',
      voice: 'Microsoft David Desktop',
      rate: 0,
      outputPath: outMp3
    });
    assert(fs.existsSync(outMp3), 'Output MP3 must exist');
    const dur = ffprobeDuration(outMp3);
    assert(dur > 1.5, `Duration must be > 1.5s, got ${dur}`);
    try { fs.unlinkSync(outMp3); } catch (_) {}
  });

  it('Generates synchronized standard SRT subtitles from segment durations', () => {
    const segments = [
      { id: '1', text: 'First educational concept.', duration: 4.5 },
      { id: '2', text: 'Second educational concept.', duration: 5.2 }
    ];
    const srtOut = path.join(testDir, 'aagron/output/test_sample.srt');
    audioEngine.generateSubtitles(segments, srtOut);
    assert(fs.existsSync(srtOut));
    const content = fs.readFileSync(srtOut, 'utf8');
    assert(content.includes('00:00:00,000 --> 00:00:04,500'));
    assert(content.includes('First educational concept.'));
    assert(content.includes('00:00:04,500 --> 00:00:09,700'));
    try { fs.unlinkSync(srtOut); } catch (_) {}
  });

  console.log('\n--- 3. Database Catalog & Search Matching Tests ---');

  it('Registers lessons and matches via exact and alias queries', () => {
    const spec = JSON.parse(fs.readFileSync(path.join(testDir, 'aagron/lessons/cbse-7-math-pythagoras.json'), 'utf8'));
    catalog.registerLesson(spec);
    
    // Test alias match
    const aliasMatches = catalog.search('pythagorean property');
    assert.strictEqual(aliasMatches.length, 1);
    assert.strictEqual(aliasMatches[0].topicId, 'cbse-7-math-pythagoras');

    // Test exact title match
    const titleMatches = catalog.search('The Pythagorean Theorem');
    assert.strictEqual(titleMatches.length, 1);
  });

  console.log('\n--- 4. Unprepared Topic Rejection Test ---');

  it('Cleanly rejects unprepared/unknown topics without inventing content', () => {
    const arbitraryTopics = ['Quantum Teleportation', 'Black Holes', 'French Revolution 1789'];
    for (const top of arbitraryTopics) {
      const matches = catalog.search(top);
      assert.strictEqual(matches.length, 0, `Topic "${top}" should have 0 matches in catalog`);
    }
  });

  console.log('\n======================================================');
  console.log(`RESULTS: ${passed} / ${total} Tests Passed`);
  console.log('======================================================\n');

  if (passed !== total) process.exit(1);
}

runTests().catch(err => {
  console.error('Fatal test error:', err);
  process.exit(1);
});
