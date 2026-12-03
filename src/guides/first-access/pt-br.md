---
title: Primeiro acesso
---

1. **Conecte-se ao Wi-Fi da placa**
   Depois do primeiro boot, a placa cria a própria rede Wi-Fi. O nome é `EmbeddedMAS` seguido do endereço MAC da placa, e a rede não tem senha. Conecte o celular ou o computador nela. O primeiro boot pode demorar alguns minutos; se a rede ainda não aparecer, espere e tente de novo.
2. **Abra a interface web**
   No navegador, acesse `https://my.bot.chon.group:3270`. Digite o endereço completo, com `https://`, senão o navegador pode fazer uma busca na web em vez de abrir a placa.
3. **Entre**
   Use `root` como usuário e `root` como senha.
4. **Dê um nome à placa**
   Clique em `Domain`, digite um nome para a placa e clique em `Save`. Esse nome passa a fazer parte do endereço que você vai usar daqui em diante.
5. **Passe para a sua rede local**
   Clique em `Networks`, escolha a sua rede Wi-Fi e informe a senha. Senhas com alguns caracteres especiais (`#$*&'"!%`) podem não funcionar; é uma limitação conhecida, então prefira uma senha sem eles se a conexão falhar.
6. **Reinicie e conecte de novo**
   Reinicie a placa pelo menu no canto superior direito (`…` → `Reboot`) e aguarde alguns minutos. Conecte o computador na mesma rede Wi-Fi e abra `https://SEU-NOME.bot.chon.group:3270`, trocando `SEU-NOME` pelo nome que você escolheu.
7. **Mantenha a placa atualizada**
   Em um computador conectado à mesma rede, execute:

   ```sh
   ssh root@SEU-NOME.bot.chon.group "chonosUpdate"
   ```

   O mesmo menu `…` tem `Reboot` e `Shutdown` quando você precisar desligar a placa.

> Se você mudar o nome da placa depois, o endereço também muda. Use o novo nome no navegador e no comando de atualização.

