"""Verification tests for Twintone Friends 3D avatar site."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app as tw_app  # noqa: E402


class TwintoneFriendsTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.client = tw_app.app.test_client()

    def test_health_endpoints(self) -> None:
        for path in ("/healthz", "/livez"):
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 200)
            data = resp.get_json()
            self.assertTrue(data["ok"])

    def test_catalog_has_100_characters(self) -> None:
        resp = self.client.get("/api/friends?per_page=100")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["total"], 100)
        self.assertEqual(len(data["characters"]), 100)

    def test_directory_pages(self) -> None:
        for path in ("/", "/friends", "/friends/"):
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 200)
            html = resp.get_data(as_text=True)
            self.assertIn("Twintone Friends", html)
            self.assertIn("100 Famous 3D Avatars", html)

    def test_character_pages_and_3d_stage(self) -> None:
        for slug in ("albert-einstein", "taylor-swift", "cleopatra"):
            resp = self.client.get(f"/friends/{slug}")
            self.assertEqual(resp.status_code, 200)
            html = resp.get_data(as_text=True)
            self.assertIn("stage3dCanvas", html)
            self.assertIn("GLTFLoader", html)
            self.assertIn("buildProcedural3DAvatar", html)

    def test_bundled_glb_serves(self) -> None:
        resp = self.client.get("/friends/albert-einstein/model.glb")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.mimetype, "model/gltf-binary")
        self.assertGreater(len(resp.data), 1000)

    def test_chat_endpoint_returns_animation_and_reply(self) -> None:
        resp = self.client.post(
            "/api/friends/albert-einstein/chat",
            json={"message": "Explain relativity simply!"},
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["success"])
        self.assertTrue(data["reply"])
        self.assertEqual(len(data["suggestions"]), 3)
        self.assertTrue(data["animation"])
        self.assertTrue(data["reaction"])

    def test_sitemap_lists_all_characters(self) -> None:
        resp = self.client.get("/sitemap.xml")
        self.assertEqual(resp.status_code, 200)
        xml = resp.get_data(as_text=True)
        self.assertEqual(xml.count("<url>"), 101)

    def test_create_custom_character_uses_temp_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            old = os.environ.get("FRIENDS_CUSTOM_CHARACTERS_PATH")
            os.environ["FRIENDS_CUSTOM_CHARACTERS_PATH"] = str(Path(tmpdir) / "custom.json")
            tw_app._CATALOG_CACHE = None
            try:
                resp = self.client.post(
                    "/api/friends/create",
                    json={
                        "name": "Carl Jung",
                        "series": "Analytical Psychology",
                        "category": "philosophy",
                        "details": "Deep explorer of archetypes and dreams.",
                    },
                )
                self.assertEqual(resp.status_code, 200)
                data = resp.get_json()
                self.assertTrue(data["success"])
                self.assertEqual(data["character"]["slug"], "carl-jung")
            finally:
                if old is None:
                    os.environ.pop("FRIENDS_CUSTOM_CHARACTERS_PATH", None)
                else:
                    os.environ["FRIENDS_CUSTOM_CHARACTERS_PATH"] = old
                tw_app._CATALOG_CACHE = None


if __name__ == "__main__":
    unittest.main()
