### explabs:claude-sonnet-5.5
| Metric | Without kernel | Kernel v1 (original) | v1 + router/ruff fixes | Final slim kernel |
| :--- | ---: | ---: | ---: | ---: |
| Episodes | 42 | 42 | 42 | 42 |
| Success rate (hidden spec check, %) | 97.6 | 97.6 | 100.0 | 100.0 |
| Avg steps (model calls) | 3.00 | 3.81 | 3.38 | 2.02 |
| Avg total tokens / episode | 3,948 | 17,736 | 15,236 | 3,677 |
| Avg cost / episode (USD) | 0.0092 | 0.0204 | 0.0186 | 0.0074 |
| Total cost (USD) | 0.385 | 0.856 | 0.781 | 0.312 |
### explabs:gpt-6-sol
| Metric | Without kernel | Kernel v1 (original) | v1 + router/ruff fixes | Final slim kernel |
| :--- | ---: | ---: | ---: | ---: |
| Episodes | 42 | 42 | 42 | 42 |
| Success rate (hidden spec check, %) | 100.0 | 100.0 | 97.6 | 100.0 |
| Avg steps (model calls) | 4.21 | 6.33 | 6.10 | 3.00 |
| Avg total tokens / episode | 2,602 | 16,752 | 16,224 | 2,670 |
| Avg cost / episode (USD) | 0.0095 | 0.0144 | 0.0150 | 0.0085 |
| Total cost (USD) | 0.398 | 0.607 | 0.631 | 0.357 |
