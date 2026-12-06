#!/usr/bin/python3
"""Apply session-only defaults once per user, after the desktop is ready."""
import filecmp
import os
import re
import subprocess
import time
from pathlib import Path

WALL='/usr/share/backgrounds/IndraOS/fundo-kde.png'
ICON='/usr/share/pixmaps/indraos-menu.png'

def command(*args):
    return subprocess.check_output(args, text=True, timeout=12).strip()

def xfce():
    panels=command('xfconf-query','-c','xfce4-panel','-l')
    # An empty backdrop channel is normal on the first Xfce login.
    backdrop=subprocess.run(['xfconf-query','-c','xfce4-desktop','-l'],
                            capture_output=True, text=True, timeout=12).stdout
    images=[p for p in backdrop.splitlines() if p.endswith('/last-image')]
    # A fresh Xfce profile may have no saved backdrop properties yet.
    monitors = re.findall(r'^([^ ]+) connected(?: primary)? [0-9]+x[0-9]+', command('xrandr','--query'), re.M)
    if not images and not monitors:
        return False
    for monitor in monitors:
        candidate=f'/backdrop/screen0/monitor{monitor}/workspace0/last-image'
        if candidate not in images:
            images.append(candidate)
    for prop in images:
        command('xfconf-query','-c','xfce4-desktop','-p',prop,'-n','-t','string','-s',WALL)
    for prop in panels.splitlines():
        if not re.fullmatch(r'/plugins/plugin-\d+',prop):
            continue
        name=command('xfconf-query','-c','xfce4-panel','-p',prop)
        if name in ('applicationsmenu','whiskermenu'):
            command('xfconf-query','-c','xfce4-panel','-p',prop+'/button-icon','-n','-t','string','-s',ICON)
    return True

def plasma():
    script='''var found = false;
for (const panel of panels()) {
  for (const widget of panel.widgets()) {
    if (["org.kde.plasma.kickoff", "org.kde.plasma.kicker", "org.kde.plasma.kickerdash"].includes(widget.type)) {
      widget.currentConfigGroup = ["General"]; widget.writeConfig("icon", "indraos-menu"); found = true;
    }
  }
}
print(found ? "indra-ready" : "waiting");'''
    result=command('gdbus','call','--session','--dest','org.kde.plasmashell','--object-path','/PlasmaShell',
                   '--method','org.kde.PlasmaShell.evaluateScript',script)
    if 'indra-ready' not in result: return False
    command('plasma-apply-wallpaperimage',WALL)
    return True

def account_avatar():
    from gi.repository import Gio, GLib

    face = Path.home()/'.face'
    avatar = Path('/usr/share/indraos/avatar.png')
    distro_defaults = [Path('/etc/skel/.face.debian'), avatar]

    def stock(path):
        return any(p.is_file() and filecmp.cmp(path, p, shallow=False) for p in distro_defaults)

    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    service = 'org.freedesktop.Accounts'

    def call(path, interface, method, signature, args):
        return bus.call_sync(service, path, interface, method, GLib.Variant(signature, args),
                             None, Gio.DBusCallFlags.NONE, 5000, None).unpack()

    path, = call('/org/freedesktop/Accounts', service, 'FindUserById', '(x)', (os.getuid(),))
    current, = call(path, 'org.freedesktop.DBus.Properties', 'Get', '(ss)', (service+'.User', 'IconFile'))
    current = Path(current) if current else None
    if current and current.is_file() and current != face and not stock(current):
        return
    picture = face if face.is_file() and not stock(face) else avatar
    if picture == avatar and (not face.exists() or not filecmp.cmp(face, avatar, shallow=False)):
        import shutil
        if not face.is_symlink():
            shutil.copyfile(avatar, face)
    # AccountsService makes this picture available to greeters outside the home.
    call(path, service+'.User', 'SetIconFile', '(s)', (str(picture),))

def gnome():
    from gi.repository import Gio
    settings = Gio.Settings.new('org.gnome.shell')
    uuid = 'atividades@indraos'
    if uuid not in settings.get_strv('disabled-extensions'):
        enabled = settings.get_strv('enabled-extensions')
        if uuid not in enabled:
            if not settings.set_strv('enabled-extensions', [*enabled, uuid]):
                return False
            Gio.Settings.sync()
    return True

def main():
    names=os.environ.get('XDG_CURRENT_DESKTOP','').lower().split(':')
    state=Path(os.environ.get('XDG_STATE_HOME') or Path.home()/'.local/state')/'indraos'
    state.mkdir(parents=True, exist_ok=True)
    if not (state/'avatar-v1').exists():
        from gi.repository import GLib
        try:
            account_avatar()
            (state/'avatar-v1').touch()
        except (OSError, GLib.Error) as error:
            print('Avatar do IndraOS:', error, flush=True)
    if 'gnome-flashback' in names or os.environ.get('DESKTOP_SESSION','').startswith('gnome-flashback'):
        return
    session=next((n for n in names if n in ('kde','xfce','lxqt','lxde','gnome')),None)
    if not session: return
    marker=state/('visual-'+session)
    if marker.exists(): return
    for _ in range(15):
        time.sleep(2)
        try:
            if session=='xfce': ready=xfce()
            elif session=='kde': ready=plasma()
            elif session=='gnome': ready=gnome()
            else:
                pcman='pcmanfm-qt' if session=='lxqt' else 'pcmanfm'
                command(pcman,'--profile='+('lxqt' if session=='lxqt' else 'LXDE'),'--set-wallpaper='+WALL,'--wallpaper-mode=fit')
                ready=True
            if ready:
                marker.parent.mkdir(parents=True,exist_ok=True)
                marker.touch()
                return
        except (OSError,subprocess.SubprocessError):
            pass

if __name__=='__main__': main()
