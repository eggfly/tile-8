"""SPI 初始化器，兼容 MicroPython 的 SPI.write/read 和 Pin.value。
硬件须先用复位使 ASIC 的双向口进入高阻，首次按 SRAM 冷启动 SPI 模式处理。
"""
def preload(spi,cs,stream,release):
    """stream 是打开的 128 KiB 二进制文件。release() 释放全部 SRAM 接口。"""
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
        raise ValueError('未进入顺序访问模式，请检查 SRAM 供电和 SPI 模式')
    for addr in range(0,131072,256):
        data=stream.read(256)
        if len(data)!=256:
            raise ValueError('镜像长度不足')
        header=bytes([addr>>16,(addr>>8)&255,addr&255])
        send(b'\x02'+header+data)
        if send(b'\x03'+header,256)!=data:
            raise ValueError('SRAM 回读失败，地址 %05x'%addr)
    if stream.read(1):
        raise ValueError('镜像超过 128 KiB')
    send(b'\x38')
    release()
