from contextlib import contextmanager
import html
import json
from pathlib import Path
import urllib.request

import libcalamares

DIRECTORY = Path(__file__).resolve().parent
PROFILES = json.loads((DIRECTORY / 'profiles.json').read_text())

def selection():
    raw = libcalamares.globalstorage.value('packagechooser_desktops')
    chosen = set((raw or '').split(','))
    if not chosen or not chosen.issubset(PROFILES):
        raise ValueError('Volte à seleção e escolha pelo menos um ambiente gráfico.')
    return [name for name in PROFILES if name in chosen]

def preflight():
    try:
        if selection() == ['cinnamon']:
            return None
        with urllib.request.urlopen('https://deb.debian.org/debian/dists/forky/InRelease', timeout=12) as response:
            if b'BEGIN PGP SIGNED MESSAGE' not in response.read(100):
                raise ValueError('O endereço do repositório não retornou o índice do Debian.')
    except Exception as error:
        return ('Seleção de ambientes do IndraOS', 'Para baixar ambientes adicionais, conecte a rede e reinicie o instalador. Para instalar offline, selecione somente Cinnamon. ' + html.escape(str(error)))
    return None

@contextmanager
def target_dns():
    root = Path(libcalamares.globalstorage.value('rootMountPoint'))
    if not root.is_absolute() or root == Path('/'):
        raise ValueError('Destino do instalador inválido.')
    target = root/'etc/resolv.conf'
    if not target.is_symlink():
        yield
        return
    previous = target.readlink()
    dns = Path('/etc/resolv.conf').read_bytes()
    target.unlink()
    try:
        target.write_bytes(dns)
        yield
    finally:
        target.unlink(missing_ok=True)
        target.symlink_to(previous)

def install():
    try:
        selected = selection()
        if selected == ['cinnamon']:
            # The Calamares helper shipped by Debian still writes trixie here.
            root = Path(libcalamares.globalstorage.value('rootMountPoint'))
            if not root.is_absolute() or root == Path('/'):
                raise ValueError('Destino do instalador inválido.')
            (root / 'etc/apt/sources.list').write_text(
                'deb https://deb.debian.org/debian forky main contrib non-free non-free-firmware\n'
                'deb https://deb.debian.org/debian-security forky-security main contrib non-free non-free-firmware\n')
            return None
        username = libcalamares.globalstorage.value('username')
        if not username:
            raise ValueError('Não foi possível identificar a conta criada pelo instalador.')
        auto = libcalamares.globalstorage.value('autoLoginUser') == username
        args = [str(DIRECTORY / 'install.py'), username, 'auto' if auto else 'password', *selected]
        with target_dns():
            libcalamares.utils.target_env_process_output(args)
    except Exception as error:
        return ('Instalação dos ambientes gráficos', 'Verifique a rede, o espaço disponível e o registro do Calamares. ' + html.escape(str(error)))
    return None
