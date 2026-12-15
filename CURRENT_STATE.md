# CURRENT STATE — 精确状态快照

快照时间：2026-12-15 22:41 GMT+8

## 已完成 ✅

| 项 | 详情 |
|---|---|
| 完整克隆 `linux-perpetua@perpetua/v7.3` | Linux 7.3.7，2.1GB，位于沙箱 `/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1d96-8943f9a61000/lp-full` |
| fork 分支 | `y900-port`，8 个文件改动，已导出为 `y900-port.patch` |
| 面板驱动移植 | `panel-novatek-nt36536.c` 加入 `lenovo,y900-boe-nt36536e`，patch 干净套用 |
| 背光驱动移植 | `ktz8866.c` 加入 `ktz,ktz8869a/b` 双背光，patch 干净套用 |
| 设备树 | `sm8750-lenovo-y900.dts`（269 行）+ regulator dtsi（489 行） |
| binding 补齐 | 面板 + 背光 binding 加入新 compatible |
| 设备配置 | `devices/y900/device` + `kernel.config`，关键选项全生效 |
| devices/config | 合并 5 个 fragment 成功（defconfig/mobile/qcom/sm8750/y900） |
| 设备树编译 | `sm8750-lenovo-y900.dtb` 140KB |
| 完整内核编译 | **BUILD_EXIT=0**，Image 41MB，949 模块，耗时约 19 分钟 |
| 内置 DTB 确认 | Image 中搜到字符串 `Lenovo Y900 (TB522FU)` |
| 真机数据提取 | 用户已成功提取 stock.dtb（916.92KB）、cmdline、iomem、compatible、model、byname（均非零） |

## 未完成 / 阻塞 ⚠️

| 项 | 状态 | 阻塞原因 |
|---|---|---|
| fdt-handoff 三要素坐实 | ⚠️ 占位符 | 真机 stock.dtb 已提取但**尚未上传到工作区**，无法解析 |
| `devices/handoff/test` | ❌ 未跑 | 依赖上一项 |
| `devices/check y900` | ❌ 未跑 | dt-schema 校验未做 |
| boot.img 打包 | ❌ 未做 | 依赖 handoff 坐实 + 真机 stock boot.img |
| 真机刷测 | ❌ 未做 | 依赖 boot.img |
| 触控/笔/Wi-Fi/蓝牙/音频/充电 bring-up | ❌ 未做 | 分阶段工程，显示+存储优先 |

## 已提取但未上传的真机数据（在用户设备上）

位于平板 `/sdcard/y900-survey/`：

```
core/
├── stock.dtb        916.92KB  ✅ 关键
├── cmdline.txt      912B      ✅
├── iomem.txt        15.30KB   ✅
├── compatible.txt   558B      ✅
├── model.txt        55B       ✅
├── getprop.txt      81.04KB   ✅
├── byname.txt       17.00KB   ✅
├── bootconfig.txt   2.01KB    ✅
└── hw_nodes.txt     0B        ⚠️ 不影响主线
fw/
├── _vendor_etc_acdbdata  432.39MB
├── _vendor_etc_camera    332B
├── _vendor_etc_wifi      139.45KB
└── _vendor_firmware      65.02MB
```

用户已打包为 `/sdcard/y900-survey.tar.gz`，但只发了截图，压缩包本体未上传。

## 沙箱产物路径

```
/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1d96-8943f9a61000/
├── lp-full/                          # fork 源码（分支 y900-port）
├── build-y900/                       # 构建输出
│   ├── arch/arm64/boot/Image         # 41MB
│   └── arch/arm64/boot/dts/qcom/sm8750-lenovo-y900.dtb
├── build-y900.log                    # 完整编译日志，BUILD_EXIT=0
├── patch_0540ff77.diff               # reference 面板驱动原始 patch
├── patch_1d991ad9.diff               # reference 背光驱动原始 patch
├── y900-regulators.dtsi              # 导出的 regulator
└── y900_dts_full.txt                 # 导出的原始 DTS
```

已经复制到交付目录 `/workspace/y900-perpetua-port/`：
`Image-y900-7.3.7`、`sm8750-lenovo-y900.dtb`、`y900-port.patch`、`build-summary.txt`。

## 下一步的精确输入需求

1. **必须**：`core/stock.dtb`（916KB）——坐实 handoff 三要素；
2. **必须**：`core/iomem.txt`——取 Kernel code/data 物理地址给 `devices/handoff/test`；
3. **打包时需要**：真机 stock `boot.img` + `init_boot.img`（从 `byname.txt` 找节点 dd 出来）；
4. **后续 bring-up 时按需**：`fw/` 里的具体固件（acdbdata/firmware/wifi）。
