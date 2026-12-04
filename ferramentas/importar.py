#!/usr/bin/env python3
"""Importe do live-build os padrões que também pertencem ao sistema instalado."""
from pathlib import Path
import shutil
import sys

src = Path(sys.argv[1]) / 'config/includes.chroot'
repo = Path(__file__).resolve().parents[1]
assets = [
    'etc/skel/.face', 'etc/flatpak/remotes.d/flathub.flatpakrepo',
    'etc/xdg/x-cinnamon-mimeapps.list', 'etc/xdg/autostart/indraos-kde-wallpaper.desktop',
    'usr/share/pixmaps/IndraOS', 'usr/share/pixmaps/indraos.png', 'usr/share/pixmaps/indraos-menu.png',
    'usr/share/icons/hicolor/256x256/apps/indraos.png', 'usr/share/backgrounds/IndraOS',
    'usr/local/lib/indraos-desktop/first-login.py',
    'usr/share/glib-2.0/schemas/99_indraos_*.gschema.override',
]
installer = ['etc/calamares', 'usr/share/indraos-installer', 'usr/lib/calamares/modules/indra-*',
             'usr/local/lib/indraos-desktop/*.py','usr/local/lib/indraos-desktop/profiles.json']
for destination, patterns in [('pacote', assets), ('instalador', installer)]:
    for pattern in patterns:
        matches = list(src.glob(pattern))
        if not matches:
            raise SystemExit(f'Arquivo obrigatório ausente: {pattern}')
        for path in matches:
            target = repo / destination / path.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            if path.is_dir():
                shutil.copytree(path, target, dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
            else:
                shutil.copy2(path, target)
