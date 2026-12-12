import numpy as np
def shade(h):
    gz, gx = np.gradient(h.astype(float)); s = np.clip(.62-(gx+gz)*.22, 0, 1); lo, hi = np.percentile(h, 1), np.percentile(h, 99); c = np.clip((h-lo)/(hi-lo+1), 0, 1); return (np.clip(np.stack([s*(.6+.5*c), s*(.95-.1*c), s*(.95-.5*c)], -1), 0, 1)*255).astype(np.uint8)
