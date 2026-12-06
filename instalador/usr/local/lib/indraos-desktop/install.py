#!/usr/bin/python3
"""Executed by Calamares inside the installed system after sources-final."""
import configparser
import json
import os
import pwd
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILES = json.loads((HERE / 'profiles.json').read_text())
WALL = '/usr/share/backgrounds/IndraOS/fundo-kde.png'
ICON = '/usr/share/pixmaps/indraos-menu.png'

def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)

def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value)

def update_ini(path, section, values):
    path = Path(path)
    conf = configparser.RawConfigParser(strict=False)
    conf.optionxform = str
    conf.read(path)
    if not conf.has_section(section):
        conf.add_section(section)
    for key, val in values.items():
        conf.set(section, key, val)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w') as stream:
        conf.write(stream, space_around_delimiters=False)

def install_packages(selected, dm):
    write('/etc/apt/sources.list', 'deb https://deb.debian.org/debian forky main contrib non-free non-free-firmware\n'
          'deb https://deb.debian.org/debian-security forky-security main contrib non-free non-free-firmware\n')
    apt = ['apt-get', '-o', 'Dir::Etc::sourcelist=/etc/apt/sources.list', '-o', 'Dir::Etc::sourceparts=-',
           '-o','Acquire::Retries=2', '-o','Acquire::https::Timeout=30','-o','Dpkg::Options::=--force-confold']
    run(*apt, '-o', 'APT::Update::Error-Mode=any', 'update')
    packages = {p for key in selected for p in PROFILES[key]['packages']}
    if 'plasma' in selected:
        packages.update(Path('/usr/share/indraos/plasma-packages').read_text().split())
    packages.update(['cinnamon','kdeconnect',dm])
    if dm == 'sddm':
        packages.add('sddm-theme-breeze')
    run('debconf-set-selections', input=f'{dm} shared/default-x-display-manager select {dm}\n', text=True)
    run(*apt, '-y', '--no-install-recommends','--no-remove','install',*sorted(packages))

def brand(selected, user):
    schemas = Path('/usr/share/glib-2.0/schemas')
    groups = []
    if {'gnome','flashback'} & set(selected):
        groups.append(f"[org.gnome.desktop.background]\npicture-uri='file://{WALL}'\npicture-uri-dark='file://{WALL}'\npicture-options='zoom'")
    if 'mate' in selected:
        groups.append(f"[org.mate.background]\npicture-filename='{WALL}'\npicture-options='zoom'\n[org.mate.panel.menubar]\nicon-name='indraos-menu'")
    if 'flashback' in selected:
        layouts = Path('/usr/share/gnome-panel/layouts')
        stock = (layouts/'gnome-flashback.layout').read_text()
        custom = stock.replace('org.gnome.gnome-panel.menu::menu-bar', 'org.gnome.gnome-panel.menu::menu-button')
        write(layouts/'indraos-flashback.layout',custom)
        groups.append(f"[org.gnome.gnome-panel.general:GNOME-Flashback]\ndefault-layout='indraos-flashback'\n[org.gnome.gnome-panel.applet.menu-button]\ncustom-icon='{ICON}'")
    if groups:
        write(schemas/'99_indraos_ambientes.gschema.override','\n\n'.join(groups)+'\n')
        run('glib-compile-schemas',str(schemas))
    if 'lxqt' in selected:
        path=Path('/etc/xdg/lxqt/panel.conf')
        template=path if path.exists() else Path('/usr/share/lxqt/panel.conf')
        data=template.read_text()
        # Only the launcher sections use these icons.
        chunks=re.split(r'(?m)(?=^\[)',data)
        for i,chunk in enumerate(chunks):
            if re.search(r'(?m)^type=(fancymenu|mainmenu)$',chunk):
                chunk=re.sub(r'(?m)^(icon|ownIcon)=.*\n?', '',chunk)
                chunks[i]=chunk.rstrip()+f'\nicon={ICON}\nownIcon=true\n\n'
        write(path,''.join(chunks))
    if 'lxde' in selected:
        rel=Path('.config/lxpanel/LXDE/panels/panel')
        template=Path('/etc/xdg/lxpanel/LXDE/panels/panel').read_text()
        template=re.sub(r'(type\s*=\s*menu\s+Config\s*\{\s*image\s*=)[^\n]+',r'\g<1>'+ICON,template,count=1)
        write(Path('/etc/skel')/rel,template)
        run('runuser','-u',user.pw_name,'--','install','-D','-m','644',str(Path('/etc/skel')/rel),str(Path(user.pw_dir)/rel))

def set_login(selected, dm, user, autologin):
    preferred = selected[0]
    sessions = [Path(folder)/(name+'.desktop') for name in PROFILES[preferred]['sessions']
                for folder in ['/usr/share/wayland-sessions','/usr/share/xsessions']]
    session=next((p for p in sessions if p.is_file()), None)
    if session is None:
        raise RuntimeError('Sessão de login ausente para '+PROFILES[preferred]['name'])
    if dm=='lightdm':
        write('/etc/lightdm/lightdm.conf.d/99-z-indraos-session.conf',f'[Seat:*]\nuser-session={session.stem}\nautologin-session={session.stem}\n')
    else:
        write('/etc/sddm.conf.d/99-z-indraos.conf',
              f'[Theme]\nCurrent=breeze\n[Users]\nRememberLastUser=true\nRememberLastSession=true\n[Autologin]\nUser={user.pw_name if autologin else ""}\nSession={session.name}\n')
        update_ini('/usr/share/sddm/themes/breeze/theme.conf.user','General',{'background':WALL,'type':'image','showlogo':'shown','logo':ICON})
        state=Path('/var/lib/sddm/state.conf')
        update_ini(state,'Last',{'User':user.pw_name,'Session':str(session)})
        service_user=pwd.getpwnam('sddm')
        os.chown(state,service_user.pw_uid,service_user.pw_gid)
    write('/etc/X11/default-display-manager','/usr/sbin/'+dm+'\n')
    run('systemctl','--root=/','enable','--force',dm+'.service')
    account=Path('/var/lib/AccountsService/users')/user.pw_name
    update_ini(account,'User',{'Session':session.stem,'XSession':session.stem,'Icon':'/usr/share/indraos/avatar.png'})
    account.chmod(0o600)
    run('runuser','-u',user.pw_name,'--','tee',user.pw_dir+'/.dmrc',
        input=f'[Desktop]\nSession={session.stem}\n',text=True,stdout=subprocess.DEVNULL)

def main():
    username, login, *selected=sys.argv[1:]
    if not selected or not set(selected).issubset(PROFILES) or login not in ('auto','password'):
        raise ValueError('Seleção de instalação inválida')
    user=pwd.getpwnam(username)
    dm='sddm' if {'gnome','plasma'}.intersection(selected) else 'lightdm'
    os.environ['DEBIAN_FRONTEND']='noninteractive'
    avatar = Path("/etc/skel/.face").read_bytes()
    install_packages(selected,dm)
    Path("/etc/skel/.face").write_bytes(avatar)
    brand(selected,user)
    set_login(selected,dm,user,login=='auto')

if __name__=='__main__':
    main()
