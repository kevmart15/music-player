DARK_THEME = """

/* ── Global ── */
QMainWindow, QWidget {
    background-color: #000000;
    color: #FFFFFF;
    font-size: 13px;
}

/* ══════════════════════════════════════════
   SIDEBAR
   ══════════════════════════════════════════ */
#sidebar {
    background-color: #000000;
    min-width: 245px;
    max-width: 245px;
    padding: 8px;
}

/* Rounded card panels inside sidebar */
#sidebarCard {
    background-color: #121212;
    border-radius: 8px;
    padding: 0px;
}

#logoLabel {
    color: #FFFFFF;
    font-size: 20px;
    font-weight: bold;
    padding: 16px 16px 8px 16px;
    background: transparent;
}

#sidebarSection {
    color: #B3B3B3;
    font-size: 11px;
    font-weight: bold;
    padding: 14px 16px 6px 20px;
    letter-spacing: 1px;
    background: transparent;
}

#sidebarBtn {
    background: transparent;
    color: #B3B3B3;
    border: none;
    text-align: left;
    padding: 10px 16px;
    font-size: 14px;
    font-weight: bold;
    border-radius: 6px;
    margin: 1px 8px;
}
#sidebarBtn:hover {
    color: #FFFFFF;
    background-color: #1A1A1A;
}
#sidebarBtn[active="true"] {
    color: #FFFFFF;
    background-color: #282828;
}

#playlistItem {
    background: transparent;
    color: #A0A0A0;
    border: none;
    text-align: left;
    padding: 8px 20px;
    font-size: 13px;
    border-radius: 6px;
    margin: 0px 4px;
}
#playlistItem:hover {
    color: #FFFFFF;
    background-color: #1A1A1A;
}

#newPlaylistBtn {
    background: transparent;
    color: #A0A0A0;
    border: none;
    text-align: left;
    padding: 8px 20px;
    font-size: 13px;
    border-radius: 6px;
    margin: 0px 4px;
}
#newPlaylistBtn:hover {
    color: #FFFFFF;
    background-color: #1A1A1A;
}

#addFilesBtn {
    background-color: #282828;
    color: #FFFFFF;
    border: none;
    border-radius: 20px;
    padding: 10px 0px;
    font-size: 13px;
    font-weight: bold;
    margin: 3px 16px;
}
#addFilesBtn:hover {
    background-color: #3E3E3E;
}

/* ══════════════════════════════════════════
   CONTENT AREA
   ══════════════════════════════════════════ */
#contentArea {
    background-color: #121212;
    border-radius: 8px;
}

/* Gradient header behind title */
#contentHeader {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #1a3a2a, stop:0.5 #162b20, stop:1 #121212);
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 32px 32px 20px 32px;
}

#viewTitle {
    color: #FFFFFF;
    font-size: 32px;
    font-weight: bold;
    background: transparent;
}

#trackCount {
    color: #B3B3B3;
    font-size: 13px;
    background: transparent;
    padding-top: 4px;
}

#searchBar {
    background-color: rgba(255, 255, 255, 0.1);
    color: #FFFFFF;
    border: 2px solid transparent;
    border-radius: 22px;
    padding: 10px 18px 10px 18px;
    font-size: 13px;
}
#searchBar:focus {
    border: 2px solid #1DB954;
    background-color: rgba(255, 255, 255, 0.15);
}

/* ══════════════════════════════════════════
   TRACK TABLE
   ══════════════════════════════════════════ */
QTableWidget {
    background-color: #121212;
    alternate-background-color: #121212;
    color: #B3B3B3;
    border: none;
    gridline-color: transparent;
    selection-background-color: rgba(255, 255, 255, 0.1);
    selection-color: #FFFFFF;
    font-size: 14px;
    outline: none;
}
QTableWidget::item {
    padding: 4px 12px;
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.03);
}
QTableWidget::item:hover {
    background-color: rgba(255, 255, 255, 0.08);
    color: #FFFFFF;
}
QTableWidget::item:selected {
    background-color: rgba(255, 255, 255, 0.12);
    color: #FFFFFF;
}

QHeaderView::section {
    background-color: #121212;
    color: #B3B3B3;
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    padding: 10px 12px;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1px;
}

/* Scrollbars */
QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: rgba(255, 255, 255, 0.2);
    border-radius: 5px;
    min-height: 40px;
}
QScrollBar::handle:vertical:hover {
    background: rgba(255, 255, 255, 0.35);
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal { background: transparent; height: 0; }

/* ══════════════════════════════════════════
   BOTTOM PLAYER BAR
   ══════════════════════════════════════════ */
#playerBar {
    background-color: #000000;
    border-top: none;
    min-height: 92px;
    max-height: 92px;
}

#albumArt {
    background-color: #282828;
    min-width: 60px;
    max-width: 60px;
    min-height: 60px;
    max-height: 60px;
    border-radius: 4px;
}

#nowPlayingTitle {
    color: #FFFFFF;
    font-size: 14px;
    font-weight: bold;
    background: transparent;
}
#nowPlayingArtist {
    color: #B3B3B3;
    font-size: 12px;
    background: transparent;
}
#nowPlayingArtist:hover {
    color: #FFFFFF;
    text-decoration: underline;
}

/* Transport controls */
#transportBtn {
    background: transparent;
    color: #B3B3B3;
    border: none;
    font-size: 22px;
    padding: 4px 12px;
    min-width: 40px;
    min-height: 40px;
}
#transportBtn:hover {
    color: #FFFFFF;
}

#playBtn {
    background-color: #FFFFFF;
    color: #000000;
    border-radius: 20px;
    font-size: 18px;
    min-width: 40px;
    max-width: 40px;
    min-height: 40px;
    max-height: 40px;
    font-weight: bold;
}
#playBtn:hover {
    background-color: #1DB954;
    color: #FFFFFF;
    min-width: 42px;
    max-width: 42px;
    min-height: 42px;
    max-height: 42px;
}

/* Seek slider */
#seekSlider {
    margin: 0 4px;
}
#seekSlider::groove:horizontal {
    background: rgba(255, 255, 255, 0.2);
    height: 4px;
    border-radius: 2px;
}
#seekSlider::handle:horizontal {
    background: #FFFFFF;
    width: 12px;
    height: 12px;
    margin: -4px 0;
    border-radius: 6px;
}
#seekSlider::handle:horizontal:hover {
    background: #1DB954;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}
#seekSlider::sub-page:horizontal {
    background: #1DB954;
    border-radius: 2px;
}

/* Volume slider */
#volumeSlider::groove:horizontal {
    background: rgba(255, 255, 255, 0.2);
    height: 4px;
    border-radius: 2px;
}
#volumeSlider::handle:horizontal {
    background: #FFFFFF;
    width: 12px;
    height: 12px;
    margin: -4px 0;
    border-radius: 6px;
}
#volumeSlider::handle:horizontal:hover {
    background: #1DB954;
}
#volumeSlider::sub-page:horizontal {
    background: #FFFFFF;
    border-radius: 2px;
}

#timeLabel {
    color: #6A6A6A;
    font-size: 11px;
    min-width: 40px;
    background: transparent;
}

/* Toggle buttons (shuffle/repeat) */
#toggleBtn {
    background: transparent;
    color: #6A6A6A;
    border: none;
    font-size: 16px;
    padding: 4px 10px;
}
#toggleBtn:hover {
    color: #FFFFFF;
}
#toggleBtn[active="true"] {
    color: #1DB954;
}

/* Volume icon */
#volIcon {
    color: #B3B3B3;
    font-size: 14px;
    background: transparent;
    padding-right: 4px;
}

/* ══════════════════════════════════════════
   EMPTY STATE
   ══════════════════════════════════════════ */
#emptyContainer {
    background: transparent;
}
#emptyIcon {
    color: #535353;
    font-size: 64px;
    background: transparent;
}
#emptyTitle {
    color: #FFFFFF;
    font-size: 24px;
    font-weight: bold;
    background: transparent;
}
#emptySubtitle {
    color: #6A6A6A;
    font-size: 14px;
    background: transparent;
}
#emptyBtn {
    background-color: #1DB954;
    color: #000000;
    border: none;
    border-radius: 22px;
    padding: 12px 36px;
    font-size: 14px;
    font-weight: bold;
}
#emptyBtn:hover {
    background-color: #1ED760;
}

/* ══════════════════════════════════════════
   DIALOGS & MENUS
   ══════════════════════════════════════════ */
QMenu {
    background-color: #282828;
    color: #FFFFFF;
    border: 1px solid #3E3E3E;
    border-radius: 6px;
    padding: 6px 0;
    font-size: 13px;
}
QMenu::item {
    padding: 10px 36px 10px 16px;
    border-radius: 2px;
    margin: 0 4px;
}
QMenu::item:selected {
    background-color: rgba(255, 255, 255, 0.1);
}
QMenu::separator {
    height: 1px;
    background: #3E3E3E;
    margin: 4px 12px;
}

QLineEdit {
    background-color: #3E3E3E;
    color: #FFFFFF;
    border: 2px solid transparent;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 14px;
}
QLineEdit:focus {
    border-color: #1DB954;
}

QInputDialog, QMessageBox {
    background-color: #282828;
}

QPushButton {
    background-color: #535353;
    color: #FFFFFF;
    border: none;
    border-radius: 20px;
    padding: 8px 24px;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #636363;
}

/* Tooltip */
QToolTip {
    background-color: #282828;
    color: #FFFFFF;
    border: 1px solid #3E3E3E;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 12px;
}
"""
