# Feedback for iteration 26 (0026_sizing, cluster sizing)

```
vs champion:
REJECT  score=-0.00219
  nangate45/gcd      WNS -0.0218 -> -0.0219 ns  TNS -0.338 -> -0.368 ns  score -0.00037
  nangate45/aes      WNS -0.0222 -> -0.0265 ns  TNS -0.942 -> -0.919 ns  score -0.00415
  nangate45/ibex     WNS -0.0552 -> -0.0660 ns  TNS -24.601 -> -21.946 ns  score -0.00377
  nangate45/jpeg     WNS -0.0853 -> -0.0860 ns  TNS -30.156 -> -30.419 ns  score -0.00048
  ! nangate45/aes: WNS worse than reference by 0.59% of the period (limit 0.50%)
  ! nangate45/ibex: WNS worse than reference by 0.55% of the period (limit 0.50%)
  ! nangate45/aes: regresses -0.00415 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
  ! score -0.00219 below required gain +0.00030

vs baseline:
ACCEPT  score=+0.00247
  nangate45/gcd      WNS -0.0234 -> -0.0219 ns  TNS -0.475 -> -0.368 ns  score +0.00401
  nangate45/aes      WNS -0.0258 -> -0.0265 ns  TNS -1.141 -> -0.919 ns  score -0.00058
  nangate45/ibex     WNS -0.0794 -> -0.0660 ns  TNS -65.665 -> -21.946 ns  score +0.00592
  nangate45/jpeg     WNS -0.0866 -> -0.0860 ns  TNS -32.403 -> -30.419 ns  score +0.00052
```

I wrote `feedback.md` in the `0026_sizing` results directory. I didn't open the source, logs or repo files, so everything in it comes from the numbers in your prompt, including the cause attributions. The closing JSON block (recommended cluster, lesson, good and bad changes, files to revisit and avoid) is at the end of the file.

**Outcome:** 0026_sizing is rejected against the champion, with a score of -0.00219 against a required +0.00030. It only looks accepted against baseline (+0.00247), and that gain is the champion's, not this candidate's.

| design | WNS change vs champion | TNS change vs champion |
|---|---|---|
| gcd | -0.1 ps | worse by 0.03 ns |
| aes | -4.3 ps | better by 0.02 ns |
| ibex | -10.8 ps | better by 2.65 ns |
| jpeg | -0.7 ps | worse by 0.26 ns |

The aes and ibex WNS losses are what tripped the 0.50%-of-period limits.

**Did the hypothesis work:** No.
- **jpeg:** The critical HA_X1/S chains are unchanged, and that was the main target.
- **aes:** WNS got worse, and the worst paths now run through complex S-box gates, not FA chains.
- **ibex:** The worst endpoints sit behind a 943-fanout net that pin permutation can't affect.
- **Likely mechanism:** Small swaps upstream change which upsizes the final champion recovery accepts. That costs several ps of WNS later, even where TNS improves.

**Caveat on the regressions:** The "vs reference" path diffs in your prompt match baseline numbers, not champion numbers. For example, ibex `rf_reg[982]` is -0.0784 there, against a baseline WNS of -0.0794 and a champion WNS of -0.0552. So the regression section can't tie the champion-relative losses to specific endpoints.

**Recommendation:** Switch to the buffering cluster, aimed at fanout trees instead of extra buffers on critical nets. In ranked order:
1. A fanout tree on nets above about 100 sinks, such as ibex `_26153_`, run before the champion recovery.
2. Isolating launch-flop Q nets like jpeg `ddin[8]`.
3. Splitting the load on HA/FA outputs that feed fanout 12–50.
4. If pin permutation is revisited, run it last and revert any swap that worsens whole-design WNS.

**Don't repeat:** A pin-permutation sweep before final recovery.
