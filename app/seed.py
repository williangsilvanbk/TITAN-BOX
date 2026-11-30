"""Popula o banco com dados de exemplo do IpêBox (idempotente)."""
from sqlmodel import Session, select

from app.database import engine
from app.models import (
    Region, Site, Location, Rack,
    Manufacturer, DeviceType,
    Device, Interface, Cable,
    VRF, Prefix, IPAddress,
)


def seed_data():
    with Session(engine) as s:
        if s.exec(select(Device)).first():
            return  # já populado

        # ---------- Regions ----------
        se = Region(name="Sudeste", slug="se")
        ne = Region(name="Nordeste", slug="ne")
        co = Region(name="Centro-Oeste", slug="co")
        s.add_all([se, ne, co])
        s.commit()
        for r in (se, ne, co):
            s.refresh(r)

        # ---------- Sites ----------
        dc_sp = Site(name="DC-SP-01", region_id=se.id, prefix="10.10.0.0/16")
        dc_rj = Site(name="DC-RJ-01", region_id=se.id, prefix="10.20.0.0/16")
        bsb   = Site(name="Filial-BSB", region_id=co.id, prefix="10.30.0.0/24")
        rec   = Site(name="Filial-REC", region_id=ne.id, prefix="10.40.0.0/24")
        s.add_all([dc_sp, dc_rj, bsb, rec])
        s.commit()
        for site in (dc_sp, dc_rj, bsb, rec):
            s.refresh(site)

        # ---------- Locations e Racks ----------
        loc_sp = Location(name="Datacenter Principal", site_id=dc_sp.id)
        loc_rj = Location(name="Datacenter RJ",       site_id=dc_rj.id)
        s.add_all([loc_sp, loc_rj])
        s.commit(); s.refresh(loc_sp); s.refresh(loc_rj)

        rack_sp_a = Rack(name="RACK-A", location_id=loc_sp.id)
        rack_sp_b = Rack(name="RACK-B", location_id=loc_sp.id)
        rack_rj_a = Rack(name="RACK-A", location_id=loc_rj.id)
        s.add_all([rack_sp_a, rack_sp_b, rack_rj_a])
        s.commit()
        for r in (rack_sp_a, rack_sp_b, rack_rj_a):
            s.refresh(r)

        # ---------- Manufacturers e DeviceTypes ----------
        cisco = Manufacturer(name="Cisco", slug="cisco")
        dell  = Manufacturer(name="Dell",  slug="dell")
        fort  = Manufacturer(name="Fortinet", slug="fortinet")
        s.add_all([cisco, dell, fort]); s.commit()
        for m in (cisco, dell, fort):
            s.refresh(m)

        dt_core = DeviceType(model="Catalyst 9500", part_number="C9500-48Y4C",
                             u_height=1, manufacturer_id=cisco.id)
        dt_acc  = DeviceType(model="Catalyst 9300", part_number="C9300-48P",
                             u_height=1, manufacturer_id=cisco.id)
        dt_srv  = DeviceType(model="PowerEdge R760", part_number="R760",
                             u_height=2, manufacturer_id=dell.id)
        dt_fw   = DeviceType(model="FortiGate 200F", part_number="FG-200F",
                             u_height=1, manufacturer_id=fort.id)
        s.add_all([dt_core, dt_acc, dt_srv, dt_fw]); s.commit()
        for dt in (dt_core, dt_acc, dt_srv, dt_fw):
            s.refresh(dt)

        # ---------- Devices ----------
        devices_data = [
            ("sw-core-01", "core",         "active", dc_sp.id, rack_sp_a.id, dt_core.id, "10.10.0.1"),
            ("sw-core-02", "core",         "active", dc_sp.id, rack_sp_a.id, dt_core.id, "10.10.0.2"),
            ("sw-dist-01", "distribution", "active", dc_sp.id, rack_sp_a.id, dt_acc.id,  "10.10.1.1"),
            ("sw-dist-02", "distribution", "active", dc_rj.id, rack_rj_a.id, dt_acc.id,  "10.20.1.1"),
            ("sw-acc-01",  "access",       "active", dc_sp.id, rack_sp_b.id, dt_acc.id,  "10.10.10.1"),
            ("sw-acc-17",  "access",       "offline",bsb.id,   None,        dt_acc.id,  "10.30.10.1"),
            ("fw-edge-01", "firewall",     "active", dc_sp.id, rack_sp_a.id, dt_fw.id,   "10.10.0.254"),
            ("fw-edge-03", "firewall",     "active", rec.id,   None,        dt_fw.id,   "10.40.0.254"),
            ("srv-db-01",  "server",       "active", dc_sp.id, rack_sp_b.id, dt_srv.id,  "10.10.20.10"),
            ("srv-db-02",  "server",       "active", dc_rj.id, rack_rj_a.id, dt_srv.id,  "10.20.20.10"),
            ("srv-app-01", "server",       "active", dc_sp.id, rack_sp_b.id, dt_srv.id,  "10.10.20.20"),
            ("srv-app-02", "server",       "active", dc_sp.id, rack_sp_b.id, dt_srv.id,  "10.10.20.21"),
        ]
        device_objs = []
        for name, role, status, site_id, rack_id, dt_id, ip in devices_data:
            d = Device(name=name, role=role, status=status,
                       site_id=site_id, rack_id=rack_id,
                       device_type_id=dt_id, primary_ip=ip)
            s.add(d); device_objs.append(d)
        s.commit()
        for d in device_objs:
            s.refresh(d)
        by_name = {d.name: d for d in device_objs}

        # ---------- Interfaces ----------
        # Cada device ganha 4 portas (eth0..eth3) por simplicidade
        iface_by_dev = {}
        for d in device_objs:
            ifaces = []
            for i in range(4):
                name = f"eth{i}"
                mac = f"02:00:00:{d.id:02x}:{i:02x}:01"
                iface = Interface(name=name, device_id=d.id,
                                  if_type="1000base-t", mac_address=mac,
                                  speed_mbps=1000, mode="trunk")
                s.add(iface); ifaces.append(iface)
            iface_by_dev[d.id] = ifaces
        s.commit()
        for lst in iface_by_dev.values():
            for i in lst:
                s.refresh(i)

        # ---------- Cables ----------
        # Cria links coerentes com a topologia do mapa
        links = [
            ("sw-core-01", 0, "sw-dist-01", 0),
            ("sw-core-02", 0, "sw-dist-02", 0),
            ("sw-dist-01", 1, "sw-acc-01",  0),
            ("sw-dist-02", 1, "sw-acc-17",  0),
            ("sw-acc-01",  1, "srv-db-01",  0),
            ("sw-acc-01",  2, "srv-app-01", 0),
            ("sw-acc-01",  3, "srv-app-02", 0),
            ("fw-edge-01", 0, "sw-core-01", 1),
            ("fw-edge-03", 0, "sw-core-02", 1),
        ]
        for a_name, a_idx, b_name, b_idx in links:
            a = iface_by_dev[by_name[a_name].id][a_idx]
            b = iface_by_dev[by_name[b_name].id][b_idx]
            c = Cable(cable_type="cat6", length_m=2.0,
                      a_interface_id=a.id, b_interface_id=b.id)
            s.add(c)
        s.commit()

        # ---------- IPAM ----------
        vrf_global = VRF(name="Global", description="Tabela de rotas principal")
        vrf_mgmt   = VRF(name="MGMT",   description="Rede de gerenciamento")
        s.add_all([vrf_global, vrf_mgmt]); s.commit()
        s.refresh(vrf_global); s.refresh(vrf_mgmt)

        p1 = Prefix(prefix="10.10.0.0/16", vrf_id=vrf_global.id, description="DC-SP")
        p2 = Prefix(prefix="10.20.0.0/16", vrf_id=vrf_global.id, description="DC-RJ")
        p3 = Prefix(prefix="10.30.0.0/24", vrf_id=vrf_global.id, description="BSB")
        p4 = Prefix(prefix="10.40.0.0/24", vrf_id=vrf_global.id, description="REC")
        p5 = Prefix(prefix="192.168.100.0/24", vrf_id=vrf_mgmt.id, description="OOB")
        s.add_all([p1, p2, p3, p4, p5]); s.commit()

        print("🌳 Seed do IpêBox concluído!")
