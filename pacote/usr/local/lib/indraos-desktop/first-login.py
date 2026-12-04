#!/usr/bin/python3
"""Apply session-only defaults once per user, after the desktop is ready."""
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
    backdrop=command('xfconf-query','-c','xfce4-desktop','-l')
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

def main():
    names=os.environ.get('XDG_CURRENT_DESKTOP','').lower().split(':')
    session=next((n for n in names if n in ('kde','xfce','lxqt','lxde')),None)
    if not session: return
    marker=Path(os.environ.get('XDG_STATE_HOME') or Path.home()/'.local/state')/'indraos'/('visual-'+session)
    if marker.exists(): return
    for _ in range(15):
        time.sleep(2)
        try:
            if session=='xfce': ready=xfce()
            elif session=='kde': ready=plasma()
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
