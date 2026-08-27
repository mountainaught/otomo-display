from bleak import BleakClient, BleakScanner
import asyncio
from waveshare.display import Display

SERVICE_UUID = "A07498CA-AD5B-474E-940D-16F1FBE7E8CD"
CHAR_UUID = "51FF12BB-3ED8-46E5-B4F9-D64E2FEC021B"

display = Display()


def handle_callback(data):
    print(f"Received {data}")
    display.write_number(data)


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
