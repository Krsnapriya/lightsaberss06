import json
import duckdb


# Initialize DuckDB connection
duckdb_conn = duckdb.connect(database=':memory:')


def ingest_data_to_duckdb(bills_file, comments_file):
    """Loads JSON data into DuckDB tables for analysis."""
    try:
        # Create tables from JSON files
        duckdb_conn.execute(f"CREATE TABLE IF NOT EXISTS bills AS SELECT * FROM read_json_auto('{bills_file}');")
        duckdb_conn.execute(f"CREATE TABLE IF NOT EXISTS comments AS SELECT * FROM read_json_auto('{comments_file}');")
        print(f"Ingested bills from {bills_file} and comments from {comments_file} into DuckDB.")
    except Exception as e:
        print(f"Error during DuckDB ingestion: {e}")

if __name__ == '__main__':
    ingest_data_to_duckdb('1st_bill.json', 'dataset/1stbill_comments.json')