import json
import unittest
from unittest.mock import patch

from tensora import benchmark


class Response:
    status = 200

    def __init__(self, events):
        self.lines = iter(
            [b"data: " + json.dumps(event).encode() for event in events]
            + [b"data: [DONE]", b""]
        )

    def getheader(self, key):
        return "draft" if key == "X-Optimizer-Mode" else None

    def readline(self):
        return next(self.lines)


class BenchmarkTests(unittest.TestCase):
    @patch("tensora.benchmark.monotonic", side_effect=[10, 11, 12, 13, 14])
    @patch("tensora.benchmark.http.client.HTTPConnection")
    def test_ttft_skips_role_only_event(self, connect, clock):
        conn = connect.return_value
        conn.getresponse.return_value = Response([
            {"choices": [{"delta": {"role": "assistant"}}]},
            {"choices": [{"delta": {"content": "Hello"}}]},
            {"choices": [{"delta": {}, "finish_reason": "stop"}],
             "timings": {"predicted_per_second": 8},
             "usage": {"completion_tokens": 1}},
        ])
        result = benchmark.measure(1234, "Prompt", 96)
        self.assertEqual(result["ttft_s"], 2)
        self.assertEqual(result["total_s"], 4)
        self.assertEqual(result["decode_tps"], 8)
        self.assertEqual(result["mode"], "draft")
        conn.close.assert_called_once()

    @patch("tensora.benchmark.http.client.HTTPConnection")
    def test_rejects_incomplete_stream(self, connect):
        conn = connect.return_value
        response = Response([])
        response.lines = iter([b'data: {"choices":[{"delta":{"content":"start"}}]}', b""])
        conn.getresponse.return_value = response
        with self.assertRaisesRegex(ValueError, "complete response"):
            benchmark.measure(1234, "Prompt", 96)
        conn.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
