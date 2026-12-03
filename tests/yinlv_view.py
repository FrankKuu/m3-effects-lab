"""Render the rebuilt Yinlv M3 in the Lab's offscreen Qt WebGL viewer."""

from pathlib import Path

exec((Path(__file__).parent / 'ground_view.py').read_text(encoding='utf-8').split('\ntry:\n')[0])

output = Path(sys.argv[1]).resolve()
model_path = output / 'Assets/Models/gh_yinlv.m3'
camera = dict(yaw=-1.25, pitch=.58, distance=8.15, target=[0, 0, .96])
seed = 12345


def capture(sequence, time):
    command('render_preview', dict(sequence=sequence, time=time, seed=seed, camera=camera, ground=False))
    status = state()
    diagnostics = json.loads(js('JSON.stringify(window.lab.diagnostics())'))
    assert not status['missingTextures'] and not status['playbackError'], status
    assert diagnostics['webglError'] == 0, diagnostics
    image = pixels()
    left = (image.width - round(image.height * 480 / 362)) // 2
    image = image.crop((left, 0, image.width-left, image.height))
    image = image.resize((480, 362), Image.Resampling.LANCZOS)
    return image, status['liveParticles'], diagnostics


try:
    wait('!!window.lab')
    command('open_model', dict(path=str(model_path), sequence=1, time=1.0))
    startup, birth_particles, _ = capture(0, .43)
    first, n_first, _ = capture(1, 1.25)
    next_frame, n_next, later = capture(1, 1.40)
    death, n_death, _ = capture(2, .25)
    assert birth_particles > n_first > 0 and n_next > 0 and n_death == 0, (
        birth_particles, n_first, n_next, n_death
    )
    background = death.getpixel((0, 0))

    def count_emissive(image):
        return sum(max(p[i]-background[i] for i in range(3)) > 30 for p in image.get_flattened_data())

    assert count_emissive(first) > 700 and count_emissive(startup) > 700
    assert count_emissive(death) == 0 and ImageChops.difference(first, next_frame).getbbox()
    assert later['meshBatches'] == 3 and len(later['emitters']) == 5, later
    first.save(output / 'preview.png')
    frames = [capture(1, 1.3 + i*.08)[0] for i in range(50)]
    frames[0].save(output / 'preview.gif', save_all=True, append_images=frames[1:],
                   duration=80, loop=0, optimize=False)
    print(json.dumps(dict(
        birthParticles=birth_particles, standParticles=[n_first, n_next], deathParticles=n_death,
        standLitPixels=count_emissive(first), meshBatches=later['meshBatches'],
        missingTextures=0, webglError=0, previewFrames=len(frames), officialParityVerified=False,
    )))
finally:
    view.close()
    service.stop()
