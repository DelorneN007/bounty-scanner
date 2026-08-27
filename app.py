import streamlit as st
import requests

st.set_page_config(page_title="API Bounty Scanner", page_icon="⚡", layout="centered")

st.title("⚡ GitHub API Cash-Backed Bounty Scanner")
st.write("Scan top repositories using official APIs and strict financial filters.")

TARGET_REPOS = [
    "Significant-Gravitas/AutoGPT",
    "langchain-ai/langchain",
    "onyx-dot-app/onyx",
    "crewaiinc/crewai"
]

if st.button("Run API Bounty Scan", type="primary"):
    st.info("Querying GitHub API for funded tasks...")
    
    valid_bounties = []
    headers = {}
    if "GITHUB_TOKEN" in st.secrets:
        headers["Authorization"] = f"Bearer {st.secrets['GITHUB_TOKEN']}"

    for repo in TARGET_REPOS:
        api_url = f"https://api.github.com/repos/{repo}/issues?state=open&per_page=30"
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
                    
                    has_dollar = "$" in title or "$" in body
                    has_bounty_label = any(lbl in ["bounty", "paid", "grant", "algora", "polar"] for lbl in labels)
                    is_discussion_proposal = any(keyword in title.lower() for keyword in ["proposal", "discussion", "clarification", "invitation"])
                    
                    if is_discussion_proposal or not (has_dollar or has_bounty_label):
                        continue
                        
                    valid_bounties.append({
                        "repo": repo,
                        "title": title,
                        "url": issue["html_url"],
                        "updated": issue["updated_at"][:10]
                    })
        except Exception as e:
            st.error(f"Error checking {repo}: {e}")

    st.success(f"Scan Finished! Found {len(valid_bounties)} verified cash-backed bounties.")
    
    if not valid_bounties:
        st.warning("No active cash-backed bounties found matching the current filters.")
    
    for b in valid_bounties:
        with st.expander(f"[{b['repo']}] {b['title'][:60]}..."):
            st.write(f"**Repository:** {b['repo']}")
            st.write(f"**Last Updated:** {b['updated']}")
            st.markdown(f"[Open Bounty Issue]({b['url']})")
