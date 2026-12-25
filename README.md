# Faceless Viral Studio

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skills Standard](https://img.shields.io/badge/Standard-Agent%20Skills%20SKILL.md-blue.svg)](https://agentskills.io)
[![Platforms](https://img.shields.io/badge/Works%20With-Claude%20Code%20%7C%20Cursor%20%7C%20Codex%20%7C%20Copilot%20%7C%20Grok%20Bot-purple.svg)](#1-command-install)
[![Zero Dependencies](https://img.shields.io/badge/Python%203-Stdlib%20Only-orange.svg)](#whats-included-4-free-core-skills)
[![skills.sh Security Clean](https://img.shields.io/badge/skills.sh-Security%20Clean-brightgreen.svg)](#faq)

**Turn any AI coding agent into a high-retention Faceless YouTube Shorts, Reels & TikTok production studio — with deterministic Python validators, zero fluff, and 1-command install.**

Most AI video prompts give you *"Hey guys, in today's video..."* and walls of uneditable prose. **Faceless Viral Studio** replaces guesswork with exact numeric thresholds (7–14 word hooks scored 0–100, 3–5s pattern interrupts, -14 LUFS loudness, 9:16 UI safe boxes, and >=7.0:1 WCAG thumbnail contrast).

---

## The 6-Stage Faceless Video Factory Pipeline

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│  STAGE 0: Research & Validation (Pro)                                        │
│  niche-rpm-validator ──▶ outlier-competitor-teardown                         │
├──────────────────────────────────────────────────────────────────────────────┤
│  STAGE 1: Hook & Script Architecture  [FREE OPEN-SOURCE CORE]                │
│  viral-hook-architect (score_hook.py) ──▶ shorts-retention-scriptwriter      │
├──────────────────────────────────────────────────────────────────────────────┤
│  STAGE 2: Technical & CTR Pre-Flight  [FREE OPEN-SOURCE CORE]                │
│  ffmpeg-shorts-polisher (analyze_video_spec.py) ──▶ thumbnail-ctr-auditor    │
├──────────────────────────────────────────────────────────────────────────────┤
│  STAGE 3: Voice & Visual Production (Pro)                                    │
│  voiceover-pacing-director (wpm_timer.py) ──▶ ai-visual-prompt-director      │
├──────────────────────────────────────────────────────────────────────────────┤
│  STAGE 4: Captions, Motion & Sound (Pro)                                     │
│  kinetic-caption-designer (.ass/.srt) ──▶ motion-graphics ──▶ sfx-mapper     │
├──────────────────────────────────────────────────────────────────────────────┤
│  STAGE 5: Packaging, Forensics & Scale (Pro)                                 │
│  youtube-seo-packaging ──▶ retention-csv-autopsy ──▶ multi-platform-repurpose│
└──────────────────────────────────────────────────────────────────────────────┘
```

The **4 Free Core Skills** are 100% complete, uncrippled, and built to be used every single day.

---

## Before vs. After (Real `score_hook.py` Output)

> **Generic AI Hook (14/100 — Grade D):**
> *"Hey guys, in today's video we're going to talk about an amazing and crazy financial fraud scandal that happened in history."*
> Fails brevity (21 words / ~7.88s), opens with dead-air filler (*"hey guys"*, *"in today's video"*), and uses vague adjectives (*"amazing"*, *"crazy"*).

> **Faceless Viral Studio Hook (96/100 — Grade A+):**
> *"In 1995, one trader hid $1.3B—until one fax destroyed a 233-year-old bank."*
> 13 words (~4.88s), zero filler, 5 power triggers (`concrete_metric, money_figure, tension_trigger, curiosity_frame, specific_year`), paired with a 0.0s macro visual interrupt.

See the full side-by-side breakdown in **[examples/before-vs-after.md](examples/before-vs-after.md)**.

---

## 1-Command Install

Works out of the box with **Claude Code**, **Cursor**, **OpenAI Codex**, **GitHub Copilot**, and **Grok Bot**.

### Instant Install via `skills.sh` CLI (Recommended)
```bash
npx skills add PooryaaaTT/faceless-viral-studio
```

### macOS / Linux
```bash
# Install for all detected/supported platforms
./install.sh --all

# Or target a specific platform:
./install.sh --claude     # ~/.claude/skills/
./install.sh --cursor     # ~/.cursor/skills/
./install.sh --codex      # ~/.codex/skills/
./install.sh --copilot    # .github/skills/ (current repo)
./install.sh --grokbot    # ~/.grokbot/skills/
```

### Windows (PowerShell)
```powershell
.\install.ps1 -All
# Or: -Claude | -Cursor | -Codex | -Copilot | -GrokBot
```

---

## What's Included (4 Free Core Skills)

| # | Skill | What It Does | Deterministic Python Tool |
|---|---|---|---|
| 1 | **[viral-hook-architect](skills/viral-hook-architect/SKILL.md)** | Engineers 3-layer hooks (verbal + visual interrupt + curiosity gap) across 5 archetypes | `scripts/score_hook.py` (0–100 scorer) |
| 2 | **[shorts-retention-scriptwriter](skills/shorts-retention-scriptwriter/SKILL.md)** | 30–60s beat-by-beat vertical scripts with 3–5s pattern interrupts, midpoint re-hooks & seamless loops | `references/beat-templates.md` |
| 3 | **[ffmpeg-shorts-polisher](skills/ffmpeg-shorts-polisher/SKILL.md)** | 1080x1920 spec audit, -14 LUFS loudness, dead-air detection, Shorts/Reels/TikTok UI safe zones, NVENC/x264 commands | `scripts/analyze_video_spec.py` (ffprobe + safe-zone math) |
| 4 | **[thumbnail-ctr-auditor](skills/thumbnail-ctr-auditor/SKILL.md)** | 3-element rule, 160px mobile glance test, title non-redundancy check & 3 concept briefs | `scripts/check_thumbnail_spec.py` (WCAG contrast + PNG/JPG check) |

---

## Free Open-Source vs. Pro Pack (15 Skills Total)

Once you've locked your hook and script with the Free Core, the **Pro Pack** automates the rest of the factory — from high-RPM topic selection to voiceover timing, consistent AI visual prompts, animated `.ass` captions, SFX ducking maps, SEO packaging, and YouTube Studio retention CSV autopsies.

| Pipeline Capability | Free Open-Source (4 Skills) | [Pro Pack — 15 Skills](https://whop.com/rony-3434/faceless-viral-studio-pro) |
|---|:---:|:---:|
| 3-Second Hook Engineering + `score_hook.py` | Included | Included |
| 30–60s Retention Scriptwriter + Beat Templates | Included | Included |
| FFmpeg 9:16 Spec & Safe-Zone Validator | Included | Included |
| Thumbnail CTR & WCAG Contrast Auditor | Included | Included |
| High-RPM Niche & Outlier Validator (`score_niche.py`) | — | Included |
| Competitor Outlier Reverse-Engineering | — | Included |
| 12–35 Min Long-Form Documentary Architect | — | Included |
| Consistent AI Visual Style Bible & Scene Prompts | — | Included |
| Voiceover Pacing & TTS Markup (`wpm_timer.py`) | — | Included |
| Word-by-Word Kinetic Caption Generator (`.ass` / `.srt`) | — | Included |
| HyperFrames / Remotion Motion Graphics Blueprints | — | Included |
| Beat-Synced SFX & -22 dB Music Ducking Mapper | — | Included |
| YouTube SEO & Title A/B Linter (`lint_packaging.py`) | — | Included |
| YouTube Studio Retention CSV Autopsy (`analyze_retention_csv.py`) | — | Included |
| 1 Long-Form -> 5 Shorts + X Thread Repurposer | — | Included |

**[Unlock the Full 15-Skill Pro Pack + 9 Python Tools ->](https://whop.com/rony-3434/faceless-viral-studio-pro)**

---

## FAQ

**Do the Python scripts require pip packages or API keys?**
No. Every script uses Python 3 standard library only (with optional `ffprobe` when inspecting real MP4 files). Zero API keys, zero lock-in.

**Will this work with my existing editor (CapCut, Premiere, DaVinci, HyperFrames, Remotion, FFmpeg)?**
Yes. Outputs are clean Markdown production tables, copy-paste FFmpeg commands, and standard `.srt`/`.ass` subtitle files.

**Can I use these skills for client work or monetized channels?**
Yes. This open-source repository is MIT-licensed.

---

## Next Stage in the Pipeline
Try `viral-hook-architect` on your very next Short right now and run `score_hook.py` on your old opening line vs. the new one.
If this repo saves you hours or boosts your 3-second hold rate, **please drop a Star on GitHub** — and when you're ready to run all 6 stages end-to-end, grab **[Faceless Viral Studio Pro](https://whop.com/rony-3434/faceless-viral-studio-pro)**.
