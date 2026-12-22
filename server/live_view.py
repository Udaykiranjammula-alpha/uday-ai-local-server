"""Follow a local serial capture or benchmark file without uploading data."""
import argparse
import json
import math
import time
from collections import deque
from pathlib import Path


def parse(line):
    if line.startswith("trial,"):
        _, seq, status, *fields = line.strip().split(",")
        if status in {"timeout","mismatch","send_error"}:
            return f"Trial {int(seq)} · {status}", None
        if status != "ok":
            raise ValueError("status")
        local, total, wait, worker = map(int,fields)
        if min(local,total,wait,worker)<0 or total<wait:
            raise ValueError("timing")
        return f"Trial {int(seq)} · Local {local} µs · Distributed {total} µs", total
    if line.startswith("{"):
        row=json.loads(line)
        if row.get("error"):
            return "Request failed", None
        first=float(row["first_ms"])
        if not math.isfinite(first) or first<0:
            raise ValueError("timing")
        return f"{int(row['threads'])} threads · First token {first:.1f} ms", first


def main():
    import tkinter as tk
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log",type=Path)
    log=parser.parse_args().log
    window=tk.Tk()
    window.title("Local benchmark monitor")
    window.configure(bg="#090c11")
    title=tk.Label(window,font=("Segoe UI",14),bg="#090c11",fg="white",pady=18)
    title.pack()
    plot=tk.Canvas(window,width=660,height=200,bg="#090c11",highlightthickness=0)
    plot.pack()
    history=deque(maxlen=100)
    pos=0
    last=None
    message="Waiting for capture"
    def refresh():
        nonlocal pos,last,message
        try:
            if log.stat().st_size<pos:
                pos=0
                last=None
                history.clear()
            with log.open("rb") as stream:
                stream.seek(pos)
                for _ in range(500):
                    line=stream.readline(8192)
                    if not line.endswith(b"\n"):
                        if len(line)==8192:
                            raise ValueError("Record too long")
                        break
                    pos=stream.tell()
                    result=parse(line.decode("utf-8-sig"))
                    if result:
                        message,value=result
                        last=time.monotonic()
                        if value is not None:
                            history.append(value)
            status="Waiting" if last is None else ("No recent data" if time.monotonic()-last>5 else "Reading")
            title.config(text=f"{status}  /  {message}")
        except (OSError,ValueError,TypeError,KeyError):
            title.config(text="Capture unavailable or invalid")
        plot.delete("all")
        scale=max(1,max(history,default=0))
        for n,value in enumerate(history):
            x=24+n*6
            plot.create_line(x,170,x,170-148*value/scale,width=4,fill="#74d7ff")
        plot.create_text(24,185,text=f"Latest {len(history)} valid samples · peak {scale:g}" if history else "Waiting",anchor="w",fill="#bfc2cd")
        window.after(500,refresh)
    refresh()
    window.mainloop()

if __name__=="__main__":
    main()
