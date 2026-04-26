"""
Premium OS Simulation Dashboard
A stunning, feature-packed Operating System simulator with real-time
graphical analysis, algorithm comparisons, and a cyberpunk neon aesthetic.
"""

import customtkinter as ctk
from tkinter import messagebox
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import FancyBboxPatch
import matplotlib.ticker as mticker
from algorithms import CPUScheduling, PageReplacement, DiskScheduling, Deadlock

# ======================== THEME ========================

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

NEON = {
    "bg_dark":    "#0A0A0F",
    "bg_card":    "#12121C",
    "cyan":       "#00F0FF",
    "pink":       "#FF0080",
    "purple":     "#B829EA",
    "lime":       "#39FF14",
    "yellow":     "#FFE600",
    "orange":     "#FF5500",
    "red":        "#FF3344",
    "white":      "#F0F0F0",
    "blue":       "#4488FF",
    "teal":       "#00C9A7",
}

GANTT_COLORS = ["#FF0080", "#00F0FF", "#39FF14", "#B829EA", "#FFE600",
                "#FF5500", "#4488FF", "#00C9A7", "#FF3344", "#FFA0D0"]


# ======================== MAIN APP ========================

class OSSimulator(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("OS Simulation Dashboard  |  Premium Edition")
        self.geometry("1200x820")
        self.minsize(1100, 750)

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ---- Header ----
        header = ctk.CTkFrame(self, fg_color=NEON["bg_card"], corner_radius=0, height=60)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        ctk.CTkLabel(
            header,
            text="  OS  SIMULATION  DASHBOARD  ",
            font=("Consolas", 22, "bold"),
            text_color=NEON["cyan"],
        ).pack(side="left", padx=20, pady=10)
        ctk.CTkLabel(
            header,
            text="CPU  |  Memory  |  Disk  |  Deadlock",
            font=("Consolas", 13),
            text_color=NEON["pink"],
        ).pack(side="right", padx=20)

        # ---- Tabs ----
        self.tabview = ctk.CTkTabview(self, fg_color=NEON["bg_dark"],
                                       segmented_button_selected_color=NEON["pink"],
                                       segmented_button_unselected_color=NEON["bg_card"],
                                       segmented_button_selected_hover_color=NEON["purple"])
        self.tabview.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="nsew")

        self.tab_cpu  = self.tabview.add("  CPU SCHEDULING  ")
        self.tab_page = self.tabview.add("  PAGE REPLACEMENT  ")
        self.tab_disk = self.tabview.add("  DISK SCHEDULING  ")
        self.tab_dead = self.tabview.add("  BANKER'S ALGORITHM  ")

        self._build_cpu_tab()
        self._build_page_tab()
        self._build_disk_tab()
        self._build_deadlock_tab()

        # Store comparison history
        self.cpu_history = {}
        self.page_history = {}
        self.disk_history = {}

    # ────────────────────────────────────────────────────
    #  HELPER: styled entry
    # ────────────────────────────────────────────────────
    def _entry(self, parent, placeholder, width=160):
        return ctk.CTkEntry(parent, placeholder_text=placeholder, width=width,
                            fg_color="#1A1A2E", border_color=NEON["purple"],
                            border_width=2, text_color=NEON["white"],
                            placeholder_text_color="#555577",
                            font=("Consolas", 13))

    def _btn(self, parent, text, command, color):
        return ctk.CTkButton(parent, text=text, command=command,
                             fg_color=color, hover_color=self._darken(color),
                             text_color="black" if color in [NEON["cyan"], NEON["lime"], NEON["yellow"]] else "white",
                             font=("Arial", 13, "bold"), corner_radius=10,
                             height=38, width=120)

    @staticmethod
    def _darken(hex_color, factor=0.7):
        hex_color = hex_color.lstrip('#')
        r, g, b = [int(hex_color[i:i+2], 16) for i in (0, 2, 4)]
        return f"#{int(r*factor):02x}{int(g*factor):02x}{int(b*factor):02x}"

    def _clear_frame(self, frame):
        for w in frame.winfo_children():
            w.destroy()

    def _setup_tags(self, textbox):
        """Configure color tags on a textbox for multi-colored output."""
        textbox.tag_config("border",  foreground=NEON["purple"])
        textbox.tag_config("border2", foreground=NEON["cyan"])
        textbox.tag_config("header",  foreground=NEON["pink"], font=("Consolas", 13, "bold"))
        textbox.tag_config("title",   foreground=NEON["cyan"], font=("Consolas", 14, "bold"))
        textbox.tag_config("label",   foreground=NEON["yellow"])
        textbox.tag_config("value",   foreground=NEON["lime"])
        textbox.tag_config("data",    foreground=NEON["white"])
        textbox.tag_config("best",    foreground=NEON["lime"], font=("Consolas", 14, "bold"))
        textbox.tag_config("fault",   foreground=NEON["pink"])
        textbox.tag_config("hit",     foreground=NEON["cyan"])
        textbox.tag_config("warn",    foreground=NEON["red"], font=("Consolas", 14, "bold"))
        textbox.tag_config("orange",  foreground=NEON["orange"])
        textbox.tag_config("teal",    foreground=NEON["teal"])

    def _put(self, textbox, text, tag=None):
        """Insert text into textbox with an optional color tag."""
        if tag:
            textbox.insert("end", text, tag)
        else:
            textbox.insert("end", text)

    # ================================================================
    #                      CPU  SCHEDULING  TAB
    # ================================================================
    def _build_cpu_tab(self):
        self.tab_cpu.grid_columnconfigure(0, weight=1)
        self.tab_cpu.grid_rowconfigure(2, weight=1)

        # ---- Inputs ----
        inp = ctk.CTkFrame(self.tab_cpu, fg_color=NEON["bg_card"], corner_radius=12)
        inp.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        labels = ["Processes:", "Burst Times:", "Arrival Times:", "Quantum (RR):", "Priorities:"]
        placeholders = ["1 2 3 4", "6 8 7 3", "0 1 2 3 (opt)", "2", "2 1 3 4 (opt)"]
        self.cpu_entries = []
        for i, (lbl, ph) in enumerate(zip(labels, placeholders)):
            ctk.CTkLabel(inp, text=lbl, text_color=NEON["cyan"],
                         font=("Consolas", 12, "bold")).grid(row=0, column=i*2, padx=(12,2), pady=10)
            e = self._entry(inp, ph, width=130)
            e.grid(row=0, column=i*2+1, padx=(2,8), pady=10)
            self.cpu_entries.append(e)

        # ---- Buttons ----
        btns = ctk.CTkFrame(self.tab_cpu, fg_color="transparent")
        btns.grid(row=1, column=0, pady=5)

        algos = [
            ("FCFS",         NEON["cyan"],   "fcfs"),
            ("SJF",          NEON["pink"],   "sjf"),
            ("SRTF",         NEON["orange"], "srtf"),
            ("Round Robin",  NEON["purple"], "rr"),
            ("Priority",     NEON["lime"],   "priority"),
            ("Compare All",  NEON["yellow"], "compare"),
        ]
        for text, color, algo in algos:
            self._btn(btns, text, lambda a=algo: self._run_cpu(a), color).pack(side="left", padx=6)

        # ---- Output area (two panes: text + graph) ----
        output = ctk.CTkFrame(self.tab_cpu, fg_color="transparent")
        output.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")
        output.grid_columnconfigure(0, weight=1)
        output.grid_columnconfigure(1, weight=2)
        output.grid_rowconfigure(0, weight=1)

        self.cpu_text = ctk.CTkTextbox(output, fg_color=NEON["bg_card"],
                                        text_color=NEON["lime"],
                                        font=("Consolas", 12, "bold"),
                                        border_color=NEON["purple"], border_width=2,
                                        corner_radius=12, width=340)
        self.cpu_text.grid(row=0, column=0, sticky="nsew", padx=(0,5))

        self.cpu_graph = ctk.CTkFrame(output, fg_color=NEON["bg_card"],
                                       corner_radius=12, border_color=NEON["cyan"],
                                       border_width=2)
        self.cpu_graph.grid(row=0, column=1, sticky="nsew", padx=(5,0))

    def _run_cpu(self, algo):
        try:
            procs = list(map(int, self.cpu_entries[0].get().split()))
            bursts = list(map(int, self.cpu_entries[1].get().split()))
            arrival_text = self.cpu_entries[2].get().strip()
            arrivals = list(map(int, arrival_text.split())) if arrival_text else None

            if len(procs) != len(bursts):
                raise ValueError("Process count must match burst times count")

            if algo == "compare":
                self._compare_cpu(procs, bursts, arrivals)
                return

            if algo == "fcfs":
                res = CPUScheduling.fcfs(procs, bursts, arrivals)
            elif algo == "sjf":
                res = CPUScheduling.sjf(procs, bursts, arrivals)
            elif algo == "srtf":
                res = CPUScheduling.srtf(procs, bursts, arrivals)
            elif algo == "rr":
                q = int(self.cpu_entries[3].get())
                res = CPUScheduling.round_robin(procs, bursts, q, arrivals)
            elif algo == "priority":
                pris = list(map(int, self.cpu_entries[4].get().split()))
                res = CPUScheduling.priority(procs, bursts, pris, arrivals)

            self.cpu_history[algo.upper()] = res

            # ---- Text output ----
            self.cpu_text.delete("1.0", "end")
            self.cpu_text.insert("end", f"\n   {algo.upper()} SCHEDULING\n\n")

            c = [6, 5, 5, 5, 5, 5]
            h = ["Proc", "BT", "AT", "WT", "TAT", "CT"]
            top = "  ┌" + "┬".join("─"*w for w in c) + "┐\n"
            mid = "  ├" + "┼".join("─"*w for w in c) + "┤\n"
            bot = "  └" + "┴".join("─"*w for w in c) + "┘\n"
            def mkrow(vals):
                return "  │" + "│".join(f"{str(v):^{c[i]}}" for i, v in enumerate(vals)) + "│\n"

            self.cpu_text.insert("end", top)
            self.cpu_text.insert("end", mkrow(h))
            self.cpu_text.insert("end", mid)
            for i in range(len(res["processes"])):
                self.cpu_text.insert("end", mkrow([
                    f"P{res['processes'][i]}",
                    res['burst'][i], res['arrival'][i],
                    res['waiting'][i], res['turnaround'][i],
                    res['completion'][i]
                ]))
            self.cpu_text.insert("end", bot)

            self.cpu_text.insert("end", f"\n  ╔══════════════════════════╗\n")
            self.cpu_text.insert("end", f"  ║  Avg WT   :  {res['avg_waiting']:>6.2f}     ║\n")
            self.cpu_text.insert("end", f"  ║  Avg TAT  :  {res['avg_turnaround']:>6.2f}     ║\n")
            self.cpu_text.insert("end", f"  ║  CPU Util  :  100%       ║\n")
            self.cpu_text.insert("end", f"  ║  Thru-put :  {len(procs)/max(res['completion']):>6.2f}     ║\n")
            self.cpu_text.insert("end", f"  ╚══════════════════════════╝\n")

            # ---- Gantt Chart ----
            self._draw_gantt(res["gantt"])

        except Exception as e:
            messagebox.showerror("Input Error", str(e))

    def _draw_gantt(self, gantt):
        self._clear_frame(self.cpu_graph)
        fig, ax = plt.subplots(figsize=(7, 2.5))
        fig.patch.set_facecolor(NEON["bg_card"])
        ax.set_facecolor(NEON["bg_dark"])

        for idx, (p, s, e) in enumerate(gantt):
            c = GANTT_COLORS[p % len(GANTT_COLORS)]
            ax.barh(0, e - s, left=s, height=0.5, color=c, edgecolor="white", linewidth=1.5)
            ax.text(s + (e - s) / 2, 0, f"P{p}", ha="center", va="center",
                    color="white", fontweight="bold", fontsize=9)
            ax.text(s, -0.45, str(s), ha="center", va="top", color=NEON["cyan"], fontsize=7)
        if gantt:
            ax.text(gantt[-1][2], -0.45, str(gantt[-1][2]), ha="center", va="top",
                    color=NEON["cyan"], fontsize=7)

        ax.set_yticks([])
        ax.set_xlabel("Time Units", color=NEON["yellow"], fontsize=10, fontweight="bold")
        ax.set_title("GANTT  CHART", color=NEON["pink"], fontsize=12, fontweight="bold")
        ax.tick_params(colors=NEON["lime"])
        ax.spines["bottom"].set_color(NEON["purple"])
        for sp in ["top", "left", "right"]:
            ax.spines[sp].set_visible(False)

        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.cpu_graph)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _compare_cpu(self, procs, bursts, arrivals):
        """Run all algorithms and show a comparison bar chart."""
        results = {}
        try:
            results["FCFS"] = CPUScheduling.fcfs(procs, bursts, arrivals)
            results["SJF"] = CPUScheduling.sjf(procs, bursts, arrivals)
            results["SRTF"] = CPUScheduling.srtf(procs, bursts, arrivals)
            q_text = self.cpu_entries[3].get().strip()
            if q_text:
                results["RR"] = CPUScheduling.round_robin(procs, bursts, int(q_text), arrivals)
            pr_text = self.cpu_entries[4].get().strip()
            if pr_text:
                pris = list(map(int, pr_text.split()))
                results["PRIORITY"] = CPUScheduling.priority(procs, bursts, pris, arrivals)
        except:
            pass

        if not results:
            return

        self.cpu_text.delete("1.0", "end")
        self.cpu_text.insert("end", "\n   ALGORITHM  COMPARISON\n\n")

        # Box-drawing table
        w1, w2, w3 = 12, 10, 10
        top    = f"  ┌{'─'*w1}┬{'─'*w2}┬{'─'*w3}┐\n"
        mid    = f"  ├{'─'*w1}┼{'─'*w2}┼{'─'*w3}┤\n"
        bot    = f"  └{'─'*w1}┴{'─'*w2}┴{'─'*w3}┘\n"
        def row(a, b, c):
            return f"  │{a:^{w1}}│{b:^{w2}}│{c:^{w3}}│\n"

        self.cpu_text.insert("end", top)
        self.cpu_text.insert("end", row("Algorithm", "Avg WT", "Avg TAT"))
        self.cpu_text.insert("end", mid)
        for name, r in results.items():
            self.cpu_text.insert("end", row(name, f"{r['avg_waiting']:.2f}", f"{r['avg_turnaround']:.2f}"))
        self.cpu_text.insert("end", bot)

        winner = min(results, key=lambda k: results[k]["avg_waiting"])
        self.cpu_text.insert("end", f"\n   BEST:  {winner}\n")
        self.cpu_text.insert("end", f"   (Lowest Avg Waiting Time)\n")

        # ---- Comparison Bar Chart ----
        self._clear_frame(self.cpu_graph)
        fig, ax = plt.subplots(figsize=(7, 3))
        fig.patch.set_facecolor(NEON["bg_card"])
        ax.set_facecolor(NEON["bg_dark"])

        names = list(results.keys())
        avg_wt = [results[n]["avg_waiting"] for n in names]
        avg_tat = [results[n]["avg_turnaround"] for n in names]
        x = range(len(names))
        w = 0.35

        bars1 = ax.bar([i - w/2 for i in x], avg_wt, w, color=NEON["cyan"], label="Avg WT", edgecolor="white")
        bars2 = ax.bar([i + w/2 for i in x], avg_tat, w, color=NEON["pink"], label="Avg TAT", edgecolor="white")

        ax.set_xticks(list(x))
        ax.set_xticklabels(names, color=NEON["lime"], fontweight="bold")
        ax.set_ylabel("Time", color=NEON["yellow"], fontweight="bold")
        ax.set_title("ALGORITHM  COMPARISON", color=NEON["cyan"], fontsize=13, fontweight="bold")
        ax.legend(facecolor=NEON["bg_card"], edgecolor=NEON["purple"],
                  labelcolor=NEON["white"], fontsize=9)
        ax.tick_params(colors=NEON["white"])
        for sp in ax.spines.values():
            sp.set_color(NEON["purple"])
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.cpu_graph)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # ================================================================
    #                    PAGE  REPLACEMENT  TAB
    # ================================================================
    def _build_page_tab(self):
        self.tab_page.grid_columnconfigure(0, weight=1)
        self.tab_page.grid_rowconfigure(2, weight=1)

        inp = ctk.CTkFrame(self.tab_page, fg_color=NEON["bg_card"], corner_radius=12)
        inp.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(inp, text="Reference String:", text_color=NEON["cyan"],
                     font=("Consolas", 12, "bold")).grid(row=0, column=0, padx=12, pady=10)
        self.page_ref = self._entry(inp, "7 0 1 2 0 3 0 4 2 3", width=250)
        self.page_ref.grid(row=0, column=1, padx=5, pady=10)

        ctk.CTkLabel(inp, text="Frames:", text_color=NEON["cyan"],
                     font=("Consolas", 12, "bold")).grid(row=0, column=2, padx=12, pady=10)
        self.page_frames = self._entry(inp, "3", width=80)
        self.page_frames.grid(row=0, column=3, padx=5, pady=10)

        btns = ctk.CTkFrame(self.tab_page, fg_color="transparent")
        btns.grid(row=1, column=0, pady=5)
        for text, color, algo in [
            ("FIFO", NEON["pink"], "fifo"),
            ("LRU", NEON["cyan"], "lru"),
            ("OPTIMAL", NEON["lime"], "optimal"),
            ("Compare All", NEON["yellow"], "compare"),
        ]:
            self._btn(btns, text, lambda a=algo: self._run_page(a), color).pack(side="left", padx=6)

        output = ctk.CTkFrame(self.tab_page, fg_color="transparent")
        output.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")
        output.grid_columnconfigure(0, weight=1)
        output.grid_columnconfigure(1, weight=2)
        output.grid_rowconfigure(0, weight=1)

        self.page_text = ctk.CTkTextbox(output, fg_color=NEON["bg_card"],
                                         text_color=NEON["yellow"],
                                         font=("Consolas", 12, "bold"),
                                         border_color=NEON["cyan"], border_width=2,
                                         corner_radius=12, width=340)
        self.page_text.grid(row=0, column=0, sticky="nsew", padx=(0,5))

        self.page_graph = ctk.CTkFrame(output, fg_color=NEON["bg_card"],
                                        corner_radius=12, border_color=NEON["pink"],
                                        border_width=2)
        self.page_graph.grid(row=0, column=1, sticky="nsew", padx=(5,0))

    def _run_page(self, algo):
        try:
            pages = list(map(int, self.page_ref.get().split()))
            frames = int(self.page_frames.get())

            if algo == "compare":
                self._compare_page(pages, frames)
                return

            runner = {"fifo": PageReplacement.fifo, "lru": PageReplacement.lru,
                      "optimal": PageReplacement.optimal}
            res = runner[algo](pages, frames)

            self.page_text.delete("1.0", "end")
            self.page_text.insert("end", f"  ALGORITHM: {algo.upper()}\n")
            self.page_text.insert("end", "=" * 38 + "\n")
            self.page_text.insert("end", f"  Total Page Faults : {res['faults']}\n")
            self.page_text.insert("end", f"  Total Page Hits   : {res['hits']}\n")
            self.page_text.insert("end", f"  Hit Ratio         : {res['hit_ratio']:.1f}%\n")
            self.page_text.insert("end", f"  Fault Ratio       : {res['fault_ratio']:.1f}%\n")
            self.page_text.insert("end", "=" * 38 + "\n\n")
            for i, (step, fault) in enumerate(zip(res["history"], res["fault_flags"])):
                tag = " FAULT" if fault else " HIT"
                self.page_text.insert("end", f"  Step {i+1:>2} | Page {pages[i]:>2} | {str(step):<16} |{tag}\n")

            # ---- Fault/Hit pie chart ----
            self._clear_frame(self.page_graph)
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 3))
            fig.patch.set_facecolor(NEON["bg_card"])

            # Pie chart
            ax1.set_facecolor(NEON["bg_dark"])
            ax1.pie([res["faults"], res["hits"]],
                    labels=["Faults", "Hits"],
                    colors=[NEON["pink"], NEON["cyan"]],
                    autopct="%1.1f%%", startangle=90,
                    textprops={"color": NEON["white"], "fontweight": "bold"},
                    wedgeprops={"edgecolor": "white", "linewidth": 2})
            ax1.set_title("Hit / Fault Ratio", color=NEON["yellow"], fontweight="bold")

            # Fault timeline
            ax2.set_facecolor(NEON["bg_dark"])
            colors = [NEON["pink"] if f else NEON["cyan"] for f in res["fault_flags"]]
            ax2.bar(range(len(pages)), [1]*len(pages), color=colors, edgecolor="white", linewidth=0.5)
            ax2.set_xticks(range(len(pages)))
            ax2.set_xticklabels(pages, color=NEON["lime"], fontsize=7)
            ax2.set_yticks([])
            ax2.set_title("Fault Timeline", color=NEON["yellow"], fontweight="bold")
            ax2.set_xlabel("Page Reference", color=NEON["cyan"], fontsize=9)
            for sp in ax2.spines.values():
                sp.set_color(NEON["purple"])
            fig.tight_layout()

            canvas = FigureCanvasTkAgg(fig, master=self.page_graph)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

        except Exception as e:
            messagebox.showerror("Input Error", str(e))

    def _compare_page(self, pages, frames):
        results = {
            "FIFO": PageReplacement.fifo(pages, frames),
            "LRU": PageReplacement.lru(pages, frames),
            "OPTIMAL": PageReplacement.optimal(pages, frames),
        }

        self.page_text.delete("1.0", "end")
        self.page_text.insert("end", "\n   PAGE REPLACEMENT  COMPARISON\n\n")

        w1, w2, w3, w4 = 10, 8, 8, 8
        top = f"  ┌{'─'*w1}┬{'─'*w2}┬{'─'*w3}┬{'─'*w4}┐\n"
        mid = f"  ├{'─'*w1}┼{'─'*w2}┼{'─'*w3}┼{'─'*w4}┤\n"
        bot = f"  └{'─'*w1}┴{'─'*w2}┴{'─'*w3}┴{'─'*w4}┘\n"
        def row(a, b, c, d):
            return f"  │{a:^{w1}}│{b:^{w2}}│{c:^{w3}}│{d:^{w4}}│\n"

        self.page_text.insert("end", top)
        self.page_text.insert("end", row("Algo", "Faults", "Hits", "Hit%"))
        self.page_text.insert("end", mid)
        for name, r in results.items():
            self.page_text.insert("end", row(name, str(r['faults']), str(r['hits']), f"{r['hit_ratio']:.1f}"))
        self.page_text.insert("end", bot)

        best = min(results, key=lambda k: results[k]["faults"])
        self.page_text.insert("end", f"\n   BEST:  {best}\n")
        self.page_text.insert("end", f"   (Fewest Page Faults)\n")

        self._clear_frame(self.page_graph)
        fig, ax = plt.subplots(figsize=(7, 3))
        fig.patch.set_facecolor(NEON["bg_card"])
        ax.set_facecolor(NEON["bg_dark"])

        names = list(results.keys())
        faults = [results[n]["faults"] for n in names]
        hits = [results[n]["hits"] for n in names]
        x = range(len(names))
        w = 0.35

        ax.bar([i - w/2 for i in x], faults, w, color=NEON["pink"], label="Faults", edgecolor="white")
        ax.bar([i + w/2 for i in x], hits, w, color=NEON["cyan"], label="Hits", edgecolor="white")

        ax.set_xticks(list(x))
        ax.set_xticklabels(names, color=NEON["lime"], fontweight="bold")
        ax.set_ylabel("Count", color=NEON["yellow"], fontweight="bold")
        ax.set_title("PAGE REPLACEMENT COMPARISON", color=NEON["cyan"], fontsize=13, fontweight="bold")
        ax.legend(facecolor=NEON["bg_card"], edgecolor=NEON["purple"],
                  labelcolor=NEON["white"])
        ax.tick_params(colors=NEON["white"])
        for sp in ax.spines.values():
            sp.set_color(NEON["purple"])
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.page_graph)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # ================================================================
    #                     DISK  SCHEDULING  TAB
    # ================================================================
    def _build_disk_tab(self):
        self.tab_disk.grid_columnconfigure(0, weight=1)
        self.tab_disk.grid_rowconfigure(2, weight=1)

        inp = ctk.CTkFrame(self.tab_disk, fg_color=NEON["bg_card"], corner_radius=12)
        inp.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(inp, text="Disk Requests:", text_color=NEON["cyan"],
                     font=("Consolas", 12, "bold")).grid(row=0, column=0, padx=12, pady=10)
        self.disk_req = self._entry(inp, "82 170 43 140 24 16 190", width=250)
        self.disk_req.grid(row=0, column=1, padx=5, pady=10)

        ctk.CTkLabel(inp, text="Initial Head:", text_color=NEON["cyan"],
                     font=("Consolas", 12, "bold")).grid(row=0, column=2, padx=12, pady=10)
        self.disk_head = self._entry(inp, "50", width=80)
        self.disk_head.grid(row=0, column=3, padx=5, pady=10)

        btns = ctk.CTkFrame(self.tab_disk, fg_color="transparent")
        btns.grid(row=1, column=0, pady=5)
        for text, color, algo in [
            ("FCFS", NEON["cyan"], "fcfs"),
            ("SSTF", NEON["pink"], "sstf"),
            ("SCAN", NEON["purple"], "scan"),
            ("C-SCAN", NEON["orange"], "cscan"),
            ("Compare All", NEON["yellow"], "compare"),
        ]:
            self._btn(btns, text, lambda a=algo: self._run_disk(a), color).pack(side="left", padx=6)

        output = ctk.CTkFrame(self.tab_disk, fg_color="transparent")
        output.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")
        output.grid_columnconfigure(0, weight=1)
        output.grid_columnconfigure(1, weight=2)
        output.grid_rowconfigure(0, weight=1)

        self.disk_text = ctk.CTkTextbox(output, fg_color=NEON["bg_card"],
                                         text_color=NEON["teal"],
                                         font=("Consolas", 12, "bold"),
                                         border_color=NEON["orange"], border_width=2,
                                         corner_radius=12, width=340)
        self.disk_text.grid(row=0, column=0, sticky="nsew", padx=(0,5))

        self.disk_graph = ctk.CTkFrame(output, fg_color=NEON["bg_card"],
                                        corner_radius=12, border_color=NEON["cyan"],
                                        border_width=2)
        self.disk_graph.grid(row=0, column=1, sticky="nsew", padx=(5,0))

    def _run_disk(self, algo):
        try:
            reqs = list(map(int, self.disk_req.get().split()))
            head = int(self.disk_head.get())

            if algo == "compare":
                self._compare_disk(reqs, head)
                return

            runner = {
                "fcfs": lambda: DiskScheduling.fcfs(reqs, head),
                "sstf": lambda: DiskScheduling.sstf(reqs, head),
                "scan": lambda: DiskScheduling.scan(reqs, head),
                "cscan": lambda: DiskScheduling.cscan(reqs, head),
            }
            res = runner[algo]()

            self.disk_text.delete("1.0", "end")
            self.disk_text.insert("end", f"  ALGORITHM: {algo.upper()}\n")
            self.disk_text.insert("end", "=" * 38 + "\n")
            self.disk_text.insert("end", f"  Total Head Movement : {res['movement']} cyl\n")
            self.disk_text.insert("end", f"  Requests Served     : {len(reqs)}\n")
            self.disk_text.insert("end", f"  Avg Seek Length     : {res['movement']/len(reqs):.1f} cyl\n")
            self.disk_text.insert("end", "=" * 38 + "\n\n")
            self.disk_text.insert("end", "  Seek Sequence:\n")
            for i, pos in enumerate(res["sequence"]):
                arrow = " --> " if i < len(res["sequence"]) - 1 else ""
                self.disk_text.insert("end", f"  [{pos}]{arrow}")
                if (i + 1) % 5 == 0:
                    self.disk_text.insert("end", "\n")

            self._draw_disk_graph(res["sequence"], algo.upper())

        except Exception as e:
            messagebox.showerror("Input Error", str(e))

    def _draw_disk_graph(self, sequence, title):
        self._clear_frame(self.disk_graph)
        fig, ax = plt.subplots(figsize=(7, 3.5))
        fig.patch.set_facecolor(NEON["bg_card"])
        ax.set_facecolor(NEON["bg_dark"])

        y = list(range(len(sequence) - 1, -1, -1))
        ax.plot(sequence, y, marker="o", markersize=8, linewidth=2.5,
                color=NEON["cyan"], mfc=NEON["pink"], mec=NEON["lime"], mew=2)

        for i, (xi, yi) in enumerate(zip(sequence, y)):
            ax.annotate(str(xi), (xi, yi), textcoords="offset points",
                        xytext=(8, 0), color=NEON["yellow"], fontsize=8, fontweight="bold")

        ax.set_xlabel("Cylinder Position", color=NEON["yellow"], fontweight="bold")
        ax.set_ylabel("Order", color=NEON["yellow"], fontweight="bold")
        ax.set_title(f"DISK HEAD MOVEMENT  ({title})", color=NEON["pink"], fontsize=12, fontweight="bold")
        ax.tick_params(colors=NEON["lime"])
        for sp in ax.spines.values():
            sp.set_color(NEON["purple"])
        ax.invert_yaxis()
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.disk_graph)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _compare_disk(self, reqs, head):
        results = {
            "FCFS": DiskScheduling.fcfs(reqs, head),
            "SSTF": DiskScheduling.sstf(reqs, head),
            "SCAN": DiskScheduling.scan(reqs, head),
            "C-SCAN": DiskScheduling.cscan(reqs, head),
        }

        self.disk_text.delete("1.0", "end")
        self.disk_text.insert("end", "\n   DISK SCHEDULING  COMPARISON\n\n")

        w1, w2, w3 = 10, 10, 10
        top = f"  ┌{'─'*w1}┬{'─'*w2}┬{'─'*w3}┐\n"
        mid = f"  ├{'─'*w1}┼{'─'*w2}┼{'─'*w3}┤\n"
        bot = f"  └{'─'*w1}┴{'─'*w2}┴{'─'*w3}┘\n"
        def row(a, b, c):
            return f"  │{a:^{w1}}│{b:^{w2}}│{c:^{w3}}│\n"

        self.disk_text.insert("end", top)
        self.disk_text.insert("end", row("Algo", "Movement", "Avg Seek"))
        self.disk_text.insert("end", mid)
        for name, r in results.items():
            self.disk_text.insert("end", row(name, str(r['movement']), f"{r['movement']/len(reqs):.1f}"))
        self.disk_text.insert("end", bot)

        best = min(results, key=lambda k: results[k]["movement"])
        self.disk_text.insert("end", f"\n   BEST:  {best}\n")
        self.disk_text.insert("end", f"   (Least Head Movement)\n")

        self._clear_frame(self.disk_graph)
        fig, ax = plt.subplots(figsize=(7, 3.5))
        fig.patch.set_facecolor(NEON["bg_card"])
        ax.set_facecolor(NEON["bg_dark"])

        names = list(results.keys())
        movements = [results[n]["movement"] for n in names]
        bars = ax.bar(names, movements,
                      color=[NEON["cyan"], NEON["pink"], NEON["purple"], NEON["orange"]],
                      edgecolor="white", linewidth=2)

        for bar, val in zip(bars, movements):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                    str(val), ha="center", color=NEON["yellow"], fontweight="bold", fontsize=11)

        ax.set_ylabel("Total Head Movement (cyl)", color=NEON["yellow"], fontweight="bold")
        ax.set_title("DISK SCHEDULING COMPARISON", color=NEON["cyan"], fontsize=13, fontweight="bold")
        ax.tick_params(colors=NEON["lime"])
        for sp in ax.spines.values():
            sp.set_color(NEON["purple"])
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.disk_graph)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # ================================================================
    #                   BANKER'S  ALGORITHM  TAB
    # ================================================================
    def _build_deadlock_tab(self):
        self.tab_dead.grid_columnconfigure(0, weight=1)
        self.tab_dead.grid_rowconfigure(2, weight=1)

        inp = ctk.CTkFrame(self.tab_dead, fg_color=NEON["bg_card"], corner_radius=12)
        inp.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        labels = ["Processes:", "Resources:", "Allocation Matrix:", "Max Matrix:", "Available:"]
        placeholders = ["5", "3",
                        "0 1 0, 2 0 0, 3 0 2, 2 1 1, 0 0 2",
                        "7 5 3, 3 2 2, 9 0 2, 2 2 2, 4 3 3",
                        "3 3 2"]
        self.bank_entries = []
        for i, (lbl, ph) in enumerate(zip(labels, placeholders)):
            ctk.CTkLabel(inp, text=lbl, text_color=NEON["cyan"],
                         font=("Consolas", 11, "bold")).grid(row=i, column=0, padx=12, pady=4, sticky="w")
            w = 450 if i >= 2 else 80
            e = self._entry(inp, ph, width=w)
            e.grid(row=i, column=1, padx=5, pady=4, sticky="w")
            self.bank_entries.append(e)

        btns = ctk.CTkFrame(self.tab_dead, fg_color="transparent")
        btns.grid(row=1, column=0, pady=5)
        self._btn(btns, "Run Banker's Algorithm", self._run_bankers, NEON["pink"]).pack(side="left", padx=6)
        self._btn(btns, "Load Example", self._load_bank_example, NEON["teal"]).pack(side="left", padx=6)

        output = ctk.CTkFrame(self.tab_dead, fg_color="transparent")
        output.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")
        output.grid_columnconfigure(0, weight=1)
        output.grid_columnconfigure(1, weight=1)
        output.grid_rowconfigure(0, weight=1)

        self.bank_text = ctk.CTkTextbox(output, fg_color=NEON["bg_card"],
                                         text_color=NEON["orange"],
                                         font=("Consolas", 12, "bold"),
                                         border_color=NEON["lime"], border_width=2,
                                         corner_radius=12)
        self.bank_text.grid(row=0, column=0, sticky="nsew", padx=(0,5))

        self.bank_graph = ctk.CTkFrame(output, fg_color=NEON["bg_card"],
                                        corner_radius=12, border_color=NEON["pink"],
                                        border_width=2)
        self.bank_graph.grid(row=0, column=1, sticky="nsew", padx=(5,0))

    def _load_bank_example(self):
        defaults = ["5", "3",
                     "0 1 0, 2 0 0, 3 0 2, 2 1 1, 0 0 2",
                     "7 5 3, 3 2 2, 9 0 2, 2 2 2, 4 3 3",
                     "3 3 2"]
        for entry, val in zip(self.bank_entries, defaults):
            entry.delete(0, "end")
            entry.insert(0, val)

    def _run_bankers(self):
        try:
            alloc_text = self.bank_entries[2].get()
            max_text = self.bank_entries[3].get()
            avail_text = self.bank_entries[4].get()

            alloc = [list(map(int, row.strip().split())) for row in alloc_text.split(",")]
            maximum = [list(map(int, row.strip().split())) for row in max_text.split(",")]
            avail = list(map(int, avail_text.strip().split()))

            res = Deadlock.bankers(alloc, maximum, avail)

            self.bank_text.delete("1.0", "end")
            self.bank_text.insert("end", "  BANKER'S ALGORITHM\n")
            self.bank_text.insert("end", "=" * 42 + "\n\n")

            # Need Matrix
            self.bank_text.insert("end", "  NEED MATRIX (Max - Alloc):\n")
            self.bank_text.insert("end", "  " + "-" * 30 + "\n")
            for i, row in enumerate(res["need"]):
                self.bank_text.insert("end", f"  P{i}:  {row}\n")

            self.bank_text.insert("end", "\n" + "=" * 42 + "\n")

            if res["safe"]:
                self.bank_text.insert("end", "\n  STATUS: SAFE STATE\n\n")
                seq_str = " -> ".join([f"P{p}" for p in res["sequence"]])
                self.bank_text.insert("end", f"  Safe Sequence:\n  {seq_str}\n\n")

                self.bank_text.insert("end", "  EXECUTION TRACE:\n")
                self.bank_text.insert("end", "  " + "-" * 38 + "\n")
                for step in res["steps"]:
                    p = step["process"]
                    self.bank_text.insert("end",
                        f"  P{p} | Need: {step['need']} | "
                        f"Work: {step['work_before']} -> {step['work_after']}\n")
            else:
                self.bank_text.insert("end", "\n  STATUS: UNSAFE STATE\n")
                self.bank_text.insert("end", "  DEADLOCK RISK DETECTED!\n")

            # ---- Resource Allocation Heatmap ----
            self._clear_frame(self.bank_graph)
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7, 3.5))
            fig.patch.set_facecolor(NEON["bg_card"])

            n_proc = len(alloc)
            n_res = len(avail)
            import numpy as np

            # Allocation heatmap
            alloc_arr = np.array(alloc)
            im1 = ax1.imshow(alloc_arr, cmap="magma", aspect="auto")
            ax1.set_xticks(range(n_res))
            ax1.set_xticklabels([f"R{i}" for i in range(n_res)], color=NEON["cyan"])
            ax1.set_yticks(range(n_proc))
            ax1.set_yticklabels([f"P{i}" for i in range(n_proc)], color=NEON["cyan"])
            ax1.set_title("Allocation Matrix", color=NEON["pink"], fontweight="bold")
            for i in range(n_proc):
                for j in range(n_res):
                    ax1.text(j, i, str(alloc[i][j]), ha="center", va="center",
                             color="white", fontweight="bold", fontsize=12)

            # Need heatmap
            need_arr = np.array(res["need"])
            im2 = ax2.imshow(need_arr, cmap="viridis", aspect="auto")
            ax2.set_xticks(range(n_res))
            ax2.set_xticklabels([f"R{i}" for i in range(n_res)], color=NEON["cyan"])
            ax2.set_yticks(range(n_proc))
            ax2.set_yticklabels([f"P{i}" for i in range(n_proc)], color=NEON["cyan"])
            ax2.set_title("Need Matrix", color=NEON["lime"], fontweight="bold")
            for i in range(n_proc):
                for j in range(n_res):
                    ax2.text(j, i, str(res["need"][i][j]), ha="center", va="center",
                             color="white", fontweight="bold", fontsize=12)

            fig.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=self.bank_graph)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

        except Exception as e:
            messagebox.showerror("Input Error", str(e))


# ======================== LAUNCH ========================

if __name__ == "__main__":
    app = OSSimulator()
    app.mainloop()