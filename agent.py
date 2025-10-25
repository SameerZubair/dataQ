import streamlit as st
from google.cloud import bigquery
import google.generativeai as genai

# --- Configuration ---
# Initialize clients and models from secrets.
# This code will only run once and the results will be cached.
@st.cache_resource
def get_clients():
    """Initializes and returns the BigQuery client and Generative Model."""
    try:
        project_id = st.secrets["google_cloud"]["project_id"]
        api_key = st.secrets["google_api_key"]

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        bq_client = bigquery.Client(project=project_id)
        return bq_client, model
    except (KeyError, FileNotFoundError):
        st.error("Secrets not found. Please add them to your .streamlit/secrets.toml file.")
        st.info("""
        Example `secrets.toml`:
        ```toml
        google_api_key = "your-google-api-key"

        [google_cloud]
        project_id = "your-google-cloud-project-id"
        ```
        """)
        st.stop()
    except Exception as e:
        st.error(f"Could not connect to Google Cloud. Please check your credentials. Error: {e}")
        st.stop()


# Get the initialized clients.
bq_client, model = get_clients()

def get_bigquery_schema(table_id):
    """Gets the schema of a BigQuery table."""
    try:
        table = bq_client.get_table(table_id)
        schema = "Table Schema:\n"
        for column in table.schema:
            schema += f"- {column.name}: {column.field_type}\n"
        return schema
    except Exception as e:
        return f"Error getting schema for table {table_id}: {e}"


def generate_sql_query(question, schema):
    """Generates a SQL query from a natural language question using a generative model."""
    prompt = f"""
    You are a BigQuery expert. Given the following table schema, write a SQL query to answer the user's question.

    Schema:
    {schema}

    Question: {question}

    SQL Query:
    """
    try:
        response = model.generate_content(prompt)
        # Extract the SQL query from the response. This might need adjustment
        # based on the model's output format.
        sql_query = response.text.strip().replace("`", "").replace("sql", "")
        return sql_query
    except Exception as e:
        return f"Error generating SQL query: {e}"


def run_bigquery_query(sql_query):
    """Runs a SQL query on BigQuery and returns the results."""
    try:
        query_job = bq_client.query(sql_query)
        results = query_job.to_dataframe()
        return results
    except Exception as e:
        return f"Error running query on BigQuery: {e}"
