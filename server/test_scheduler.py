import unittest
from threading import Event
from queue import Full
from scheduler import Scheduler

class Fake:
    def __init__(self):
        self.enter, self.release = Event(), Event()
        self.calls = []
        self.fail = set()
    def restart(self,n):
        self.calls.append(n)
        self.enter.set()
        assert self.release.wait(2)
        if n in self.fail:
            raise ValueError
    def generate(self,x):
        self.calls.append(x)
        return x

class TestQueue(unittest.TestCase):
    def setUp(self):
        self.e = Fake()
        self.q = Scheduler(self.e,limit=2)
    def exercise(self,fail):
        self.e.fail = fail
        self.q.request_config(8)
        self.assertTrue(self.e.enter.wait(2))
        a,b = self.q.submit("a"),self.q.submit("b")
        with self.assertRaises(Full):
            self.q.submit("c")
        self.e.release.set()
        return a.result(2), b.result(2)
    def test_queue(self):
        self.assertEqual(self.exercise(set()),("a","b"))
        self.assertEqual(self.e.calls,[8,"a","b"])
    def test_restore(self):
        self.exercise({8})
        self.assertEqual(self.e.calls,[8,4,"a","b"])
    def test_failure(self):
        with self.assertRaises(RuntimeError):
            self.exercise({4,8})
    def test_busy(self):
        self.e.generate = self.e.restart
        first=self.q.submit("busy")
        self.assertTrue(self.e.enter.wait(2))
        self.q.request_config(8)
        second=self.q.submit("second")
        self.e.release.set()
        first.result(2)
        second.result(2)
        with self.q.condition:
            self.assertTrue(self.q.condition.wait_for(lambda:self.q.current==8,2))
        self.assertEqual(self.e.calls,["busy","second",8])
