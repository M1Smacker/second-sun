"""T167 pixel scores. Standalone, no pipeline imports, no labels in scorer."""
import os
for _key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS'):
    os.environ[_key] = '1'  # This process only; never machine settings.
import numpy as np

SETTINGS = dict(event_half=0.5, flank_inner=0.75, flank_outer=2.0,
                min_frames=3, min_coverage=0.7, max_gap_cadences=2.5,
                quality='zero', pixel_radius=4.0, empirical_radius=2.5,
                gaussian_sigmas=[0.8, 1.2], noise='flank adjacent MAD plus photon floor',
                grouping='exact tmag and median_image correlation > 0.999, connected components',
                folds=5, seed=3701, quantile=0.1, quantile_method='linear',
                pass_rule='score >= cut; unjudged never pass',
                selection='maximize minimum O/B cross-validated removal, then K removal, then listed order')
SETTINGS.update(dict(min_total_frames=9, min_pixels=25, background_ring_inner=3.0,
                     min_background_pixels=6, mad_scale=1.4826,
                     photon_floor='max(median_image,0)/(median frame spacing in seconds)',
                     quantization_variance_floor=(1/64)**2/12,
                     background_fit='unweighted least squares spatial plane on finite pixels r>=3',
                     empirical_shape='positive median image minus fitted plane, truncated at radius 2.5',
                     difference='event mean minus time-interpolated two flank means',
                     score='squared weighted partial correlation after constant,x,y projection',
                     template_norm_floor=1e-20, zero_energy_floor=1e-20,
                     zero_energy_relative_floor=1e-20, finite_frame_policy='all 121 flux pixels finite',
                     report_length_edges_hours=[6,12], report_spacing_minutes=[30,10,10/3],
                     saturated_magnitude=6.8, bootstrap_replicates=2000, bootstrap_seed=3703))
NAMES = ('gaussian_08', 'gaussian_12', 'empirical')

def shape_fit(difference, variance, templates, x, y):
    """Squared weighted partial correlation: fraction beyond a spatial plane."""
    w = 1 / np.sqrt(variance)
    plane = np.column_stack((np.ones(len(x)), x, y)) * w[:, None]
    q, _ = np.linalg.qr(plane, mode='reduced')
    d = difference * w
    residual = d - q @ (q.T @ d)
    energy = float(residual @ residual)
    result = []
    for template in templates:
        v = template * w
        v -= q @ (q.T @ v)
        norm = float(v @ v)
        if norm <= 1e-20:
            result.append(np.nan)
        elif energy <= max(1e-20, float(d @ d) * 1e-20):
            result.append(0.0)
        else:
            result.append(float(np.clip((v @ residual)**2 / (norm * energy), 0, 1)))
    return result

def score_item(z, selected=None):
    t = np.asarray(z['time'], float)
    f = np.asarray(z['flux'], float)
    med = np.asarray(z['median_image'], float)
    xy = np.asarray(z['xy'], float)
    length = float(z['length_d'])
    bad = [np.nan] * 3
    if (len(t) < 9 or f.shape != (len(t), 11, 11) or med.shape != (11, 11)
            or not np.all(np.isfinite(t)) or length <= 0 or np.any(np.diff(t) <= 0)):
        return bad, 'invalid_arrays'
    dt = float(np.median(np.diff(t)))
    u = (t - float(z['centre'])) / length
    good = (np.asarray(z['quality']) == 0) & np.all(np.isfinite(f), axis=(1, 2))
    bounds = [(-0.5, 0.5), (-2, -0.75), (0.75, 2)]
    regions = []
    for lo, hi in bounds:
        idx = np.flatnonzero(good & (u >= lo) & (u <= hi))
        if len(idx) < SETTINGS['min_frames']:
            return bad, 'missing_window_frames'
        expected = (hi-lo)*length/dt
        if (len(idx)/expected < SETTINGS['min_coverage']
                or np.max(np.diff(t[idx])) > SETTINGS['max_gap_cadences']*dt
                or t[idx[0]]-(float(z['centre'])+lo*length) > SETTINGS['max_gap_cadences']*dt
                or (float(z['centre'])+hi*length)-t[idx[-1]] > SETTINGS['max_gap_cadences']*dt):
            return bad, 'window_gap'
        regions.append(idx)
    event, left, right = regions
    alpha = (np.mean(t[event])-np.mean(t[left]))/(np.mean(t[right])-np.mean(t[left]))
    difference = np.mean(f[event], axis=0) - ((1-alpha)*np.mean(f[left], axis=0)+alpha*np.mean(f[right], axis=0))
    increments = np.concatenate((np.diff(f[left], axis=0), np.diff(f[right], axis=0)))
    sigma = np.median(np.abs(increments-np.median(increments, axis=0)), axis=0) * 1.4826 / np.sqrt(2)
    frame_var = np.maximum(sigma**2, np.maximum(med, 0)/(dt*86400))
    frame_var = np.maximum(frame_var, (1/64)**2/12)
    variance = frame_var*(1/len(event)+(1-alpha)**2/len(left)+alpha**2/len(right))
    yy, xx = np.indices((11, 11), dtype=float)
    x, y = xx-xy[0], yy-xy[1]
    r2 = x*x+y*y
    pixels = (r2 <= SETTINGS['pixel_radius']**2) & np.isfinite(med)
    if pixels.sum() < 25:
        return bad, 'missing_pixels'
    ring = (r2 >= 9) & np.isfinite(med)
    if ring.sum() < 6:
        return bad, 'missing_template'
    design = np.stack((np.ones_like(x), x, y), axis=-1)
    bg = design @ np.linalg.lstsq(design[ring], med[ring], rcond=None)[0]
    empirical = np.maximum(med-bg, 0)*(r2 <= SETTINGS['empirical_radius']**2)
    templates = [np.exp(-r2/(2*s*s))[pixels] for s in SETTINGS['gaussian_sigmas']]
    templates.append(empirical[pixels])
    if selected is not None:
        answer = bad.copy()
        answer[selected] = shape_fit(difference[pixels], variance[pixels], [templates[selected]], x[pixels], y[pixels])[0]
        return answer, 'ok'
    return shape_fit(difference[pixels], variance[pixels], templates, x[pixels], y[pixels]), 'ok'
