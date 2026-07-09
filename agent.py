import sqlite3
import pandas as pd
from google import genai

# Initialize the Gemini Client (Make sure GEMINI_API_KEY is set in environment variables)
client = genai.Client()

DB_SCHEMA = """
Table: sales
Columns:
- order_id (INTEGER, Primary Key)
- item_name (TEXT) e.g., 'Pav Bhaji', 'Samosa', 'Burger'
- category (TEXT) e.g., 'Fast Food', 'Snacks', 'Beverages'
- quantity (INTEGER)
- price_per_unit (REAL)
- order_date (TEXT, format YYYY-MM-DD)
"""

def generate_sql(user_prompt, error_message=None):
    """Generates clean SQL. If error_message is present, executes a self-healing fix request."""
    system_instruction = f"""
    You are an expert SQL assistant for a local cafe. 
    The database schema is as follows:
    {DB_SCHEMA}
    
    Return ONLY valid executable SQLite queries. Do not include markdown code block syntax (like ```sql), do not include trailing punctuation, and write everything in one plain line string.
    """
    
    prompt = f"Convert this request to SQL: {user_prompt}"
    if error_message:
        prompt += f"\n\nCRITICAL: Your previous query failed with this error: {error_message}. Fix the query syntax and return only the corrected SQL."

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config={'system_instruction': system_instruction}
    )
    return response.text.strip()

def run_agent_pipeline(user_prompt):
    """Executes the Agent loop with 1 round of automatic error-correction self-healing."""
    conn = sqlite3.connect("cafe.db")
    sql_query = generate_sql(user_prompt)
    
    try:
        # First Execution Attempt
        df = pd.read_sql_query(sql_query, conn)
        conn.close()
        return df, sql_query
    except Exception as db_error:
        # Self-Healing Step triggered on failure
        print(f"[Agent Warning] Query failed: {sql_query}. Attempting self-healing...")
        corrected_query = generate_sql(user_prompt, error_message=str(db_error))
        
        try:
            df = pd.read_sql_query(corrected_query, conn)
            conn.close()
            return df, corrected_query
        except Exception as absolute_failure:
            conn.close()
            raise RuntimeError(f"Agent failed to self-correct. Final Error: {absolute_failure}")
