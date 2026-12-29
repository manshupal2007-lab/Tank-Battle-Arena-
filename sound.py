"""
SOUND ENGINE - generates simple synthesized tones with numpy, so no
external audio files used. Wrapped safely so the game still runs
(silently) if audio hardware or numpy is unavailable.
"""
import pygame

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

# SOUND ENGINE 
class SoundEngine:
    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sounds = {}
        if not NUMPY_AVAILABLE:
            return
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2)
            self.enabled = True
            
            # Pre-generate synthesized sounds for better performance
            self.sounds["shoot"] = self._generate_shoot()
            self.sounds["hit"] = self._generate_hit()
            self.sounds["explosion"] = self._generate_explosion()
            self.sounds["powerup"] = self._generate_powerup()
            self.sounds["level_up"] = self._generate_levelup()
            
        except Exception:
            self.enabled = False

    def _to_stereo_sound(self, audio_array):
        # Scale to 16-bit range and create a stereo sound
        audio = (np.clip(audio_array, -1.0, 1.0) * 32767).astype(np.int16)
        stereo = np.column_stack([audio, audio]).copy()
        return pygame.sndarray.make_sound(stereo)

    def _generate_shoot(self):
        # A quick laser "pew" sound (frequency sweep down)
        duration_ms, volume = 150, 0.20
        sample_rate = 44100
        n_samples = max(1, int(sample_rate * duration_ms / 1000))
        t = np.linspace(0, duration_ms / 1000, n_samples, False)
        
        # Exponential frequency sweep from 1200Hz down to 200Hz
        freqs = np.linspace(1200, 200, n_samples)
        phase = 2 * np.pi * np.cumsum(freqs) / sample_rate
        
        wave = np.sin(phase)
        
        # Envelope: sharp attack, exponential decay
        envelope = np.exp(-15.0 * t)
        
        return self._to_stereo_sound(wave * envelope * volume)

    def _generate_hit(self):
        # A sharp "clink" or small explosion for a hit
        duration_ms, volume = 120, 0.35
        sample_rate = 44100
        n_samples = max(1, int(sample_rate * duration_ms / 1000))
        t = np.linspace(0, duration_ms / 1000, n_samples, False)
        
        # Noise mixed with a very short low tone
        noise = np.random.uniform(-1.0, 1.0, n_samples)
        tone = np.sin(2 * np.pi * 300 * t)
        
        wave = (noise * 0.7) + (tone * 0.3)
        envelope = np.exp(-25.0 * t) # Very fast decay
        
        return self._to_stereo_sound(wave * envelope * volume)

    def _generate_explosion(self):
        # A rumbly explosion (noise + low freq sweep)
        duration_ms, volume = 600, 0.45
        sample_rate = 44100
        n_samples = max(1, int(sample_rate * duration_ms / 1000))
        t = np.linspace(0, duration_ms / 1000, n_samples, False)
        
        # Low freq sweep 150 -> 40
        freqs = np.linspace(150, 40, n_samples)
        phase = 2 * np.pi * np.cumsum(freqs) / sample_rate
        tone = np.sin(phase)
        
        # White noise
        noise = np.random.uniform(-1.0, 1.0, n_samples)
        
        # Mix them
        wave = (tone * 0.6) + (noise * 0.4)
        
        # Envelope: slight attack, long decay
        attack = int(0.01 * sample_rate) # 50ms attack
        envelope = np.ones(n_samples)
        if attack > 0 and attack < n_samples:
            envelope[:attack] = np.linspace(0, 1, attack)
            envelope[attack:] = np.exp(-7.0 * (t[attack:] - t[attack]))
            
        return self._to_stereo_sound(wave * envelope * volume)

    def _generate_powerup(self):
        # A frequency sweep up (bloop!)
        duration_ms, volume = 350, 0.25
        sample_rate = 44100
        n_samples = max(1, int(sample_rate * duration_ms / 1000))
        t = np.linspace(0, duration_ms / 1000, n_samples, False)
        
        # Sweep from 300Hz to 1200Hz
        freqs = np.linspace(300, 1200, n_samples)
        phase = 2 * np.pi * np.cumsum(freqs) / sample_rate
        wave = np.sin(phase)
        
        envelope = np.exp(-4.0 * t)
        
        return self._to_stereo_sound(wave * envelope * volume)

    def _generate_levelup(self):
        # An arpeggio of notes combined into one sound
        notes = [(523, 150), (659, 150), (784, 150), (1046, 500)] # C, E, G, C longer
        sample_rate = 44100
        volume = 0.25
        
        total_ms = sum(d for f, d in notes)
        total_samples = int(sample_rate * total_ms / 1000)
        final_wave = np.zeros(total_samples)
        
        current_sample = 0
        for freq, duration_ms in notes:
            n_samples = int(sample_rate * duration_ms / 1000)
            if current_sample + n_samples > total_samples:
                n_samples = total_samples - current_sample
            
            t = np.linspace(0, duration_ms / 1000, n_samples, False)
            # Richer tone by adding a harmonic
            wave = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * (freq * 2) * t)
            wave /= 1.3
            
            # Attack and decay per note
            env = np.ones(n_samples)
            att = min(n_samples, int(0.01 * sample_rate))
            dec = min(n_samples - att, int(0.05 * sample_rate))
            if att > 0:
                env[:att] = np.linspace(0, 1, att)
            if dec > 0:
                env[-dec:] = np.linspace(1, 0, dec)
                
            final_wave[current_sample:current_sample+n_samples] = wave * env
            current_sample += n_samples
            
        return self._to_stereo_sound(final_wave * volume)

    def play(self, name):
        if not self.enabled or self.muted:
            return
        try:
            snd = self.sounds.get(name)
            if isinstance(snd, list):
                # Backwards compatibility fallback just in case
                snd[0].play()
            elif snd is not None:
                snd.play()
        except Exception:
            pass

    def play_sequence(self, name):
        """Plays a sequence. We now generate sequences as a single sound."""
        self.play(name)





