import dash
from dash import dcc, html
from dash.dependencies import Input, Output, State
import plotly.graph_objects as go
import json
import duckdb
import base64
import io



# Initialize DuckDB connection
duckdb_conn = duckdb.connect(database=':memory:')
duckdb_conn.execute("INSTALL json; LOAD json;")

# Track uploaded file status
uploaded_filename = None
upload_error = None

# Initialize the Dash app 
app = dash.Dash(__name__)

# --- Data Fetching Functions ---
def fetch_bills():
    """Fetches all bills from DuckDB."""
    bills = duckdb_conn.execute("SELECT bill_id, title FROM bills").fetchall()
    return [{'label': title, 'value': bill_id} for bill_id, title in bills]

def fetch_analysis_data(bill_id):
    """Fetches comments and analysis results for a bill from DuckDB."""
    # Get comments for the selected bill
    rows = duckdb_conn.execute("SELECT full_text, stance FROM comments WHERE bill_id = ?", [bill_id]).fetchall()
    comments = []
    for full_text, stance in rows:
        # Create a simple analysis structure based on the stance
        stance_scores = {stance: 1.0} if stance else {'unknown': 1.0}
        comments.append({
            'text': full_text,
            'analysis': stance_scores
        })
    return comments

# --- Dash Layout ---
app.layout = html.Div([
    html.Div(
        children=[
            html.H1("Legislative Stance Engine", className="header-title", style={'textAlign': 'center', 'color': 'white'}),
            html.P("Harnessing AI to decode public sentiment on legislative proposals with unprecedented clarity.", className="header-subtitle", style={'textAlign': 'center', 'color': 'lightgrey'}),
        ],
        className="header",
        style={'background-color': '#1E2833', 'padding': '20px'}
    ),
    html.Div([
        html.H2("Upload Your JSON File for Analysis:"),
        dcc.Upload(
            id='upload-data',
            children=html.Button('Upload File'),
            multiple=False
        ),
        html.Div(id='upload-status', style={'color': 'red', 'margin-top': '10px'}),
    ], style={'padding': '20px'}),
    html.Div([
        html.H2("Select a Bill:", style={'margin-top': '20px'}),
        dcc.Dropdown(
            id='bill-dropdown',
            options=[],
            value=None
        ),
    ]),
    html.Hr(),
    html.Div(id='bill-details', children=[
        html.H3(id='bill-title', style={'font-size': '24px', 'color': '#333'}),
        html.Div(id='bill-summary'),
    ], style={'padding': '20px'}),
    html.Hr(),
    html.Div([
        html.H2("Stance Confidence Radar", style={'textAlign': 'center'}),
        dcc.Graph(id='stance-radar-chart', style={'margin-top': '20px'}),
    ], style={'padding': '20px'}),
    html.Hr(),
    html.Div([
        html.H2("Real-time Analysis", style={'textAlign': 'center'}),
        dcc.Textarea(
            id='input-comment',
            placeholder='Enter a comment to analyze...',
            style={'width': '100%', 'height': 150}
        ),
        html.Button('Analyze', id='analyze-button', n_clicks=0, style={'margin-top': '10px', 'background-color': '#4CAF50', 'color': 'white', 'border': 'none', 'padding': '10px 20px', 'border-radius': '5px'}),
        html.Div(id='output-analysis', style={'margin-top': '20px', 'font-family': 'monospace', 'background-color': '#f9f9f9', 'padding': '15px', 'border-radius': '5px'}),
    ]),
])


# --- Upload Callback ---
@app.callback(
    [Output('upload-status', 'children'), Output('bill-dropdown', 'options'), Output('bill-dropdown', 'value')],
    [Input('upload-data', 'contents')],
    [State('upload-data', 'filename')]
)
def handle_file_upload(contents, filename):
    global uploaded_filename, upload_error
    if contents is not None:
        try:
            content_type, content_string = contents.split(',')
            decoded = base64.b64decode(content_string)
            # Save uploaded file to a temp file
            temp_path = f"temp_{filename}"
            with open(temp_path, 'w', encoding='utf-8') as f:
                f.write(decoded.decode('utf-8'))
            # Load JSON to check structure
            with open(temp_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            # If file contains legislative comments (with comment_id field)
            if isinstance(data, list) and 'comment_id' in data[0]:
                duckdb_conn.execute("DROP TABLE IF EXISTS comments;")
                duckdb_conn.execute(f"CREATE TABLE comments AS SELECT * FROM read_json_auto('{temp_path}')")
                uploaded_filename = filename
                upload_error = None
                # Extract unique bill IDs from the comments
                bill_ids = list(set([c['bill_id'] for c in data if 'bill_id' in c]))
                options = [{'label': f"Bill {bid}", 'value': bid} for bid in bill_ids]
                value = options[0]['value'] if options else None
                return f"Uploaded legislative comments file: {filename} ({len(data)} comments)", options, value
            # If file contains bills (with title field)
            elif isinstance(data, list) and 'title' in data[0]:
                duckdb_conn.execute("DROP TABLE IF EXISTS bills;")
                duckdb_conn.execute(f"CREATE TABLE bills AS SELECT * FROM read_json_auto('{temp_path}')")
                uploaded_filename = filename
                upload_error = None
                options = [{'label': bill['title'], 'value': bill['bill_id']} for bill in data]
                value = options[0]['value'] if options else None
                return f"Uploaded bills file: {filename}", options, value
            else:
                upload_error = "File format not recognized. Please upload a valid bills or comments JSON file."
                return upload_error, [], None
        except Exception as e:
            upload_error = f"Error processing file: {e}"
            return upload_error, [], None
    return "", [], None
@app.callback(
    Output('stance-radar-chart', 'figure'),
    [Input('bill-dropdown', 'value')]
)
def update_radar_chart(selected_bill):
    if not selected_bill:
        return go.Figure()
    try:
        comments_data = fetch_analysis_data(selected_bill)
        # Process the fuzzy scores for visualization
        all_scores = {}
        for comment in comments_data:
            for stance, score in comment['analysis'].items():
                all_scores[stance] = all_scores.get(stance, 0) + score
        # Normalize scores to create a proportional radar chart
        total_score = sum(all_scores.values())
        normalized_scores = {k: v / total_score for k, v in all_scores.items()} if total_score > 0 else {}
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=list(normalized_scores.values()),
            theta=list(normalized_scores.keys()),
            fill='toself',
            name='Overall Stance'
        ))
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, max(normalized_scores.values()) if normalized_scores else 1],
                )),
            showlegend=False,
            title_text=f'Overall Stance Confidence for Bill: {selected_bill}',
        )
        return fig
    except Exception as e:
        return go.Figure()

@app.callback(
    Output('output-analysis', 'children'),
    [Input('analyze-button', 'n_clicks')],
    [State('input-comment', 'value')]
)
def run_real_time_analysis(n_clicks, comment_text):
    if n_clicks > 0 and comment_text:
        # Placeholder for real-time analysis
        return html.Div([
            html.P("Analysis not implemented. Replace with your ML model inference.", style={'color': 'orange'})
        ])
    return ""

if __name__ == '__main__':
    app.run(debug=True)