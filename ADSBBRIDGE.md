# Android ADSB to GDL90 bridge

To receive an ADS-B stream from an [SDR](https://en.wikipedia.org/wiki/Software-defined_radio) device like the [RTL-SDR.com V4](https://www.rtl-sdr.com/V4/), install [Avare ADSB](https://play.google.com/store/apps/details?id=bs.Avare.ADSB&hl=en-US), documentation [here](https://hiz.ch/index.php/adsb-receiver-avare-adsb)

## Configuration

1. Run avare
2. Tap `Options`, select `Send/receive data via Network (UDP)`
    * Check `GDL90`
    * Check `Destination` and set
        * IP: `127.0.0.1`
        * Port: `4020`
3. Tap `Advanced`
    * Check `Disable USB auto-launch`, this will prevent opening application when USB SDR is plugged (it will be launched by net2gdl90)
    * Check `Send to backgound after start`