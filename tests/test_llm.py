"""Contrato de Ollama sin conexión ni datos de derivaciones reales."""

import json
import os
import unittest
from unittest.mock import patch

from src.hybrid.llm import ModelError, propose


TEXT = "Control por acné estable. Contacto [EMAIL]."
VALID = {
    "especialidad": "Dermatología",
    "urgencia": "Regular",
    "confianza": "media",
    "explicacion": "acné estable",
}


class ModelTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, OLLAMA_URL="http://127.0.0.1:11434", OLLAMA_TIMEOUT="5")
        env.start()
        self.addCleanup(env.stop)
        transport = patch("src.hybrid.llm.HTTPConnection", autospec=True)
        self.connection = transport.start()
        self.addCleanup(transport.stop)
        self.client = self.connection.return_value
        self.response = self.client.getresponse.return_value
        self.response.status = 200
        self.reply(json.dumps(VALID))

    def reply(self, content, **extra):
        envelope = {"done": True, "message": {"content": content}, **extra}
        self.response.read.return_value = json.dumps(envelope).encode()

    def test_local_structured_request(self):
        self.assertEqual(propose(TEXT), VALID)
        self.connection.assert_called_once_with("127.0.0.1", 11434, timeout=5)
        method, endpoint, body, headers = self.client.request.call_args.args
        self.assertEqual((method, endpoint), ("POST", "/api/chat"))
        self.assertEqual(headers["Content-Type"], "application/json")
        payload = json.loads(body)
        self.assertFalse(payload["stream"])
        self.assertEqual(set(payload["format"]["required"]), set(VALID))
        self.assertEqual(payload["messages"][-1], {"role": "user", "content": TEXT})
        self.client.close.assert_called_once()

    def test_reject_before_connecting(self):
        for text in ("", "   ", "Contacto: prueba@example.invalid"):
            with self.assertRaises(ModelError) as error:
                propose(text)
            self.assertNotIn("@", str(error.exception))
        for setting, value in (("OLLAMA_URL", "http://example.invalid:11434"),
                               ("OLLAMA_TIMEOUT", "0"), ("OLLAMA_TIMEOUT", "nan")):
            with patch.dict(os.environ, {setting: value}), self.assertRaises(ModelError):
                propose(TEXT)
        self.connection.assert_not_called()

    def test_invalid_proposals(self):
        for change in (
            {"extra": True}, {"especialidad": "Neurología"}, {"urgencia": "Normal"},
            {"confianza": 2}, {"explicacion": "síntoma inventado"},
            {"explicacion": "[EMAIL]"}, {"explicacion": ""}, {"explicacion": None},
        ):
            self.reply(json.dumps(VALID | change))
            with self.subTest(field=next(iter(change))), self.assertRaises(ModelError):
                propose(TEXT)

    def test_evidence_word_limit(self):
        for size in (30, 31):
            text = " ".join(["control"] * size)
            self.reply(json.dumps(VALID | {"explicacion": text}))
            if size == 30:
                self.assertEqual(propose(text)["explicacion"], text)
            else:
                with self.assertRaises(ModelError):
                    propose(text)

    def test_incomplete_or_invalid_response(self):
        content = json.dumps(VALID)
        for extra in ({"done": False}, {"done_reason": "length"}):
            self.reply(content, **extra)
            with self.assertRaises(ModelError):
                propose(TEXT)
        for invalid in ("{", "[]", "{}", '{"urgencia":"Regular",' + content[1:]):
            self.reply(invalid)
            with self.assertRaises(ModelError):
                propose(TEXT)
        self.reply(content)
        oversized = self.response.read.return_value.ljust(65537)
        for raw in (b"not-json", b"{}", oversized):
            self.response.read.return_value = raw
            with self.assertRaises(ModelError):
                propose(TEXT)

    def test_service_failure_and_cleanup(self):
        for status in (302, 503):
            self.response.status = status
            with self.assertRaises(ModelError):
                propose(TEXT)
        self.client.getresponse.side_effect = TimeoutError("detalle privado")
        with self.assertRaises(ModelError) as error:
            propose(TEXT)
        self.assertNotIn("detalle privado", str(error.exception))
        self.assertEqual(self.client.close.call_count, 3)
