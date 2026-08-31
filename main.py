import logging
import asyncio
from display import Display
from ble import BLEManager

logging.basicConfig(level=logging.INFO)

display = Display()
ble = BLEManager(display)


async def main():
    print("starting...")
    display.start()
    await ble.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nProgram stopped by user.")
        asyncio.run(ble.stop())
        asyncio.run(display.stop())
    except Exception as e:
        print(f"An error occurred in the main loop: {e}")
