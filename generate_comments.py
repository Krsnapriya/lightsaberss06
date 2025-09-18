"""
generate_comments_v2.py
Improved comment generator: more lexical variety, clause-aware text, stakeholder personas,
nuance combos, and better code-mix.

Dependencies: optional 'faker' for extra variety.
Run: python generate_comments_v2.py
Output: comments_v2.json
"""

import json, random, datetime, re
from pathlib import Path
from collections import Counter

# Optional dependency: Faker for organization-like phrases (install if desired)
try:
    from faker import Faker
    fake = Faker()
except Exception:
    fake = None

# === CONFIG ===
NUM_COMMENTS = 100
BILLS_FILE = Path("2nd_bill.json")
OUTPUT_FILE = Path("2ndbill_comments.json")

STAKEHOLDER_TYPES = ["industry", "citizen", "ngo", "law_firm", "academic", "government_body"]
PRIMARY_STANCES = ["support", "oppose", "amendment_proposed", "implementation_concern", "clarification_requested"]

# target distribution (primary stance)
STANCE_COUNTS = {"support":25, "oppose":30, "amendment_proposed":20, "implementation_concern":15, "clarification_requested":10}

HINGLISH_SNIPPETS = [
    "isse compliance aasaan hogi", "yeh bahut useful hai", "bahut zyada burden lagega",
    "please clarify ki kaunsa timeline applicable hoga", "thoda relax kar do", "ye clause vague hai",
    "documentation process lengthy hai", "implementation tough hai bhai"
]

SYNONYMS = {
    "support": ["back", "endorse", "welcome", "favour"],
    "oppose": ["oppose", "object to", "resist", "reject"],
    "concern": ["concern", "worry", "flag", "raise issues about"],
    "clarify": ["clarify", "explain", "specify", "define"]
}

# persona-specific language bits
PERSONA_OPENERS = {
    "industry": ["As an industry representative,", "From an industry perspective,", "Industry note:"],
    "citizen": ["As a citizen,", "From the public's perspective,", "I am concerned that"],
    "ngo": ["As an NGO focused on transparency,", "Civil society note:", "NGO submission:"],
    "law_firm": ["On behalf of clients,", "Legal submission:", "Counsel's note:"],
    "academic": ["From a research perspective,", "Academic comment:", "Study-based observation:"],
    "government_body": ["Regulatory input:", "Official comment:", "Government submission:"]
}

# small set of clause-aware sentence patterns
# small set of clause-aware sentence patterns (avoid inline .capitalize() calls)
CLAUSE_PATTERNS = [
    "Clause {clause_no} mentions {keyword}, which raises {issue_word} because {reason}.",
    "{keyword_cap} in clause {clause_no} needs clearer definition; without it {problem}.",
    "We suggest amending clause {clause_no}: {edit_suggestion}.",
    "The requirement for {keyword} (clause {clause_no}) will impact {who} due to {why}."
]

PROBLEM_FRAGMENTS = [
    "increased operational cost",
    "data privacy and PII exposure",
    "smaller firms lacking capacity",
    "higher compliance overhead",
    "ambiguous enforcement"
]

EDIT_SUGGESTIONS = [
    "replace '30 days' with '60 days'",
    "cap penalty at '1% of annual turnover'",
    "exempt entities below INR 5 crore turnover",
    "clarify 'data provenance' with standard schema reference"
]

# fraction of comments that contain combined/nuanced stance (primary + hedge)
NUANCE_FRACTION = 0.13

# === helpers ===

def load_bills(path: Path = BILLS_FILE):
    """
    Load bills.json and normalize to a list of bill dicts.
    Accepts either:
      - a JSON array of bills (list)
      - a JSON object mapping bill_id -> bill object (dict)
    If keys were bill_ids and bill objects lack 'bill_id', we inject it.
    """
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Place bills.json in the same folder as this script.")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Normalize different possible shapes into a list of bill dicts
    if isinstance(data, dict):
        # If the JSON is { "PS25035-B001": { ...bill... }, ... }
        bills = []
        for key, val in data.items():
            if isinstance(val, dict):
                # ensure bill_id exists
                if "bill_id" not in val or not val.get("bill_id"):
                    val["bill_id"] = str(key)
                bills.append(val)
            else:
                # val is not a dict (unlikely) — convert to a minimal dict
                bills.append({"bill_id": str(key), "raw": val})
    elif isinstance(data, list):
        bills = data
    else:
        raise ValueError("Unexpected bills.json structure: expected list or dict.")

    if not bills:
        raise ValueError("No bills found in bills.json")

    return bills

def choose_clause(bill, prob_null=0.18):
    if not bill.get("clauses"):
        return None
    return None if random.random() < prob_null else random.choice(bill["clauses"])


def _parse_published_date_safe(published):
    """
    Try to turn various published_date shapes into a datetime.
    If missing or unparseable, return current datetime as fallback.
    """
    if not published:
        return datetime.datetime.now()
    # If already a datetime object
    if isinstance(published, datetime.datetime):
        return published
    # If it's numeric (unix ts)
    if isinstance(published, (int, float)):
        try:
            return datetime.datetime.fromtimestamp(published)
        except Exception:
            return datetime.datetime.now()
    # Otherwise try to parse string-ish values
    s = str(published).strip()
    # Common ISO forms will be handled by fromisoformat
    try:
        # Python's fromisoformat accepts YYYY-MM-DD and many ISO variants
        return datetime.datetime.fromisoformat(s)
    except Exception:
        pass
    # Try a couple common fallbacks
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(s, fmt)
        except Exception:
            continue
    # Last resort: now
    return datetime.datetime.now()

def iso_ts_within_7_days(published_date):
    """
    Return an ISO8601 timestamp within 0-6 days after published_date.
    If published_date missing or invalid, use now() as base.
    """
    base = _parse_published_date_safe(published_date)
    days = random.randint(0, 6)
    secs = random.randint(0, 86399)
    ts = base + datetime.timedelta(days=days, seconds=secs)
    return ts.isoformat()

def maybe_hinglish(sent, intensity=0.3):
    # intensity = probability of insertion and how many snippets to insert
    if random.random() >= intensity:
        return sent
    n = 1 if random.random() < 0.7 else 2
    snippets = random.sample(HINGLISH_SNIPPETS, n)
    # insert at random location: front, middle, or end
    loc = random.choice(["front","mid","end"])
    if loc=="front":
        return f"{snippets[0].capitalize()}, {sent}"
    if loc=="end":
        return f"{sent} ({snippets[0]})."
    # mid: insert after first clause-like comma if present else after first 8 words
    parts = sent.split(",")
    if len(parts) > 1:
        parts.insert(1, snippets[0])
        return ", ".join(parts)
    words = sent.split()
    idx = min(8, len(words))
    words.insert(idx, f"({snippets[0]})")
    return " ".join(words)

def synonym_replace(word_category, text):
    # simple replacement: if category exists, swap first relevant word
    if word_category in SYNONYMS:
        syn = random.choice(SYNONYMS[word_category])
        # naive replace of root words
        if word_category=="support":
            return re.sub(r'\bsupport\b|\bendorse\b', syn, text, flags=re.I)
        if word_category=="oppose":
            return re.sub(r'\boppose\b|\bobject\b|\breject\b', syn, text, flags=re.I)
    return text


def persona_sentence(stakeholder, stance, clause=None):
    opener = random.choice(PERSONA_OPENERS.get(stakeholder, ["Comment:"]))
    body = ""

    # Normalize clause info safely
    clause_obj = None
    if clause:
        # clause might be a dict (expected) or a string (sometimes)
        if isinstance(clause, dict):
            clause_obj = clause
        else:
            # make a minimal dict so code below can assume dict keys
            clause_obj = {"clause_id": str(clause), "clause_number": str(clause), "keywords": [str(clause)]}

    # clause-aware branch
    if clause_obj and random.random() < 0.65:
        pat = random.choice(CLAUSE_PATTERNS)
        # normalize keywords: could be list or string or missing
        raw_keywords = clause_obj.get("keywords") or clause_obj.get("keyword") or ["provision"]
        if isinstance(raw_keywords, str):
            keywords = [raw_keywords]
        else:
            keywords = list(raw_keywords) if raw_keywords else ["provision"]
        keyword = keywords[0] if keywords else "provision"
        keyword_cap = keyword.capitalize() if isinstance(keyword, str) else str(keyword)

        clause_no = clause_obj.get("clause_number") or clause_obj.get("clause_id") or "?"
        issue = random.choice(PROBLEM_FRAGMENTS)
        reason = random.choice(["lack of clear guidance", "costs for small firms", "data protection concerns"])
        edit = random.choice(EDIT_SUGGESTIONS)

        body = pat.format(
            clause_no=clause_no,
            keyword=keyword,
            keyword_cap=keyword_cap,
            issue_word=issue,
            reason=reason,
            edit_suggestion=edit,
            who="SMEs",
            why=reason,
            problem=reason
        )
    else:
        # Generic non-clause sentence based on stance (unchanged logic)
        if stance == "support":
            body = random.choice([
                "We welcome this step; it will enhance transparency and reduce reconciliation work.",
                "Support: aligns with digitalisation goals and benefits compliance clarity."
            ])
        elif stance == "oppose":
            body = random.choice([
                "We oppose this because it creates undue burden for smaller firms.",
                "Opposed: the penalties are disproportionate and lack a fair appeal mechanism."
            ])
        elif stance == "amendment_proposed":
            body = random.choice([
                "Propose an amendment to ease phasing: " + random.choice(EDIT_SUGGESTIONS),
                "Suggest specific edits to clause language to avoid ambiguity."
            ])
        elif stance == "implementation_concern":
            body = random.choice([
                "Major implementation concerns: capacity of registrars and data handling at scale.",
                "Concerned about operational readiness and resourcing for quarterly reporting."
            ])
        else:
            body = random.choice([
                "Please clarify the scope and enforcement timeline.",
                "Need clarification on whether thresholds apply to consolidated groups."
            ])

    # optionally attach a fake org (if faker installed)
    if fake and random.random() < 0.25:
        org = fake.company()
        body = f"{body} (submitted by {org})"

    return f"{opener} {body}"

def generate_comment_obj(counter, bill, primary_stance, stakeholder):
    clause = choose_clause(bill)
    clause_ref = clause["clause_id"] if clause else None
    ts = iso_ts_within_7_days(bill.get("published_date"))
    # decide if nuanced (add hedge sentence with other stance)
    is_nuanced = random.random() < NUANCE_FRACTION
    # build 1-3 sentences
    sentences = []
    # persona-based core sentence
    sentences.append(persona_sentence(stakeholder, primary_stance, clause))
    # optionally add a hedge/nuance sentence
    if is_nuanced:
        # pick a complementary stance/concern
        hedge = random.choice([s for s in PRIMARY_STANCES if s != primary_stance])
        hedge_text = persona_sentence(stakeholder, hedge, clause)
        # shorten hedge to show "supportive but concerned" style
        hedge_text = re.sub(r'^(.*?:)\s*', '', hedge_text)  # drop opener for second sentence
        hedge_text = "However, " + hedge_text[0].lower() + hedge_text[1:] if hedge_text else ""
        sentences.append(hedge_text)
    # add a short clarifying/question sentence sometimes
    if random.random() < 0.25:
        sentences.append(random.choice([
            "Could the registrar publish implementation guidance?",
            "How will exemptions be computed in practice?",
            "Please provide examples or a template for the machine-readable format."
        ]))
    # join and apply hinglish mixing variable intensity
    raw_text = " ".join(sentences)
    intensity = 0.30 if random.random() < 0.30 else 0.08
    final_text = maybe_hinglish(raw_text, intensity=intensity)
    # apply occasional synonym swap for variety
    if random.random() < 0.2:
        final_text = synonym_replace(random.choice(["support","oppose"]), final_text)
    # build comment id
    comment_id = f"{bill['bill_id']}-COM{counter:03d}"
    return {
        "comment_id": comment_id,
        "bill_id": bill["bill_id"],
        "clause_referred": clause_ref,
        "timestamp": ts,
        "stakeholder_type": stakeholder,
        "full_text": final_text,
        "stance": primary_stance
    }

def generate_comments(bills, total=NUM_COMMENTS):
    # build stance queue per distribution
    stance_queue = []
    for s,c in STANCE_COUNTS.items():
        stance_queue += [s]*c
    if len(stance_queue) < total:
        stance_queue += ["support"]*(total - len(stance_queue))
    random.shuffle(stance_queue)
    comments=[]
    counter=1
    for stance in stance_queue[:total]:
        bill = random.choice(bills)
        stakeholder = random.choice(STAKEHOLDER_TYPES)
        obj = generate_comment_obj(counter, bill, stance, stakeholder)
        comments.append(obj)
        counter+=1
    random.shuffle(comments)
    return comments

def main():
    random.seed(123)  # deterministic during dev
    bills = load_bills()
    comments = generate_comments(bills, NUM_COMMENTS)
    # final validation quick checks
    assert len(comments)==NUM_COMMENTS
    # write
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(comments, f, ensure_ascii=False, indent=2)
    # print brief summary
    st_counts = Counter(c["stance"] for c in comments)
    print(f"Wrote {len(comments)} comments to {OUTPUT_FILE.name}. Stance counts: {dict(st_counts)}")

if __name__=="__main__":
    main()
