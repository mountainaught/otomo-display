from waveshare.waveshare import Waveshare
import logging

logger = logging.getLogger(__name__)


class Display:
    def __init__(self):
        self.waveshare = Waveshare()

    async def start(self):
        await self.waveshare.start()
        logger.info("display started")

        # logo
        self.waveshare.add_text("logo_text", "nyaaDisplay v0.2", 20, (0, 0))
        self.waveshare.add_text("subtext", "yunoCorp", 12, (200, 0))
        logger.info("logo write!")

        # pos
        self.waveshare.add_text("position", "position: ", 14, (0, 40))
        self.waveshare.add_text("lat", "0.0", 14, (0, 60))
        self.waveshare.add_text("lon", "0.0", 14, (0, 80))
        logger.info("pos write!")

        # cmd
        self.waveshare.add_text("cmd", "cmd: ", 14, (0, 100))
        self.waveshare.add_text("cmd_text", "", 14, (40, 100))
        logger.info("cmd write!")

        self.waveshare.update_screen()
        logger.info("display ready!")

    async def stop(self):
        await self.waveshare.stop()

    def update_pos(self, lat, lon):
        self.waveshare.update_text("lat", f"{lat:.6f}")
        self.waveshare.update_text("lon", f"{lon:.6f}")
        self.waveshare.update_screen()
        logger.info(f"pos updated: {lat:.4f}, {lon:.4f}")

    def update_cmd(self, cmd):
        self.waveshare.update_text("cmd_text", cmd)
        self.waveshare.update_screen()
        logger.info(f"cmd updated: {cmd}")
