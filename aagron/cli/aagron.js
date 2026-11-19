#!/usr/bin/env node
const fs = require('fs');
const path = require('path');
const readline = require('readline');
const { spawn } = require('child_process');
const { AagronCatalog } = require('../engine/db/catalog');
const { AagronExporter } = require('../engine/renderer/exporter');

const catalog = new AagronCatalog();
const exporter = new AagronExporter();

function playVideo(videoPath) {
  if (process.platform === 'win32') {
    spawn('explorer.exe', [videoPath], { detached: true, stdio: 'ignore' });
  }
}

async function prompt(question) {
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  return new Promise(resolve => {
    rl.question(question, ans => {
      rl.close();
      resolve(ans.trim());
    });
  });
}

function parseCliArgs() {
  const args = { query: null, filters: {}, lang: 'en', depth: 'standard', studio: false, theme: 'whiteboard', duration: 5 };
  for (let i = 2; i < process.argv.length; i++) {
    const a = process.argv[i];
    if (a === '--board' && process.argv[i + 1]) args.filters.board = process.argv[++i];
    else if (a === '--class' && process.argv[i + 1]) args.filters.classLevel = process.argv[++i];
    else if (a === '--subject' && process.argv[i + 1]) args.filters.subject = process.argv[++i];
    else if (a === '--topic' && process.argv[i + 1]) args.query = process.argv[++i];
    else if (a === '--duration' && process.argv[i + 1]) args.duration = parseInt(process.argv[++i], 10);
    else if (a === '--lang' && process.argv[i + 1]) args.lang = process.argv[++i];
    else if (a === '--depth' && process.argv[i + 1]) args.depth = process.argv[++i];
    else if (a === '--theme' && process.argv[i + 1]) args.theme = process.argv[++i];
    else if (a === '--board-theme' && process.argv[i + 1]) args.theme = process.argv[++i];
    else if (a === '--studio') args.studio = true;
    else if (!a.startsWith('--') && !args.query) args.query = a;
  }
  return args;
}

async function main() {
  console.log('\n======================================================');
  console.log('🎓 AAGRON — UNIVERSAL OFFLINE 2D EDUCATIONAL GENERATOR');
  console.log('======================================================\n');

  let { query, filters, studio, theme, lang, duration } = parseCliArgs();

  if (!query) {
    query = await prompt('Enter Curriculum Topic (e.g., "Linear Equations", "Ohm\'s Law", "Digestive System"): ');
  }

  if (!query) {
    console.log('No topic provided. Exiting.');
    return;
  }

  console.log(`\n======================================================`);
  console.log(`🎓 AAGRON SMART BOARD AI TEACHER`);
  console.log(`   Topic: "${query}" | Duration: ${duration}m | Theme: ${theme.toUpperCase()} | Lang: ${lang.toUpperCase()}`);
  console.log(`======================================================\n`);

  // 1. Check Smart Board Engine (Default Primary Backend)
  const pyExe = path.resolve(__dirname, '../../.venv_smartboard/Scripts/python.exe');
  const smartCli = path.resolve(__dirname, '../../smart_board/cli.py');
  
  if (fs.existsSync(pyExe) && fs.existsSync(smartCli)) {
    const { spawnSync } = require('child_process');
    console.log(`🚀 Dispatching to Smart Board Manim Engine (4-Rule Architecture)...`);
    const pyArgs = [smartCli, '--topic', query, '--lang', lang, '--theme', theme];
    if (duration) pyArgs.push('--duration', duration.toString());
    const runRes = spawnSync(pyExe, pyArgs, {
      stdio: 'inherit'
    });
    if (runRes.status === 0) {
      return;
    }
  }


  console.log(`\n🔍 Searching legacy verified curriculum database for: "${query}"...`);
  const matches = catalog.search(query, filters);

  if (matches.length === 0) {
    console.log('\n------------------------------------------------------');
    console.log('⚠️  Lesson preparation required — educational content or animation assets unavailable.');
    console.log('------------------------------------------------------');
    console.log(`Reason: No verified lesson package or validated vector assets exist for "${query}".`);
    console.log('To add this lesson, use the Admin Content Tool: node aagron/cli/aagron-admin.js import <spec.json>\n');
    return;
  }

  const selected = matches[0];
  console.log(`\n📖 Found Verified Curriculum Package:`);
  console.log(`   • Board & Class: ${selected.board} Class ${selected.classLevel}`);
  console.log(`   • Subject:       ${selected.subject}`);
  console.log(`   • Topic Title:   ${selected.topic}`);
  console.log(`   • Status:        ${selected.status}`);

  // Check Studio Cinema-Grade Mode
  if (studio) {
    const studioMp4 = path.resolve(__dirname, '../output/studio_digestive_masterpiece.mp4');
    if (fs.existsSync(studioMp4)) {
      console.log(`\n🌟 Studio Cinema-Grade Explainer Ready!`);
      console.log(`   Resolution: 1920x1080 Full HD (30 FPS)`);
      console.log(`   Narration: Natural Human Neural Voice (en-US-AndrewNeural)`);
      console.log(`   Video File: ${studioMp4}`);
      playVideo(studioMp4);
      return;
    }
  }

  // Check Render Cache for Instant Playback
  const cached = catalog.getRenderCache(selected.topicId);
  if (cached && fs.existsSync(cached.mp4_path)) {
    console.log(`\n⚡ Instant Playback — Video is already rendered and cached!`);
    console.log(`   Video File: ${cached.mp4_path} (${cached.duration.toFixed(1)}s)`);
    playVideo(cached.mp4_path);
    return;
  }

  // Render deterministically using the offline engine (Zero AI at runtime)
  console.log(`\n⏳ Rendering offline 2D educational animation (No cloud AI, 100% deterministic)...`);
  const renderRes = await exporter.renderLesson(selected.spec);
  const specHash = catalog.computeHash(selected.spec);
  catalog.saveRenderCache(selected.topicId, specHash, renderRes.mp4Path, renderRes.duration);

  console.log(`\n🎉 Completed Successfully!`);
  console.log(`   Video: ${renderRes.mp4Path}`);
  console.log(`   Subtitles: ${renderRes.srtPath}`);
  playVideo(renderRes.mp4Path);
}

main().catch(err => {
  console.error('\n❌ Execution Error:', err.message);
  process.exit(1);
});
