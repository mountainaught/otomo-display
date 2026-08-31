import struct
import logging
from bleak import BleakClient, BleakScanner
import asyncio
from waveshare.display import Display

CMD_GREET_CHAR = "750a9aaf-bcc1-41be-9960-89ed077f944a"
LNS_LOC_CHAR = "00002a67-0000-1000-8000-00805f9b34fb"

display = Display()
logging.basicConfig(level=logging.INFO)


def handle_lns(data):
    flags, lat_raw, lon_raw = struct.unpack('<Hii', data)
    lat = lat_raw / 1e7
    lon = lon_raw / 1e7
    logging.info(f"lns rcv: lat {lat}, lon {lon}")
    display.update_pos(lat, lon)


def handle_cmd(data):
    msg = data.decode('utf-8')
    logging.info(f"msg rcv: {msg}")
    display.update_msg(msg)


async def main_ble_loop():
    print(f"Scanning...")
    device = await BleakScanner.find_device_by_name("Five", timeout=20)
    if not device:
        print(f"retying...")
        return
    print(f"connected!")

    display.start()

    async with BleakClient(device) as client:
        await client.start_notify(LNS_LOC_CHAR, lambda s, d: handle_lns(d))
        await client.start_notify(CMD_GREET_CHAR, lambda s, d: handle_cmd(d))
        print("\nlistening...")
        while True:
            await asyncio.sleep(1)


if __name__ == "__main__":
    try:
        asyncio.run(main_ble_loop())
    except KeyboardInterrupt:
        print("\nProgram stopped by user.")
    except Exception as e:
        print(f"An error occurred in the main loop: {e}")
