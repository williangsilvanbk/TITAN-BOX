from nicegui import ui

IPE_YELLOW = "#facc15"
IPE_AMBER  = "#f59e0b"
BG         = "#0f172a"
PANEL      = "#1e293b"
PANEL_2    = "#273449"
TEXT       = "#e2e8f0"
MUTED      = "#94a3b8"

IPE_LOGO_SVG = """
<svg width="34" height="34" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
  <path d="M30 58 L30 40 Q30 36 26 34 M34 58 L34 40 Q34 36 38 34"
        stroke="#a16207" stroke-width="3" stroke-linecap="round" fill="none"/>
  <rect x="30" y="40" width="4" height="18" rx="2" fill="#a16207"/>
  <circle cx="32" cy="22" r="14" fill="#facc15"/>
  <circle cx="20" cy="26" r="8"  fill="#facc15"/>
  <circle cx="44" cy="26" r="8"  fill="#facc15"/>
  <circle cx="32" cy="14" r="9"  fill="#fde047"/>
  <circle cx="26" cy="20" r="2" fill="#f59e0b" opacity=".6"/>
  <circle cx="38" cy="22" r="2" fill="#f59e0b" opacity=".6"/>
  <circle cx="32" cy="28" r="2" fill="#f59e0b" opacity=".6"/>
</svg>
"""


def apply_theme() -> None:
    ui.add_head_html(f"""
    <style>
      body {{ background:{BG}; color:{TEXT};
              font-family:'Segoe UI', system-ui, sans-serif; }}
      .q-drawer, .q-header {{ background:{PANEL} !important;
              border-color:#334155 !important; }}
      .q-item--active {{ background:{PANEL_2} !important;
              border-left:3px solid {IPE_YELLOW}; }}
      .ipe-card {{ background:{PANEL}; border:1px solid #334155;
              border-radius:10px; padding:18px; position:relative; }}
      .ipe-gradient {{ background:linear-gradient(135deg,{IPE_YELLOW},{IPE_AMBER});
              -webkit-background-clip:text; background-clip:text; color:transparent; }}
      .q-table th {{ color:{MUTED} !important; text-transform:uppercase;
              font-size:.75rem; letter-spacing:.5px; }}
    </style>
    """)


def page_layout(title: str, active: str = "dashboard"):
    apply_theme()

    with ui.header().classes("items-center justify-between px-6 py-3"):
        ui.label(title).classes("text-lg font-semibold")
        with ui.row().classes("items-center gap-2"):
            ui.label("admin").classes("text-sm").style(f"color:{MUTED}")
            ui.avatar("A", color="amber-5", text_color="black")

    with ui.left_drawer(value=True, bordered=True).classes("p-0").style("width:230px"):
        with ui.row().classes("items-center gap-3 px-5 py-4 w-full").style(
            "border-bottom:1px solid #334155"
        ):
            ui.html(IPE_LOGO_SVG)
            with ui.column().classes("gap-0"):
                ui.label("IpêBox").classes("text-xl font-bold ipe-gradient")
                ui.label("CMDB").classes("text-xs tracking-widest").style(f"color:{MUTED}")

        menu = [
            ("dashboard", "📊", "Dashboard", "/"),
            ("devices",   "🖥️", "Dispositivos", "/devices"),
            ("map",       "🗺️", "Mapa de Rede", "/map"),
        ]
        for key, icon, label, path in menu:
            active_cls = "q-item--active" if key == active else ""
            with ui.row().classes(f"q-item items-center gap-3 px-5 py-3 cursor-pointer {active_cls}") \
                    .style(f"color:{TEXT}") \
                    .on("click", lambda p=path: ui.navigate.to(p)):
                ui.label(icon)
                ui.label(label)

    return ui.column().classes("p-6 w-full gap-4")
