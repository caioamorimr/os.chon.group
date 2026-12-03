---
title: Instalar em uma TV box com memória eMMC
requirements:
  - TV box e a fonte dela
  - Cartão SD de 8 GB ou mais
  - Teclado USB
  - Cabo HDMI e um monitor
  - Um computador com leitor de cartão SD
---

1. **Grave o Multitool no cartão SD**
   Baixe a imagem do Multitool ([multitool-rk322x.xz](https://apt.undo.it:7243/multitool-rk322x.xz)) e grave no cartão com o balenaEtcher ou outra ferramenta parecida.
2. **Ligue a caixa uma vez, sem nenhuma imagem**
   Insira o cartão, conecte o teclado e o cabo HDMI e ligue. O Multitool se redimensiona para usar o cartão inteiro e passa a aceitar novas imagens. Depois, desligue a caixa.

   Se a caixa ignorar o cartão e iniciar o Android, ligue de novo com o botão de reset dentro da entrada AV pressionado.
3. **Copie o chonOS para o cartão**
   Coloque o cartão de volta no computador e copie o `.img.xz` do chonOS para a pasta `images`. O Multitool lê o arquivo como está, então não descompacte.
4. **Grave a imagem na memória**
   Ligue a caixa de novo a partir do cartão, escolha Burn Image to Flash e selecione a imagem do chonOS.
5. **Retire o cartão SD**
   Quando terminar, desligue a caixa, retire o cartão e ligue de novo. Agora o chonOS roda a partir da memória interna.
