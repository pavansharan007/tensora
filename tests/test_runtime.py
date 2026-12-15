import json
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
from tensora.gguf import inspect_gguf, GGUFError
from tensora.llamacpp import command
from tensora.hardware import detect
from tensora.cli import main


def string(s):
    b = s.encode()
    return struct.pack("<Q", len(b)) + b


def fixture():
    return (b"GGUF" + struct.pack("<IQQ", 3, 2, 3)
            + string("general.architecture") + struct.pack("<I", 8) + string("llama")
            + string("llama.block_count") + struct.pack("<II", 4, 32)
            + string("tokenizer.ggml.tokens") + struct.pack("<IIQ", 9, 8, 2)
            + string("hello") + string("world"))


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.model = Path(self.tmp.name) / "model.gguf"
        self.model.write_bytes(fixture())

    def test_inspect(self):
        info = inspect_gguf(self.model)
        self.assertEqual(info["architecture"], "llama")
        self.assertEqual(info["metadata"]["llama.block_count"], 32)
        self.assertNotIn("tokenizer.ggml.tokens", info["metadata"])
        self.assertEqual(info["tensor_count"], 2)

    def test_invalid_files(self):
        for contents in (b"", b"NOPE", fixture()[:-3],
                         b"GGUF" + struct.pack("<IQQ", 1, 0, 0)):
            self.model.write_bytes(contents)
            with self.assertRaises(GGUFError):
                inspect_gguf(self.model)

    def test_command(self):
        with patch("tensora.llamacpp.locate_server", return_value="llama-server"):
            args = command(self.model, backend="cpu", threads=4)
            self.assertIn(str(self.model.resolve()), args)
            self.assertEqual(args[-2:], ["-t", "4"])
            self.assertIn("none", args)
            with self.assertRaises(ValueError):
                command(self.model, context=0)
            with self.assertRaises(ValueError):
                command(self.model, port=65536)

    def test_hardware(self):
        self.assertIn("logical_cpus", detect())

    def test_cli_error(self):
        self.assertEqual(main(["inspect", str(self.model) + ".missing"]), 1)


if __name__ == "__main__":
    unittest.main()

