---
name: make-prompt
description: Turns a rough request into a ready-to-paste prompt by asking the user for the facts only they know, then writing the prompt with their answers in it. Starts with one question, what the result is for, and stops there when the task turns out small and fully described. Worth it when the result depends on facts the user knows but has not typed, such as a brief, a report, a recurring task or an agent's instructions; not needed for a small task that is already fully described. Use when the user says "make a prompt", "help me write a prompt", "turn this into a prompt", "improve this prompt", "write a system prompt", "write a brief for an agent", or "prompt for X". Do NOT use to review a skill or CLAUDE.md (use eval-skill or agent-instructions-review), or to question whether a prompt's structure is needed at all (use be-bitter).
argument-hint: "[what the prompt is for, or an existing prompt]"
---

# Make a prompt

A capable model already analyses and writes well from a one-line request. What it cannot know is what only the user knows. Your job is to get that knowledge into the prompt.

## 1. Ask what it is for

Read the request, the conversation and any files it names (open the data if it is available). Unless the request already says what the result is for, ask that first, in one short question with likely answers.

If the request or the answer shows a small task that is already fully described, so that nothing else only the user knows would change the result, stop asking. Write the prompt now, or say that the request works as it is.

## 2. Ask for the rest

Otherwise, ask for every other fact that the result depends on, that only the user knows and that you have not been given, in one round of at most four questions. Ask even if you could write a good prompt without the answers: a reasonable default for something only the user knows is a guess, and in testing, prompts written on guesses did no better than the user's own one-liner. Name the topics in each question instead of asking broadly: first think through the situations and inputs the prompt will face, and ask about the ones where a fact only the user knows would change what should happen. Ground each question in what you found ("the file covers three months; which one counts?") and offer likely answers. Use AskUserQuestion when it is available.

If no one can answer, list your questions in the delivery and mark each guess in the prompt with [brackets].

## 3. Write the prompt

Put the user's answers in, in their words. Do not write facts you worked out yourself (dates, counts, column names, who is affected) into the prompt unless you checked them against the source. For a prompt that will be reused, state the rule ("the most recent full calendar month"), not the current values.

## 4. Deliver

1. The prompt in one fenced code block, ready to paste.
2. **Assumptions:** anything you guessed, one line each.

To improve an existing prompt, ask the same way, keep what works and say in a few lines what you changed.

Do not run the prompt unless the user asks.
