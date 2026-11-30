import ipaddress
from nicegui import ui
from sqlmodel import Session, select

from app.database import engine
from app.models import (
    Device, Site, Rack, DeviceType, Manufacturer,
    Interface, IPAddress, Cable, Prefix,
)
from app.ui.layout import page_layout, PANEL, MUTED


# ----------------------------- página -----------------------------

def device_detail_page(device_id: int):
    container = page_layout("Detalhes do Dispositivo", active="devices")

    with Session(engine) as s:
        device = s.get(Device, device_id)
        if not device:
            with container:
                ui.label(f"Dispositivo #{device_id} não encontrado").classes("text-xl")
                ui.button("← Voltar", on_click=lambda: ui.navigate.to("/devices")).props("flat")
            return
        # snapshot básico (usamos nos labels)
        device_name  = device.name
        device_role  = device.role
        device_status= device.status
        device_ip    = device.primary_ip
        device_serial= device.serial
        site_name    = (s.get(Site, device.site_id).name if device.site_id else "—")
        rack_name    = (s.get(Rack, device.rack_id).name if device.rack_id else "—")
        dtype        = s.get(DeviceType, device.device_type_id) if device.device_type_id else None
        manufacturer = s.get(Manufacturer, dtype.manufacturer_id) if dtype and dtype.manufacturer_id else None
        model_str    = f"{manufacturer.name} {dtype.model}" if dtype and manufacturer else (dtype.model if dtype else "—")

    with container:
        # ---------- Header ----------
        with ui.row().classes("w-full items-center justify-between"):
            with ui.row().classes("items-center gap-2"):
                ui.button("← Voltar", on_click=lambda: ui.navigate.to("/devices")) \
                    .props("flat dense").style(f"color:{MUTED}")
                ui.label(device_name).classes("text-2xl font-bold")
                ui.badge(device_status, color=_status_color(device_status))

        # ---------- Info card ----------
        with ui.card().classes("w-full").style(f"background:{PANEL}; border:1px solid #334155"):
            ui.label("Informações").classes("text-lg font-semibold mb-3")
            with ui.grid(columns=2).classes("w-full gap-4"):
                _info("Nome", device_name)
                _info("Papel", device_role or "—")
                _info("Status", device_status)
                _info("IP Primário", device_ip or "—")
                _info("Modelo", model_str)
                _info("Serial", device_serial or "—")
                _info("Site", site_name)
                _info("Rack", rack_name)

        # ---------- Interfaces (dinâmico) ----------
        iface_holder = ui.column().classes("w-full")

        def refresh_ifaces():
            iface_holder.clear()
            with iface_holder:
                _render_interfaces(device_id, refresh_ifaces)

        refresh_ifaces()


# ----------------------------- interfaces -----------------------------

def _render_interfaces(device_id: int, refresh):
    with Session(engine) as s:
        interfaces = s.exec(select(Interface).where(Interface.device_id == device_id)).all()
        iface_ids  = [i.id for i in interfaces]
        ips = s.exec(select(IPAddress).where(IPAddress.interface_id.in_(iface_ids))).all() if iface_ids else []

    ip_by_iface: dict[int, list[str]] = {}
    for ip in ips:
        ip_by_iface.setdefault(ip.interface_id, []).append(ip.address)

    with ui.card().classes("w-full").style(f"background:{PANEL}; border:1px solid #334155"):
        with ui.row().classes("w-full justify-between items-center mb-3"):
            ui.label(f"Interfaces ({len(interfaces)})").classes("text-lg font-semibold")
            ui.button("➕ Nova Interface",
                      on_click=lambda: _interface_dialog(device_id, None, refresh)) \
                .props("color=amber dense")

        if not interfaces:
            ui.label("Nenhuma interface cadastrada.").style(f"color:{MUTED}")
            return

        rows = [
            {
                "id": i.id,
                "name": i.name,
                "type": i.if_type,
                "mac": i.mac_address or "—",
                "speed": f"{i.speed_mbps} Mbps",
                "mode": i.mode,
                "ips": ", ".join(ip_by_iface.get(i.id, [])) or "—",
            }
            for i in interfaces
        ]
        columns = [
            {"name": "name",   "label": "Nome",   "field": "name",   "align": "left"},
            {"name": "type",   "label": "Tipo",   "field": "type",   "align": "left"},
            {"name": "mac",    "label": "MAC",    "field": "mac",    "align": "left"},
            {"name": "speed",  "label": "Speed",  "field": "speed",  "align": "left"},
            {"name": "mode",   "label": "Modo",   "field": "mode",   "align": "left"},
            {"name": "ips",    "label": "IPs",    "field": "ips",    "align": "left"},
            {"name": "actions","label": "Ações",  "field": "actions","align": "center"},
        ]
        table = ui.table(columns=columns, rows=rows, row_key="id") \
            .classes("w-full").style(f"background:{PANEL}")

        table.add_slot("body-cell-actions", """
            <q-td :props="props" class="text-center">
              <q-btn dense flat icon="link" color="cyan"
                     title="Vincular IP"
                     @click="$parent.$emit('addip', props.row)" />
              <q-btn dense flat icon="edit" color="amber"
                     title="Editar"
                     @click="$parent.$emit('edit', props.row)" />
              <q-btn dense flat icon="delete" color="red"
                     title="Excluir"
                     @click="$parent.$emit('delete', props.row)" />
            </q-td>
        """)

        table.on("edit",   lambda e: _interface_dialog(device_id, e.args, refresh))
        table.on("delete", lambda e: _delete_iface(e.args, refresh))
        table.on("addip",  lambda e: _add_ip_dialog(e.args, refresh))


def _interface_dialog(device_id: int, iface_data: dict | None, on_save):
    is_edit = iface_data is not None

    with ui.dialog() as dialog, ui.card().style(f"background:{PANEL}; min-width:440px"):
        ui.label("Editar Interface" if is_edit else "Nova Interface") \
            .classes("text-lg font-semibold")

        name = ui.input("Nome", value=iface_data["name"] if is_edit else "").classes("w-full")
        if_type = ui.select(
            ["1000base-t", "10gbase-t", "10gbase-x-sfpp", "25gbase-x-sfp28",
             "40gbase-x-qsfpp", "100gbase-x-qsfp28", "virtual"],
            value=iface_data["type"] if is_edit else "1000base-t",
            label="Tipo",
        ).classes("w-full")
        mac = ui.input("MAC address",
                       value=iface_data["mac"] if is_edit and iface_data["mac"] != "—" else ""
                       ).classes("w-full")
        speed = ui.number("Velocidade (Mbps)",
                          value=1000 if not is_edit else int(iface_data["speed"].split()[0]),
                          min=1, step=100).classes("w-full")
        mode = ui.select(
            ["access", "trunk", "routed"],
            value=iface_data["mode"] if is_edit else "access",
            label="Modo",
        ).classes("w-full")

        def save():
            if not name.value:
                ui.notify("Informe o nome da interface", type="warning")
                return
            with Session(engine) as s:
                # checa unicidade de nome no device
                existing = s.exec(
                    select(Interface).where(
                        Interface.device_id == device_id,
                        Interface.name == name.value,
                    )
                ).first()
                if existing and (not is_edit or existing.id != iface_data["id"]):
                    ui.notify(f"Já existe interface '{name.value}' neste device",
                              type="negative")
                    return

                if is_edit:
                    iface = s.get(Interface, iface_data["id"])
                    if not iface:
                        ui.notify("Interface não encontrada", type="negative")
                        return
                else:
                    iface = Interface(device_id=device_id)
                iface.name       = name.value
                iface.if_type    = if_type.value
                iface.mac_address= mac.value or ""
                iface.speed_mbps = int(speed.value)
                iface.mode       = mode.value
                s.add(iface)
                s.commit()

            dialog.close()
            on_save()
            ui.notify("Interface salva ✅", type="positive")

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Cancelar", on_click=dialog.close).props("flat")
            ui.button("Salvar", on_click=save).props("color=amber")

    dialog.open()


def _delete_iface(iface_data: dict, on_done):
    iface_id = iface_data["id"]
    name = iface_data["name"]

    with Session(engine) as s:
        cables = s.exec(
            select(Cable).where(
                (Cable.a_interface_id == iface_id) |
                (Cable.b_interface_id == iface_id)
            )
        ).all()
        ips = s.exec(select(IPAddress).where(IPAddress.interface_id == iface_id)).all()

    motivos = []
    if cables:
        motivos.append(f"{len(cables)} cabo(s)")
    if ips:
        motivos.append(f"{len(ips)} IP(s)")
    if motivos:
        ui.notify(
            f"Não é possível excluir '{name}': vinculada a " + " e ".join(motivos),
            type="negative", timeout=5000,
        )
        return

    with ui.dialog() as dialog, ui.card().style(f"background:{PANEL}; min-width:340px"):
        ui.label("Confirmar exclusão").classes("text-lg font-semibold")
        ui.label(f"Excluir a interface '{name}'?").style(f"color:{MUTED}")

        def confirm():
            with Session(engine) as s:
                iface = s.get(Interface, iface_id)
                if iface:
                    s.delete(iface)
                    s.commit()
            dialog.close()
            on_done()
            ui.notify("Interface excluída ✅", type="positive")

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Cancelar", on_click=dialog.close).props("flat")
            ui.button("Excluir", on_click=confirm).props("color=negative")

    dialog.open()


def _add_ip_dialog(iface_data: dict, on_done):
    iface_id = iface_data["id"]
    iface_name = iface_data["name"]

    with ui.dialog() as dialog, ui.card().style(f"background:{PANEL}; min-width:400px"):
        ui.label(f"Vincular IP a {iface_name}").classes("text-lg font-semibold")
        addr = ui.input("Endereço (ex: 10.10.20.30/24)").classes("w-full")
        status = ui.select(["active", "reserved", "deprecated"],
                           value="active", label="Status").classes("w-full")
        dns = ui.input("DNS name (opcional)").classes("w-full")

        def save():
            raw = (addr.value or "").strip()
            if not raw:
                ui.notify("Informe o endereço", type="warning")
                return
            try:
                ip_obj = ipaddress.ip_interface(raw)
            except ValueError:
                ui.notify("Endereço inválido — use formato IP/máscara", type="negative")
                return

            with Session(engine) as s:
                # impede duplicidade global
                dup = s.exec(select(IPAddress).where(IPAddress.address == str(ip_obj))).first()
                if dup:
                    ui.notify(f"IP {ip_obj} já existe no sistema", type="negative")
                    return

                # tenta casar com algum Prefix existente
                prefix_id = _match_prefix(s, ip_obj.ip)

                ip = IPAddress(
                    address=str(ip_obj),
                    status=status.value,
                    dns_name=dns.value or "",
                    interface_id=iface_id,
                    prefix_id=prefix_id,
                )
                s.add(ip)
                s.commit()

            dialog.close()
            on_done()
            ui.notify("IP vinculado ✅", type="positive")

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Cancelar", on_click=dialog.close).props("flat")
            ui.button("Salvar", on_click=save).props("color=amber")

    dialog.open()


def _match_prefix(session, ip) -> int | None:
    """Retorna o id do Prefix que contém o IP, ou None."""
    prefixes = session.exec(select(Prefix)).all()
    for p in prefixes:
        try:
            net = ipaddress.ip_network(p.prefix, strict=False)
            if ip in net:
                return p.id
        except ValueError:
            continue
    return None


# ----------------------------- helpers -----------------------------

def _info(label: str, value: str):
    with ui.column().classes("gap-0"):
        ui.label(label.upper()).classes("text-xs tracking-wider").style(f"color:{MUTED}")
        ui.label(value).classes("text-base")


def _status_color(status: str) -> str:
    return {"active": "green", "planned": "amber", "offline": "red",
            "decommissioned": "grey"}.get(status, "grey")
