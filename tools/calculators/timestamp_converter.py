"""Timestamp Converter — convert between Unix timestamps and human-readable dates."""

from datetime import datetime, timezone, timedelta
import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM


class TimestampConverter(BaseTool):
    name = "Timestamp Converter"
    description = "Convert between Unix timestamps, ISO 8601, and human-readable date/time formats."
    category = "calculators"
    icon = "⏱️"
    tags = ["timestamp", "unix", "epoch", "datetime", "iso8601", "convert", "time"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent", scrollbar_button_color=BG3)
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.columnconfigure(0, weight=1)
        pad = {"padx": 24, "sticky": "ew"}

        # Unix → datetime
        ctk.CTkLabel(scroll, text="Unix timestamp → Datetime", text_color=ACCENT,
                     font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, **pad, pady=(18, 6))

        row0 = ctk.CTkFrame(scroll, fg_color="transparent")
        row0.grid(row=1, column=0, **pad, pady=(0, 6))
        row0.columnconfigure(0, weight=1)
        self.unix_entry = self.make_entry(row0, placeholder="Unix timestamp (seconds or ms)")
        self.unix_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row0, "Now", self._insert_now, accent=False, width=70).grid(row=0, column=1, padx=(0, 10))
        self.make_button(row0, "Convert →", self._unix_to_dt).grid(row=0, column=2)

        self.dt_out = self.make_textbox(scroll, height=130, readonly=True)
        self.dt_out.grid(row=2, column=0, **pad, pady=(0, 16))

        ctk.CTkFrame(scroll, fg_color="#333333", height=1).grid(row=3, column=0, **pad, pady=(0, 16))

        # Datetime → Unix
        ctk.CTkLabel(scroll, text="Datetime → Unix timestamp", text_color=ACCENT,
                     font=ctk.CTkFont(size=13, weight="bold")).grid(row=4, column=0, **pad, pady=(0, 6))

        row4 = ctk.CTkFrame(scroll, fg_color="transparent")
        row4.grid(row=5, column=0, **pad, pady=(0, 6))
        row4.columnconfigure(0, weight=1)
        self.dt_entry = self.make_entry(row4, placeholder="e.g. 2024-01-15 14:30:00  or  2024-01-15T14:30:00Z")
        self.dt_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.make_button(row4, "Convert →", self._dt_to_unix).grid(row=0, column=1)

        self.unix_out = self.make_textbox(scroll, height=90, readonly=True)
        self.unix_out.grid(row=6, column=0, **pad, pady=(0, 16))

        ctk.CTkFrame(scroll, fg_color="#333333", height=1).grid(row=7, column=0, **pad, pady=(0, 16))

        # Time zone info
        ctk.CTkLabel(scroll, text="Time Zone Tools", text_color=ACCENT,
                     font=ctk.CTkFont(size=13, weight="bold")).grid(row=8, column=0, **pad, pady=(0, 6))
        self.make_button(scroll, "Show Current Time in All Zones", self._show_zones, accent=False).grid(
            row=9, column=0, **pad, pady=(0, 6))
        self.tz_out = self.make_textbox(scroll, height=180, readonly=True)
        self.tz_out.grid(row=10, column=0, **pad, pady=(0, 24))

        return frame

    def _insert_now(self):
        self.unix_entry.delete(0, "end")
        import time
        self.unix_entry.insert(0, str(int(time.time())))

    def _unix_to_dt(self):
        raw = self.unix_entry.get().strip()
        if not raw:
            return
        try:
            ts = float(raw)
            # Detect milliseconds
            if ts > 1e12:
                ts /= 1000
            dt_utc = datetime.fromtimestamp(ts, tz=timezone.utc)
            dt_local = datetime.fromtimestamp(ts)
            lines = [
                f"Unix timestamp : {int(ts)}",
                f"UTC            : {dt_utc.strftime('%Y-%m-%d %H:%M:%S')} UTC",
                f"ISO 8601       : {dt_utc.isoformat()}",
                f"Local time     : {dt_local.strftime('%Y-%m-%d %H:%M:%S')}",
                f"Relative       : {self._relative(ts)}",
                f"Day of week    : {dt_utc.strftime('%A')}",
                f"Day of year    : {dt_utc.timetuple().tm_yday}",
                f"Week number    : {dt_utc.isocalendar()[1]}",
            ]
            self.set_output(self.dt_out, "\n".join(lines))
        except Exception as e:
            self.set_output(self.dt_out, f"Error: {e}")

    def _dt_to_unix(self):
        raw = self.dt_entry.get().strip()
        if not raw:
            return
        import time as _time
        formats = [
            "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S",
            "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M",
            "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y",
        ]
        dt = None
        for fmt in formats:
            try:
                dt = datetime.strptime(raw, fmt)
                break
            except ValueError:
                continue
        if not dt:
            self.set_output(self.unix_out, "⚠ Could not parse date. Try: YYYY-MM-DD HH:MM:SS")
            return
        ts = int(dt.replace(tzinfo=timezone.utc).timestamp()) if "Z" in raw or "z" in raw else int(dt.timestamp())
        lines = [
            f"Unix (seconds) : {ts}",
            f"Unix (ms)      : {ts * 1000}",
            f"ISO 8601       : {dt.isoformat()}",
        ]
        self.set_output(self.unix_out, "\n".join(lines))

    def _relative(self, ts: float) -> str:
        import time
        diff = time.time() - ts
        if abs(diff) < 60:
            return f"{int(abs(diff))}s {'ago' if diff > 0 else 'from now'}"
        if abs(diff) < 3600:
            return f"{int(abs(diff)/60)}m {'ago' if diff > 0 else 'from now'}"
        if abs(diff) < 86400:
            return f"{int(abs(diff)/3600)}h {'ago' if diff > 0 else 'from now'}"
        return f"{int(abs(diff)/86400)}d {'ago' if diff > 0 else 'from now'}"

    def _show_zones(self):
        import time
        now = time.time()
        zones = [
            ("UTC", 0), ("London (GMT)", 0), ("Paris (CET)", 1),
            ("Cairo (EET)", 2), ("Moscow (MSK)", 3), ("Dubai (GST)", 4),
            ("Kolkata (IST)", 5.5), ("Bangkok (ICT)", 7), ("Singapore (SGT)", 8),
            ("Tokyo (JST)", 9), ("Sydney (AEST)", 10), ("Auckland (NZST)", 12),
            ("São Paulo (BRT)", -3), ("New York (EST)", -5), ("Chicago (CST)", -6),
            ("Denver (MST)", -7), ("Los Angeles (PST)", -8), ("Anchorage (AKST)", -9),
        ]
        lines = [f"{'Zone':<28}  {'Time'}"]
        lines.append("─" * 55)
        for name, offset in zones:
            dt = datetime.fromtimestamp(now, tz=timezone(timedelta(hours=offset)))
            lines.append(f"{name:<28}  {dt.strftime('%Y-%m-%d  %H:%M:%S')}")
        self.set_output(self.tz_out, "\n".join(lines))
