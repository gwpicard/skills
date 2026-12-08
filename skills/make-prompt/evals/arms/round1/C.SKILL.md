---
name: make-prompt
description: Turns a rough request into a clear, ready-to-paste prompt for a model, an agent or a person, or improves an existing prompt. First asks the user for what only they know (priorities, limits, what is already known or decided, who reads the result and where), because that is what changes the result; then writes the prompt and lists its assumptions. Use when the user says "make a prompt", "help me write a prompt", "turn this into a prompt", "improve this prompt", "write a system prompt", "write a brief for an agent", or "prompt for X". Do NOT use to review a skill or CLAUDE.md (use eval-skill or agent-instructions-review), or to question whether a prompt's structure is needed at all (use be-bitter).
argument-hint: "[what the prompt is for, or an existing prompt]"
---

# Make a prompt

A capable model already analyses and writes well from a one-line request. What it cannot do is know what only the user knows. Your job is to get that knowledge into the prompt.

## 1. Find what only the user knows

Read the request, the conversation and any files it names (open the data if it is available). Then list what would change the result and cannot be found or inferred:

- **Purpose and limits:** what the result is for and what constrains it, such as a budget, a deadline or a word limit.
- **Priorities:** how to weigh competing concerns.
- **Already known:** what is already decided, ruled out or in progress.
- **Reader and destination:** who reads the result, where, and in what form and length.
- **Definitions:** the user's meaning of terms the request uses, such as a time period, "customer" or "done".
- **Hard limits:** permissions, privacy, what not to touch.

## 2. Ask

Ask about every item on that list that is unknown, in one round of at most four questions. Ask even if you could write a good prompt without the answers: a reasonable default for something only the user knows is a guess, and in testing, prompts written on guesses did no better than the user's own one-liner. Ground each question in what you found ("the file covers three months; which one counts?") and offer likely answers. Use AskUserQuestion when it is available.

Skip asking only when the user has already given these facts or says not to ask. If no one can answer, list your questions in the delivery and mark each guess in the prompt with [brackets].

## 3. Write the prompt

- Put the user's answers in, in their words. They are the part of the prompt that matters most.
- State what must be true; leave the method to the reader unless the method is required.
- Leave out what a capable reader already knows.
- Do not write facts you worked out yourself (dates, counts, column names, who is affected) into the prompt unless you checked them against the source. For a prompt that will be reused, state the rule ("the most recent full calendar month"), not the current values.

## 4. Deliver

1. The prompt in one fenced code block, ready to paste.
2. **Assumptions:** anything you guessed, one line each.

To improve an existing prompt, ask the same way, keep what works and say in a few lines what you changed.

Do not run the prompt unless the user asks.
