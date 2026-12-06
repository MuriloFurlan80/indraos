# IndraOS

Este repositório distribui as atualizações do IndraOS e guarda a configuração do seletor de ambientes do instalador. A ISO com o canal integrado instala o pacote `indraos-sistema`, a chave pública e o timer diário do systemd. Com acesso à internet, os sistemas instalados verificam o índice e instalam novas versões. As atualizações também aparecem no fluxo normal do APT.

## Na máquina instalada

Para conferir a versão instalada e a candidata, execute `apt-cache policy indraos-sistema`. Para verificar imediatamente, execute `sudo systemctl start indraos-atualizacoes.service`. Consulte o resultado com `journalctl -u indraos-atualizacoes.service` e o próximo horário com `systemctl list-timers indraos-atualizacoes.timer`.

## Publicar a próxima versão

1. Atualize os arquivos em `pacote/`. Para importar novamente os padrões mantidos no live-build e o seletor do Calamares, use `python3 ferramentas/importar.py /caminho/para/IndraOS`. Revise exclusões e acrescente novos caminhos à lista de importação quando necessário.
2. Incremente o campo `Version` de `pacote/DEBIAN/control`. Os aplicativos essenciais ficam no campo `Depends`. Ao acrescentar configurações em `/etc`, revise `pacote/DEBIAN/conffiles`.
3. Execute `GNUPGHOME=/caminho/privado/da/chave ferramentas/gerar-canal.sh` em um sistema com dpkg, apt-utils, gzip e GnuPG. Guarde uma cópia protegida da chave privada e do certificado de revogação fora do repositório.
4. Teste o pacote, revise o diff, faça o commit dos fontes e do diretório `apt/` e publique na branch `main`. O commit disponibiliza o índice e o pacote juntos. Cada versão tem seu próprio arquivo em `apt/pool/`.
5. Para uma nova ISO, substitua a versão anterior de `indraos-sistema` em `config/packages.chroot/` pelo novo pacote. Atualizações do instalador em `instalador/` entram na imagem por `config/includes.chroot/`. As listas de aplicativos usadas na imagem estão em `imagem/config/package-lists/`.

O pacote mantém os padrões do Cinnamon, a integração com Flatpak, a identidade visual e dependências como KDE Connect. O instalador é executado a partir da ISO. Mudanças de kernel, migrações de configuração e remoções de aplicativos precisam de pacotes ou scripts de atualização próprios para alcançar instalações existentes.

## Assinatura do canal

O APT valida o InRelease usando a chave indicada em `/etc/apt/sources.list.d/indraos.sources`. A impressão digital da primeira chave é `8F4F 606A 10E7 F042 3AEC BFF7 1F08 204A 459A D07F`.

## Instalador da ISO 1.0.1 rev. 2

A tela de localização exibe a hora atual na cidade escolhida. O módulo usa a base de fusos do sistema e inicia em São Paulo. Seu código-fonte está em `ferramentas/locale-indra/`.

O Calamares prepara o GRUB usando os pacotes da própria mídia em `instalador/usr/share/indraos-installer/boot/`. A seleção UEFI de 64 bits e a seleção BIOS usam pacotes distintos. Para renovar esse conjunto, resolva as dependências para ambas as modalidades e para LUKS contra o estado do dpkg da ISO, obtenha os arquivos dos índices assinados do Debian e regenere `Packages` nessa pasta com `apt-ftparchive packages . > Packages`. No live-build, a árvore `instalador/` entra em `config/includes.chroot/`. Os ambientes adicionais continuam sendo baixados durante a instalação.

## Ambientes gráficos na versão 1.0.2

Os menus dos aplicativos Debian aplicam as regras de visibilidade de GNOME e Plasma. Aplicativos compartilhados como KDE Connect, Firefox e LibreOffice ficam disponíveis em ambos. O dpkg atualiza essas regras quando instala, atualiza ou remove lançadores. Os atalhos personalizados têm prioridade.

O perfil Plasma inclui os painéis de rede, som, energia, monitores, Bluetooth, impressão, tela de login e bloqueio, permissões de Flatpak e firewall. A lista está em `pacote/usr/share/indraos/plasma-packages`. Em instalações anteriores com Plasma, o verificador diário completa esse conjunto uma vez por revisão da lista. O log fica em `journalctl -u indraos-atualizacoes.service`.

Na ISO 1.0.2, a etapa **Rede** abre o painel de Wi-Fi antes da seleção dos ambientes. É possível avançar sem conexão para instalar o Cinnamon. Para recompilar esse módulo, execute `qmake6 rede.pro && make` em `ferramentas/rede-indra/` com os cabeçalhos da versão do Calamares e do Qt da ISO.

## Identidade visual na versão 1.0.3

O pacote distribui o papel de parede do IndraOS para os modos claro e escuro do GNOME, o ícone do lançador no tema de ícones e a foto padrão da conta para os oito ambientes do instalador. A integração com AccountsService conserva fotos pessoais. No GNOME Shell, a extensão **Atividades do IndraOS** acrescenta o dragão ao botão Atividades e pode ser desativada em Extensões. O Plasma inclui uma tela de abertura própria. A tela de login Breeze usa a arte da distribuição quando mantém a configuração criada pelo instalador. Os demais ambientes usam seus próprios painéis e menus.
