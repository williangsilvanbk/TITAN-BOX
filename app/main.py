from nicegui import ui

from app.database import init_db
from app.seed import seed_data
from app.ui.dashboard import dashboard_page
from app.ui.devices import devices_page
from app.ui.device_detail import device_detail_page
from app.ui.map import map_page


@ui.page("/")
def index():
    dashboard_page()


@ui.page("/devices")
def devices():
    devices_page()


@ui.page("/devices/{device_id}")
def device_detail(device_id: int):
    device_detail_page(device_id)


@ui.page("/map")
def network_map():
    map_page()


init_db()
seed_data()

ui.run(title="IpêBox", host="0.0.0.0", port=8080,
       favicon="🌳", dark=True, reload=False, show=False)
