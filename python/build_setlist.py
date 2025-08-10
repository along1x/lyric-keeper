# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "python-docx",
# ]
# ///
import os
import re
import sys
from docx import Document
from docx.shared import Pt


def generate_output_filename(input_filename):
    """Generate output filename based on input filename"""
    # Remove file extension if present
    if input_filename.lower().endswith(".txt"):
        base_name = input_filename[:-4]
    else:
        base_name = input_filename

    return f"{base_name}_lyrics.docx"


def clean_filename(song_title) -> str:
    """Clean song title to match expected filename format"""
    # Remove or replace invalid filename characters
    cleaned = re.sub(r'[<>:"/\\|?*]', "", song_title.strip())
    # Replace spaces and other characters with underscores
    cleaned = re.sub(r"[\s\-\.,;!@#$%^&*()+=\[\]{}~`]", "_", cleaned)
    # Remove multiple consecutive underscores
    cleaned = re.sub(r"_+", "_", cleaned)
    # Remove leading/trailing underscores
    cleaned = cleaned.strip("_")
    # Convert to lowercase
    cleaned = cleaned.lower()
    return cleaned


def find_song_file(song_title, songs_folder):
    """Find the corresponding song file for a given title"""
    # Try exact match first
    clean_title = clean_filename(song_title)
    expected_filename = f"{clean_title}.txt"
    filepath = os.path.join(songs_folder, expected_filename)

    if os.path.exists(filepath):
        return filepath

    # If exact match doesn't work, try to find similar files
    if os.path.exists(songs_folder):
        for filename in os.listdir(songs_folder):
            if filename.lower().endswith(".txt"):
                # Remove .txt extension and compare
                file_title = filename[:-4].lower()
                if file_title == clean_title:
                    return os.path.join(songs_folder, filename)

    return None


def read_song_lyrics(filepath):
    """Read lyrics from a song file"""
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            return file.read().strip()
    except UnicodeDecodeError:
        # Try with different encoding if UTF-8 fails
        try:
            with open(filepath, "r", encoding="latin-1") as file:
                return file.read().strip()
        except Exception as e:
            print(f"Error reading file {filepath}: {e}")
            return None
    except Exception as e:
        print(f"Error reading file {filepath}: {e}")
        return None


def create_setlist_document(setlist_file, songs_folder, output_filename):
    """Create Word document from setlist and song files"""

    # Read setlist file
    try:
        with open(setlist_file, "r", encoding="utf-8") as file:
            song_titles = [line.strip() for line in file.readlines() if line.strip()]
    except FileNotFoundError:
        print(f"Error: Setlist file '{setlist_file}' not found.")
        return False
    except Exception as e:
        print(f"Error reading setlist file: {e}")
        return False

    if not song_titles:
        print("Error: No song titles found in setlist file.")
        return False

    # Create Word document
    doc = Document()

    # Set default font
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)

    songs_added = 0
    missing_songs = []

    for i, song_title in enumerate(song_titles):
        print(f"Processing: {song_title}")

        # Find corresponding song file
        song_file = find_song_file(song_title, songs_folder)

        if not song_file:
            print(f"Warning: Could not find file for '{song_title}'")
            missing_songs.append(song_title)
            continue

        # Read song lyrics
        lyrics = read_song_lyrics(song_file)

        if lyrics is None:
            print(f"Warning: Could not read lyrics for '{song_title}'")
            missing_songs.append(song_title)
            continue

        # Add song to document
        lines = lyrics.split("\n")

        # Add first line (title) in bold
        if lines:
            title_paragraph = doc.add_paragraph()
            title_run = title_paragraph.add_run(lines[0])
            title_run.bold = True

            # Add remaining lyrics
            if len(lines) > 1:
                lyrics_paragraph = doc.add_paragraph()
                lyrics_text = "\n".join(lines[1:])
                lyrics_paragraph.add_run(lyrics_text)

        songs_added += 1

        # Add spacing between songs (except after the last song)
        if i < len(song_titles) - 1:
            for _ in range(4):
                doc.add_paragraph()

    # Save document
    try:
        doc.save(output_filename)
        print(f"\nDocument saved as '{output_filename}'")
        print(f"Successfully added {songs_added} songs.")

        if missing_songs:
            print(f"\nMissing songs ({len(missing_songs)}):")
            for song in missing_songs:
                print(f"  - {song}")

        return True

    except Exception as e:
        print(f"Error saving document: {e}")
        return False


if __name__ == "__main__":
    # Check command line arguments
    if len(sys.argv) != 2:
        print("Usage: python script_name.py <setlist_file>")
        print("Example: python script_name.py setlistXYZ.txt")
        sys.exit(1)

    # Configuration
    setlist_file = sys.argv[1]
    songs_folder = "songs"
    output_filename = generate_output_filename(setlist_file)

    print(f"Creating setlist document from '{setlist_file}'...")
    print(f"Output will be saved as '{output_filename}'")

    if not os.path.exists(songs_folder):
        print(f"Error: Songs folder '{songs_folder}' not found.")
    elif not os.path.exists(setlist_file):
        print(f"Error: Setlist file '{setlist_file}' not found.")
    else:
        success = create_setlist_document(setlist_file, songs_folder, output_filename)
        if success:
            print("\nSetlist document created successfully!")
        else:
            print("\nFailed to create setlist document.")
