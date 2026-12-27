"""Hardware interface for the Waveshare 7.5-inch V2 e-Paper display.

Uses gpiod v2 for GPIO and spidev for SPI.
Chip select is managed by the kernel SPI driver.
"""

import errno
import logging
import time

import gpiod
import spidev
from gpiod.line import Bias, Direction, Value

logger = logging.getLogger(__name__)

# Raspberry Pi BCM GPIO numbers
RST_PIN = 17
DC_PIN = 25
CS_PIN = 8
BUSY_PIN = 24
PWR_PIN = 18

SPI_BUS = 0
SPI_DEVICE = 0
SPI_SPEED = 4_000_000
GPIO_CHIP = "/dev/gpiochip0"

_board = None


class GpioBoard:

    def __init__(self):
        self.spi = None
        self.lines = None

        self.names = {
            pin: f"GPIO{pin}"
            for pin in (RST_PIN, DC_PIN, PWR_PIN, BUSY_PIN)
        }

        try:
            config = {
                self.names[pin]: gpiod.LineSettings(
                    direction=Direction.OUTPUT,
                    output_value=Value.INACTIVE,
                )
                for pin in (RST_PIN, DC_PIN, PWR_PIN)
            }

            config[self.names[BUSY_PIN]] = gpiod.LineSettings(
                direction=Direction.INPUT,
                bias=Bias.PULL_DOWN,
            )

            self.lines = gpiod.request_lines(
                GPIO_CHIP,
                consumer="display-manager",
                config=config,
            )

            self.spi = spidev.SpiDev()
            self.spi.open(SPI_BUS, SPI_DEVICE)
            self.spi.mode = 0
            self.spi.max_speed_hz = SPI_SPEED

        except BaseException:
            self.close()
            raise

    def write_pin(self, pin, value):
        self.lines.set_value(
            self.names[pin],
            Value.ACTIVE if value else Value.INACTIVE,
        )

    def read_pin(self, pin):
        return self.lines.get_value(self.names[pin]) == Value.ACTIVE

    def spi_write(self, data):
        self.spi.writebytes2(data)

    def close(self):
        spi, self.spi = self.spi, None
        lines, self.lines = self.lines, None

        try:
            if spi is not None:
                spi.close()
        finally:
            if lines is not None:
                lines.release()


def _connected():
    if _board is None:
        raise RuntimeError("Display is not initialised")
    return _board


def digital_write(pin, value):
    # Chip select is handled automatically by the kernel SPI driver.
    if pin == CS_PIN:
        return

    _connected().write_pin(pin, bool(value))


def digital_read(pin):
    if pin != BUSY_PIN:
        raise ValueError(f"Unsupported GPIO input: {pin}")

    time.sleep(0.001)
    return int(_connected().read_pin(pin))


def delay_ms(milliseconds):
    time.sleep(milliseconds / 1000.0)


def spi_writebyte(data):
    _connected().spi_write(bytes(value & 0xFF for value in data))


def spi_writebyte2(data):
    _connected().spi_write(bytes(value & 0xFF for value in data))



class _Spi:
    def writebytes(self, data):
        spi_writebyte(data)

    def writebytes2(self, data):
        spi_writebyte2(data)


SPI = _Spi()

def module_init(cleanup=False):
    global _board

    if cleanup:
        raise RuntimeError("Software SPI cleanup mode is not supported")

    if _board is None:
        _board = GpioBoard()

    _board.write_pin(PWR_PIN, True)
    return 0


def module_exit(cleanup=False):
    global _board

    if _board is None:
        return

    board, _board = _board, None

    try:
        board.write_pin(RST_PIN, False)
        board.write_pin(DC_PIN, False)
        board.write_pin(PWR_PIN, False)
    finally:
        board.close()

    logger.debug("Display GPIO and SPI resources released")
