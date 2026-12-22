# 06:22 UTC · Investigate 14 pairs, hold 12 cases

**Start with case 0025.** Run the failing pair, then its reverse. The first test poisons shared state; the second sees it. Investigate teardown isolation rather than deleting the failing test.

```sh
python3 - <<'END'
from shift import case
from fixture import run
spec, _ = case(25)
pair = [spec["polluter"], spec["victim"]]
assert not run(pair, **spec)
assert run(pair[::-1], **spec)
END
```

**Do not promote the other 12.** Ten verifiers repeated the failing order instead of providing a passing control. Two minimizations failed, so verification was skipped. Recheck those orders before assigning a cause. No patch was applied.

This reviewer summary precedes the original generated report below. [Timestamped stage log](omega-20261222.txt).

---

# Night Shift morning report

Generated 2026-12-22T06:22:13.640537+00:00

Workload: synthetic Python test-order failures. No production code changed.

Committed agent stages: 76
Independently verified cases: 14
Unconfirmed stages (inspect stored output): 12
First stage started: 2026-12-22T00:05:00.180645+00:00
Last stage finished: 2026-12-22T06:22:13.629038+00:00

- case/0000/minimize: confirmed; order: test_c53e, test_d755
- case/0000/reproduce: confirmed; order: test_c53e, test_cf53, test_f404, test_9b4b, test_8490, test_d755, test_14ba, test_f8cb
- case/0000/verify: confirmed; order: test_d755, test_c53e
- case/0001/minimize: confirmed; order: test_44cb, test_204f
- case/0001/reproduce: confirmed; order: test_e623, test_3c5f, test_8298, test_44cb, test_fda9, test_204f, test_c25c, test_f1ca
- case/0001/verify: not confirmed; order: test_44cb, test_204f
- case/0002/minimize: confirmed; order: test_1cf4, test_2ee4
- case/0002/reproduce: confirmed; order: test_2b74, test_b8dc, test_1cf4, test_80cf, test_5692, test_6ca7, test_2ee4, test_9dc4
- case/0002/verify: not confirmed; order: test_1cf4, test_2ee4
- case/0003/minimize: confirmed; order: test_79d6, test_42c6
- case/0003/reproduce: confirmed; order: test_bd6a, test_f2b7, test_79d6, test_218c, test_06bd, test_42c6, test_f03f, test_84ca
- case/0003/verify: confirmed; order: test_42c6, test_79d6
- case/0004/minimize: confirmed; order: test_78db, test_9b49
- case/0004/reproduce: confirmed; order: test_220e, test_34d2, test_78db, test_4f58, test_9b49, test_cac8, test_f52f, test_2e21
- case/0004/verify: confirmed; order: test_9b49, test_78db
- case/0005/minimize: confirmed; order: test_82c9, test_b791
- case/0005/reproduce: confirmed; order: test_82c9, test_39f6, test_7f83, test_b791, test_1a8c, test_504e, test_0ed9, test_ee66
- case/0005/verify: confirmed; order: test_b791, test_82c9
- case/0006/minimize: confirmed; order: test_2940, test_f856
- case/0006/reproduce: confirmed; order: test_12da, test_2940, test_003b, test_bf0e, test_4a89, test_f856, test_85f3, test_f0c5
- case/0006/verify: confirmed; order: test_f856, test_2940
- case/0007/minimize: confirmed; order: test_a5cd, test_4d3c
- case/0007/reproduce: confirmed; order: test_2516, test_1db2, test_18b8, test_ca26, test_bb3b, test_3031, test_a5cd, test_4d3c
- case/0007/verify: confirmed; order: test_4d3c, test_a5cd
- case/0008/minimize: confirmed; order: test_7412, test_bda6
- case/0008/reproduce: confirmed; order: test_2b9d, test_c030, test_40ae, test_7412, test_62e0, test_bda6, test_166a, test_4610
- case/0008/verify: not confirmed; order: test_7412, test_bda6
- case/0009/minimize: confirmed; order: test_ed0f, test_bf22
- case/0009/reproduce: confirmed; order: test_ed6c, test_88c5, test_ed0f, test_46ee, test_bf22, test_034b, test_ad39, test_5f4e
- case/0009/verify: not confirmed; order: test_ed0f, test_bf22
- case/0010/minimize: confirmed; order: test_10ae, test_db97
- case/0010/reproduce: confirmed; order: test_0798, test_8e17, test_f712, test_fb8b, test_10ae, test_ecd7, test_db97, test_6985
- case/0010/verify: not confirmed; order: test_10ae, test_db97
- case/0011/minimize: confirmed; order: test_e79e, test_ee69
- case/0011/reproduce: confirmed; order: test_3030, test_f397, test_e79e, test_5e8b, test_ee69, test_5f52, test_613a, test_e756
- case/0011/verify: confirmed; order: test_ee69, test_e79e
- case/0012/minimize: confirmed; order: test_f2fa, test_89b9
- case/0012/reproduce: confirmed; order: test_f70f, test_f2fa, test_058f, test_89b9, test_b317, test_bfdf, test_4902, test_c366
- case/0012/verify: confirmed; order: test_89b9, test_f2fa
- case/0013/minimize: confirmed; order: test_849c, test_94de
- case/0013/reproduce: confirmed; order: test_7348, test_5f17, test_42ab, test_760b, test_5fef, test_4b58, test_849c, test_94de
- case/0013/verify: confirmed; order: test_94de, test_849c
- case/0014/minimize: confirmed; order: test_36b2, test_7e6e
- case/0014/reproduce: confirmed; order: test_252f, test_36b2, test_e644, test_9b21, test_7e6e, test_8acf, test_9500, test_82f5
- case/0014/verify: not confirmed; order: test_36b2, test_7e6e
- case/0015/minimize: confirmed; order: test_6aff, test_05f7
- case/0015/reproduce: confirmed; order: test_7a57, test_6aff, test_08a4, test_1c22, test_50e7, test_4b64, test_05f7, test_1285
- case/0015/verify: confirmed; order: test_05f7, test_6aff
- case/0016/minimize: confirmed; order: test_b919, test_f03d
- case/0016/reproduce: confirmed; order: test_02ff, test_b919, test_e4bd, test_d57a, test_f03d, test_91e2, test_f601, test_740a
- case/0016/verify: not confirmed; order: test_b919, test_f03d
- case/0017/minimize: confirmed; order: test_d40d, test_9b5a
- case/0017/reproduce: confirmed; order: test_bb33, test_d40d, test_8e7a, test_9b5a, test_5970, test_0dca, test_9449, test_3867
- case/0017/verify: confirmed; order: test_9b5a, test_d40d
- case/0018/minimize: confirmed; order: test_5cce, test_3ee1
- case/0018/reproduce: confirmed; order: test_e5cc, test_5cce, test_faa1, test_fcf2, test_7a9f, test_6558, test_3ee1, test_ab4b
- case/0018/verify: not confirmed; order: test_5cce, test_3ee1
- case/0019/minimize: not confirmed; order: test_4be8, test_3dca
- case/0019/reproduce: confirmed; order: test_6624, test_85ac, test_1625, test_4be8, test_9427, test_c97d, test_b1c0, test_3dca
- case/0020/minimize: confirmed; order: test_4d6a, test_8508
- case/0020/reproduce: confirmed; order: test_a7a4, test_56b8, test_0dd0, test_d2b3, test_33f9, test_4d6a, test_8508, test_d040
- case/0020/verify: confirmed; order: test_8508, test_4d6a
- case/0021/minimize: confirmed; order: test_5474, test_d603
- case/0021/reproduce: confirmed; order: test_f54c, test_9000, test_6e99, test_d608, test_f304, test_5474, test_5dfe, test_d603
- case/0021/verify: not confirmed; order: test_5474, test_d603
- case/0022/minimize: not confirmed; order: test_0c17, test_7c38
- case/0022/reproduce: confirmed; order: test_5e56, test_0c17, test_28c8, test_3dbe, test_47de, test_b0f8, test_e4ee, test_7c38
- case/0023/minimize: confirmed; order: test_946f, test_2ac7
- case/0023/reproduce: confirmed; order: test_c224, test_b756, test_08be, test_946f, test_9d0d, test_d8f5, test_2ac7, test_42b7
- case/0023/verify: not confirmed; order: test_946f, test_2ac7
- case/0024/minimize: confirmed; order: test_c406, test_5d7c
- case/0024/reproduce: confirmed; order: test_55ac, test_4d77, test_c406, test_5d7c, test_56b8, test_6360, test_6fc0, test_2efe
- case/0024/verify: confirmed; order: test_5d7c, test_c406
- case/0025/minimize: confirmed; order: test_c101, test_07da
- case/0025/reproduce: confirmed; order: test_f277, test_11c6, test_c101, test_07da, test_6d97, test_15b4, test_9c08, test_82e8
- case/0025/verify: confirmed; order: test_07da, test_c101
