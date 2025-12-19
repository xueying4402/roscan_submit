# RoScan Candidate Commit Finder

RoScan is a research prototype for detecting **cross-version residual bugs (CRBs)** in **ROS**.  
A CRB occurs when a defect is **fixed in one ROS distribution (head branch)** but an **unfixed counterpart persists in another co-existing distribution (base branch)**.

This repository focuses on CRBs that affect **system-level communication**, i.e., the runtime behavior that governs how ROS nodes **discover one another, establish connections, and exchange data** via topics, services, and actions. Such defects often cut across the ROS communication stack (e.g., `rclcpp`/`rclpy`, `rcl`, `rmw`, and DDS/RTPS backends) and can lead to system-wide coordination failures when they remain unsynchronized.

RoScan helps maintainers answer a practical maintenance question:

> **Given a bug-fix commit in a head distribution, does an unfixed counterpart still exist in a base distribution?**

---

## Prerequisites

- Python 3.10
- requirements.txt

---

## Usage

The workflow of RoScan is divided into two sequential steps:

1. **RAG-based Communication Bug-fix Commit Identification**  
   In this step, we identify whether an input commit is an **in-scope system-level communication bug fix** that warrants cross-version checking. Using a retrieval-augmented generation (RAG) pipeline built on top of LlamaIndex, the system analyzes both commit messages and code diffs to determine whether the change can affect system-level communication in ROS2 systems.
2. **Cross-Version Existence Detection**  
   Once a commit is classified as an in-scope communication bug fix, the second step evaluates whether the defect it addresses still exists in other distributions. This involves tracing historical file versions, extracting relevant code fragments, and using LLMs to semantically compare the fixed and candidate versions to detect persistent bugs across branches.

Together, these two stages enable evidence-based detection of residual **system-level communication** bugs across different versions of ROS2.

---

### RAG-based Communication Commit Identification

RoScan includes a dedicated module for identifying system-level communication bug-fix commits using Retrieval-Augmented Generation (RAG), based on the `LlamaIndex` framework.

- This step is crucial to filter out commits that are highly likely to affect system-level communication before performing cross-version checking.

#### Configure YAML

Modify `roscan/analysis/rag_commit_classification/config.yaml`

```yaml
# Path to RAG dataset
data_path: "dataset/rag_data/"  

handler_args:
  # Path to test dataset
  path: "dataset/test_data/"  
```

#### Run RAG Classifier

Execute the standalone script

```bash
python roscan/analysis/rag_commit_classification/main.py
```

---

### Cross-Version Existence Detection

Run the script using the following command-line syntax to evaluates whether the bug it addresses still exists in older distributions, specifying the appropriate mode and optional arguments.

#### Basic Syntax

```bash
python <script_name>.py --mode <MODE> [optional arguments]
```

#### Arguments

##### Required Arguments

- `-mode`, `--mode`: **(Required)** The mode in which the tool will run. Available options are:
  - `COMMIT`: Analyze a specific commit.
  - `REPO_COMMITS`: Process repository commits from the `candidate.csv`(path: `dataset/bug_label/candidate.csv`).

##### Optional Arguments

- `-commit`, `--important_git_commit`: **(Required in COMMIT mode)** The git commit hash to analyze.
- `-vcs`, `--vcs_version`: **(Required in COMMIT mode)** The `vcs version` of the `base branch` in the commit.
- `-hvcs`, `--head_vcs_version`: **(Required in COMMIT mode)** The `vcs version` of the `head branch` in the commit.
- `-o`, `--base_result_dir`: The directory where results will be saved. Default is `.temp`.
- `-release`, `--release_version`: The version of the release (if applicable).
- `-redebug`, `--only_redebug`: A flag to specify whether only use `redebug` in the process.
- `-file_path`, `--file_path`: The path to a CSV file to be used in`REPO_COMMITS` mode.

#### Modes of Operation and Examples

##### 1. COMMIT Mode

In `COMMIT` mode, you must provide both the `--important_git_commit` and `--vcs_version` arguments. The tool will analyze the specified commit and extract relevant information.

```bash
python roscan/analysis/repo_analysis/main.py --mode COMMIT --important_git_commit <commit_hash> --vcs_version <base_vcs_version> --head_vcs_version <head_vcs_verson>
```

##### 2. REPO_COMMITS Mode

The `REPO_COMMITS` mode processes a CSV file containing repository commit data. The default path is `dataset/bug_label/candidate.csv`.

```bash
python roscan/analysis/repo_analysis/main.py --mode REPO_COMMITS [--file_path <path_to_csv>]
```

## Notes on Scope

The intended scope is **system-level communication**—changes that can influence node discovery, connection establishment, and end-to-end data exchange at runtime. Typical examples include fixes related to naming/namespace handling, lifecycle and shutdown interactions, QoS behavior, executor-related communication paths, and middleware (RMW/DDS/RTPS) configuration or transport semantics.
