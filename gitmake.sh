# 1. Initialize Git
git init
git branch -m main

# 2. Create a .gitignore (Critical: Ignore keys and virtual envs)
cat << 'EOF' > .gitignore
__pycache__/
*.pyc
.env
credentials.json
venv/
.DS_Store
EOF

# 3. Create the README.md (Repo Tech Document)
cat << 'EOF' > README.md
# Spike AI BuildX Challenge - Multi-Agent Analytics Backend

## 1. Architecture Overview
This project implements a **Tier 3 Multi-Agent System** capable of answering natural language questions about Google Analytics 4 (GA4) and SEO Audits.

### Core Components
* **Orchestrator:** Determines user intent (Analytics vs. SEO vs. Both) using a Semantic Router pattern.
* **Analytics Agent:** Converts questions into structured GA4 Data API requests (JSON Plans) and interprets results.
* **SEO Agent:** Uses a "Code Interpreter" pattern to write dynamic Pandas queries against live Screaming Frog data.
* **Fusion Layer:** Synthesizes insights from both domains for complex queries.

## 2. Setup Instructions
1.  **Clone the repository:**
    ```bash
    git clone <YOUR_REPO_LINK>
    cd <YOUR_REPO_NAME>
    ```
2.  **Add Credentials:**
    * Place your `credentials.json` (Google Service Account) in the root.
    * Create a `.env` file with: `LITELLM_API_KEY=sk-...`
3.  **Run:**
    ```bash
    bash deploy.sh
    ```
4.  **Query:**
    ```bash
    curl -X POST http://localhost:8080/query -d '{"query": "..."}'
    ```

## 3. Assumptions
* **SEO Data:** The system pulls live from the provided Google Sheet URL.
* **GA4:** The system assumes the Service Account in `credentials.json` has access to the provided Property ID.
EOF

# 4. Stage and Commit your files
git add .
git commit -m "Initial submission: Complete Multi-Agent Backend"