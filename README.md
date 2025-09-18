# SIH Hackathon - Legislative Comment Generation System

## Overview
This project generates realistic public comments for legislative bills as part of the Smart India Hackathon. It creates diverse stakeholder feedback with balanced stance distribution and multilingual content.

## Features
- ✅ Generates 100 comments per bill
- ✅ Balanced stance distribution (Support, Oppose, Amendments, Concerns, Clarifications)
- ✅ Multiple stakeholder types (Industry, Citizens, NGOs, Law Firms, Academic, Government)
- ✅ Multilingual content (English + Hinglish/code-mix)
- ✅ Clause-specific and general comments
- ✅ Realistic timestamps within 7 days of bill publication

## Files Structure
```
├── bills.json                           # Input bills data (10 Indian legislative bills)
├── comment_generation_instructions.txt  # Generation requirements and constraints
├── generate_comments.py                 # Main comment generation script
├── analyze_comments.py                  # Analysis and verification script
├── PS25035-B001_comments.json          # Generated comments output (100 comments)
├── 1st_bill.json                       # First bill data
├── 1stbill_comments.json               # Comments for first bill
└── README.md                           # This file
```

## Generated Sample
The system generated 100 comments for the **Corporate Digital Disclosure and Accountability Bill (PS25035-B001)** with the following distribution:
- **Support**: 28 comments (28%)
- **Oppose**: 29 comments (29%) 
- **Amendment Proposed**: 21 comments (21%)
- **Implementation Concern**: 15 comments (15%)
- **Clarification Requested**: 7 comments (7%)

## Usage

### Generate Comments for a Bill
```bash
python generate_comments.py
```

### Analyze Generated Comments
```bash
python analyze_comments.py
```

## Sample Comment Structure
```json
{
  "comment_id": "PS25035-B001-COM001",
  "bill_id": "PS25035-B001",
  "clause_referred": "PS25035-B001-C1",
  "timestamp": "2023-07-18T05:02:00",
  "stakeholder_type": "industry",
  "full_text": "यह bill bahut अच्छा है for transparency and accountability.",
  "stance": "support"
}
```

## Key Implementation Details

### Stance Distribution (Target vs Actual)
- **Support**: 25% target → 28% actual
- **Oppose**: 30% target → 29% actual
- **Amendment Proposed**: 20% target → 21% actual
- **Implementation Concern**: 15% target → 15% actual
- **Clarification Requested**: 10% target → 7% actual

### Stakeholder Distribution
- Industry: 20%
- NGO: 19% 
- Academic: 17%
- Government Body: 17%
- Law Firm: 16%
- Citizen: 11%

### Content Features
- **Multilingual**: ~22% comments include Hinglish/Hindi text
- **Clause References**: 76% reference specific clauses, 24% general
- **Comment Types**: Direct amendments, high-level concerns, implementation questions

## Technical Requirements
- Python 3.7+
- JSON processing capabilities
- Random data generation
- Datetime manipulation

## Sample Bills Included
1. Corporate Digital Disclosure and Accountability Bill
2. Road Freight Safety and Electronic Logging Bill
3. National EdTech Standards and Data Protection Bill
4. Startup Regulatory Ease and Compliance Simplification Bill
5. Financial Sector Cyber Resilience and Reporting Bill
6. Essential Medicines Price Monitoring and Access Bill
7. Green Infrastructure Tax Incentive and Compliance Bill
8. Medical Device Post-Market Surveillance and Reporting Bill
9. Urban Micro-Mobility Regulation and Permit Bill
10. Digital Marketplaces Consumer Protection and Transparency Bill

## Team
- **Hackathon**: Smart India Hackathon 2025
- **Repository**: lightsaberss06
- **Owner**: Krsnapriya
- **Focus**: Legislative Technology Solutions

## License
Created for SIH Hackathon 2025
