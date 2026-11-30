from nicegui import ui
from sqlmodel import Session, select

from app.database import engine
from app.models import Device, Site, Cable, Prefix
from app.ui.layout import page_layout, IPE_YELLOW, MUTED, PANEL


def dashboard_page():
    container = page_layout("Dashboard", active="dashboard")

    with container:
        with Session(engine) as s:
            devices  = s.exec(select(Device)).all()
            sites    = s.exec(select(Site)).all()
            cables   = s.exec(select(Cable)).all()
            prefixes = s.exec(select(Prefix)).all()

        by_role = {}
        for d in devices:
            by_role[d.role] = by_role.get(d.role, 0) + 1

        with ui.row().classes("w-full gap-4"):
            _card("Dispositivos", len(devices))
            _card("Sites", len(sites), color="#22c55e")
            _card("Cabos", len(cables), color="#22d3ee")
            _card("Prefixos", len(prefixes), color="#a855f7")

        with ui.row().classes("w-full gap-4 mt-2"):
            with ui.card().classes("flex-1").style(f"background:{PANEL}; border:1px solid #334155"):
                ui.label("Dispositivos por papel").classes("font-semibold mb-2")
                for role, n in sorted(by_role.items(), key=lambda x: -x[1]):
                    with ui.row().classes("w-full justify-between"):
                        ui.label(role or "(sem papel)").style(f"color:{MUTED}")
                        ui.label(str(n)).classes("font-bold")

            with ui.card().classes("flex-1").style(f"background:{PANEL}; border:1px solid #334155"):
                ui.label("Sites").classes("font-semibold mb-2")
                with Session(engine) as s:
                    for site in sites:
                        n = len(s.exec(select(Device).where(Device.site_id == site.id)).all())
                        with ui.row().classes("w-full justify-between"):
                            ui.label(site.name).style(f"color:{MUTED}")
                            ui.label(f"{n} disp.").classes("font-bold")


def _card(label: str, value: int, color: str = IPE_YELLOW):
    with ui.card().classes("ipe-card flex-1"):
        ui.label(label.upper()).classes("text-xs tracking-wider").style(f"color:{MUTED}")
        ui.label(str(value)).classes("text-4xl font-bold").style(f"color:{color}")
