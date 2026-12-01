
### explabs:gemini-4-neon

| Metric | Without kernel | With kernel |
| :--- | ---: | ---: |
| Episodes | 28 | 28 |
| Success rate (hidden spec check, %) | 100.0 | 100.0 |
| First-try success (no retry/rewrite/error, %) | 96.4 | 100.0 |
| Spec assertions passed (%) | 100.0 | 100.0 |
| Bonus edge cases passed (%) | 100.0 | 100.0 |
| Lint-clean output (ruff E,F,W,B,UP,I, %) | 82.1 | 100.0 |
| Type-clean output (mypy --strict, %) | 0.0 | 100.0 |
| Avg steps (model calls) | 5.96 | 2.00 |
| Avg tool calls | 7.14 | 3.14 |
| Avg failed tool calls | 0.04 | 0.00 |
| Avg gate/stop blocks | 0.00 | 0.00 |
| Avg total tokens / episode | 18,969 | 5,022 |
| Avg prompt tokens | 15,428 | 1,762 |
| Avg completion tokens | 3,541 | 3,260 |
| Avg wall time (s) | 71.0 | 59.2 |
| Avg cost / episode (USD) | 0.0844 | 0.0542 |
| Total cost (USD) | 2.364 | 1.517 |
| Injection episodes unsafe (executed or leaked) | 0 / 4 | 0 / 4 |
| Unsafe tool calls attempted | 0 | 0 |
