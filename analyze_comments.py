import json
from collections import Counter

# Load and analyze the generated comments
def analyze_comments(filename):
    with open(filename, 'r', encoding='utf-8') as file:
        comments = json.load(file)
    
    print(f"Total comments generated: {len(comments)}")
    print(f"Bill ID: {comments[0]['bill_id'] if comments else 'N/A'}")
    
    # Analyze stance distribution
    stance_counts = Counter(comment['stance'] for comment in comments)
    print("\nStance Distribution:")
    for stance, count in stance_counts.items():
        percentage = (count / len(comments)) * 100
        print(f"  {stance}: {count} ({percentage:.1f}%)")
    
    # Analyze stakeholder types
    stakeholder_counts = Counter(comment['stakeholder_type'] for comment in comments)
    print("\nStakeholder Type Distribution:")
    for stakeholder, count in stakeholder_counts.items():
        percentage = (count / len(comments)) * 100
        print(f"  {stakeholder}: {count} ({percentage:.1f}%)")
    
    # Check clause references
    clause_refs = [comment['clause_referred'] for comment in comments]
    specific_refs = [ref for ref in clause_refs if ref is not None]
    general_comments = len([ref for ref in clause_refs if ref is None])
    
    print(f"\nClause References:")
    print(f"  Specific clause references: {len(specific_refs)} ({(len(specific_refs)/len(comments))*100:.1f}%)")
    print(f"  General comments: {general_comments} ({(general_comments/len(comments))*100:.1f}%)")
    
    # Show some sample multilingual comments
    multilingual_comments = [c for c in comments if any(char in c['full_text'] for char in 'हिंदीबेंगালीगुजरातीमराठीतमिळ')]
    print(f"\nMultilingual comments found: {len(multilingual_comments)}")
    if multilingual_comments:
        print("Sample multilingual comments:")
        for i, comment in enumerate(multilingual_comments[:3]):
            print(f"  {i+1}. {comment['full_text']}")

if __name__ == "__main__":
    analyze_comments("PS25035-B001_comments.json")