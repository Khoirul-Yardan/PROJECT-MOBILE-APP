"""Create paired B0/N15/N10 WAVs with measured added-noise SNR; offline.
Requires ffmpeg on PATH. Inputs and outputs must be simulated/private research audio.
"""
import argparse
from array import array
import hashlib
import json
import math
from pathlib import Path
import random
import shutil
import subprocess
import sys
import wave


def read_pcm(path):
    with wave.open(str(path), 'rb') as stream:
        if (stream.getnchannels(), stream.getsampwidth(), stream.getframerate()) != (1, 2, 16000):
            raise ValueError('Diperlukan WAV PCM16 mono 16000 Hz.')
        samples = array('h', stream.readframes(stream.getnframes()))
    if sys.byteorder != 'little':
        samples.byteswap()
    return samples


def write_pcm(path, samples):
    data = array('h', samples)
    if sys.byteorder != 'little':
        data.byteswap()
    with wave.open(str(path), 'wb') as stream:
        stream.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
        stream.writeframes(data.tobytes())


def paired_noise(clean, noise, output, speech_start, speech_end, seed=20261022):
    if output.exists():
        raise ValueError('Gunakan folder keluaran baru; jangan menimpa audio penelitian.')
    if not clean or not noise:
        raise ValueError('Audio kosong.')
    start, end = round(speech_start*16000), round(speech_end*16000)
    if not 0 <= start < end <= len(clean):
        raise ValueError('Mask awal/akhir ujaran harus berada di dalam audio.')
    offset = random.Random(seed).randrange(len(noise))
    mean_x = sum(clean)/len(clean)
    mean_n = sum(noise)/len(noise)
    x = array('d', (v-mean_x for v in clean))
    n = array('d', (noise[(i+offset)%len(noise)]-mean_n for i in range(len(clean))))
    power_x = sum(v*v for v in x[start:end])/(end-start)
    power_n = sum(v*v for v in n[start:end])/(end-start)
    if power_x <= 0 or power_n <= 0:
        raise ValueError('Ujaran/noise memiliki daya nol pada mask.')
    gains = {snr:math.sqrt(power_x/(power_n*10**(snr/10))) for snr in (15,10)}
    peak = max(max(abs(v) for v in x), *(max(abs(a+g*b) for a,b in zip(x,n)) for g in gains.values()))
    common_gain = min(1.0, 32000/peak)
    output.mkdir(parents=True)
    # Common gain on B0 and every variant prevents amplitude/clipping confounds.
    write_pcm(output/'B0.wav', (round(common_gain*v) for v in x))
    for snr, gain in gains.items():
        write_pcm(output/f'N{snr}.wav', (round(common_gain*(a+gain*b)) for a,b in zip(x,n)))
    metadata = {'sample_rate':16000,'channels':1,'sample_width':2,
                'speech_mask_seconds':[speech_start,speech_end], 'seed':seed,
                'noise_offset_samples':offset,'common_gain':common_gain,
                'definition':'SNR komponen ujaran terhadap noise tambahan pada mask; bukan SNR total ruangan',
                'variants':{}}
    baseline = read_pcm(output/'B0.wav')
    for snr in gains:
        mixed = read_pcm(output/f'N{snr}.wav')
        p_signal = sum(v*v for v in baseline[start:end])/(end-start)
        p_noise = sum((mixed[i]-baseline[i])**2 for i in range(start,end))/(end-start)
        metadata['variants'][f'N{snr}'] = {'target_db':snr,
            'measured_added_noise_snr_db':10*math.log10(p_signal/p_noise)}
    metadata['sha256'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in output.glob('*.wav')}
    return metadata


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('clean', type=Path)
    parser.add_argument('noise', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--speech-start', required=True, type=float)
    parser.add_argument('--speech-end', required=True, type=float)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Folder output harus belum ada.')
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        parser.error('ffmpeg belum tersedia di PATH.')
    import tempfile
    with tempfile.TemporaryDirectory(prefix='pa_audio_') as tmp:
        decoded = []
        for name, source in [('clean',args.clean),('noise',args.noise)]:
            target = Path(tmp)/f'{name}.wav'
            subprocess.run([ffmpeg,'-nostdin','-v','error','-i',str(source),'-vn','-ac','1','-ar','16000','-c:a','pcm_s16le',str(target)],check=True)
            decoded.append(read_pcm(target))
        meta = paired_noise(*decoded,args.output,args.speech_start,args.speech_end)
    meta['sources'] = {label:{'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
                       for label,p in [('clean',args.clean),('noise',args.noise)]}
    (args.output/'noise-manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print('B0.wav, N15.wav, N10.wav dan noise-manifest.json dibuat. Impor ketiganya dengan konfigurasi STT yang sama.')
