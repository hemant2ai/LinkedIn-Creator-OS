---
name: linkedin-creator-os
description: Draft high-retention LinkedIn posts without AI slop, format Unicode bold/italic text, build 4:5 multi-page PDF carousels, audit profiles against job descriptions, and analyze official LinkedIn CSV/ZIP archives 100% privately.
---

# LinkedIn Creator OS Skill

Use this skill for LinkedIn content creation, PDF carousel generation, profile SEO optimization, and ToS-safe networking CRM workflows.

## Commands
1. **Audit a LinkedIn draft before posting:**
   ```bash
   python linkedin_os.py audit-post --file draft.txt
   ```
2. **Convert Markdown (`**bold**`, `*italic*`) to LinkedIn Unicode text:**
   ```bash
   python linkedin_os.py format-text --text "**Hook Line** with *emphasis*"
   ```
3. **Generate a 4:5 LinkedIn PDF Carousel (Zero external dependencies):**
   ```bash
   python linkedin_os.py make-carousel --input slides.md --output carousel.pdf --theme midnight --author "@handle"
   ```
4. **Compare Profile Headline & About against a target Job Description:**
   ```bash
   python linkedin_os.py audit-profile --headline "..." --about "..." --jd-file jd.txt
   ```
5. **Analyze a user's official LinkedIn Export (`Connections.csv` / `Shares.csv` / `.zip`):**
   ```bash
   python linkedin_os.py analyze-export --zip linkedin_export.zip
   ```

## Guardrails
- Never generate cookie scrapers, auto-connect bots, or automated mass-DM scripts that violate LinkedIn Terms of Service.
- Keep external URLs out of post bodies when maximizing feed reach; advise placing links in the first comment.
