import bpy,numpy as np
def exr(f):
    i=bpy.data.images.load(f);w,h=i.size;a=np.empty(w*h*4,'f4');i.pixels.foreach_get(a);return a.reshape(h,w,4)[::-1]
