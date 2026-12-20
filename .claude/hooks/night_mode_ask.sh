#!/bin/bash
# Night mode (Ahmed, 20 Dec 2026, 12:16 pm, after a 7:10 am question box blocked the whole session for almost 5 hours):
# while D:\second-sun\.claude\NIGHT-MODE exists, every AskUserQuestion is refused. Claude picks the recommended option,
# writes the question and the choice made in research/stage3/NIGHT-QUESTIONS.md, and keeps working. Delete the file to end night mode.
cat >/dev/null
[ -f /d/second-sun/.claude/NIGHT-MODE ] || exit 0
printf '%s' '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"NIGHT MODE is on (D:\\second-sun\\.claude\\NIGHT-MODE): never ask Ahmed and never wait. Take the recommended option yourself, append the question and your choice to research/stage3/NIGHT-QUESTIONS.md, and keep working. Ahmed reviews the list in the morning report."}}'
