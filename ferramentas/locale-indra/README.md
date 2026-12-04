# Localização do IndraOS

Módulo derivado de Calamares 3.4.2 (GPL-3.0-or-later). Mantém o mapa e as opções regionais do módulo locale. O relógio mostra a hora atual convertida pela base de fusos da distribuição para a cidade selecionada.

Para reconstruir no ambiente amd64 da ISO, use os cabeçalhos de Calamares 3.4.2, Qt 6.11, yaml-cpp, as ferramentas de desenvolvimento do Qt e o compilador C++. Execute `qmake6 locale.pro && make` nesta pasta. Instale a biblioteca produzida em `/usr/lib/calamares/modules/indra-locale/`.
