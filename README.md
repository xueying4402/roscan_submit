# RoScan: Fix-Aware Detection of Cross-Version Residual Bugs Across Robot Operating Systems

## Overview

RoScan is a framework for detecting **cross-version residual bugs (CRBs)** in the Robot Operating System (ROS). A CRB occurs when a **bug-fix introduced in one ROS distribution does not propagate to other co-existing distributions**, leaving the underlying defect unfixed across versions.

This work focuses on CRBs affecting **system-level communication** in ROS 2—the runtime behavior that governs how nodes discover one another, establish connections, and exchange data through topics, services, and actions.

## Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API credentials (for gpt-5.4 model)
- Git
- See `requirements.txt` for Python dependencies

### Installation

```bash
pip install -r requirements.txt
```

### Environment Setup

```bash
export OPENAI_API_KEY="your-api-key"
```

## Usage

### 1. RAG-Based Communication Commit Identification

This step identifies whether a commit is an in-scope system-level communication bug-fix.

**Configure:**
```yaml
# roscan/analysis/rag_commit_classification/config.yaml
DATA_PATH: "dataset/commit_label/bug_with_non_foxy.csv"
handler_args:
  path: "dataset/commit_label/effcient.csv"
```

**Run:**
```bash
python roscan/analysis/rag_commit_classification/main.py
```

### 2. Cross-Version Bug Detection

Analyze whether a bug persists across ROS distributions.

#### COMMIT Mode - Analyze Single Commit

```bash
python roscan/analysis/repo_analysis/main.py \
  --mode COMMIT \
  --important_git_commit <commit_hash> \
  --vcs_version <base_distribution> \
  --head_vcs_version <head_distribution>
```

Example:
```bash
python roscan/analysis/repo_analysis/main.py \
  --mode COMMIT \
  --important_git_commit abc123def456 \
  --vcs_version humble \
  --head_vcs_version rolling
```

#### REPO_COMMITS Mode - Batch Processing

```bash
python roscan/analysis/repo_analysis/main.py \
  --mode REPO_COMMITS \
  --file_path dataset/bug_label/candidate.csv
```

#### Command-Line Arguments

| Argument | Required | Mode | Description |
|----------|----------|------|-------------|
| `--mode` | Yes | Both | `COMMIT` or `REPO_COMMITS` |
| `--important_git_commit` | Yes | COMMIT | Git commit hash to analyze |
| `--vcs_version` | Yes | COMMIT | Base distribution (e.g., "humble", "iron") |
| `--head_vcs_version` | Yes | COMMIT | Head distribution (e.g., "rolling") |
| `--file_path` | No | REPO_COMMITS | Path to CSV file (default: `dataset/bug_label/candidate.csv`) |
| `--base_result_dir` | No | Both | Output directory (default: `.temp`) |
| `--release_version` | No | Both | Release version identifier |
| `--only_redebug` | No | Both | Use only ReDeBug baseline (skip RoScan) |

## System Architecture

RoScan operates in four stages:

1. **RAG-Based Communication Bug-Fix Screening**
   - Constructs a manually curated corpus of communication bug-fix commits from ROS 2 repositories
   - Retrieves semantically similar commits using embedding-based retrieval
   - Uses LLMs to classify whether a candidate is a communication bug-fix

2. **Commit History-Based File Localization**
   - Traces Git history to identify file evolution (renames, splits, merges)
   - Handles structural modifications across distribution branches
   - Ensures accurate identification of bug-related files

3. **Hash-Based Code Fragment Matching**
   - Applies dual-pointer sliding window technique with line-level hash matching
   - Isolates specific code fragments associated with bug fixes
   - Minimizes noise from unrelated code in modified files

4. **LLM-Driven Bug Persistence Assessment**
   - Integrates contextual information (bug descriptions, pre/post-patch code)
   - Conducts structured LLM reasoning to determine bug persistence
   - Outputs binary classification (bug present/absent) with reasoning

## Datasets

### Evaluation Datasets

The evaluation is based on ROS 2 repositories across four distributions:

- **Distributions**: Foxy, Humble, Iron, Rolling
- **Packages**: 524 multi-version packages
- **Candidates**: 30,823 unsynchronized commit instances

### Dataset Files

1. **`dataset/bug_label/candidate.csv`**: Candidate CRB instances for evaluation
   - Columns: commit_hash, base_distribution, head_distribution, package_name, etc.
   - Used in REPO_COMMITS mode for batch analysis

2. **`dataset/commit_label/bug_with_non_foxy.csv`**: Labeled bug-fix commits for RAG retrieval
   - Retrieval corpus for semantic similarity matching
   - Used to identify in-scope communication bug-fixes

3. **`dataset/commit_label/effcient.csv`**: Efficiency-optimized dataset
   - Filtered dataset for faster evaluation
   - Alternative to the full candidate set


---

For detailed methodology, evaluation results, and comparison with baselines, please refer to the paper submission.
