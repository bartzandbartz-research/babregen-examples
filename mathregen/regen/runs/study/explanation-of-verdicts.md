<!--
SPDX-FileCopyrightText: 2026 bartzbeielstein
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# What the operating agent told the rater about the three verdicts

While the blind page of the gate was open, the author asked the agent that operated the
commands (Claude Fable 5.2 in Claude Code) to explain the three verdicts in more detail. The
text below is the answer of the agent, word for word. It was given between 09:31 and 09:34 UTC: after the reproduction on
maans14 had ended and before the commit baaa3bd of the machine part. The blind page had been
shown for the first survivor at 09:28:05 UTC, and the first blind rating was saved at
09:44:39 UTC. `deviations.toml` lists it as G1.

---

These three words are the whole vocabulary of the tool (`gate/1`); it defines them only by the one line each that you see on the page. What follows is my reading of them, with examples from outside mathregen, so that I say nothing about your three survivors.

**What is being judged.** A surviving mutant is a small change to the module that all durable evaluations of the unit still pass. The verdict says *why* it survived.

**Two questions decide the verdict:**

1. Is there any input for which the mutant and the original differ in something that can be observed: a return value, the type of an exception, a text, a side effect?
2. If yes: do the records promise the original's behaviour at that point, or should they?

| Verdict | Answer to the questions | What it means for the project | Example (invented) |
|---|---|---|---|
| **gap** | 1 yes, 2 yes | The mutant is wrong by the records, and no evaluation notices. An evaluation is missing; sometimes the intent item is missing too. | A function must reject negative input with `ValueError`. The mutant accepts `-1` and returns 0. No evaluation calls it with a negative number. |
| **output** | 1 yes, 2 no | The mutant differs only in text that no intent item pins, such as the wording of an error message or the format of a log line. Either variant satisfies the records, so nothing is missing. | The original raises `ValueError("n must be >= 0")`, the mutant `ValueError("")`. The records require the exception type only. |
| **equivalent** | 1 no | No input can tell the two apart. The mutant is the same program written differently, and no evaluation could ever kill it. | A search for the maximum uses `if x > best`; the mutant uses `if x >= best`. The result is the same for every list. |

**Where the boundaries are:**

- **gap or output:** If you find that the changed text *should* be promised (a message that users or other programs rely on), it is a gap: the intent item and its evaluation are missing.
- **gap or equivalent:** One input that shows a difference is enough to rule out equivalent. If you can name such a call, it is not equivalent.
- **One point the vocabulary leaves open:** "behaviour" seen by whom. It can mean what a caller of the unit's public contract can observe, or what any code inside the module can observe. The tool does not say; that is your judgement, and it helps a reader if your reason says which reading you used.

I give no opinion on the three survivors; the verdicts are yours alone under clause (11).
