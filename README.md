# 🤖 AI-Powered CI Failure Analyzer & Auto-Fixer

An intelligent CI/CD pipeline that automatically analyzes test failures using Google Gemini (Vertex AI), posts detailed root cause analysis as PR comments, and auto-fixes code when confidence is high.

## 🏗️ Architecture

```
Developer opens PR
        │
        ▼
GitHub Actions: CI Pipeline (lint + test)
        │
    ┌───┴───┐
    │       │
  Pass ✅  Fail ❌
    │       │
    ▼       ▼
 Merge   AI Failure Analyzer triggers
            │
            ▼
    Download CI failure logs
            │
            ▼
    Send logs + source code to Gemini (Vertex AI)
            │
            ▼
    AI generates analysis:
    • 🔍 Root cause
    • 📋 Failure summary
    • 🔧 Recommended fix
    • 📊 Confidence score
            │
            ▼
    Post analysis as PR comment
            │
        ┌───┴───┐
        │       │
  Confidence   Confidence
    ≥ 80%       < 80%
        │       │
        ▼       ▼
  AI commits   Developer
  fix to PR    fixes manually
  branch
        │       │
        └───┬───┘
            ▼
     CI re-runs automatically
            │
            ▼
     Review & Merge ✅
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- A GitHub account
- A Google Cloud account with Vertex AI API enabled

### 1. Clone & Set Up Locally
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Tests Locally
```bash
# Run the test suite
pytest tests/ -v

# Run the linter
flake8 src/ tests/
```

### 3. Set Up GitHub Secrets
In your GitHub repository, go to **Settings → Secrets and variables → Actions** and add:

| Secret Name      | Description                              |
|-----------------|------------------------------------------|
| `GCP_SA_KEY`    | Google Cloud Service Account key (JSON)  |
| `GCP_PROJECT_ID`| Your Google Cloud Project ID             |

### 4. Test the Pipeline
```bash
# Create a new branch
git checkout -b test/break-calculator

# Edit src/calculator.py — introduce a bug:
# Change "return a + b" to "return a - b" in the add() method

# Commit and push
git add .
git commit -m "test: introduce intentional bug"
git push origin test/break-calculator

# Open a Pull Request on GitHub
# Watch CI fail → AI Analyzer posts comment → AI fixes it!
```

## 📁 Project Structure

```
.
├── .github/
│   └── workflows/
│       ├── ci.yml                     # CI pipeline (lint + test)
│       └── ai-failure-analyzer.yml    # AI failure analysis workflow
├── scripts/
│   └── ai_analyzer.py                # Core AI analysis logic
├── src/
│   ├── __init__.py
│   └── calculator.py                 # Sample Python application
├── tests/
│   ├── __init__.py
│   └── test_calculator.py            # Unit tests
├── requirements.txt                   # Project dependencies
├── requirements-ci.txt                # CI-only dependencies
├── setup.cfg                          # Linter configuration
├── SETUP_GUIDE.md                     # Beginner setup guide
└── README.md                          # This file
```

## ⚙️ Configuration

### Confidence Threshold
The auto-fix feature only commits changes when AI confidence is **≥ 80%**. You can adjust this in:
- `scripts/ai_analyzer.py` → `CONFIDENCE_THRESHOLD` variable
- `.github/workflows/ai-failure-analyzer.yml` → Step 7 condition

### Gemini Model
The default model is `gemini-2.0-flash-001`. You can change this in:
- `scripts/ai_analyzer.py` → `GEMINI_MODEL` variable

### Log Truncation
To stay within token limits, logs are truncated to the last 300 lines. Adjust:
- `scripts/ai_analyzer.py` → `MAX_LOG_LINES` variable

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| AI Analyzer doesn't trigger | Check that the workflow name matches exactly: `"CI Pipeline"` |
| "No open PR found" in logs | The analyzer only works on PRs, not direct pushes |
| GCP authentication fails | Verify `GCP_SA_KEY` secret contains valid JSON |
| AI response parsing fails | Check Vertex AI API quotas and model availability |
| Auto-fix not applied | Confidence was below 80% — check the PR comment |

## 📚 Learn More

- **New to GitHub?** Read the [SETUP_GUIDE.md](SETUP_GUIDE.md) for a beginner-friendly walkthrough
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Vertex AI Gemini API](https://cloud.google.com/vertex-ai/docs/generative-ai/model-reference/gemini)

## 📄 License

This project is for demonstration purposes. Use and modify freely.
