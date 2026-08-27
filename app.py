import streamlit as st
import requests
from bs4 import BeautifulSoup
import re

st.set_page_config(page_title="Bounty & Product Link Extractor", page_icon="🎯", layout="centered")

st.title("🎯 Precision Bounty & Product Extractor")
st.write("Extracting specific DOM elements, labels, and bounty identifiers from your target URLs.")

links_input = st.text_area(
    "Target URLs", 
    value="https://github.com/langchain-ai/langchain/issues",
    height=150,
    help="Enter each URL on a new line."
)

if st.button("Run Precision Scan", type="primary"):
    urls = [url.strip() for url in links_input.split("\n") if url.strip()]
    
    if not urls:
        st.warning("Please enter at least one valid URL.")
    else:
        st.info(f"Scanning {len(urls)} target(s) using DOM and pattern matching...")
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        
        results = []
        for url in urls:
            try:
                response = requests.get(url, headers=headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    title = soup.title.string.strip() if soup.title else "No Title Found"
                    
                    # Target specific GitHub label elements or badge classes
                    # GitHub typically stores issue labels in specific span/a elements with class 'IssueLabel' or data-name
                    labels = [tag.get_text().strip() for tag in soup.find_all(class_=re.compile("IssueLabel|label|badge", re.I))]
                    
                    # Expanded text content search across the whole page body and specific tags
                    body_text = soup.get_text()
                    
                    # Search patterns for typical bounty formats (e.g., $500, USD 100, bounty: $50)
                    bounty_patterns = r'(?:\$[\d,]+|USD\s*[\d,]+|bounty[:\s]*\$?[\d,]+)'
                    bounty_matches = re.findall(bounty_patterns, body_text, re.IGNORECASE)
                    
                    detected_bounty = bounty_matches[0] if bounty_matches else "No Explicit Bounty Found"
                    
                    results.append({
                        "url": url,
                        "title": title,
                        "labels": list(set(labels)) if labels else ["No distinct labels found"],
                        "bounty": detected_bounty,
                        "status": "Success"
                    })
                else:
                    results.append({
                        "url": url,
                        "title": "N/A",
                        "labels": [],
                        "bounty": "N/A",
                        "status": f"HTTP Error {response.status_code}"
                    })
            except Exception as e:
                results.append({
                    "url": url,
                    "title": "N/A",
                    "labels": [],
                    "bounty": "N/A",
                    "status": f"Error: {str(e)}"
                })
        
        st.success("Precision Scan Complete!")
        for idx, item in enumerate(results, 1):
            with st.expander(f"Target {idx}: {item['title'][:45]}..."):
                st.write(f"**URL:** {item['url']}")
                st.write(f"**Status:** {item['status']}")
                st.write(f"**Identified Bounty Value:** {item['bounty']}")
                st.write(f"**Scraped Page Labels:** {', '.join(item['labels'][:10])}")
