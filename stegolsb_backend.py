#!/usr/bin/python3
# -*- coding: UTF-8 -*-
from PIL import Image
# We remove star import to avoid namespace pollution and controls what we use
# But original script used specific tinyscript functions.
# To minimize changes and dependency issues, we try to keep it compatible.
try:
    from tinyscript import *
except ImportError:
    # Fallback if tinyscript is not installed, though user said "don't modify script" implies environment fits.
    # But for safety in a GUI env we might want to mock bits if needed.
    # Assuming tinyscript IS available as per user context.
    import sys
    sys.stderr.write("Error: tinyscript module not found. Please install it with 'pip install tinyscript'.\n")
    raise

# Mock logger if tinyscript doesn't provide a clean way to intercept
import logging
# We will use a standard python logger that the GUI can attach a handler to
backend_logger = logging.getLogger("stegolsb_backend")
backend_logger.setLevel(logging.INFO)

__author__    = "Alexandre D'Hondt"
__version__   = "1.2"
__copyright__ = ("A. D'Hondt", 2020)
__license__   = "gpl-3.0"

__license__   = "gpl-3.0"


def get_strings(data, min_len=4):
    import string
    result = ""
    for c in data:
        if c in string.printable:
            result += c
        else:
            if len(result) >= min_len:
                yield result
            result = ""
    if len(result) >= min_len:
        yield result


class LSB(object):
    def __init__(self, image, secret=None):
        self.__image = image
        self.__secret = secret
        self.__write = True
        self.__first_write = True
        self.__obj = Image.open(image)
        # Replacing tinyscript logger with our backend_logger or just print for now if we want to capture stdout
        # But better to use the logger.
        backend_logger.debug("Image size: {}x{}".format(*self.__obj.size))
    
    def bruteforce(self, bits=False, channels=False, nchars=16, maxstep=10, calibration_callback=None, stop_event=None, cols=None, rows=None, progress_callback=None):
        """
        Modified bruteforce to yield results or call a callback.
        calibration_callback: function that accepts a string (found secret)
        stop_event: threading.Event to control cancellation
        cols, rows: integer limits for scanning
        progress_callback: function(current, total)
        """
        self.__write = False
        findings = []
        
        # We need to replicate what ts.bruteforce does if we want to avoid using 'ts' CLI features that might hang?
        # Assuming ts.bruteforce just returns a list/generator.
        
        target_channels = (ts.bruteforce(3, "RGB", repeat=False) if channels else ["RGB"])
        target_bits = (ts.bruteforce(8, range(8), repeat=False) if bits else [(0, )])
        
        # Calculate total combinations roughly
        # generators are consumed so we must be careful or list them
        l_channels = list(target_channels)
        l_bits = list(target_bits)
        total_ops = len(l_channels) * len(l_bits) * maxstep * maxstep
        
        count = 0
        for ch in l_channels:
            if stop_event and stop_event.is_set(): break
            for bi in l_bits:
                if stop_event and stop_event.is_set(): break
                for y_s in range(1, maxstep + 1):
                    if stop_event and stop_event.is_set(): break
                    for x_s in range(1, maxstep + 1):
                        count += 1
                        count += 1
                        if progress_callback:
                            # Throttle updates: every 100 or 1% if total is huge
                            if total_ops < 1000 or count % 100 == 0 or count == total_ops:
                                progress_callback(count, total_ops)
                        elif count % 500 == 0:
                             backend_logger.info(f"Progress: {count}/{total_ops}")

                        if stop_event and stop_event.is_set(): break
                        
                        self.extract(bi, ch, colstep=x_s, rowstep=y_s, cols=cols, rows=rows)
                        # Check for printable strings
                        for s in get_strings(self.data, nchars):
                            msg = f"[Found] Bits:{bi} Ch:{ch} Step:{x_s},{y_s} :: {s}"
                            backend_logger.info(msg)
                            findings.append(msg)
                            if calibration_callback:
                                calibration_callback(msg)
                            
                            if self.__secret:
                                self.write(s)
        if stop_event and stop_event.is_set():
             backend_logger.info("Bruteforce process stopped by user.")
        return findings
    
    def extract(self, bits=(0, ), channels="RGB", cols=None, rows=None, coloffset=0, rowoffset=0, colstep=1, rowstep=1):
        backend_logger.debug("Bits {}, channels {}, column step {}, row step {}".format(list(bits), channels, colstep, rowstep))
        i = self.__obj
        cols = cols or i.size[0]
        rows = rows or i.size[1]
        self.data = ""
        
        # Optimization: Access pixel data directly if possible for speed, but staying true to original logic
        # getpixel is slow.
        try:
            pixels = i.load()
            using_load = True
        except:
            using_load = False

        for y in range(rowoffset, rows, max(1, rowstep)):
            data = ""
            for x in range(coloffset, cols, max(1, colstep)):
                if using_load:
                    p_tuple = pixels[x, y]
                else:
                    p_tuple = i.getpixel((x, y))
                
                # Handling different image modes (RGB vs RGBA vs others)
                pixel = {k: v for k, v in zip("RGB", p_tuple)}
                
                for c in channels.upper():
                    # We need to handle if channel is not in pixel (e.g. grayscale)
                    if c in pixel:
                        # ts.int2bin returns 8 bit binary string?
                        B = ts.int2bin(pixel[c])[::-1]
                        for b in bits:
                            if b < len(B):
                                data += B[b]
            
            d = ts.bin2str(data)
            self.data += d
            if self.__write:
                self.write(d)
        return self
    
    def hide(self, data):
        # Not implemented in original fully either
        bin_data = ts.str2bin(data)
        #TODO: implement hiding data
        bin_len = ts.int2bin(len(bin_data))
        return self
    
    def write(self, content):
        fn = self.__secret
        if fn is None:
            fn = os.path.basename(self.__image)
            fn, _ = os.path.splitext(fn)
            fn = "{}-secret.txt".format(fn)
        # Ensure we don't open a file dialog here, just write
        try:
            mode = 'wb' if self.__first_write else 'ab'
            with open(fn, mode) as f:
                f.write(content.encode('utf-8') if isinstance(content, str) else content)
                f.write(b'\n') # Add newline to separate findings
            self.__first_write = False
        except Exception as e:
            backend_logger.error(f"Failed to write to file: {e}")
        return self

