import os
import asyncio
import logging
from .lib import epd2in13_V4
from PIL import Image, ImageDraw, ImageFont

epd = epd2in13_V4.EPD()
logger = logging.getLogger(__name__)
font_path = os.path.join(os.path.dirname(__file__), "lib", "Font.ttc")


class TextElement:
    def __init__(self, text: str, font_size: int, position: tuple[int, int]):
        self.text = text
        self.font = ImageFont.truetype(font_path, font_size)
        self.position = position
        self.previous_bbox = [0, 0, 0, 0]


class Waveshare:
    def __init__(self):
        self._task = None

        self._display_elements: dict[str, TextElement] = {}
        self._update_queue: set[str] = set()
        self._update_event = asyncio.Event()
        self.padding = 2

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
        logger.info("ready")
        canvas = Image.new('1', (epd.height, epd.width), 255)
        draw = ImageDraw.Draw(canvas)

        epd.displayPartBaseImage(epd.getbuffer(canvas))

        while True:
            await self._update_event.wait()
            self._update_event.clear()

            update_queue = self._update_queue.copy()
            self._update_queue.clear()

            logger.info("updating...")
            for element_id in update_queue:
                element = self._display_elements[element_id]
                old_bbox = element.previous_bbox  # in case old one is bigger
                padding = self.padding

                # (x1, y1, x2, y2), white bg to prevent writing over old text
                text_bg = (
                    old_bbox[0] - padding, old_bbox[1] - padding,
                    old_bbox[2] + padding, old_bbox[3] + padding
                )

                # calculate new bbox, gonna be used next cycle
                new_bbox = draw.textbbox(element.position, element.text, font=element.font)
                element.previous_bbox = new_bbox

                # clear old text and write new one
                draw.rectangle(text_bg, fill=255)
                draw.text(element.position, element.text, font=element.font, fill=0)
                logger.info(f"updated {element_id} with text {element.text} at {element.position}")
            await asyncio.to_thread(epd.displayPartial, epd.getbuffer(canvas))
            logger.info("update done!")

    def add_text(self, element_id: str, text: str, font_size: int, position: tuple[int, int]):
        # don't allow overwriting
        if id in self._display_elements:
            logger.warning(f"id {element_id} already exists!")
            return

        new_element = TextElement(text, font_size, position)
        self._display_elements[element_id] = new_element
        self._update_queue.add(element_id)
        logger.info(f"added {element_id} with text {text} at {position}")

    def update_text(self, element_id: str, text: str):
        element = self._display_elements[element_id]
        if element is None:
            logger.warning(f"id {element_id} not found!")
            return
        element.text = text
        if element_id not in self._update_queue:
            self._update_queue.add(element_id)

    def update_screen(self):
        self._update_event.set()
