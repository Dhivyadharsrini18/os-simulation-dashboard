"""
OS Simulation Algorithms Module
Contains all CPU Scheduling, Page Replacement, Disk Scheduling, and Deadlock algorithms.
"""

# ===================== CPU SCHEDULING =====================

class CPUScheduling:

    @staticmethod
    def fcfs(processes, burst_times, arrival_times=None):
        n = len(processes)
        if arrival_times is None:
            arrival_times = [0] * n

        # Sort by arrival time
        combined = list(zip(processes, burst_times, arrival_times))
        combined.sort(key=lambda x: (x[2], x[0]))
        processes = [c[0] for c in combined]
        burst_times = [c[1] for c in combined]
        arrival_times = [c[2] for c in combined]

        completion = [0] * n
        gantt = []
        current_time = 0

        for i in range(n):
            if current_time < arrival_times[i]:
                current_time = arrival_times[i]
            gantt.append((processes[i], current_time, current_time + burst_times[i]))
            current_time += burst_times[i]
            completion[i] = current_time

        turnaround = [completion[i] - arrival_times[i] for i in range(n)]
        waiting = [turnaround[i] - burst_times[i] for i in range(n)]

        return {
            "processes": processes,
            "burst": burst_times,
            "arrival": arrival_times,
            "waiting": waiting,
            "turnaround": turnaround,
            "completion": completion,
            "gantt": gantt,
            "avg_waiting": sum(waiting) / n,
            "avg_turnaround": sum(turnaround) / n,
        }

    @staticmethod
    def sjf(processes, burst_times, arrival_times=None):
        n = len(processes)
        if arrival_times is None:
            arrival_times = [0] * n

        combined = list(zip(processes, burst_times, arrival_times))
        combined.sort(key=lambda x: (x[2], x[1]))
        processes = [c[0] for c in combined]
        burst_times = [c[1] for c in combined]
        arrival_times = [c[2] for c in combined]

        visited = [False] * n
        completion = [0] * n
        gantt = []
        current_time = 0
        completed = 0

        while completed < n:
            available = []
            for i in range(n):
                if not visited[i] and arrival_times[i] <= current_time:
                    available.append(i)
            if not available:
                current_time += 1
                continue
            idx = min(available, key=lambda x: burst_times[x])
            gantt.append((processes[idx], current_time, current_time + burst_times[idx]))
            current_time += burst_times[idx]
            completion[idx] = current_time
            visited[idx] = True
            completed += 1

        turnaround = [completion[i] - arrival_times[i] for i in range(n)]
        waiting = [turnaround[i] - burst_times[i] for i in range(n)]

        return {
            "processes": processes,
            "burst": burst_times,
            "arrival": arrival_times,
            "waiting": waiting,
            "turnaround": turnaround,
            "completion": completion,
            "gantt": gantt,
            "avg_waiting": sum(waiting) / n,
            "avg_turnaround": sum(turnaround) / n,
        }

    @staticmethod
    def srtf(processes, burst_times, arrival_times=None):
        """Shortest Remaining Time First (Preemptive SJF)"""
        n = len(processes)
        if arrival_times is None:
            arrival_times = [0] * n

        remaining = burst_times[:]
        completion = [0] * n
        gantt = []
        current_time = 0
        completed = 0
        prev_proc = -1
        prev_start = 0

        while completed < n:
            available = []
            for i in range(n):
                if arrival_times[i] <= current_time and remaining[i] > 0:
                    available.append(i)
            if not available:
                if prev_proc != -1:
                    gantt.append((processes[prev_proc], prev_start, current_time))
                    prev_proc = -1
                current_time += 1
                continue

            idx = min(available, key=lambda x: remaining[x])

            if idx != prev_proc:
                if prev_proc != -1:
                    gantt.append((processes[prev_proc], prev_start, current_time))
                prev_proc = idx
                prev_start = current_time

            remaining[idx] -= 1
            current_time += 1

            if remaining[idx] == 0:
                completion[idx] = current_time
                completed += 1
                gantt.append((processes[idx], prev_start, current_time))
                prev_proc = -1

        turnaround = [completion[i] - arrival_times[i] for i in range(n)]
        waiting = [turnaround[i] - burst_times[i] for i in range(n)]

        return {
            "processes": processes,
            "burst": burst_times,
            "arrival": arrival_times,
            "waiting": waiting,
            "turnaround": turnaround,
            "completion": completion,
            "gantt": gantt,
            "avg_waiting": sum(waiting) / n,
            "avg_turnaround": sum(turnaround) / n,
        }

    @staticmethod
    def round_robin(processes, burst_times, quantum, arrival_times=None):
        n = len(processes)
        if arrival_times is None:
            arrival_times = [0] * n

        remaining = burst_times[:]
        completion = [0] * n
        gantt = []
        current_time = 0

        while True:
            done = True
            for i in range(n):
                if remaining[i] > 0 and arrival_times[i] <= current_time:
                    done = False
                    if remaining[i] > quantum:
                        gantt.append((processes[i], current_time, current_time + quantum))
                        current_time += quantum
                        remaining[i] -= quantum
                    else:
                        gantt.append((processes[i], current_time, current_time + remaining[i]))
                        current_time += remaining[i]
                        completion[i] = current_time
                        remaining[i] = 0

            all_done = all(r == 0 for r in remaining)
            if all_done:
                break
            if done:
                current_time += 1

        turnaround = [completion[i] - arrival_times[i] for i in range(n)]
        waiting = [turnaround[i] - burst_times[i] for i in range(n)]

        return {
            "processes": processes,
            "burst": burst_times,
            "arrival": arrival_times,
            "waiting": waiting,
            "turnaround": turnaround,
            "completion": completion,
            "gantt": gantt,
            "avg_waiting": sum(waiting) / n,
            "avg_turnaround": sum(turnaround) / n,
        }

    @staticmethod
    def priority(processes, burst_times, priorities, arrival_times=None):
        n = len(processes)
        if arrival_times is None:
            arrival_times = [0] * n

        visited = [False] * n
        completion = [0] * n
        gantt = []
        current_time = 0
        completed = 0

        while completed < n:
            available = []
            for i in range(n):
                if not visited[i] and arrival_times[i] <= current_time:
                    available.append(i)
            if not available:
                current_time += 1
                continue
            idx = min(available, key=lambda x: priorities[x])
            gantt.append((processes[idx], current_time, current_time + burst_times[idx]))
            current_time += burst_times[idx]
            completion[idx] = current_time
            visited[idx] = True
            completed += 1

        turnaround = [completion[i] - arrival_times[i] for i in range(n)]
        waiting = [turnaround[i] - burst_times[i] for i in range(n)]

        return {
            "processes": processes,
            "burst": burst_times,
            "arrival": arrival_times,
            "waiting": waiting,
            "turnaround": turnaround,
            "completion": completion,
            "gantt": gantt,
            "avg_waiting": sum(waiting) / n,
            "avg_turnaround": sum(turnaround) / n,
        }


# ===================== PAGE REPLACEMENT =====================

class PageReplacement:

    @staticmethod
    def fifo(pages, capacity):
        memory = []
        faults = 0
        hits = 0
        history = []
        fault_flags = []

        for page in pages:
            if page in memory:
                hits += 1
                fault_flags.append(False)
            else:
                if len(memory) < capacity:
                    memory.append(page)
                else:
                    memory.pop(0)
                    memory.append(page)
                faults += 1
                fault_flags.append(True)
            history.append(list(memory))

        return {
            "faults": faults,
            "hits": hits,
            "hit_ratio": hits / len(pages) * 100 if pages else 0,
            "fault_ratio": faults / len(pages) * 100 if pages else 0,
            "history": history,
            "fault_flags": fault_flags,
        }

    @staticmethod
    def lru(pages, capacity):
        memory = []
        faults = 0
        hits = 0
        history = []
        fault_flags = []

        for page in pages:
            if page in memory:
                hits += 1
                memory.remove(page)
                memory.append(page)
                fault_flags.append(False)
            else:
                if len(memory) < capacity:
                    memory.append(page)
                else:
                    memory.pop(0)
                    memory.append(page)
                faults += 1
                fault_flags.append(True)
            history.append(list(memory))

        return {
            "faults": faults,
            "hits": hits,
            "hit_ratio": hits / len(pages) * 100 if pages else 0,
            "fault_ratio": faults / len(pages) * 100 if pages else 0,
            "history": history,
            "fault_flags": fault_flags,
        }

    @staticmethod
    def optimal(pages, capacity):
        memory = []
        faults = 0
        hits = 0
        history = []
        fault_flags = []

        for i, page in enumerate(pages):
            if page in memory:
                hits += 1
                fault_flags.append(False)
            else:
                if len(memory) < capacity:
                    memory.append(page)
                else:
                    farthest = -1
                    farthest_idx = -1
                    for j in range(len(memory)):
                        if memory[j] not in pages[i + 1:]:
                            farthest_idx = j
                            break
                        else:
                            idx = pages[i + 1:].index(memory[j])
                            if idx > farthest:
                                farthest = idx
                                farthest_idx = j
                    memory[farthest_idx] = page
                faults += 1
                fault_flags.append(True)
            history.append(list(memory))

        return {
            "faults": faults,
            "hits": hits,
            "hit_ratio": hits / len(pages) * 100 if pages else 0,
            "fault_ratio": faults / len(pages) * 100 if pages else 0,
            "history": history,
            "fault_flags": fault_flags,
        }


# ===================== DISK SCHEDULING =====================

class DiskScheduling:

    @staticmethod
    def fcfs(requests, initial_head):
        sequence = [initial_head] + requests
        total = sum(abs(sequence[i] - sequence[i - 1]) for i in range(1, len(sequence)))
        return {"sequence": sequence, "movement": total}

    @staticmethod
    def sstf(requests, initial_head):
        reqs = requests[:]
        sequence = [initial_head]
        current = initial_head
        total = 0

        while reqs:
            closest = min(reqs, key=lambda x: abs(x - current))
            total += abs(closest - current)
            sequence.append(closest)
            current = closest
            reqs.remove(closest)

        return {"sequence": sequence, "movement": total}

    @staticmethod
    def scan(requests, initial_head, disk_size=200, direction="up"):
        reqs = sorted(requests)
        left = [r for r in reqs if r < initial_head]
        right = [r for r in reqs if r >= initial_head]

        if direction == "up":
            sequence = [initial_head] + right + [disk_size - 1] + left[::-1]
        else:
            sequence = [initial_head] + left[::-1] + [0] + right

        # Remove consecutive duplicates
        final = [sequence[0]]
        for s in sequence[1:]:
            if s != final[-1]:
                final.append(s)

        total = sum(abs(final[i] - final[i - 1]) for i in range(1, len(final)))
        return {"sequence": final, "movement": total}

    @staticmethod
    def cscan(requests, initial_head, disk_size=200):
        """Circular SCAN"""
        reqs = sorted(requests)
        left = [r for r in reqs if r < initial_head]
        right = [r for r in reqs if r >= initial_head]

        sequence = [initial_head] + right + [disk_size - 1, 0] + left

        final = [sequence[0]]
        for s in sequence[1:]:
            if s != final[-1]:
                final.append(s)

        total = sum(abs(final[i] - final[i - 1]) for i in range(1, len(final)))
        return {"sequence": final, "movement": total}


# ===================== DEADLOCK (BANKER'S ALGORITHM) =====================

class Deadlock:

    @staticmethod
    def bankers(allocation, maximum, available):
        n_proc = len(allocation)
        n_res = len(available)

        need = [
            [maximum[i][j] - allocation[i][j] for j in range(n_res)]
            for i in range(n_proc)
        ]
        work = available[:]
        finish = [False] * n_proc
        safe_sequence = []
        steps = []

        while len(safe_sequence) < n_proc:
            allocated_in_pass = False
            for p in range(n_proc):
                if not finish[p]:
                    can_alloc = all(need[p][r] <= work[r] for r in range(n_res))
                    if can_alloc:
                        step_info = {
                            "process": p,
                            "need": need[p][:],
                            "work_before": work[:],
                            "work_after": [work[r] + allocation[p][r] for r in range(n_res)],
                        }
                        for r in range(n_res):
                            work[r] += allocation[p][r]
                        finish[p] = True
                        safe_sequence.append(p)
                        allocated_in_pass = True
                        steps.append(step_info)

            if not allocated_in_pass:
                return {"safe": False, "sequence": [], "steps": steps, "need": need}

        return {"safe": True, "sequence": safe_sequence, "steps": steps, "need": need}
