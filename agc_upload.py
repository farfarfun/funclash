"""Upload a verified FunClash APP to the draft and wait for package processing."""
import hashlib
import http.client
import json
import os
from pathlib import Path
import time
from urllib.parse import urlencode, urlsplit


def request(host, path, method, headers, body=None):
    connection = http.client.HTTPSConnection(host, timeout=120)
    try:
        connection.request(method, path, body, headers)
        response = connection.getresponse()
        content = response.read()
        if not 200 <= response.status < 300:
            raise SystemExit(f"HTTP {response.status} during {method}")
        return content
    finally:
        connection.close()


def main():
    package, = Path("packages").glob("FunClash-*-harmony-panel-signed.app")
    app = os.environ["APP_ID"]
    client = os.environ["CLIENT_ID"]
    api = "connect-api.cloud.huawei.com"
    credentials = {"client_id": client, "client_secret": os.environ["CLIENT_SECRET"],
                   "grant_type": "client_credentials"}
    headers = {"Content-Type": "application/json"}
    token = json.loads(request(api, "/api/oauth2/v1/token", "POST", headers, json.dumps(credentials)))
    headers.update({"client_id": client, "Authorization": "Bearer " + token["access_token"]})

    def publish(resource, query, payload=None):
        path = "/api/publish/" + resource + "?" + urlencode(query)
        body = json.dumps(payload) if payload is not None else None
        result = json.loads(request(api, path, "PUT" if body else "GET", headers, body))
        code = int(result["ret"]["code"])
        if code != 0:
            raise SystemExit(f"{resource} failed with AGC code {code}")
        return result

    apps = publish("v2/appid-list", {"packageName": "com.farfarfun.funclash"})
    if not any(str(item["value"]) == app for item in apps["appids"]):
        raise SystemExit("App ID does not match FunClash")
    data = package.read_bytes()
    ticket = publish("v2/upload-url/for-obs", {
        "appId": app, "fileName": package.name, "contentLength": len(data),
        "sha256": hashlib.sha256(data).hexdigest(), "chineseMainlandFlag": 1,
    })["urlInfo"]
    url = urlsplit(ticket["url"])
    if (url.scheme != "https" or not url.hostname or not url.hostname.endswith(".myhuaweicloud.cn")
            or url.port not in (None, 443) or url.username or ticket["method"] != "PUT"
            or ticket["headers"]["Host"] != url.hostname):
        raise SystemExit("Unexpected AGC storage endpoint")
    request(url.hostname, url.path + ("?" + url.query if url.query else ""), "PUT", ticket["headers"], data)
    print("APP transferred to Huawei storage", flush=True)
    result = publish("v3/app-package-info", {"appId": app, "releaseType": 1, "releasePhase": 0},
                     {"fileName": package.name, "objectId": ticket["objectId"]})
    package_id = str(result["packageId"])
    if not package_id.isdecimal():
        raise SystemExit("Unexpected package ID")
    print("Associated draft package", package_id, flush=True)
    for _ in range(60):
        status = publish("v3/package/compile/status", {"appId": app, "pkgIds": package_id})
        for item in status.get("pkgStateList", []):
            if str(item["pkgId"]) == package_id and int(item["successStatus"]) == 0:
                print("AGC package processing succeeded. No review submitted.")
                return
        time.sleep(5)
    raise SystemExit("Check the existing package in AGC before retrying")


if __name__ == "__main__":
    main()
