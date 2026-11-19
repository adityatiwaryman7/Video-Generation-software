const path = require('path');
const fs = require('fs');
const { spawnSync } = require('child_process');
const { chromium } = require('../../../lib/node_modules/playwright');
const { OfflineAudioEngine } = require('../audio/offline-tts');
const { MotionEngine } = require('./motion-engine');

class AagronExporter {
  constructor(options = {}) {
    this.width = options.width || 1920;
    this.height = options.height || 1080;
    this.outputDir = options.outputDir || path.resolve(__dirname, '../../output');
    this.audioEngine = new OfflineAudioEngine(path.join(this.outputDir, 'audio_cache'));
    this.motionEngine = new MotionEngine({ width: this.width, height: this.height });
  }

  /**
   * Complete end-to-end rendering pipeline driven entirely by spec data
   */
  async renderLesson(spec, options = {}) {
    const topicSlug = spec.topicId;
    const workDir = path.join(this.outputDir, `work_${topicSlug}`);
    if (!fs.existsSync(workDir)) fs.mkdirSync(workDir, { recursive: true });

    const finalMp4 = options.outputPath || path.join(this.outputDir, `${topicSlug}.mp4`);
    const finalSrt = path.join(this.outputDir, `${topicSlug}.srt`);

    console.log(`\n======================================================`);
    console.log(`🎬 AAGRON RENDERER: ${spec.board} Class ${spec.class} ${spec.subject}`);
    console.log(`   Topic: "${spec.topic}"`);
    console.log(`======================================================`);

    // 1. Process Offline Audio Segments
    console.log(`[1/4] Processing ${spec.narrationSegments.length} narration segments (Offline TTS / Audio)...`);
    const processedAudio = await this.audioEngine.processSegments(spec.narrationSegments, {
      baseDir: options.baseDir || process.cwd(),
      defaultVoice: options.voice || 'Microsoft David Desktop'
    });

    // 2. Concat Master Soundtrack & Generate Subtitles
    const masterAudioPath = path.join(workDir, 'master_voice.mp3');
    const { totalDuration } = this.audioEngine.concatSegments(processedAudio, masterAudioPath);
    this.audioEngine.generateSubtitles(processedAudio, finalSrt);
    console.log(`      Total Audio Duration: ${totalDuration.toFixed(2)}s`);
    console.log(`      Synchronized Subtitles generated: ${path.basename(finalSrt)}`);

    // 3. Generate Data-Driven Motion HTML Canvas
    console.log(`[2/4] Assembling 2D vector animation canvas (1920x1080 Full HD)...`);
    const htmlContent = this.motionEngine.generateHtml(spec, processedAudio);
    const htmlFile = path.join(workDir, 'canvas.html');
    fs.writeFileSync(htmlFile, htmlContent, 'utf8');

    // 4. Record Animation via Headless Browser at 1080p Retina DPI
    console.log(`[3/4] Recording continuous 2D motion in headless browser...`);
    const rawDir = path.join(workDir, 'raw');
    if (fs.existsSync(rawDir)) fs.rmSync(rawDir, { recursive: true });
    fs.mkdirSync(rawDir, { recursive: true });

    const browser = await chromium.launch();
    const context = await browser.newContext({
      viewport: { width: this.width, height: this.height },
      deviceScaleFactor: 2,
      recordVideo: { dir: rawDir, size: { width: this.width, height: this.height } }
    });

    const page = await context.newPage();
    page.on('console', msg => console.log('      [Browser Console]', msg.text()));
    page.on('pageerror', err => console.error('      [Browser Error]', err.message));

    await page.goto('file://' + path.resolve(htmlFile));
    await page.waitForLoadState('networkidle');

    // Wait for the animation to set window.__done = true
    const maxTimeoutMs = (totalDuration + 25) * 1000;
    await page.waitForFunction(() => window.__done === true, null, { timeout: maxTimeoutMs });
    await page.waitForTimeout(400);

    const videoObj = page.video();
    await context.close();
    const rawWebmPath = await videoObj.path();
    await browser.close();

    // 5. High-Bitrate Broadcast Muxing via FFmpeg
    console.log(`[4/4] Muxing broadcast H.264 video with master soundtrack...`);
    const ffmpegRes = spawnSync('ffmpeg', [
      '-y', '-i', rawWebmPath, '-i', masterAudioPath,
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '16', '-b:v', '6000k',
      '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest',
      finalMp4
    ], { stdio: 'inherit' });

    if (ffmpegRes.status !== 0) {
      throw new Error(`Final FFmpeg muxing failed for ${finalMp4}`);
    }

    console.log(`✅ Finished: ${finalMp4} (${totalDuration.toFixed(2)}s)`);

    return {
      mp4Path: finalMp4,
      srtPath: finalSrt,
      duration: totalDuration,
      chaptersCount: spec.chapters.length
    };
  }
}

module.exports = { AagronExporter };
