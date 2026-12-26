# iPadOS 27 reboot reference-count repair

The installation based on sheng v1.0.0, UniXNU 6a8a3639 and build 24A446 reached a touch-responsive desktop with the original combined input device and two delayed Home reports. The subsequent photo reports vnode_rele_ext with usecount -ve (4294967295), v_type=8 and v_tag=0. Addresses read from that photo and resolved using native symbols from the same Actions run identify APFS, dounmount, unmount_callback, reboot_kernel, reboot and unix_syscall. The stack establishes a reboot/unmount failure. It does not establish that the power-button test or the autoreset timer initiated that reboot.

This branch backports the unchanged shared rootvnode-union-refcount.patch from UniXNU 4a9aab78c1f42c1819ad8e994da7743e4ad1e14a. It takes one missing original-root use reference before the SystemOS union mount and releases it if mount fails. The existing negative-reference panic remains enabled. The fix is kept in the device series only as a compatibility backport while the consuming core stays pinned.

Local git apply --check and apply pass against the selected XNU revision and available core/OS/device kern_exec patches. SoC/component directories are absent from that local snapshot, so the complete CI preparation and build still have to qualify the full tree. Device reboot qualification remains pending.

The upgrade build requires the exact installed Data seed, checks the regenerated root hash-table objects against the installed image, and emits a boot-only update record. It does not initialize Data or rebuild userdata. The ordinary image includes the two delayed Home events tested on hardware, and has no autoreset or data-reset parameter. Repeated lock/wake behavior remains a separate hardware check.

## 中文

照片显示 vnode_rele_ext 引用计数下溢。使用同次构建的原生内核符号核对后，栈包含 APFS、dounmount、unmount_callback、reboot_kernel、reboot 和 unix_syscall，确认崩溃发生在重启卸载流程，尚不能据此确定是哪种请求触发重启。

安装分支引入上游原样的 rootvnode-union-refcount 修复，在 SystemOS 联合挂载前补齐根节点引用，并在挂载失败时配对释放，保留原有异常校验。本地已通过可用补丁序列的应用检查，仍需完整 CI 和真机重启验证。

本次升级必须使用已安装的 Data seed，重新生成的根卷哈希表必须与现有 userdata 对象一致，随后只提供启动镜像更新。常规镜像保留经测试有效的两次延迟 Home 输入，不包含定时重启或重置 Data 参数；锁屏唤醒仍需另行验证。
