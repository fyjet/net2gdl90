"""OpenGliderNetwork conneciotn manager"""

def stop_ogn_client(client) -> None:
    """Hang stop APRS client on keyboard interruption"""
    if client is None:
        return
    try:
        client.disconnect()
    except Exception: # pylint: disable=broad-exception-caught # type: ignore
        pass
    # Certains clients APRS/OGN gardent un socket ouvert : on tente de le fermer si présent
    for attr in ("sock", "_sock", "socket", "_socket", "client"):
        obj = getattr(client, attr, None)
        if obj is not None and hasattr(obj, "close"):
            try:
                obj.close()
            except Exception: # pylint: disable=broad-exception-caught # type: ignore
                pass
