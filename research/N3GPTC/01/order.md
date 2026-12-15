# Does direction matter when operations do not commute?

Exploratory supplement to [study 01](PROTOCOL.md) · **RESEARCH ONLY — NOT DEPLOYED.** [NODSEL](https://github.com/apesoft-official/nulladit-deployed-open-source-encryption-logic) tracks the separate deployed encryption reference.

Reversing the second traversal leaves mean leakage unchanged in this local model. It changes the best guess on some individual schedules. A separate result concerns which relationships benefit. At the same mean leakage of 2.25 bits, the distinguishability of two particular origins ranges from 0.25 to 1 across visible groups. A value of 1 means perfect distinction.

## Alternative mechanism and controls

Keep the [study plan](PROTOCOL.md) population, unit, ordinary and cover counts, and observation boundary. Start each cell in its sender's numbered slot. Give operator i the edge from slot i to slot i+1 modulo eight. A visible operator leaves positions unchanged. Every other operator independently swaps the two slots with probability one half, irrespective of content or self-addressing. This hypothetical mechanism couples operator position to slot position. It replaces the primary uniform shuffle for this experiment alone.

For each public schedule S the observer sees the final recipient vector. Let X be the sender to recipient 0 and Y the final slot of that cell. Conditional on X, S and Y the seven other labels are still uniformly ordered because their original order was uniform and the applied permutation is independent of that order. Thus Y is sufficient given S. Write K(y,x) for the probability of Y=y given X=x and S. Start K at identity. Each fair swap replaces two adjacent rows by their mean. Rows and columns each sum to one, so the posterior on X given Y=y is row y. Use base-two entropy.

* Leakage in bits equals 3 minus mean row entropy.
* Guess success equals the mean of the row maxima.
* TV equals half the sum of absolute differences between columns 0 and 1. These represent a self-addressed and an externally addressed origin for the same ordinary target.

Average each quantity over schedules, since S is observed and independent of X. Uniform entry and either initial direction give 56 × 3 × 2 = 336 single schedules. Each of 560 ordered disjoint pairs has three entry choices per team and two initial directions, for 10,080 paired comparisons per visible group. Keep both entry operators and the first direction fixed within each comparison. Reverse only the second traversal. The two initial directions have equal weight, as when sampling the parity of a recurring alternating sequence. These are single-batch expectations.

## Proposition and proof

With k hidden swaps attempted on distinct edges of a proper subset of the ring, leakage is exactly 3 − k/4 bits for **every** ordering. An attempted fair swap counts even when its private coin leaves positions intact.

The used edges form a forest. Each new edge joins two components whose endpoint posterior rows have disjoint origin supports, since no cell can have crossed between these components. The entropy of the half-and-half mixture of two distributions with disjoint supports equals one bit plus the mean of their entropies. Replacing the two rows with that mixture adds two bits to the sum of row entropies. Dividing by eight and iterating proves the claim. It need not hold for repeated edges or a closed cycle.

## Exhaustive results

All equalities between same-direction and opposite-direction means were checked using integer counts. No sampling intervals apply. Paired columns below report the common mean for both directions. Group digits are operator labels.

| Visible group | Single MI | Paired MI | Paired TV | Paired guess | Reversal lowered / raised TV | Lowered / raised guess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 2.250 | 1.500 | 0.458333 | 0.458333 | 120 / 120 | 768 / 768 |
| 0123 | 2.625 | 2.250 | 1.000000 | 0.710565 | 0 / 0 | 336 / 336 |
| 1234 | 2.625 | 2.250 | 0.383929 | 0.710565 | 180 / 180 | 336 / 336 |
| 0246 | 2.625 | 2.250 | 1.000000 | 0.625000 | 0 / 0 | 0 / 0 |
| 1357 | 2.625 | 2.250 | 0.250000 | 0.625000 | 0 / 0 | 0 / 0 |

The same mean ties hold for all 70 four-member visible groups. For the TV comparison, if edge 0 is visible, the distance between origins 0 and 1 along the remaining path is seven. Six attempted edges cannot join them. Even the full two-pulse model then leaves this pair perfectly distinguishable.

Order can still matter within a draw. Applying hidden edges 0 then 1 makes the two initial columns identical. With edges 1 then 0, TV is one half. The mean null depends on the tested schedule distribution. It gives no guarantee about biased entry points, repeated observations, or a different physical process.

## Reproduce

Run in this directory with unoptimized Python 3.10 or newer and the standard library.

```sh
python3 order.py > fresh-order.csv
cmp order.csv fresh-order.csv
```

[order.csv](order.csv) retains all 71 group settings. The first row uses a dash for the empty group. The suffixes single, same and opposite identify the three schedule laws. Lower and higher count comparisons relative to the same-direction schedule. Remaining comparisons are ties. [order.py](order.py) integrates the local coins exactly in units of 1/64 and rounds only the displayed averages.
