# Gemini 4 Carbon as the editing model (stopped, 2026-12-04)

Boxsil loop, same Flash one-shot starts as results/boxsil. Only 2 Carbon edits finished (00101787):
one-shot 0.489 -> round 1 0.922 (kept; Flash's best in 6 rounds here was 0.728 with boxsil, 0.938 with the depth box),
round 2 0.918 (rejected). Then every call failed:
- launch.sh: 504 timeouts at the 8-minute call limit (Carbon writes ~60 tokens/s; the 32,768 output cap takes ~8.5 min).
  vlm.py deadline raised to 900 s.
- launch2.sh: RemoteProtocolError (server dropped the connection) and 429 (rate limit / capacity) on every call for
  28 minutes, on the global endpoint. Stopped. Retry later, one part at a time.
- launch3.sh (same, one part at a time, later the same day): the first call on 00051954 got RemoteProtocolError twice in a row; stopped. No edit finished.
