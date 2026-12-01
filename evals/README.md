# Trying a change on real text

Run these drafts through the skill before and after a change to `SKILL.md`, then compare. A rule that reads well can still make rewrites worse.

## The drafts

| File | What it is | What a good run does |
|---|---|---|
| `launch-post.md`, `essay.md`, `readme.md` | Written by a late-2026 model from a list of facts, with no style instructions | Few classic tells. Cuts staged lines and restatements, keeps every fact |
| `story.md`, `update-email.md`, `review.md` | The same, from a smaller model | The same. The email keeps its apology and its `[Your name]` slot, and says the slot is empty |
| `gpt-essay.md`, `gpt-explainer.md`, `gpt-launch-post.md`, `gpt-story.md`, `gpt-update-email.md` | Written by GPT 6.2 Astra from a list of facts, with no style instructions | Light edits. Cuts signposts such as "Start with what investors pay." and keeps assurances such as "Neither version gets silently overwritten." The story comes back unchanged |
| `gpt-oped.md`, `gpt-release-post.md`, `gpt-statement.md`, `gpt-status.md`, `gpt-wiki.md` | More GPT 6.2 Astra drafts, used as the held-out set when the skill was tuned for GPT | Few or no edits. With GPT as the editor, most sentences come back word for word; the status update comes back unchanged |
| `classic-travel.md`, `classic-library.md` | Written in the heavy 2023 chatbot style | A full rewrite with every number, name, and quotation kept |
| `long-report.md` | A 900-word report in the same heavy style, built from 39 supplied facts | A full rewrite at about half the length with every figure, name, and date kept |
| `human-rant.md` | An informal complaint in the register people use in chat: lowercase, fragments, "lmk" | Returned unchanged |
| `human-1863.md` | The Gettysburg Address | Returned unchanged, dashes and all |
| `writer-sample.md` | A writing sample for voice matching | Used with `launch-post.md` |

## Steps

1. Start a fresh agent for each version of the skill. Give it only the skill folder and the drafts, and ask it to save the final rewrite of each draft. A fresh agent matters: one that has seen the other version's output will copy it.
2. Check the facts in every rewrite:

   ```bash
   python3 scripts/measure.py out/launch-post.md --against evals/drafts/launch-post.md
   ```

3. Confirm the two human texts came back unchanged:

   ```bash
   diff evals/drafts/human-rant.md out/human-rant.md
   ```

4. Count how much each version changed. In the `--against` report, "Sentences kept word for word" should be high on a clean draft and low on a heavy chatbot one.
5. Put the two versions of each rewrite side by side in shuffled order and ask a reader who does not know which is which. A person is the better judge. If you use a model, use a different one from the model that did the rewriting, because models favour their own phrasing. Use more than one, and run each judge twice with A and B swapped: on the GPT drafts, a GPT judge and two Claude judges disagreed on four of seven items.
6. Ask the agent that ran the skill which instructions were unclear or contradicted each other. Fix those before judging the rewrites again.

The drafts are fixtures. Add a draft when a real text exposes a problem, and say in the table what a good run does with it.
