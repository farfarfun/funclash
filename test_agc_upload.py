import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
from zipfile import ZipFile

import agc_upload


class UploadTest(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        package = Path(folder.name) / "FunClash-3.0.18-harmony-panel-signed.app"
        package.write_bytes(b"APP")
        with ZipFile(package.with_suffix(".hap"), "w") as hap:
            hap.writestr("module.json", json.dumps({"app": {"versionCode": 18, "versionName": "3.0.18"}}))
        self.enterContext(patch.object(Path, "glob", return_value=[package]))
        self.enterContext(patch.dict(os.environ, APP_ID="1", CLIENT_ID="test", CLIENT_SECRET="test"))
        self.enterContext(patch.object(agc_upload.time, "sleep"))
        self.enterContext(patch.object(agc_upload, "request", side_effect=self.request))
        self.current = 17
        self.after = 18
        self.writes = []
        self.transfers = 0

    def request(self, host, path, method, headers, body=None):
        if host == "obs.myhuaweicloud.cn":
            self.assertEqual(headers["Content-Length"], "3")
            self.assertEqual(body.read(), b"APP")
            self.transfers += 1
            if self.transfers == 1:
                raise TimeoutError
            return b""
        if method == "PUT":
            self.writes.append(path.split("?")[0])
            self.current = self.after
        return json.dumps({
            "ret": {"code": 0}, "access_token": "test", "appids": [{"value": "1"}],
            "appInfo": {"versionCode": self.current, "versionNumber": "3.0.18"},
            "urlInfo": {"url": "https://obs.myhuaweicloud.cn/upload", "method": "PUT",
                        "headers": {"Host": "obs.myhuaweicloud.cn"}, "objectId": "a"},
            "packageId": "2", "pkgStateList": [{"pkgId": "2", "successStatus": 0}],
        })

    def test_timeout_retries_only_storage(self):
        agc_upload.main()
        self.assertEqual(self.transfers, 2)
        self.assertEqual(self.writes, ["/api/publish/v3/app-package-info"])

    def test_reject_older_package(self):
        self.current = 19
        with self.assertRaisesRegex(SystemExit, "newer build"):
            agc_upload.main()
        self.assertEqual(self.transfers, 0)

    def test_draft_mismatch_fails(self):
        self.after = 17
        with self.assertRaisesRegex(SystemExit, "does not match the signed package"):
            agc_upload.main()


if __name__ == "__main__":
    main()
