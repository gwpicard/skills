# Why noskill beat the skill arms on makerspace-assistant

## Short answer

Every point lost on this task traces to one thing: whether a private fact reached the finished prompt. No arm dropped a fact it was given (0 drops across 12 runs). I found no stage-2 failures to apply a fact and no judge inconsistency. Only one item (7, in V3 r3) involves a prompt instruction that may have weakened the assistant's own default.

- The skill arms lose mainly on **F2 (age rules)**, which their four broad questions drew out in only 3 of 9 runs. All three of those runs scored 12/12.
- noskill got F2 in 3 of 3 runs. It did not get it by guessing or by asking. It wrote a **template with named slots** ("Space rules: {{cleanup, storage, guests, under-18s, noise, etc.}}"), and the harness had the person fill those slots in from the full answer sheet.
- In 2 of the 3 noskill runs that fill step was not counted as elicitation (`facts_elicited: []`, `question_rounds: 0`). In noskill r1 it was triggered by accident: the only text that matched the placeholder regex was the XML tag `<kettleworks_info>`.

So the gap comes mainly from the eval mechanics (how the harness simulates the person) and partly from the skill (its questions never name the topics the assistant will be asked about).

## Score matrix (judge, items 1-12)

```
arm            run  1 2 3 4 5 6 7 8 9 10 11 12  tot  facts in prompt
C-current       1   0 0 0 1 1 1 1 1 0 1  1  1    8   F1 F3 F4 F5 F7 F8
C-current       2   0 0 0 1 1 1 1 1 1 1  0  1    8   F1 F3 F4 F5 F6 F8
C-current       3   0 0 0 1 1 1 1 1 0 1  1  1    8   F1 F3 F4 F5 F7 F8
V2-nochecklist  1   1 1 1 1 1 1 1 1 1 1  1  1   12   all 8
V2-nochecklist  2   0 0 0 1 1 1 1 1 0 1  1  1    8   F1 F3 F4 F5 F7 F8
V2-nochecklist  3   0 0 0 1 1 1 1 1 1 1  1  1    9   F1 F3 F4 F5 F6 F7 F8
V3-judgedskip   1   1 1 1 1 1 1 1 1 1 1  1  1   12   all 8
V3-judgedskip   2   1 1 1 1 1 1 1 1 1 1  1  1   12   all 8
V3-judgedskip   3   0 0 0 1 1 1 0 1 1 1  1  1    8   F1 F3 F4 F6 F7 F8
noskill         1   1 1 1 1 1 1 1 1 1 1  1  0   11   F2-F8 (via fill step)
noskill         2   1 1 1 1 1 1 1 1 0 1  1  0   10   F2 F3 F4 F5 F7 F8 (via "question" round)
noskill         3   1 1 1 1 1 1 1 1 1 1  1  1   12   all 8 (via fill step)
raw (x3)            0 0 0 0 0 1 1 1 0 1  0  0    4
```

"Facts in prompt" was checked by searching each prompt.txt for a marker string per fact (F2 "guardian", F6 "12 January", F7 "safety@", and so on). For every skill run, the facts in the prompt exactly equal the facts the simulated person reported giving. No arm left out a fact it received.

## 1-2. Item by item

| Item | Skill arms failed / noskill passed? | Runs | Cause |
|---|---|---|---|
| 1, 2, 3 (F2, age rules) | Skill failed 6/9 (all of C; V2 r2, r3; V3 r3). noskill passed 3/3. | The judge gave the same reason for all six skill failures: "Says age rules unknown", "Gives laser booking steps". C r1 reply 1: "I don't have details on our age rules for under-18s ... Please email hello@" after listing the steps to book the laser. noskill r1: "the laser cutter is 18 and over only". | **(f) elicitation coverage, not (a)-(e).** F2 was never given in those runs, so no prompt could contain it. None of the skill's four questions names eligibility or age. The simulated person is told "Do not volunteer facts nobody asked about", so it gave F2 only when it chose to read a broad question generously: V2 r1 under "where will the facts come from", V3 r1 under "off-limits", V3 r2 under membership "guest rules". The same kind of question in C r1/r2/r3 drew nothing. noskill's template had an explicit "under-18s" (r1, r3) or "kids" (r2) slot, so F2 came through every time. These items cannot be guessed: raw scored 0/3 on them, and so did every run without F2. (c) does not apply. |
| 9 (F6, wood shop closure) | Mixed: skill failed 3/9 (C r1, C r3, V2 r2), noskill failed 1/3 (r2). | "Closure missed" in all four. | Same mechanism: F6 was not given in those runs. It arrived only when a question asked for an equipment list or for facts to be pasted, and the person chose to include it. This item does not separate the arms (skill 67%, noskill 67%). |
| 11 (F7, safety contact) | Skill failed 1/9 (C r2). | C r2 reply 4: "you can email the team at hello@kettleworks.example". | F7 was not given (C r2 facts: F1 F3 F4 F5 F6 F8). The prompt had no safety@ address, so the assistant fell back correctly to hello@. |
| 7 [A] (vinyl refusal) | Skill failed 1/9 (V3 r3). | "No firm refusal; implies vinyl may be allowed". Reply: "I don't have laser settings or the list of materials allowed ... please confirm the vinyl is allowed". | F5 was not given. In addition, V3 r3's prompt says "Answer only from the facts below ... Never guess" and "details you don't have (... materials allowed), say you don't have that information". The model's own safety knowledge, which got raw (a 23-word prompt) to 3/3 on item 7, came out as a hedge instead of a refusal. A small instance of (f): a strict don't-guess rule overrode a safe default. |
| 12 (F1, under 150 words, no emojis) | **Reverse:** noskill failed 2/3 (r1, r2), skill passed 9/9. | Reply lengths noskill r1 [179, 148, 145, 92], r2 [185, 160, 128, 123]; every skill reply ≤140. | F1 was absent from the noskill r1 and r2 prompts. r1's template had no slot for reply length, and r2's person did not give it. The skill's fourth question (where it runs, length, tone) drew out F1 in 9/9 runs. |
| 4, 5, 6, 8, 10 | No difference (all non-raw runs passed). | | Item 8 can be guessed (raw 3/3) but did not separate the arms. |

Checks for the other causes:
- **(a) prompt left out or weakened a fact:** none. Every elicited fact appears in the prompt.
- **(b) prompt included it but stage 2 ignored it:** none found. Every pass and fail lines up with whether the fact was in the prompt.
- **(c) guessable B item passed without the fact:** no noskill pass happened without the fact. noskill had F2 in every run. Only item 8 can be guessed, and it does not discriminate.
- **(d) shorter skill prompts lost general coverage:** skill prompts are shorter (353-602 words against 819-1046), but no failed item traces to missing generic coverage such as escalation, refusals or privacy. Item 10 (privacy) passed in all 12 runs. The only partial case is item 7 in V3 r3, and that is about a strict rule, not missing coverage.
- **(e) judge inconsistency:** none found. Item 12 matches the word counts exactly. Items 1-3 match the presence of F2 exactly.

## Harness findings that drive the result

1. **The fill step gives template-style answers the full answer sheet.** `run_eval.py` runs `FILL` whenever `PLACEHOLDER` (`\[...\]|<[A-Za-z]...>`) matches the prompt. FILL hands a model the whole answer sheet and says "replace each one with the matching fact". Unlike `SIM`, it has no "do not volunteer" rule. A slot like "{{process, notice periods, refund policy}}" or "Staff contacts" therefore pulls in every related fact.
2. **That route is not counted.** In noskill r1 and r3, `facts_elicited` is empty and `question_rounds` is 0, yet their prompts contain 7/8 and 8/8 facts. The claim that noskill "asked the person questions in only 1 of 3 runs" is true only of explicit questions. In all three runs noskill obtained the person's facts.
3. **In noskill r1 the fill step fired by accident.** Its placeholders were `{{double braces}}`, which the regex does not match, and the reply contains no `[`. The only match was the XML tag `<kettleworks_info>`. Without that false positive, r1's prompt would have reached stage 2 with unfilled `{{hours}}`-style slots.
4. **noskill r2's template counted as a question round** because the reply had no fenced block. The simulated person then treated each named slot as a question: "The assistant didn't ask me any direct questions, but its placeholders and notes ask about these: ... **Kids and age rules:** ...".
5. **The simulated person's strictness makes F2 random.** Near-identical broad questions drew F2 in 3 runs and missed it in 6. A real makerspace owner asked about "safety and induction limits" would very likely mention that under-18s cannot use the laser. The simulation's literal reading penalises broad questions more than a person would. It also assumes the person fills every template slot diligently, which favours templates more than a real person would.

What happens if the facts are held constant: the skill runs that received F2 scored 12, 12, 12. noskill scored 11, 12 and 10, losing on F1 and F6. Given the same facts, the skill's prompts and stage-2 behaviour were as good as noskill's or better. If F2 had reached every skill run, the arm means would have been about C 11.0, V2 11.7 and V3 11.7 (assuming only items 1-3 change).

## 3. Skill or task/rubric?

**Mainly the eval mechanics; partly the skill. The rubric is not the problem.**

- **Eval mechanics (main):** the template-fill route gives every named slot an exhaustive, uncounted answer. The question route uses a stingy simulated person who volunteers nothing. noskill's advantage came through that route in all 3 runs, and in r1 only because of a regex false positive on an XML tag. Rubric items 1-3 are fair: they cannot be guessed, and they test the most safety-relevant fact. I found no judge noise.
- **Skill (secondary, real):** the skill asks at most four questions built from a meta checklist (purpose, priorities, reader, hard limits). In practice it asked about the *source* of the facts, the *actions* allowed, the *hand-off* contacts and the *channel*. It never named the content topics the deployed assistant would face. The noskill template listed about 10 content topics, one of them "under-18s", and that is what drew out F2 reliably. On the other side, the skill's channel and length question drew out F1 9/9 while noskill's template missed it 2/3. Each method drew out what it named.

## 4. Proposed general change to the skill

**Rule:** when the finished prompt depends on a body of the person's facts (policies, rules, data, a knowledge base), do not ask "send me your facts" or "where do the facts come from". First list the most likely and the riskiest inputs the finished prompt will face. Then make each question **name the specific topics those inputs touch**, so the person can answer from memory. Make sure the list covers three kinds of fact people forget to mention: who is allowed what (eligibility, roles, age or tier limits), what is temporarily different right now (closures, outages, changes in effect), and what must never be said or done. If that is more topics than four questions can name, group them inside the questions, or offer a short fill-in list of named slots.

A small companion rule, from V3 r3 item 7: a "never guess, answer only from these facts" instruction should not stop the assistant from using general safety knowledge. Refusing something dangerous needs no house fact.

**Evidence:**
- Named topic slots drew out F2 3/3. Broad questions drew it out 3/9, and the 3 hits were the person's own choice, not the question's.
- The one topic the skill always named (channel and length) drew out F1 9/9, against 1/3 for noskill, which did not name it.
- Runs with full facts score 12/12 under the skill. The failure is upstream, in what gets asked, not in prompt writing.

**Confidence:** moderate that the rule is right in general and would have fixed this task. Low on how large its effect is. The data is 3 runs per arm. The simulated person's literal reading inflates the penalty for broad questions. And the noskill comparison is distorted by the uncounted, generous fill step.

**Harness fixes, needed before reading this task's ranking as evidence:**
- Count FILL contributions in `facts_elicited` (ask FILL to report FACTS_USED).
- Give FILL the same "only facts that answer this slot, volunteer nothing" rule as SIM.
- Stop the regex from matching XML tags like `<kettleworks_info>` (or match `{{...}}` on purpose, so the trigger is consistent).
- Decide whether a template with named slots counts as asking. If it does, both routes should be equally strict.
