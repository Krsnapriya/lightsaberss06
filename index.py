import json
import joblib
import dspy
import duckdb
from dspy_program import AdvancedCommentAnalyzer

# Load the pre-trained scikit-learn model and vectorizer
try:
    model_pipeline = joblib.load('model_pipeline.joblib')
except FileNotFoundError:
    print("Error: Model file 'model_pipeline.joblib' not found. Please train and deploy it.")
    model_pipeline = None

# Configure DSPy with gemma:4b via Ollama
ollama_model = dspy.OllamaLocal(model='gemma:4b')
dspy.configure(lm=ollama_model)

# Initialize DuckDB connection for saving results
duckdb_conn = duckdb.connect(database=':memory:')
duckdb_conn.execute("INSTALL json; LOAD json;")
duckdb_conn.execute("CREATE TABLE IF NOT EXISTS analysis_results (comment_id VARCHAR, primary_stance VARCHAR, summary VARCHAR, keywords VARCHAR, sentiment VARCHAR, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP);")

def analyze_comment(comment_id, comment_text):
    """
    Analyzes a comment using a hybrid approach: classic ML for stance,
    and a DSPy program for deeper insights. Results are printed and saved to DuckDB.
    """
    if not comment_text:
        print("Missing comment text.")
        return

    # Step 1: Stance Detection with the classic ML model
    if model_pipeline:
        predicted_stance = model_pipeline.predict([comment_text])[0]
    else:
        predicted_stance = "unknown"  # Fallback if model is not loaded

    # Step 2: Deeper Analysis with the DSPy program (gemma:4b)
    try:
        advanced_analysis = AdvancedCommentAnalyzer(comment_text=comment_text).forward(comment=comment_text)
        analysis_results = {
            'summary': advanced_analysis.summary,
            'keywords': advanced_analysis.keywords,
            'sentiment': advanced_analysis.sentiment,
        }
    except Exception as e:
        print(f"Error during DSPy analysis: {e}")
        analysis_results = {
            'summary': 'Could not perform advanced analysis.',
            'keywords': [],
            'sentiment': 'undetermined'
        }

    # Save results to DuckDB
    try:
        duckdb_conn.execute(
            "INSERT INTO analysis_results (comment_id, primary_stance, summary, keywords, sentiment) VALUES (?, ?, ?, ?, ?)",
            [comment_id, predicted_stance, analysis_results['summary'], json.dumps(analysis_results['keywords']), analysis_results['sentiment']]
        )
        print(f"Results saved to DuckDB for comment_id: {comment_id}")
    except Exception as e:
        print(f"Error saving to DuckDB: {e}")

    # Print results
    print(json.dumps({
        "message": "Analysis successful",
        "comment_id": comment_id,
        "predicted_stance": predicted_stance,
        "advanced_analysis": analysis_results
    }, indent=2))

if __name__ == '__main__':
    # Example usage: analyze a comment
    comment_id = "example_id"
    comment_text = "This bill will improve education standards."
    analyze_comment(comment_id, comment_text)