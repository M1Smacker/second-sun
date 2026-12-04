"""Short bank on path-adapted frozen modules, leaving stock source untouched.

Install only after input and adapter seals. The original do_group3, C8, SAP,
enrichment and report functions remain the consumers of every added event.
This module does not open any files or import pipeline modules at import time.
"""
import math

SHORT_H = (0.75, 1., 1.5, 2., 2.5)


def install(S2, *, enabled, width_log=None):
    import numpy as np
    stock_class = S2.Prod

    class LaneProd(stock_class):
        def events(self, thr=7.):
            stock = super().events(thr)
            if not enabled:
                return stock
            if thr != 7.:
                raise ValueError('Short lane threshold is sealed at 7')
            widths = {}
            bin_minutes = 10 if self.bd == 10/1440 else self.bd*1440
            for requested in SHORT_H:
                n = max(int(round(requested*60/bin_minutes)), 1)
                effective = n*self.bd*24
                widths.setdefault(n, effective)
                if width_log is not None:
                    width_log.append(dict(requested_h=requested, effective_h=effective,
                                          bins=n, bin_d=self.bd))
            candidates = []
            for effective in widths.values():
                c, snr, mean = self.scores(effective)
                for i in np.where(np.nan_to_num(snr) >= 7)[0]:
                    candidates.append((snr[i], c[i], effective,
                                       (self.meds.get(effective, self.med)-mean[i])*1e6))
            added = []
            for snr, c, d, depth in sorted(candidates, reverse=True):
                if not all(math.isfinite(v) for v in (snr, c, d, depth)):
                    raise RuntimeError('Nonfinite short candidate')
                if all(abs(c-e['center']) > .1+max(d,e['dur_h'])/48
                       for e in stock+added):
                    added.append(dict(center=float(c), dur_h=d, snr=float(snr),
                                      depth_ppm=float(depth)))
            return stock+added

    S2.Prod = LaneProd
    return stock_class


def exposure_pulse(times, center, width_h, depth_ppm, exposure_d):
    """21-point integrated multiplicative trapezoid, before preparation."""
    import numpy as np
    offsets = np.linspace(-.5, .5, 21)*exposure_d
    distance = np.abs(np.asarray(times)[:, None]+offsets-center)/(width_h/24)
    profile = np.clip((.5-distance)/.1, 0, 1)
    return depth_ppm*1e-6*np.mean(profile, axis=1)
