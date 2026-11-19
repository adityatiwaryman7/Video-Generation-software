process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';
const path = require('path');
const { generateVoice } = require('../../lib/edge-tts');

async function main() {
  const args = process.argv.slice(2);
  const text = args[0];
  const voice = args[1] || 'en-US-AndrewNeural';
  const outPath = args[2];

  if (!text || !outPath) {
    console.error('Usage: node synthesize_voice.js <text> <voice> <outPath>');
    process.exit(1);
  }

  try {
    await generateVoice({ text, voice, outputPath: outPath });
    console.log('OK');
  } catch (err) {
    console.error('TTS Error:', err.message);
    process.exit(1);
  }
}
main();
