import io,json,unittest
from unittest.mock import patch
from benchmark import measure

class Report(unittest.TestCase):
    @patch("benchmark.urlopen")
    def test_private(self,request):
        request.return_value=io.BytesIO(b'data: {"choices":[{"delta":{"content":"SECRET"}}],"timings":{"predicted_per_second":3}}\n\ndata: [DONE]\n')
        row=measure("PRIVATE")
        self.assertEqual(row["tokens_per_second"],3)
        self.assertNotIn("PRIVATE",json.dumps(row))
        self.assertNotIn("SECRET",json.dumps(row))
    @patch("benchmark.urlopen")
    def test_failure(self,request):
        request.return_value=io.BytesIO(b'data: [DONE]\n')
        with self.assertRaises(ValueError):
            measure("PRIVATE")
