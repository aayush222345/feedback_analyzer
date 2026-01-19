import streamlit as st
import requests
import os

# 1. PAGE CONFIGURATION
st.set_page_config(page_title="InsightStream AI", page_icon="🚀", layout="wide")

# 2. DYNAMIC BACKEND URL
# If deployed on Railway, it uses the environment variable 'BACKEND_URL'
# Otherwise, it defaults to your local laptop address
DEFAULT_LOCAL_URL = "http://127.0.0.1:8000/analyze"
BACKEND_URL = os.getenv("RAILWAY_BACKEND_URL", DEFAULT_LOCAL_URL)

# 3. USER INTERFACE
st.title("🚀 InsightStream AI")
st.subheader("Agentic Market Intelligence Platform")
st.write("Enter a product name or a URL to generate a strategic report.")

# Input Field
url_input = st.text_input("Target (URL or Product Name):", placeholder="e.g., https://en.wikipedia.org/wiki/PlayStation_5")

# 4. EXECUTION LOGIC
if st.button("Run Agentic Analysis"):
    if url_input:
        with st.spinner("🤖 Agents are researching and writing your report..."):
            try:
                # We send the request to the dynamic URL
                response = requests.post(
                    BACKEND_URL,
                    json={"url": url_input},
                    timeout=120
                )

                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "success":
                        st.markdown("---")
                        st.markdown("### 📋 Strategic Intelligence Report")
                        st.markdown(data.get("result"))
                        st.balloons()
                    else:
                        st.error(f"Analysis Error: {data.get('result')}")
                else:
                    st.error(f"Server Error: Received status code {response.status_code}")
            
            except requests.exceptions.ConnectionError:
                st.error("Connection Error: Could not reach the backend. If running locally, make sure main.py is started.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")
    else:
        st.warning("Please provide an input before running the analysis.")

# 5. FOOTER
st.sidebar.markdown("---")
st.sidebar.info("This system uses a Multi-Agent Crew to scrape and analyze market data via OpenRouter.")