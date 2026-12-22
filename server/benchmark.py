"""Collect anonymous timing records from a local llama-server."""
import json, time, sys
from urllib.request import Request, urlopen

def measure(prompt, port=8080):
    body = json.dumps(dict(messages=[dict(role="user",content=prompt)],
                     temperature=0,stream=True,max_tokens=128,cache_prompt=False)).encode()
    req = Request(f"http://127.0.0.1:{port}/v1/chat/completions",body,{"Content-Type":"application/json"})
    start = time.monotonic()
    first = rate = None
    with urlopen(req,timeout=300) as response:
        for line in response:
            if not line.startswith(b"data:"):
                continue
            data=line[5:].strip()
            if data==b"[DONE]":
                break
            event=json.loads(data)
            for choice in event.get("choices",[]):
                if first is None and choice.get("delta",{}).get("content"):
                    first=round((time.monotonic()-start)*1000,2)
            if "timings" in event:
                rate=event["timings"].get("predicted_per_second")
    if first is None:
        raise ValueError("No output")
    return dict(first_ms=first,tokens_per_second=rate,elapsed_ms=round((time.monotonic()-start)*1000,2))

if __name__=="__main__":
    threads=int(sys.argv[1])
    for i in range(11):
        row=dict(trial=i,threads=threads,warmup=i==0)
        try:
            row.update(measure("Explain how to measure the performance of a small language model."))
        except (ValueError,OSError) as exc:
            row["error"]=type(exc).__name__
        print(json.dumps(row),flush=True)
