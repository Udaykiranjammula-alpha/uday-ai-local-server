"""Optional local interactive client. Run on the phone with python server/adaptive.py."""
import json, os, subprocess, time
from pathlib import Path
from threading import Thread
from urllib.request import urlopen, Request
from scheduler import Scheduler

BASE = "http://127.0.0.1:18081"
class Engine:
    process = None
    def stop(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(10)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()

    def restart(self, threads):
        self.stop()
        env = dict(os.environ, HOST="127.0.0.1", PORT="18081", THREADS=str(threads))
        self.process = subprocess.Popen(["bash",str(Path(__file__).with_name("start-server.sh"))],env=env)
        for _ in range(90):
            time.sleep(1)
            if self.process.poll() is not None:
                raise RuntimeError("Server exited")
            try:
                with urlopen(BASE+"/health",timeout=1) as response:
                    if response.status == 200:
                        return
            except OSError:
                pass
        self.stop()
        raise TimeoutError("Model startup")

    def generate(self, prompt):
        body = json.dumps(dict(messages=[dict(role="user",content=prompt)],max_tokens=256,stream=False)).encode()
        req = Request(BASE+"/v1/chat/completions",body,{"Content-Type":"application/json"})
        with urlopen(req,timeout=600) as response:
            return json.load(response)["choices"][0]["message"]["content"]

def monitor(queue,profile):
    votes = 0
    last = time.monotonic()
    while queue.state != "failed":
        time.sleep(5)
        try:
            available = int(next(line for line in Path("/proc/meminfo").read_text().splitlines()
                                 if line.startswith("MemAvailable:")).split()[1])//1024
            cool = True
            if profile.get("sensor"):
                cool = int(Path(profile["sensor"]).read_text()) < profile["max_millidegrees"]
            preferred = 8 if cool and available >= profile["min_available_mb"] else 4
        except (OSError,StopIteration,KeyError,ValueError):
            preferred = 4
        votes = min(0,votes)-1 if preferred==4 else max(0,votes)+1
        if abs(votes)>=3 and time.monotonic()-last>=60:
            queue.request_config(preferred)
            votes,last=0,time.monotonic()

def show(future):
    try:
        print(future.result())
    except Exception as error:
        print("Request failed:",error)

if __name__=="__main__":
    from queue import Full
    import sys
    engine=Engine()
    try:
        engine.restart(4)
        q=Scheduler(engine)
        if len(sys.argv)>1:
            profile=json.loads(Path(sys.argv[1]).read_text())
            Thread(target=monitor,args=(q,profile),daemon=True).start()
        while True:
            prompt=input("> ").strip()
            if not prompt:
                continue
            try:
                q.submit(prompt).add_done_callback(show)
                print(q.state, "pending:",len(q.pending))
            except (Full,RuntimeError):
                print("Unavailable. Retry later.")
    except (KeyboardInterrupt,EOFError):
        pass
    finally:
        engine.stop()
