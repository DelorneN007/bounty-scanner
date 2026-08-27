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
                    
                    # Strict filter: Keep only items between $20 and $600
                    if not (20 <= bounty_value <= 600):
                        continue
                    
                    # Exclude massive architectural traps
                    heavy_keywords = ["rewrite", "architecture", "protocol", "overhaul", "wearos", "rcs", "migration"]
                    if any(kw in title.lower() for kw in heavy_keywords):
                        continue
                        
                    valid_bounties.append({
                        "repo": repo,
                        "title": title,
                        "url": issue["html_url"],
                        "updated": issue["updated_at"][:10],
                        "estimated_value": f"${bounty_value}" if amounts else "Labeled Bounty"
                    })
        except Exception as e:
            st.error(f"Error checking {repo}: {e}")

    st.success(f"Scan Finished! Found {len(valid_bounties)} winnable tasks in your $20-$600 range.")
    
    if not valid_bounties:
        st.warning("No tasks matched your precise budget range right now. Try expanding or adding more repos!")
    
    for b in valid_bounties:
        with st.expander(f"[{b['repo']}] ({b['estimated_value']}) {b['title'][:55]}..."):
            st.write(f"**Repository:** {b['repo']}")
            st.write(f"**Estimated Payout:** {b['estimated_value']}")
            st.write(f"**Last Updated:** {b['updated']}")
            st.markdown(f"[Open Issue & Claim]({b['url']})")
