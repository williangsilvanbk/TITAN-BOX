from nicegui import ui
from sqlmodel import Session, select

from app.database import engine
from app.models import Device, Site, DeviceType
from app.ui.layout import page_layout, PANEL


def devices_page():
    container = page_layout("Dispositivos", active="devices")

    with container:
        with ui.row().classes("w-full justify-between items-center"):
            ui.label("Dispositivos").classes("text-lg font-semibold")
            ui.button("➕ Novo Dispositivo",
                      on_click=lambda: _device_dialog(refresh)).props("color=amber")

        table_holder = ui.column().classes("w-full")

        def refresh():
            table_holder.clear()
            with table_holder:
                _render_table()

        def _render_table():
            with Session(engine) as s:
                devices = s.exec(select(Device)).all()
                sites   = {site.id: site.name for site in s.exec(select(Site)).all()}
                dtypes  = {dt.id: f"{dt.model}"
                           for dt in s.exec(select(DeviceType)).all()}

            rows = [
                {
                    "name": d.name,
                    "role": d.role or "—",
                    "type": dtypes.get(d.device_type_id, "—"),
                    "site": sites.get(d.site_id, "—"),
                    "ip":   d.primary_ip or "—",
                    "status": d.status,
                }
                for d in devices
            ]
            columns = [
                {"name": "name",   "label": "Nome",   "field": "name",   "align": "left"},
                {"name": "role",   "label": "Papel",  "field": "role",   "align": "left"},
                {"name": "type",   "label": "Modelo", "field": "type",   "align": "left"},
                {"name": "site",   "label": "Site",   "field": "site",   "align": "left"},
                {"name": "ip",     "label": "IP",     "field": "ip",     "align": "left"},
                {"name": "status", "label": "Status", "field": "status", "align": "left"},
            ]
            ui.table(columns=columns, rows=rows, row_key="name") \
                .classes("w-full").style(f"background:{PANEL}")

        refresh()


def _device_dialog(on_save):
    with Session(engine) as s:
        sites = s.exec(select(Site)).all()
        site_opts = {site.id: site.name for site in sites}
        dtypes = s.exec(select(DeviceType)).all()
        dt_opts = {dt.id: dt.model for dt in dtypes}

    with ui.dialog() as dialog, ui.card().style(f"background:{PANEL}; min-width:420px"):
        ui.label("Novo Dispositivo").classes("text-lg font-semibold")
        name   = ui.input("Nome").classes("w-full")
        role   = ui.select(
            ["core", "distribution", "access", "server", "firewall"],
            value="access", label="Papel",
        ).classes("w-full")
        dtype  = ui.select(dt_opts, label="Modelo").classes("w-full") if dt_opts else None
        ip     = ui.input("IP primário").classes("w-full")
        site   = ui.select(site_opts, label="Site").classes("w-full") if site_opts else None
        status = ui.select(["active", "planned", "offline", "decommissioned"],
                           value="active", label="Status").classes("w-full")

        def save():
            if not name.value:
                ui.notify("Informe o nome", type="warning")
                return
            with Session(engine) as s:
                d = Device(
                    name=name.value,
                    role=role.value,
                    primary_ip=ip.value or "",
                    device_type_id=dtype.value if dtype else None,
                    site_id=site.value if site else None,
                    status=status.value,
                )
                s.add(d)
                s.commit()
            dialog.close()
            on_save()
            ui.notify("Dispositivo criado ✅", type="positive")

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Cancelar", on_click=dialog.close).props("flat")
            ui.button("Salvar", on_click=save).props("color=amber")

    dialog.open()
