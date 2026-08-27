import streamlit as st
import requests
from bs4 import BeautifulSoup
import re

# Page Configuration
st.set_page_config(page_title="Bounty & Product Link Extractor", page_icon="🔍", layout="centered")

st.title("🔍 Link & Bounty Product Extractor")
st.write("Paste your target product or issue links below (one per line) to parse and extract their details and estimated bounties instantly.")

# Text area for user input
links_input = st.text_area(
    "Target URLs", 
    value="https://github.com/langchain-ai/langchain/issues",
    height=150,
    help="Enter each URL on a new line."
)

# Execution Button
if st.button("Extract Product Details", type="primary"):
    urls = [url.strip() for url in links_input.split("\n") if url.strip()]
    
    if not urls:
        st.warning("Please enter at least one valid URL.")
    else:
        st.info(f"Processing {len(urls)} link(s)...")
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        
        results = []
        for url in urls:
            try:
                response = requests.get(url, headers=headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # Extract page title
                    title = soup.title.string.strip() if soup.title else "No Title Found"
                    
                    # Optional: Look for common metadata (like open graph description)
                    meta_desc = soup.find("meta", property="og:description")
                    description = meta_desc["content"] if meta_desc else "No description available"
                    
                    # Detect potential bounty amounts using regular expressions
                    text_content = soup.get_text()
                    bounty_matches = re.findall(r'\$\d+(?:,\d+)?', text_content)
                    bounty_amount = bounty_matches[0] if bounty_matches else "No Bounty Tagged"
                    
                    results.append({
                        "url": url,
                        "title": title,
                        "description": description,
                        "bounty": bounty_amount,
                        "status": "Success"
                    })
                else:
                    results.append({
                        "url": url,
                        "title": "N/A",
                        "description": f"HTTP Error {response.status_code}",
                        "bounty": "N/A",
                        "status": "Failed"
                    })
            except Exception as e:
                results.append({
                    "url": url,
                    "title": "N/A",
                    "description": str(e),
                    "bounty": "N/A",
                    "status": "Error"
                })
        
        # Display Results
        st.success("Extraction Complete!")
        for idx, item in enumerate(results, 1):
            with st.expander(f"Result {idx}: {item['title'][:50]}..."):
                st.write(f"**URL:** {item['url']}")
                st.write(f"**Status:** {item['status']}")
                st.write(f"**Page Title:** {item['title']}")
                st.write(f"**Estimated Bounty Detected:** {item['bounty']}")
                st.write(f"**Description:** {item['description']}")
