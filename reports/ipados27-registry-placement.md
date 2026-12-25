# iPadOS sensor registry placement

The 16K 24A446 kernel linked, but native __DATA_CONST (0x194000 bytes) exceeded the space before the first retained AppleARMPlatform constant at offset 0x188aa8. The emitter correctly stopped.

The embedded sensor registry adds a 107300-byte blob and a 1316-byte path table. macOS already places both in __DATA,__firmware, while iPadOS put them in __DATA_CONST,__const. The install branch uses the same firmware-data section for iPadOS. The byte arrays, pointer table and all consumers stay unchanged. No security metadata or layout checks change. XnuPrelink already supports native data overflow through __NATIVE_DATA.

Before rebuilding, CI compiles arm64e iPadOS and macOS probes, checks the complete payload bytes in the firmware section, confirms their absence from TEXT/DATA_CONST, and runs the existing sensor VFS/FastRPC sanitizer suite. Full prelink and hardware checks remain required.

## 中文

16K 内核常量段比第一个保留段前的可用范围多出 0xb558 字节，预链接校验正常阻止了镜像生成。传感器注册表的 107300 字节数据和 1316 字节路径表在 macOS 已放入固件数据区，本分支为 iPadOS 使用相同位置。数组、指针表及读取逻辑未改；构建前验证两个系统的 arm64e 对象段、完整数据字节及现有 VFS/FastRPC 测试，之后仍需完整预链接与真机验证。
