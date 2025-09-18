import json
import random
from datetime import datetime, timedelta
import uuid

# Load bills data
def load_bills():
    with open('bills.json', 'r', encoding='utf-8') as file:
        return json.load(file)

# Generate timestamp within 7 days of bill published_date
def generate_timestamp(published_date):
    base_date = datetime.fromisoformat(published_date)
    days_offset = random.randint(0, 6)
    hours_offset = random.randint(0, 23)
    minutes_offset = random.randint(0, 59)
    
    comment_date = base_date + timedelta(days=days_offset, hours=hours_offset, minutes=minutes_offset)
    return comment_date.isoformat()

# Stakeholder types
STAKEHOLDER_TYPES = ["industry", "citizen", "ngo", "law_firm", "academic", "government_body"]

# Stance distribution (target percentages)
STANCE_DISTRIBUTION = {
    "support": 25,
    "oppose": 30, 
    "amendment_proposed": 20,
    "implementation_concern": 15,
    "clarification_requested": 10
}

# Generate stance based on distribution
def get_random_stance():
    stances = []
    for stance, percentage in STANCE_DISTRIBUTION.items():
        stances.extend([stance] * percentage)
    return random.choice(stances)

# Sample comment templates by stance
COMMENT_TEMPLATES = {
    "support": [
        "This provision will significantly improve transparency in corporate reporting.",
        "Strongly support this digital initiative - it's time to modernize our corporate filings.",
        "This bill addresses long-standing issues in corporate accountability. Excellent move.",
        "Digital standardization is crucial for regulatory efficiency. Full support.",
        "यह bill bahut अच्छा है for transparency and accountability.",
    ],
    "oppose": [
        "The compliance burden on small companies will be excessive with these requirements.",
        "Implementation timeline is too aggressive for most organizations to adapt.",
        "This will increase operational costs significantly without proportional benefits.",
        "The penalties seem disproportionate to the violation severity.",
        "बहुत ज्यादा compliance burden hai - small businesses ke liye mushkil hoga.",
    ],
    "amendment_proposed": [
        "Suggest extending the compliance timeline from 30 days to 60 days for better implementation.",
        "Clause 3 should include a grace period for first-time violations.",
        "Replace 'administrative penalties' with 'warning notices' for initial non-compliance.",
        "The turnover threshold should be increased to ₹50 crore from the current limit.",
        "Phased compliance timeline को 6 months से बढ़ाकर 12 months करना चाहिए।",
    ],
    "implementation_concern": [
        "How will the digital infrastructure handle the volume of submissions from all companies?",
        "Concerned about data security measures for sensitive corporate information.",
        "The technical specifications for machine-readable format need clarification.",
        "What support will be provided to companies lacking technical expertise?",
        "Implementation के लिए proper training और support system होना जरूरी है।",
    ],
    "clarification_requested": [
        "Please clarify what constitutes 'material disclosures' under this bill.",
        "Need clarification on the exact format requirements for digital submissions.",
        "What are the specific criteria for 'prescribed threshold' mentioned in clause 4?",
        "How will the public index be maintained and what information will be accessible?",
        "Registrar की powers और responsibilities को clearly define करना होगा।",
    ]
}

# Generate comment text
def generate_comment_text(stance, bill_data, clause_id=None):
    templates = COMMENT_TEMPLATES[stance]
    base_text = random.choice(templates)
    
    # Add context-specific modifications
    if clause_id:
        clause_data = next((c for c in bill_data['clauses'] if c['clause_id'] == clause_id), None)
        if clause_data:
            if "penalty" in clause_data['keywords'] and stance == "amendment_proposed":
                base_text = f"For clause {clause_data['clause_number']}: {base_text}"
    
    return base_text

# Generate a single comment
def generate_comment(bill_data, comment_index):
    comment_id = f"{bill_data['bill_id']}-COM{comment_index:03d}"
    
    # 70% chance to refer to a specific clause, 30% general
    clause_referred = None
    if random.random() < 0.7:
        clause_referred = random.choice(bill_data['clauses'])['clause_id']
    
    timestamp = generate_timestamp(bill_data['published_date'])
    stakeholder_type = random.choice(STAKEHOLDER_TYPES)
    stance = get_random_stance()
    
    full_text = generate_comment_text(stance, bill_data, clause_referred)
    
    return {
        "comment_id": comment_id,
        "bill_id": bill_data['bill_id'],
        "clause_referred": clause_referred,
        "timestamp": timestamp,
        "stakeholder_type": stakeholder_type,
        "full_text": full_text,
        "stance": stance
    }

# Generate 100 comments for a specific bill
def generate_comments_for_bill(bill_data, num_comments=100):
    comments = []
    for i in range(1, num_comments + 1):
        comment = generate_comment(bill_data, i)
        comments.append(comment)
    return comments

# Main function
def main():
    # Load bills
    bills = load_bills()
    
    # Select first bill for comment generation
    target_bill = bills[0]  # Corporate Digital Disclosure and Accountability Bill
    
    print(f"Generating 100 comments for: {target_bill['title']}")
    
    # Generate comments
    comments = generate_comments_for_bill(target_bill, 100)
    
    # Save to file
    output_filename = f"{target_bill['bill_id']}_comments.json"
    with open(output_filename, 'w', encoding='utf-8') as file:
        json.dump(comments, file, indent=2, ensure_ascii=False)
    
    print(f"Generated {len(comments)} comments saved to {output_filename}")
    
    # Print sample comments
    print("\nSample generated comments:")
    for i, comment in enumerate(comments[:5]):
        print(f"{i+1}. [{comment['stance']}] {comment['full_text']}")

if __name__ == "__main__":
    main()