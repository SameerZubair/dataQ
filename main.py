import streamlit as st
from google.cloud import bigquery
import google.generativeai as genai

# --- Configuration ---
# Use Streamlit's secrets management
try:
    GOOGLE_PROJECT_ID = st.secrets["google_cloud"]["project_id"]
    genai.configure(api_key=st.secrets["google_api_key"])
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


# --- Generative AI Model ---
model = genai.GenerativeModel('gemini-1.5-flash')

# --- BigQuery Client ---
# This will use the credentials configured in your environment.
try:
    bq_client = bigquery.Client(project=GOOGLE_PROJECT_ID)
except Exception as e:
    st.error(f"Could not connect to BigQuery. Please check your credentials. Error: {e}")
    st.stop()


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


# --- Streamlit App ---
st.title("BigQuery Data Discovery Chatbot")

# Sidebar for BigQuery table selection
st.sidebar.header("BigQuery Table")
table_id = st.sidebar.text_input(
    "Enter BigQuery Table ID (e.g., project.dataset.table):",
    "bigquery-public-data.samples.shakespeare"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("Ask a question about the BigQuery table:"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # --- Agent Logic ---
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        # 1. Get BigQuery table schema
        schema = get_bigquery_schema(table_id)
        if "Error" in schema:
            st.error(schema)
            st.stop()

        # 2. Generate SQL query
        sql_query = generate_sql_query(prompt, schema)
        if "Error" in sql_query:
            st.error(sql_query)
            st.stop()

        # 3. Run query on BigQuery
        results = run_bigquery_query(sql_query)

        # 4. Display results
        full_response += f"**Generated SQL Query:**\n```sql\n{sql_query}\n```\n\n"
        if isinstance(results, str) and "Error" in results:
            full_response += f"**Error:**\n{results}"
        else:
            full_response += "**Query Results:**\n"
            message_placeholder.markdown(full_response)
            st.dataframe(results)


        message_placeholder.markdown(full_response)
    st.session_state.messages.append({"role": "assistant", "content": full_response})
