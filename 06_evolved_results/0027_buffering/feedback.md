# Feedback for iteration 27 (0027_buffering, cluster buffering)

```
vs champion:
REJECT  score=-0.00227
  nangate45/gcd      WNS -0.0218 -> -0.0218 ns  TNS -0.338 -> -0.338 ns  score +0.00000
  nangate45/aes      WNS -0.0222 -> -0.0316 ns  TNS -0.942 -> -1.356 ns  score -0.00906
  nangate45/ibex     WNS -0.0552 -> -0.0552 ns  TNS -24.601 -> -24.601 ns  score +0.00000
  nangate45/jpeg     WNS -0.0853 -> -0.0853 ns  TNS -30.156 -> -30.156 ns  score +0.00000
  ! nangate45/aes: WNS worse than reference by 1.28% of the period (limit 0.50%)
  ! nangate45/aes: regresses -0.00906 vs reference (limit -0.0005); trade-offs that win on one design and lose on another tend not to generalise
  ! score -0.00227 below required gain +0.00030

vs baseline:
ACCEPT  score=+0.00239
  nangate45/gcd      WNS -0.0234 -> -0.0218 ns  TNS -0.475 -> -0.338 ns  score +0.00438
  nangate45/aes      WNS -0.0258 -> -0.0316 ns  TNS -1.141 -> -1.356 ns  score -0.00550
  nangate45/ibex     WNS -0.0794 -> -0.0552 ns  TNS -65.665 -> -24.601 ns  score +0.00969
  nangate45/jpeg     WNS -0.0866 -> -0.0853 ns  TNS -32.403 -> -30.156 ns  score +0.00101
```

I wrote `feedback.md` in the `0027_buffering` results directory. It ends with the JSON block, with `buffering` as the recommended cluster and `high_fanout` as the dominant cause.

- **Outcome:** 0027 is rejected against the champion (score -0.00227, needs +0.00030). Against the baseline it is accepted (+0.00239), but that gain comes from the champion, not from this change. gcd, ibex and jpeg are identical to the champion. Only aes changed, and it got worse: WNS went from -0.0222 to -0.0316 ns and TNS from -0.942 to -1.356 ns.
- **Hypothesis:** The buffer trees did not do what was predicted. The ibex 943-fanout `AND2_X1@_26153_` net is still unbuffered, with the same slew and the same -0.0552 ns WNS. The report doesn't say whether the tree was never built or was rolled back.
- **Rollback guard:** The per-round rollback should keep the final result at least as good as the champion, but aes ended worse. The report doesn't show why. My guess is that the per-round check uses a different STA than the final one, or that the recovery re-run takes a different path than the champion's.
- **aes regressions:** The three worst regressions are on `sa23_sr[0]`, `[4]` and `[6]`, which share the `XOR2_X2@_13069_` driver. My explanation is that the selection rule picks nets where every sink is critical, so a tree there adds a stage without shielding anything. I didn't check this against the netlist.
- **Recommendations:**
  1. Log why the ibex tree isn't committed, then relax the +50 ps guard for drivers with fanout above about 200.
  2. Restrict trees to fanout of about 64 or more, and re-check the final STA before accepting.
  3. Upsize the 943-fanout driver after buffering.
  4. Keep the recovery re-run away from positive-slack endpoints.
- **Don't try again:** Trees on nets with fanout under about 20 where every sink has near-identical slack.

Section 3 also notes that the jpeg worst paths are limited by logic depth through the HA_X1/FA_X1 chain. Buffering and sizing can't fix that.
