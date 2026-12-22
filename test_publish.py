"""Exercise every release order without contacting GitHub."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations
from unittest import TestCase, main

from products import SUPPLEMENTS, batch_files, downloads, metadata, products
from publish import merge, verify_manifest

VERSION = "3.0.18"


def batch(target):
    return {name: "digest" for name in [*metadata(VERSION), *batch_files(VERSION, target)]}


class ReleaseTest(TestCase):
    def test_harmony_input_is_replaced_before_publication(self):
        incoming = set(batch_files(VERSION, "base", candidate=True))
        published = set(batch_files(VERSION, "base"))
        self.assertEqual(incoming - published, {"harmony-unsigned.app"})
        self.assertEqual(published - incoming, {f"FunClash-{VERSION}-harmony-panel-signed.hap"})

    def test_order_and_retry(self):
        catalog = dict(products(VERSION))
        for order in permutations(SUPPLEMENTS):
            existing = batch("base")
            self.assertEqual(len(existing), 8)
            self.assertIn(f"FunClash-{VERSION}-harmony-panel-signed.hap", existing)
            for count, target in enumerate(order):
                with redirect_stdout(StringIO()) as body:
                    downloads(VERSION, catalog, set(existing))
                self.assertEqual(body.getvalue().count("构建中"), 2 - count)
                incoming = batch(target)
                existing = merge(VERSION, target, existing, incoming)
                self.assertEqual(merge(VERSION, target, existing, incoming), existing)
            self.assertEqual(len(existing), 11)
            with redirect_stdout(StringIO()) as final:
                downloads(VERSION, catalog, set(existing))
            with redirect_stdout(StringIO()) as expected:
                downloads(VERSION, catalog)
            self.assertEqual(final.getvalue(), expected.getvalue())

    def test_manifest_protects_previous_batches_during_recovery(self):
        existing = batch("base")
        manifest = "".join(f"{digest}  {name}\n" for name, digest in existing.items())
        pending = {name: "new" for name in batch_files(VERSION, "macos-arm64")}
        partial = existing | {next(iter(pending)): "new"}
        verify_manifest(manifest, partial, pending)
        for text in ("", manifest * 2, manifest.replace("digest", "wrong", 1)):
            with self.assertRaises(ValueError):
                verify_manifest(text, partial, pending)
        with self.assertRaises(ValueError):
            verify_manifest(manifest, partial, {})

    def test_rejects_mixed_builds(self):
        target = "windows-x64"
        incoming = batch(target)
        for existing in [{}, {**batch("base"), "commits.txt": "different"},
                         {**batch("base"), "unexpected.zip": "digest"},
                         {**batch("base"), next(batch_files(VERSION, target)): "different"}]:
            with self.assertRaises(ValueError):
                merge(VERSION, target, existing, incoming)
        with self.assertRaises(ValueError):
            merge(VERSION, target, batch("base"), batch("macos-arm64"))


if __name__ == "__main__":
    main()
