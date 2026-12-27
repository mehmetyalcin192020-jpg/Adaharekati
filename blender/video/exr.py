import os; os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import numpy as np
def oku(p):
    """çok katmanlı EXR -> (HxWx4 doğrusal renk, HxW derinlik)"""
    import OpenEXR
    with OpenEXR.File(p, separate_channels=True) as f:
        C = [c for q in f.parts for c in q.channels.items()]; g = lambda *S: next((c.pixels for n, c in C if any(n.endswith(s) for s in S)), None)
        R, G, B, A = (g(f'Combined.{k}') for k in 'RGBA'); z = g('Depth.Z', 'Depth.V', 'Z.Z')
        return np.stack([R, G, B, A], -1).astype('f4'), None if z is None else z.astype('f4')
