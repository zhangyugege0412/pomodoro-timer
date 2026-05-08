"""Pomodoro desktop timer — tkinter GUI."""

import tkinter as tk
from timer import PomodoroTimer, STATE_LABELS
from stats import add_pomodoro, get_today_count
from notification import notify

FONT_TITLE = ("Microsoft YaHei UI", 12, "bold")
FONT_TIMER = ("Consolas", 48, "bold")
FONT_LABEL = ("Microsoft YaHei UI", 14)
FONT_BTN = ("Microsoft YaHei UI", 11)
FONT_STATS = ("Microsoft YaHei UI", 10)

COLOR_BG = "#fafafa"
COLOR_FRAME = "#ffffff"
COLOR_TEXT = "#333333"
COLOR_SUBTLE = "#888888"
COLOR_WORK = "#e74c3c"
COLOR_BREAK = "#2ecc71"
COLOR_BTN_BG = "#f0f0f0"
COLOR_BTN_HOVER = "#e0e0e0"


class PomodoroApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🍅 番茄钟")
        self.root.geometry("360x400")
        self.root.resizable(False, False)
        self.root.configure(bg=COLOR_BG)

        self.timer = PomodoroTimer(
            on_tick=self._on_tick,
            on_state_change=self._on_state_change,
            on_finish=self._on_finish,
        )

        self._build_ui()
        self._update_display()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        # Top frame — title and round info
        top = tk.Frame(self.root, bg=COLOR_BG)
        top.pack(pady=(20, 5))

        self.round_label = tk.Label(
            top, text="", font=FONT_STATS, fg=COLOR_SUBTLE, bg=COLOR_BG
        )
        self.round_label.pack()

        # Timer display
        timer_frame = tk.Frame(self.root, bg=COLOR_FRAME, relief="flat", bd=0)
        timer_frame.pack(pady=(10, 5))

        self.timer_label = tk.Label(
            timer_frame,
            text="25:00",
            font=FONT_TIMER,
            fg=COLOR_WORK,
            bg=COLOR_FRAME,
            width=6,
        )
        self.timer_label.pack(padx=30, pady=(20, 5))

        # State label
        self.state_label = tk.Label(
            timer_frame,
            text="",
            font=FONT_LABEL,
            fg=COLOR_TEXT,
            bg=COLOR_FRAME,
        )
        self.state_label.pack(pady=(0, 15))

        # Buttons
        btn_frame = tk.Frame(self.root, bg=COLOR_BG)
        btn_frame.pack(pady=(10, 10))

        self.start_btn = tk.Button(
            btn_frame,
            text="开始",
            font=FONT_BTN,
            width=7,
            command=self._start,
            relief="flat",
            bg=COLOR_BTN_BG,
            activebackground=COLOR_BTN_HOVER,
        )
        self.start_btn.pack(side="left", padx=4)

        self.pause_btn = tk.Button(
            btn_frame,
            text="暂停",
            font=FONT_BTN,
            width=7,
            command=self._pause,
            state="disabled",
            relief="flat",
            bg=COLOR_BTN_BG,
            activebackground=COLOR_BTN_HOVER,
        )
        self.pause_btn.pack(side="left", padx=4)

        self.reset_btn = tk.Button(
            btn_frame,
            text="重置",
            font=FONT_BTN,
            width=7,
            command=self._reset,
            relief="flat",
            bg=COLOR_BTN_BG,
            activebackground=COLOR_BTN_HOVER,
        )
        self.reset_btn.pack(side="left", padx=4)

        self.skip_btn = tk.Button(
            btn_frame,
            text="跳过",
            font=FONT_BTN,
            width=7,
            command=self._skip,
            state="disabled",
            relief="flat",
            bg=COLOR_BTN_BG,
            activebackground=COLOR_BTN_HOVER,
        )
        self.skip_btn.pack(side="left", padx=4)

        # Stats
        stats_frame = tk.Frame(self.root, bg=COLOR_BG)
        stats_frame.pack(pady=(15, 0))

        self.stats_label = tk.Label(
            stats_frame,
            text="",
            font=FONT_STATS,
            fg=COLOR_SUBTLE,
            bg=COLOR_BG,
        )
        self.stats_label.pack()


    def _on_tick(self, remaining):
        self._update_display()

    def _on_state_change(self, new_state):
        self._update_display()

    def _on_finish(self, ended_state):
        if ended_state == "WORK":
            add_pomodoro()
            notify("🍅 番茄钟完成！", "专注时间结束，该休息一下了~")
        elif ended_state == "SHORT_BREAK":
            notify("休息结束", "短休息结束，继续下一个番茄吧！")
        else:
            notify("长休息结束", "长休息结束，准备好开始新的一轮了吗？")

        self._update_display()

    def _start(self):
        self.timer.start()
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="normal")
        self.skip_btn.config(state="normal")

    def _pause(self):
        self.timer.pause()
        self.start_btn.config(state="normal")
        self.pause_btn.config(state="disabled")
        self.skip_btn.config(state="disabled")

    def _reset(self):
        self.timer.reset()
        self.start_btn.config(state="normal")
        self.pause_btn.config(state="disabled")
        self.skip_btn.config(state="disabled")

    def _skip(self):
        self.timer.skip()
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="normal")
        self.skip_btn.config(state="normal")

    def _update_display(self):
        t = self.timer
        # If not running and no time elapsed, show initial state
        self.timer_label.config(text=t.format_time())

        state_text = STATE_LABELS[t.state]
        self.state_label.config(text=f"当前: {state_text}")

        # Color the timer based on state
        if t.state == "WORK":
            self.timer_label.config(fg=COLOR_WORK)
        else:
            self.timer_label.config(fg=COLOR_BREAK)

        # Round info
        if t.round > 0 or t.state != "WORK":
            self.round_label.config(
                text=f"第 {t.round + 1} 轮" if t.state == "WORK" else f"已完成 {t.round} 个番茄"
            )
        else:
            self.round_label.config(text="准备开始")

        # Stats
        count = get_today_count()
        self.stats_label.config(text=f"今日完成: {count} 个番茄 🍅")

    def _on_close(self):
        self.timer.pause()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = PomodoroApp()
    app.run()
