#!/bin/bash
# Stop hook (Ahmed, 22 Dec 2026, D4): keep the "never idle" check, without forcing an extra chat message.
# A turn may end when .claude/TURN-NOTE was written in the last 15 minutes: one line per open item, saying what it waits on.
input=$(cat)
case "$input" in *'"stop_hook_active":true'*|*'"stop_hook_active": true'*) exit 0;; esac
f=/d/second-sun/.claude/TURN-NOTE
if [ -s "$f" ] && [ $(( $(date +%s) - $(stat -c %Y "$f") )) -lt 900 ]; then exit 0; fi
printf '%s' '{"decision":"block","reason":"Never idle check (Ahmed). Start any open item that does not wait on something. If all of them wait, write .claude/TURN-NOTE (one line per open item and what it waits on) and end the turn. Do NOT post a separate chat message about this."}'
