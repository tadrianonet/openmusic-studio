import hashlib
import shutil
import struct
import tempfile
import unittest
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from openmusic.audio import export, probe
from openmusic.storage import Queue


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'queue.db'
        self.queue = Queue(self.path)

    def tearDown(self):
        self.queue.close()
        self.temp.cleanup()

    def test_persistence_and_recovery(self):
        job_id = self.queue.enqueue('music', {'duration': 30})
        self.assertEqual(self.queue.claim()['id'], job_id)
        self.queue.close()
        self.queue = Queue(self.path)
        self.assertEqual(self.queue.recover(), 1)
        self.assertEqual(self.queue.get(job_id)['state'], 'FAILED')
        self.assertEqual(self.queue.recover(), 0)
        self.assertEqual(self.queue.db.execute('SELECT count(*) FROM job_events').fetchone()[0], 3)

    def test_only_one_running_job_across_connections(self):
        self.queue.enqueue('music', {})
        self.queue.enqueue('music', {})
        def claim():
            queue = Queue(self.path)
            try:
                return queue.claim()
            finally:
                queue.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: claim(), range(2)))
        self.assertEqual(sum(result is not None for result in results), 1)
        running = next(result for result in results if result is not None)
        self.queue.finish(running['id'], {'asset': 'song.wav'})
        self.assertIsNotNone(self.queue.claim())

    def test_invalid_transition_preserves_events(self):
        job_id = self.queue.enqueue('music', {})
        with self.assertRaises(ValueError):
            self.queue.finish(job_id)
        self.assertEqual(self.queue.get(job_id)['state'], 'PENDING')
        self.assertEqual(self.queue.db.execute('SELECT count(*) FROM job_events').fetchone()[0], 1)

    def test_failed_generation_records_error(self):
        job_id = self.queue.enqueue('music', {})
        self.queue.claim()
        self.queue.finish(job_id, error='Model not installed')
        self.assertEqual(self.queue.get(job_id)['state'], 'FAILED')
        self.assertEqual(self.queue.get(job_id)['error'], 'Model not installed')


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'FFmpeg required')
class AudioTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.source = Path(self.temp.name) / 'source.wav'
        # Test fixture only: nonzero PCM is never presented as generated music.
        with wave.open(str(self.source), 'wb') as audio:
            audio.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
            audio.writeframes(b''.join(struct.pack('<h', 1000 if i % 32 < 16 else -1000)
                                       for i in range(16000)))
        self.original_hash = hashlib.sha256(self.source.read_bytes()).hexdigest()

    def tearDown(self):
        self.temp.cleanup()

    def test_real_mp3_wav_export_preserves_original(self):
        for extension, codec in (('mp3', 'mp3'), ('wav', 'pcm_s16le')):
            destination = self.source.parent / ('export.' + extension)
            data = export(self.source, destination)
            self.assertEqual(data['streams'][0]['codec_name'], codec)
            self.assertAlmostEqual(float(data['format']['duration']), 1, delta=0.2)
            self.assertGreater(destination.stat().st_size, 100)
        self.assertEqual(hashlib.sha256(self.source.read_bytes()).hexdigest(), self.original_hash)

    def test_reject_overwrite_and_unsupported_format(self):
        with self.assertRaises(ValueError):
            export(self.source, self.source)
        with self.assertRaises(ValueError):
            export(self.source, self.source.with_suffix('.sh'))

    def test_reject_corrupted_input(self):
        broken = self.source.parent / 'broken.mp3'
        broken.write_text('not audio')
        with self.assertRaises(Exception):
            probe(broken)
