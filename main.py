import logging
import asyncio
from display import Display
from ble import BLEManager
# TODO: make this a boot parameter
logging.basicConfig(level=logging.INFO)


async def main():
    print("starting...")
    display = Display()
    ble = BLEManager(display)

    try:
        await display.start()
        await ble.start()
        await asyncio.Event().wait()
    finally:
        await ble.stop()
        await display.stop()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nProgram stopped by user.")
    except Exception as e:
        print(f"An error occurred in the main loop: {e}")
