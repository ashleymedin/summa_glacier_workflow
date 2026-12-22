"""NCAR's ERA5 files on AWS (nsf-ncar-era5): chunk layout and the cost of finding Salcha's chunks."""
import time, h5py, fsspec
B = "https://nsf-ncar-era5.s3.amazonaws.com/"
for u, n in (("e5.oper.an.sfc/200612/e5.oper.an.sfc.128_134_sp.ll025sc.2006120100_2006123123.nc", "SP"),
             ("e5.oper.fc.sfc.meanflux/200612/e5.oper.fc.sfc.meanflux.235_055_mtpr.ll025sc.2006120106_2006121606.nc", "MTPR"),
             ("e5.oper.an.pl/200612/e5.oper.an.pl.128_130_t.ll025sc.2006120100_2006120123.nc", "T")):
    t = time.time()
    f = fsspec.filesystem("http").open(B + u, block_size=2**18, cache_type="blockcache")
    h = h5py.File(f); v = h[n]
    print(n, v.shape, v.dtype, "chunks", v.chunks, v.compression, v.shuffle, f"open {time.time()-t:.1f} s", flush=True)
    t = time.time()
    for off in (0, v.chunks[0]):
        i = v.id.get_chunk_info_by_coord(tuple([min(off, v.shape[0]-1)//v.chunks[0]*v.chunks[0]] + [0]*(v.ndim-3) + [100//v.chunks[-2]*v.chunks[-2], 850//v.chunks[-1]*v.chunks[-1]]))
        print("  chunk", i.byte_offset, i.size, f"{time.time()-t:.1f} s", flush=True)
