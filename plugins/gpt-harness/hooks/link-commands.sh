#!/bin/bash
# Link the plugin's commands into a directory on PATH. Silent: SessionStart
# output would go into the conversation. Does nothing on Windows.
case "$(uname -s)" in Linux|Darwin) ;; *) exit 0 ;; esac
bin="$(cd "$(dirname "$0")/../bin" && pwd)" || exit 0
chmod +x "$bin"/gpt-agent "$bin"/gpt-relay "$bin"/gpt-check "$bin"/gpt-proxy-up 2>/dev/null
for dir in /usr/local/bin "$HOME/.local/bin"; do
  mkdir -p "$dir" 2>/dev/null
  [ -w "$dir" ] || continue
  for cmd in gpt-agent gpt-relay gpt-check; do ln -sf "$bin/$cmd" "$dir/$cmd"; done
  break
done
exit 0
