# RevisionBoundary Studio

**A local-first ML review desk for freelancers who need to distinguish an included revision, missing specification, and potential scope expansion.**

> Release status: verified local static build and real Chromium browser tests. Public source release. **[Open the live demo](https://revisionboundary-studio.vercel.app/).**

![Actual desktop application preview: a completed model evaluation with the abstention and review controls](docs/screenshots/review-desktop.png)

## Why this exists

Freelancers often receive apparently small change requests after a client has approved a website milestone. A generic calculator estimates cost but does not help the freelancer build a consistent record of their own scope-review decisions. RevisionBoundary asks the user to compare a new request against agreed deliverables and acceptance criteria, records seven structured observations, and trains a small classifier from previously labeled projects.

**Who it helps:** independent web designers, developers, small design studios, and student freelancers who want a repeatable documented review process. It does not interpret contracts, make legal determinations, send messages, approve work, or quote prices. The model only suggests which request may deserve review.

## Workflow

1. Start from a fictional practice sample or import historical, human-reviewed anonymous observations.
2. Review a new request against the actual written agreement. Select No, Yes, or Unknown for seven dimensions: new deliverable, acceptance criteria, new integration, added audience, reopened work, unclear requirements, and agreed revision round.
3. Evaluate. View model probabilities and the largest learned logit contributions. The system abstains if the highest probability is below 65% or its lead over the runner-up is below 18 percentage points.
4. Download a plain-text human-review note. It includes observations and a limitation, not a scope determination or an automatically sent proposal.
5. Once manually reviewed, select the outcome as included / clarify / expansion. Refit with this example in training only. Holdout projects remain unchanged.
6. Export a reviewed-case CSV or explicitly save it locally. No external transmission or client identity is necessary.

![Actual model evaluation screenshot](docs/screenshots/evaluation.png)

![Actual mobile preview](docs/screenshots/review-mobile.png)

## Architecture

![Local data flow and project-separated evaluation](docs/architecture.svg)

The JavaScript model is dependency-free. It one-hot encodes each observed feature as Yes/Unknown (No is reference), includes an intercept, and optimizes multinomial logistic regression using 240 full-batch gradient iterations with L2 regularization (0.018) and a step size of 0.45. It trains from actual examples, not fixed rules; learned weights, probabilities and decisions vary when labels change. The training majority class and smoothed training-prior probabilities form a baseline.

Project codes are sorted by a deterministic hash, with approximately 25% reserved as holdout groups. All rows of one project remain together. The `feedback_` prefix is reserved for user-reviewed examples added by this app; these are held in training. Evaluation reports accuracy, macro F1, log loss, a confusion matrix and fraction of abstentions. Accuracy and F1 use the argmax even if the UI abstains; the abstention rate is reported separately. Coefficient evidence is the contribution for the top candidate class, not a causal explanation or legal finding.

### Reproducible synthetic demonstration

Initial generated data use a seeded number generator (28 fictional projects × 8 observations). Labels are sampled from a noisy illustrative probability distribution. This is a demonstration of the workflow, not a claim of learning from real client work.

| Measure | Synthetic holdout |
|---|---:|
| Training group / rows | 21 / 168 |
| Held-out group / rows | 7 / 56 |
| Argmax accuracy | 58.9% |
| Majority-class baseline accuracy | 51.8% |
| Macro F1 | 0.490 |
| Log loss | 0.806 |
| Training-prior baseline log loss | 1.025 |
| Abstention proportion | 66.1% |

The modest metrics and high abstention are retained deliberately. No claims of contract accuracy, legal advice, real-life improvement or generalization are made. The user must supply diverse, accurately reviewed cases from multiple projects; do not repeatedly tune on the holdout and mistake it for fresh validation. Any imported data's provenance is unverified by the application.

### CSV format

Exact first line:

```csv
project,deliverable,acceptance,integration,audience,reopen,unclear,revision,label
anon_01,1,0,0,2,0,1,0,clarify
anon_02,0,0,0,0,0,0,1,included
anon_03,1,1,1,0,0,0,0,expansion
```

This snippet alone is not sufficient to train. Use the provided demo template or 18–3,000 records across at least six different projects with all labels represented in training. Values 0=no, 1=yes, 2=unknown. Anonymous project codes must consist of letters, digits, underscores or hyphens, up to 24 characters. Never use names, contract text, email addresses or client identifiers. Invalid CSV and unsuccessful fits preserve the previous model. Data stays in browser memory; persistence requires an explicit local-save button.

## Run locally

Node 20+ and Python 3.

```sh
npm run build
npm test
npm start
```

Open http://localhost:8794. No npm dependencies, accounts or paid APIs required. On supported HTTPS origins/localhost the service worker precaches app assets for offline use. Install availability depends on browser/platform; physical device installation and non-Chromium browser behavior have not been independently verified. The included Vercel config deploys the static output with same-origin CSP and no database/API keys.

### Verification

- 14 Node unit tests for class learning, label permutation, CSV validation/roundtrip, disjoint project holdout, feedback, abstention and note disclaimer.
- 31 Chromium browser checks against the built app, including first run, import, malformed-data preservation, actual learned inference, user feedback retraining, stale result invalidation, download, local storage, offline reload/training, and 390px mobile overflow.
- Actual screenshots from the tested browser appear above.
- Test script: `CHROMIUM=/path/to/chromium python tests/browser.py` (requires Python Playwright and Chromium). The unit tests have no external dependencies.

## Privacy, assumptions and differentiation

The source contains only generated demonstration rows; no client information. CSV processing limits file size/rows and allows only a narrow input format. Exported project codes cannot begin with formula characters. No tracking, external model calls, or external font downloads. The app is a local desktop/mobile review tool, not a security audit or legal advisory system.

Existing change-control workflows and AI-assisted scope discussions address related problems; a targeted public search found no exact match for this product name and specific project-held-out, personally trained, structured local workflow at the time of construction. That search does not establish global uniqueness or trademark clearance. This product's differentiator is the locally trained review model and transparent project-separated evaluation, not the general concept of scope management.

Built as a standalone portfolio project, independent of existing projects.
