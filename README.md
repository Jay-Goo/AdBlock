# AdBlock

移动端 DNS 广告拦截规则，覆盖红果短剧、番茄小说、抖音、小红书和高德等 App 使用的部分广告、统计和埋点域名。

## 规则订阅

| 用途 | 订阅地址 |
| --- | --- |
| 主地址 | <https://fastly.jsdelivr.net/gh/Jay-Goo/AdBlock@main/dist/adguard-dns-full.txt> |
| 备选一 | <https://gcore.jsdelivr.net/gh/Jay-Goo/AdBlock@main/dist/adguard-dns-full.txt> |
| 备选二 | <https://testingcf.jsdelivr.net/gh/Jay-Goo/AdBlock@main/dist/adguard-dns-full.txt> |



## 手机怎么导入

### Android · BlockAds

BlockAds 免费开源，无需 root。在 GitHub 最新版本的 **Assets** 里下载 APK。[GitHub 下载](https://github.com/pass-with-high-score/blockads-android/releases/latest)

1. 打开 BlockAds，进入「过滤器」，点「添加过滤列表」（Add Filter List）。
2. 名称可填「国内 App 广告拦截」，URL 粘贴上面的 jsDelivr 地址。保存并启用列表。
3. 回到首页开启保护，按提示允许本地 VPN 连接。回到过滤列表确认规则已加载。

### iPhone / iPad

要拦截红果短剧、番茄小说等独立 App 内的广告，需开启系统级 DNS 过滤。下列两种方案任选其一。广告和正片共用域名时，DNS 规则无法单独屏蔽广告。

#### Just an AdBlocker（开源，自行签名安装）

App 本身免费。按项目提供的方式启用系统级 DNS 过滤，需要一台装有 **Xcode 26 或更高版本**的 Mac、**iOS 或 iPadOS 26 或更高版本**的设备，以及**付费 Apple Developer 账号**。[项目安装说明](https://github.com/AlmoutasemNabil/just-an-adblocker#build-it-yourself)

1. 下载项目源码，用 Xcode 打开 `ios/IBlocker.xcodeproj`。
2. 按项目说明在 `ios/Config/Signing.xcconfig` 中填写自己的开发团队 ID（`DEVELOPMENT_TEAM`）和唯一的包名前缀（`BUNDLE_ID_PREFIX`）。
3. 连接 iPhone 或 iPad，在 Xcode 选择 **IBlocker** 和已连接的设备，点 **Run** 安装。
4. 在手机上打开 App，进入 **Filter Lists → ＋**，填写名称并粘贴上面的 jsDelivr 订阅地址，点 **Add**。列表会先尝试下载，添加后可以在这一项下查看加载的规则数。
5. 回到首页点 **Enable protection**，按系统提示允许添加 VPN 配置。打开目标 App 后，在 **Log** 中查看广告域名是否被拦截。

手动更新时，在 **Filter Lists** 右上角点刷新按钮（**Update now**）。后台会尝试自动更新。如果上次更新时间已超过 24 小时，重新打开 App 也会触发检查。

#### AdGuard Pro（App Store 付费下载）

[App Store 下载](https://apps.apple.com/us/app/adguard-pro-adblock/id1126386264)

1. 打开 AdGuard Pro，进入 **保护 → DNS 保护**，开启 DNS 保护并允许添加 VPN 配置。
2. 在 **DNS 实现**中选择 **AdGuard**，再进入 **DNS 过滤 → DNS 过滤器 → 添加过滤器**。
3. 粘贴上面的 jsDelivr 订阅地址，点 **下一步 → 添加**，确认新过滤器已启用。
4. 打开目标 App 后，在 AdGuard Pro 的活动记录中查看对应 DNS 请求是否被拦截。[官方导入说明](https://adguard.com/kb/zh-CN/adguard-for-ios/solving-problems/system-wide-filtering/)

手动更新时，在 AdGuard Pro 首页点右上角的 **更新过滤器**。自动更新由 App 在后台检查，iOS 的后台调度可能延迟更新。需要立即拉取时，可以打开 App 手动刷新。[AdGuard 更新说明](https://adguard.com/en/support/adguard_for_ios/doesnt_block_ads/in_safari.html)

## 规则更新
- **GitFlow自动更新**：工作流发布并启用后，每 6 小时检查一次，有变化才提交。当前可用的上游订阅由上游工作流每天同步。[上游同步工作流](https://github.com/abclq/home-dns-adblock/actions/workflows/sync-upstream.yml)

- *手动更新*：下载项目后运行脚本generate_rules.py
