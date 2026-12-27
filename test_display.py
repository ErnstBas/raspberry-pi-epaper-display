import logging
from PIL import Image, ImageDraw, ImageFont

from display.drivers import epd7in5_V2

logging.basicConfig(level=logging.INFO)

epd = epd7in5_V2.EPD()

initialised = False

#try:
#    print("Initialising Waveshare display...")
#    epd.init()
#    initialised = True

try:
    print("Initialising Waveshare display...")
    result = epd.init()
    if result != 0:
        raise RuntimeError(f"Display initialisation failed: {result}")
    initialised = True

    print("Creating test image...")
    image = Image.new("1", (800, 480), 255)
    draw = ImageDraw.Draw(image)

    draw.rectangle((10, 10, 790, 470), outline=0, width=3)
    draw.text((40, 40), "DISPLAY MANAGER", fill=0)
    draw.line((40, 90, 760, 90), fill=0, width=2)

    draw.text((40, 130), "Waveshare 7.5 inch V2", fill=0)
    draw.text((40, 180), "800 x 480 pixels", fill=0)
    draw.text((40, 230), "Standalone display test", fill=0)

    draw.text((40, 380), "Raspberry Pi - display-manager", fill=0)

    print("Sending image to display...")
    epd.display(epd.getbuffer(image))

    print("Display update completed.")

#finally:
#    print("Putting display to sleep...")
#    epd.sleep()

finally:
    from display.drivers import epdconfig

    if initialised:
        print("Putting display to sleep...")
        try:
            epd.sleep()
        finally:
            epdconfig.module_exit()
    else:
        print("Initialisation failed; releasing display resources...")
        epdconfig.module_exit()

print("Test finished.")
