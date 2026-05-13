import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import winsound


class PomodoroApp:
    WDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

    def __init__(self):
        self.window = tk.Tk()
        self.window.title("番茄钟")
        self.window.geometry("360x430")
        self.window.resizable(True, True)
        self.window.minsize(340, 400)
        self.window.configure(bg="#1e1e2e")

        self.work_sec = 25 * 60
        self.break_sec = 5 * 60
        self.remaining_ms = self.work_sec * 1000
        self.running = False
        self.is_work = True
        self.completed = 0
        self.show_clock_ms = False
        self.always_on_top = False
        self.timer_id = None
        self.clock_id = None

        self.setup_ui()
        self.update_clock()
        self.update_display()

    def setup_ui(self):
        bg = "#1e1e2e"
        fg_light = "#cdd6f4"
        fg_muted = "#a6adc8"
        accent = "#89b4fa"
        accent_red = "#f38ba8"
        accent_green = "#a6e3a1"
        btn_bg = "#313244"

        # --- 当前时间区 ---
        clock_frame = tk.Frame(self.window, bg=bg)
        clock_frame.pack(pady=(15, 0))

        tk.Label(clock_frame, text="当前时间", font=("Microsoft YaHei", 10),
                 bg=bg, fg=fg_muted).pack()
        self.clock_label = tk.Label(clock_frame, text="", font=("Consolas", 32, "bold"),
                                    bg=bg, fg=accent)
        self.clock_label.pack()
        self.date_label = tk.Label(clock_frame, text="", font=("Microsoft YaHei", 10),
                                   bg=bg, fg=fg_muted)
        self.date_label.pack()

        toggle_frame = tk.Frame(clock_frame, bg=bg)
        toggle_frame.pack(pady=(2, 0))
        self.ms_btn = tk.Button(toggle_frame, text="毫秒: 开", font=("Microsoft YaHei", 9),
                                bg=btn_bg, fg="#a6e3a1", activebackground="#45475a",
                                relief="flat", padx=8, pady=1, command=self.toggle_clock_ms)
        self.ms_btn.pack(side="left", padx=2)
        self.top_btn = tk.Button(toggle_frame, text="置顶: 关", font=("Microsoft YaHei", 9),
                                 bg=btn_bg, fg=fg_muted, activebackground="#45475a",
                                 relief="flat", padx=8, pady=1, command=self.toggle_on_top)
        self.top_btn.pack(side="left", padx=2)

        # 分隔线
        tk.Frame(self.window, bg="#45475a", height=1).pack(fill="x", padx=30, pady=10)

        # --- 番茄钟倒计时区 ---
        timer_frame = tk.Frame(self.window, bg=bg)
        timer_frame.pack(pady=5)

        self.mode_label = tk.Label(timer_frame, text="工作中", font=("Microsoft YaHei", 11, "bold"),
                                   bg=bg, fg=accent_red)
        self.mode_label.pack()

        self.timer_label = tk.Label(timer_frame, text="25:00", font=("Consolas", 46, "bold"),
                                    bg=bg, fg=fg_light)
        self.timer_label.pack(pady=2)

        # --- 按钮 ---
        btn_frame = tk.Frame(self.window, bg=bg)
        btn_frame.pack(pady=6)

        self.start_btn = tk.Button(btn_frame, text="▶  开始", font=("Microsoft YaHei", 11),
                                   bg=accent_green, fg="#1e1e2e", activebackground="#94e2d5",
                                   relief="flat", padx=14, pady=4,
                                   command=self.start_pause)
        self.start_btn.pack(side="left", padx=5)

        self.reset_btn = tk.Button(btn_frame, text="↺  重置", font=("Microsoft YaHei", 11),
                                   bg=btn_bg, fg=fg_light, activebackground="#45475a",
                                   relief="flat", padx=14, pady=4,
                                   command=self.reset)
        self.reset_btn.pack(side="left", padx=5)

        # --- 统计区 ---
        stat_frame = tk.Frame(self.window, bg=bg)
        stat_frame.pack(pady=5)

        self.count_label = tk.Label(stat_frame, text=f"已完成: {self.completed} 个番茄",
                                    font=("Microsoft YaHei", 10), bg=bg, fg=fg_muted)
        self.count_label.pack()

        # --- 设置区 ---
        setting_frame = tk.Frame(self.window, bg=bg)
        setting_frame.pack(pady=5)

        tk.Label(setting_frame, text="工作时长(分):", font=("Microsoft YaHei", 9),
                 bg=bg, fg=fg_muted).grid(row=0, column=0, padx=2, sticky="e")
        self.work_var = tk.StringVar(value="25")
        self.work_entry = tk.Entry(setting_frame, textvariable=self.work_var, width=4,
                                   font=("Microsoft YaHei", 9), bg=btn_bg, fg=fg_light,
                                   insertbackground=fg_light, relief="flat", justify="center")
        self.work_entry.grid(row=0, column=1, padx=2)

        tk.Label(setting_frame, text="休息时长(分):", font=("Microsoft YaHei", 9),
                 bg=bg, fg=fg_muted).grid(row=0, column=2, padx=2, sticky="e")
        self.break_var = tk.StringVar(value="5")
        self.break_entry = tk.Entry(setting_frame, textvariable=self.break_var, width=4,
                                    font=("Microsoft YaHei", 9), bg=btn_bg, fg=fg_light,
                                    insertbackground=fg_light, relief="flat", justify="center")
        self.break_entry.grid(row=0, column=3, padx=2)

        apply_btn = tk.Button(setting_frame, text="应用", font=("Microsoft YaHei", 9),
                              bg=btn_bg, fg=fg_light, relief="flat", padx=6,
                              activebackground="#45475a", command=self.apply_settings)
        apply_btn.grid(row=0, column=4, padx=4)

    # ── 置顶 ──────────────────────────────────────────

    def toggle_on_top(self):
        self.always_on_top = not self.always_on_top
        self.window.attributes("-topmost", self.always_on_top)
        self.top_btn.config(text=f"置顶: {'开' if self.always_on_top else '关'}",
                            fg="#a6e3a1" if self.always_on_top else "#a6adc8")

    # ── 时钟 ──────────────────────────────────────────

    def toggle_clock_ms(self):
        self.show_clock_ms = not self.show_clock_ms
        self.ms_btn.config(text=f"毫秒: {'开' if self.show_clock_ms else '关'}",
                           fg="#a6e3a1" if self.show_clock_ms else "#a6adc8")
        if self.clock_id:
            self.window.after_cancel(self.clock_id)
        self.update_clock()

    def _refresh_clock(self, now=None):
        if now is None:
            now = datetime.now()
        text = f"{now.hour:02d}:{now.minute:02d}:{now.second:02d}"
        if self.show_clock_ms:
            text += f".{now.microsecond // 10000:02d}"
        self.clock_label.config(text=text)

    def update_clock(self):
        now = datetime.now()
        self._refresh_clock(now)
        self.date_label.config(text=f"{now.year}年{now.month:02d}月{now.day:02d}日 {self.WDAYS[now.weekday()]}")
        interval = 50 if self.show_clock_ms else 1000
        self.clock_id = self.window.after(interval, self.update_clock)

    # ── 倒计时 ────────────────────────────────────────

    def _cancel_timer(self):
        if self.timer_id:
            self.window.after_cancel(self.timer_id)
            self.timer_id = None

    def _set_remaining(self):
        sec = self.work_sec if self.is_work else self.break_sec
        self.remaining_ms = sec * 1000

    def update_display(self):
        total_sec = self.remaining_ms // 1000
        m, s = divmod(total_sec, 60)
        self.timer_label.config(text=f"{m:02d}:{s:02d}")
        if self.is_work:
            self.mode_label.config(text="工作中", fg="#f38ba8")
        else:
            self.mode_label.config(text="休息中", fg="#a6e3a1")
        self.count_label.config(text=f"已完成: {self.completed} 个番茄")

    def start_pause(self):
        if self.running:
            self.running = False
            self._cancel_timer()
            self.start_btn.config(text="▶  继续", bg="#a6e3a1")
        else:
            self.running = True
            self.timer_id = self.window.after(1000, self.tick)
            self.start_btn.config(text="⏸  暂停", bg="#f9e2af")

    def tick(self):
        if not self.running:
            return
        self.remaining_ms -= 1000
        self.update_display()

        if self.remaining_ms <= 0:
            self.running = False
            if self.is_work:
                self.completed += 1
            self._alert()
            self.switch_mode()
            self.update_display()
            self.start_btn.config(text="▶  开始", bg="#a6e3a1")
        else:
            self.timer_id = self.window.after(1000, self.tick)

    def switch_mode(self):
        self.is_work = not self.is_work
        self._set_remaining()

    def reset(self):
        self.running = False
        self._cancel_timer()
        self.is_work = True
        self._set_remaining()
        self.start_btn.config(text="▶  开始", bg="#a6e3a1")
        self.update_display()

    # ── 设置 ──────────────────────────────────────────

    def apply_settings(self):
        try:
            w = int(self.work_var.get())
            b = int(self.break_var.get())
            if w < 1 or b < 1:
                raise ValueError
            self.work_sec = w * 60
            self.break_sec = b * 60
            self.reset()
            messagebox.showinfo("设置", f"已更新：工作 {w} 分钟 / 休息 {b} 分钟")
        except ValueError:
            messagebox.showwarning("输入错误", "请输入大于 0 的整数")

    # ── 提醒 ──────────────────────────────────────────

    def _alert(self):
        label = "工作完成！" if self.is_work else "休息结束！"
        msg = "该休息一下了" if self.is_work else "开始新的番茄吧"
        try:
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except Exception:
            pass
        self.window.lift()
        self.window.attributes("-topmost", True)
        self.window.after(200, lambda: self.window.attributes("-topmost", self.always_on_top))
        messagebox.showinfo(label, msg)

    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = PomodoroApp()
    app.run()
