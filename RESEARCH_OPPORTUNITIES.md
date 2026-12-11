# Deep Research: High-Value LinkedIn Open-Source Opportunities (2025–2026)

## Why This Repo Exists
Most open-source LinkedIn repos on GitHub fall into two extremes:
1. **Simple carousel scripts** that require Node/Bun/React setup just to render static slides, OR
2. **Cookie-scraping / auto-DM browser bots** that violate LinkedIn Terms of Service and get accounts restricted.

Meanwhile, LinkedIn's algorithm and hiring funnel shifted dramatically:
- **Dwell Time + "See More" Fold:** Posts are truncated at ~140–210 characters depending on mobile vs. desktop. Weak hooks never expand.
- **Anti-"AI Slop" Penalties:** Repetitive LLM phrasing (`"delve into"`, `"game-changer"`, `"in today's fast-paced world"`), engagement-bait (`"Comment GUIDE"`), and external links inside the post body reduce organic reach.
- **Topic DNA Consistency:** Accounts that stay inside 1–2 focused niche pillars build steady search and feed authority compared to scattered daily hot takes.
- **Document Carousels (`1080x1350` PDFs) Are Tedious to Build Locally:** Creators often reach for paid web apps or heavy Node/React toolchains just to preview folds, format text, and export 4:5 PDFs.
- **Job-Seeker "Black Box" Funnel:** Many candidates never compare their Headline + About against target job descriptions for missing technical terms.
- **Untapped First-Party Data (`Connections.csv` / `Shares.csv`):** Every user can export their own LinkedIn archive ZIP/CSVs, yet few lightweight offline tools turn those CSVs into an actionable **Warm Network & Past Post Audit**.

---

## What `LinkedIn-Creator-OS` Delivers (Local-First, No Scraping, No Cookies)

| Module | Real Problem Solved | How It Works Offline / Client-Side |
|---|---|---|
| **Zero-Install `1080x1350` PDF Carousel Studio** | Heavy React builds or uploading drafts to third-party web tools | Generates multi-page 4:5 portrait PDFs in both pure browser (`index.html`) AND zero-dependency Python (`linkedin_os.py make-carousel`) |
| **Local Data Export Analyzer** | Users have `Connections.csv` & `Shares.csv` sitting unused | Parses user's own official LinkedIn CSV/ZIP locally (zero network calls) and surfaces Founders/VPs/Recruiters to re-engage |
| **Post Pre-Flight Linter, 3-Bar Signal Diagnostic & Draft Vault** | Cliché phrasing, "hard-to-enter" technical openers, missing saveable artifacts, and no native draft staging | Approximate Mobile vs. Desktop fold preview, 3-bar **Entry Velocity / Dwell Potential / Save Trigger** diagnostic with rewrite tips, deterministic cliché/link lint checks, Unicode converter, hook patterns, and `localStorage` Draft Vault (`idea / draft / ready`) |
| **Profile & JD Keyword Checklist** | Missing role-specific terms in Headline + About | Compares Headline + About against any target Job Description for deterministic keyword overlap |
| **Local Follow-Up Ledger** | Spreadsheets lose follow-up timing; real contacts risk leaking if committed | Sample CSV (`data/sample_outreach_crm.csv`) + gitignored `data/outreach_crm.csv` tracking warm touchpoints and overdue follow-ups |
