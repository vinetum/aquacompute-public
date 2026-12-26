# Research directions

The [current model](MODEL_SPEC.md) compares three greedy policies on deterministic synthetic inputs. The following are open questions, not shipped features or release commitments.

| Question | Evidence a future study would need |
| --- | --- |
| How sensitive is a conclusion to workload choice? | A prespecified seed set, dispersion estimates, service parity by run and negative results alongside positive ones. |
| Would a queue or a different baseline change the ranking? | Comparable constraints, explicit waiting time, feasibility tests and transparent comparisons against the current online policies. |
| How do assumptions about cooling and electricity affect results? | Licensed, timestamped sources, consistent units and geographical boundaries, missing-data handling and uncertainty estimates. Regional data alone cannot establish facility-level impacts. |
| Can the model handle larger workloads? | Measured compute, memory and response budgets with correctness checks before changing the public cap. |

See the [reference list](SOURCES.md) for potential data sources. Water stress, withdrawals, consumption and recirculated flow describe different quantities. Any extension should retain the offline synthetic experiment as a reproducible control.
