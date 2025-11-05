from mcp.server.fastmcp import FastMCP
import os, requests
from dotenv import load_dotenv
 
load_dotenv()
app = FastMCP("github-analyzer")
 
GITHUB_API = "https://api.github.com"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
 
def _headers():
    if not GITHUB_TOKEN:
        raise RuntimeError("Missing GITHUB_TOKEN in .env")
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }
 
# --- Tool 1: getRepoStats ---
@app.tool("getRepoStats", description="Fetch stars, forks, and issues for a repo.")
def get_repo_stats(owner: str, repo: str):
    """Return GitHub repo stats (stars, forks, open issues)."""
    r = requests.get(f"{GITHUB_API}/repos/{owner}/{repo}", headers=_headers(), timeout=20)
    r.raise_for_status()
    d = r.json()
    return {
        "full_name": d.get("full_name"),
        "visibility": d.get("visibility"),
        "stars": d.get("stargazers_count"),
        "forks": d.get("forks_count"),
        "open_issues": d.get("open_issues_count"),
        "default_branch": d.get("default_branch"),
        "pushed_at": d.get("pushed_at"),
    }
 
# --- Tool 2: listPullRequests ---
@app.tool("listPullRequests", description="List pull requests for a repo.")
def list_pull_requests(owner: str, repo: str, state: str = "open"):
    """Return open/closed/all PRs."""
    r = requests.get(
        f"{GITHUB_API}/repos/{owner}/{repo}/pulls",
        headers=_headers(),
        params={"state": state, "per_page": 30},
        timeout=20,
    )
    r.raise_for_status()
    return [
        {
            "number": pr.get("number"),
            "title": pr.get("title"),
            "user": (pr.get("user") or {}).get("login"),
            "url": pr.get("html_url"),
        }
        for pr in r.json()
    ]
 
# --- Tool 3: getBranches ---
@app.tool("getBranches", description="List branch names for a repo.")
def get_branches(owner: str, repo: str):
    """Return branch names for a repo."""
    r = requests.get(
        f"{GITHUB_API}/repos/{owner}/{repo}/branches",
        headers=_headers(),
        params={"per_page": 100},
        timeout=20,
    )
    r.raise_for_status()
    return [b.get("name") for b in r.json()]
 
if __name__ == "__main__":
    app.run()