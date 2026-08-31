import logging
import asyncio
import struct
from bleak import BleakClient, BleakScanner

CMD_GREET_CHAR = "750a9aaf-bcc1-41be-9960-89ed077f944a"
LNS_LOC_CHAR = "00002a67-0000-1000-8000-00805f9b34fb"

logger = logging.getLogger(__name__)


class BLEManager:
    def __init__(self, display):
        self._task = None
        self.device = None
        self.display = display

    async def start(self):
        logger.info(f"scanning...")

        timeout = 10
        for attempt in range(3):
            self.device = await BleakScanner.find_device_by_name("Five", timeout=timeout)

            if self.device:
                break

            timeout += 10
            logger.warning(f"retying...")

        if self.device is None:
            raise ConnectionError("failed to connect to device!")

        logger.info(f"device found!")
        self._task = asyncio.create_task(self._run())

    async def stop(self):
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

    async def _run(self):
        async with BleakClient(self.device) as client:
            logger.info(f"starting listen lns...")
            await client.start_notify(LNS_LOC_CHAR, self.handle_lns)

            logger.info(f"starting listen cmd...")
            await client.start_notify(CMD_GREET_CHAR, self.handle_cmd)

            logger.info("\nlistening...")
            while True:
                await asyncio.sleep(1)

    def handle_lns(self, sender, data):
        flags, lat_raw, lon_raw = struct.unpack('<Hii', data)
        lat = lat_raw / 1e7
        lon = lon_raw / 1e7
        logging.info(f"lns rcv: lat {lat}, lon {lon}")
        self.display.update_pos(lat, lon)

    def handle_cmd(self, sender, data):
        cmd = data.decode('utf-8')
        logging.info(f"msg rcv: {cmd}")
        self.display.update_cmd(cmd)
