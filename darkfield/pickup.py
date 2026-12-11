def select(port):
    ticket = port.read(0)
    if ticket == 0:
        return None
    number, slot = divmod(ticket, 4)
    return number, slot
