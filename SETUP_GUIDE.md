# 🎓 Setup Guide — Complete Beginner Walkthrough

This guide explains everything from scratch. No prior experience with Git, GitHub, or CI/CD is required.

---

## 📖 Table of Contents

1. [What is Git & GitHub?](#1-what-is-git--github)
2. [What is CI/CD?](#2-what-is-cicd)
3. [What Does This Project Do?](#3-what-does-this-project-do)
4. [Install Required Tools](#4-install-required-tools)
5. [Create a GitHub Repository](#5-create-a-github-repository)
6. [Set Up Google Cloud (Vertex AI)](#6-set-up-google-cloud-vertex-ai)
7. [Configure GitHub Secrets](#7-configure-github-secrets)
8. [Push Your Code to GitHub](#8-push-your-code-to-github)
9. [Test the Pipeline (End-to-End)](#9-test-the-pipeline-end-to-end)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. What is Git & GitHub?

### Git
**Git** is a version control system — it tracks changes to your code over time. Think of it as an "undo history" for your entire project, but much more powerful.

Key concepts:
- **Repository (repo)**: A folder containing your project + its entire history
- **Commit**: A snapshot of your code at a point in time (like "Save As" with a description)
- **Branch**: A parallel version of your code (so you can experiment without breaking things)
- **Push**: Upload your commits to GitHub
- **Pull**: Download commits from GitHub

### GitHub
**GitHub** is a website that hosts Git repositories online. It adds collaboration features:
- **Pull Request (PR)**: A proposal to merge changes from one branch into another. Team members review the code before it's merged.
- **GitHub Actions**: Automated scripts that run when events happen (e.g., running tests when a PR is opened)
- **Issues**: Bug reports and feature requests

### How They Work Together
```
Your Computer          GitHub.com
┌──────────┐           ┌──────────────┐
│ Edit code│──push────▶│ Repository   │
│ Commit   │           │ Pull Request │
│ Branch   │◀──pull────│ CI Pipeline  │
└──────────┘           │ Code Review  │
                       └──────────────┘
```

---

## 2. What is CI/CD?

**CI** = **Continuous Integration**
Every time someone pushes code, automated checks run:
- ✅ Does the code follow style rules? (linting)
- ✅ Do all tests pass? (testing)
- ✅ Does the code compile/build?

**CD** = **Continuous Delivery/Deployment**
If all checks pass, the code is automatically deployed (we're focusing on CI here).

### Why It Matters
Without CI:
- Someone pushes broken code → nobody notices → bugs pile up
- Code style inconsistency → hard to read

With CI:
- Broken code is caught immediately → the PR shows ❌
- Everyone follows the same standards → clean codebase

---

## 3. What Does This Project Do?

This project adds an **AI brain** to your CI pipeline:

```
Normal CI:     Tests fail → Developer reads logs → Developer fixes

This project:  Tests fail → AI reads logs → AI explains the problem
                          → AI suggests a fix → AI applies the fix
                          → Developer just reviews & merges
```

The AI uses **Google Gemini** (a large language model by Google) to:
1. Read the CI failure logs
2. Understand what went wrong
3. Suggest a code fix
4. If it's confident (≥80%), automatically commit the fix

---

## 4. Install Required Tools

### 4.1 Install Git

**Windows:**
1. Download from https://git-scm.com/download/windows
2. Run the installer (use default settings)
3. Open **Git Bash** or **PowerShell**
4. Verify: `git --version`

**Mac:**
```bash
brew install git
# or download from https://git-scm.com/download/mac
```

### 4.2 Install Python 3.11+

**Windows:**
1. Download from https://www.python.org/downloads/
2. ⚠️ **Check "Add Python to PATH"** during installation!
3. Verify: `python --version`

### 4.3 Install the GitHub CLI (optional but helpful)

```bash
# Windows (via winget)
winget install GitHub.cli

# Mac
brew install gh
```

### 4.4 Configure Git (First Time Only)

```bash
# Tell Git who you are (use your GitHub email)
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

---

## 5. Create a GitHub Repository

### Option A: Using the GitHub Website (Easiest)

1. Go to https://github.com/new
2. Fill in:
   - **Repository name**: `ai-ci-analyzer` (or any name)
   - **Description**: "AI-powered CI failure analysis and auto-fix"
   - **Visibility**: Public (or Private — both work)
   - ⚠️ **Do NOT** check "Add a README" (we already have one)
3. Click **"Create repository"**
4. You'll see a page with instructions — keep this open, we'll use it in Step 8.

### Option B: Using the Command Line

```bash
# Login to GitHub CLI
gh auth login

# Create the repo
gh repo create ai-ci-analyzer --public --description "AI-powered CI failure analysis"
```

---

## 6. Set Up Google Cloud (Vertex AI)

This section sets up the AI service that will analyze your CI failures.

### 6.1 Create a Google Cloud Account
1. Go to https://console.cloud.google.com/
2. Sign in with your Google account
3. If prompted, agree to terms of service

### 6.2 Create a New Project
1. Click the project dropdown (top left, next to "Google Cloud")
2. Click **"New Project"**
3. Enter a project name (e.g., `ai-ci-analyzer`)
4. Click **"Create"**
5. Note your **Project ID** (shown below the name) — you'll need this later!

### 6.3 Enable Billing
1. Go to **Billing** in the left sidebar (or search "Billing")
2. Link a billing account (required for Vertex AI)
   - Google Cloud offers $300 in free credits for new accounts!

### 6.4 Enable the Vertex AI API
1. Go to https://console.cloud.google.com/apis/library
2. Search for **"Vertex AI API"**
3. Click on it → Click **"Enable"**

### 6.5 Create a Service Account
A service account is like a "robot user" that GitHub Actions uses to authenticate.

1. Go to **IAM & Admin → Service Accounts** (or search "Service Accounts")
2. Click **"+ Create Service Account"**
3. Fill in:
   - **Name**: `ai-ci-analyzer`
   - **Description**: "Service account for CI failure analysis"
4. Click **"Create and Continue"**
5. **Grant access**: Select role **"Vertex AI User"**
6. Click **"Continue"** → **"Done"**

### 6.6 Create a Service Account Key
1. Click on the service account you just created
2. Go to the **"Keys"** tab
3. Click **"Add Key" → "Create new key"**
4. Select **JSON** → Click **"Create"**
5. A JSON file will be downloaded — **keep this safe!**

⚠️ **Security Warning**: This file contains credentials. Never commit it to Git!

---

## 7. Configure GitHub Secrets

GitHub Secrets are encrypted environment variables that your workflows can use.

### 7.1 Add `GCP_SA_KEY`
1. Go to your GitHub repository
2. Click **Settings** (tab at the top)
3. In the left sidebar: **Secrets and variables → Actions**
4. Click **"New repository secret"**
5. Fill in:
   - **Name**: `GCP_SA_KEY`
   - **Secret**: Open the JSON key file from Step 6.6, copy its **entire contents**, and paste here
6. Click **"Add secret"**

### 7.2 Add `GCP_PROJECT_ID`
1. Click **"New repository secret"** again
2. Fill in:
   - **Name**: `GCP_PROJECT_ID`
   - **Secret**: Your Google Cloud Project ID (from Step 6.2)
3. Click **"Add secret"**

### 7.3 Enable Workflow Permissions
1. In your repo, go to **Settings → Actions → General**
2. Scroll to **"Workflow permissions"**
3. Select **"Read and write permissions"**
4. ✅ Check **"Allow GitHub Actions to create and approve pull requests"**
5. Click **"Save"**

---

## 8. Push Your Code to GitHub

Open a terminal in your project folder and run:

```bash
# Initialize a Git repository (first time only)
git init

# Add all files
git add .

# Create your first commit
git commit -m "Initial commit: AI-powered CI failure analyzer"

# Set the default branch to 'main'
git branch -M main

# Connect to your GitHub repository
# Replace YOUR_USERNAME and YOUR_REPO with your actual values
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git

# Push your code to GitHub
git push -u origin main
```

After pushing, go to your GitHub repository and click the **"Actions"** tab. You should see the workflows registered (they won't run yet because we haven't created a PR).

---

## 9. Test the Pipeline (End-to-End)

Let's create a PR with an intentional bug to see the full pipeline in action!

### Step 1: Create a New Branch
```bash
git checkout -b test/introduce-bug
```

### Step 2: Introduce a Bug
Open `src/calculator.py` and change the `add` method:

```python
# BEFORE (correct):
def add(self, a: float, b: float) -> float:
    return a + b

# AFTER (buggy — change + to *):
def add(self, a: float, b: float) -> float:
    return a * b  # Bug! This multiplies instead of adding
```

### Step 3: Commit and Push
```bash
git add .
git commit -m "test: introduce intentional bug in add method"
git push origin test/introduce-bug
```

### Step 4: Create a Pull Request
1. Go to your GitHub repository
2. You'll see a banner: "test/introduce-bug had recent pushes" → Click **"Compare & pull request"**
3. Add a title: "Test: Intentional bug to test AI analyzer"
4. Click **"Create pull request"**

### Step 5: Watch the Magic! ✨

1. **CI Pipeline runs** → Go to the Actions tab to watch
2. **CI fails** ❌ → The tests detect the bug
3. **AI Failure Analyzer triggers** → A second workflow starts automatically
4. **AI posts a PR comment** → Check your PR for the analysis
5. **If confidence ≥ 80%** → The AI commits a fix to your branch
6. **CI re-runs** → Tests should pass now! ✅

### What to Expect in the PR Comment
```
## 🤖 AI CI Failure Analysis

### 📋 Failure Summary
Test test_add_positive_numbers failed: expected 5 but got 6

### 🔍 Root Cause
The add() method uses multiplication (*) instead of addition (+)

### 🔧 Recommended Fix
File: src/calculator.py
- return a * b
+ return a + b

### 📊 Confidence: 95% █████████░

### ✅ Auto-Fix Applied
A commit with the AI-suggested fix has been pushed to this branch.
```

---

## 10. Troubleshooting

### "Permission denied" when pushing
```bash
# If using HTTPS, you might need a Personal Access Token
# Go to: GitHub → Settings → Developer settings → Personal access tokens
# Generate a new token with 'repo' scope
# Use it as your password when pushing
```

### Workflows don't appear in the Actions tab
- Make sure the workflow files are in `.github/workflows/` (exact path!)
- Check that the YAML files have no syntax errors
- Try pushing to `main` again

### AI Analyzer doesn't trigger after CI failure
- The workflow name must match exactly: `"CI Pipeline"` in `ai-failure-analyzer.yml`
- The analyzer only triggers on PRs, not direct pushes to `main`
- Check the Actions tab for error details

### Google Cloud authentication errors
- Verify the JSON key was copied completely (including `{` and `}`)
- Check that the service account has the "Vertex AI User" role
- Make sure the Vertex AI API is enabled

### "No module named 'vertexai'" error
- This runs in CI, not locally. The CI installs from `requirements-ci.txt`
- To test locally: `pip install google-cloud-aiplatform`

---

## 🎉 Congratulations!

You've set up an AI-powered CI pipeline! Here's what you've learned:
- ✅ Git basics (repos, commits, branches, pushes)
- ✅ GitHub features (PRs, Actions, Secrets)
- ✅ CI/CD concepts (automated testing, linting)
- ✅ Google Cloud / Vertex AI setup
- ✅ AI-powered failure analysis

## Next Steps
- Add more tests to your project
- Customize the AI prompt in `scripts/ai_analyzer.py`
- Adjust the confidence threshold
- Add more CI checks (security scanning, type checking, etc.)
