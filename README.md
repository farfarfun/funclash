# FunClash

在 Mac 和 Android 上使用本机代理，或用手机、桌面应用和浏览器管理多台 Mac、Linux 服务器及 NAS。

**[选择版本并下载](https://github.com/farfarfun/funclash/releases/latest)** · [使用说明](https://github.com/farfarfun/funclash-dev#产品组合) · [反馈问题](https://github.com/farfarfun/funclash/issues)

## 快速开始

- **Mac** 打开一体版，导入订阅并启动。将需要代理的应用或系统代理指向 `127.0.0.1:7890`。需要远程控制时，在「工具 → 设备管理」中打开局域网管理并选择本机内网地址。
- **Linux** 在解压目录运行 `./funclash-cli lan 192.168.1.20`，将示例地址替换为本机内网 IPv4。在服务器上私下读取 `funclash-data/panel.link` 并用浏览器打开。
- **Android** 选择本机服务并完成 VPN 授权，或在「设备管理」中点加号添加多台主机的管理链接。远程管理无需启动本机 VPN。

为每台控制端创建独立管理链接，丢失后在「已授权设备」中单独撤销。请在可信网络内使用，首次访问前核对自签名证书的 SHA-256 指纹，避免公开分享链接和截图。

## 项目与许可

本仓库负责产品组装和正式下载。开发入口在 [funclash-dev](https://github.com/farfarfun/funclash-dev)，前端、服务与命令行分别维护在 [funclash-client](https://github.com/farfarfun/funclash-client)、[funclash-api](https://github.com/farfarfun/funclash-api) 和 [funclash-cli](https://github.com/farfarfun/funclash-cli)。FunRoute 为私有内核。

本仓库的自有代码采用 [MIT](LICENSE)，第三方组件遵循各自的许可。

Mac、Android 和网页使用 farfarfun 设计的 FunClash 品牌图标。品牌图形与第三方素材保留各自权利。
