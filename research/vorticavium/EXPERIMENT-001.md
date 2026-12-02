# VORTICAVIUM — Refresh scheduling experiment 01

2026-12-01 · Experimental simulation, not deployed encryption.

## Scientific inspiration

Ping Gao, Daniel Louis Jafferis and Aron C. Wall, “Traversable wormholes via a double trace deformation,” JHEP 2017, 151, published 28 December 2017, https://doi.org/10.1007/JHEP12(2017)151. Their theoretical model makes a bridge traversable through a boundary interaction and gravitational backreaction without permitting a causality violation. The analogy here is an interaction-dependent passage with bounded opportunities for transit. It does not establish a physical wormhole, exponential key growth, or a security theorem.

Trevor Perrin, Moxie Marlinspike and Rolfe Schmidt, The Double Ratchet Algorithm, revision 4, 4 November 2025, https://signal.org/docs/specifications/doubleratchet/ (sections 2, 5 and 8). Symmetric state evolution alone cannot recover from disclosure of the current chain key. Recovery requires sufficient fresh secret input; sparse refresh and dropped-message behavior matter. The experiment assumes fresh authenticated secrets rather than simulating KEM or actual ratchet security.

## Experiment

Compare three schedules over 64 discrete slots with eight successful refresh opportunities in each loss-free policy. Fixed refresh slots: 7,15,23,31,39,47,55,63. Accelerating: 15,27,37,45,51,56,60,63. Workload-adaptive (offline known workload quantiles): 9,13,22,36,40,44,48,63. Synthetic workload is four units per slot in [8,16) and [36,48), one elsewhere. Enumerate all 64 possible release times after a transient state disclosure, before the slot's refresh and payload. Exposure ends at the first subsequent successful independent secret refresh or at closure; closure is not healing. Also omit the fourth scheduled refresh for each policy, assuming traffic continues on old state. No malicious active endpoint, actual cryptography, networking or measured resource cost.

| Policy | Mean exposure slots | Worst | First 16 mean | Last 16 mean | Mean exposed units | Missing fourth mean slots |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | 3.500 | 7 | 3.500 | 3.500 | 6.969 | 4.500 |
| Accelerating | 4.578 | 15 | 7.500 | 1.562 | 10.391 | 5.328 |
| Workload-adaptive | 4.703 | 14 | 4.125 | 6.562 | 6.391 | 5.578 |

Ten simulation assertions passed locally; 64 release positions per schedule, including no-loss and missing-refresh scenarios. Source blob SHA-1 15f99efb3e09b7631f616f700534821ebe382ed4 was verified against the committed private experiment. No private implementation source, personal information or credentials are published here.

## Interpretation

Acceleration reduced late mean exposure about 55.4% against fixed, but increased the overall mean about 30.8% and the worst window from 7 to 15 slots. Workload adaptation reduced mean exposed units relative to fixed in this synthetic workload, but worsened time exposure. These results do not prove any security property. Equal event counts are a cost proxy only; actual CPU, bandwidth, entropy, memory, throughput and synchronization are not measured. All events may be lost, and the model then predicts no recovery before closure. Passive captured ciphertext is not protected by speed alone.

Next: test an accelerating schedule with a strict maximum early refresh gap, multiple workload distributions, authenticated refresh acknowledgements and loss/reordering, then benchmark real reviewed hybrid primitives with equal resource budgets. Persist single-use authorization in a separate isolated fixture. No production promotion, release claims, contracts or deployed-source changes.
