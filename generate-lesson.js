#!/usr/bin/env node
/**
 * Aagron Educational Video Generator — Lightweight Topic Configuration CLI
 * 
 * Prepares a structured project configuration and AI agent prompt for any curriculum topic.
 * 
 * Usage:
 *   node generate-lesson.js --board CBSE --class 7 --subject Science --topic "Photosynthesis" --language English --duration "4-6"
 * 
 * Or run without arguments for interactive prompt mode.
 */

const fs = require('fs');
const path = require('path');
const readline = require('readline');

function slugify(text) {
  return text
    .toString()
    .toLowerCase()
    .trim()
    .replace(/\s+/g, '-')
    .replace(/[^\w\-]+/g, '')
    .replace(/\-\-+/g, '-');
}

const VOICE_MAP = {
  english: 'brian',
  hindi: 'hi-IN-MadhurNeural',
  spanish: 'es-ES-AlvaroNeural',
  french: 'fr-FR-HenriNeural',
  german: 'de-DE-ConradNeural'
};

async function promptUser(question, defaultVal) {
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
  });
  return new Promise(resolve => {
    rl.question(`${question} [${defaultVal}]: `, answer => {
      rl.close();
      resolve(answer.trim() || defaultVal);
    });
  });
}

function parseArgs() {
  const args = {};
  for (let i = 2; i < process.argv.length; i++) {
    if (process.argv[i].startsWith('--')) {
      const key = process.argv[i].slice(2);
      const val = process.argv[i + 1] && !process.argv[i + 1].startsWith('--') ? process.argv[++i] : true;
      args[key] = val;
    }
  }
  return args;
}

async function main() {
  const cliArgs = parseArgs();

  console.log('\n======================================================');
  console.log('🎓 AAGRON EDUCATIONAL VIDEO GENERATOR — TOPIC SETUP');
  console.log('======================================================\n');

  const board = cliArgs.board || await promptUser('Educational Board (e.g., CBSE, ICSE, State)', 'CBSE');
  const grade = cliArgs.class || await promptUser('Class / Grade (e.g., 6, 7, 8, 10)', '7');
  const subject = cliArgs.subject || await promptUser('Subject (e.g., Science, Mathematics, History)', 'Science');
  const topic = cliArgs.topic || await promptUser('Topic Title', 'Human Digestive System');
  const language = cliArgs.language || await promptUser('Language (e.g., English, Hindi)', 'English');
  const duration = cliArgs.duration || await promptUser('Target Duration in minutes (e.g., 4-6)', '4-6');

  const slug = slugify(`${subject}-${topic}`);
  const targetDir = path.resolve('output', slug);

  if (!fs.existsSync(targetDir)) {
    fs.mkdirSync(targetDir, { recursive: true });
  }

  const voice = VOICE_MAP[language.toLowerCase()] || 'brian';

  // Create initial config.json
  const config = {
    title: `${board} Class ${grade} ${subject}: ${topic}`,
    board,
    class: grade,
    subject,
    topic,
    language,
    targetDurationMinutes: duration,
    voice,
    html: `output/${slug}/page.html`,
    scriptSegments: []
  };

  const configPath = path.join(targetDir, 'config.json');
  fs.writeFileSync(configPath, JSON.stringify(config, null, 2));

  // Create AI Agent Prompt File
  const promptMd = `# Educational Video Task: ${topic}

**Curriculum Context:**
- **Board:** ${board}
- **Class / Grade:** ${grade}
- **Subject:** ${subject}
- **Topic:** ${topic}
- **Language:** ${language}
- **Target Duration:** ${duration} minutes
- **Voice:** ${voice}
- **Project Directory:** \`output/${slug}/\`

## Instructions for AI Coding Agent:
1. Research the grade-appropriate syllabus for ${board} Class ${grade} ${subject} on "${topic}".
2. Write a complete educational script split into 7-10 logical narration segments in \`output/${slug}/script.txt\`.
3. Update \`output/${slug}/config.json\` with the \`scriptSegments\` array.
4. Create a custom 1280x720 SVG/GSAP animation in \`output/${slug}/page.html\` satisfying the explainer-video contract:
   - Viewport: 1280x720
   - Load GSAP 3
   - Sync scene timing using \`window.__SEGMENT_DURATIONS\`
   - Set \`window.__done = true\` upon completion
5. Run the existing video pipeline:
   \`\`\`bash
   node lib/pipeline.js --config output/${slug}/config.json --out output/${slug}/${slug}.mp4
   \`\`\`
6. Verify output with FFprobe and extract inspection frames.
`;

  const promptPath = path.join(targetDir, 'agent-prompt.md');
  fs.writeFileSync(promptPath, promptMd);

  console.log(`\n✅ Project successfully prepared at: output/${slug}/`);
  console.log(`   - Config:       ${path.relative(process.cwd(), configPath)}`);
  console.log(`   - Agent Prompt: ${path.relative(process.cwd(), promptPath)}`);
  console.log('\nTo generate the video for this topic:');
  console.log(`1. Provide 'output/${slug}/agent-prompt.md' to the AI coding agent.`);
  console.log(`2. The agent will craft the topic animations and run:\n   node lib/pipeline.js --config output/${slug}/config.json --out output/${slug}/${slug}.mp4\n`);
}

main().catch(console.error);
