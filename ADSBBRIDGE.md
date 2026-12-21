# Android ADSB to GDL90 bridge

[< Home](README.md)

To receive an ADS-B stream from an [SDR](https://en.wikipedia.org/wiki/Software-defined_radio) device like the [RTL-SDR.com V4](https://www.rtl-sdr.com/V4/), install [Avare ADSB](https://play.google.com/store/apps/details?id=bs.Avare.ADSB&hl=en-US), documentation [here](https://hiz.ch/index.php/adsb-receiver-avare-adsb)

You can purchase the [Pro version](https://play.google.com/store/apps/details?id=bs.Avare.ADSB.Pro&hl=en-US) for a low price (less than €2.5); application will continue toi work after 500 packets.

## Configuration

1. Run avare ADSB
2. Tap `Options`, select `Send/receive data via Network (UDP)`
    * Check `GDL90`
    * Check `Disable GDL90 ownship reports`
    * Check `Destination` and set
        * IP: `127.0.0.1`
        * Port: `4020`
3. Tap `Advanced`
    * Check `Disable USB auto-launch`, this will prevent opening application when USB SDR is plugged (it will be launched by net2gdl90)
    * Check `Enable auto-restart`