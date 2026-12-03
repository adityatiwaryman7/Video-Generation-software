process.env.NODE_TLS_REJECT_UNAUTHORIZED = '0';
const fs = require('fs');
const path = require('path');
const { generateVoice } = require('../../lib/edge-tts');

async function main() {
  const jobPath = process.argv.slice(2).join(' ').trim();
  if (!jobPath || !fs.existsSync(jobPath)) {
    console.error('Job file not found:', jobPath);
    process.exit(1);
  }
  let job;
  try {
    job = JSON.parse(fs.readFileSync(jobPath, 'utf-8'));
  } catch (e) {
    console.error('Failed to parse job JSON:', e.message);
    process.exit(1);
  }

  const text = job.text;
  const voice = job.voice || 'en-US-ChristopherNeural';
  const outPath = job.outputPath;

  if (!text || !outPath) {
    console.error('Missing text or outputPath in job JSON');
    process.exit(1);
  }

  try {
    await generateVoice({ text, voice, outputPath: outPath });
    console.log('OK');
    process.exit(0);
  } catch (err) {
    console.error('TTS Error:', err.message);
    process.exit(1);
  }
}
main();
