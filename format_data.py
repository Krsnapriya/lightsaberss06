import json
from datetime import datetime

def format_processed_data(input_file, output_file):
    """
    Convert pandas-style JSON to proper array of comment objects
    """
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Get the number of comments
    num_comments = len(data['comment_id'])
    
    # Convert to proper format
    formatted_comments = []
    
    for i in range(num_comments):
        # Convert timestamp from milliseconds to ISO format
        timestamp_ms = data['timestamp'][str(i)]
        timestamp_iso = datetime.fromtimestamp(timestamp_ms / 1000).isoformat()
        
        comment = {
            "comment_id": data['comment_id'][str(i)],
            "bill_id": data['bill_id'][str(i)],
            "clause_referred": data['clause_referred'][str(i)],
            "timestamp": timestamp_iso,
            "stakeholder_type": data['stakeholder_type'][str(i)],
            "full_text": data['full_text'][str(i)],
            "stance": data['stance'][str(i)]
        }
        
        formatted_comments.append(comment)
    
    # Save the formatted data
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(formatted_comments, f, indent=2, ensure_ascii=False)
    
    print(f"Formatted {len(formatted_comments)} comments")
    print(f"Bill ID: {formatted_comments[0]['bill_id'] if formatted_comments else 'N/A'}")
    print(f"Date range: {formatted_comments[0]['timestamp'][:10]} to {formatted_comments[-1]['timestamp'][:10]}")
    
    return formatted_comments

if __name__ == "__main__":
    # Copy the file from Downloads to current directory
    import shutil
    source_file = r"c:\Users\sjame\Downloads\processed_bill_data(8).json"
    local_file = "processed_bill_data_raw.json"
    
    shutil.copy2(source_file, local_file)
    print(f"Copied {source_file} to {local_file}")
    
    # Format the data
    formatted_data = format_processed_data(local_file, "PS25035-B008_comments_formatted.json")
    
    print(f"\nSample formatted comment:")
    print(json.dumps(formatted_data[0], indent=2, ensure_ascii=False))