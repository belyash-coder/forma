"""Integration tests with synthetic data; external AI calls are mocked."""
import importlib
import json
import os
import sqlite3
import tempfile
import time
import unittest
from unittest.mock import patch
from pathlib import Path

import httpx
from fastapi.testclient import TestClient


class ProviderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        path = Path(cls.tmp.name) / "forma.sqlite3"
        with sqlite3.connect(path) as con:
            con.execute("""CREATE TABLE ai_usage (generation_id TEXT UNIQUE,
                created INTEGER NOT NULL, task TEXT NOT NULL, model TEXT NOT NULL,
                input_tokens INTEGER, output_tokens INTEGER, cost REAL)""")
            con.execute("INSERT INTO ai_usage VALUES (?,?,?,?,?,?,?)",
                        ("same-id", int(time.time()), "chat", "test/model", 100, 25, .02))
        cls.env = patch.dict(os.environ, {
            "DATA_DIR": cls.tmp.name, "FORMA_PASSWORD": "fake-test-password-only",
            "AI_PROVIDER": "proxyapi", "PROXYAPI_API_KEY": "fake-test-key",
            "PROXYAPI_MODEL": "google/gemini-3.1-flash-lite",
            "OPENROUTER_API_KEY": "different-fake-test-key",
            "OPENROUTER_MODEL": "test/model"
        })
        cls.env.start()
        cls.server = importlib.import_module("server")
        cls.client = TestClient(cls.server.app)
        cls.headers = {"Authorization": "Bearer fake-test-password-only"}

    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        cls.env.stop()
        cls.tmp.cleanup()

    def response(self, obj, url, code=200):
        return httpx.Response(code, json=obj, request=httpx.Request("GET", url))

    def test_backend_enables_server_mode_on_any_domain(self):
        static_html=(self.server.ROOT/"index.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="forma-server" content="demo">',static_html)
        with TestClient(self.server.app,base_url="https://test.example") as client:
            response=client.get("/")
            self.assertEqual(response.status_code,200)
            self.assertIn('<meta name="forma-server" content="server">',response.text)
            self.assertNotIn('<meta name="forma-server" content="demo">',response.text)
            self.assertEqual(response.headers["Cache-Control"],"no-store")
            self.assertIn("1.0.19",response.text)
            self.assertEqual(client.get("/api/status").status_code,401)

    def test_authenticated_status(self):
        r = self.client.get("/api/status", headers=self.headers)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["provider"], "proxyapi")
        self.assertEqual(r.json()["model"], "google/gemini-3.1-flash-lite")
        self.assertEqual(r.json()["currency"], "RUB")
        self.assertNotIn("fake-test-key", r.text)
        self.assertEqual(self.client.get("/api/ai/usage").status_code, 401)

    def test_legacy_rows_preserved_and_provider_cost_separate(self):
        s = self.server
        s.save_ai_usage({"id":"same-id","model":"test/model","usage":{
            "cost_rub":.142,"cost":999,"prompt_tokens":737,"completion_tokens":189}}, "CoachReply")
        s.save_ai_usage({"id":"same-id","model":"test/model","usage":{"cost_rub":.142}}, "CoachReply")
        rows=self.client.get("/api/ai/usage?period=today",headers=self.headers).json()["rows"]
        matching = {row["currency"]:row for row in rows if row["model"]=="test/model"}
        self.assertEqual(matching["USD"]["provider"],"openrouter")
        self.assertAlmostEqual(matching["USD"]["cost"],.02)
        self.assertEqual(matching["RUB"]["provider"],"proxyapi")
        self.assertEqual(matching["RUB"]["requests"],1)
        self.assertAlmostEqual(matching["RUB"]["cost"],.142)

    def test_proxyapi_account_and_budget_balance(self):
        url="https://api.proxyapi.ru/proxyapi/balance"
        for payload, scope in [({"balance":123.45},"account"),
                               ({"balance":37.66,"budget":{"limit":50,"used":12.34}},"key_budget")]:
            with patch.object(self.server.httpx,"get",return_value=self.response(payload,url)) as get:
                data=self.client.get("/api/ai/balance",headers=self.headers).json()
                self.assertEqual(data,{"provider":"proxyapi","currency":"RUB","status":"ok",
                                       "remaining":payload["balance"],"scope":scope})
                get.assert_called_once_with(url,headers={"Authorization":"Bearer fake-test-key"},timeout=5)

    def test_proxyapi_balance_permission_denied(self):
        url="https://api.proxyapi.ru/proxyapi/balance"
        with patch.object(self.server.httpx,"get",return_value=self.response({},url,403)):
            self.assertEqual(self.client.get("/api/ai/balance",headers=self.headers).json()["status"],"key_denied")

    def test_proxyapi_chat_entry_point_and_usage(self):
        url="https://api.proxyapi.ru/v1/chat/completions"
        payload={"id":"chat-output","model":"google/gemini-3.1-flash-lite",
                 "choices":[{"message":{"content":json.dumps({"answer":"Тестовый ответ","change":None})}}],
                 "usage":{"prompt_tokens":100,"completion_tokens":10,"cost_rub":.1234}}
        with patch.object(self.server.httpx,"Client") as factory:
            post=factory.return_value.__enter__.return_value.post
            post.return_value=self.response(payload,url)
            result=self.client.post("/api/chat",headers=self.headers,json={"id":"test-chat","topic":"general","text":"Тест"})
            self.assertEqual(result.status_code,200,result.text)
            self.assertEqual(result.json()["answer"],"Тестовый ответ")
            args, kwargs=post.call_args
            self.assertEqual(args[0],url)
            self.assertEqual(kwargs["headers"]["Authorization"],"Bearer fake-test-key")
            self.assertNotIn("usage",kwargs["json"])
            self.assertEqual(kwargs["json"]["response_format"],{"type":"json_object"})
        rows=self.client.get("/api/ai/usage?period=today",headers=self.headers).json()["rows"]
        row=next(row for row in rows if row["model"]=="google/gemini-3.1-flash-lite")
        self.assertEqual(row["currency"],"RUB")
        self.assertAlmostEqual(row["cost"],.1234)

    def test_openrouter_balance_and_payload_compatibility(self):
        s=self.server
        endpoint="https://openrouter.ai/api/v1/chat/completions"
        with patch.multiple(s, AI_PROVIDER="openrouter", AI_CURRENCY="USD", KEY="old-key",
                            MANAGEMENT_KEY="old-management-key", AI_CHAT_URL=endpoint, MODEL="test/model"):
            balance_url="https://openrouter.ai/api/v1/credits"
            with patch.object(s.httpx,"get",return_value=self.response({"data":{"total_credits":12,"total_usage":1.47}},balance_url)) as get:
                data=self.client.get("/api/ai/balance",headers=self.headers).json()
                self.assertEqual(data["currency"],"USD")
                self.assertEqual(data["remaining"],10.53)
                get.assert_called_once_with(balance_url,headers={"Authorization":"Bearer old-management-key"},timeout=5)
            with patch.object(s.httpx,"Client") as factory:
                post=factory.return_value.__enter__.return_value.post
                post.return_value=self.response({"id":"old-output","model":"test/model","choices":[{"message":{"content":'{"answer":"ok","change":null}'}}],"usage":{"cost":.001}},endpoint)
                s.structured("Test JSON",{},s.CoachReply)
                self.assertEqual(post.call_args.args[0],endpoint)
                self.assertEqual(post.call_args.kwargs["json"]["usage"],{"include":True})
                self.assertEqual(post.call_args.kwargs["headers"]["Authorization"],"Bearer old-key")
