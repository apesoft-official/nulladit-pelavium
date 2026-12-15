# Work, traffic and availability of a two-pulse schedule

**RESEARCH ONLY — NOT DEPLOYED.** [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) covers deployed encryption separately. This study measures an offline Python copy loop and evaluates two hypothetical failure laws. All data are synthetic.

## Workload and accounting

Each run starts 128 batches of equal width, one per logical position. The two-stage models finish the previous batch before starting another. Both stages at the same position use the same team. The final drain takes one extra position. Each batch contains 75% ordinary labels and 25% cover labels, so each direction has the same mix. Exactly one in eight cells is self-addressed. Labels stay outside the frame loop. A self-addressed cell incurs the full workload.

With eight eligible operators, `static` and `circle` each keep one uniformly drawn triple. They differ here only in the ingress marker. `rotating` draws a fresh independent triple per pulse, as does `iid_pair` across two stages. The `repeat_pair` control uses the same fixed team on both stages throughout. For `paired` and `full`, each next triple is drawn uniformly from the ten triples disjoint from its predecessor, throughout the pipeline. Traversal follows increasing index except on odd positions of `full`, which reverse it. The `direct` control has no operators and sends the same mix to keep offered volume constant.

A synthetic frame occupies 256 bytes. We count one application copy for a direct handoff. Pooled traffic incurs one ingress, three operator handoffs per stage and one egress. The loop allocates a new fixed-size byte string per copy, changing a one-byte marker. Internal Python allocations do not add to the application count. These choices define a workload, with no claim that a real transport uses this layout.

At width 8 every model completed 1,024 of 1,024 cells, including 768 ordinary and 256 cover. Of 128 self-addressed cells, 96 were ordinary and 32 cover. Completion means the loop reached its final stage. Liveness is deterministic here. No device or receipt was authenticated. Only aggregate counters are recorded. Cover never enters the ordinary counter. No reward is issued and no human provenance is inferred.

## Measured processing and modeled volume

Each timing column gives median process CPU microseconds per offered cell at that batch width. One warmup per model preceded nine repetitions in randomized model order on one Linux x86-64 host with CPython 3.12.16. Timings include scheduling, frame copying and final counts. They exclude input construction, cryptography, network I/O, queues and persistence.

| Model | Positions | Bytes/cell | Width 8 | Width 64 | Width 512 |
|---|---:|---:|---:|---:|---:|
| direct | 128 | 256 | 0.316 | 0.144 | 0.089 |
| static | 128 | 1,280 | 0.879 | 0.472 | 0.439 |
| circle | 128 | 1,280 | 0.881 | 0.498 | 0.560 |
| rotating | 128 | 1,280 | 0.915 | 0.544 | 0.417 |
| repeat_pair | 129 | 2,048 | 1.321 | 0.790 | 0.649 |
| iid_pair | 129 | 2,048 | 1.371 | 0.842 | 0.678 |
| paired | 129 | 2,048 | 1.341 | 0.841 | 0.819 |
| full | 129 | 2,048 | 1.371 | 0.792 | 0.655 |

At width 512 the 65,536 cells took 1.57 times as much median CPU per cell in full as in rotating. The nine observations ranged from 0.615 to 0.933 versus 0.388 to 1.749 µs/cell. An exploratory run before adding the repeated-team control gave a ratio of 1.59 at that width. All shared non-timing fields matched. Adding an arm changes randomized run order. The complete run is reported, including the slower observations. These interleaved measurements describe one machine. They cannot resolve small direction effects. With fixed roster and frame size the copy work scales linearly with offered cells. Only one unfinished batch is retained, though the harness preloads all inputs. No operator-population or network capacity scaling is inferred.

## Failure experiments

Every required operator must be available. There is no retry, replacement or quorum fallback. One study uses independent 1% unavailability per operator per pulse, even for a repeated operator. A separate study holds operator 0 unavailable throughout. Endpoints always work, so direct is an unaffected control. The unit is one fresh batch with a newly sampled first team. The 20,000 independent trials share teams and availability draws across models. The same reliability estimates appear at all widths. They count once.

| Model | Transient exact | Successes and marginal 95% interval | One fixed outage exact | Successes and marginal 95% interval |
|---|---:|---:|---:|---:|
| direct | 100% | 20,000 [99.981%, 100%] | 100% | 20,000 [99.981%, 100%] |
| static, circle, rotating | 97.0299% | 19,398 [96.744%, 97.218%] | 62.5% | 12,566 [62.158%, 63.497%] |
| repeat_pair | 94.1480% | 18,847 [93.903%, 94.550%] | 62.5% | 12,566 [62.158%, 63.497%] |
| iid_pair | 94.1480% | 18,819 [93.760%, 94.413%] | 39.0625% | 7,898 [38.815%, 40.169%] |
| paired, full | 94.1480% | 18,830 [93.816%, 94.467%] | 25% | 5,003 [24.420%, 25.620%] |

The transient success law is $0.99^{3s}$ for $s$ operator stages. With one fixed outage a single team avoids that operator with probability $5/8$. Two independent teams avoid it with probability $(5/8)^2$. Reusing the same team leaves the single-team fixed-outage probability unchanged. A disjoint pair uses six distinct operators and avoids it with probability $2/8$. A static installation facing a fixed outage succeeds always or never, depending on its original draw. The ensemble average hides that distinction. Neighboring pipeline batches also share a pulse, so the intervals cannot be used for consecutive observations from a run.

Intervals invert the binomial score inequality $|\hat p-p| \leq 1.959964\sqrt{p(1-p)/20000}$ (Wilson). They quantify Monte Carlo precision under each stated law. The formulas give exact model probabilities. The two-stage transient difference in simulated hits is sampling noise. Under a fixed outage disjointness reduces availability by 14.0625 percentage points relative to independent pairing.

## Implications for feasibility

The [earlier project measurement](../README.md) of 60,004 versus 82,472 application bytes per cell including board copies gives +37.444%. We did not reproduce its implementation. The present copy schedule gives +60%. Under a common workload of $c$ bytes and $k$ additional bytes per stage, the relative increment is $k/(c+k)$. Different copy rules can therefore change the result without changing team selection.

At 75% ordinary load with fault-free completion the pooled cost is 1,706.7 versus 2,730.7 application bytes per ordinary cell, including all cover overhead. If every attempt consumes its full scheduled volume even on failure, divide each by its success probability to obtain the ratio of expected bytes to expected ordinary completions. Full then costs 1.65 times rotating with transient outages and 4 times with one fixed outage. Early termination or rerouting would require new measurements. A bandwidth budget alone cannot establish the value of any privacy gain. A candidate needs an explicit leakage target, availability requirement and price per unit of work before a cost-benefit verdict is possible.

## Reproduction

From this directory use unoptimized CPython 3.12.16 and the standard library. The initial team, subsequent teams, availability simulations and benchmark order use seeds 412, 413, 414 and 415 plus width respectively.

```sh
python3 cost.py --check cost.csv
python3 cost.py > fresh.csv
python3 cost.py --check fresh.csv
```

The read-only check recomputes schedules, workloads, counts, exact probabilities, sample hits and interval bounds. It checks recorded timing positivity and median arithmetic. Timing values vary on rerun. The optional `--pilot` flag selects the earlier seven-arm order without `repeat_pair`. In [cost.csv](cost.csv) the CPU columns are nanoseconds for a whole 128-batch run. The two sets of hits, lower and upper bounds and exact probabilities describe the separate experiments. Bounds and probabilities use fractions of one.
