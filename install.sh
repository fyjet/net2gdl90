#!/bin/bash
#
# Installation script
#
# pkg update
# curl https://raw.githubusercontent.com/fyjet/net2gdl90/refs/heads/main/install.sh | bash 

GITHUB_PROJECT_URL=https://github.com/fyjet/net2gdl90
ARCH=aarch64
PACKAGE_NAME=net2gdl90
DEST=$TMPDIR

echo "$PACKAGE_NAME installer/updater"
echo "---------------------------"

echo "Checking prerequisites"
if [ `uname -o` != "Android" ]; then
	echo "Installer runs only on termux Android, use manual installation on other systems"
	exit 1
fi

dpkg -l wget openssl-tool >/dev/null 2>&1
if [ $? != 0 ]; then
	echo "Installing openssl-tool"
	pkg install -y wget openssl-tool
fi

dpkg -l $PACKAGE_NAME >/dev/null 2>&1
if [ $? -ne 0 ]; then
	ACTION="First installation"
else
	ACTION="Upgrade"
fi
echo $ACTION from Github repository

LATEST_RELEASE=$(wget -O- -q --header='Accept: application/json' ${GITHUB_PROJECT_URL}/releases/latest)
LATEST_VERSION=$(echo $LATEST_RELEASE | sed -e 's/.*"tag_name":"\([^"]*\)".*/\1/')
LATEST_NUMBER=$(echo $LATEST_VERSION | sed 's/^v//')
ARTIFACT_URL="${GITHUB_PROJECT_URL}/releases/download/$LATEST_VERSION/${PACKAGE_NAME}_${LATEST_NUMBER}_${ARCH}.deb"
rm -f $DEST/${PACKAGE_NAME}_${LATEST_NUMBER}_${ARCH}.deb

echo -n "Downloading $ARTIFACT_URL "
wget -q -P $DEST $ARTIFACT_URL
if [ $? != 0 ]; then
	echo "!!! Error, stop"
	exit 1
else
	echo "...Done"
fi
echo -n "$ACTION $PACKAGE_NAME "
dpkg -i $DEST/${PACKAGE_NAME}_${LATEST_NUMBER}_${ARCH}.deb >/dev/null
if [ $? != 0 ]; then
	echo "!!! Error, stop"
	rm -f $DEST/${PACKAGE_NAME}_${LATEST_NUMBER}_${ARCH}.deb
	exit 1
else
	echo "...Done"
	rm -f $DEST/${PACKAGE_NAME}_${LATEST_NUMBER}_${ARCH}.deb
fi

if [ "$ACTION" != "Upgrade" ]; then
	echo
	echo "This is your first installation of $PACKAGE_NAME, please update configuration in \$PREFIX/etc/net2gdl90.conf"
fi

python $PREFIX/opt/net2gdl90.py --version
if [ $? != 0 ]; then
	echo "Error after installation"
	exit 2
else
	echo
	echo "Enjoy !"
fi
