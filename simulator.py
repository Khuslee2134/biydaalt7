"""CPU scheduling: FCFS, non-preemptive SJF, RR. Times are integer units."""
import argparse
from collections import deque
from dataclasses import dataclass

@dataclass(frozen=True)
class Process:
    name: str
    burst: int
    arrival: int

def parse(spec):
    try:
        p = [Process(name.strip(), int(burst), int(arrival))
             for name, burst, arrival in (part.split(':') for part in spec.split(','))]
    except (ValueError, TypeError):
        raise ValueError("Use name:burst:arrival separated by commas.")
    if not p or any(not x.name or x.burst <= 0 or x.arrival < 0 for x in p):
        raise ValueError("Names must be nonempty, bursts positive, arrivals nonnegative.")
    if len({x.name for x in p}) != len(p):
        raise ValueError("Process names must be unique.")
    if any(x.name == 'IDLE' for x in p): raise ValueError("IDLE is reserved.")
    return p

def fcfs(processes):
    """Run the process that has been ready longest, until completion."""
    return _simulate(processes, lambda ready: 0, lambda remaining: remaining)

def sjf(processes):
    """Run the shortest ready process, without preemption."""
    return _simulate(processes, lambda ready: min(range(len(ready)), key=lambda i: ready[i].burst),
                     lambda remaining: remaining)

def round_robin(processes, quantum):
    """Run the first ready process for at most one time quantum."""
    if quantum <= 0:
        raise ValueError("Quantum must be positive.")
    return _simulate(processes, lambda ready: 0, lambda remaining: min(remaining, quantum))

def schedule(processes, algo, quantum=2):
    """Dispatch to a scheduling policy and return Gantt and metrics."""
    if quantum <= 0:
        raise ValueError("Quantum must be positive.")
    if algo == 'FCFS':
        return fcfs(processes)
    if algo == 'SJF':
        return sjf(processes)
    if algo == 'RR':
        return round_robin(processes, quantum)
    raise ValueError("Unknown algorithm.")

def _simulate(processes, choose, slice_length):
    pending = deque(sorted(processes, key=lambda p:p.arrival))
    if not pending: raise ValueError("At least one process is required.")
    ready = []
    remaining = {p.name:p.burst for p in processes}
    start, finish, gantt = {}, {}, []
    t = 0
    def admit():
        while pending and pending[0].arrival <= t: ready.append(pending.popleft())
    while pending or ready:
        admit()
        if not ready:
            end = pending[0].arrival
            gantt.append(('IDLE',t,end)); t=end; admit()
        i = choose(ready)
        p = ready.pop(i)
        start.setdefault(p.name,t)
        duration = slice_length(remaining[p.name])
        gantt.append((p.name,t,t+duration)); t += duration
        remaining[p.name] -= duration
        admit() # arrivals at slice end enter before the requeued process
        if remaining[p.name]: ready.append(p)
        else: finish[p.name]=t
    rows = [(p.name,p.arrival,p.burst,start[p.name],finish[p.name],
             finish[p.name]-p.arrival,finish[p.name]-p.arrival-p.burst) for p in processes]
    switches = sum(a[0]!=b[0] and 'IDLE' not in (a[0],b[0]) for a,b in zip(gantt,gantt[1:]))
    return gantt, rows, sum(r[5] for r in rows)/len(rows),sum(r[6] for r in rows)/len(rows),switches

def show(algo, data):
    gan, rows, turn, wait, switches = data
    print('\n'+algo)
    print('Gantt:', ' '.join(f'{n}[{a}-{b}]' for n,a,b in gan))
    print('Name Arr Burst Start Finish Turn Wait')
    for r in rows: print(' '.join(str(v).rjust(5) for v in r))
    print(f'Avg turnaround {turn:.2f}; avg waiting {wait:.2f}; CPU switches {switches}')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--proc',default='A:4:0,B:6:1,C:2:2,D:7:4')
    parser.add_argument('--algo',choices=['FCFS','SJF','RR','All'],default='All')
    parser.add_argument('--q',type=int,default=2)
    parser.add_argument('--html',metavar='FILE',help='Write an HTML Gantt report.')
    args=parser.parse_args()
    try:
        p=parse(args.proc)
        names=['FCFS','SJF','RR'] if args.algo=='All' else [args.algo]
        results=[(a,schedule(p,a,args.q)) for a in names]
        for a,d in results: show(a,d)
        print('\nCOMPARISON: algorithm turnaround waiting switches')
        for a,d in results: print(f'{a:5} {d[2]:8.2f} {d[3]:8.2f} {d[4]:8}')
        if args.html:
            from gantt_report import save_report
            save_report(args.html, p, args.q, results)
            print('HTML report saved to: ' + args.html)
    except (ValueError, OSError) as e: parser.error(str(e))
if __name__=='__main__': main()
