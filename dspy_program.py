import dspy

class AnalysisSignature(dspy.Signature):
    """
    Analyzes the provided text comment to provide a concise summary,
    extract relevant keywords, and determine its sentiment.
    """
    comment = dspy.InputField()
    summary = dspy.OutputField(desc="A brief summary of the comment's content.")
    keywords = dspy.OutputField(desc="A list of 3-5 key terms or phrases from the comment.")
    sentiment = dspy.OutputField(desc="Overall sentiment of the comment (positive, neutral, or negative).")

class AdvancedCommentAnalyzer(dspy.Module):
    def __init__(self, comment_text):
        super().__init__()
        self.comment_text = comment_text
        self.program = dspy.ChainOfThought(AnalysisSignature)

    def forward(self, comment):
        result = self.program(comment=comment)
        return result