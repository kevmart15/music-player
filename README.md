# Music Player

A modern desktop music player built with Python and PyQt6, featuring a clean dark interface and comprehensive music library management.

## 🎵 Overview

A feature-rich music player application with database-backed library management, metadata reading, and an elegant dark-themed user interface. Built with PyQt6 for a native desktop experience.

## ✨ Features

### Music Library
- **Database Management**: SQLite-based music library (library.db)
- **Metadata Reading**: Automatic tag reading with mutagen library
- **Drag & Drop**: Easy file addition to library
- **Library Organization**: Structured music collection management

### User Interface
- **Dark Theme**: Modern dark UI design
- **Main Window**: Comprehensive music player interface
- **Custom Styling**: Professional PyQt6 styling system
- **Responsive Layout**: Clean and intuitive design

### Playback Features
- **Audio Playback**: Full-featured music player
- **Playlist Management**: Create and manage playlists
- **Metadata Display**: Show song information, artist, album, etc.
- **Track Control**: Play, pause, skip, and volume control

## 🛠️ Tech Stack

- **Language**: Python 3.x
- **GUI Framework**: PyQt6 6.4.2
- **Qt Version**: PyQt6-Qt6 6.4.3
- **Metadata**: mutagen 1.47+
- **Database**: SQLite (built-in)

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or later
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone https://github.com/kevmart15/music-player.git
cd music-player
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python main.py
```

Or make it executable:
```bash
chmod +x main.py
./main.py
```

## 📁 Project Structure

```
music-player/
├── main.py           # Application entry point
├── database.py       # SQLite database management
├── metadata.py       # Music file metadata extraction
├── player.py         # Audio playback engine
├── ui_main.py        # Main window UI implementation
├── styles.py         # Dark theme and styling
├── requirements.txt  # Python dependencies
└── library.db        # Music library database (created on first run)
```

## 🎯 Usage

### Adding Music
1. Launch the application
2. Drag and drop music files onto the window
3. Files are automatically added to library with metadata

### Playing Music
1. Browse your library
2. Double-click a track to play
3. Use playback controls for pause, skip, etc.

### Library Management
- View all songs in database
- Search and filter tracks
- Organize by artist, album, genre
- Edit metadata

## 🎨 Features in Detail

### Database Module (`database.py`)
- SQLite database operations
- CRUD operations for music library
- Efficient querying and indexing

### Metadata Module (`metadata.py`)
- Reads ID3 tags, Vorbis comments, etc.
- Extracts: Title, Artist, Album, Genre, Year
- Supports multiple audio formats

### Player Module (`player.py`)
- Audio playback engine
- Playlist queue management
- Volume control
- Seek functionality

### UI Module (`ui_main.py`)
- Main application window
- Library browser
- Now Playing display
- Control interface

### Styles Module (`styles.py`)
- Dark theme stylesheet
- Custom widget styling
- Consistent color scheme

## 🎵 Supported Formats

- **MP3**: MPEG Audio Layer 3
- **FLAC**: Free Lossless Audio Codec
- **M4A/AAC**: Advanced Audio Coding
- **OGG**: Ogg Vorbis
- **WAV**: Waveform Audio File Format

(Format support depends on system codecs)

## 💡 Tips

- **Library Location**: Database stored in application directory
- **Drag & Drop**: Easiest way to add multiple files
- **Metadata**: Ensure files have proper ID3 tags for best experience
- **Performance**: Large libraries (10,000+ tracks) work smoothly thanks to SQLite

## 🔧 Development

### Running in Development
```bash
python main.py
```

### Building Executable (Optional)
```bash
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```

## 📜 License

This project is open source and available under the MIT License.

## 👤 Author

**kevmart15**
- GitHub: [@kevmart15](https://github.com/kevmart15)

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

### Contribution Guidelines
- Follow PEP 8 style guide
- Add docstrings to functions
- Test with various audio formats
- Ensure UI changes work with dark theme

---

*Your music, your way.* 🎵🎧
