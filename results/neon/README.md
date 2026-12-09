# Gemini 4 Neon as the editing model (stopped, 2026-12-04)

launch.sh (boxsil, Flash one-shot starts, 00101787 then 00051954, one process). No edit finished: every call got
429 (rate limit / quota) on the global endpoint; 00101787 failed after 8 retries, 00051954 was stopped. A one-word
test call needed 6 retries (3.5 min). Needs a higher Vertex quota for gemini-4-neon before a retry.
