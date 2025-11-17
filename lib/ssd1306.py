import framebuf

class SSD1306:
    def __init__(self, width, height, external_vcc, col_offset=0):
        self.width = width
        self.height = height
        self.external_vcc = external_vcc
        self.col_offset = col_offset
        self.pages = self.height // 8
        self.buffer = bytearray(self.pages * self.width)
        self.framebuf = framebuf.FrameBuffer(self.buffer, self.width, self.height, framebuf.MONO_VLSB)
        self.init_display()

    # Métodos del framebuffer que usa tu juego
    def fill(self, c):
        self.framebuf.fill(c)

    def pixel(self, x, y, c):
        self.framebuf.pixel(x, y, c)

    def text(self, s, x, y):
        self.framebuf.text(s, x, y)

    def line(self, x1, y1, x2, y2, c):
        self.framebuf.line(x1, y1, x2, y2, c)

    def fill_rect(self, x, y, w, h, c):
        self.framebuf.fill_rect(x, y, w, h, c)

    def rect(self, x, y, w, h, c):
        self.framebuf.rect(x, y, w, h, c)

    def scroll(self, x, y):
        self.framebuf.scroll(x, y)

    def init_display(self):
        for cmd in (
            0xAE,
            0xD5, 0x80,
            0xA8, self.height - 1,
            0xD3, 0x00,
            0x40 | 0x00,
            0x8D, 0x14,
            0x20, 0x00,
            0xA1,
            0xC8,
            0xDA, 0x12,
            0x81, 0xCF,
            0xD9, 0xF1,
            0xDB, 0x40,
            0xA4,
            0xA6,
            0xAF):
            self.write_cmd(cmd)

    def invert(self, inv):
        self.write_cmd(0xA6 | (inv & 1))

    def show(self):
        for page in range(self.pages):
            self.write_cmd(0xB0 + page)
            self.write_cmd(self.col_offset & 0x0F)
            self.write_cmd(0x10 | (self.col_offset >> 4))
            start = page * self.width
            end = start + self.width
            self.write_data(self.buffer[start:end])


from machine import I2C

class SSD1306_I2C(SSD1306):
    def __init__(self, width, height, i2c, addr=0x3C, col_offset=0):
        self.i2c = i2c
        self.addr = addr
        super().__init__(width, height, False, col_offset)

    def write_cmd(self, cmd):
        self.i2c.writeto(self.addr, b"\x00" + bytes([cmd]))

    def write_data(self, buf):
        self.i2c.writeto(self.addr, b"\x40" + buf)

