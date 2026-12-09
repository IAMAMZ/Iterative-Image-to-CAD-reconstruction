# Gemini 4 Carbon as the editing model (stopped, 2026-12-04)

Boxsil loop, same Flash one-shot starts as results/boxsil. Only 2 Carbon edits finished (00101787):
one-shot 0.489 -> round 1 0.922 (kept; Flash's best in 6 rounds here was 0.728 with boxsil, 0.938 with the depth box),
round 2 0.918 (rejected). Then every call failed:
- launch.sh: 504 timeouts at the 8-minute call limit (Carbon writes ~60 tokens/s; the 32,768 output cap takes ~8.5 min).
  vlm.py deadline raised to 900 s.
- launch2.sh: RemoteProtocolError (server dropped the connection) and 429 (rate limit / capacity) on every call for
  28 minutes, on the global endpoint. Stopped. Retry later, one part at a time.
- launch3.sh (same, one part at a time, later the same day): the first call on 00051954 got RemoteProtocolError twice in a row; stopped. No edit finished.
- launch4/5 (64k cap, 30-min calls): 00051954 rounds 1-2 kept (aln 0.363 -> 0.780 -> 0.891), round 3 failed (3 cut-off attempts at the 32k cap, ~$1.4), stopped in round 4 (429s). Round 2 cost ~$3.3 (5 calls, 3 cut off with no answer).
- launch6 (no retries, --repairs 0, 64k cap): both parts ended on their first call with 429 RESOURCE_EXHAUSTED (not billed).
