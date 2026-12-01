# Genre notes

Read the section that matches the text before marking tells. Each list adds to the numbered patterns in `SKILL.md`. The sources are in the [research inventory](research.md).

Genre matters more than authorship. A study of 11 models found that the kind of text explained more of the variation in style than whether a person or a model wrote it. A contrast that is a tell in an essay can be ordinary in a speech.

## Fiction

Models converge on a few names, settings, and plot shapes. In 20,000 generated stories, one name appeared in 26.5% and a lighthouse in 51.2%.

- **Stock names.** Elara, Elias, Kael, Lyra, Aldric, Voss, Vance, Thorne; places such as Eldoria or Oakhaven. Keep the writer's names. If the writer asks for new ones, take them from the story's place and period.
- **Stock roles and settings.** The clockmaker, the librarian, the lighthouse keeper, the scientist haunted by an anomaly. Leave the premise alone and add what only this story has.
- **Body and voice tics.** "voice barely above a whisper", "took a deep breath", "heart pounding", "said, voice steady", "brow furrowed", "eyes never leaving". Cut the tic, or replace it with what this character does that another would not.
- **Stock imagery.** "casting long shadows", "the air was thick with", "dust motes danced", "painting the sky in hues of", "thrummed", "shimmered". Name the thing seen.
- **Stacked similes.** Two or more comparisons for one object. Keep the one that fits the narrator.
- **Dialogue that explains.** Characters state their feelings in full sentences, or every exchange ends on a curt cliffhanger line. Let a line stay unanswered when the scene allows.
- **Tidy endings.** "maybe, just maybe", "for now, that was enough", "they would face it together", "was only just beginning", a closing moral or reassurance. End on the last event.
- **Even emotion.** Generated stories carry less negative feeling and less suspense than human ones. Do not soften a bleak or angry passage.

In fiction and in speech, people use "not X but Y" more than models do. Keep a contrast that a character or narrator would make.

## Essays and academic prose

- **No reader in the room.** Model essays use fewer questions, asides, personal stance markers, and direct address than student essays. Keep the writer's "I think", their questions, and their asides.
- **Even balance.** Each side gets a paragraph and the conclusion declines to choose. Keep the position the writer took. If the writer took none, do not invent one.
- **A named source credited with the writer's own analysis.** "Diamond et al. highlight the tension between..." when the paper reports a number. State what the source found, then the writer's reading of it as the writer's.
- **Style verbs.** delves, underscores, showcases, highlights, sheds light on, plays a crucial role; "notable", "comprehensive", "potential" as filler. Use "shows", "found", "argues", or the plain verb.
- **Connective openers.** Additionally, Furthermore, Moreover at the start of sentence after sentence. Join the sentences or drop the connective.
- **Citations.** Never add, change, or drop a citation. Rewriting tools invent them.

Plain, formal, and second-language prose is the kind detectors wrongly flag most. It is not a reason to edit.

## News and articles

- **Stock people.** Generated articles reuse a few names (Sarah Thompson, Emily Carter, "Dr. Sarah Chen") and repeat titles. A real name stays as written.
- **Quotations in the narrator's voice.** Every quote is a complete, formal sentence placed at the end of its paragraph. Never rewrite a real quotation. Flag one that looks invented and ask for its source.
- **"Notes" and "explains" for "says".** Use "said" unless the verb carries a real distinction.
- **Scene-setting openings.** "On a drab November morning, ..." before the news. Lead with what happened.

## Email, LinkedIn, and marketing copy

- **Stock openings and closings.** "I hope this message finds you well", "Thank you for your understanding in this matter", "Let's connect!". A plain greeting and sign-off predate chatbots; keep those. Keep an apology or an acknowledgement of the reader's trouble in the writer's words, and do not swap it for a stock thank-you.
- **Teasers and punchlines.** "But the biggest unlock is...", "Nothing in your code changed. The model did." State the fact.
- **Praise with nothing behind it.** "An incredibly talented team", "passionate about excellence". Say what the person did. Thanks and credit are the writer's to give, so keep them at the strength the writer chose.
- **The call to engage.** "Thoughts?", "Agree?" tacked onto a post. Leave a real invitation as the writer wrote it.
- **Collaborative "we".** "Let's explore", "we'll walk through" when one person is writing to another.

Readers penalise suspected AI text most in personal messages. A warm message that sounds generic costs the writer more than a plain one.

## Technical documents, READMEs, and commit messages

- **Assurance summaries.** "Improved clarity and readability", "Addressed reviewer feedback", "No functional changes" with no list of what changed. Say what changed and why.
- **Diff-style documents.** "What changed in v3", "Revised", "Retracted" in a document that is not a changelog. Describe the current state.
- **Check marks and rockets.** A status emoji on every line. Remove them unless the project's own style uses them.
- **Noun stacks.** "a real fleet-storm collapse scenario". Unpack the stack into a clause.
- **Counted previews and teacher voice.** "Two constraints shape the design", "Think of it as...". Name the constraints.

Keep commands, flags, paths, versions, and error text exact. A short imperative ("Install from PyPI:") before a code block is normal.
