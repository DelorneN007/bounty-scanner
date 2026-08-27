import streamlit as st
import requests
import re

st.set_page_config(page_title="Sweet-Spot Bounty Hunter", page_icon="🎯", layout="centered")

st.title("🎯 Sweet-Spot Bounty Hunter ($20 - $600)")
st.write("Scan any open-source repository for fast, winnable tasks within your exact budget range.")

# Allow user to customize target repos directly from the UI or use defaults
default_repos = "tscircuit/tscircuit\ntscircuit/dsn-converter\nlangchain-ai/langchain\nonyx-dot-app/onyx"
repos_input = st.text_area("Target Repositories (one per line)", value=default_repos, height=100)

col1, col2 = st.columns(2)
with col1:
    min_price = st.number_input("Min Bounty ($)", value=20, step=10)
with col2:
    max_price = st.number_input("Max Bounty ($)", value=600, step=50)

if st.button("Run Sweet-Spot Scan", type="primary"):
    target_repos = [r.strip() for r in repos_input.split("\n") if r.strip()]
    
    if not target_repos:
        st.warning("Please enter at least one repository.")
    else:
        st.info(f"Scanning {len(target_repos)} repository/repositories for bounties between ${min_price} and ${max_price}...")
        
        valid_bounties = []
        headers = {}
        if "GITHUB_TOKEN" in st.secrets:
            headers["Authorization"] = f"Bearer {st.secrets['GITHUB_TOKEN']}"

        for repo in target_repos:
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
                        
                        # Extract dollar values using regex
                        amounts = re.findall(r'\$\s*(\d{1,4})', text_to_search)
                        has_bounty_label = any(lbl in ["bounty", "paid", "algora", "polar", "opire"] for lbl in labels)
                        
                        if not amounts and not has_bounty_label:
                            continue
                            
                        bounty_value = max([int(amt) for amt in amounts]) if amounts else 50 
                        
                        # Filter by user-defined budget range
                        if not (min_price <= bounty_value <= max_price):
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
                else:
                    st.warning(f"Could not reach repository: `{repo}` (Status: {response.status_code})")
            except Exception as e:
                st.error(f"Error checking {repo}: {e}")

        st.success(f"Scan Finished! Found {len(valid_bounties)} winnable tasks.")
        
        if not valid_bounties:
            st.info("No matching tasks found in these specific repositories right now. Try adding repos known to use Opire or Algora (e.g., Godot or smaller utility libraries) or widen your price range!")
        
        for b in valid_bounties:
            with st.expander(f"[{b['repo']}] ({b['estimated_value']}) {b['title'][:55]}..."):
                st.write(f"**Repository:** {b['repo']}")
                st.write(f"**Estimated Payout:** {b['estimated_value']}")
                st.write(f"**Last Updated:** {b['updated']}")
                st.markdown(f"[Open Issue & Claim]({b['url']})")
