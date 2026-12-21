# Android BLE to UDP bridge

[< Home](README.md)

To receive a GDL90 stream over UDP from a BLE device (such as a LilyGO T-Echo running SoftRF), a bridge application must be used.

Communication Bridge Pro can be installed from the [Google Play Store](https://play.google.com/store/apps/details?id=masar.bluetoothbridge.pro&hl=en&pli=1), see [user guide](https://sites.google.com/view/communication-utilities/bridge-user-guide?pli=1&authuser=0)

You can purchase the Pro version for a low price (less than €4); your configuration will be saved and autostart will be enabled.

## Configuration example for T-Echo (FLARM trafic)

See [complete tutorial in french](https://avioniqueulm.pages-perso.free.fr/materiel/information-trafic-sdvfr-t-echo/) with pictures

1. Activate bluetooth, opens Communication bridge and connect T-Echo
2. In **bridge** section, choose `Retransmit A->B only`
3. In **Device A** section
    * Select task `Connect to BLE device`
    * Check `Automatically try to reconnect`
    * Select `SoftRF-xxxxx-LE`
    * In service list, scroll down and select 3rd line from the end `Service 0000ffe0-...`
    * Tap `RX` then `Connect`
4. In **Device B** section
    * Select task `Open UDP socket`
    * Enter parameters
        * Local (listening) port: `4001`
        * Remote IP: `127.0.0.1`
        * Port: `4010` (port used to set UDP socket)
    * Tap `Open socket`
5. In **Parameters** section
    * Autostart settings, Set, `all`
    * Autostart settings, `Autostart enabled`
    * Set configuration to save: `all`
