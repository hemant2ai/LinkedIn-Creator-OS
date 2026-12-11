# LinkedIn Creator OS — Local-First Carousel, Export & Pre-Flight Toolkit

![LinkedIn Creator OS Architecture](assets/creator_os_blueprint_v2.svg)

**[Launch Live Web Studio (GitHub Pages)](https://hemant2ai.github.io/LinkedIn-Creator-OS/)** · No account · No `npm` · No `pip install`

A **zero-dependency, local-first toolkit** for LinkedIn creators, developers, and job seekers. **No scraping, no cookies, and no browser automation** — every tool runs locally in your browser or Python CLI on text you paste or official LinkedIn archives you export yourself.

---

## Outcome Previews (Actual Live UI)

### 1. `1080x1350` PDF Carousel Studio (Browser + CLI)
Write Markdown slides (`---` separated), pick a theme, preview every 4:5 slide live, and export a multi-page PDF locally:

![1080x1350 PDF Carousel Studio Preview](assets/preview_carousel_studio.png)

### 2. Post Lab, Mobile Fold Preview & Local Draft Vault
Insert hook patterns, preview the approximate `~140-char` mobile `...see more` cutoff, check pre-flight lint rules, and batch drafts (`Idea → Draft → Ready`) in `localStorage`:

![Post Lab and Local Draft Vault Preview](assets/preview_post_lab.png)

### 3. Local Official Data Export Analyzer (`Connections.csv` / `Shares.csv`)
Load your own LinkedIn archive locally (zero uploads) to surface Founders, VPs, Managers, and Recruiters in your existing network:

![Local Data Export Analyzer Preview](assets/preview_export_analyzer.png)

---

## Core Workflows (Best-in-Class First)

1. **Zero-Install `1080x1350` PDF Carousel Studio (Hero Tool):**
   - Converts Markdown slides (`---` separated) into multi-page 4:5 portrait PDFs directly in your browser ([`index.html`](index.html)) or via Python CLI (`linkedin_os.py make-carousel`), with no server or upload required.
2. **Local Official Data Export Analyzer (`analyze-export`):**
   - Parses your own LinkedIn `Connections.csv`, `Shares.csv`, or `.zip` export **offline** (zero network calls) to surface forgotten **Founders, VPs, Managers, and Recruiters** and review past post patterns.
3. **Post Pre-Flight Linter, 3-Bar Signal Diagnostic & Fold Preview (`audit-post`):**
   - Scores **Entry Velocity** (concrete numbers/claims in first 140 chars), **Dwell Potential** (scanability, narrative pivots, examples), and **Save Trigger** (checklists, commands, `→` takeaways) with targeted rewrite tips.
   - Previews approximate mobile (`~140 chars`) and desktop (`~210 chars`) `...see more` cutoffs, flags common AI-cliché phrases and body links, and converts Markdown to Unicode bold/italics.
   - *Accessibility note:* Screen readers and LinkedIn text search handle Unicode mathematical bold/italic characters inconsistently—use them sparingly (e.g., short hooks only) and pair PDF carousels with a clear text summary.
4. **Profile & JD Keyword Checklist (`audit-profile`):**
   - Deterministic keyword-overlap check comparing your Headline + About against a target Job Description.
5. **Local Follow-Up Ledger (`data/sample_outreach_crm.csv`):**
   - Copy `data/sample_outreach_crm.csv` to `data/outreach_crm.csv` locally to track warm follow-ups. `data/outreach_crm.csv` is **gitignored** so personal contacts are never committed accidentally.

### Who Is This Useful For?
| User Type | Practical Use Case | Primary Module |
|---|---|---|
| **Developers & Indie Builders** | Turn repo teardowns into `1080x1350` swipeable PDF carousels in ~2 minutes locally | Tab 2 / `make-carousel` |
| **Job Seekers** | Surface forgotten VPs/Recruiters in your own export + check JD keyword overlap | `analyze-export` & `audit-profile` |
| **Creators & Ghostwriters** | Preview mobile `...see more` cutoff, lint clichés, and format short hooks | Tab 1 / `audit-post` |
| **Freelancers & Consultants** | Keep a local, spreadsheet-free follow-up ledger without automation bots | `data/outreach_crm.csv` (gitignored) |
| **Claude / Antigravity Users** | Draft posts & carousels via the included AI Skill | `skills/linkedin-creator-os/SKILL.md` |

---

## Quick Start

### Option A: Hosted Web Studio (No Setup)
Open **[https://hemant2ai.github.io/LinkedIn-Creator-OS/](https://hemant2ai.github.io/LinkedIn-Creator-OS/)** directly in your browser (all processing stays client-side), or run locally:
```bash
python -m http.server 8010
# Visit http://127.0.0.1:8010
```
*(Windows users can also double-click `start_studio.bat`.)*

### Option B: Python CLI (Zero `pip install` Required)
```bash
# Build a 4:5 multi-page LinkedIn PDF Carousel from Markdown or JSON slides
python linkedin_os.py make-carousel --input slides.md --output carousel_1080x1350.pdf --theme midnight

# Analyze your official LinkedIn Connections.csv + Shares.csv archive locally
python linkedin_os.py analyze-export --connections data/sample_connections.csv --shares data/sample_shares.csv

# Run pre-flight lint checks on a post draft & inspect mobile fold
python linkedin_os.py audit-post --text "**We cut our build time by 60%.** Here is how:"

# Convert Markdown to Unicode (use sparingly for accessibility)
python linkedin_os.py format-text --text "**Short Hook** and *italic takeaway*"
```

- **Step-by-step Guide:** Read [TUTORIAL.md](TUTORIAL.md) (or open **Tab 6** in the web studio).
- **Ecosystem Notes:** Read [RESEARCH_OPPORTUNITIES.md](RESEARCH_OPPORTUNITIES.md).

---

## Sample Follow-Up Ledger (Fictional Sample Data)

> **Note:** The table below is generated from `data/sample_outreach_crm.csv` using **fictional sample contacts** for demonstration. Real contact files (`data/outreach_crm.csv`) are gitignored by default.

<!-- CRM_TABLE:START -->
_Sample Follow-Up Ledger (`2026-12-11T16:59:25Z`) — **4 contacts** | **3 overdue follow-ups**_

| ID | Name | Role & Company | Pillar | Stage | Follow-Up |
|---|---|---|---|---|---|
| `LI-001` | Ananya Sharma | Staff ML Engineer @ Northstar Cloud (Sample) | AI Systems | Commented 3x | 2026-11-29 (DUE) |
| `LI-002` | Marcus Vance | VP Engineering @ Kiteworks Dev (Sample) | Developer Tools | Warm DM Sent | 2026-11-27 (DUE) |
| `LI-003` | Elena Rostova | Technical Recruiter @ Meridian Labs (Sample) | Full-Stack & AI | Connected | 2026-11-28 (DUE) |
| `LI-004` | Devon Brooks | Founder @ FlowStack AI (Sample) | Automation | Call Booked | 2026-12-01 |
<!-- CRM_TABLE:END -->

---

## AI Agent Integration (Antigravity & Claude Code)
Copy `skills/linkedin-creator-os/SKILL.md` into `~/.gemini/antigravity/skills/` or `~/.claude/skills/` to let your agent draft posts, generate PDF carousels, and run JD keyword checks.

## Run Tests
```bash
python linkedin_os.py sync
python -m unittest discover -s tests -v
```

---

## Data Handling, Limitations & Disclaimers

- **How Your Data Is Handled:** `analyze-export` and the web studio process your pasted text and official LinkedIn export files **100% locally**—no files are uploaded, and `linkedin_os.py` makes **zero outbound network calls** (enforced by unit test).
- **Heuristic Rules, Not Algorithm Guarantees:** Post lint scores (`~140-char` mobile cutoff, AI-cliché list, body-link flags) and JD keyword overlap are deterministic local heuristics, not official LinkedIn ranking or reach guarantees. Mobile cutoffs vary by device and font.
- **Platform Rules & Responsibility:** This toolkit uses no scraping, cookies, or automation, but users remain solely responsible for complying with LinkedIn's current User Agreement, copyright rules, and privacy laws when handling exported contact data.
- **No Endorsement:** All third-party names and trademarks belong to their respective owners.
