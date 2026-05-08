"""Pomodoro timer state machine with countdown logic."""

import threading

# Durations in seconds
WORK_SEC = 25 * 60
SHORT_BREAK_SEC = 5 * 60
LONG_BREAK_SEC = 15 * 60

STATES = ("WORK", "SHORT_BREAK", "LONG_BREAK")

STATE_LABELS = {
    "WORK": "专注中",
    "SHORT_BREAK": "短休息",
    "LONG_BREAK": "长休息",
}


class PomodoroTimer:
    def __init__(self, on_tick=None, on_state_change=None, on_finish=None):
        self.state = "WORK"
        self.remaining = WORK_SEC
        self.round = 0  # completed work rounds in current cycle
        self._running = False
        self._timer = None

        self.on_tick = on_tick  # called each second: fn(remaining_sec)
        self.on_state_change = on_state_change  # fn(new_state)
        self.on_finish = on_finish  # fn(state_that_just_ended)

    def start(self):
        if self._running:
            return
        self._running = True
        self._tick()

    def pause(self):
        self._running = False
        if self._timer:
            self._timer.cancel()

    def reset(self):
        self._running = False
        if self._timer:
            self._timer.cancel()
        self.state = "WORK"
        self.remaining = WORK_SEC
        self.round = 0
        if self.on_tick:
            self.on_tick(self.remaining)
        if self.on_state_change:
            self.on_state_change(self.state)

    def skip(self):
        """Skip current phase and move to the next one."""
        if self._timer:
            self._timer.cancel()
        self.remaining = 0
        self._advance()

    def _tick(self):
        if not self._running:
            return
        if self.remaining > 0:
            self.remaining -= 1
            if self.on_tick:
                self.on_tick(self.remaining)
            self._timer = threading.Timer(1, self._tick)
            self._timer.daemon = True
            self._timer.start()
        else:
            self._advance()

    def _advance(self):
        if self.on_finish:
            self.on_finish(self.state)

        if self.state == "WORK":
            self.round += 1
            if self.round % 4 == 0:
                self.state = "LONG_BREAK"
                self.remaining = LONG_BREAK_SEC
            else:
                self.state = "SHORT_BREAK"
                self.remaining = SHORT_BREAK_SEC
        else:
            self.state = "WORK"
            self.remaining = WORK_SEC

        self._running = True
        if self.on_state_change:
            self.on_state_change(self.state)
        if self.on_tick:
            self.on_tick(self.remaining)
        self._timer = threading.Timer(1, self._tick)
        self._timer.daemon = True
        self._timer.start()

    def format_time(self):
        m, s = divmod(self.remaining, 60)
        return f"{m:02d}:{s:02d}"
