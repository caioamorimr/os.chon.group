# os.chon.group

Este repositório contém o código-fonte do site **os.chon.group**, criado para apresentar o chonOS, suas imagens e os guias de instalação por aparelho.

O site em produção não depende de Node.js, Python ou banco de dados.

## Importação no servidor

Clone o repositório no servidor ou na máquina usada para publicar:

```sh
git clone https://github.com/caioamorimr/os.chon.group.git
cd os.chon.group
```

Os únicos programas necessários para gerar o site são:

- Node.js 22.23.4 ou superior;
- npm;

## Publicação

Instale as dependências, execute as verificações e publique o site:

```sh
npm ci
npm run ci
DEPLOY_TARGET=usuario@servidor:/var/www/os.chon.group/ ./deploy/deploy.sh
```

Antes da publicação, o servidor precisa ter:

- o domínio `os.chon.group` apontando para ele;
- Nginx instalado;
- HTTPS configurado;
- o diretório `/var/www/os.chon.group/` criado.

A configuração do Nginx está pronta em `deploy/nginx.conf`. Ela pode ser usada como base em:

```text
/etc/nginx/sites-available/os.chon.group
```

Depois de configurar o domínio e o certificado HTTPS, reinicie o Nginx conforme a administração do servidor.

## Atualização das informações

Os principais conteúdos ficam em:

- `src/data/manifest.json`: aparelhos, categorias e imagens disponíveis;
- `src/guides/`: guias de instalação;
- `public/devices/`: fotos dos aparelhos;
- `src/data/credits.json`: créditos das fotos e link para a origem de cada imagem;
- `src/i18n.ts`: textos em português e inglês.

As fotos ficam em `public/devices/<id>.webp`, em um quadrado com fundo transparente. As placas Raspberry Pi vêm do Wikimedia Commons e mantêm a licença Creative Commons indicada em `credits.json`. As TV boxes usam fotos de produto das lojas listadas no mesmo arquivo, reproduzidas apenas para ajudar na identificação do modelo.

Após alterações no conteúdo ou no código, execute novamente:

```sh
npm run ci
```

## Atualização das estatísticas

O site também possui uma página de estatísticas. Um arquivo inicial já está incluído, e o servidor pode atualizá-lo automaticamente com o script `scripts/fetch-stats.py`.

Uma configuração de execução periódica está disponível em `deploy/crontab.example`.

## Estrutura resumida

- `src/`: código-fonte do site;
- `public/`: imagens e arquivos públicos;
- `deploy/`: scripts e configurações do servidor;
- `.github/workflows/`: verificações e publicação automatizada;
- `tests/`: testes do projeto.
