# AAGRON SMART BOARD MIGRATION AUDIT: KEEP / REMOVE / ARCHIVE CLASSIFICATION

**Date:** 2026-11-20  
**Migration Branch:** `migration/smart-board`  
**Architect:** Aagron Principal Systems Architect  

---

## 1. Executive Summary & Recovery Point
- **Git Baseline Commit:** `Baseline recovery checkpoint before Smart Board migration`
- **Migration Branch:** `migration/smart-board`
- **Existing Baseline Test Results:** `8 / 8 Tests Passed` (`aagron/tests/aagron.test.js`)
- **Active Rendering Backend Prior to Migration:** Hybrid Playwright + Headless Chromium canvas screen recording with SAPI / Edge-TTS audio.
- **Migration Target:** Manim Community Edition automated Whiteboard/Blackboard teaching platform with progressive handwriting, typeset mathematical transformations, procedural diagrams, Pango Unicode Devanagari Hindi support, and natural neural voice synchronization.

---

## 2. File-by-File Classification & Decision Matrix

| File | Purpose | Keep/Modify/Archive/Delete Candidate | Dependencies | Action Taken | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `aagron/lessons/cbse-7-math-pythagoras.json` | Approved lesson spec for CBSE Class 7 Math | **Keep** | Catalog, DB | Kept in active registry | Reusable curriculum content; verified pedagogical integrity. |
| `aagron/lessons/cbse-7-science-digestive-master.json` | Approved lesson spec for CBSE Class 7 Biology | **Keep** | Catalog, DB | Kept in active registry | High-fidelity reference lesson data for biology migration. |
| `aagron/lessons/cbse-7-science-heart-circulation.json` | Approved lesson spec for Circulatory System | **Keep** | Catalog, DB | Kept in active registry | Core curriculum lesson. |
| `aagron/lessons/cbse-9-physics-projectile.json` | Approved lesson spec for CBSE Class 9 Physics | **Keep** | Catalog, DB | Kept in active registry | Physics curriculum reference for motion & formulas. |
| `aagron/lessons/cbse-8-chemistry-water.json` | Approved lesson spec for Chemistry | **Keep** | Catalog, DB | Kept in active registry | Chemical reactions curriculum reference. |
| `aagron/lessons/cbse-7-history-silk-road.json` | Approved lesson spec for History | **Keep** | Catalog, DB | Kept in active registry | Historical timeline curriculum reference. |
| `aagron/lessons/cbse-7-geography-water-cycle.json` | Approved lesson spec for Geography | **Keep** | Catalog, DB | Kept in active registry | Geography curriculum reference. |
| `aagron/engine/schema/lesson-spec.json` | Schema validation for educational specifications | **Modify** | Lesson Validator | Extended for Board Actions | Add `board_actions`, `theme`, and language parameters. |
| `aagron/engine/validator/lesson-validator.js` | Validates lesson structure & integrity | **Modify** | Schema | Updated to support board action types | Enforces schema validation on new teaching steps. |
| `aagron/engine/db/catalog.js` | SQLite curriculum catalog, search & cache | **Modify** | SQLite, FS | Updated cache key with renderer version | Add renderer version (`smart-board-manim-v1`) to cache keys to prevent stale slide playback. |
| `aagron/engine/audio/offline-tts.js` | Offline Windows SAPI & TTS adapter | **Keep & Wrap** | Windows SAPI, FS | Reused as diagnostic/offline voice adapter | Useful offline fallback; wrap alongside Edge/Piper neural speech. |
| `lib/edge-tts.js` | Edge Neural TTS provider (English & Hindi) | **Keep & Upgrade** | msedge-tts, FS | Integrated into Manim speech adapter | Provides zero-cost natural human narration for en/hi. |
| `aagron/cli/aagron.js` | Main student CLI entry point | **Modify** | Catalog, Renderer | Integrated with Smart Board backend | Add `--board-theme` (whiteboard/blackboard), `--lang` (en/hi), and call Manim Smart Board engine. |
| `aagron/cli/aagron-admin.js` | Admin lesson package management CLI | **Keep** | Catalog, Validator | Kept active | Allows curriculum creators to import & validate board lessons. |
| `aagron/engine/renderer/motion-engine.js` | Legacy HTML/SVG canvas motion generator | **Archive Candidate** | GSAP, Playwright | Retained for reference, bypassed in default path | Generates slide-like SVG elements; replaced by Manim board engine. |
| `aagron/engine/renderer/exporter.js` | Legacy Playwright screen-recording pipeline | **Archive Candidate** | Playwright, Chromium | Retained for reference, bypassed in default path | Canvas recorder replaced by Manim programmatic vector renderer. |
| `aagron/engine/renderer/components/*` | Procedural SVG shape generators | **Archive Candidate** | None | Retained on migration branch | Replaced by Manim procedural mobjects. |
| `aagron/studio_pipeline/*` | Image-based Ken Burns & canvas prototypes | **Archive** | FFmpeg, Canvas | Kept in `archive/legacy_studio_pipeline` | Served as visual quality reference; superseded by Smart Board engine. |
| `smart_board/*` | New Manim Smart Board Animation Engine | **New Core Package** | Manim, SymPy, Edge-TTS, Pango | **Newly Created** | High-performance Whiteboard/Blackboard digital teaching platform. |

---

## 3. Cache Versioning Policy
All cache entries are stored with a composite SHA256 key:
$$\text{CacheKey} = \text{SHA256}(\text{topicId} + \text{specHash} + \text{language} + \text{boardTheme} + \text{rendererVersion})$$
Where:
- `rendererVersion` = `"smart_board_manim_v1"`
This completely prevents old slide-based MP4s from being returned when the user requests a Smart Board video.
