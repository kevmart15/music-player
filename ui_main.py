import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QSlider, QTableWidget, QTableWidgetItem,
    QFileDialog, QInputDialog, QMenu, QLineEdit,
    QHeaderView, QAbstractItemView, QMessageBox, QApplication,
    QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QPixmap, QFont, QAction, QKeySequence, QShortcut, QColor, QPainter, QBrush
from PyQt6.QtMultimedia import QMediaPlayer

from database import Database
from metadata import extract_metadata, is_supported, SUPPORTED_EXTENSIONS
from player import Player, PlaybackMode


def format_duration(ms):
    if ms <= 0:
        return "0:00"
    s = ms // 1000
    return f"{s // 60}:{s % 60:02d}"


class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.player = Player()
        self._current_view = "all_songs"
        self._current_playlist_id = None
        self._displayed_tracks = []
        self._sidebar_playlist_buttons = []
        self._sidebar_nav_buttons = {}
        self._seeking = False

        self.setWindowTitle("Music Player")
        self.setMinimumSize(1050, 680)
        self.resize(1280, 800)

        self._build_ui()
        self._connect_signals()
        self._setup_shortcuts()
        self._refresh_sidebar_playlists()
        self._show_all_songs()

        self._timer = QTimer()
        self._timer.setInterval(200)
        self._timer.timeout.connect(self._update_position)
        self._timer.start()

    # ══════════════════════════════════════════════════════════
    #  BUILD UI
    # ══════════════════════════════════════════════════════════

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        top.setSpacing(0)
        top.addWidget(self._build_sidebar())
        top.addWidget(self._build_content(), 1)

        top_w = QWidget()
        top_w.setLayout(top)
        root.addWidget(top_w, 1)
        root.addWidget(self._build_player_bar())

    # ── Sidebar ──────────────────────────────────────────────

    def _build_sidebar(self):
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        outer = QVBoxLayout(sidebar)
        outer.setContentsMargins(8, 8, 4, 8)
        outer.setSpacing(8)

        # ─ Top card: Navigation ─
        nav_card = QWidget()
        nav_card.setObjectName("sidebarCard")
        nav_lay = QVBoxLayout(nav_card)
        nav_lay.setContentsMargins(4, 8, 4, 8)
        nav_lay.setSpacing(0)

        # Logo
        logo = QLabel("  Musicify")
        logo.setObjectName("logoLabel")
        nav_lay.addWidget(logo)
        nav_lay.addSpacing(4)

        for key, icon, label, slot in [
            ("all_songs", "\U0001F3B5", "All Songs", self._show_all_songs),
            ("albums",    "\U0001F4BF", "Albums",    self._show_albums),
            ("artists",   "\U0001F3A4", "Artists",   self._show_artists),
        ]:
            btn = QPushButton(f"  {icon}   {label}")
            btn.setObjectName("sidebarBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(slot)
            nav_lay.addWidget(btn)
            self._sidebar_nav_buttons[key] = btn

        outer.addWidget(nav_card)

        # ─ Bottom card: Library / Playlists ─
        lib_card = QWidget()
        lib_card.setObjectName("sidebarCard")
        lib_lay = QVBoxLayout(lib_card)
        lib_lay.setContentsMargins(4, 4, 4, 8)
        lib_lay.setSpacing(0)

        # Header row
        lib_header = QHBoxLayout()
        lib_label = QLabel("YOUR LIBRARY")
        lib_label.setObjectName("sidebarSection")
        lib_header.addWidget(lib_label)
        lib_header.addStretch()
        btn_new = QPushButton("+")
        btn_new.setObjectName("newPlaylistBtn")
        btn_new.setFixedSize(28, 28)
        btn_new.setToolTip("New Playlist")
        btn_new.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_new.clicked.connect(self._create_playlist)
        btn_new.setStyleSheet("""
            QPushButton {
                background: transparent; color: #B3B3B3; border: none;
                font-size: 20px; font-weight: bold; border-radius: 14px;
                padding: 0; margin-right: 12px;
            }
            QPushButton:hover { color: #FFFFFF; background: #1A1A1A; }
        """)
        lib_header.addWidget(btn_new)
        lib_lay.addLayout(lib_header)

        self._playlist_container = QVBoxLayout()
        self._playlist_container.setContentsMargins(0, 0, 0, 0)
        self._playlist_container.setSpacing(0)
        lib_lay.addLayout(self._playlist_container)

        lib_lay.addStretch()

        # Import buttons
        import_row = QVBoxLayout()
        import_row.setSpacing(4)
        import_row.setContentsMargins(8, 8, 8, 4)
        for label, slot in [("Add Files", self._add_files), ("Add Folder", self._add_folder)]:
            btn = QPushButton(label)
            btn.setObjectName("addFilesBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(slot)
            import_row.addWidget(btn)
        lib_lay.addLayout(import_row)

        outer.addWidget(lib_card, 1)

        return sidebar

    def _update_active_nav(self, active_key):
        for key, btn in self._sidebar_nav_buttons.items():
            btn.setProperty("active", "true" if key == active_key else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    # ── Content ──────────────────────────────────────────────

    def _build_content(self):
        wrapper = QWidget()
        wrapper.setObjectName("contentArea")
        lay = QVBoxLayout(wrapper)
        lay.setContentsMargins(0, 8, 8, 0)
        lay.setSpacing(0)

        # Gradient header
        self.header_widget = QWidget()
        self.header_widget.setObjectName("contentHeader")
        header_lay = QVBoxLayout(self.header_widget)
        header_lay.setContentsMargins(32, 28, 32, 16)
        header_lay.setSpacing(4)

        # Title row
        title_row = QHBoxLayout()
        self.view_title = QLabel("All Songs")
        self.view_title.setObjectName("viewTitle")
        title_row.addWidget(self.view_title)
        title_row.addStretch()

        self.search_bar = QLineEdit()
        self.search_bar.setObjectName("searchBar")
        self.search_bar.setPlaceholderText("\U0001F50D  Search songs, artists, albums...")
        self.search_bar.setFixedWidth(300)
        self.search_bar.textChanged.connect(self._on_search)
        title_row.addWidget(self.search_bar)

        header_lay.addLayout(title_row)

        self.track_count_label = QLabel("")
        self.track_count_label.setObjectName("trackCount")
        header_lay.addWidget(self.track_count_label)

        lay.addWidget(self.header_widget)

        # Table area
        table_container = QWidget()
        table_lay = QVBoxLayout(table_container)
        table_lay.setContentsMargins(0, 0, 0, 0)
        table_lay.setSpacing(0)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["#", "TITLE", "ARTIST", "ALBUM", "GENRE", "DURATION"])
        self.table.setAlternatingRowColors(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setSortingEnabled(True)
        self.table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        h = self.table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        h.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        h.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        h.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        h.setHighlightSections(False)
        self.table.setColumnWidth(0, 50)
        self.table.verticalHeader().setDefaultSectionSize(44)

        self.table.doubleClicked.connect(self._on_track_double_click)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._on_track_context_menu)

        table_lay.addWidget(self.table, 1)

        # Empty state
        self.empty_widget = QWidget()
        self.empty_widget.setObjectName("emptyContainer")
        empty_lay = QVBoxLayout(self.empty_widget)
        empty_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_lay.setSpacing(12)

        icon = QLabel("\U0001F3B6")
        icon.setObjectName("emptyIcon")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_lay.addWidget(icon)

        title = QLabel("Your library is empty")
        title.setObjectName("emptyTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_lay.addWidget(title)

        sub = QLabel("Add some music to get the party started")
        sub.setObjectName("emptySubtitle")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_lay.addWidget(sub)

        empty_lay.addSpacing(8)

        browse_btn = QPushButton("Browse Files")
        browse_btn.setObjectName("emptyBtn")
        browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        browse_btn.setFixedWidth(180)
        browse_btn.clicked.connect(self._add_files)
        empty_lay.addWidget(browse_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.empty_widget.setVisible(False)
        table_lay.addWidget(self.empty_widget, 1)

        lay.addWidget(table_container, 1)

        return wrapper

    # ── Player bar ───────────────────────────────────────────

    def _build_player_bar(self):
        bar = QWidget()
        bar.setObjectName("playerBar")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(0)

        # Left: art + info
        left = QHBoxLayout()
        left.setSpacing(14)

        self.album_art = QLabel()
        self.album_art.setObjectName("albumArt")
        self.album_art.setFixedSize(60, 60)
        self.album_art.setScaledContents(True)
        self._set_default_art()
        left.addWidget(self.album_art)

        info = QVBoxLayout()
        info.setSpacing(2)
        self.lbl_title = QLabel("No track playing")
        self.lbl_title.setObjectName("nowPlayingTitle")
        self.lbl_title.setMaximumWidth(200)
        self.lbl_artist = QLabel("")
        self.lbl_artist.setObjectName("nowPlayingArtist")
        self.lbl_artist.setMaximumWidth(200)
        info.addStretch()
        info.addWidget(self.lbl_title)
        info.addWidget(self.lbl_artist)
        info.addStretch()
        left.addLayout(info)

        left_w = QWidget()
        left_w.setLayout(left)
        left_w.setFixedWidth(280)
        lay.addWidget(left_w)

        # Center: transport + seek
        center = QVBoxLayout()
        center.setSpacing(2)
        center.setContentsMargins(0, 10, 0, 10)

        transport = QHBoxLayout()
        transport.setAlignment(Qt.AlignmentFlag.AlignCenter)
        transport.setSpacing(8)

        self.btn_shuffle = self._make_btn("\u21C6", "toggleBtn", "Shuffle", self._toggle_shuffle)
        self.btn_prev = self._make_btn("\u23EE", "transportBtn", "Previous", self.player.previous)
        self.btn_play = self._make_btn("\u25B6", "playBtn", "Play / Pause", self.player.play_pause)
        self.btn_next = self._make_btn("\u23ED", "transportBtn", "Next", self.player.next)
        self.btn_repeat = self._make_btn("\u21BB", "toggleBtn", "Repeat", self._toggle_repeat)

        for b in [self.btn_shuffle, self.btn_prev, self.btn_play, self.btn_next, self.btn_repeat]:
            transport.addWidget(b)

        center.addLayout(transport)

        # Seek row
        seek = QHBoxLayout()
        seek.setSpacing(10)
        self.lbl_pos = QLabel("0:00")
        self.lbl_pos.setObjectName("timeLabel")
        self.lbl_pos.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.seek_slider = QSlider(Qt.Orientation.Horizontal)
        self.seek_slider.setObjectName("seekSlider")
        self.seek_slider.setRange(0, 0)
        self.seek_slider.sliderPressed.connect(lambda: setattr(self, '_seeking', True))
        self.seek_slider.sliderReleased.connect(self._on_seek_release)
        self.seek_slider.sliderMoved.connect(self._on_seek_moved)

        self.lbl_dur = QLabel("0:00")
        self.lbl_dur.setObjectName("timeLabel")

        seek.addWidget(self.lbl_pos)
        seek.addWidget(self.seek_slider, 1)
        seek.addWidget(self.lbl_dur)
        center.addLayout(seek)

        center_w = QWidget()
        center_w.setLayout(center)
        lay.addWidget(center_w, 1)

        # Right: volume
        right = QHBoxLayout()
        right.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        right.setSpacing(6)

        vol_icon = QLabel("\U0001F50A")
        vol_icon.setObjectName("volIcon")
        right.addWidget(vol_icon)

        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setObjectName("volumeSlider")
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        self.volume_slider.setFixedWidth(130)
        self.volume_slider.valueChanged.connect(self.player.set_volume)
        right.addWidget(self.volume_slider)

        right_w = QWidget()
        right_w.setLayout(right)
        right_w.setFixedWidth(190)
        lay.addWidget(right_w)

        return bar

    def _make_btn(self, text, obj_name, tooltip, slot):
        btn = QPushButton(text)
        btn.setObjectName(obj_name)
        btn.setToolTip(tooltip)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(slot)
        return btn

    # ══════════════════════════════════════════════════════════
    #  SIGNALS
    # ══════════════════════════════════════════════════════════

    def _connect_signals(self):
        self.player.durationChanged.connect(self._on_duration_changed)
        self.player.playbackStateChanged.connect(self._on_state_changed)
        self.player.track_changed.connect(self._on_track_changed)

    def _setup_shortcuts(self):
        QShortcut(QKeySequence(Qt.Key.Key_Space), self, self._space_pressed)
        QShortcut(QKeySequence("Ctrl+Right"), self, self.player.next)
        QShortcut(QKeySequence("Ctrl+Left"), self, self.player.previous)
        QShortcut(QKeySequence("Ctrl+O"), self, self._add_files)
        QShortcut(QKeySequence("Ctrl+F"), self, self.search_bar.setFocus)

    def _space_pressed(self):
        if not self.search_bar.hasFocus():
            self.player.play_pause()

    def _on_duration_changed(self, dur):
        self.seek_slider.setRange(0, dur)
        self.lbl_dur.setText(format_duration(dur))

    def _on_state_changed(self, state):
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.btn_play.setText("\u23F8")
        else:
            self.btn_play.setText("\u25B6")

    def _on_track_changed(self, track_id):
        track = self.db.get_track(track_id)
        if not track:
            return
        self.lbl_title.setText(track["title"] or "Unknown")
        self.lbl_artist.setText(track["artist"] or "")

        cover = self.db.get_track_cover(track_id)
        if cover:
            pm = QPixmap()
            pm.loadFromData(cover)
            self.album_art.setPixmap(
                pm.scaled(60, 60, Qt.AspectRatioMode.KeepAspectRatio,
                          Qt.TransformationMode.SmoothTransformation))
        else:
            self._set_default_art()

        self._highlight_playing(track_id)

    def _update_position(self):
        if self.player.is_playing and not self._seeking:
            pos = self.player.position
            self.seek_slider.blockSignals(True)
            self.seek_slider.setValue(pos)
            self.seek_slider.blockSignals(False)
            self.lbl_pos.setText(format_duration(pos))

    def _on_seek_moved(self, val):
        self.lbl_pos.setText(format_duration(val))

    def _on_seek_release(self):
        self._seeking = False
        self.player.seek(self.seek_slider.value())

    # ══════════════════════════════════════════════════════════
    #  VIEWS
    # ══════════════════════════════════════════════════════════

    def _show_all_songs(self):
        self._current_view = "all_songs"
        self._current_playlist_id = None
        self._update_active_nav("all_songs")
        self.view_title.setText("All Songs")
        self.search_bar.clear()
        tracks = self.db.get_all_tracks()
        self.track_count_label.setText(f"{len(tracks)} songs")
        self._populate_table(tracks)

    def _show_albums(self):
        self._current_view = "albums"
        self._current_playlist_id = None
        self._update_active_nav("albums")
        self.view_title.setText("Albums")
        self.search_bar.clear()
        albums = self.db.get_tracks_by_album()
        self.track_count_label.setText(f"{len(albums)} albums")
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(albums))
        self._displayed_tracks = []
        for i, row in enumerate(albums):
            num_item = QTableWidgetItem(str(i + 1))
            num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, num_item)
            self.table.setItem(i, 1, QTableWidgetItem(row["album"]))
            self.table.setItem(i, 2, QTableWidgetItem(row["artist"]))
            for c in (3, 4, 5):
                self.table.setItem(i, c, QTableWidgetItem(""))
        self.table.setSortingEnabled(True)
        self._update_empty_state()

    def _show_artists(self):
        self._current_view = "artists"
        self._current_playlist_id = None
        self._update_active_nav("artists")
        self.view_title.setText("Artists")
        self.search_bar.clear()
        artists = self.db.get_tracks_by_artist()
        self.track_count_label.setText(f"{len(artists)} artists")
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(artists))
        self._displayed_tracks = []
        for i, row in enumerate(artists):
            num_item = QTableWidgetItem(str(i + 1))
            num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, num_item)
            self.table.setItem(i, 1, QTableWidgetItem(row["artist"]))
            for c in (2, 3, 4, 5):
                self.table.setItem(i, c, QTableWidgetItem(""))
        self.table.setSortingEnabled(True)
        self._update_empty_state()

    def _show_playlist(self, playlist_id):
        self._current_view = "playlist"
        self._current_playlist_id = playlist_id
        self._update_active_nav(None)
        self.search_bar.clear()
        for p in self.db.get_all_playlists():
            if p["id"] == playlist_id:
                self.view_title.setText(p["name"])
                break
        tracks = self.db.get_playlist_tracks(playlist_id)
        self.track_count_label.setText(f"{len(tracks)} songs")
        self._populate_table(tracks)

    def _populate_table(self, tracks):
        self.table.setSortingEnabled(False)
        self._displayed_tracks = [dict(t) for t in tracks]
        self.table.setRowCount(len(self._displayed_tracks))

        playing_id = None
        ct = self.player.current_track
        if ct:
            playing_id = ct["id"]

        for i, t in enumerate(self._displayed_tracks):
            is_playing = t.get("id") == playing_id
            green = QColor("#1DB954")
            white = QColor("#FFFFFF")
            gray = QColor("#B3B3B3")

            # # column
            num_item = QTableWidgetItem(str(i + 1))
            num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if is_playing:
                num_item.setForeground(green)
                num_item.setText("\u266B")  # music note for playing track
            self.table.setItem(i, 0, num_item)

            # Title (white if playing)
            title_item = QTableWidgetItem(t.get("title") or "")
            if is_playing:
                title_item.setForeground(green)
            else:
                title_item.setForeground(white)
            self.table.setItem(i, 1, title_item)

            # Artist, Album, Genre (gray)
            for col, key in [(2, "artist"), (3, "album"), (4, "genre")]:
                item = QTableWidgetItem(t.get(key) or "")
                item.setForeground(gray)
                self.table.setItem(i, col, item)

            # Duration
            dur_item = QTableWidgetItem(format_duration(t.get("duration_ms", 0)))
            dur_item.setForeground(gray)
            dur_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 5, dur_item)

        self.table.setSortingEnabled(True)
        self._update_empty_state()

    def _highlight_playing(self, track_id):
        # Refresh the table colors to show current playing track
        if self._displayed_tracks:
            self._populate_table_colors(track_id)

    def _populate_table_colors(self, playing_id):
        """Update just the colors without resetting the table."""
        green = QColor("#1DB954")
        white = QColor("#FFFFFF")
        gray = QColor("#B3B3B3")

        for i in range(len(self._displayed_tracks)):
            t = self._displayed_tracks[i]
            is_playing = t.get("id") == playing_id

            num_item = self.table.item(i, 0)
            if num_item:
                if is_playing:
                    num_item.setForeground(green)
                    num_item.setText("\u266B")
                else:
                    num_item.setForeground(gray)
                    num_item.setText(str(i + 1))

            title_item = self.table.item(i, 1)
            if title_item:
                title_item.setForeground(green if is_playing else white)

    def _update_empty_state(self):
        empty = self.table.rowCount() == 0
        self.table.setVisible(not empty)
        self.empty_widget.setVisible(empty)

    # ══════════════════════════════════════════════════════════
    #  TRACK ACTIONS
    # ══════════════════════════════════════════════════════════

    def _on_track_double_click(self, index):
        row = index.row()

        if self._current_view == "albums":
            item = self.table.item(row, 1)
            if item and item.text():
                tracks = self.db.get_tracks_for_album(item.text())
                self.view_title.setText(item.text())
                self.track_count_label.setText(f"{len(tracks)} songs")
                self._current_view = "album_detail"
                self._populate_table(tracks)
            return

        if self._current_view == "artists":
            item = self.table.item(row, 1)
            if item and item.text():
                tracks = self.db.get_tracks_for_artist(item.text())
                self.view_title.setText(item.text())
                self.track_count_label.setText(f"{len(tracks)} songs")
                self._current_view = "artist_detail"
                self._populate_table(tracks)
            return

        if 0 <= row < len(self._displayed_tracks):
            self.player.set_queue(self._displayed_tracks, start_index=row)

    def _on_track_context_menu(self, position):
        if self._current_view in ("albums", "artists"):
            return
        rows = sorted(set(idx.row() for idx in self.table.selectedIndexes()))
        if not rows:
            return

        menu = QMenu(self)

        play_action = menu.addAction("\u25B6  Play")
        play_action.triggered.connect(lambda: self._play_row(rows[0]))
        menu.addSeparator()

        playlists = self.db.get_all_playlists()
        if playlists:
            sub = menu.addMenu("Add to Playlist")
            for pl in playlists:
                pid = pl["id"]
                sub.addAction(pl["name"], lambda checked=False, p=pid: self._add_to_playlist(p, rows))

        if self._current_view == "playlist" and self._current_playlist_id is not None:
            menu.addSeparator()
            menu.addAction("Remove from Playlist", lambda: self._remove_from_playlist(rows))

        menu.addSeparator()
        menu.addAction("Remove from Library", lambda: self._remove_from_library(rows))

        menu.exec(self.table.viewport().mapToGlobal(position))

    def _play_row(self, row):
        if 0 <= row < len(self._displayed_tracks):
            self.player.set_queue(self._displayed_tracks, start_index=row)

    def _add_to_playlist(self, playlist_id, rows):
        for r in rows:
            if 0 <= r < len(self._displayed_tracks):
                self.db.add_track_to_playlist(playlist_id, self._displayed_tracks[r]["id"])

    def _remove_from_playlist(self, rows):
        for r in reversed(rows):
            if 0 <= r < len(self._displayed_tracks):
                self.db.remove_track_from_playlist(self._current_playlist_id, self._displayed_tracks[r]["id"])
        self._show_playlist(self._current_playlist_id)

    def _remove_from_library(self, rows):
        n = len(rows)
        if QMessageBox.question(
            self, "Remove",
            f"Remove {n} track(s) from library?\n(Files stay on disk.)",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        ) == QMessageBox.StandardButton.Yes:
            for r in reversed(rows):
                if 0 <= r < len(self._displayed_tracks):
                    self.db.remove_track(self._displayed_tracks[r]["id"])
            self._refresh_view()

    # ══════════════════════════════════════════════════════════
    #  PLAYLISTS
    # ══════════════════════════════════════════════════════════

    def _create_playlist(self):
        name, ok = QInputDialog.getText(self, "New Playlist", "Name:")
        if ok and name.strip():
            self.db.create_playlist(name.strip())
            self._refresh_sidebar_playlists()

    def _refresh_sidebar_playlists(self):
        for btn in self._sidebar_playlist_buttons:
            btn.deleteLater()
        self._sidebar_playlist_buttons.clear()

        for pl in self.db.get_all_playlists():
            btn = QPushButton(f"  \U0001F3B5  {pl['name']}")
            btn.setObjectName("playlistItem")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            pid = pl["id"]
            btn.clicked.connect(lambda checked=False, p=pid: self._show_playlist(p))
            btn.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            btn.customContextMenuRequested.connect(
                lambda pos, p=pid, b=btn: self._playlist_ctx_menu(pos, p, b))
            self._playlist_container.addWidget(btn)
            self._sidebar_playlist_buttons.append(btn)

    def _playlist_ctx_menu(self, pos, playlist_id, button):
        menu = QMenu(self)
        menu.addAction("Rename", lambda: self._rename_playlist(playlist_id))
        menu.addAction("Delete", lambda: self._delete_playlist(playlist_id))
        menu.exec(button.mapToGlobal(pos))

    def _rename_playlist(self, pid):
        name, ok = QInputDialog.getText(self, "Rename Playlist", "New name:")
        if ok and name.strip():
            self.db.rename_playlist(pid, name.strip())
            self._refresh_sidebar_playlists()
            if self._current_playlist_id == pid:
                self.view_title.setText(name.strip())

    def _delete_playlist(self, pid):
        if QMessageBox.question(
            self, "Delete Playlist", "Delete this playlist?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        ) == QMessageBox.StandardButton.Yes:
            self.db.delete_playlist(pid)
            self._refresh_sidebar_playlists()
            if self._current_playlist_id == pid:
                self._show_all_songs()

    # ══════════════════════════════════════════════════════════
    #  FILE IMPORT
    # ══════════════════════════════════════════════════════════

    def _add_files(self):
        exts = " ".join(f"*{e}" for e in sorted(SUPPORTED_EXTENSIONS))
        files, _ = QFileDialog.getOpenFileNames(
            self, "Add Audio Files", "", f"Audio Files ({exts});;All Files (*)")
        if files:
            self._import_files(files)

    def _add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Add Folder")
        if folder:
            files = []
            for root, _, names in os.walk(folder):
                for fn in names:
                    path = os.path.join(root, fn)
                    if is_supported(path):
                        files.append(path)
            if files:
                self._import_files(files)

    def _import_files(self, paths):
        for fp in paths:
            m = extract_metadata(fp)
            self.db.add_track(fp, m["title"], m["artist"], m["album"],
                              m["genre"], m["duration_ms"], m["cover_art"])
        self._refresh_view()

    # ══════════════════════════════════════════════════════════
    #  DRAG & DROP
    # ══════════════════════════════════════════════════════════

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        paths = []
        for url in event.mimeData().urls():
            p = url.toLocalFile()
            if os.path.isdir(p):
                for root, _, names in os.walk(p):
                    for fn in names:
                        fp = os.path.join(root, fn)
                        if is_supported(fp):
                            paths.append(fp)
            elif is_supported(p):
                paths.append(p)
        if paths:
            self._import_files(paths)

    # ══════════════════════════════════════════════════════════
    #  SEARCH / SHUFFLE / REPEAT
    # ══════════════════════════════════════════════════════════

    def _on_search(self, text):
        text = text.strip()
        if not text:
            self._refresh_view()
            return
        self.view_title.setText(f'Search: "{text}"')
        results = self.db.search_tracks(text)
        self.track_count_label.setText(f"{len(results)} results")
        self._populate_table(results)

    def _toggle_shuffle(self):
        on = not self.player.shuffle
        self.player.set_shuffle(on)
        self.btn_shuffle.setProperty("active", "true" if on else "false")
        self.btn_shuffle.style().unpolish(self.btn_shuffle)
        self.btn_shuffle.style().polish(self.btn_shuffle)

    def _toggle_repeat(self):
        mode = self.player.playback_mode
        if mode == PlaybackMode.NORMAL:
            nxt = PlaybackMode.REPEAT_ALL
            self.btn_repeat.setText("\u21BB")
            self.btn_repeat.setToolTip("Repeat All")
            active = "true"
        elif mode == PlaybackMode.REPEAT_ALL:
            nxt = PlaybackMode.REPEAT_ONE
            self.btn_repeat.setText("1")
            self.btn_repeat.setToolTip("Repeat One")
            active = "true"
        else:
            nxt = PlaybackMode.NORMAL
            self.btn_repeat.setText("\u21BB")
            self.btn_repeat.setToolTip("Repeat Off")
            active = "false"
        self.player.set_playback_mode(nxt)
        self.btn_repeat.setProperty("active", active)
        self.btn_repeat.style().unpolish(self.btn_repeat)
        self.btn_repeat.style().polish(self.btn_repeat)

    # ── Helpers ──

    def _set_default_art(self):
        pm = QPixmap(60, 60)
        pm.fill(QColor("#282828"))
        painter = QPainter(pm)
        painter.setPen(QColor("#535353"))
        font = QFont()
        font.setPixelSize(28)
        painter.setFont(font)
        painter.drawText(pm.rect(), Qt.AlignmentFlag.AlignCenter, "\u266B")
        painter.end()
        self.album_art.setPixmap(pm)

    def _refresh_view(self):
        if self._current_view == "all_songs":
            self._show_all_songs()
        elif self._current_view == "albums":
            self._show_albums()
        elif self._current_view == "artists":
            self._show_artists()
        elif self._current_view == "playlist" and self._current_playlist_id:
            self._show_playlist(self._current_playlist_id)
