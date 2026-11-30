# Beaver Jumper implementation handoff

**Goal.** Deliver one playable level in which a successful jumper practices the chosen topic, learns from mistakes, and can finish a run in a few minutes. Keep the existing Python, Pygame, JSON, and SQLite stack. Work through the milestones in order. Each ends with a check a second developer can repeat.

**Starting point.** The entry point is `app.py`. It contains the menus, sprites, quiz rendering, and score storage. `topics/` contains the playable banks. The reviewed checkout has 253 entries across eight topics. At handoff, `app.py` has local edits and `topics/oop.json` is untracked. Inspect `git status --short` and `git diff -- app.py` before editing. Build on that working copy. A fresh clone may be missing the OOP bank and those edits. Use a temporary database for playtests. The tracked `beaver_game.db` contains existing scores.

## Rules for the first playable version

These are proposed design decisions that settle the open questions from the review. Keep the numbers as named constants so they are easy to tune after a playtest.

| Player action or event | Result |
|---|---|
| Select a topic | Draw five distinct questions from that topic. Start with zero points and an empty five-log dam. |
| Jump over an obstacle | Earn one point when its trailing edge passes the beaver. Each obstacle counts once. |
| Hit an obstacle | Remove it and earn zero points. Both a hit and a clean jump advance the count toward the next checkpoint. This lets beginners reach the quiz too. |
| Resolve the fifth obstacle in a segment | Pause movement and spawning. Show one question. Every run has five segments and five questions. |
| Answer with A, B, or C | Lock the first choice. Show the chosen answer and the correct answer in words. Show the explanation when supplied. A correct first attempt adds one log. A miss goes on the review list. Enter continues. |
| Finish the fifth question | After feedback, show score out of 25, logs earned out of five, and best score under the new rules. Five correct answers complete the dam. A player who missed questions still finishes the run. |
| Choose review on the results screen | Replay each missed question once, with feedback. Return to results. Keep the original score and first-attempt accuracy. Offer restart and main menu from results. |

Example acceptance run: jump four obstacles and hit the fifth. The first checkpoint should show four points. Choose a wrong answer, read the feedback, and press Enter. The next segment starts with four points, zero logs, and one question queued for review.

## Milestone 1 — Make the existing content playable

- [x] Rewrite the Terraform module question so B correctly describes grouping configuration files in one directory.
- [x] Remove repeated prompts within `topics/algorithms.json` and `topics/github_actions.json`. Compare variants before choosing which to keep. Read JSON as UTF-8. Keep existing topic filenames and the current on-disk A/B/C format.
- [x] Add one data-driven check over the playable banks. Require a nonblank prompt, three nonblank choices with the expected labels, a valid answer key, and unique prompts within a topic. Include the filename and offending question on failure.
- [x] In `README.md`, fix the launch command to `python app.py`, the asset name to `beaver.png`, and topic selection to Up/Down and Enter.

**Verification.** `python -B -m unittest discover -s tests -v` passed for all eight banks and 247 questions. A check using the original Terraform bank confirmed that the test reports the filename and question for the invalid answer.

- [ ] Launch `python app.py` with Pygame installed, select Terraform, and verify that pressing B on the corrected card resumes the run. Use a temporary database. The launch reached the Pygame import, and the dependency install failed because this environment could not resolve PyPI.

## Milestone 2 — Make a round restartable and independent of frame rate

- [ ] Start at `main(question_file)`, `menu()`, and the two sprite update methods. Give the outer application loop ownership of navigation and shutdown. Return a restart, menu, or quit result from a round. Remove the nested calls from a round back into `main()` or `menu()`.
- [ ] Represent the current round phase explicitly so only one of running, question, feedback, results, or review handles an input event. Restart resets the sprites, counters, question deck, and missed list.
- [ ] Use elapsed seconds for obstacle movement, jumping, and spawning. Keep fractional positions until assigning to a sprite rectangle. Use the current 120 FPS behavior as the starting feel. Advance the spawn clock only while running so time spent reading never causes a burst of obstacles.
- [ ] Count clean clears and hits once per obstacle. Replace the current per-frame score increment with the scoring rules above.

**Pass when** equivalent runs at 60 and 120 FPS have comparable jump height and obstacle spacing. Waiting on a question leaves positions and score fixed. Repeated restart/menu cycles work, and closing the window from a submenu exits cleanly.

## Milestone 3 — Deliver the five-question level

- [ ] Replace collision-triggered `random.choice` with the five checkpoints above. Draw without replacement. Shuffle options at display time. Resolve the stored answer to its original choice before shuffling, strip its old letter prefix, and assign fresh display letters. Carry the correct choice through the shuffle. This matters particularly for OOP, where 31 of the original 37 answers are A.
- [ ] Rework the quiz panel in `app.py`. Measure and wrap the prompt, every option, feedback, and instructions at their actual font sizes. Allocate the panel from those measurements. Preserve explicit line breaks and indentation in code questions. Check the OOP option that is 251 characters long.
- [ ] Add five Python OOP scenarios with a one-sentence `explanation` each. Good subjects are class versus instance attributes, aliasing a mutable object, method overriding, constructor initialization, and composition. Ask the player to predict a result or choose a fix. Treat the explanation field as optional for existing cards. For verification, use a controlled deck containing the five new cards.
- [ ] Show checkpoint progress and the dam filling as correct answers earn logs. A simple drawing is enough. Implement the results and missed-question review described above.

**Pass when** an all-clear run still asks five questions, and an all-collision run also reaches all five. Five correct answers fill the dam. A mixed run offers exactly the missed cards for review. A held answer key cannot skip feedback. Verify one long OOP card and one multiline code card in a real window.

## Milestone 4 — Save results and verify the release

- [ ] Save one row on entry to results for every finished round, including ties and zero scores. Restarting, returning to the menu, reviewing misses, or quitting an unfinished round must not create extra rows. Read the top ten by score with a deterministic tie order.
- [ ] Historical scores use frames and new scores use obstacles. Keep the existing `high_scores` table and its data intact. Use a separate table for completed runs under the new rules and label the old board “Classic scores” if shown. Read the current best and the new leaderboard from the same new table.
- [ ] Update only the README sections affected by the implemented rules, controls, and topic list. Run the game using those instructions from the repo root.

**Pass when** a temporary database containing an old high score still contains it after startup. Finish two runs, the second lower than the first. Both appear in the new board in order. Review misses, return to menu, and confirm there are still exactly two new rows. Finish with one uninterrupted manual run from topic selection through results and back to the menu.

## How to hand work to the next model

Start with the first unchecked milestone. Reuse the existing sprite classes and small functions where they fit. A bank validator, a focused scoring or persistence regression check, and the listed playtests are sufficient for this release. Mark completed boxes and record the exact checks run and any unverified behavior in the handoff. If a graphical session is unavailable, report the visual checks as pending. Keep later content expansion and visual polish for a playtest-informed follow-up.
