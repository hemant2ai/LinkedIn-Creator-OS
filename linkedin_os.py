"""LinkedIn Creator OS: Post Auditor, Unicode Formatter, 1080x1350 PDF Carousel Builder, Profile SEO & Export Analyzer."""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import textwrap
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
CRM_CSV_PATH = DATA_DIR / "outreach_crm.csv"
SAMPLE_CRM_PATH = DATA_DIR / "sample_outreach_crm.csv"
SAMPLE_CONN_PATH = DATA_DIR / "sample_connections.csv"
SAMPLE_SHARES_PATH = DATA_DIR / "sample_shares.csv"
HOOKS_JSON_PATH = DATA_DIR / "hook_templates.json"
OUT_JSON_PATH = DATA_DIR / "linkedin_os_data.json"
README_PATH = ROOT_DIR / "README.md"

AI_SLOP_PHRASES = (
    "in today's fast-paced world",
    "delve into",
    "game-changer",
    "game changer",
    "unlock your potential",
    "testament to",
    "tapestry",
    "moreover,",
    "in conclusion",
    "elevate your",
    "harness the power",
    "navigate the landscape",
    "revolutionize",
)

ENGAGEMENT_BAIT_PATTERNS = (
    r"comment\s+['\"`]?[a-z0-9_-]{2,}['\"`]?\s+(?:below|to get|for the)",
    r"repost\s+(?:this|to share)",
    r"agree\?\s*thoughts\?",
    r"like\s+if\s+you\s+agree",
)

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from", "has", "have", "he",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "this", "to", "was", "were", "will",
    "with", "we", "you", "your", "our", "they", "their", "them", "about", "role", "team", "work",
    "years", "experience", "strong", "ability", "using", "build", "building", "looking", "candidate",
    "should", "must", "plus", "good", "great", "including", "across", "within", "skills", "knowledge",
}

CAROUSEL_THEMES = {
    "midnight": {"bg": (0.04, 0.06, 0.12), "card": (0.09, 0.13, 0.22), "accent": (0.22, 0.74, 0.97), "text": (0.98, 0.99, 1.0), "muted": (0.84, 0.89, 0.96)},
    "editorial": {"bg": (0.97, 0.96, 0.94), "card": (1.0, 1.0, 1.0), "accent": (0.07, 0.09, 0.15), "text": (0.09, 0.11, 0.16), "muted": (0.40, 0.44, 0.52)},
    "executive": {"bg": (0.05, 0.14, 0.27), "card": (0.08, 0.20, 0.36), "accent": (0.22, 0.74, 0.97), "text": (0.96, 0.98, 1.0), "muted": (0.72, 0.83, 0.94)},
    "obsidian": {"bg": (0.05, 0.05, 0.06), "card": (0.11, 0.11, 0.13), "accent": (0.96, 0.75, 0.14), "text": (0.98, 0.98, 0.99), "muted": (0.68, 0.68, 0.72)},
}


def _map_unicode_chars(text: str, *, bold: bool = False, italic: bool = False) -> str:
    """Convert ASCII letters/digits to Mathematical Sans-Serif Bold/Italic Unicode characters."""
    out: list[str] = []
    for ch in text:
        code = ord(ch)
        if bold and italic:
            if 65 <= code <= 90:
                out.append(chr(0x1D63C + (code - 65)))
            elif 97 <= code <= 122:
                out.append(chr(0x1D656 + (code - 97)))
            elif 48 <= code <= 57:
                out.append(chr(0x1D7EC + (code - 48)))
            else:
                out.append(ch)
        elif bold:
            if 65 <= code <= 90:
                out.append(chr(0x1D5D4 + (code - 65)))
            elif 97 <= code <= 122:
                out.append(chr(0x1D5EE + (code - 97)))
            elif 48 <= code <= 57:
                out.append(chr(0x1D7EC + (code - 48)))
            else:
                out.append(ch)
        elif italic:
            if 65 <= code <= 90:
                out.append(chr(0x1D608 + (code - 65)))
            elif 97 <= code <= 122:
                out.append(chr(0x1D622 + (code - 97)))
            else:
                out.append(ch)
        else:
            out.append(ch)
    return "".join(out)


def markdown_to_linkedin_unicode(text: str) -> str:
    """Format Markdown (**bold**, *italic*, - lists) into LinkedIn-native styled Unicode text."""
    lines = [re.sub(r"^\s*[-*]\s+", "• ", ln) for ln in text.splitlines()]
    joined = "\n".join(lines)
    joined = re.sub(r"\*\*\*([^*]+)\*\*\*", lambda m: _map_unicode_chars(m.group(1), bold=True, italic=True), joined)
    joined = re.sub(r"\*\*([^*]+)\*\*", lambda m: _map_unicode_chars(m.group(1), bold=True), joined)
    joined = re.sub(r"\*([^*]+)\*", lambda m: _map_unicode_chars(m.group(1), italic=True), joined)
    return joined


ABSTRACT_OPENER_TERMS = (
    "journey",
    "landscape",
    "innovation",
    "ecosystem",
    "paradigm",
    "synergy",
    "future of",
    "thought leadership",
)
CLAIM_VERBS_RE = re.compile(
    r"\b(reduced|cut|migrated|shipped|built|broke|failed|replaced|fixed|benchmarked|tested|dropped|saved|grew|audited|removed)\b",
    re.I,
)
PIVOT_RE = re.compile(
    r"\b(but|however|instead|except|the problem|the catch|what broke|turned out|until)\b",
    re.I,
)


def _compute_signal_dimensions(
    clean: str,
    lines: list[str],
    ai_slop_hits: list[str],
    has_body_link: bool,
) -> tuple[dict[str, int], dict[str, str]]:
    """Score Entry Velocity, Dwell Potential, and Save Trigger with one rewrite tip per weak dimension."""
    opener = clean[:140]
    opener_lower = opener.lower()
    avg_line_len = sum(len(l) for l in lines) / max(1, len(lines))

    # 1. Entry Velocity (first 140 chars)
    entry = 50
    if lines and len(lines[0]) <= 110:
        entry += 15
    else:
        entry -= 10
    if re.search(r"\b\d+[%xXkKmM$]?\b", opener):
        entry += 20
    if CLAIM_VERBS_RE.search(opener):
        entry += 15
    abstract_hits = [t for t in ABSTRACT_OPENER_TERMS if t in opener_lower]
    if abstract_hits:
        entry -= min(25, 15 * len(abstract_hits))
    if ai_slop_hits:
        entry -= min(20, 10 * len(ai_slop_hits))
    entry = max(0, min(100, entry))

    # 2. Dwell Potential (scanability, narrative pivot, concrete example)
    dwell = 50
    if len(lines) >= 3 and avg_line_len <= 95:
        dwell += 20
    elif avg_line_len > 140:
        dwell -= 20
    if PIVOT_RE.search(clean):
        dwell += 15
    if "`" in clean or re.search(r"\b(for example|e\.g\.|benchmark|latency|p99)\b", clean, re.I):
        dwell += 15
    dwell = max(0, min(100, dwell))

    # 3. Save Trigger (stealable checklist, snippet, structured steps)
    save = 35
    list_lines = sum(1 for ln in lines if re.match(r"^([-*•]|\d+[.)])\s+", ln))
    if list_lines >= 2:
        save += 25
    if re.search(r"`[^`]+`", clean):
        save += 20
    if "→" in clean or "->" in clean or re.search(r"\b(checklist|framework|template|step\s*\d|playbook)\b", clean, re.I):
        save += 20
    if has_body_link:
        save -= 15
    save = max(0, min(100, save))

    rewrites: dict[str, str] = {}
    if entry < 75:
        rewrites["entry_velocity"] = (
            "Lead your first 140 chars with a falsifiable claim, concrete number, or action verb "
            "(e.g., 'We cut p99 latency from 420ms to 90ms') instead of abstract framing."
        )
    if dwell < 75:
        rewrites["dwell_potential"] = (
            "Split dense paragraphs into 1–2 line blocks, add a contrast pivot ('but the catch was...'), "
            "or include a concrete example/code snippet."
        )
    if save < 75:
        rewrites["save_trigger"] = (
            "Add at least one reusable artifact—a 3-step checklist, numbered framework, backticked command, "
            "or 'Before -> After' takeaway—so readers bookmark the post."
        )

    return {"entry_velocity": entry, "dwell_potential": dwell, "save_trigger": save}, rewrites


def score_post(text: str) -> dict[str, Any]:
    """Audit a LinkedIn draft for above-the-fold clarity, AI slop, link penalties, and dwell-time structure."""
    clean = text.strip()
    lines = [ln.strip() for ln in clean.splitlines() if ln.strip()]
    hook_lines = "\n".join(lines[:3])
    mobile_fold = hook_lines[:140] + ("…" if len(hook_lines) > 140 or len(lines) > 3 else "")
    desktop_fold = hook_lines[:210] + ("…" if len(hook_lines) > 210 or len(lines) > 3 else "")

    lower = clean.lower()
    ai_slop_hits = [p for p in AI_SLOP_PHRASES if p in lower]
    bait_hits = [pat for pat in ENGAGEMENT_BAIT_PATTERNS if re.search(pat, lower)]
    hashtags = re.findall(r"#[A-Za-z0-9_]+", clean)
    has_body_link = bool(re.search(r"https?://\S+", clean))
    has_numbers = bool(re.search(r"\b\d+[%xXkKmM$]?\b", clean))
    avg_line_len = round(sum(len(l) for l in lines) / max(1, len(lines)), 1)

    score = 72
    suggestions: list[str] = []

    if not clean:
        return {
            "score": 0,
            "char_count": 0,
            "line_count": 0,
            "mobile_fold_preview": "",
            "desktop_fold_preview": "",
            "ai_slop_hits": [],
            "engagement_bait_hits": [],
            "hashtag_count": 0,
            "has_body_link": False,
            "dimensions": {"entry_velocity": 0, "dwell_potential": 0, "save_trigger": 0},
            "rewrites": {"entry_velocity": "Write a hook draft first."},
            "suggestions": ["Write a hook draft first."],
        }

    if len(lines[0]) <= 110 and lines[0]:
        score += 8
    else:
        score -= 8
        suggestions.append("Shorten line 1 under 110 chars so the hook is readable before '...see more' on mobile.")

    if has_numbers:
        score += 8
    else:
        suggestions.append("Add specific proof (e.g., numbers, timeframe, cost saved, or audit sample size).")

    if 3 <= len(lines) <= 22 and avg_line_len <= 95:
        score += 8
    elif avg_line_len > 120:
        score -= 10
        suggestions.append("Break long paragraphs into crisp 1-2 line blocks for higher feed dwell time.")

    if len(ai_slop_hits) > 0:
        score -= min(25, 10 * len(ai_slop_hits))
        suggestions.append(f"Remove AI-slop cliché phrasing: {', '.join(ai_slop_hits)}.")

    if len(bait_hits) > 0:
        score -= 15
        suggestions.append("Remove 'Comment KEYWORD' / 'Like if you agree' engagement bait (de-ranked in 2026).")

    if has_body_link:
        score -= 8
        suggestions.append("Move external URLs out of the main post body (put links in comments or post edit after 10 min).")

    if len(hashtags) > 5:
        score -= 8
        suggestions.append(f"Reduce hashtags from {len(hashtags)} to 3–4 niche tags.")

    score = max(0, min(100, score))
    dimensions, rewrites = _compute_signal_dimensions(clean, lines, ai_slop_hits, has_body_link)
    if not suggestions:
        suggestions.append("Strong human hook, crisp spacing, zero AI slop detected. Ready to publish!")

    return {
        "score": score,
        "dimensions": dimensions,
        "rewrites": rewrites,
        "char_count": len(clean),
        "line_count": len(lines),
        "avg_line_length": avg_line_len,
        "mobile_fold_preview": mobile_fold,
        "desktop_fold_preview": desktop_fold,
        "ai_slop_hits": ai_slop_hits,
        "engagement_bait_hits": len(bait_hits),
        "hashtag_count": len(hashtags),
        "has_body_link": has_body_link,
        "has_proof_numbers": has_numbers,
        "suggestions": suggestions,
    }


def _pdf_escape(text: str) -> str:
    replacements = {
        "\u2022": "|",
        "\u2192": "->",
        "\u2014": "--",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    ascii_safe = text.encode("latin-1", "replace").decode("latin-1")
    return ascii_safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def generate_carousel_pdf(
    slides: list[dict[str, str]],
    output_path: Path,
    *,
    theme_name: str = "midnight",
    author: str = "@hemant2ai",
) -> Path:
    """Build a valid multi-page 4:5 LinkedIn PDF carousel (540x675 pt == 1080x1350 aspect) using zero deps."""
    if not slides:
        raise ValueError("Provide at least one slide to build a PDF carousel.")
    theme = CAROUSEL_THEMES.get(theme_name, CAROUSEL_THEMES["midnight"])
    width, height = 540, 675  # Exact 4:5 portrait ratio (1080x1350 / 2)

    objects: list[str] = []

    def add_obj(body: str) -> int:
        objects.append(body)
        return len(objects)

    catalog_id = add_obj("")
    pages_id = add_obj("")
    font_reg_id = add_obj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font_bold_id = add_obj("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    page_ids: list[int] = []
    total_slides = len(slides)
    bg_r, bg_g, bg_b = theme["bg"]
    card_r, card_g, card_b = theme["card"]
    acc_r, acc_g, acc_b = theme["accent"]
    txt_r, txt_g, txt_b = theme["text"]
    mut_r, mut_g, mut_b = theme["muted"]

    for idx, slide in enumerate(slides, start=1):
        title = slide.get("title", "").strip() or f"Slide {idx}"
        body = slide.get("body", "").strip()
        badge = slide.get("badge", f"SLIDE {idx:02d} / {total_slides:02d}")

        cmds: list[str] = [
            f"{bg_r:.3f} {bg_g:.3f} {bg_b:.3f} rg 0 0 {width} {height} re f",
            f"{card_r:.3f} {card_g:.3f} {card_b:.3f} rg 28 36 {width - 56} {height - 72} re f",
            f"{acc_r:.3f} {acc_g:.3f} {acc_b:.3f} rg 28 {height - 46} {width - 56} 10 re f",
            f"BT /F2 11 Tf {acc_r:.3f} {acc_g:.3f} {acc_b:.3f} rg 52 {height - 82} Td ({_pdf_escape(badge)}) Tj ET",
        ]

        y = height - 134
        for line in textwrap.wrap(title, width=24)[:5]:
            cmds.append(f"BT /F2 26 Tf {txt_r:.3f} {txt_g:.3f} {txt_b:.3f} rg 52 {y} Td ({_pdf_escape(line)}) Tj ET")
            y -= 32

        y -= 18
        for raw_para in body.splitlines():
            wrapped = textwrap.wrap(raw_para.strip(), width=36) if raw_para.strip() else [""]
            for b_line in wrapped:
                if y < 95:
                    break
                cmds.append(f"BT /F1 18 Tf {mut_r:.3f} {mut_g:.3f} {mut_b:.3f} rg 52 {y} Td ({_pdf_escape(b_line)}) Tj ET")
                y -= 26

        cmds.append(f"{acc_r:.3f} {acc_g:.3f} {acc_b:.3f} rg 52 74 {width - 104} 1 re f")
        cmds.append(f"BT /F2 11 Tf {mut_r:.3f} {mut_g:.3f} {mut_b:.3f} rg 52 52 Td ({_pdf_escape(author)}) Tj ET")
        swipe_hint = "Save & Share" if idx == total_slides else "Swipe ->"
        cmds.append(f"BT /F2 11 Tf {acc_r:.3f} {acc_g:.3f} {acc_b:.3f} rg {width - 135} 52 Td ({_pdf_escape(swipe_hint)}) Tj ET")

        stream_data = "\n".join(cmds)
        stream_bytes = stream_data.encode("latin-1", "replace")
        content_id = add_obj(f"<< /Length {len(stream_bytes)} >>\nstream\n{stream_data}\nendstream")
        page_id = add_obj(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {width} {height}] "
            f"/Resources << /Font << /F1 {font_reg_id} 0 R /F2 {font_bold_id} 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        )
        page_ids.append(page_id)

    kids_str = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[catalog_id - 1] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>"
    objects[pages_id - 1] = f"<< /Type /Pages /Kids [{kids_str}] /Count {len(page_ids)} >>"

    out_buf = io.BytesIO()
    out_buf.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: list[int] = [0]
    for obj_num, obj_body in enumerate(objects, start=1):
        offsets.append(out_buf.tell())
        out_buf.write(f"{obj_num} 0 obj\n{obj_body}\nendobj\n".encode("latin-1", "replace"))

    xref_pos = out_buf.tell()
    out_buf.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        out_buf.write(f"{off:010d} 00000 n \n".encode("ascii"))
    out_buf.write(
        f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(out_buf.getvalue())
    return output_path


def _extract_keywords(text: str, limit: int = 22) -> list[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{1,}", text.lower())
    freq: dict[str, int] = {}
    for tok in tokens:
        t = tok.strip(".-")
        if len(t) < 2 or t in STOPWORDS:
            continue
        freq[t] = freq.get(t, 0) + 1
    return [k for k, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]]


def audit_profile_vs_jd(headline: str, about: str, job_description: str) -> dict[str, Any]:
    """Score LinkedIn Headline + About alignment against a target Job Description for Recruiter SEO."""
    jd_keywords = _extract_keywords(job_description, limit=25)
    profile_text = f"{headline}\n{about}".lower()
    matched = [kw for kw in jd_keywords if re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", profile_text)]
    missing = [kw for kw in jd_keywords if kw not in matched]

    match_pct = round((len(matched) / max(1, len(jd_keywords))) * 100)
    hl_len = len(headline.strip())
    has_pipe_structure = "|" in headline or "•" in headline
    has_metrics = bool(re.search(r"\b\d+[%xXkKmM+]?\b", profile_text))

    recommendations: list[str] = []
    if hl_len < 70:
        recommendations.append(f"Expand your Headline ({hl_len}/220 chars) with Role | Core Stack | Measurable Outcome.")
    if not has_pipe_structure:
        recommendations.append("Use '|' separators in your Headline for faster recruiter scanning.")
    if not has_metrics:
        recommendations.append("Add 2–3 quantified proof points (users served, latency reduced, revenue impact) in About.")
    if missing:
        recommendations.append(f"Weave missing high-frequency keywords into Headline/Skills: {', '.join(missing[:8])}.")

    return {
        "keyword_match_pct": match_pct,
        "headline_chars": hl_len,
        "matched_keywords": matched,
        "missing_keywords": missing[:12],
        "has_proof_metrics": has_metrics,
        "recommendations": recommendations or ["Profile headline & keywords align well with the target JD!"],
    }


def _read_csv_skipping_notes(raw_text: str, required_col: str) -> list[dict[str, str]]:
    """Parse LinkedIn export CSVs even when LinkedIn prepends 2-3 'Notes:' lines above the header."""
    lines = raw_text.splitlines()
    start_idx = 0
    for idx, line in enumerate(lines[:10]):
        if required_col.lower() in line.lower():
            start_idx = idx
            break
    sliced = "\n".join(lines[start_idx:])
    if not sliced.strip():
        return []
    return list(csv.DictReader(io.StringIO(sliced)))


def _classify_seniority(position: str) -> str:
    p = position.lower()
    if any(k in p for k in ("founder", "co-founder", "ceo", "cto", "cpo", "chief")):
        return "Founder / Executive"
    if any(k in p for k in ("vp", "vice president", "director", "head of")):
        return "VP / Director / Head"
    if any(k in p for k in ("recruiter", "talent", "hiring", "people ops")):
        return "Recruiter / Talent"
    if any(k in p for k in ("manager", "lead", "principal", "staff")):
        return "Manager / Staff / Lead"
    return "Builder / Individual Contributor"


def analyze_linkedin_export(
    *,
    connections_csv: Path | None = None,
    shares_csv: Path | None = None,
    zip_path: Path | None = None,
) -> dict[str, Any]:
    """Offline, local-only analyzer for LinkedIn Official Data Export (Connections.csv + Shares.csv)."""
    conn_text = ""
    shares_text = ""

    if zip_path is not None and zip_path.exists():
        with zipfile.ZipFile(zip_path, "r") as zf:
            for name in zf.namelist():
                lower = name.lower()
                if lower.endswith("connections.csv") and not conn_text:
                    conn_text = zf.read(name).decode("utf-8-sig", errors="replace")
                elif lower.endswith("shares.csv") and not shares_text:
                    shares_text = zf.read(name).decode("utf-8-sig", errors="replace")

    if connections_csv is not None and connections_csv.exists():
        conn_text = connections_csv.read_text(encoding="utf-8-sig", errors="replace")
    if shares_csv is not None and shares_csv.exists():
        shares_text = shares_csv.read_text(encoding="utf-8-sig", errors="replace")

    connections = _read_csv_skipping_notes(conn_text, "First Name") if conn_text else []
    shares = _read_csv_skipping_notes(shares_text, "ShareCommentary") if shares_text else []

    seniority_counts: dict[str, int] = {}
    company_counts: dict[str, int] = {}
    priority_contacts: list[dict[str, str]] = []

    for c in connections:
        pos = (c.get("Position") or "").strip()
        comp = (c.get("Company") or "").strip()
        tier = _classify_seniority(pos)
        seniority_counts[tier] = seniority_counts.get(tier, 0) + 1
        if comp:
            company_counts[comp] = company_counts.get(comp, 0) + 1
        if tier in ("Founder / Executive", "VP / Director / Head", "Recruiter / Talent", "Manager / Staff / Lead"):
            full_name = f"{c.get('First Name', '').strip()} {c.get('Last Name', '').strip()}".strip()
            priority_contacts.append(
                {
                    "name": full_name,
                    "company": comp,
                    "position": pos,
                    "tier": tier,
                    "connected_on": (c.get("Connected On") or "").strip(),
                    "url": (c.get("URL") or "").strip(),
                }
            )

    post_scores: list[int] = []
    slop_posts = 0
    body_link_posts = 0
    media_posts = 0
    for s in shares:
        commentary = (s.get("ShareCommentary") or "").strip()
        if not commentary:
            continue
        res = score_post(commentary)
        post_scores.append(res["score"])
        if res["ai_slop_hits"]:
            slop_posts += 1
        if res["has_body_link"] or (s.get("SharedUrl") or "").strip():
            body_link_posts += 1
        if (s.get("MediaUrl") or "").strip():
            media_posts += 1

    return {
        "total_connections": len(connections),
        "seniority_breakdown": seniority_counts,
        "top_companies": sorted(company_counts.items(), key=lambda x: x[1], reverse=True)[:12],
        "priority_warm_contacts": priority_contacts[:25],
        "total_posts_analyzed": len(post_scores),
        "avg_post_score": round(sum(post_scores) / len(post_scores)) if post_scores else 0,
        "posts_with_ai_slop": slop_posts,
        "posts_with_external_links": body_link_posts,
        "posts_with_native_media": media_posts,
    }


def load_crm(crm_path: Path = CRM_CSV_PATH) -> list[dict[str, str]]:
    if not crm_path.exists():
        return []
    with crm_path.open("r", encoding="utf-8", newline="") as handle:
        return [dict(r) for r in csv.DictReader(handle) if r.get("contact_id")]


def sync_crm_and_data(
    *,
    crm_path: Path = CRM_CSV_PATH,
    conn_path: Path = SAMPLE_CONN_PATH,
    shares_path: Path = SAMPLE_SHARES_PATH,
    hooks_path: Path = HOOKS_JSON_PATH,
    out_json_path: Path = OUT_JSON_PATH,
    readme_path: Path = README_PATH,
    reference_date: str | None = None,
) -> dict[str, Any]:
    today = reference_date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    effective_crm_path = crm_path if crm_path.exists() else SAMPLE_CRM_PATH
    is_sample_crm = effective_crm_path == SAMPLE_CRM_PATH
    crm = load_crm(effective_crm_path)
    overdue: list[dict[str, str]] = []
    for row in crm:
        due = (row.get("next_followup_date") or "").strip()
        is_due = bool(due and due <= today and row.get("stage", "") != "Call Booked")
        row["is_overdue"] = "true" if is_due else "false"
        if is_due:
            overdue.append(row)

    export_demo = analyze_linkedin_export(connections_csv=conn_path, shares_csv=shares_path)
    hooks = json.loads(hooks_path.read_text(encoding="utf-8")) if hooks_path.exists() else []

    payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "crm_total": len(crm),
        "overdue_followups_count": len(overdue),
        "crm_contacts": crm,
        "sample_export_insights": export_demo,
        "hook_templates": hooks,
    }
    out_json_path.parent.mkdir(parents=True, exist_ok=True)
    out_json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    if readme_path.exists():
        content = readme_path.read_text(encoding="utf-8")
        s_mark, e_mark = "<!-- CRM_TABLE:START -->", "<!-- CRM_TABLE:END -->"
        if s_mark in content and e_mark in content:
            label = "Sample Follow-Up Ledger" if is_sample_crm else "Follow-Up Ledger"
            lines = [
                f"_{label} (`{payload['generated_at']}`) — **{len(crm)} contacts** | **{len(overdue)} overdue follow-ups**_",
                "",
                "| ID | Name | Role & Company | Pillar | Stage | Follow-Up |",
                "|---|---|---|---|---|---|",
            ]
            for c in crm:
                flag = " (DUE)" if c.get("is_overdue") == "true" else ""
                lines.append(
                    f"| `{c['contact_id']}` | {c['name']} | {c['role']} @ {c['company']} | {c['topic_pillar']} | {c['stage']} | {c['next_followup_date']}{flag} |"
                )
            block = f"{s_mark}\n" + "\n".join(lines) + f"\n{e_mark}"
            readme_path.write_text(content.split(s_mark, 1)[0] + block + content.split(e_mark, 1)[1], encoding="utf-8")

    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="LinkedIn Toolkit CLI (local-first, no scraping, 0 pip deps).")
    sub = parser.add_subparsers(dest="command", required=True)

    ap = sub.add_parser("audit-post", help="Score a LinkedIn post draft & check mobile/desktop folds.")
    ap.add_argument("--text", default=None)
    ap.add_argument("--file", type=Path, default=None)

    ft = sub.add_parser("format-text", help="Convert Markdown bold/italic to LinkedIn Unicode text.")
    ft.add_argument("--text", required=True)

    mc = sub.add_parser("make-carousel", help="Build a 4:5 multi-page LinkedIn PDF carousel.")
    mc.add_argument("--input", required=True, type=Path, help="JSON list of {title, body} slides or Markdown separated by ---")
    mc.add_argument("--output", required=True, type=Path)
    mc.add_argument("--theme", default="midnight", choices=list(CAROUSEL_THEMES))
    mc.add_argument("--author", default="@hemant2ai")

    pr = sub.add_parser("audit-profile", help="Compare Profile Headline + About against a target JD.")
    pr.add_argument("--headline", required=True)
    pr.add_argument("--about", required=True)
    pr.add_argument("--jd-file", required=True, type=Path)

    ex = sub.add_parser("analyze-export", help="Analyze official LinkedIn Connections.csv / Shares.csv / Export ZIP.")
    ex.add_argument("--connections", type=Path, default=SAMPLE_CONN_PATH)
    ex.add_argument("--shares", type=Path, default=SAMPLE_SHARES_PATH)
    ex.add_argument("--zip", type=Path, default=None)

    sub.add_parser("sync", help="Rebuild linkedin_os_data.json and README Warm CRM table.")

    args = parser.parse_args()

    if args.command == "audit-post":
        raw = args.file.read_text(encoding="utf-8") if args.file else (args.text or "")
        print(json.dumps(score_post(raw), indent=2))
    elif args.command == "format-text":
        print(markdown_to_linkedin_unicode(args.text))
    elif args.command == "make-carousel":
        raw = args.input.read_text(encoding="utf-8")
        if args.input.suffix.lower() == ".json":
            slides = json.loads(raw)
        else:
            slides = []
            for block in raw.split("\n---\n"):
                lines = [ln for ln in block.strip().splitlines() if ln.strip()]
                if lines:
                    slides.append({"title": lines[0].lstrip("# "), "body": "\n".join(lines[1:])})
        out = generate_carousel_pdf(slides, args.output, theme_name=args.theme, author=args.author)
        print(f"Generated {len(slides)}-slide PDF carousel at {out}")
    elif args.command == "audit-profile":
        jd_text = args.jd_file.read_text(encoding="utf-8")
        print(json.dumps(audit_profile_vs_jd(args.headline, args.about, jd_text), indent=2))
    elif args.command == "analyze-export":
        print(json.dumps(analyze_linkedin_export(connections_csv=args.connections, shares_csv=args.shares, zip_path=args.zip), indent=2))
    elif args.command == "sync":
        res = sync_crm_and_data()
        print(
            f"Synced LinkedIn Creator OS: {res['crm_total']} CRM contacts "
            f"({res['overdue_followups_count']} overdue), "
            f"{res['sample_export_insights']['total_connections']} sample connections"
        )


if __name__ == "__main__":
    main()
