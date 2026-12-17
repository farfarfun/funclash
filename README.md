# FunClash

在 Mac 和 Android 上使用本机代理，或用手机、桌面应用和浏览器管理多台 Mac、Linux 服务器及 NAS。

**[下载最新版本](https://github.com/farfarfun/funclash/releases/latest)** · [全部版本](https://github.com/farfarfun/funclash/releases) · [使用说明](https://github.com/farfarfun/funclash-dev#产品组合) · [反馈问题](https://github.com/farfarfun/funclash/issues)

## 选择安装包

在发布页的 Assets 中按文件名选择。首次使用 2.0 请重新导入订阅地址。

| 设备 | 推荐下载 | 可选版本 |
| --- | --- | --- |
| Apple Silicon Mac | `macos-arm64.zip`，含本机服务和网页面板 | `macos-lite` 可后装面板，`macos-controller` 只管理远端 |
| Android 8 及以上 ARM64 | `android-arm64.apk`，支持 VPN 和远程管理 | `android-controller` 无 VPN 权限 |
| Linux 服务器或 NAS | `FunClash-…-linux-x64.tar.gz` 或 `linux-arm64.tar.gz`，含网页面板 | `funclash-cli-…` 只含服务，可后装面板 |
| 独立网页面板 | `panel.zip` | 解压到服务的 `web/` 目录再重启 |

下载后请用同一发布页的 `SHA256SUMS` 校验文件。Android APK 使用项目发布证书签名。Mac 版本使用临时签名，尚未通过 Apple 公证，系统可能会阻止首次打开。

## 快速开始

- **Mac** 打开一体版，导入订阅并启动。将需要代理的应用或系统代理指向 `127.0.0.1:7890`。需要远程控制时，打开局域网管理并选择本机内网地址。
- **Linux** 在解压目录运行 `./funclash-cli lan 192.168.1.20`，将示例地址替换为本机内网 IPv4。在服务器上私下读取 `funclash-data/panel.link` 并用浏览器打开。
- **Android** 选择本机服务并完成 VPN 授权，或点「连接设备」添加多台主机的管理链接。远程管理无需启动本机 VPN。

管理链接具有管理员权限。请在可信网络内使用，首次访问前核对自签名证书的 SHA-256 指纹，避免公开分享链接和截图。

## 项目与许可

本仓库负责产品组装和正式下载。开发入口在 [funclash-dev](https://github.com/farfarfun/funclash-dev)，前端、服务与命令行分别维护在 [funclash-client](https://github.com/farfarfun/funclash-client)、[funclash-api](https://github.com/farfarfun/funclash-api) 和 [funclash-cli](https://github.com/farfarfun/funclash-cli)。FunRoute 为私有内核。

本仓库的自有代码采用 [MIT](LICENSE)，历史版本与第三方组件按各自许可授权。
