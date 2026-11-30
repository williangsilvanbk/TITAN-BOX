import json
from nicegui import ui
from sqlmodel import Session, select

from app.database import engine
from app.models import Device, Interface, Cable
from app.ui.layout import page_layout, PANEL

ROLE_COLORS = {
    "core":         "#3b82f6",
    "distribution": "#22d3ee",
    "access":       "#22c55e",
    "server":       "#f59e0b",
    "firewall":     "#ef4444",
}


def map_page():
    container = page_layout("Mapa de Rede", active="map")
    with container:
        with Session(engine) as s:
            devices = s.exec(select(Device)).all()
            ifaces  = s.exec(select(Interface)).all()
            cables  = s.exec(select(Cable)).all()

        iface_to_device = {i.id: i.device_id for i in ifaces}

        nodes = [
            {
                "id": d.id,
                "label": d.name,
                "color": ROLE_COLORS.get(d.role, "#94a3b8"),
            }
            for d in devices
        ]
        edges = []
        for c in cables:
            a = iface_to_device.get(c.a_interface_id)
            b = iface_to_device.get(c.b_interface_id)
            if a and b:
                edges.append({"from": a, "to": b, "label": c.cable_type})

        nodes_json = json.dumps(nodes)
        edges_json = json.dumps(edges)

        # 1) Carrega a lib vis-network e injeta o script no <body>
        ui.add_body_html('<script src="https://unpkg.com/vis-network@9.1.9/standalone/umd/vis-network.min.js"></script>')
        ui.add_body_html(f"""
        <script>
          (function waitForVis() {{
            if (typeof vis === 'undefined') {{
              setTimeout(waitForVis, 50); return;
            }}
            const nodes = new vis.DataSet({nodes_json});
            const edges = new vis.DataSet({edges_json});
            new vis.Network(document.getElementById('ipe-map'),
              {{nodes, edges}},
              {{
                nodes: {{ shape:'dot', size:22, borderWidth:2,
                          font:{{ color:'#0f172a', size:13 }} }},
                edges: {{ color:{{color:'#475569', highlight:'#facc15'}},
                          font:{{ size:10, color:'#94a3b8', strokeWidth:0 }},
                          smooth:{{ type:'continuous' }}, width:1.5 }},
                physics: {{ solver:'forceAtlas2Based',
                            forceAtlas2Based: {{ gravitationalConstant:-60, springLength:140 }} }},
                interaction: {{ hover:true }},
                background: '{PANEL}'
              }});
          }})();
        </script>
        """)

        # 2) Container do mapa (sem <script>)
        ui.html(
            f'<div id="ipe-map" style="width:100%; height:calc(100vh - 200px);'
            f' background:{PANEL}; border-radius:10px;"></div>'
        ).classes("w-full")
