"""Developer Calculators — hourly rate, time estimator, storage costs, API pricing."""

import customtkinter as ctk
from tools.base_tool import BaseTool
from app.ui.theme import BG, BG3, TEXT, TEXT2, TEXT3, ACCENT, SUCCESS, ERROR, FONT_SM, FONT_BASE


class DevCalculators(BaseTool):
    name = "Dev Calculators"
    description = "Hourly rate, time estimator, storage cost, and API pricing calculators."
    category = "calculators"
    icon = "💰"
    tags = ["calculator", "hourly rate", "cost", "estimate", "freelance", "storage", "api pricing"]

    def build(self, parent) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        tabs = ctk.CTkTabview(frame, fg_color=BG, segmented_button_fg_color=BG3,
                              segmented_button_selected_color=ACCENT,
                              segmented_button_selected_hover_color=ACCENT,
                              segmented_button_unselected_color=BG3,
                              segmented_button_unselected_hover_color="#333",
                              text_color=TEXT, text_color_disabled=TEXT2)
        tabs.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        tabs.add("Hourly Rate")
        tabs.add("Time Estimator")
        tabs.add("Storage Costs")
        tabs.add("API Pricing")

        self._build_hourly(tabs.tab("Hourly Rate"))
        self._build_time(tabs.tab("Time Estimator"))
        self._build_storage(tabs.tab("Storage Costs"))
        self._build_api(tabs.tab("API Pricing"))

        return frame

    # ── Hourly Rate ────────────────────────────────────────────────────────────

    def _build_hourly(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        pad = {"padx": 20, "sticky": "ew"}

        def label(text, row):
            ctk.CTkLabel(tab, text=text, text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(
                row=row, column=0, pady=(12, 2), **pad)

        def entry(row, default=""):
            e = self.make_entry(tab, placeholder=default)
            e.grid(row=row, column=0, **pad, pady=(0, 4))
            if default:
                e.insert(0, default)
            return e

        label("Annual salary (£/$):", 0)
        self.salary_entry = entry(1, "60000")
        label("Weeks per year worked:", 2)
        self.weeks_entry = entry(3, "48")
        label("Hours per week:", 4)
        self.hours_entry = entry(5, "40")
        label("Profit margin % (freelance overhead):", 6)
        self.margin_entry = entry(7, "30")

        self.make_button(tab, "Calculate  →", self._calc_hourly).grid(row=8, column=0, **pad, pady=(8, 8))
        self.hourly_out = self.make_textbox(tab, height=140, readonly=True)
        self.hourly_out.grid(row=9, column=0, **pad, pady=(0, 16))

    def _calc_hourly(self):
        try:
            salary = float(self.salary_entry.get().replace(",", "") or 0)
            weeks = float(self.weeks_entry.get() or 48)
            hours = float(self.hours_entry.get() or 40)
            margin = float(self.margin_entry.get() or 30) / 100
            total_hours = weeks * hours
            base_rate = salary / total_hours
            with_margin = base_rate * (1 + margin)
            lines = [
                f"Annual salary        : £{salary:,.0f}",
                f"Working hours/year   : {total_hours:,.0f} h",
                "",
                f"Base hourly rate     : £{base_rate:.2f}/hr",
                f"With {margin*100:.0f}% margin         : £{with_margin:.2f}/hr",
                "",
                f"Day rate (8h)        : £{with_margin * 8:,.0f}",
                f"Week rate (40h)      : £{with_margin * 40:,.0f}",
                f"Month rate           : £{with_margin * (total_hours / 12):,.0f}",
            ]
            self.set_output(self.hourly_out, "\n".join(lines))
        except Exception as e:
            self.set_output(self.hourly_out, f"Error: {e}")

    # ── Time Estimator ─────────────────────────────────────────────────────────

    def _build_time(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        pad = {"padx": 20, "sticky": "ew"}
        ctk.CTkLabel(tab, text="Estimate tasks (one per line: task name, hours):",
                     text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, sticky="w", padx=20, pady=(12, 3))
        self.tasks_box = self.make_textbox(tab, height=150)
        self.tasks_box.grid(row=1, column=0, **pad, pady=(0, 6))
        self.tasks_box.insert("end", "Setup & planning, 4\nBackend API, 16\nFrontend UI, 20\nTesting, 8\nDeployment, 4\n")

        factor_row = ctk.CTkFrame(tab, fg_color="transparent")
        factor_row.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 8))
        ctk.CTkLabel(factor_row, text="Padding factor:", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).pack(side="left", padx=(0, 8))
        self.factor_combo = self.make_combo(factor_row, ["1.0x (no buffer)", "1.25x (+25%)", "1.5x (+50%)", "2.0x (double)"], width=200)
        self.factor_combo.set("1.25x (+25%)")
        self.factor_combo.pack(side="left")

        self.make_button(tab, "Estimate  →", self._calc_time).grid(row=3, column=0, sticky="w", padx=20, pady=(0, 6))
        self.time_out = self.make_textbox(tab, height=160, readonly=True)
        self.time_out.grid(row=4, column=0, **pad, pady=(0, 16))

    def _calc_time(self):
        raw = self.get_textbox_text(self.tasks_box)
        factor = float(self.factor_combo.get().split("x")[0])
        tasks, total = [], 0
        for line in raw.splitlines():
            parts = line.rsplit(",", 1)
            if len(parts) == 2:
                name = parts[0].strip()
                try:
                    hrs = float(parts[1].strip())
                    tasks.append((name, hrs))
                    total += hrs
                except ValueError:
                    pass
        if not tasks:
            self.set_output(self.time_out, "⚠ Format: task name, hours  (one per line)")
            return
        padded = total * factor
        lines = [f"{'Task':<30}  {'Hours':>6}  {'Padded':>6}",
                 "─" * 48]
        for name, hrs in tasks:
            lines.append(f"{name:<30}  {hrs:>6.1f}  {hrs * factor:>6.1f}")
        lines += ["─" * 48,
                  f"{'TOTAL':<30}  {total:>6.1f}  {padded:>6.1f}",
                  "",
                  f"Working days ({8}h/d): {padded / 8:.1f} days",
                  f"Working weeks ({40}h/w): {padded / 40:.1f} weeks"]
        self.set_output(self.time_out, "\n".join(lines))

    # ── Storage Costs ──────────────────────────────────────────────────────────

    def _build_storage(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        pad = {"padx": 20, "sticky": "ew"}
        ctk.CTkLabel(tab, text="Data size (GB):", text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(row=0, column=0, sticky="w", padx=20, pady=(12, 3))
        self.gb_entry = self.make_entry(tab, placeholder="100")
        self.gb_entry.insert(0, "100")
        self.gb_entry.grid(row=1, column=0, **pad, pady=(0, 6))
        self.make_button(tab, "Compare Storage Costs  →", self._calc_storage).grid(row=2, column=0, sticky="w", padx=20, pady=(0, 6))
        self.storage_out = self.make_textbox(tab, height=200, readonly=True)
        self.storage_out.grid(row=3, column=0, **pad, pady=(0, 16))

    def _calc_storage(self):
        try:
            gb = float(self.gb_entry.get() or 100)
        except ValueError:
            gb = 100
        providers = [
            ("AWS S3 (Standard)",           0.023),
            ("AWS S3 (Infrequent Access)",   0.0125),
            ("Google Cloud Storage",         0.020),
            ("Azure Blob Storage",           0.018),
            ("Cloudflare R2",                0.015),
            ("Backblaze B2",                 0.006),
            ("Wasabi",                       0.0059),
            ("DigitalOcean Spaces",          0.020),
        ]
        lines = [f"{'Provider':<30}  {gb:.0f} GB/mo  Per TB/mo",
                 "─" * 58]
        for name, price_per_gb in providers:
            monthly = gb * price_per_gb
            per_tb = price_per_gb * 1000
            lines.append(f"{name:<30}  ${monthly:>7.2f}    ${per_tb:>6.2f}")
        lines.append("")
        lines.append(f"Note: prices approximate as of 2024. Egress costs not included.")
        self.set_output(self.storage_out, "\n".join(lines))

    # ── API Pricing ────────────────────────────────────────────────────────────

    def _build_api(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        pad = {"padx": 20, "sticky": "ew"}

        for row, (label, default, attr) in enumerate([
            ("Input tokens (thousands):", "100", "inp_tokens"),
            ("Output tokens (thousands):", "50", "out_tokens"),
            ("Requests per month:", "10000", "req_count"),
        ]):
            ctk.CTkLabel(tab, text=label, text_color=TEXT2, font=ctk.CTkFont(size=FONT_SM)).grid(
                row=row * 2, column=0, sticky="w", padx=20, pady=(10, 2))
            e = self.make_entry(tab, placeholder=default)
            e.insert(0, default)
            e.grid(row=row * 2 + 1, column=0, **pad, pady=(0, 4))
            setattr(self, attr, e)

        self.make_button(tab, "Estimate API Costs  →", self._calc_api).grid(row=6, column=0, sticky="w", padx=20, pady=(8, 6))
        self.api_out = self.make_textbox(tab, height=200, readonly=True)
        self.api_out.grid(row=7, column=0, **pad, pady=(0, 16))

    def _calc_api(self):
        try:
            inp_k = float(self.inp_tokens.get() or 100)
            out_k = float(self.out_tokens.get() or 50)
            reqs = float(self.req_count.get() or 10000)
        except ValueError:
            return
        inp_total = inp_k * reqs / 1000  # total 1k input tokens
        out_total = out_k * reqs / 1000

        models = [
            ("Claude Sonnet 4.6",       3.0,    15.0),
            ("Claude Haiku 4.5",        0.8,    4.0),
            ("Claude Opus 4.8",         15.0,   75.0),
            ("GPT-4o",                  2.5,    10.0),
            ("GPT-4o-mini",             0.15,   0.60),
            ("GPT-4 Turbo",             10.0,   30.0),
            ("Gemini 1.5 Pro",          1.25,   5.0),
            ("Gemini 1.5 Flash",        0.075,  0.30),
        ]
        lines = [f"{'Model':<24}  {'Input':>10}  {'Output':>10}  {'Total':>10}",
                 "─" * 60]
        for name, inp_price, out_price in models:
            inp_cost = inp_total * inp_price / 1000
            out_cost = out_total * out_price / 1000
            total = inp_cost + out_cost
            lines.append(f"{name:<24}  ${inp_cost:>9.2f}  ${out_cost:>9.2f}  ${total:>9.2f}")
        lines.append("")
        lines.append(f"Per month, {reqs:,.0f} requests, ~{inp_k:.0f}k input + {out_k:.0f}k output tokens each.")
        lines.append("Prices are per 1M tokens (approximate, verify with provider).")
        self.set_output(self.api_out, "\n".join(lines))
