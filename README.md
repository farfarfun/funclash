# FunClash

v3 沿用 1.2.0 原生界面，在 Android、Windows、macOS 和 Linux 上管理本机代理与远程设备。

**[下载正式版](https://github.com/farfarfun/funclash/releases/latest)** · [开发工作区](https://github.com/farfarfun/funclash-dev) · [反馈问题](https://github.com/farfarfun/funclash/issues) · [鸿蒙版隐私政策](https://farfarfun.github.io/funclash/privacy.html)

## 快速开始

- HarmonyOS 支持远程管理。带本机 VPN 的 ARM64 版本可在导入订阅后申请系统授权。正式 HAP 使用 AppGallery 发布签名，手机安装需通过华为测试邀请或应用市场。
- Android 默认提供 ARM64。首次启动代理时请确认 VPN 授权。
- Windows x64 解压 ZIP 后运行 `FunClash.exe`。Linux 解压对应架构的 tar.gz 后运行 `./FunClash`。保留完整目录。
- macOS 默认提供 Apple Silicon，打开 DMG 后将应用拖到「应用程序」。应用使用临时签名，尚未公证。
- v3.0.17 之后，Intel Mac、Android ARMv7 和 Android x86_64 仅按需构建。旧版安装包仍可在对应版本页下载。
- 从「配置」导入订阅并选择节点。在「工具 → 远程面板」添加可信主机的管理链接。请勿公开链接或截图。

升级前请备份配置。v2 服务保存的订阅不会自动转入原生配置库。使用 [v2.4.0](https://github.com/farfarfun/funclash/releases/tag/v2.4.0) 的无桌面 Linux 服务时，请继续使用该版本的服务程序。

## 验证下载

从 v3.0.17 起，发布工作流为每批安装包生成 GitHub 来源证明。安装 GitHub CLI 并登录后运行以下命令，将文件名换成下载的安装包。

```sh
gh attestation verify FunClash-3.0.17-windows-native-x64.zip --repo farfarfun/funclash --signer-workflow farfarfun/funclash/.github/workflows/publish.yaml
```

该证明核对文件摘要和发布工作流身份。Windows 证书信任和 Apple 公证状态需单独检查。

## 项目与许可

本仓库负责产品组装和正式下载。开发入口在 [funclash-dev](https://github.com/farfarfun/funclash-dev)，前端、服务与命令行分别维护在 [funclash-client](https://github.com/farfarfun/funclash-client)、[funclash-api](https://github.com/farfarfun/funclash-api) 和 [funclash-cli](https://github.com/farfarfun/funclash-cli)。FunRoute 为私有内核。

本仓库的自有代码采用 [MIT](LICENSE)，第三方组件遵循各自的许可。

Mac、Android 和网页使用 farfarfun 设计的 FunClash 品牌图标。品牌图形与第三方素材保留各自权利。
