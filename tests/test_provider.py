"""Pruebas de selección local y validación sin conexión."""

import json
import os
import unittest
from unittest.mock import patch

from src.hybrid.llm import MODEL, ModelError, propose, validate_proposal


TEXT = "Control de dermatitis estable. Contacto [EMAIL]."
RESULT = {
    "especialidad": "Dermatología",
    "urgencia": "Regular",
    "explicacion": "dermatitis estable",
    "confianza": "alta",
}


class ProviderTests(unittest.TestCase):
    @patch("src.hybrid.llm.HTTPConnection")
    def test_model_selection(self, connection):
        client = connection.return_value
        response = client.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps({
            "done": True, "message": {"content": json.dumps(RESULT)},
        }).encode()
        for env, expected in (({}, MODEL), ({"OLLAMA_MODEL": "gemma3:4b"}, "gemma3:4b")):
            with patch.dict(os.environ, env, clear=True):
                self.assertEqual(propose(TEXT), RESULT)
                self.assertEqual(json.loads(client.request.call_args.args[2])["model"], expected)

    @patch("src.hybrid.llm.HTTPConnection")
    def test_block_before_connection(self, connection):
        for name in ("", "qwen:cloud", "qwen:4b-CLOUD", "registry.invalid/model", "../model", "a b"):
            with self.subTest(name=name), patch.dict(os.environ, OLLAMA_MODEL=name, clear=True):
                with self.assertRaises(ModelError):
                    propose(TEXT)
        connection.assert_not_called()

    def test_shared_validation(self):
        self.assertEqual(validate_proposal(RESULT, TEXT), RESULT)
        for invalid in (None, RESULT | {"extra": True}, RESULT | {"urgencia": "Normal"},
                        RESULT | {"explicacion": "[EMAIL]"}, RESULT | {"explicacion": "otro dato"}):
            with self.assertRaises(ModelError):
                validate_proposal(invalid, TEXT)
        with self.assertRaises(ModelError):
            validate_proposal(RESULT, TEXT + " prueba@example.invalid")
