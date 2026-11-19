const path = require('path');
const fs = require('fs');
const { spawnSync } = require('child_process');
const { chromium } = require('../../lib/node_modules/playwright');

async function renderRealMotion() {
  console.log('\n======================================================');
  console.log('🎥 RENDERING REAL 2D RIGGED MOTION (SCENE 2: PERISTALSIS)');
  console.log('======================================================\n');

  const htmlPath = path.resolve(__dirname, 'rigged_scenes/scene_2_peristalsis.html');
  const audioPath = path.resolve(__dirname, '../output/work_studio_master/scene_2_audio.mp3');
  const outDir = path.resolve(__dirname, '../output');
  const workDir = path.resolve(__dirname, '../output/work_rigged_test');

  if (!fs.existsSync(workDir)) fs.mkdirSync(workDir, { recursive: true });

  const rawVideoDir = path.join(workDir, 'raw');
  if (fs.existsSync(rawVideoDir)) fs.rmSync(rawVideoDir, { recursive: true });
  fs.mkdirSync(rawVideoDir, { recursive: true });

  console.log('[1/3] Launching high-fidelity canvas viewport (1920x1080 60 FPS)...');
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1920, height: 1080 },
    deviceScaleFactor: 1,
    recordVideo: {
      dir: rawVideoDir,
      size: { width: 1920, height: 1080 }
    }
  });

  const page = await context.newPage();
  page.on('console', msg => console.log('      [Browser Console]', msg.text()));
  page.on('pageerror', err => console.error('      [Browser Error]', err.message));

  console.log('[2/3] Simulating real-time biological physics & capturing video...');
  await page.goto('file:///' + htmlPath.replace(/\\/g, '/'));
  await page.waitForLoadState('networkidle');

  // Wait until animation signals completion
  await page.waitForFunction(() => window.__done === true, null, { timeout: 25000 });
  await page.waitForTimeout(400);

  const videoObj = page.video();
  await context.close();
  const rawWebmPath = await videoObj.path();
  await browser.close();

  console.log(`      Raw webm captured: ${path.basename(rawWebmPath)}`);

  // [3/3] High-bitrate broadcast muxing with neural audio
  console.log('[3/3] Muxing broadcast H.264 MP4 with neural narration...');
  const finalMp4 = path.join(outDir, 'test_scene_2_real_motion.mp4');

  const muxRes = spawnSync('ffmpeg', [
    '-y',
    '-i', rawWebmPath,
    '-i', audioPath,
    '-c:v', 'libx264',
    '-preset', 'medium',
    '-crf', '16',
    '-b:v', '6000k',
    '-pix_fmt', 'yuv420p',
    '-c:a', 'aac',
    '-b:a', '256k',
    '-shortest',
    '-movflags', '+faststart',
    finalMp4
  ], { stdio: 'pipe' });

  if (muxRes.status !== 0) {
    throw new Error(`FFmpeg muxing failed: ${muxRes.stderr.toString()}`);
  }

  console.log('\n======================================================');
  console.log(`🎉 REAL 2D RIGGED MOTION VIDEO READY!`);
  console.log(`   File: ${finalMp4}`);
  console.log('======================================================\n');

  // Extract inspection frames
  const framesDir = path.join(outDir, 'frames');
  if (!fs.existsSync(framesDir)) fs.mkdirSync(framesDir, { recursive: true });

  spawnSync('ffmpeg', [
    '-y', '-ss', '00:00:03.000', '-i', finalMp4,
    '-vframes', '1', path.join(framesDir, 'motion_scene2_frame_epiglottis.png')
  ]);

  spawnSync('ffmpeg', [
    '-y', '-ss', '00:00:08.500', '-i', finalMp4,
    '-vframes', '1', path.join(framesDir, 'motion_scene2_frame_peristalsis.png')
  ]);

  console.log('📸 Inspection frames extracted to aagron/output/frames/');
}

renderRealMotion().catch(err => {
  console.error('❌ Render Error:', err.message);
  process.exit(1);
});
