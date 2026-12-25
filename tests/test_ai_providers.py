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
            self.assertIn("1.0.20",response.text)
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

    def _coach_test_plan(self):
        day=0
        return {"proposal_id":"synthetic-plan","explanation":"test",
                "days":[{"day":day,"title":"Верх","minutes":50,
                         "exercises":[{"id":"press","name":"Жим сидя","name_ru":"Жим сидя",
                                       "sets":3,"mode":"reps","reps":10,"reps_max":12,
                                       "rest":90,"seconds":None}]}]}

    def _coach_test_catalog(self):
        return {
            "press":{"name_en":"Machine chest press","equipment":"machine","primary_muscles":["pectoralis_major"]},
            "curl":{"name_en":"Cable biceps curl","equipment":"cable","primary_muscles":["biceps_brachii"]},
            "barbell":{"name_en":"Barbell biceps curl","equipment":"barbell","primary_muscles":["biceps_brachii"]},
            "row":{"name_en":"Seated cable row","equipment":"cable","primary_muscles":["latissimus_dorsi"]},
            **{f"other-{i}":{"name_en":f"Cable triceps pushdown variation {i}",
                            "equipment":"cable","primary_muscles":["triceps_brachii"]} for i in range(100)}
        }

    def _seed_coach_test_plan(self):
        from contextlib import closing
        with closing(self.server.db()) as con, con:
            self.server.save_value(con,"active_plan",self._coach_test_plan())
            self.server.save_value(con,"profile",{"equipment":"блочный тренажёр; тренажёры"})

    def test_training_chat_does_not_load_or_send_catalog(self):
        s=self.server
        with tempfile.TemporaryDirectory() as tmp, patch.object(s,"DATA",Path(tmp)):
            self._seed_coach_test_plan()
            with patch.object(s,"catalog_rows",side_effect=AssertionError("Ordinary chat must not read catalog")), \
                 patch.object(s,"structured",return_value=s.CoachRoutingReply(answer="Ближайшая тренировка в понедельник.")) as call:
                result=self.client.post("/api/chat",headers=self.headers,
                     json={"id":"simple-chat","topic":"training","text":"Когда ближайшая тренировка?"})
            self.assertEqual(result.status_code,200,result.text)
            self.assertIsNone(result.json()["proposal"])
            call.assert_called_once()
            self.assertNotIn("catalog",call.call_args.args[1])
            self.assertIn("active_plan",call.call_args.args[1])
            self.assertIn("recent_workouts",call.call_args.args[1])

    def test_add_and_replace_keep_proposal_validation_and_bounded_catalog(self):
        s=self.server
        for action,target in [("add","D0"),("replace","T0E0")]:
            with self.subTest(action=action), tempfile.TemporaryDirectory() as tmp, patch.object(s,"DATA",Path(tmp)):
                self._seed_coach_test_plan()
                route=s.CoachRoutingReply(answer="Ищу вариант.",catalog_request=s.CoachCatalogRequest(
                    action=action,target=target,query="cable biceps curl biceps_brachii"))
                def reply(prompt,data,schema,*args):
                    if schema is s.CoachRoutingReply:
                        self.assertNotIn("catalog",data)
                        return route
                    items=data["catalog"].splitlines()
                    self.assertLessEqual(len(items),32)
                    self.assertFalse(any("Barbell" in x or "Machine chest press" in x for x in items))
                    choice=next(x for x in items if "|Cable biceps curl|" in x)
                    alias=choice.split("|")[0]
                    self.assertEqual(data["catalog_request"]["target"],target)
                    return s.CoachReply(answer="Добавлю после подтверждения.",change=s.CoachChange(
                        action=action,target=target,replacement=alias,name_ru="Сгибание рук на блоке",
                        sets=2,reps=10,reps_max=12,mode="reps",rest=60,reason="Тестовая дозировка"))
                with patch.object(s,"catalog_rows",return_value=self._coach_test_catalog()), \
                     patch.object(s,"translated_cards",return_value={}), \
                     patch.object(s,"structured",side_effect=reply) as call:
                    question="Добавь бицепс" if action=="add" else "Замени жим на упражнение для бицепса"
                    result=self.client.post("/api/chat",headers=self.headers,
                        json={"id":"change-chat","topic":"training","text":question})
                self.assertEqual(result.status_code,200,result.text)
                self.assertEqual(call.call_count,2)
                proposal=result.json()["proposal"]
                self.assertIsNotNone(proposal,result.text)
                self.assertEqual(proposal["action"],action)
                self.assertEqual(proposal["status"],"pending")
                self.assertEqual(proposal["after"]["id"],"curl")
                from contextlib import closing
                with closing(s.db()) as con:
                    self.assertEqual(s.record_value(con,"active_plan"),self._coach_test_plan())

    def test_route_without_match_does_not_offer_invented_exercise(self):
        s=self.server
        route=s.CoachRoutingReply(answer="Ищу вариант.",catalog_request=s.CoachCatalogRequest(
            action="add",target="D0",query="zzzznotavailable"))
        with patch.object(s,"catalog_rows",return_value=self._coach_test_catalog()), \
             patch.object(s,"structured",return_value=route) as call:
            reply,aliases=s.coach_reply_with_catalog("test",{"question":"Добавь упражнение"},
                self._coach_test_plan(),{"equipment":"блочный тренажёр; тренажёры"},{"D0":0},{}, "training")
        self.assertIsNone(reply.change)
        self.assertEqual(aliases,{})
        call.assert_called_once()

    def test_adjustment_does_not_lookup_catalog(self):
        s=self.server
        change=s.CoachChange(action="adjust",target="T0E0",sets=2,reason="Уменьшить объём")
        with patch.object(s,"catalog_rows",side_effect=AssertionError("No catalog for adjustment")), \
             patch.object(s,"structured",return_value=s.CoachRoutingReply(answer="Уменьшим подходы",change=change)) as call:
            reply,aliases=s.coach_reply_with_catalog("test",{"question":"Уменьши подходы"},
                self._coach_test_plan(),{},{"D0":0},{"T0E0":(0,0)},"training")
        self.assertEqual(reply.change.action,"adjust")
        self.assertEqual(aliases,{})
        call.assert_called_once()
