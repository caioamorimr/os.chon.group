---
title: First access
---

1. **Connect to the board's Wi-Fi**
   After the first boot, the board creates its own Wi-Fi network. The name is `EmbeddedMAS` followed by the board's MAC address, and the network has no password. Connect your phone or computer to it. The first boot can take a few minutes, so if the network does not appear yet, wait and try again.
2. **Open the web interface**
   In your browser, go to `https://my.bot.chon.group:3270`. Type the whole address, including `https://`, or the browser may search the web instead of opening the board.
3. **Sign in**
   Use `root` as the user and `root` as the password.
4. **Give the board a name**
   Click `Domain`, type a name for the board and click `Save`. This name is used in the address you will use from now on.
5. **Join your local network**
   Click `Networks`, choose your Wi-Fi network and enter its password. Passwords with some special characters (`#$*&'"!%`) may not work; this is a known limitation, so prefer a password without them if the connection fails.
6. **Reboot and reconnect**
   Reboot the board from the menu in the top-right corner (`…` → `Reboot`) and wait a few minutes. Connect your computer to the same Wi-Fi network, then open `https://YOUR-CHONOS-NAME.bot.chon.group:3270`, replacing `YOUR-CHONOS-NAME` with the name you chose.
7. **Keep the board updated**
   On a computer connected to the same network, run:

   ```sh
   ssh root@YOUR-CHONOS-NAME.bot.chon.group "chonosUpdate"
   ```

   The same `…` menu has `Reboot` and `Shutdown` when you need to turn the board off.

> If you change the board's name later, the address changes too. Use the new name in the browser and in the update command.

