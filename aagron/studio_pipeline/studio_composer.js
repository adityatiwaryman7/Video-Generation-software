const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const { generateVoice } = require('../../lib/edge-tts');

const WORK_DIR = path.resolve(__dirname, '../output/work_studio_master');
const OUT_DIR = path.resolve(__dirname, '../output');
const ASSETS_DIR = path.resolve(__dirname, 'assets');

if (!fs.existsSync(WORK_DIR)) fs.mkdirSync(WORK_DIR, { recursive: true });
if (!fs.existsSync(OUT_DIR)) fs.mkdirSync(OUT_DIR, { recursive: true });

function ffprobeDuration(filePath) {
  const r = spawnSync('ffprobe', [
    '-v', 'error',
    '-show_entries', 'format=duration',
    '-of', 'default=nw=1:nk=1',
    filePath
  ]);
  return parseFloat(r.stdout.toString().trim());
}

const SCENES = [
  {
    id: 'scene_1',
    title: '1. Ingestion & Chewing',
    image: path.join(ASSETS_DIR, 'scene_1_ingestion.jpg'),
    script: 'Digestion begins the moment we take that first delicious bite. Inside the mouth, our teeth crush the food while saliva lubricates and enzymes break down carbohydrates, shaping it into a soft, smooth bolus ready for swallowing.',
    zoompan: "zoompan=z='min(zoom+0.0012,1.25)':d=VAR_FRAMES:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30"
  },
  {
    id: 'scene_2',
    title: '2. The Oesophagus & Peristalsis',
    image: path.join(ASSETS_DIR, 'scene_2_oesophagus.jpg'),
    script: 'As we swallow, the epiglottis protects the windpipe, steering the food into the oesophagus. Here, rhythmic wave-like muscular contractions called peristalsis gently squeeze and propel the bolus straight down into the stomach.',
    zoompan: "zoompan=z='min(zoom+0.001,1.2)':d=VAR_FRAMES:x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(on/VAR_FRAMES)':s=1920x1080:fps=30"
  },
  {
    id: 'scene_3',
    title: '3. Muscular Churning & Gastric Acid',
    image: path.join(ASSETS_DIR, 'scene_3_stomach.jpg'),
    script: 'Inside the stomach, powerful muscular walls churn and mix the food with hydrochloric acid and gastric enzymes. This intense mechanical and chemical bath dissolves the meal into a nutrient-rich liquid called chyme.',
    zoompan: "zoompan=z='min(zoom+0.0015,1.28)':d=VAR_FRAMES:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30"
  },
  {
    id: 'scene_4',
    title: '4. Microscopic Villi & Cellular Absorption',
    image: path.join(ASSETS_DIR, 'scene_4_villi.jpg'),
    script: 'Finally, in the small intestine, millions of microscopic, finger-like villi dramatically expand the absorption surface. Vital glucose and amino acid molecules diffuse across the cell membrane directly into circulating blood capillaries, nourishing every cell in the human body.',
    zoompan: "zoompan=z='min(zoom+0.0012,1.22)':d=VAR_FRAMES:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30"
  }
];

function formatSrtTime(sec) {
  const totalMs = Math.round(sec * 1000);
  const hrs = Math.floor(totalMs / 3600000);
  const mins = Math.floor((totalMs % 3600000) / 60000);
  const secs = Math.floor((totalMs % 60000) / 1000);
  const ms = totalMs % 1000;
  return `${String(hrs).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')},${String(ms).padStart(3, '0')}`;
}

async function buildMasterpiece() {
  console.log('\n======================================================');
  console.log('🌟 PRODUCING STUDIO-GRADE 2D EDUCATIONAL MASTERPIECE');
  console.log('======================================================\n');

  const sceneClips = [];
  const srtEntries = [];
  let cumulativeTime = 0;

  for (let i = 0; i < SCENES.length; i++) {
    const sc = SCENES[i];
    console.log(`[${i + 1}/${SCENES.length}] Processing "${sc.title}"...`);

    // 1. Generate Natural Neural Voiceover
    const audioPath = path.join(WORK_DIR, `${sc.id}_audio.mp3`);
    console.log(`      Synthesizing natural neural narration (en-US-AndrewNeural)...`);
    await generateVoice({
      text: sc.script,
      voice: 'en-US-AndrewNeural',
      outputPath: audioPath
    });

    const duration = ffprobeDuration(audioPath);
    // Add small buffer so audio doesn't cut abruptly
    const totalSceneDur = duration + 0.8;
    const totalFrames = Math.ceil(totalSceneDur * 30);
    console.log(`      Duration: ${duration.toFixed(2)}s (${totalFrames} frames @ 30 FPS)`);

    // Record subtitle entry
    srtEntries.push({
      index: i + 1,
      start: formatSrtTime(cumulativeTime),
      end: formatSrtTime(cumulativeTime + duration + 0.4),
      text: sc.script
    });
    cumulativeTime += totalSceneDur;

    // 2. Render Cinematic Animated Motion Clip with Ken Burns & Camera Pan
    const clipPath = path.join(WORK_DIR, `${sc.id}_clip.mp4`);
    console.log(`      Rendering cinematic camera motion...`);
    const zoompanFilter = sc.zoompan.replace(/VAR_FRAMES/g, totalFrames);

    const filterComplex = [
      `[0:v]scale=2560:1440,${zoompanFilter},setsar=1,format=yuv420p[v]`
    ].join(';');

    const ffRes = spawnSync('ffmpeg', [
      '-y',
      '-loop', '1', '-i', sc.image,
      '-i', audioPath,
      '-filter_complex', filterComplex,
      '-map', '[v]',
      '-map', '1:a',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-b:v', '6000k',
      '-c:a', 'aac', '-b:a', '256k',
      '-t', totalSceneDur.toFixed(3),
      clipPath
    ], { stdio: 'pipe' });

    if (ffRes.status !== 0) {
      throw new Error(`Failed to render clip for ${sc.id}: ${ffRes.stderr.toString()}`);
    }

    sceneClips.push(clipPath);
    console.log(`      ✅ Scene clip generated: ${path.basename(clipPath)}`);
  }

  // 3. Write Master Subtitles
  const masterSrtPath = path.join(OUT_DIR, 'studio_digestive_masterpiece.srt');
  let srtContent = '';
  for (const e of srtEntries) {
    srtContent += `${e.index}\n${e.start} --> ${e.end}\n${e.text}\n\n`;
  }
  fs.writeFileSync(masterSrtPath, srtContent, 'utf8');
  console.log(`\n📝 Subtitles exported to: ${path.basename(masterSrtPath)}`);

  // 4. Concatenate All Scenes into Broadcast Master MP4
  console.log('\n[Conductor] Concatenating scenes into continuous broadcast master...');
  const concatListFile = path.join(WORK_DIR, 'concat_list.txt');
  const fileLines = sceneClips.map(c => `file '${c.replace(/\\/g, '/')}'`).join('\n');
  fs.writeFileSync(concatListFile, fileLines, 'utf8');

  const finalMp4 = path.join(OUT_DIR, 'studio_digestive_masterpiece.mp4');
  const concatRes = spawnSync('ffmpeg', [
    '-y',
    '-f', 'concat',
    '-safe', '0',
    '-i', concatListFile,
    '-c', 'copy',
    '-movflags', '+faststart',
    finalMp4
  ], { stdio: 'pipe' });

  if (concatRes.status !== 0) {
    throw new Error(`Concatenation failed: ${concatRes.stderr.toString()}`);
  }

  const finalDur = ffprobeDuration(finalMp4);
  console.log('\n======================================================');
  console.log(`🎉 STUDIO MASTERPIECE VIDEO READY!`);
  console.log(`   File: ${finalMp4}`);
  console.log(`   Resolution: 1920x1080 Full HD (30 FPS)`);
  console.log(`   Duration: ${finalDur.toFixed(2)}s`);
  console.log(`   Bitrate: High-bitrate broadcast H.264 + 256k AAC`);
  console.log('======================================================\n');
}

buildMasterpiece().catch(err => {
  console.error('\n❌ Studio Render Error:', err.message);
  process.exit(1);
});
