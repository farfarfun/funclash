# FunClash assembly

Assembly files for the [FunClash workspace](https://github.com/farfarfun/funclash-dev). The [Flutter client](https://github.com/farfarfun/funclash-client) and [Rust service](https://github.com/farfarfun/funclash-api) are independent sibling repositories. Run assembly in the workspace Actions jobs with pinned component revisions.

| Profile | Contents |
| --- | --- |
| `macos` | Flutter app, managed CLI and Web panel |
| `macos-lite` | Flutter app and managed CLI, with optional external panel directory |
| `macos-controller` | Flutter app for remote management |
| `android` | Flutter app, VPN permission adapter and the Rust API hosted by Android VpnService |
| `android-controller` | Flutter app with no VPN component |
| Linux | CLI and Web panel together, CLI alone, or a separately installable panel |

`native.sh` assembles a new platform template in the runner's temporary directory. The Android manifest and channel adapter attach the VPN host from the API repository. Mac entitlements allow network access by the app and its managed child. macOS bundles use ad hoc signing. The Android release job signs the APKs in a separate job and checks the certificate fingerprint. `linux.sh` combines independently built server and panel artifacts.

This assembly tree is MIT licensed. Earlier releases retain their original terms.
