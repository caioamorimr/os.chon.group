---
title: Install on an Allwinner H6 box
requirements:
  - TV box and its power supply
  - SD card, 8 GB or larger
  - USB keyboard
  - HDMI cable and a monitor
  - A computer with an SD card reader
---

1. **Write the image to the SD card**
   Use balenaEtcher (or a similar tool) on your computer. Select the downloaded `.img.xz`, choose the SD card and write. You do not need to decompress the file.
2. **Boot the box from the card**
   Insert the card in the TV box, connect the HDMI cable and the keyboard, and power on.
3. **Install to the internal memory**
   On the first boot, chonOS asks if you want to install the image to the eMMC. Answer yes and wait for the installation to run.
4. **Power off**
   When the installation ends, chonOS asks you to confirm the power off. It then explains what to do next.
5. **Remove the card and power on again**
   After the box turns off, remove the SD card and unplug and replug the power supply. The box now boots chonOS from its internal memory and sets up the Wi-Fi.
