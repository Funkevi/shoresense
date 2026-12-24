"""Audit reflectance scale and offset against catalog metadata and water brightness, then recompute the saved index."""
import json, sys
import numpy as np, rasterio
from coast import safe, digest
from series import dates, read
run = sys.argv[1] if len(sys.argv) > 1 else '4743822030c3'
for day in dates:
    earth = read(day, 'earth.json')['features'][0]
    scene = read(day, 'scene.json')
    scene = scene['features'][0] if 'features' in scene else scene
    assert scene['properties']['s2:product_uri'].split('_')[2] == earth['properties']['s2:product_uri'].split('_')[2]
    baseline = earth['properties']['s2:processing_baseline']
    assert baseline >= '04.00', 'older products carry no offset'
    for band in ('green', 'nir', 'red'):
        info = earth['assets'][band]['raster:bands'][0]
        assert (info['scale'], info['offset']) == (.0001, -.1), (day, band, info)
    with rasterio.open(read(day, 'crop.tif')) as r:
        assert set(r.scales) == {1.0} and set(r.offsets) == {0.0}, 'file must hold raw numbers'
        green, nir, scl, red, blue, alpha = r.read().astype(float)
    water = (scl == 6) & (alpha > 0)
    raw = np.percentile(nir[water], 1) * .0001
    corrected, middle = raw - .1, np.median(nir[water]) * .0001 - .1
    # The check is the catalog scale and offset. Water brightness is printed as context only,
    # because glint and foam brighten water and dark water can come out slightly below zero.
    assert water.sum() > 1000, day
    print('PASS', day, 'baseline', baseline, 'darkest 1%% of water NIR %.3f, uncorrected %.3f, median %.3f' % (corrected, raw, middle))
    if day == '20240723':
        a, b = green * .0001 - .1, nir * .0001 - .1
        path = safe('runs/' + run + '/index.tif')
        assert digest(path) == json.loads(safe('runs/' + run + '/manifest.json').read_text())['outputs']['index.tif']
        with rasterio.open(path) as r:
            saved = r.read(1, masked=True)
        use = ~saved.mask
        gap = np.abs((a - b)[use] / (a + b)[use] - saved.data[use]).max()
        assert gap < 1e-5, gap
        print('PASS saved index matches catalog scale and offset, largest difference %.1e over %d pixels' % (gap, use.sum()))
