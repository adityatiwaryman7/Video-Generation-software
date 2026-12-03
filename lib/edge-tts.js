const fs = require('fs');
const { MsEdgeTTS, OUTPUT_FORMAT } = require('msedge-tts');

// Friendly name → Edge neural voice ID. Keep parity with elevenlabs.js where possible.
const VOICES = {
  brian: 'en-US-GuyNeural',       // calm documentary
  adam: 'en-US-DavisNeural',      // deeper authoritative
  rachel: 'en-US-AriaNeural',     // warm friendly
  sarah: 'en-US-JennyNeural',     // confident modern
  antoni: 'en-US-AndrewNeural',   // younger energetic
  // additional Edge voices, passable as-is
  emma: 'en-US-EmmaNeural',
  ryan: 'en-GB-RyanNeural',
  sonia: 'en-GB-SoniaNeural',
};

async function generateVoice({ text, voice = 'brian', outputPath, rate = '+0%', pitch = '+0Hz', retries = 3 }) {
  const voiceId = VOICES[String(voice).toLowerCase()] || voice;
  let lastErr;
  for (let attempt = 1; attempt <= retries; attempt++) {
    try {
      const tts = new MsEdgeTTS();
      await tts.setMetadata(voiceId, OUTPUT_FORMAT.AUDIO_24KHZ_96KBITRATE_MONO_MP3);

      const { audioStream } = tts.toStream(text, { rate, pitch });
      await new Promise((resolve, reject) => {
        const timer = setTimeout(() => {
          try { if (audioStream && audioStream.destroy) audioStream.destroy(); } catch (_) {}
          reject(new Error('Edge TTS socket timeout after 60s'));
        }, 60000);

        const out = fs.createWriteStream(outputPath);
        audioStream.on('data', chunk => out.write(chunk));
        audioStream.on('end', () => { clearTimeout(timer); out.end(); resolve(); });
        audioStream.on('error', err => {
          clearTimeout(timer);
          out.destroy();
          if (fs.existsSync(outputPath)) {
            try { fs.unlinkSync(outputPath); } catch (_) {}
          }
          reject(err);
        });
      });
      return outputPath;
    } catch (err) {
      lastErr = err;
      if (fs.existsSync(outputPath)) {
        try { fs.unlinkSync(outputPath); } catch (_) {}
      }
      if (attempt < retries) {
        await new Promise(r => setTimeout(r, attempt * 1500));
      }
    }
  }
  throw lastErr;
}

module.exports = { generateVoice, VOICES };
