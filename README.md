# LinkedIn Creator OS — 100% ToS-Safe Growth & Career Toolkit

![LinkedIn Creator OS Architecture](assets/creator_os_blueprint.svg)

A **zero-dependency, 100% Terms-of-Service-safe** open-source toolkit built for **LinkedIn Creators, Founders, and Job Seekers** — replacing paid $49/mo formatting/carousel wrappers and ban-risky scraping bots with local + browser workflows.

---

## Warm Networking CRM Snapshot

<!-- CRM_TABLE:START -->
_Synced `2026-11-28T12:19:45Z` — **4 warm contacts** | **2 overdue follow-ups**_

| ID | Name | Role & Company | Pillar | Stage | Follow-Up |
|---|---|---|---|---|---|
| `LI-001` | Ananya Sharma | Staff ML Engineer @ Stripe | AI Systems | Commented 3x | 2026-11-29 |
| `LI-002` | Marcus Vance | VP Engineering @ Vercel | Developer Tools | Warm DM Sent | 2026-11-27 (DUE) |
| `LI-003` | Elena Rostova | Technical Recruiter @ Linear | Full-Stack & AI | Connected | 2026-11-28 (DUE) |
| `LI-004` | Devon Brooks | Founder @ FlowStack AI | Automation | Call Booked | 2026-12-01 |
<!-- CRM_TABLE:END -->

---

## 5 Core Workflows (Runs Locally or Directly in Browser)

- **Step-by-step Beginner Guide & 5 Case Studies:** Read [TUTORIAL.md](TUTORIAL.md) (or open **Tab 6** inside the live web UI).
- **Deep Ecosystem Research:** Read [RESEARCH_OPPORTUNITIES.md](RESEARCH_OPPORTUNITIES.md).

### Who Is This Useful For?
| User Type | Practical Use Case | Primary Module |
|---|---|---|
| **Job Seekers** | Find missing Recruiter Boolean keywords + uncover forgotten VPs/Recruiters in your network | `audit-profile` & `analyze-export` |
| **Developers & Indie Builders** | Turn repo teardowns into `1080x1350` swipeable PDF carousels in 2 minutes | Tab 2 / `make-carousel` |
| **Creators & Ghostwriters** | Verify Mobile `...see more` cutoff, strip AI slop, and format Unicode bold/italics | Tab 1 / `audit-post` |
| **Freelancers & Agencies** | Track comment-first warm outreach & overdue follow-ups with zero ban-risk bots | `data/outreach_crm.csv` |
| **Claude / Antigravity Users** | Generate launch posts & carousels directly via AI Skill | `skills/linkedin-creator-os/SKILL.md` |

1. **Post Lab, AI-Slop Guard & Live Mobile/Desktop "...See More" Preview:**
   - Formats Markdown (`**bold**`, `*italic*`, `- bullets`) to clean LinkedIn Unicode text without Chrome extensions.
   - Scores drafts (`0–100`) on line-1 mobile cutoff (`~140 chars`), AI-slop clichés, engagement-bait penalties, and link-in-body reach drops.
2. **Zero-Install `1080x1350` PDF Carousel Studio:**
   - Writes genuine multi-page 4:5 portrait LinkedIn Document PDFs both inside your browser (`index.html`, zero npm/server needed!) and via Python CLI (`linkedin_os.py make-carousel`).
3. **Profile SEO & Recruiter Keyword Gap Auditor (`audit-profile`):**
   - Scores Headline + About keyword alignment against any target Job Description and flags missing recruiter Boolean search terms.
4. **100% Private LinkedIn Official Data Export Analyzer (`analyze-export`):**
   - Parses your own LinkedIn `Connections.csv` / `Shares.csv` (or `.zip` archive) locally—zero cookies or scraping—and surfaces forgotten **Founders, VPs, Managers, and Recruiters** plus post health metrics.
5. **Comment-First Warm Networking CRM & Hook Bank:**
   - Tracks warm relationships in `data/outreach_crm.csv`, alerts overdue follow-ups, and stores non-cringe Hook & Warm DM templates in `data/hook_templates.json`.

---

## Quick Start

### Option A: Open in Browser (Windows / GitHub Pages)
Double-click `start_studio.bat` or run:
```bash
python -m http.server 8010
# Visit http://127.0.0.1:8010
```

### Option B: Python CLI (Zero `pip install` Required)
```bash
# Audit a post draft + inspect mobile cutoff
python linkedin_os.py audit-post --text "**We cut our SaaS spend by 80%.** Here is how:"

# Convert Markdown to LinkedIn Unicode
python linkedin_os.py format-text --text "**Bold Hook** and *italic takeaway*"

# Build a 4:5 multi-page LinkedIn PDF Carousel from Markdown or JSON slides
python linkedin_os.py make-carousel --input slides.md --output carousel_1080x1350.pdf --theme midnight

# Analyze your official LinkedIn Connections.csv + Shares.csv archive privately
python linkedin_os.py analyze-export --connections data/sample_connections.csv --shares data/sample_shares.csv
```

---

## AI Agent Integration (Antigravity & Claude Code)
Copy `skills/linkedin-creator-os/SKILL.md` into `~/.gemini/antigravity/skills/` or `~/.claude/skills/` to let your agent draft anti-slop posts, generate LinkedIn PDF carousels, and run JD keyword audits directly.

## Run Tests
```bash
python linkedin_os.py sync
python -m unittest discover -s tests -v
```
---

## Mandatory Disclaimers & Open-Source Limitations

- **Automated Workflow & Public Signal Estimates:** Templates, analytics trackers, and scheduling workflows in this repository process public inputs or sample data and are provided **"as-is"** without guarantees of platform reach, revenue, or growth outcomes.
- **Platform Rules & Intellectual Property:** Users are solely responsible for complying with third-party platform Terms of Service, copyright/fair-use rules, API quotas, and content disclosure requirements.
- **No Endorsement:** All third-party brand names, software, platform UIs, and media trademarks belong to their respective owners; verify facts and permissions independently before publishing.
