"""Centralised colour/style constants for DevDock UI."""

# ── Palette ───────────────────────────────────────────────────────────────────
BG        = "#171717"   # Primary background
BG2       = "#1E1E1E"   # Secondary background
BG3       = "#242424"   # Card / panel background
BG4       = "#2A2A2A"   # Input field background
BORDER    = "#333333"   # Border / divider
TEXT      = "#FFFFFF"   # Primary text
TEXT2     = "#ADADAD"   # Secondary / muted text
TEXT3     = "#6B6B6B"   # Placeholder text
ACCENT    = "#10CFD5"   # Primary accent — cyan/teal
ACCENT2   = "#03767B"   # Darker accent
ACCENT_HV = "#0EBBC0"   # Hover state
SUCCESS   = "#22C55E"
WARNING   = "#F59E0B"
ERROR     = "#EF4444"
INFO      = "#3B82F6"

# ── Category → accent colour map ─────────────────────────────────────────────
CATEGORY_COLORS = {
    "ai_tools":       "#A78BFA",   # purple
    "code_tools":     "#10CFD5",   # cyan
    "package_tools":  "#F59E0B",   # amber
    "learning":       "#34D399",   # emerald
    "templates":      "#60A5FA",   # blue
    "file_tools":     "#F97316",   # orange
    "git_tools":      "#F87171",   # rose
    "calculators":    "#10CFD5",   # cyan
    "web_tools":      "#38BDF8",   # sky
    "settings":       "#94A3B8",   # slate
}

# ── Category display names and icons ──────────────────────────────────────────
CATEGORIES = {
    "ai_tools":      ("AI Tools",        "🤖"),
    "code_tools":    ("Code Tools",      "💻"),
    "package_tools": ("Package Tools",   "📦"),
    "learning":      ("Learning",        "📚"),
    "templates":     ("Templates",       "🗂️"),
    "file_tools":    ("File & Folder",   "📁"),
    "git_tools":     ("Git & GitHub",    "🔀"),
    "calculators":   ("Dev Calculators", "🔢"),
    "web_tools":     ("Web / URL",       "🌐"),
    "settings":      ("Settings",        "⚙️"),
}

# ── Font sizes ─────────────────────────────────────────────────────────────────
FONT_XS   = 11
FONT_SM   = 12
FONT_BASE = 13
FONT_MD   = 14
FONT_LG   = 16
FONT_XL   = 20
FONT_2XL  = 24
