from nicegui import ui
from sqlmodel import Session, select

from app.database import engine
from app.models import (
    Device, Site, Rack, Location, DeviceType, Manufacturer,
    Interface, IPAddress, Cable,
)
from app.ui.layout import page_layout, PANEL, MUTED, IPE_YELLOW


def device_detail_page(device_id: int):
    container = page_layout("Detalhes do Dispositivo", active="devices")

    with Session(engine) as s:
        device = s.get(Device, device_id)
        if not device:
            with container:
                ui.label(f"Dispositivo #{device_id} não encontrado").classes("text-xl")
                ui.button("← Voltar", on_click=lambda: ui.navigate.to("/devices")).props("flat")
            return

        site = s.get(Site, device.site_id) if device.site_id else None
        rack = s.get(Rack, device.rack_id) if device.rack_id else None
        dtype = s.get(DeviceType, device.device_type_id) if device.device_type_id else None
        manufacturer = s.get(Manufacturer, dtype.manufacturer_id) if dtype and dtype.manufacturer_id else None

        interfaces = s.exec(select(Interface).where(Interface.device_id == device.id)).all()
        iface_ids = [i.id for i in interfaces]
        ip_addresses = s.exec(select(IPAddress).where(IPAddress.interface_id.in_(iface_ids))).all() if iface_ids else []

        # cabos que tocam qualquer interface deste device
        cables = []
        if iface_ids:
            cables = s.exec(
                select(Cable).where(
                    (Cable.a_interface_id.in_(iface_ids)) |
                    (Cable.b_interface_id.in_(iface_ids))
                )
            ).all()

    with container:
        # Breadcrumb + botões
        with ui.row().classes("w-full items-center justify-between"):
            with ui.row().classes("items-center gap-2"):
                ui.button("← Voltar", on_click=lambda: ui.navigate.to("/devices")) \
                    .props("flat dense").style(f"color:{MUTED}")
                ui.label(device.name).classes("text-2xl font-bold")
                ui.badge(device.status, color=_status_color(device.status))
            ui.button("✏️ Editar", on_click=lambda: ui.notify("Edição virá na 3.2", type="info")) \
                .props("color=amber")

        # Card de informações
        with ui.card().classes("w-full").style(f"background:{PANEL}; border:1px solid #334155"):
            ui.label("Informações").classes("text-lg font-semibold mb-3")
            with ui.grid(columns=2).classes("w-full gap-4"):
                _info("Nome", device.name)
                _info("Papel", device.role or "—")
                _info("Status", device.status)
                _info("IP Primário", device.primary_ip or "—")
                _info("Modelo", f"{manufacturer.name} {dtype.model}" if dtype and manufacturer else (dtype.model if dtype else "—"))
                _info("Serial", device.serial or "—")
                _info("Site", site.name if site else "—")
                _info("Rack", rack.name if rack else "—")

        # Interfaces
        with ui.card().classes("w-full").style(f"background:{PANEL}; border:1px solid #334155"):
            with ui.row().classes("w-full justify-between items-center mb-3"):
                ui.label(f"Interfaces ({len(interfaces)})").classes("text-lg font-semibold")
                ui.button("➕ Nova Interface", on_click=lambda: ui.notify("Em breve (Fase 3.3)", type="info")) \
                    .props("color=amber dense")

            if not interfaces:
                ui.label("Nenhuma interface cadastrada.").style(f"color:{MUTED}")
            else:
                columns = [
                    {"name": "name",   "label": "Nome",   "field": "name",   "align": "left"},
                    {"name": "type",   "label": "Tipo",   "field": "type",   "align": "left"},
                    {"name": "mac",    "label": "MAC",    "field": "mac",    "align": "left"},
                    {"name": "speed",  "label": "Speed",  "field": "speed",  "align": "left"},
                    {"name": "mode",   "label": "Modo",   "field": "mode",   "align": "left"},
                    {"name": "ips",    "label": "IPs",    "field": "ips",    "align": "left"},
                ]
                ip_by_iface = {}
                for ip in ip_addresses:
                    ip_by_iface.setdefault(ip.interface_id, []).append(ip.address)

                rows = [
                    {
                        "name": i.name,
                        "type": i.if_type,
                        "mac": i.mac_address or "—",
                        "speed": f"{i.speed_mbps} Mbps",
                        "mode": i.mode,
                        "ips": ", ".join(ip_by_iface.get(i.id, [])) or "—",
                    }
                    for i in interfaces
                ]
                ui.table(columns=columns, rows=rows, row_key="name") \
                    .classes("w-full").style(f"background:{PANEL}")

        # Cabos conectados
        with ui.card().classes("w-full").style(f"background:{PANEL}; border:1px solid #334155"):
            ui.label(f"Conexões ({len(cables)})").classes("text-lg font-semibold mb-3")
            if not cables:
                ui.label("Nenhum cabo conectado a este dispositivo.").style(f"color:{MUTED}")
            else:
                with Session(engine) as s2:
                    iface_map = {i.id: i for i in interfaces}
                    other_iface_ids = []
                    for c in cables:
                        for iid in (c.a_interface_id, c.b_interface_id):
                            if iid not in iface_map:
                                other_iface_ids.append(iid)
                    other_ifaces = s2.exec(select(Interface).where(Interface.id.in_(other_iface_ids))).all() if other_iface_ids else []
                    other_map = {i.id: i for i in other_ifaces}
                    other_dev_ids = list({i.device_id for i in other_ifaces})
                    other_devs = s2.exec(select(Device).where(Device.id.in_(other_dev_ids))).all() if other_dev_ids else []
                    other_dev_map = {d.id: d for d in other_devs}

                for c in cables:
                    local_id, remote_id = (c.a_interface_id, c.b_interface_id) \
                        if c.a_interface_id in iface_map else (c.b_interface_id, c.a_interface_id)
                    local = iface_map[local_id]
                    remote = other_map.get(remote_id)
                    remote_dev = other_dev_map.get(remote.device_id) if remote else None
                    with ui.row().classes("w-full items-center gap-2"):
                        ui.label(f"🔌 {local.name}").classes("font-semibold")
                        ui.label("→").style(f"color:{MUTED}")
                        ui.label(f"{remote_dev.name}/{remote.name}" if remote_dev and remote else "?").style(f"color:{MUTED}")
                        ui.badge(c.cable_type, color="amber-9")


def _info(label: str, value: str):
    with ui.column().classes("gap-0"):
        ui.label(label.upper()).classes("text-xs tracking-wider").style(f"color:{MUTED}")
        ui.label(value).classes("text-base")


def _status_color(status: str) -> str:
    return {"active": "green", "planned": "amber", "offline": "red",
            "decommissioned": "grey"}.get(status, "grey")
