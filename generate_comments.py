#!/usr/bin/env python3
"""
generate_comments_no_llm.py

Non-LLM synthetic stakeholder comment generator for SIH Hackathon.

Usage (single-line; works in PowerShell/CMD/Git Bash):
python generate_comments_no_llm.py --bills bills.json --per-bill 50 --outdir ./out --num-bills 10 --seed 42

Outputs:
  ./out/bill1_comments.json ... bill10_comments.json
Each file: JSON array of comment objects:
  comment_id, bill_id, clause_referred, timestamp, stakeholder_type, full_text, stance
"""
import argparse
import json
import os
import random
import re
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional

# ---------- Config ----------
ALLOWED_STAKEHOLDERS = ["industry", "citizen", "ngo", "law_firm", "academic", "government_body"]
ALLOWED_STANCES = ["support", "oppose", "amendment_proposed", "implementation_concern", "clarification_requested"]

BASE_DISTRIBUTION = {
    "support": 0.25,
    "oppose": 0.30,
    "amendment_proposed": 0.20,
    "implementation_concern": 0.15,
    "clarification_requested": 0.10,
}

HINGLISH_WORDS = ["bhai", "kripya", "dhanyavaad", "batao", "thoda", "karo", "plz", "please", "samjhao"]

HINGLISH_REPLACEMENTS = {
    "please": ["kripya", "please, bhai"],
    "clarify": ["samjhao", "please batao"],
    "timeline": ["timeline", "samayrekha"],
    "concern": ["chinta", "concern hai"],
    "increase": ["badh jayega", "increase hoga"],
    "reduce": ["kam karo", "reduce karo"],
    "compliance": ["compliance", "niyamon ka paalan"],
    "days": ["din", "days"],
    "should": ["chahiye", "should"],
    "confirm": ["confirm karo", "please confirm"],
}

# small template pools
GENERAL_TEMPLATES = [
    "Support in principle — this is a step forward but timelines need clarification.",
    "I have concerns this will increase compliance burden for small entities; please consider exemptions.",
    "Suggest a pilot before nationwide rollout to assess impacts on small organizations.",
    "Please clarify how the enforcement will be phased in and what the grace periods will be.",
    "Support, but request clearer guidance on responsibilities for reporting."
]

CLAUSE_TEMPLATES = [
    "Clause {cl}: The clause is ambiguous about {aspect}; please clarify the exact obligation.",
    "Clause {cl}: Propose to replace '{num} days' with '{num2} days' to allow adequate implementation time.",
    "Clause {cl}: This will increase compliance costs for small firms; consider threshold exemptions.",
    "Clause {cl}: Implementation details missing — recommend adding a stepwise timeline with milestones.",
    "Clause {cl}: Suggest adding an exception for startups and MSMEs to reduce undue burden."
]

AMENDMENT_TEMPLATES = [
    "Propose amendment: change '{old}' to '{new}' in clause {cl} to reduce ambiguity.",
    "Suggest inserting: 'Except for entities with turnover below X, ...' after clause {cl}.",
    "Recommend replacing '30 days' with '60 days' in clause {cl} to give adequate time for compliance.",
]

IMPLEMENTATION_TEMPLATES = [
    "Concern: Practical enforcement seems difficult due to limited resources; need phased rollout.",
    "Implementation concern: The proposed monitoring is expensive and lacks proportionality.",
    "Operationally unclear — who will bear costs of compliance checks and audits?"
]

CLARIFICATION_TEMPLATES = [
    "Request clarification on who qualifies as the reporting authority and the review period.",
    "Please clarify whether penalties are per incident or per reporting period.",
    "Need clarity on the appeals process and timelines for disputes."
]

# ---------- Helpers ----------
def parse_date_iso(s: Optional[str]) -> datetime:
    if not s:
        return datetime.utcnow().replace(tzinfo=timezone.utc)
    # try ISO parse robustly
    try:
        # Python's fromisoformat accepts many formats but not trailing 'Z'
        if s.endswith("Z"):
            s2 = s[:-1]
            dt = datetime.fromisoformat(s2)
            return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
        dt = datetime.fromisoformat(s)
        return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
    except Exception:
        # fallback simple parse tries
        try:
            # attempt common formats
            for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
                try:
                    dt = datetime.strptime(s, fmt)
                    return dt.replace(tzinfo=timezone.utc)
                except Exception:
                    continue
        except Exception:
            pass
    # fallback to now UTC
    return datetime.utcnow().replace(tzinfo=timezone.utc)

def random_timestamp_within_7days(published_date: Optional[str], rng: random.Random) -> str:
    start = parse_date_iso(published_date)
    end = start + timedelta(days=7)
    total = int((end - start).total_seconds())
    if total < 0:
        total = 0
    t = start + timedelta(seconds=rng.randint(0, total))
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def normalize_whitespace(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()

def choose_aspect_from_text(text: str, rng: random.Random) -> str:
    # heuristic: pick a meaningful substring (e.g., numbers, phrases)
    if not text:
        return "the clause"
    # try to find a phrase like '30 days' or 'fees' or 'penalty'
    m = re.search(r"(\d+\s*(?:days|day|weeks|months|years))", text, flags=re.IGNORECASE)
    if m:
        return m.group(1)
    # fallback longest token >4 chars
    toks = re.findall(r"[A-Za-z0-9]{4,}", text)
    if toks:
        return rng.choice(toks)
    return "the clause"

def maybe_hinglishize(s: str, rng: random.Random) -> str:
    # lightweight code-mix: replace 0-2 keywords and sometimes add a Hinglish suffix/prefix
    text = s
    keys = list(HINGLISH_REPLACEMENTS.keys())
    # try replacing words present in text
    replaced = 0
    for key in rng.sample(keys, k=min(2, len(keys))):
        if re.search(r"\b" + re.escape(key) + r"\b", text, flags=re.IGNORECASE):
            repl = rng.choice(HINGLISH_REPLACEMENTS[key])
            text = re.sub(r"\b" + re.escape(key) + r"\b", repl, text, count=1, flags=re.IGNORECASE)
            replaced += 1
    # sometimes add a casual short phrase
    if rng.random() < 0.4:
        suffix = rng.choice(["bhai", "kripya", "dhanyavaad", "please batao"])
        if rng.random() < 0.5:
            text = f"{text}, {suffix}"
        else:
            text = f"{suffix} — {text}"
    # keep length constraints
    text = normalize_whitespace(text)
    if len(text) > 300:
        text = text[:297].rstrip() + "..."
    return text

def ensure_unique(texts: List[str], rng: random.Random) -> List[str]:
    seen = set()
    out = []
    for i, t in enumerate(texts):
        base = normalize_whitespace(t)
        key = base.lower()
        if key not in seen:
            out.append(base)
            seen.add(key)
            continue
        # if duplicate, make a small deterministic variant
        suffix = rng.choice(["(please clarify)", "(plz clarify)", "(request)"])
        variant = normalize_whitespace(base + " " + suffix)
        # if still duplicate, append index
        if variant.lower() in seen:
            variant = f"{base} ({i+1})"
        out.append(variant)
        seen.add(variant.lower())
    return out

# ---------- Core generator ----------
def generate_comments_for_bill(bill: Dict[str, Any], per_bill: int, hinglish_percent: float, rng: random.Random) -> List[Dict[str, Any]]:
    # compute exact stance counts
    raw_counts = {k: BASE_DISTRIBUTION[k] * per_bill for k in BASE_DISTRIBUTION}
    int_counts = {k: int(round(raw_counts[k])) for k in raw_counts}
    diff = per_bill - sum(int_counts.values())
    if diff != 0:
        # largest remainder style
        remainders = {k: raw_counts[k] - int_counts[k] for k in raw_counts}
        for _ in range(diff):
            key = max(remainders, key=remainders.get)
            int_counts[key] += 1
            remainders[key] = -1  # avoid choosing again if tie

    # build a stance list (exact counts) and shuffle deterministically
    stance_list = []
    for k, cnt in int_counts.items():
        stance_list.extend([k] * cnt)
    rng.shuffle(stance_list)

    clauses = bill.get("clauses") or []
    clause_ids = [c.get("clause_id") for c in clauses if c.get("clause_id")]
    clause_texts = {c.get("clause_id"): c.get("clause_text", "") for c in clauses if c.get("clause_id")}

    generated_texts: List[str] = []
    meta_records: List[Dict[str, Any]] = []

    # generate per stance using templates
    for i in range(per_bill):
        stance = stance_list[i]
        stakeholder = rng.choice(ALLOWED_STAKEHOLDERS)
        use_clause = (len(clause_ids) > 0 and rng.random() < 0.6)  # 60% clause-specific
        clause_ref = None
        clause_text = ""
        if use_clause:
            clause_ref = rng.choice(clause_ids)
            clause_text = clause_texts.get(clause_ref, "")

        # pick template pool
        if stance == "support":
            tpl = rng.choice(GENERAL_TEMPLATES + CLAUSE_TEMPLATES)
        elif stance == "oppose":
            tpl = rng.choice([t for t in (CLAUSE_TEMPLATES + GENERAL_TEMPLATES) if "concern" in t.lower() or "increase" in t.lower()] + CLARIFICATION_TEMPLATES)
        elif stance == "amendment_proposed":
            tpl = rng.choice(AMENDMENT_TEMPLATES + CLAUSE_TEMPLATES)
        elif stance == "implementation_concern":
            tpl = rng.choice(IMPLEMENTATION_TEMPLATES + CLAUSE_TEMPLATES)
        else:  # clarification_requested
            tpl = rng.choice(CLARIFICATION_TEMPLATES + CLAUSE_TEMPLATES)

        aspect = choose_aspect_from_text(clause_text, rng) if clause_text else "the provision"
        # attempt to choose numbers for amendment templates
        num = None
        num2 = None
        num_match = re.search(r"(\d+)", clause_text)
        if num_match:
            num = num_match.group(1)
            try:
                num2 = str(int(num) * 2)
            except Exception:
                num2 = num

        # fill template placeholders safely
        try:
            full_text = tpl.format(cl=clause_ref or "N/A", aspect=aspect, num=num or "30 days", num2=num2 or "60 days", old="30 days", new="60 days")
        except Exception:
            full_text = tpl if isinstance(tpl, str) else "Comment on " + (bill.get("title") or bill.get("bill_id"))

        # small diversification: add reason phrases
        reason_phrases = [
            "This will impact operational costs.",
            "This could delay projects.",
            "This benefits transparency.",
            "This needs clearer definitions.",
            "This is a potential compliance risk."
        ]
        if rng.random() < 0.35:
            reason = rng.choice(reason_phrases)
            full_text = f"{full_text} {reason}"

        # ensure min length
        if len(full_text) < 20:
            full_text = full_text + " Please provide details."

        generated_texts.append(normalize_whitespace(full_text))
        meta_records.append({
            "clause_referred": clause_ref,
            "stakeholder_type": stakeholder,
            "stance": stance
        })

    # dedupe & ensure uniqueness
    unique_texts = ensure_unique(generated_texts, rng)

    # If uniqueness reduced count (unlikely), pad by generating new synth comments
    if len(unique_texts) < per_bill:
        need = per_bill - len(unique_texts)
        for _ in range(need):
            extra = rng.choice(GENERAL_TEMPLATES)
            unique_texts.append(normalize_whitespace(extra + " Please clarify."))
            meta_records.append({
                "clause_referred": None,
                "stakeholder_type": rng.choice(ALLOWED_STAKEHOLDERS),
                "stance": rng.choice(ALLOWED_STANCES)
            })

    # enforce final length and index alignment
    unique_texts = unique_texts[:per_bill]
    meta_records = meta_records[:per_bill]

    # Force Hinglish on exact number of comments (deterministic selection)
    hinglish_count = int(round(per_bill * hinglish_percent))
    indices = list(range(per_bill))
    rng.shuffle(indices)
    hinglish_indices = set(indices[:hinglish_count])
    final_comments: List[Dict[str, Any]] = []
    for i in range(per_bill):
        ft = unique_texts[i]
        if i in hinglish_indices:
            ft = maybe_hinglishize(ft, rng)
        # final safety trim
        ft = normalize_whitespace(ft)
        if len(ft) > 300:
            ft = ft[:297].rstrip() + "..."
        final_comments.append({
            "clause_referred": meta_records[i].get("clause_referred"),
            "stakeholder_type": meta_records[i].get("stakeholder_type") or rng.choice(ALLOWED_STAKEHOLDERS),
            "stance": meta_records[i].get("stance") or rng.choice(ALLOWED_STANCES),
            "full_text": ft
        })

    # final validation: ensure all full_text unique again
    seen = set()
    for j, c in enumerate(final_comments):
        k = c["full_text"].lower()
        if k in seen:
            # if duplicate, append index
            final_comments[j]["full_text"] = f"{c['full_text']} ({j+1})"
        seen.add(final_comments[j]["full_text"].lower())

    # finalize with IDs and timestamps
    out_comments: List[Dict[str, Any]] = []
    for j, c in enumerate(final_comments):
        comment_id = f"{bill.get('bill_id')}-COM{(j+1):03d}"
        ts = random_timestamp_within_7days(bill.get("published_date"), rng)
        out_comments.append({
            "comment_id": comment_id,
            "bill_id": bill.get("bill_id"),
            "clause_referred": c.get("clause_referred"),
            "timestamp": ts,
            "stakeholder_type": c.get("stakeholder_type"),
            "full_text": c.get("full_text"),
            "stance": c.get("stance"),
        })
    return out_comments

# ---------- CLI ----------
def main():
    ap = argparse.ArgumentParser(description="Generate stakeholder comments per bill (no LLM).")
    ap.add_argument("--bills", help="path to bills.json (alternative to positional bills_file)")
    ap.add_argument("bills_file", nargs="?", help="positional path to bills.json (optional if --bills used)")
    ap.add_argument("--per-bill", type=int, default=50, help="number of comments per bill (default 50)")
    ap.add_argument("--outdir", default="./out", help="output directory")
    ap.add_argument("--num-bills", type=int, default=10, help="how many bills from the file to process (default 10)")
    ap.add_argument("--hinglish-percent", type=float, default=0.30, help="fraction of comments to force to Hinglish (0.0-1.0)")
    ap.add_argument("--seed", type=int, default=42, help="random seed (deterministic outputs)")
    args = ap.parse_args()

    bills_path = args.bills if args.bills else args.bills_file
    if not bills_path or not os.path.isfile(bills_path):
        print("ERROR: bills JSON file not found. Provide --bills path or positional file.")
        return

    with open(bills_path, "r", encoding="utf-8") as f:
        bills = json.load(f)
    if not isinstance(bills, list):
        print("ERROR: bills.json must contain a JSON array of bills.")
        return

    total_bills = min(args.num_bills, len(bills))
    if total_bills < args.num_bills:
        print(f"Warning: only {len(bills)} bills in file; will generate for {total_bills} bills.")

    os.makedirs(args.outdir, exist_ok=True)
    rng = random.Random(args.seed)

    for idx in range(total_bills):
        bill = bills[idx]
        print(f"[{idx+1}/{total_bills}] Generating {args.per_bill} comments for bill_id={bill.get('bill_id')} title={bill.get('title')}")
        comments = generate_comments_for_bill(bill, args.per_bill, args.hinglish_percent, rng)

        # write file as bill{n}_comments.json
        outpath = os.path.join(args.outdir, f"bill{idx+1}_comments.json")
        with open(outpath, "w", encoding="utf-8") as fo:
            json.dump(comments, fo, indent=2, ensure_ascii=False)
        # also print small stats
        hinglish_detected = sum(1 for c in comments if any(w in c["full_text"].lower() for w in ["bhai", "kripya", "dhanyavaad", "batao"]))
        stance_counts = {}
        for s in ALLOWED_STANCES:
            stance_counts[s] = sum(1 for c in comments if c["stance"] == s)
        print(f"  Wrote {outpath} ({len(comments)} comments). Hinglish ~{hinglish_detected}/{len(comments)}. Stances: {stance_counts}")

    print("Done. All files in:", args.outdir)

if __name__ == "__main__":
    import argparse
    main()
