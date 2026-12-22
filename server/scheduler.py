"""Single-worker scheduler. Only the worker owns the inference process."""
from concurrent.futures import Future
from queue import Full
from collections import deque
from threading import Condition, Thread

class Scheduler:
    def __init__(self, engine, current=4, limit=8):
        self.engine, self.current, self.limit = engine, current, limit
        self.pending = deque()
        self.condition = Condition()
        self.target = None
        self.state = "ready"
        self.error = None
        Thread(target=self.run, daemon=True).start()

    def submit(self, payload):
        with self.condition:
            if self.state == "failed":
                raise RuntimeError("Server unavailable")
            if len(self.pending) >= self.limit:
                raise Full
            result = Future()
            self.pending.append((payload, result))
            self.condition.notify()
            return result

    def request_config(self, threads):
        if threads not in (4,8):
            raise ValueError(threads)
        with self.condition:
            self.target = threads
            self.condition.notify()

    def run(self):
        while True:
            with self.condition:
                self.condition.wait_for(lambda: self.pending or self.target is not None)
                if self.pending:
                    payload, result = self.pending.popleft()
                    self.state = "generating"
                    change = None
                else:
                    change, self.target = self.target, None
                    if change == self.current:
                        continue
                    self.state = "reloading"
            if change is None:
                if result.set_running_or_notify_cancel():
                    try:
                        result.set_result(self.engine.generate(payload))
                    except Exception as exc:
                        result.set_exception(exc)
            else:
                try:
                    self.engine.restart(change)
                    self.current = change
                    self.error = None
                except Exception:
                    self.error = "Reload failed. Restored previous configuration."
                    try:
                        self.engine.restart(self.current)
                    except Exception:
                        with self.condition:
                            self.state = "failed"
                            self.error = "Recovery failed. Retry after restarting."
                            while self.pending:
                                _, result = self.pending.popleft()
                                if result.set_running_or_notify_cancel():
                                    result.set_exception(RuntimeError(self.error))
                        return
            with self.condition:
                self.state = "ready"
                self.condition.notify_all()
