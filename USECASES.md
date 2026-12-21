# Net2GDL90 use cases

[< Home](README.md)

Configuration in `$PREFIX/etc/net2gdl90.conf` is given, see [configuration](CONFIGURATION.md) for details.
```ini
[conf]
cli_arguments = ""
```

You must configure GDL90 input sources (applications), see examples [ADSB bridge](ADSBBRIDGE.md) and [BLE bridge](BLEBRIDGE.md). For SafeSky, read application documentation [here](https://docs.safesky.app/books/safesky-manuel-de-lutilisateur/page/safesky-et-votre-logiciel-de-navigation)

<!--TOC-->

- [Online only OGN/Opensky, no radio](#online-only-ognopensky-no-radio)
- [Online OGN/Opensky and radio ADSB/FLARM](#online-ognopensky-and-radio-adsbflarm)
- [Online OGN/Opensky/SafeSky and radio FANET](#online-ognopenskysafesky-and-radio-fanet)
- [Radio only OGN/ADSB](#radio-only-ognadsb)

<!--TOC-->

## Online only OGN/Opensky, no radio
```mermaid
flowchart LR
  FLARM[Aircraft FLARM] -->|FLARM| SOFTRF
  SOFTRF[SoftRF] -->|BLE| COMBRIDGE[Communication Bridge Pro]
  COMBRIDGE -->|GDL90 udp4010| NET2GDL90[Net2GDL90]
  MODES[Aircraft XPDR mode S] --> |ADS-B| SDR
  SDR[Software Defined Radio device] --> |USB| AVAREADSB
  AVAREADSB[Avare ADSB] -->|GDL90 udp4020| NET2GDL90
  NET2GDL90 --> |GDL90 udp4000| SDVFR[SDVFRNext]
```

`cli_arguments = "--no-gdl90in1 --no-gdl90in2"`

## Online OGN/Opensky and radio ADSB/FLARM
```mermaid
flowchart LR
  FLARM[Aircraft FLARM] -->|FLARM| SOFTRF
  SOFTRF[SoftRF] -->|BLE| COMBRIDGE[Communication Bridge Pro]
  COMBRIDGE -->|GDL90 udp4010| NET2GDL90[Net2GDL90]
  MODES[Aircraft XPDR mode S] --> |ADS-B| SDR
  SDR[Software Defined Radio device] --> |USB| AVAREADSB
  AVAREADSB[Avare ADSB] -->|GDL90 udp4020| NET2GDL90
  OGN[Open Glider Network] -->|APRS| NET2GDL90
  K[OpenSky API] -->|HTTPS| NET2GDL90
  NET2GDL90 --> |GDL90 udp4000| SDVFR[SDVFRNext]
```

`cli_arguments = ""`

## Online OGN/Opensky/SafeSky and radio FANET
```mermaid
flowchart LR
  FANET[Aircraft FANET] -->|FANET| SOFTRF
  SOFTRF[SoftRF] -->|BLE| COMBRIDGE[Communication Bridge Pro]
  COMBRIDGE -->|GDL90 udp4010| NET2GDL90[Net2GDL90]
  SAFESKY[Safesky App] -->|GDL90 udp4020| NET2GDL90
  OGN[Open Glider Network] -->|APRS| NET2GDL90
  K[OpenSky API] -->|HTTPS| NET2GDL90
  NET2GDL90 --> |GDL90 udp4000| SDVFR[SDVFRNext]
```

`cli_arguments = ""`

## Radio only OGN/ADSB
```mermaid
flowchart LR
  OGN[Aircraft OGN] -->|OGN| SOFTRF
  SOFTRF[SoftRF] -->|BLE| COMBRIDGE[Communication Bridge Pro]
  COMBRIDGE -->|GDL90 udp4010| NET2GDL90[Net2GDL90]
  MODES[Aircraft XPDR mode S] --> |ADS-B| SDR
  SDR[Software Defined Radio device] --> |USB| AVAREADSB
  AVAREADSB[Avare ADSB] -->|GDL90 udp4020| NET2GDL90
  NET2GDL90 --> |GDL90 udp4000| SDVFR[SDVFRNext]
```

`cli_arguments = "--no-ogn --no-opensky"`