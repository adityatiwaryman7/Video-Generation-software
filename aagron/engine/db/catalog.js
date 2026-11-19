const { DatabaseSync } = require('node:sqlite');
const path = require('path');
const fs = require('fs');
const crypto = require('crypto');

class AagronCatalog {
  constructor(dbPath) {
    this.dbPath = dbPath || path.resolve(__dirname, '../../output/catalog.db');
    const dir = path.dirname(this.dbPath);
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
    this.db = new DatabaseSync(this.dbPath);
    this.initTables();
  }

  initTables() {
    this.db.exec(`
      CREATE TABLE IF NOT EXISTS lessons (
        topic_id TEXT PRIMARY KEY,
        board TEXT NOT NULL,
        class_level TEXT NOT NULL,
        subject TEXT NOT NULL,
        topic TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'DRAFT',
        spec_json TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
      );

      CREATE TABLE IF NOT EXISTS topic_aliases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic_id TEXT NOT NULL,
        alias TEXT NOT NULL COLLATE NOCASE,
        FOREIGN KEY (topic_id) REFERENCES lessons(topic_id) ON DELETE CASCADE
      );

      CREATE TABLE IF NOT EXISTS render_cache (
        topic_id TEXT PRIMARY KEY,
        spec_hash TEXT NOT NULL,
        mp4_path TEXT NOT NULL,
        duration REAL NOT NULL,
        rendered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (topic_id) REFERENCES lessons(topic_id) ON DELETE CASCADE
      );

      CREATE TABLE IF NOT EXISTS audio_cache (
        hash_key TEXT PRIMARY KEY,
        engine TEXT NOT NULL,
        voice TEXT NOT NULL,
        text TEXT NOT NULL,
        audio_path TEXT NOT NULL,
        duration REAL NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
      );

      CREATE INDEX IF NOT EXISTS idx_topic_alias ON topic_aliases(alias);
      CREATE INDEX IF NOT EXISTS idx_lessons_lookup ON lessons(board, class_level, subject, topic);
    `);
  }

  computeHash(specObj) {
    const raw = typeof specObj === 'string' ? specObj : JSON.stringify(specObj);
    return crypto.createHash('sha256').update(raw).digest('hex');
  }

  registerLesson(spec) {
    const topicId = spec.topicId;
    const board = spec.board;
    const classLevel = String(spec.class);
    const subject = spec.subject;
    const topic = spec.topic;
    const status = spec.status || 'APPROVED';
    const specJson = JSON.stringify(spec);

    // Upsert lesson
    const upsertStmt = this.db.prepare(`
      INSERT INTO lessons (topic_id, board, class_level, subject, topic, status, spec_json, updated_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
      ON CONFLICT(topic_id) DO UPDATE SET
        board=excluded.board,
        class_level=excluded.class_level,
        subject=excluded.subject,
        topic=excluded.topic,
        status=excluded.status,
        spec_json=excluded.spec_json,
        updated_at=CURRENT_TIMESTAMP
    `);
    upsertStmt.run(topicId, board, classLevel, subject, topic, status, specJson);

    // Update aliases
    this.db.prepare(`DELETE FROM topic_aliases WHERE topic_id = ?`).run(topicId);
    const insAlias = this.db.prepare(`INSERT INTO topic_aliases (topic_id, alias) VALUES (?, ?)`);
    insAlias.run(topicId, topic.toLowerCase());
    if (Array.isArray(spec.aliases)) {
      for (const al of spec.aliases) {
        insAlias.run(topicId, al.trim().toLowerCase());
      }
    }
    return { success: true, topicId };
  }

  search(query, filters = {}) {
    const qClean = query ? query.trim().toLowerCase() : '';
    
    // First try exact alias match
    const aliasRows = this.db.prepare(`
      SELECT l.topic_id, l.board, l.class_level, l.subject, l.topic, l.status, l.spec_json, rc.mp4_path, rc.duration
      FROM topic_aliases a
      JOIN lessons l ON a.topic_id = l.topic_id
      LEFT JOIN render_cache rc ON l.topic_id = rc.topic_id
      WHERE a.alias = ?
    `).all(qClean);

    if (aliasRows.length > 0) {
      return this.formatRows(aliasRows, filters);
    }

    // Try substring matching
    const likeRows = this.db.prepare(`
      SELECT DISTINCT l.topic_id, l.board, l.class_level, l.subject, l.topic, l.status, l.spec_json, rc.mp4_path, rc.duration
      FROM lessons l
      LEFT JOIN topic_aliases a ON l.topic_id = a.topic_id
      LEFT JOIN render_cache rc ON l.topic_id = rc.topic_id
      WHERE l.topic LIKE ? OR a.alias LIKE ? OR l.topic_id LIKE ?
    `).all(`%${qClean}%`, `%${qClean}%`, `%${qClean}%`);

    return this.formatRows(likeRows, filters);
  }

  formatRows(rows, filters = {}) {
    return rows.filter(r => {
      if (filters.board && r.board.toLowerCase() !== filters.board.toLowerCase()) return false;
      if (filters.classLevel && String(r.class_level) !== String(filters.classLevel)) return false;
      if (filters.subject && r.subject.toLowerCase() !== filters.subject.toLowerCase()) return false;
      return true;
    }).map(r => ({
      topicId: r.topic_id,
      board: r.board,
      classLevel: r.class_level,
      subject: r.subject,
      topic: r.topic,
      status: r.status,
      spec: JSON.parse(r.spec_json),
      cachedMp4: r.mp4_path,
      duration: r.duration
    }));
  }

  getLesson(topicId) {
    const row = this.db.prepare(`
      SELECT l.topic_id, l.board, l.class_level, l.subject, l.topic, l.status, l.spec_json, rc.mp4_path, rc.duration
      FROM lessons l
      LEFT JOIN render_cache rc ON l.topic_id = rc.topic_id
      WHERE l.topic_id = ?
    `).all(topicId)[0];

    if (!row) return null;
    return {
      topicId: row.topic_id,
      board: row.board,
      classLevel: row.class_level,
      subject: row.subject,
      topic: row.topic,
      status: row.status,
      spec: JSON.parse(row.spec_json),
      cachedMp4: row.mp4_path,
      duration: row.duration
    };
  }

  listLessons() {
    const rows = this.db.prepare(`
      SELECT l.topic_id, l.board, l.class_level, l.subject, l.topic, l.status, rc.mp4_path, rc.duration
      FROM lessons l
      LEFT JOIN render_cache rc ON l.topic_id = rc.topic_id
      ORDER BY l.board, l.class_level, l.subject, l.topic
    `).all();

    return rows.map(r => ({
      topicId: r.topic_id,
      board: r.board,
      classLevel: r.class_level,
      subject: r.subject,
      topic: r.topic,
      status: r.status,
      isRendered: !!r.mp4_path && fs.existsSync(r.mp4_path),
      mp4Path: r.mp4_path,
      duration: r.duration
    }));
  }

  saveRenderCache(topicId, specHash, mp4Path, duration) {
    this.db.prepare(`
      INSERT INTO render_cache (topic_id, spec_hash, mp4_path, duration, rendered_at)
      VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
      ON CONFLICT(topic_id) DO UPDATE SET
        spec_hash=excluded.spec_hash,
        mp4_path=excluded.mp4_path,
        duration=excluded.duration,
        rendered_at=CURRENT_TIMESTAMP
    `).run(topicId, specHash, mp4Path, duration);
  }

  getRenderCache(topicId) {
    const row = this.db.prepare(`SELECT * FROM render_cache WHERE topic_id = ?`).all(topicId)[0];
    if (row && fs.existsSync(row.mp4_path)) return row;
    return null;
  }

  saveAudioCache(hashKey, engine, voice, text, audioPath, duration) {
    this.db.prepare(`
      INSERT INTO audio_cache (hash_key, engine, voice, text, audio_path, duration)
      VALUES (?, ?, ?, ?, ?, ?)
      ON CONFLICT(hash_key) DO UPDATE SET
        audio_path=excluded.audio_path,
        duration=excluded.duration
    `).run(hashKey, engine, voice, text, audioPath, duration);
  }

  getAudioCache(hashKey) {
    const row = this.db.prepare(`SELECT * FROM audio_cache WHERE hash_key = ?`).all(hashKey)[0];
    if (row && fs.existsSync(row.audio_path)) return row;
    return null;
  }
}

module.exports = { AagronCatalog };
