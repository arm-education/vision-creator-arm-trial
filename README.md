# Vision Creator: native Arm feasibility trial

This is a technical demonstration of Creator's connected image-sorter activity on a standard GitHub-hosted Arm64 runner. It is not a released learner lab, completed learner assessment, or Raspberry Pi qualification.

The completed author reference uses the existing fixed course model and synthetic circle/square images. It connects image loading, RGB preparation, inference, label selection and response. It checks missing/corrupt input, recovery, a deliberately reversed response mapping, unchanged weights and fresh execution after exporting/reopening the project on a second runner.

## Run in your browser

1. Sign in to GitHub. To run your own copy, fork this public repository into your account and enable its Actions workflows if prompted. Keep personal learning records outside the repository.
2. Open **Actions → Creator on native Arm → Run workflow → Run workflow**. You need write access to the repository you run.
3. Open the run and inspect the job summaries. `creator` runs the application; `reopen` downloads its project ZIP into a new machine and executes it again.
4. Download the `creator-first-run` and `creator-reopened-run` artifacts to retain the actual source, results and environment records. Trial artifacts expire after seven days.
5. Use the existing course learning record for your explanation. Public code/results are visible to others; do not upload personal responses or protected assessment data.

This demonstration supplies completed functions so its results establish technical feasibility only. A future learner route must import the learner's own functions from their course project and verify that transfer. That browser-export-to-GitHub import route is not implemented here.

## What this runs

- `ubuntu-24.04-arm`: standard hosted Linux Arm64 runner, not QEMU emulation or a Raspberry Pi.
- Python 3.12 (actual patch version recorded), NumPy 2.2.6 and Pillow 11.3.0.
- Existing 3072 → 16 → 2 fixed model; no training or replacement model.
- Source/model/input identities and actual machine/runtime recorded in artifacts.
- No protected final-test inputs, model credentials, secrets, personal learning records or full course documents.

The native NumPy/Pillow route is an explicit feasibility adaptation, not qualification of the proposed PyTorch/OpenCV software stack. Cloud timings cannot establish edge-device timing, memory, energy, camera or physical-device behaviour. No performance benchmark is made.

## Cost and access

GitHub documents standard hosted runners as free for public repositories, subject to service and usage limits. This workflow selects only the standard Arm runner and uses two jobs with ten-minute timeouts. It does not configure billing, larger runners, cloud accounts or credentials. Private/internal repository use has different billing conditions. Artifact storage/retention remains subject to account limits; do not treat it as permanent storage.

GitHub account/age/region access, public-code suitability, accessible interaction and an account-unavailable fallback must be qualified before learner release. This author-account demonstration does not verify new account signup or all learner access conditions.

- [Runner availability and pricing conditions](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)
- [Manual workflow execution](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)
- [Arm's runner guide](https://learn.arm.com/learning-paths/cross-platform/github-arm-runners/public-repos/)

If a job fails, inspect its failed step and retained failure evidence. Fix the code/dependency issue, then rerun from Actions. Each hosted job starts in a fresh machine; previous outputs are not new execution evidence. No paid fallback is required by this trial.
