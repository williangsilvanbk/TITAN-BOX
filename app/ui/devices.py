from nicegui import ui
from sqlmodel import Session, select

from app.database import engine
from app.models import Device, Site, DeviceType, Interface, Cable
from app.ui.layout import page_layout, PANEL


def devices_page():
    container = page_layout("Dispositivos", active="devices")

    with container:
        with ui.row().classes("w-full justify-between items-center"):
            ui.label("Dispositivos").classes("text-lg font-semibold")
            ui.button("➕ Novo Dispositivo",
                      on_click=lambda: _device_dialog(None, refresh)) \
                .props("color=amber")

        table_holder = ui.column().classes("w-full")

        def refresh():
            table_holder.clear()
            with table_holder:
                _render_table()

        def _render_table():
            with Session(engine) as s:
                devices = s.exec(select(Device)).all()
                sites   = {site.id: site.name for site in s.exec(select(Site)).all()}
                dtypes  = {dt.id: dt.model for dt in s.exec(select(DeviceType)).all()}

            rows = [
                {
                    "id": d.id,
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
                {"name": "actions","label": "Ações",  "field": "actions","align": "center"},
            ]

            table = ui.table(columns=columns, rows=rows, row_key="id") \
                .classes("w-full").style(f"background:{PANEL}")

            # Slot customizado para "Nome" (clicável) e "Ações" (botões)
            table.add_slot("body-cell-name", """
                <q-td :props="props">
                  <a :href="'/devices/' + props.row.id"
                     style="color:#facc15; text-decoration:none; font-weight:600;"
                     @mouseover="$event.target.style.textDecoration='underline'"
                     @mouseout="$event.target.style.textDecoration='none'">
                    {{ props.row.name }}
                  </a>
                </q-td>
            """)

            table.add_slot("body-cell-actions", """
                <q-td :props="props" class="text-center">
                  <q-btn dense flat icon="edit" color="amber"
                         @click="$parent.$emit('edit', props.row)" />
                  <q-btn dense flat icon="delete" color="red"
                         @click="$parent.$emit('delete', props.row)" />
                </q-td>
            """)

            table.on("edit", lambda e: _device_dialog(e.args, refresh))
            table.on("delete", lambda e: _delete_confirm(e.args, refresh))

        refresh()


def _device_dialog(device_data: dict | None, on_save):
    """Se device_data é None → criação. Senão → edição."""
    is_edit = device_data is not None
    with Session(engine) as s:
        sites   = s.exec(select(Site)).all()
        dtypes  = s.exec(select(DeviceType)).all()
        site_opts = {site.id: site.name for site in sites}
        dt_opts   = {dt.id: dt.model for dt in dtypes}

    with ui.dialog() as dialog, ui.card().style(f"background:{PANEL}; min-width:460px"):
        ui.label("Editar Dispositivo" if is_edit else "Novo Dispositivo") \
            .classes("text-lg font-semibold")

        name = ui.input("Nome", value=device_data["name"] if is_edit else "").classes("w-full")
        role = ui.select(
            ["core", "distribution", "access", "server", "firewall"],
            value=device_data["role"] if is_edit and device_data["role"] != "—" else "access",
            label="Papel",
        ).classes("w-full")
        ip = ui.input("IP primário",
                      value=device_data["ip"] if is_edit and device_data["ip"] != "—" else ""
                      ).classes("w-full")
        status = ui.select(
            ["active", "planned", "offline", "decommissioned"],
            value=device_data["status"] if is_edit else "active",
            label="Status",
        ).classes("w-full")

        # Site: busca id pelo nome
        current_site_id = None
        if is_edit:
            for sid, sname in site_opts.items():
                if sname == device_data["site"]:
                    current_site_id = sid
                    break
        site_sel = ui.select(site_opts, value=current_site_id, label="Site").classes("w-full") \
            if site_opts else None

        # Modelo
        current_dt_id = None
        if is_edit:
            for dtid, dtmodel in dt_opts.items():
                if dtmodel == device_data["type"]:
                    current_dt_id = dtid
                    break
        dt_sel = ui.select(dt_opts, value=current_dt_id, label="Modelo").classes("w-full") \
            if dt_opts else None

        def save():
            if not name.value:
                ui.notify("Informe o nome", type="warning")
                return
            with Session(engine) as s:
                if is_edit:
                    d = s.get(Device, device_data["id"])
                    if not d:
                        ui.notify("Dispositivo não encontrado", type="negative")
                        return
                else:
                    d = Device(name=name.value)
                    # Garante unicidade do nome
                    existing = s.exec(select(Device).where(Device.name == name.value)).first()
                    if existing:
                        ui.notify("Já existe um dispositivo com este nome", type="negative")
                        return
                d.name = name.value
                d.role = role.value
                d.primary_ip = ip.value or ""
                d.status = status.value
                d.site_id = site_sel.value if site_sel else None
                d.device_type_id = dt_sel.value if dt_sel else None
                s.add(d)
                s.commit()
            dialog.close()
            on_save()
            ui.notify(("Atualizado ✅" if is_edit else "Criado ✅"), type="positive")

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Cancelar", on_click=dialog.close).props("flat")
            ui.button("Salvar", on_click=save).props("color=amber")

    dialog.open()


def _delete_confirm(device_data: dict, on_done):
    """Exclui um dispositivo, bloqueando se tiver cabos."""
    with Session(engine) as s:
        iface_ids = [i.id for i in s.exec(
            select(Interface).where(Interface.device_id == device_data["id"])
        ).all()]
        cables = []
        if iface_ids:
            cables = s.exec(select(Cable).where(
                (Cable.a_interface_id.in_(iface_ids)) |
                (Cable.b_interface_id.in_(iface_ids))
            )).all()

    if cables:
        ui.notify(
            f"Remova os {len(cables)} cabo(s) antes de excluir '{device_data['name']}'",
            type="negative", timeout=5000,
        )
        return

    with ui.dialog() as dialog, ui.card().style(f"background:{PANEL}; min-width:380px"):
        ui.label("Confirmar exclusão").classes("text-lg font-semibold")
        ui.label(f"Excluir o dispositivo '{device_data['name']}'? "
                 "Esta ação não pode ser desfeita.").style("color:#94a3b8")

        def confirm():
            with Session(engine) as s:
                d = s.get(Device, device_data["id"])
                if d:
                    s.delete(d)
                    s.commit()
            dialog.close()
            on_done()
            ui.notify("Dispositivo excluído ✅", type="positive")

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Cancelar", on_click=dialog.close).props("flat")
            ui.button("Excluir", on_click=confirm).props("color=negative")

    dialog.open()
