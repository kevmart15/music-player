import random
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtCore import QUrl, QObject, pyqtSignal


class PlaybackMode:
    NORMAL = 0
    REPEAT_ALL = 1
    REPEAT_ONE = 2


class Player(QObject):
    track_changed = pyqtSignal(int)  # emits track_id

    def __init__(self):
        super().__init__()
        self._player = QMediaPlayer()
        self._audio_output = QAudioOutput()
        self._player.setAudioOutput(self._audio_output)

        self._queue = []        # list of track dicts (id, filepath, ...)
        self._index = -1
        self._shuffle = False
        self._shuffle_order = []
        self._playback_mode = PlaybackMode.NORMAL

        self._audio_output.setVolume(0.7)
        self._player.mediaStatusChanged.connect(self._on_media_status)

    # --- Properties ---

    @property
    def is_playing(self):
        return self._player.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    @property
    def position(self):
        return self._player.position()

    @property
    def duration(self):
        return self._player.duration()

    @property
    def volume(self):
        return int(self._audio_output.volume() * 100)

    @property
    def current_track(self):
        if not self._queue:
            return None
        real_idx = self._get_real_index()
        if 0 <= real_idx < len(self._queue):
            return self._queue[real_idx]
        return None

    @property
    def shuffle(self):
        return self._shuffle

    @property
    def playback_mode(self):
        return self._playback_mode

    # --- Qt signal proxies ---

    @property
    def positionChanged(self):
        return self._player.positionChanged

    @property
    def durationChanged(self):
        return self._player.durationChanged

    @property
    def playbackStateChanged(self):
        return self._player.playbackStateChanged

    # --- Queue management ---

    def _get_real_index(self):
        if self._shuffle and 0 <= self._index < len(self._shuffle_order):
            return self._shuffle_order[self._index]
        return self._index

    def set_queue(self, tracks, start_index=0):
        self._queue = list(tracks)
        self._rebuild_shuffle_order()
        if self._shuffle and self._queue:
            if start_index in self._shuffle_order:
                self._shuffle_order.remove(start_index)
                self._shuffle_order.insert(0, start_index)
            self._index = 0
        else:
            self._index = start_index
        self._play_current()

    def _rebuild_shuffle_order(self):
        self._shuffle_order = list(range(len(self._queue)))
        random.shuffle(self._shuffle_order)

    def _play_current(self):
        track = self.current_track
        if track is None:
            return
        url = QUrl.fromLocalFile(track["filepath"])
        self._player.setSource(url)
        self._player.play()
        self.track_changed.emit(track["id"])

    # --- Playback controls ---

    def play(self):
        if self._player.source().isEmpty() and self._queue:
            self._index = 0
            self._play_current()
        else:
            self._player.play()

    def pause(self):
        self._player.pause()

    def play_pause(self):
        if self.is_playing:
            self.pause()
        else:
            self.play()

    def stop(self):
        self._player.stop()

    def next(self):
        if not self._queue:
            return
        self._index += 1
        if self._index >= len(self._queue):
            if self._playback_mode == PlaybackMode.REPEAT_ALL:
                self._index = 0
                if self._shuffle:
                    self._rebuild_shuffle_order()
            else:
                self._index = len(self._queue) - 1
                self.stop()
                return
        self._play_current()

    def previous(self):
        if not self._queue:
            return
        if self._player.position() > 3000:
            self._player.setPosition(0)
            return
        self._index -= 1
        if self._index < 0:
            self._index = 0
        self._play_current()

    def seek(self, position_ms):
        self._player.setPosition(position_ms)

    def set_volume(self, percent):
        self._audio_output.setVolume(max(0.0, min(1.0, percent / 100.0)))

    def set_shuffle(self, enabled):
        self._shuffle = enabled
        if enabled:
            current_real = self._get_real_index()
            self._rebuild_shuffle_order()
            if current_real in self._shuffle_order:
                self._shuffle_order.remove(current_real)
                self._shuffle_order.insert(0, current_real)
            self._index = 0

    def set_playback_mode(self, mode):
        self._playback_mode = mode

    # --- Internal ---

    def _on_media_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            if self._playback_mode == PlaybackMode.REPEAT_ONE:
                self._player.setPosition(0)
                self._player.play()
            else:
                self.next()
