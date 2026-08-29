import struct
import logging
from bleak import BleakClient, BleakScanner
import asyncio
from waveshare.display import Display

SERVICE_UUID = "00001819-0000-1000-8000-00805f9b34fb"
CHAR_UUID = "00002a67-0000-1000-8000-00805f9b34fb"

display = Display()
logging.basicConfig(level=logging.INFO)


def handle_callback(data):
    flags, lat_raw, lon_raw = struct.unpack('<Hii', data)
    lat = lat_raw / 1e7
    lon = lon_raw / 1e7
    logging.info(f"lns rcv: lat {lat}, lon {lon}")
    display.update_pos(lat, lon)


async def main_ble_loop():
    print(f"Scanning...")
    device = await BleakScanner.find_device_by_name("Five", timeout=20)
    if not device:
        print(f"retying...")
        return
    print(f"connected!")

    display.start()

    async with BleakClient(device) as client:
        await client.start_notify(CHAR_UUID, lambda s, d: handle_callback(d))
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
