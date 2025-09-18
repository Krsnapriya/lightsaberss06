import json
from collections import Counter

def analyze_bill_008_comments():
    """Analyze the formatted comments for Bill 008"""
    
    with open('PS25035-B008_comments_formatted.json', 'r', encoding='utf-8') as f:
        comments = json.load(f)
    
    print("=== ANALYSIS: Medical Device Post-Market Surveillance Bill (PS25035-B008) ===")
    print(f"Total Comments: {len(comments)}")
    print(f"Bill: Medical Device Post-Market Surveillance and Reporting Bill")
    print(f"Comment ID Range: {comments[0]['comment_id']} to {comments[-1]['comment_id']}")
    
    # Stance distribution
    stance_counts = Counter(comment['stance'] for comment in comments)
    print(f"\n--- Stance Distribution ---")
    for stance, count in stance_counts.items():
        percentage = (count / len(comments)) * 100
        print(f"  {stance}: {count} ({percentage:.1f}%)")
    
    # Stakeholder distribution  
    stakeholder_counts = Counter(comment['stakeholder_type'] for comment in comments)
    print(f"\n--- Stakeholder Distribution ---")
    for stakeholder, count in stakeholder_counts.items():
        percentage = (count / len(comments)) * 100
        print(f"  {stakeholder}: {count} ({percentage:.1f}%)")
    
    # Clause references
    clause_counts = Counter(comment['clause_referred'] for comment in comments)
    print(f"\n--- Clause References ---")
    for clause, count in clause_counts.items():
        percentage = (count / len(comments)) * 100
        print(f"  {clause}: {count} ({percentage:.1f}%)")
    
    # Multilingual comments
    multilingual = [c for c in comments if any(char in c['full_text'] for char in 'हिंदीयेकेलेबसाकोगाने')]
    print(f"\n--- Multilingual Content ---")
    print(f"  Multilingual comments: {len(multilingual)} ({(len(multilingual)/len(comments))*100:.1f}%)")
    
    # Sample multilingual comments
    if multilingual:
        print(f"\n--- Sample Multilingual Comments ---")
        for i, comment in enumerate(multilingual[:3]):
            print(f"  {i+1}. [{comment['stance']}] {comment['full_text'][:100]}...")

if __name__ == "__main__":
    analyze_bill_008_comments()