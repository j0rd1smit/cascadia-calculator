# Static port

Goal: the site is a folder of static files on GitHub Pages, with the same scores or better, and no server.

## Decisions
- **D1. Fix the Python scorer first, then port it.**
  It is non-deterministic and differs from the published rules in several places: `.notes/research/python-scorer-audit.md`.
  Porting it as is would copy the bugs and give a reference that disagrees with itself.
- **D2. Parity and correctness are separate checks.**
  Parity says TypeScript equals Python. Rule cases say both equal the rulebook. Labels say the whole thing works on real boards.
- **D3. Compare every stage, not only the final score.**
  Tiles, orientation, neighbours, habitat edges, then the 25 scores. A final score can be right by luck.
- **D4. The TypeScript scorer is plain functions without DOM, OpenCV or Turf.**
  It runs in Node as a script first, and later unchanged in the web worker.
- **D5. The Python scorer is temporary. It goes in phase 10, once the site runs on TypeScript.**
  Until then it is the reference, and a rule change touches both sides.
  Parity goes with it. What is worth keeping becomes normal tests.
  Model evaluation then runs through the site's own pipeline, which is what users get.
- **D6. One branch, `main`.** A push that changes the site deploys it once all checks pass, a failed check leaves the old site online.
- **D7. Scoring cards are looked up by animal and letter.**
  The Landmarks expansion adds cards E, F and G. Adding one must be a new function plus a table entry.
  The cards themselves are not part of this port.
- **D8. Up to 6 players stays.** The expansion rulebook has no own majority rule, it says "score as usual", so 5 and 6 players follow the rule for 3 and 4.
- **D9. Rules follow the printed cards.** Other foxes count on fox A, the bear C bonus is earned once.
- **D10. The scorer works on a hex grid, not on angles.**
  The average tile shape tells how the photo is stretched, undoing that corrects camera angle and proportions at once.
  Every tile then gets a grid position, which gives neighbours and line of sight across gaps.
  No keystone and no photo size needed. Measured: `.notes/research/python-scorer-audit.md`.

## Checks
| Check | Input | Compared |
|---|---|---|
| Rule cases | one JSON file of small hand-written boards, read by pytest and by the TypeScript tests | expected score per card, from the rulebook |
| Real boards | saved browser detections of 111 photos, 5 of them labelled, plus boards built from the polygon annotations | every stage, TypeScript against Python; the 5 also against their labels |
| Random boards | seeded generator: rotation, jitter, gaps, split habitats, missing tokens and arrows | every stage, thousands of boards locally, a few hundred in CI |
| Broken on purpose | one deliberate bug per scorer | the checks above must fail |
| Browser | a production build in Chrome, photo in, score table out | expected scores, and no request to a server API |

Scores, neighbours and edges must match exactly.
Coordinates match within `1e-12 + 1e-9 * |value|`, because floats differ slightly between CPUs.
The TypeScript run is chained: no stage gets Python's intermediate output.
The comparers have their own tests with planted differences. No bug switches in scorer code.
Boards within 1e-9 of a distance threshold are reported, not silently skipped.

## Phases
Each phase ends with its check green and everything pushed.
Then an adversarial review by a fresh agent, which gets the code and the rules but not the author's conclusions.
It looks for bugs and wrong assumptions, and runs in the background while the next phase starts.
A finding is reproduced before it is fixed, and gets a test. A phase is done when its findings are handled.
The same goes for a large piece of logic inside a phase.

1. **Reference.** Done. Rule cases and labelled boards are in `fixtures/`, the Python scorer passes all of them.
2. **Parity harness.** Done: `training/scripts/export_parity.py` and `frontend/scripts/parity.ts`.
   One deliberate bug per part of the TypeScript scorer: 30 of 32 make parity fail, the other two are ends of point tables and fail the rule cases.
3. **Port.** Done: `frontend/src/services/scoring/`. No differences on 116 real and 2500 random boards. 30 elk in one herd score within a second.
4. **Integrate.** Done: the site scores without a server, all 125 labels right in Chrome, and the 2 crashing validation photos score.
   Fixed on the way: a too strict mask filter, the majority bonus and totals, uploads that landed on another player.
5. **Split the folders.** Done: `backend/` is now `training/`, the FastAPI server and its Docker image are gone. `evaluate` checked on the ONNX files.
6. **Tooling.** Done: Vite and Vitest, exact versions, CI with lint, types, tests, parity and browser tests on the built site.
   Jimp 2 decodes photos exactly like Pillow, which changed 2 of 11 test photos, both of one crowded table without labels. All 125 labels are still right.
7. **Hosting.** On GitHub Pages from the new public repo `cascadia-calculator`, at first only at a test address.
   That is `https://jordismit.com/cascadia-calculator/`: `j0rd1smit.github.io` already belongs to the developer's personal site, and project sites follow its domain.
   - Built: license (AGPL-3.0), README, two public test photos, `invoke release-models`, `scripts/fetch_models.py` and the deploy workflow.
   - Launched on 29 December 2026, after reviews of everything that became public.

   Done: the test address scores a photo on a computer, an iPhone and an Android phone.
8. **Move the domain.** `https://cascadia.jordismit.com/` goes from Azure to Pages.
   Done: the domain serves the new site over HTTPS for a week without complaints. Moved on 29 December 2026.
9. **Remove the cloud resources.** Training runs locally from then on. The AzureML code is gone since 29 December 2026.
   Done: nothing runs in the cloud, and a model can be trained locally.
10. **Clean up.** Starts after the domain has moved.
    - Tag the last commit with the Python scorer, so it is easy to find.
    - Turn the checks into normal tests, then remove the Python scorer, the exporter, the stage fixtures and the parity run:
      - unit: the rule cases, plus any random board that once exposed a bug
      - integration: saved detections of the 5 labelled boards in, their labelled scores out
      - smoke: one photo through the built site in Chrome
    - Replace `evaluate_scoring.py` with an evaluation of the site's pipeline against the labels. Move or drop the Streamlit viewer and the plots that use the scorer.
    - Refactor what the port left awkward, remove dead code, and update `CLAUDE.md` and the notes.

    Done: no scoring code in Python, all TypeScript tests still pass, and a model can still be evaluated.

## Releasing the site and the models
**The site deploys from every push to `main` that changes it:** all checks of CI, then a build with the models named in `frontend/models.json`, then Pages. A push that only touches training runs the checks and skips the build. A failed check leaves the old site online. Work happens on `main`, so every push that changes the site is a release.

**The models are released apart from that**, only when there are new ones. The `.pt` weights stay out of git, only the ONNX files become assets of a GitHub release.
`frontend/models.json` holds the release name and the SHA-256 of every file. So a new model release changes nothing on the site, until that file reaches `main`.

`invoke release-models` in `training/`:
1. exports the three `.pt` models to ONNX
2. scores the labelled boards through the site's own pipeline, and stops if any score is wrong
3. shows the files and asks for confirmation
4. creates the release `models-<number>` and writes `frontend/models.json`

The developer commits that file, and merging it to `main` deploys the new models. Going back is reverting that commit.
`scripts/fetch_models.py` downloads the files without a login and checks the hashes.

Not chosen: building the whole site on the laptop. Then every text change needs that laptop, and nobody can see which models are live.

## Constraints
- GitHub Pages works on a public repo, or on a private one with a paid plan.
- Pages cannot send COOP and COEP headers, so ONNX Runtime stays single-threaded, as it is today.
- First visit downloads about 60 MB before compression: 39 MB models, 11 MB ONNX Runtime, 12 MB JavaScript.
- YOLOv8 is AGPL-3.0, and the exported models carry that license in their metadata.
