"""Compare the simulator with a locally supplied teacher gantt.ps1.
No teacher code is included or copied. Python 3.10+; Windows PowerShell or pwsh.
"""
import argparse
import hashlib
import re
import shutil
import subprocess
from pathlib import Path
from simulator import parse, schedule

CASES = [
    ("variant4", "A:4:0,B:6:1,C:2:2,D:7:4", 2),
    ("simultaneous", "A:3:0,B:2:0,C:1:0", 1),
    ("idle", "A:2:2,B:1:6", 2),
]
ALGORITHMS = ("FCFS", "SJF", "RR")
# Manually traced from the separately supplied teacher script's selection rules.
# These are expected Gantt segments, not actual PowerShell execution logs.
TRACE = {
    "variant4": [
        "A:0:4,B:4:10,C:10:12,D:12:19",
        "A:0:4,C:4:6,B:6:12,D:12:19",
        "A:0:2,B:2:4,C:4:6,A:6:8,D:8:10,B:10:12,D:12:14,B:14:16,D:16:19",
    ],
    "simultaneous": [
        "A:0:3,B:3:5,C:5:6",
        "C:0:1,B:1:3,A:3:6",
        "A:0:1,B:1:2,C:2:3,A:3:4,B:4:5,A:5:6",
    ],
    "idle": ["IDLE:0:2,A:2:4,IDLE:4:6,B:6:7"] * 3,
}

def merge(segments):
    out = []
    for name, start, end in segments:
        if out and out[-1][0] == name and out[-1][2] == start:
            out[-1] = (name, out[-1][1], end)
        else:
            out.append((name, start, end))
    return out

def trace_values(case, algo_index, processes):
    seg = [(name, int(a), int(b)) for name, a, b in
           (s.split(":") for s in TRACE[case][algo_index].split(","))]
    rows = []
    for p in processes:
        mine = [s for s in seg if s[0] == p.name]
        start, finish = mine[0][1], mine[-1][2]
        turn = finish - p.arrival
        rows.append((p.name, p.arrival, p.burst, start, finish, turn, turn - p.burst))
    return seg, rows, f"{sum(r[5] for r in rows)/len(rows):.2f}", f"{sum(r[6] for r in rows)/len(rows):.2f}", sum(s[0] != "IDLE" for s in seg) - 1

def read_teacher_output(output):
    # Actual PowerShell output has three Gantt sections followed by COMPARISON.
    blocks = re.split(r"(?m)^Gantt:\s*", output)[1:]
    if len(blocks) != 3:
        raise ValueError("Expected 3 Gantt sections in teacher output.")
    values = []
    for algo, block in zip(ALGORITHMS, blocks):
        line = block.splitlines()[0]
        seg = [("IDLE" if n == "-" else n, int(a), int(b))
               for n, a, b in re.findall(r"\|\s*([A-Z0-9-]+)\s+(\d+)-(\d+)\s*(?=\|)", line)]
        rows = [(m[0], *(int(x) for x in m[1:])) for m in
                re.findall(r"(?m)^([A-Z][A-Z0-9]*)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$", block)]
        avg = re.search(r"(?m)^avg\s+(\d+\.\d+)\s+(\d+\.\d+)\s*$", block)
        switch = re.search(rf"(?m)^{algo}\s+\d+\.\d+\s+\d+\.\d+\s+(\d+)\s*$", output)
        if not seg or not rows or not avg or not switch:
            raise ValueError(f"Cannot parse {algo}; inspect the raw log.")
        values.append((seg, rows, avg[1], avg[2], int(switch[1])))
    return values

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("teacher", nargs="?", help="Path to original gantt.ps1")
    ap.add_argument("--trace", action="store_true", help="Manual source trace only; does not execute PowerShell")
    ap.add_argument("--out", default="teacher_outputs")
    args = ap.parse_args()
    shell = shutil.which("pwsh") or shutil.which("powershell")
    if not args.trace:
        if not args.teacher:
            ap.error("Supply the teacher's original gantt.ps1, or use --trace.")
        script = Path(args.teacher).resolve()
        if not script.is_file():
            ap.error(f"Teacher script not found: {script}")
        if not shell:
            ap.error("PowerShell unavailable. Install/use Windows PowerShell, or run --trace for source-trace comparison.")
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        print(f"ACTUAL teacher execution; SHA256={hashlib.sha256(script.read_bytes()).hexdigest()}")
    else:
        print("SOURCE TRACE ONLY — no PowerShell execution")
    all_ok = True
    for name, spec, q in CASES:
        processes = parse(spec)
        actual = None
        if not args.trace:
            job = subprocess.run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass",
                                  "-File", str(script), "-Algo", "All", "-Q", str(q), "-Proc", spec],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                 encoding="utf-8", errors="replace", timeout=30)
            (out / f"{name}.txt").write_text(job.stdout, encoding="utf-8")
            if job.returncode:
                raise SystemExit(f"{name} failed; see {out / (name + '.txt')}")
            actual = read_teacher_output(job.stdout)
        for i, algo in enumerate(ALGORITHMS):
            ours = schedule(processes, algo, q)
            ref = trace_values(name, i, processes) if args.trace else actual[i]
            ok = (merge(ours[0]), ours[1], f"{ours[2]:.2f}", f"{ours[3]:.2f}") == ref[:4]
            all_ok &= ok
            print(f"{name:14} {algo:4} {'MATCH' if ok else 'DIFF ':5} "
                  f"ours={ours[2]:.2f}/{ours[3]:.2f} reference={ref[2]}/{ref[3]} "
                  f"switches ours={ours[4]} reference={ref[4]}")
    print("ALL 9 core comparisons match" if all_ok else "Differences found; check logs.")
    return 0 if all_ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
