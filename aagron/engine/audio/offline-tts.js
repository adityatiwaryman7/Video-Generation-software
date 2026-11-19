const fs = require('fs');
const path = require('path');
const os = require('os');
const crypto = require('crypto');
const { spawnSync } = require('child_process');

function ffprobeDuration(filePath) {
  if (!fs.existsSync(filePath)) throw new Error(`Audio file not found: ${filePath}`);
  const r = spawnSync('ffprobe', [
    '-v', 'error',
    '-show_entries', 'format=duration',
    '-of', 'default=nw=1:nk=1',
    filePath
  ]);
  const dur = parseFloat(r.stdout.toString().trim());
  if (isNaN(dur)) throw new Error(`Failed to measure duration for: ${filePath}`);
  return dur;
}

function computeAudioHash(text, voice = 'default', rate = 0) {
  return crypto.createHash('sha256').update(`${voice}|${rate}|${text}`).digest('hex').slice(0, 20);
}

class OfflineAudioEngine {
  constructor(cacheDir) {
    this.cacheDir = cacheDir || path.resolve(__dirname, '../../output/audio_cache');
    if (!fs.existsSync(this.cacheDir)) fs.mkdirSync(this.cacheDir, { recursive: true });
  }

  /**
   * Synthesize offline speech using Windows System.Speech.Synthesis (SAPI)
   */
  async synthesizeSAPI({ text, voice = 'Microsoft David Desktop', rate = 0, outputPath }) {
    const escapedText = text.replace(/'/g, "''").replace(/[\r\n]+/g, ' ');
    const wavTemp = outputPath.replace(/\.mp3$/, '.wav');

    const psScript = `
      Add-Type -AssemblyName System.Speech;
      $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer;
      $voices = $synth.GetInstalledVoices();
      $selected = $voices | Where-Object { $_.VoiceInfo.Name -like '*${voice}*' };
      if ($selected) {
        $synth.SelectVoice($selected[0].VoiceInfo.Name);
      }
      $synth.Rate = ${rate};
      $synth.SetOutputToWaveFile('${wavTemp.replace(/\\/g, '\\\\')}');
      $synth.Speak('${escapedText}');
      $synth.Dispose();
    `;

    const ps = spawnSync('powershell', ['-NoProfile', '-NonInteractive', '-Command', psScript], {
      windowsHide: true,
      stdio: 'pipe'
    });

    if (ps.status !== 0 || !fs.existsSync(wavTemp)) {
      throw new Error(`Offline SAPI TTS failed: ${ps.stderr ? ps.stderr.toString() : 'Unknown error'}`);
    }

    // Convert to normalized MP3
    const ffmpegRes = spawnSync('ffmpeg', [
      '-y', '-i', wavTemp,
      '-c:a', 'libmp3lame', '-b:a', '192k', '-ar', '44100',
      outputPath
    ], { stdio: 'pipe' });

    try { fs.unlinkSync(wavTemp); } catch (_) {}

    if (ffmpegRes.status !== 0) {
      throw new Error(`FFmpeg audio conversion failed: ${ffmpegRes.stderr ? ffmpegRes.stderr.toString() : ''}`);
    }

    return outputPath;
  }

  /**
   * Process all narration segments: pre-recorded audio or offline TTS
   */
  async processSegments(segments, options = {}) {
    const results = [];
    const baseDir = options.baseDir || process.cwd();

    for (let i = 0; i < segments.length; i++) {
      const seg = segments[i];
      let audioPath;
      let duration;

      if (seg.audioFile) {
        // Mode 1: Pre-recorded audio file provided
        const candidate = path.isAbsolute(seg.audioFile)
          ? seg.audioFile
          : path.resolve(baseDir, seg.audioFile);
        if (!fs.existsSync(candidate)) {
          throw new Error(`Pre-recorded audio file missing: ${seg.audioFile}`);
        }
        audioPath = candidate;
        duration = ffprobeDuration(audioPath);
      } else {
        // Mode 2: Offline TTS synthesis (Windows SAPI)
        const voice = (seg.voiceInstructions && seg.voiceInstructions.voice) || options.defaultVoice || 'Microsoft David Desktop';
        const rate = (seg.voiceInstructions && seg.voiceInstructions.rate) || 0;
        const hash = computeAudioHash(seg.text, voice, rate);
        const cachedPath = path.join(this.cacheDir, `${hash}.mp3`);

        if (fs.existsSync(cachedPath)) {
          audioPath = cachedPath;
        } else {
          await this.synthesizeSAPI({
            text: seg.text,
            voice,
            rate,
            outputPath: cachedPath
          });
          audioPath = cachedPath;
        }
        duration = ffprobeDuration(audioPath);
      }

      results.push({
        id: seg.id,
        chapterId: seg.chapterId,
        text: seg.text,
        audioPath,
        duration,
        synchronizationCues: seg.synchronizationCues || []
      });
    }

    return results;
  }

  /**
   * Concat all segment audio tracks into a master soundtrack
   */
  concatSegments(processedSegments, outputPath) {
    const concatList = path.join(path.dirname(outputPath), `concat_${Date.now()}.txt`);
    const fileEntries = processedSegments.map(s => `file '${s.audioPath.replace(/'/g, "'\\''")}'`).join('\n') + '\n';
    fs.writeFileSync(concatList, fileEntries);

    const r = spawnSync('ffmpeg', [
      '-y', '-f', 'concat', '-safe', '0',
      '-i', concatList,
      '-c:a', 'libmp3lame', '-b:a', '192k', '-ar', '44100',
      outputPath
    ], { stdio: 'pipe' });

    try { fs.unlinkSync(concatList); } catch (_) {}

    if (r.status !== 0) {
      throw new Error(`FFmpeg concat failed: ${r.stderr ? r.stderr.toString() : ''}`);
    }

    const totalDur = ffprobeDuration(outputPath);
    return { outputPath, totalDuration: totalDur };
  }

  /**
   * Generate standard SRT subtitles
   */
  generateSubtitles(processedSegments, outputPath) {
    let srt = '';
    let currentTime = 0;

    function formatTime(sec) {
      const totalMs = Math.round(sec * 1000);
      const hrs = Math.floor(totalMs / 3600000);
      const mins = Math.floor((totalMs % 3600000) / 60000);
      const secs = Math.floor((totalMs % 60000) / 1000);
      const ms = totalMs % 1000;
      return `${String(hrs).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')},${String(ms).padStart(3, '0')}`;
    }

    for (let i = 0; i < processedSegments.length; i++) {
      const seg = processedSegments[i];
      const start = currentTime;
      const end = currentTime + seg.duration;
      srt += `${i + 1}\n${formatTime(start)} --> ${formatTime(end)}\n${seg.text}\n\n`;
      currentTime = end;
    }

    fs.writeFileSync(outputPath, srt, 'utf8');
    return outputPath;
  }
}

module.exports = { OfflineAudioEngine, ffprobeDuration };
