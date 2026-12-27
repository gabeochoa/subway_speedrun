def hear():
    r = np.random.default_rng(1904)
    n = 48000 * 6
    t = np.arange(n) / 48000
    # Rolling thunder: low noise that swells, cracks once, and takes its time leaving.
    noise = r.standard_normal(n)
    low = np.convolve(noise, np.exp(-np.arange(2400) / 500), 'same') / 18
    rumble = np.convolve(r.standard_normal(n), np.exp(-np.arange(12000) / 3000), 'same') / 55
    swell = (1 - np.exp(-t * 2.2)) * np.exp(-t * .55) * (1 + .45 * np.sin(t * 3.1 + 2 * np.sin(t * 1.3)))
    crack = noise * np.exp(-t * 22) * .55 + low * np.exp(-t * 7) * .8
    rain = np.convolve(r.standard_normal(48000 * 4), np.ones(24) / 24, 'same')
    rain = (rain - np.convolve(rain, np.ones(900) / 900, 'same')) * .55
    rain = np.stack([rain, np.roll(rain, 31337)], 1)
    fade = np.minimum(1, np.minimum(np.arange(len(rain)), len(rain) - np.arange(len(rain))) / 6000)
    return {'thunder_clap.wav': np.stack([(crack + (low + rumble) * swell), np.roll(crack + (low + rumble) * swell, 900)], 1) * .45,
            'storm_rain.ogg': rain * fade[:, None] + np.roll(rain, len(rain)//2, 0) * (1-fade[:, None])}
