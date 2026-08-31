from waveshare.waveshare import Waveshare
import logging

logger = logging.getLogger(__name__)


class Display:
    def __init__(self):
        self.waveshare = Waveshare()

    def start(self):
        self.waveshare.start()
        logger.info("display started")

        # logo
        self.waveshare.add_text("logo_text", "nyaaDisplay v0.2", (0, 0))
        self.waveshare.add_text("subtext", "yunoCorp", (200, 0))
        logger.info("logo write!")

        # pos
        self.waveshare.add_text("position", "position: ", (0, 100))
        self.waveshare.add_text("lat", "0.0", (0, 120))
        self.waveshare.add_text("lon ", "0.0", (0, 140))
        logger.info("pos write!")

        # cmd
        self.waveshare.add_text("cmd", "cmd: ", (0, 200))
        self.waveshare.add_text("cmd_text", "", (0, 220))
        logger.info("cmd write!")
        logger.info("display ready!")

    def stop(self):
        self.waveshare.stop()

    def update_pos(self, lat, lon):
        self.waveshare.update_text("lat", f"{lat:.4f}")
        self.waveshare.update_text("lon", f"{lon:.4f}")
        logger.info(f"pos updated: {lat:.4f}, {lon:.4f}")

    def update_cmd(self, cmd):
        self.waveshare.update_text("cmd_text", cmd)
        logger.info(f"cmd updated: {cmd}")