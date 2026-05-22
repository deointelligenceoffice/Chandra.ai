---
name: main.py reversion risk
description: main.py is silently reverted to a broken Chandra.ai version by Replit checkpoints; use bash heredoc to write and verify.
---

## Rule
After writing `main.py`, always immediately run `head -3 main.py && python3 -c "import py_compile; py_compile.compile('main.py', doraise=True); print('OK')"` to confirm the correct file is on disk before restarting the workflow.

**Why:** Replit checkpoint system can silently overwrite `main.py` with an old broken version (Chandra.ai app with `google.generativeai` SDK, `st.user.is_logged_in`, and credentials in plaintext). The write tool returns success but the file reverts. Using `bash` with a heredoc (`cat > main.py << 'PYEOF' ... PYEOF`) is more reliable.

**How to apply:** After any `write` to `main.py`, grep for `Chandra` or `is_logged_in` to confirm the file wasn't reverted. If it was, use the bash heredoc approach to force-write the correct content.
