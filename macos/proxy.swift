import Foundation
import Security
import SystemConfiguration

typealias Settings = [String: Any]

func stop(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(1)
}

let switches = ["HTTPEnable", "HTTPSEnable", "SOCKSEnable", "ProxyAutoConfigEnable", "ProxyAutoDiscoveryEnable"]
let local: Settings = [
    "HTTPEnable": 1, "HTTPProxy": "127.0.0.1", "HTTPPort": 7890,
    "HTTPSEnable": 1, "HTTPSProxy": "127.0.0.1", "HTTPSPort": 7890,
]

func updated(_ settings: Settings) -> Settings? {
    guard !switches.contains(where: { (settings[$0] as? NSNumber)?.boolValue == true }) else { return nil }
    return settings.merging(local) { _, value in value }
}

func restore(_ settings: Settings, previous: Settings) -> Settings? {
    guard let expected = updated(previous), (expected as NSDictionary).isEqual(to: settings) else { return nil }
    return previous
}

func main() throws {
    let args = Array(CommandLine.arguments.dropFirst())
    if args == ["--self-test"] {
        let original: Settings = ["HTTPEnable": 0, "ExceptionsList": ["localhost"]]
        let installed = updated(original)!
        precondition(updated(installed) == nil)
        precondition(updated(["ProxyAutoConfigEnable": 1]) == nil)
        precondition(restore(installed, previous: original) != nil)
        var external = installed
        external["HTTPPort"] = 8888
        precondition(restore(external, previous: original) == nil)
        return
    }
    let enabling = args.count == 2 && args.first == "on"
    guard enabling || args == ["off"] else { stop("Usage: funclash-proxy on Wi-Fi | off") }
    let folder = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent(".config/funclash")
    let journal = folder.appendingPathComponent("mac-proxy.plist")
    var authorization: AuthorizationRef?
    guard AuthorizationCreate(nil, nil, [], &authorization) == errAuthorizationSuccess,
          let auth = authorization else { stop("Authorization unavailable") }
    defer { AuthorizationFree(auth, []) }
    guard let prefs = SCPreferencesCreateWithAuthorization(nil, "FunClash" as CFString, nil, auth),
          SCPreferencesLock(prefs, false) else { stop("Network settings locked") }
    defer { SCPreferencesUnlock(prefs) }
    guard let set = SCNetworkSetCopyCurrent(prefs),
          let services = SCNetworkSetCopyServices(set) as? [SCNetworkService] else { stop("No network services") }
    let saved = NSDictionary(contentsOf: journal)
    if enabling && FileManager.default.fileExists(atPath: journal.path) {
        stop("Run off first. Recovery file: " + journal.path)
    }
    let matches = services.filter { service in
        if enabling { return SCNetworkServiceGetName(service) as String? == args[1] }
        return SCNetworkServiceGetServiceID(service) as String? == saved?["id"] as? String
    }
    guard matches.count == 1, let service = matches.first,
          let id = SCNetworkServiceGetServiceID(service) as String?,
          let proxy = SCNetworkServiceCopyProtocol(service, kSCNetworkProtocolTypeProxies),
          SCNetworkProtocolGetEnabled(proxy) else { stop("Select one enabled network service") }
    let current = SCNetworkProtocolGetConfiguration(proxy) as? Settings ?? [:]
    let next: Settings
    if enabling {
        guard let config = updated(current) else { stop("An existing proxy or PAC is active") }
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true,
                                                attributes: [.posixPermissions: 0o700])
        let record: Settings = ["id": id, "previous": current]
        let bytes = try PropertyListSerialization.data(fromPropertyList: record, format: .binary, options: 0)
        try bytes.write(to: journal, options: .withoutOverwriting)
        next = config
    } else {
        guard let before = saved?["previous"] as? Settings else { stop("Missing recovery file") }
        if (current as NSDictionary).isEqual(to: before) {
            try FileManager.default.removeItem(at: journal)
            return
        }
        guard let config = restore(current, previous: before) else {
            stop("Settings changed externally. Review " + journal.path)
        }
        next = config
    }
    guard SCNetworkProtocolSetConfiguration(proxy, next as CFDictionary),
          SCPreferencesCommitChanges(prefs), SCPreferencesApplyChanges(prefs) else {
        stop("Could not apply network settings. Run off to recover.")
    }
    if !enabling { try FileManager.default.removeItem(at: journal) }
}

umask(0o077)
do { try main() } catch { stop(error.localizedDescription) }
