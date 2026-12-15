# handoff-data — 真机提取数据存放说明

把从 Y900 真机提取的文件按下面结构放入本目录。

## 目录结构

```
handoff-data/
├── core/
│   ├── stock.dtb        ← /sys/firmware/fdt（必需，坐实 handoff）
│   ├── cmdline.txt      ← /proc/cmdline（必需，取 bootargs token）
│   ├── iomem.txt        ← /proc/iomem（必需，取 Kernel code/data 地址）
│   ├── compatible.txt   ← /proc/device-tree/compatible
│   ├── model.txt        ← /proc/device-tree/model
│   ├── bootconfig.txt
│   ├── getprop.txt
│   ├── byname.txt       ← 分区节点，dd boot.img 时用
│   └── hw_nodes.txt
└── fw/                  ← 固件/校准（后续 bring-up 按需，先不传大文件）
    ├── _vendor_etc_acdbdata/
    ├── _vendor_etc_camera/
    ├── _vendor_etc_wifi/
    └── _vendor_firmware/
```

## 当前状态

用户已在平板 `/sdcard/y900-survey/` 提取成功，并已把 `y900-survey.tar.gz`
上传到本机；`core/*` 已解压到本目录的 `core/`，`fw/` 保留在工作区 `y900-survey/fw/`。
handoff 三要素已用 `core/stock.dtb` 坐实，三组 `devices/handoff/test` 全部通过，
详见 `RESOLVED_HANDOFF.md` 与 `HANDOFF_TEST_RESULTS.txt`。

## 上传方式

用户把 `y900-core.tar.gz`（只含 core，几十 KB）拖进对话即可。
若只有整包 `y900-survey.tar.gz`（约 500MB+），可只传 core 部分：
```bash
tar xzf y900-survey.tar.gz y900-survey/core
cd y900-survey && tar czf y900-core.tar.gz core
```

## 文件用途速查

| 文件 | 用在哪一步 |
|---|---|
| `stock.dtb` | `scripts/parse-stock-dtb.sh` → 填 fdt-handoff 的 compatible/model |
| `cmdline.txt` | 取 stock-bootargs token |
| `iomem.txt` | `devices/handoff/test` 的 KERNEL_START / KERNEL_END 参数 |
| `byname.txt` | 找 boot/init_boot 分区节点，dd 出 stock 镜像供打包 |
| `fw/*` | 后续触控/笔/Wi-Fi/蓝牙/音频 bring-up，按 HARDWARE_MATRIX.md 点名取用 |
