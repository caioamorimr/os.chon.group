---
title: Instalar em uma TV box Allwinner H6
requirements:
  - TV box e a fonte dela
  - Cartão SD de 8 GB ou mais
  - Teclado USB
  - Cabo HDMI e um monitor
  - Um computador com leitor de cartão SD
---

1. **Grave a imagem no cartão SD**
   Use o balenaEtcher (ou outra ferramenta parecida) no seu computador. Selecione o `.img.xz` baixado, escolha o cartão SD e grave. Não precisa descompactar o arquivo.
2. **Ligue a caixa a partir do cartão**
   Insira o cartão na TV box, conecte o cabo HDMI e o teclado e ligue.
3. **Instale na memória interna**
   No primeiro boot, o chonOS pergunta se você quer instalar a imagem na eMMC. Responda que sim e aguarde a instalação.
4. **Desligue**
   Quando a instalação terminar, o chonOS pede para você confirmar o desligamento. Depois ele explica o que fazer em seguida.
5. **Retire o cartão e ligue de novo**
   Depois que a caixa desligar, retire o cartão SD e desconecte e reconecte a fonte de energia. A caixa agora inicia o chonOS pela memória interna e configura o Wi-Fi.
