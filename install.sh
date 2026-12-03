#!/bin/bash

GIT_URL=https://github.com/fyjet/net2gdl90.git

set -xe

# Android installation
if [ `uname -o` == "Android" ]; then
	echo "Installing Android (Termux) packages"
	pkg install -y termux-api python3
	apt install -y rust
	LDFLAGS="-L/data/data/com.termux/files/usr/lib -lpython3.14" pip install -y --no-cache-dir --no-binary tibs tibs
	patchelf --add-needed libpython3.14.so /data/data/com.termux/files/usr/lib/python3.14/site-packages/tibs/tibs.abi3.so
	pip install -y ogn-client bitstring
fi

# Generic linux installation
cd ~
if test -d ~/net2gdl90; then
	echo "Updating existing installation"
	cd net2gdl90
	git pull
	cp parameters_template.conf ~/.config/net2gdl90/
else
	echo "Initial installation"
	git clone $GIT_URL
	cd net2gdl90
	# Copy configuration template if it does nos exists
	mkdir -p ~/.config/net2gdl90/
	if ! test -f ~/.config/net2gdl90/parameters.conf; then
		echo "Enter parameters in ~/.config/net2gdl90/parameters.conf"
		cp parameters_template.conf ~/.config/net2gdl90/parameters.conf
		cp parameters_template.conf ~/.config/net2gdl90/
	fi

	# Create shortcuts directory
	mkdir -p ~/.shortcuts/
fi

# Update shortcut launcher
cp net2gdl90.sh ~/.shortcuts/
chmod +x ~/.shortcuts/net2gdl90.sh

echo "Done"
