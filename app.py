import streamlit as st
import requests
import re

st.set_page_config(page_title="Sweet-Spot Bounty Hunter", page_icon="🎯", layout="centered")

st.title("🎯 Sweet-Spot Bounty Hunter ($20 - $600)")
st.write("Scanning top open-source repositories for fast, winnable tasks within your budget range.")

TARGET_REPOS = [
    "tscircuit/tscircuit",
    "tscircuit/dsn-converter",
    "langchain-ai/langchain",
    "onyx-dot-app/onyx",
    "crewaiinc/crewai"
]

if st.button("Run Sweet-Spot Scan", type="primary"):
    st.info("Querying repositories and filtering by price and complexity...")
    
    valid_bounties = []
    headers = {}
    if "GITHUB_TOKEN" in st.secrets:
        headers["Authorization"] = f"Bearer {st.secrets['GITHUB_TOKEN']}"

    for repo in TARGET_REPOS:
        api_url = f"https://api.github.com/repos/{repo}/issues?state=open&per_page=50"
        try:
            response = requests.get(api_url, headers=headers, timeout=10)
            if response.status_code == 200:
                issues = response.json()
                for issue in issues:
                    if "pull_request" in issue:
                        continue
                    
                    title = issue.get("title", "")
                    body = issue.get("body") or ""
                    labels = [l["name"].lower() for l in issue.get("labels", [])]
                    
                    text_to_search = f"{title} {body}"
                    
                    # Extract dollar values using regex (e.g., $50, $500)
                    amounts = re.findall(r'\$\s*(\d{1,4})', text_to_search)
                    
                    # Determine if it has a bounty label or explicit price
                    has_bounty_label = any(lbl in ["bounty", "paid", "algora", "polar"] for lbl in labels)
                    
                    if not amounts and not has_bounty_label:
                        continue
                        
                    # Calculate estimated max amount found in text
                    bounty_value = max([int(amt) for amt in amounts]) if amounts else 50 # Default estimation if labeled but no price parsed
                    
                    # Strict filter: Keep only items between $20 and $
