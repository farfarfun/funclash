# Changelog

## v1.0.29 (2026-12-05)

**Features**

- **panel** Change default remote panel port to 8818 (371eb45)

## v1.0.28 (2026-12-05)

**Bug Fixes**

- **core,panel** Avoid lazily initializing panelHost inside updateConfig (5361033)

## v1.0.27 (2026-12-05)

**Bug Fixes**

- **core,panel** Keep LAN panel reachable when TUN is enabled (9ad431b)

## v1.0.26 (2026-12-01)

**Bug Fixes**

- **ci,android** Drop NDK local-cache and pin NDK env vars to r28c (fea4cfb)

## v1.0.25 (2026-11-30)

**Bug Fixes**

- **ci,build** Run command -v via sh on Linux and pass macos_arch via user_defines (50c4e13)

## v1.0.24 (2026-11-30)

Internal improvements only.

## v1.0.23 (2026-11-30)

**Features**

- **icons** Update app icons across Android, macOS, Windows, Linux, and Web to the bottom-right glowing CLASH brand layout (f306052)

## v1.0.22 (2026-11-30)

**Features**

- **icons** Refresh app icons across Android, macOS, Windows, Linux, and Web using the gradient brand icon style (41dcde2)

## v1.0.21 (2026-11-26)

**Features**

- **ui** Show the service start/stop control globally in the desktop sidebar footer and across all mobile navigation tabs (edab352)

## v1.0.20 (2026-11-22)

**Features**

- **core** Update mihomo core to v1.19.34 with upstream security, routing, and protocol fixes (7e46d59)

## v1.0.19 (2026-11-21)

**Performance**

- **core,panel,ui** Improve proxy list, dashboard, event queue, and remote panel performance (0018562)

## v1.0.18 (2026-11-19)

**Bug Fixes**

- **android** Keep hidden apps in routing lists and refresh VPN app names when packages change (500578d)
- **panel** Report settings save failures, end file operations after a disconnect, and prevent duplicate profile IDs (1c942c8)
- **backup** Back up required local files, restore imported icon sets, and reduce memory use during WebDAV transfers (8330825)

**Performance**

- **core** Make the dashboard connection count cheaper to refresh (6338efa)

## v1.0.17 (2026-11-10)

**Bug Fixes**

- **linux** Restore Linux builds with current Ayatana AppIndicator headers (130b906)

## v1.0.16 (2026-11-10)

**Bug Fixes**

- **android** Sign Android releases with a fixed certificate and reject key changes (3cd7589)

## v1.0.15 (2026-11-07)

**Features**

- **profiles** Add provider website links to subscriptions, link the FunClash package page, and preserve newer edits during refresh. (ceb6cfc)

## v1.0.14 (2026-10-26)

**Features**

- **theme** Refine desktop and web colors with neutral surfaces, clearer status text, and softer chart fills (1af3a90)

## v1.0.13 (2026-10-25)

**Performance**

- **packaging** Reduce Windows and Linux DEB downloads with stronger compression while preserving all offline features (6701929)

## v1.0.12 (2026-10-24)

**Performance**

- **panel** Reduce Web panel and desktop downloads while preserving offline panel access and native geographic databases (cd2df0b)

## v1.0.11 (2026-10-24)

**Bug Fixes**

- **ci** Restore release builds for headless Linux and the bundled Web panel (fb5806f)

## v1.0.10 (2026-10-24)

**Features**

- **linux** Run FunClash on headless Linux with bundled Web assets and panel/LAN access enabled on first installation (5aaf95a)

## v1.0.9 (2026-10-24)

**Bug Fixes**

- **panel** Fix web panel start/stop, configuration and refresh; update stale panel assets and cached logos after desktop upgrades (80806cc)

## v1.0.8 (2026-10-23)

**Bug Fixes**

- **panel,icons** Fix remote panel profile loading, remove its PRE banner, and enlarge and unify app icons. The web panel now requires current Chrome or Edge. (24025f4)

## v1.0.7 (2026-10-23)

**Bug Fixes**

- **panel** Fix the remote panel opening to a blank screen (fcecac3)

## v1.0.6 (2026-10-19)

**Bug Fixes**

- **panel** Fix the remote panel opening as a blank page (6efa130)

**Performance**

- **connection** Smoother connections list on devices with many connections (9fc21a5)
- **proxies** Faster proxy list sorting and delay display on large profiles (2db8cbb)

## v1.0.5 (2026-10-17)

Internal improvements only.

## v1.0.4 (2026-10-17)

**Features**

- **docs** The README now shows the real interface, refreshed on every release (b810c33)
- **remote** The remote panel can now change settings and open profile files (59b16e4)

## v1.0.3 (2026-10-16)

**Features**

- **remote** The remote panel can now read and write the desktop's data (b1100f0)

## v1.0.2 (2026-10-16)

**Features**

- **ui** A new app icon (a751b61)
- **remote** Turning on the remote panel now installs it for you (7bfb6af)

## v1.0.1 (2026-10-16)

**Features**

- **remote** Remote panel: open the desktop app from a browser on your network (bcf1176)

## v1.0.0 (2026-10-15)

**Breaking Changes**

- Rename the binaries, services and sockets to FunClash (b90568f)
- **android** Move the app to com.farfarfun.funclash (70ab975)
- Rename the Dart package to funclash (47dd568)
- **changelog** Reset the changelog to a funclash baseline (2930f61)

**Bug Fixes**

- **site** Look the Debian package up under the name it ships as (e1526f2)

<!-- changelog:frozen -->
<!-- Nothing is kept below: the releases before funclash 1.0.0 belong to the project this one was renamed from. -->

