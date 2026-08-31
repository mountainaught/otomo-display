import os
import asyncio
import logging
from .lib import epd2in13_V4
from PIL import Image, ImageDraw, ImageFont

epd = epd2in13_V4.EPD()
logger = logging.getLogger(__name__)
font_path = os.path.join(os.path.dirname(__file__), "lib", "Font.ttc")


class Display:
    def __init__(self):
        self.lat = 0
        self.lon = 0
        self.msg = ""
        self._update_event = asyncio.Event()
        self._task = None
        self._display_elements = []  # maybe a list of elements

        logger.info("init and clear")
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
        font24 = ImageFont.truetype(font_path, 24)
        logger.info("ready")

        time_image = Image.new('1', (epd.height, epd.width), 255)
        time_draw = ImageDraw.Draw(time_image)
        epd.displayPartBaseImage(epd.getbuffer(time_image))

        while True:
            await self._update_event.wait()
            self._update_event.clear()
            # format is (x1, y1, x2, y2), starting from top left corner
            # time_draw.rectangle((10, 10, 220, 105), fill=255)
            time_draw.rectangle((0, 0, 200, 80), fill=255)
            time_draw.text((0, 0), f"lat: {self.lat}", font=font24, fill=0)
            time_draw.text((0, 20), f"lon: {self.lon}", font=font24, fill=0)
            time_draw.text((0, 50), f"{self.msg}", font=font24, fill=0)
            await asyncio.to_thread(epd.displayPartial, epd.getbuffer(time_image))

    def update_pos(self, lat, lon):
        self.lat = lat
        self.lon = lon
        self._update_event.set()

    def update_msg(self, msg):
        self.msg = msg
