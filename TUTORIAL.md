# Beginner Tutorial & Real-World Use Cases (`LinkedIn-Creator-OS`)

Welcome! This step-by-step guide shows how to go from **zero setup** to creating `1080x1350` PDF carousels, pre-flighting post drafts with local batching, and auditing your own official LinkedIn data export—without scraping, cookies, or browser automation.

---

## Quick 5-Minute Walkthrough (No Coding Required)

### Step 1: Open the Web Command Center
- **Online:** Open your live GitHub Pages URL (`https://hemant2ai.github.io/LinkedIn-Creator-OS/`).
- **Offline on Windows:** Double-click `start_studio.bat` (or run `python -m http.server 8010`).

### Step 2: Check Your Hook, Batch Drafts & Lint Clichés (`Tab 1: Post Lab`)
1. Paste your draft post using simple Markdown (`**bold**`, `*italic*`, `- bullets`), or pick a starting structure from **Try a Hook Pattern...** -> **Use Hook**.
2. Look at the **Mobile Fold Preview (`~140 chars`)** on the right—make sure the sharpest takeaway appears *before* `...see more` (exact cutoff varies by device and font).
3. Review the **3-Bar Signal Diagnostic & Pre-Flight Lint Check (Heuristic)**:
   - **Entry Velocity:** Lead the first 140 chars with a concrete number or claim verb instead of abstract framing.
   - **Dwell Potential:** Keep paragraphs short, include a concrete example, and add a narrative pivot (`but`, `however`).
   - **Save Trigger:** Include at least one reusable artifact (checklist, numbered steps, or backticked command).
   - Replace cliché AI phrases (`"in today's fast-paced world"`, `"delve into"`, `"game-changer"`).
   - Move external URLs out of the post body if you want readers to finish reading before clicking away.
   - Click **Copy Styled Unicode Post** (use Unicode bold/italics sparingly on short hooks only, since screen readers and LinkedIn search handle them inconsistently).
4. **Save to the Local Draft Vault:** Give your draft a title, choose `Idea` / `Draft` / `Ready` + target date, and click **Save to Vault**. Everything stays in browser `localStorage`, with **Export JSON / Import JSON** backups.

![Post Lab, Mobile Fold Preview, and Local Draft Vault](assets/preview_post_lab.png)

### Step 3: Export a `1080x1350` PDF Carousel (`Tab 2: Carousel Studio`)
1. Separate slides with `---` on its own line. Line 1 of each block is the bold Slide Title.
2. Pick a theme (`Midnight`, `Editorial`, `Executive`, or `Obsidian`) and type your handle in the footer.
3. Click **Download 1080x1350 PDF Carousel** -> attach that `.pdf` on LinkedIn via **Add a Document**.

![1080x1350 PDF Carousel Studio](assets/preview_carousel_studio.png)

### Step 4: Match Your Profile to Target Jobs (`Tab 3: Profile SEO`)
1. Paste your Headline + About summary and any target Job Description.
2. Check **Missing High-Signal Keywords** and weave those exact terms into your 220-character Headline using `|` separators (`Role | Stack | Measurable Outcome`).

### Step 5: Unlock Forgotten Warm Contacts Privately (`Tab 4: Export Analyzer`)
1. On LinkedIn, go to **Settings & Privacy -> Data Privacy -> Get a copy of your data** and download **Connections** (and **Shares**).
2. Upload `Connections.csv` into Tab 4 (processed 100% inside your browser; files never leave your computer).
3. Filter out the **Founders, VPs, Managers, and Recruiters** you already connected with years ago.

![Local LinkedIn Data Export Analyzer](assets/preview_export_analyzer.png)

---

## 5 Real-World Use Cases

### Use Case 1: Job Seeker Breaking Through ATS & Boolean Search
- **Goal:** Stop getting ignored on "Easy Apply" with 500+ applicants.
- **Workflow:** Run Tab 3 (`Profile SEO`) on 3 target job descriptions -> update Headline with missing technical keywords -> use Tab 4 (`Connections.csv` Analyzer) to find Senior Engineers & Recruiters already in your 1st-degree network at target companies -> send a non-cringe referral DM from Tab 5 (`HK-06`).

### Use Case 2: Software Engineer / Indie Hacker "Build in Public" Carousel
- **Goal:** Turn a GitHub repo or weekend bug fix into a swipeable document post.
- **Workflow:** Put your architecture breakdown into 5 slides (`---` separated) in Tab 2 -> download `linkedin_carousel_1080x1350.pdf` -> write a 110-char curiosity hook in Tab 1 -> upload document carousel and drop the GitHub link in the comments.

### Use Case 3: Freelancer / Agency Warm Outreach Without Automation Bans
- **Goal:** Book client calls systematically without browser extensions that trigger LinkedIn restrictions.
- **Workflow:** Copy `data/sample_outreach_crm.csv` to `data/outreach_crm.csv` (gitignored) -> add target Founders / VPs -> follow the **Comment 3x Before DM** rule -> run `python linkedin_os.py sync` weekly to catch `OVERDUE` follow-ups -> personalize template `HK-05` in Tab 5.

### Use Case 4: Historical LinkedIn Post Audit (`Shares.csv`)
- **Goal:** Understand why past posts stalled in the feed.
- **Workflow:** Run `python linkedin_os.py analyze-export --connections Connections.csv --shares Shares.csv` to see average post score, how many posts leaked links inside the body, and how many carried AI-slop phrasing.

### Use Case 5: Automated AI Agent Workflow (Claude Code & Antigravity)
- **Goal:** Let your coding assistant draft launch posts and build slide decks right after shipping code.
- **Workflow:** Install `skills/linkedin-creator-os/SKILL.md` into your agent skills folder (`~/.gemini/antigravity/skills/` or `~/.claude/skills/`) and ask:
  > *"Read my latest README, draft a zero-slop LinkedIn launch post using `linkedin_os.py audit-post`, and compile a 5-slide `1080x1350` PDF carousel with `make-carousel`."*
