import asyncio
import logging

from lib import epd2in13_V4
from PIL import Image, ImageDraw, ImageFont

epd = epd2in13_V4.EPD()
logging.basicConfig(level=logging.DEBUG)


class Display:
    def __init__(self):
        self.num = "0"  # store as string from the start — text() needs a str
        self._update_event = asyncio.Event()
        self._task = None  # don't create the task yet — see start()

        logging.info("init and clear")
        epd.init()
        epd.Clear(0xFF)

    def start(self):
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self):
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def _run_loop(self):
        font24 = ImageFont.truetype('lib/Font.ttc', 24)
        logging.info("ready")

        time_image = Image.new('1', (epd.height, epd.width), 255)
        time_draw = ImageDraw.Draw(time_image)
        epd.displayPartBaseImage(epd.getbuffer(time_image))

        while True:
            await self._update_event.wait()
            self._update_event.clear()

            time_draw.rectangle((120, 80, 220, 105), fill=255)
            time_draw.text((120, 80), self.num, font=font24, fill=0)
            await asyncio.to_thread(epd.displayPartial, epd.getbuffer(time_image))

    def write_number(self, newval):
        self.num = str(newval)
        self._update_event.set()
