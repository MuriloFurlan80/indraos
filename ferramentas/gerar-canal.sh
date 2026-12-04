#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
: "${GNUPGHOME:?Informe o diretório privado da chave de publicação}"
key=$(gpg --show-keys --with-colons pacote/usr/share/keyrings/indraos-archive.gpg | awk -F: '$1=="fpr"{print $10;exit}')
version=$(sed -n 's/^Version: //p' pacote/DEBIAN/control)
dpkg --validate-version "$version"
file="indraos-sistema_${version}_all.deb"
mkdir -p apt/pool
if [ -e "apt/pool/$file" ]; then
    echo "A versão $version já foi gerada. Incremente Version." >&2
    exit 1
fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -a pacote "$tmp/root"
chmod -R go-w "$tmp/root"
dpkg-deb --root-owner-group -Zxz --build "$tmp/root" "$tmp/$file"
mv "$tmp/$file" "apt/pool/$file"
cd apt
apt-ftparchive packages pool > Packages
gzip -n -c Packages > Packages.gz
mkdir "$tmp/index"
cp Packages Packages.gz "$tmp/index/"
apt-ftparchive -o APT::FTPArchive::Release::Origin=IndraOS \
    -o APT::FTPArchive::Release::Label=IndraOS release "$tmp/index" > "$tmp/Release"
mv "$tmp/Release" Release
gpg --batch --yes --local-user "$key" --digest-algo SHA256 --clearsign --output InRelease Release
gpg --batch --yes --local-user "$key" --digest-algo SHA256 --detach-sign --output Release.gpg Release
