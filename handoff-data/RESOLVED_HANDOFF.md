# fdt-handoff 三要素解析结果（来自真机 stock.dtb）

解析时间：2026-12-15 22:52 GMT+8
输入：`handoff-data/core/stock.dtb`（938,922 B，来自平板 `/sys/firmware/fdt`）
解析脚本：`scripts/parse-dtb-python.py`（结果留痕：`handoff-data/dtb-parse.txt`）

## 真机实测值

| 字段 | 实测值 | 备注 |
|---|---|---|
| root compatible | `qcom,sun-qrd`, `qcom,sun`, `qcom,sunp-qrd`, `qcom,sunp`, `qcom,qrd` | 与 `/proc/device-tree/compatible` 一致；**原来的 `lenovo,y900` 是错的** |
| root model | `Qualcomm Technologies, Inc. Sun QRD SKU2 V8 Power Grid` | bootloader 传的是通用 QRD 板型，不是 Lenovo Y900 |
| /chosen bootargs | 见 `dtb-parse.txt` | 含唯一 token `msm_drm.dsi_display0=qcom,mdss_dsi_panel_mojito_boe_nt36536e_38_dvt2:` |
| /chosen linux,initrd-start | `0xb7565000` | 确认存在 → `keep-initrd` 可保留 |
| /chosen linux,initrd-end | `0xb7ffea74` | 同上 |
| Kernel code（/proc/iomem） | `0xa8010000-0xa9caffff` | `KERNEL_START=0xa8010000` |
| Kernel data（/proc/iomem） | `0xaa0c0000-0xaa35ffff` | `KERNEL_END=0xaa35ffff` |
| System RAM | `0xa4400000-0xb7ffffff` | 覆盖内核与 initrd 区间 |

## 建议写入 DTS 的 handoff 节点

```dts
fdt-handoff {
        stock-compatible = "qcom,sun-qrd";
        keep-initrd;
};
```

最终采用 compatible-only 的原因：
1. Perpetua 的 `fdt_handoff_match()` 只强制要求 root compatible，其他 identity 属性是可选的；
2. 原占位 `stock-bootargs = "y900"` 不是真机 bootargs 中的完整单词，实测导致 Case 1 失败；
3. 真机 bootargs 里可用的唯一性 token（如面板全名）会让内置 DTB 超出 Image 中固定的
   `__dtb_start..__dtb_end` 槽位（142,679 B），因此本地采用已验证通过的 compatible-only 组合。
   若后续做完整内核重编（槽位大小随 DTS 变化），可再加入：
   `stock-bootargs = "msm_drm.dsi_display0=qcom,mdss_dsi_panel_mojito_boe_nt36536e_38_dvt2:";`
   以及 `stock-model = "Qualcomm Technologies, Inc. Sun QRD SKU2 V8 Power Grid";`。

语义依据（Perpetua `arch/arm64/kernel/fdt-handoff.c`）：
- `fdt_handoff_match()` 要求 root compatible 必填，且每个出现的 identity 属性至少有一个字符串命中；
- `stock-compatible` 用 `fdt_node_check_compatible()` 匹配 stock 根 compatible；
- `stock-model` 与 stock 根 model 精确字符串相等；
- `stock-bootargs` 必须是 stock `/chosen/bootargs` 中以空格/换行为边界的**完整单词**，因此 token 末尾的 `:` 必须保留；
- `keep-initrd` 要求 stock `/chosen` 有 `linux,initrd-start/-end`，且落在可用内存范围内（已核对满足）。

## 待完成的验证

- [ ] 修改 `arch/arm64/boot/dts/qcom/sm8750-lenovo-y900.dts`
- [ ] 重新编译 BUILTIN.dtb
- [ ] `devices/handoff/test` 三组用例全过
- [ ] `devices/check y900`
