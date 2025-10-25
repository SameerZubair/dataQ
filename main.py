import streamlit as st
from agent import get_bigquery_schema, generate_sql_query, run_bigquery_query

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
        if "sql" in message and message["sql"]:
            st.code(message["sql"], language="sql")
        if "data" in message and not message["data"].empty:
            st.dataframe(message["data"])
        else:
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
        st.code(sql_query, language="sql")
        if isinstance(results, str) and "Error" in results:
            st.error(results)
            st.session_state.messages.append({"role": "assistant", "content": results, "sql": sql_query, "data": None})
        else:
            st.dataframe(results)
            st.session_state.messages.append({"role": "assistant", "content": None, "sql": sql_query, "data": results})
