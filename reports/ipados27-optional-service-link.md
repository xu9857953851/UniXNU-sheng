# iPadOS 27 optional-service link fix

The 24A446 build failed its final kernel link with six unresolved external-display and ALS HID symbols. The builder compiles these services only for macOS, while shared board consumers retain weak imports. An arm64e static kernel link requires concrete definitions.

LegacyDisplaySupport27.c already provides non-macOS adapters for this situation. The install branch adds an unavailable allocator, zero status data, an inactive ALS HID status and no-op optional callbacks under the existing !XNU_TARGET_OS_OSX guard. The native panel and the direct ALS backlight controller retain their existing code. This does not qualify external displays or ALS HID for iPadOS.

The workflow checks the exported symbols, unavailable-service behavior and exclusion from a macOS compilation before the full build. Hardware boot remains unverified until installation.

## 中文

24A446 内核链接时，公共板级代码引用了仅在 macOS 构建中编译的外接显示与 ALS HID 服务。安装分支在已有的非 macOS 兼容层中补齐不可用状态与空回调，保持内屏和直接背光控制的实现。构建前检查符号、返回行为以及 macOS 编译不导出这些兼容接口；尚不声明 iPadOS 真机功能已通过。
