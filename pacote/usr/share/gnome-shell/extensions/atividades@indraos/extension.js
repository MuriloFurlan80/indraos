import Gio from 'gi://Gio';
import St from 'gi://St';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

export default class AtividadesIndra extends Extension {
    enable() {
        const button = Main.panel.statusArea.activities;
        const indicator = button?.get_first_child();
        if (!indicator)
            return;
        this.box = new St.BoxLayout({style: 'spacing: 5px;'});
        this.indicator = indicator;
        this.box.add_child(new St.Icon({
            gicon: Gio.FileIcon.new(Gio.File.new_for_path('/usr/share/pixmaps/indraos-menu.png')),
            icon_size: 20,
        }));
        button.remove_child(indicator);
        this.box.add_child(indicator);
        button.add_child(this.box);
    }

    disable() {
        if (!this.box)
            return;
        const button = this.box.get_parent();
        this.box.remove_child(this.indicator);
        this.box.destroy();
        button?.add_child(this.indicator);
        this.box = null;
        this.indicator = null;
    }
}
