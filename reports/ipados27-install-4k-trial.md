# iPadOS 27 installation: 4K profile trial

The 16K native kernel links, but prelink validation rejects native __DATA_CONST at 0xfffffff007de4000..0xfffffff007f78000 because it overlaps a retained segment. The 16K image was not installed.

The next build selects the existing sheng_ipados27_4k_defconfig with the sibling 16K profile's -Os compiler flags. It retains the existing 4K hash-cache option. Policy preparation and artifact names use the effective configuration. The workflow retains native, reference and original Mach-O inputs plus segment metadata after packaging, including on failure. Layout and import regression checks remain enabled. This trial does not establish hardware compatibility.

## 中文

16K 内核链接通过，预链接因常量段与保留段重叠而停止，未刷机。下一次构建采用项目已有 4K 配置及其 16K 配置中的体积优化参数，保留 4K 校验缓存选项。根卷准备与产物命名跟随配置，并保存预链接输入供复现。布局及导入回归校验保持开启，尚待构建和真机验证。
