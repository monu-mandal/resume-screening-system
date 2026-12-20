"""Exercise the actual ASGI routes and verify parity with the portable demo."""
import json
import subprocess
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from .main import app

client = TestClient(app)


class ApiTests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(client.get("/api/health").json(), {"status": "ok"})

    def test_whole_skills(self):
        response = client.post("/api/analyze", json={"resume": "JavaScript C++", "job": "Java C++"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertEqual(response.json()["matched"], ["C++"])
        self.assertEqual(response.json()["missing"], ["Java"])

    def test_rejects_invalid_documents_without_echo(self):
        for text in [" ", "private text" * 6000, None, 123]:
            response = client.post("/api/analyze", json={"resume": text, "job": "SQL"})
            self.assertEqual(response.status_code, 422)
            self.assertNotIn("private text", response.text)

    def test_size_and_media_limits(self):
        self.assertEqual(client.post("/api/analyze", content=b"x" * 512001).status_code, 413)
        self.assertEqual(client.post("/api/analyze", content=b"hello").status_code, 415)

    def test_browser_parity(self):
        script = """
        import {analyze} from './src/engine.js'
        import {resume,jobs} from './src/examples.js'
        const cases=Object.values(jobs).map(job=>[resume,job])
        cases.push(['zebrafish','zebrafish gecko'],['C++ JS GitHub','JavaScript C++ Git'])
        console.log(JSON.stringify(cases.map(([resume,job])=>[{resume,job},analyze(resume,job)])))
        """
        fixtures = subprocess.check_output(
            ["node", "--input-type=module", "-e", script],
            cwd=Path(__file__).resolve().parents[1] / "frontend", text=True
        )
        for documents, expected in json.loads(fixtures):
            self.assertEqual(client.post("/api/analyze", json=documents).json(), expected)
