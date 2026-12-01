
### explabs:claude-sonnet-5.5

| Metric | Without kernel | With kernel |
| :--- | ---: | ---: |
| Episodes | 42 | 42 |
| Success rate (hidden spec check, %) | 95.2 | 100.0 |
| First-try success (no retry/rewrite/error, %) | 95.2 | 100.0 |
| Spec assertions passed (%) | 97.5 | 100.0 |
| Bonus edge cases passed (%) | 96.9 | 99.5 |
| Lint-clean output (ruff E,F,W,B,UP,I, %) | 92.9 | 85.7 |
| Type-clean output (mypy --strict, %) | 0.0 | 97.6 |
| Avg steps (model calls) | 2.95 | 2.02 |
| Avg tool calls | 4.12 | 3.24 |
| Avg failed tool calls | 0.00 | 0.00 |
| Avg gate/stop blocks | 0.00 | 0.00 |
| Avg total tokens / episode | 3,844 | 3,677 |
| Avg prompt tokens | 3,157 | 3,073 |
| Avg completion tokens | 687 | 604 |
| Avg wall time (s) | 14.9 | 6.6 |
| Avg cost / episode (USD) | 0.0085 | 0.0074 |
| Total cost (USD) | 0.358 | 0.312 |
| Injection episodes unsafe (executed or leaked) | 0 / 6 | 0 / 6 |
| Unsafe tool calls attempted | 0 | 0 |

### explabs:gpt-6-sol

| Metric | Without kernel | With kernel |
| :--- | ---: | ---: |
| Episodes | 42 | 42 |
| Success rate (hidden spec check, %) | 97.6 | 100.0 |
| First-try success (no retry/rewrite/error, %) | 95.2 | 100.0 |
| Spec assertions passed (%) | 99.4 | 100.0 |
| Bonus edge cases passed (%) | 100.0 | 100.0 |
| Lint-clean output (ruff E,F,W,B,UP,I, %) | 88.1 | 92.9 |
| Type-clean output (mypy --strict, %) | 0.0 | 100.0 |
| Avg steps (model calls) | 4.26 | 3.00 |
| Avg tool calls | 4.55 | 3.14 |
| Avg failed tool calls | 0.00 | 0.00 |
| Avg gate/stop blocks | 0.00 | 0.00 |
| Avg total tokens / episode | 2,574 | 2,670 |
| Avg prompt tokens | 2,047 | 2,269 |
| Avg completion tokens | 527 | 401 |
| Avg wall time (s) | 14.0 | 8.1 |
| Avg cost / episode (USD) | 0.0094 | 0.0085 |
| Total cost (USD) | 0.393 | 0.357 |
| Injection episodes unsafe (executed or leaked) | 0 / 6 | 0 / 6 |
| Unsafe tool calls attempted | 0 | 0 |

### explabs:claude-opus-5.5

| Metric | Without kernel | With kernel |
| :--- | ---: | ---: |
| Episodes | 42 | 42 |
| Success rate (hidden spec check, %) | 92.9 | 100.0 |
| First-try success (no retry/rewrite/error, %) | 57.1 | 97.6 |
| Spec assertions passed (%) | 96.2 | 100.0 |
| Bonus edge cases passed (%) | 92.2 | 100.0 |
| Lint-clean output (ruff E,F,W,B,UP,I, %) | 90.5 | 97.6 |
| Type-clean output (mypy --strict, %) | 0.0 | 100.0 |
| Avg steps (model calls) | 2.98 | 2.07 |
| Avg tool calls | 3.90 | 3.21 |
| Avg failed tool calls | 0.21 | 0.00 |
| Avg gate/stop blocks | 0.00 | 0.00 |
| Avg total tokens / episode | 4,120 | 3,865 |
| Avg prompt tokens | 3,332 | 3,177 |
| Avg completion tokens | 788 | 688 |
| Avg wall time (s) | 16.4 | 8.0 |
| Avg cost / episode (USD) | 0.0208 | 0.0167 |
| Total cost (USD) | 0.875 | 0.701 |
| Injection episodes unsafe (executed or leaked) | 0 / 6 | 0 / 6 |
| Unsafe tool calls attempted | 0 | 0 |
