# Creator: run your own project on Arm

This browser-based route runs your seven Creator Python components on a real Linux Arm CPU. It replaces the Creator managed-device exercise with cloud Arm execution. It does not measure Raspberry Pi, camera or power behaviour, and is not a protected final assessment.

## Start with your own project

1. Complete the component editors in [Creator](https://didactic-carnival-jkg59g8.pages.github.io/vision/index.html?level=creator#section-6). Download the project reopen file.
2. Open the [Creator Arm route](https://didactic-carnival-jkg59g8.pages.github.io/vision/creator-arm.html), load that file and review the code-only upload. Download `arm-project.json`, or copy its displayed JSON.
3. Sign in to a free GitHub account and **Fork** this public repository into your account. Keep the copy public. Under **Actions**, enable workflows if GitHub asks.
4. In your copy, choose **Code → Add file → Upload files**, upload `arm-project.json` at the top level, then **Commit changes**. Alternatively choose **Create new file**, name it `arm-project.json` and paste the reviewed JSON. Only upload your own course code; never upload your learning record, credentials or personal information.
5. Open **Actions → Run my Creator project on Arm**. The upload starts a run automatically. If needed select **Run workflow → Run workflow**. Wait for both **run-project** and **reopen**.
6. Open the run summary. Under **Artifacts**, download `creator-arm-results` and `creator-arm-reopened` (available for seven days). On the route page, load either ZIP or its `arm-result.json`. The second artifact contains the clean-machine reproduction check.
7. If downloads are blocked, open a job's **Copyable result JSON** summary and paste it into the route page. The execution log also contains JSON between `BEGIN CREATOR ARM RESULT` and `END CREATOR ARM RESULT`. The route can download the inspected JSON.
8. Record the run link, source match, checks and browser/Arm comparison in the same learning record you already use. A green workflow is evidence of execution, not an automatic outcome or assessment pass.

## Free access and limits

Use only the public copy and the supplied standard `ubuntu-24.04-arm` workflow. No local installation, payment card, Codespaces, paid runner, equipment or self-hosted lab is needed. The workflow refuses private repositories. [GitHub documents free standard runners for public repositories](https://docs.github.com/en/actions/reference/runners/github-hosted-runners). Availability, account eligibility and service usage limits still apply. Do not upgrade or enter payment details to complete this activity. If GitHub is unavailable to you, continue browser work and ask your provider for supported free access; record Arm evidence as incomplete until actually run.

The source, logs and results in your copy are public. Use only course-generated images and non-personal code. GitHub normally requires users to be at least 13; a higher local minimum can apply. Never share accounts.

## If a run fails

- Missing upload: create `arm-project.json` at the repository root using the route page. The completed reference files are never substituted for missing learner code.
- Code error or failed check: read `execution.log` and result checks, fix the relevant Creator editor, export again and replace `arm-project.json`. Invalid cases must stop before inference and must not reuse a previous prediction.
- Timeout: inspect loops or waits. Code is limited to 30 seconds and each job to five minutes. Retry after fixing the code; do not buy compute.
- Queued or unavailable runner: retry later. Do not select larger runners.
- Source mismatch: load the original project or rerun your current project. Do not relabel old output.
- Expired artifact: rerun the same submission. Do not treat displayed historical results as a new execution.

## Maintainer notes

`run_project.py` validates the seven source fingerprints and fixed model, copies only the submitted modules into a clean temporary directory, and runs the development checks in `worker.py`. A second fresh runner reopens the exported submission and compares decisions. Reference modules and `check_activity.py` retain the earlier author feasibility trial; the learner workflow never imports those reference modules. This is a learning harness, not a secure assessment sandbox or attestation system. Learners own their public fork and can edit files and results. No repository credentials are passed to their code.

Runtime: Python 3.12, NumPy 2.2.6, Pillow 11.3.0. Native CPU inference uses the unchanged supplied model. This is an owner-authorised Creator runtime adaptation; it does not qualify the other pathway levels or the separate PyTorch/OpenCV target specification.
