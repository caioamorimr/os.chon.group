---
title: Install on a TV box with eMMC memory
requirements:
  - TV box and its power supply
  - SD card, 8 GB or larger
  - USB keyboard
  - HDMI cable and a monitor
  - A computer with an SD card reader
---

1. **Write Multitool to the SD card**
   Download the Multitool image ([multitool-rk322x.xz](https://apt.undo.it:7243/multitool-rk322x.xz)) and write it to the card with balenaEtcher or a similar tool.
2. **Boot the box once with no image**
   Insert the card, connect the keyboard and the HDMI cable, and power on. Multitool resizes itself to use the whole card and then accepts new images. Then power the box off.

   If the box ignores the card and starts Android, power it on again while holding the reset button inside the AV jack.
3. **Copy chonOS to the card**
   Put the card back in your computer and copy the chonOS `.img.xz` into the `images` folder. Multitool reads it as it is, so do not decompress it.
4. **Burn the image to flash**
   Boot the box from the card again, choose Burn Image to Flash and select the chonOS image.
5. **Remove the SD card**
   When it finishes, power the box off, remove the card and power it on. chonOS now runs from the internal memory.
