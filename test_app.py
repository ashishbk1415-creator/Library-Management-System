import unittest

import app as web


class TestWeb(unittest.TestCase):
    def setUp(self):
        self.c = web.app.test_client()

    def test_home_and_search(self):
        self.assertIn(b"<td>Introduction to Algorithms</td>", self.c.get("/").data)
        r = self.c.get("/?q=algo")
        self.assertIn(b"Sedgewick", r.data)
        self.assertNotIn(b"<td>Effective Java</td>", r.data)

    def test_borrow_then_reserve_flow(self):
        d = {"isbn": "9780134685991", "member_id": "S001"}
        self.assertIn(b"Book borrowed", self.c.post("/borrow", data=d, follow_redirects=True).data)
        d2 = {"isbn": "9780134685991", "member_id": "S002"}
        self.assertIn(b"Queue position 1", self.c.post("/reserve", data=d2, follow_redirects=True).data)
        self.assertIn(b"Passed to S002", self.c.post("/return", data=d, follow_redirects=True).data)

    def test_error_shown(self):
        r = self.c.post("/borrow", data={"isbn": "nope", "member_id": "S001"}, follow_redirects=True)
        self.assertIn(b"unknown ISBN", r.data)


if __name__ == "__main__":
    unittest.main()
