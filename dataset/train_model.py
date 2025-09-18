# A conceptual example of training and saving the model locally
import json
import joblib
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))
# Create the full path to the JSON file
json_path = os.path.join(script_dir, '1stbill_comments.json')

# Load your data
with open(json_path, 'r', encoding='utf-8') as f:
    comments = json.load(f)

texts = [comment['full_text'] for comment in comments]
labels = [comment['stance'] for comment in comments]

# Create a pipeline with a vectorizer and a classifier
pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(max_features=5000)),
    ('clf', LogisticRegression(random_state=42))
])

# Train the model
pipeline.fit(texts, labels)

# Save the entire pipeline in the same directory as the script
model_path = os.path.join(script_dir, 'model_pipeline.joblib')
joblib.dump(pipeline, model_path)