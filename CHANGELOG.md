# Milestone 4 Changelog

This shared file records responses to peer-review and TA feedback. Each reviewer section identifies the responsible teammate and feedback source. Each feedback item describes the change and links to supporting evidence.

Team members should replace the placeholders in their sections with their reviewer’s feedback, their changes, and evidence links.

## Peer review: @ArunarkSingh

**Responsible teammate:** Teeba Obaid  
**Feedback source:** [Original review](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/27#issuecomment-7532432460)

### Comment 1: Figure 13 interpretation

- **Feedback:** Clarify how overlapping predictors and the sex-by-class interaction affect coefficient interpretation.
- **Change:** Added discussion of coefficient sensitivity, joint interpretation of predictors, and the limits of causal interpretation.
- **Evidence:** [PR #79](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/79).

### Comment 2: Inline numerical report results

- **Feedback:** Manually typed results could become outdated when the analysis changes.
- **Change:** Loaded saved results and development data in a setup chunk before the Summary. Replaced numerical results and passenger counts with inline Python expressions and updated the published HTML.
- **Evidence:** [PR #80](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/80). The report rendered successfully in Docker, and the displayed results were checked.

### Comment 3: Unused R paths in the Docker workflow

- **Feedback:** The Docker publishing workflow included unused R file paths.
- **Change:** Removed `renv.lock`, `.Rprofile`, and `renv/activate.R` from the push path filter.
- **Evidence:** [PR #81](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/81). The diff contained the three intended removals and passed the whitespace check.

## Peer review: [Reviewer 2 username]

**Responsible teammate:** [Name]  
**Feedback source:** [Add the original review link]

### Comment 1: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 2: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 3: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

## Peer review: [Reviewer 3 username]

**Responsible teammate:** [Name]  
**Feedback source:** [Add the original review link]

### Comment 1: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 2: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 3: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

## Peer review: [Reviewer 4 username]

**Responsible teammate:** [Name]  
**Feedback source:** [Add the original review link]

### Comment 1: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 2: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 3: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.