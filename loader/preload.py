"""Load SRAM using MicroPython SPI.write, SPI.read and Pin.value.
Hold the ASIC in reset to release the bus. Start with the SRAM in SPI mode after power-up.
"""
def preload(spi,cs,stream,release):
    """Read a 128 KiB binary stream and call release() to free all SRAM pins."""
    def send(data,n=0):
        cs.value(0)
        try:
            spi.write(data)
            if n:
                return spi.read(n,0)
        finally:
            cs.value(1)
    cs.value(1)
    send(b'\x01\x40')
    if send(b'\x05',1)!=b'\x40':
        raise ValueError('Could not enable sequential mode. Check SRAM power and SPI mode.')
    for addr in range(0,131072,256):
        data=stream.read(256)
        if len(data)!=256:
            raise ValueError('Image is shorter than 128 KiB')
        header=bytes([addr>>16,(addr>>8)&255,addr&255])
        send(b'\x02'+header+data)
        if send(b'\x03'+header,256)!=data:
            raise ValueError('SRAM readback failed at address 0x%05x'%addr)
    if stream.read(1):
        raise ValueError('Image exceeds 128 KiB')
    send(b'\x38')
    release()
