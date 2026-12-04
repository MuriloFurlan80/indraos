import html
import libcalamares

def run():
    gs = libcalamares.globalstorage
    mode = gs.value("firmwareType")
    if mode == "bios" and gs.value("bootLoader") is None:
        return None
    if mode not in ("bios", "efi"):
        return ("Instalação do GRUB", "Modo de inicialização desconhecido.")
    args = ["/usr/share/indraos-installer/preparar-grub", mode]
    if any(p.get("luksMapperName") for p in gs.value("partitions") or []):
        args.append("luks")
    try:
        libcalamares.utils.target_env_process_output(args)
    except Exception as exc:
        return ("Instalação do GRUB pela mídia do IndraOS", html.escape(str(exc)))
    return None
