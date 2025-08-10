"""I started with just a large text file with a bunch of songs in it, so I needed to preprocess this data so I could use it in my builder"""

import os
import re


def clean_filename(filename):
    """Clean filename by removing invalid characters and converting to lowercase"""
    # Remove or replace invalid filename characters
    cleaned = re.sub(r'[<>:"/\\|?*]', "", filename)
    # Replace spaces and other characters with underscores
    cleaned = re.sub(r"[\s\-\.,;!@#$%^&*()+=\[\]{}~`]", "_", cleaned)
    # Remove multiple consecutive underscores
    cleaned = re.sub(r"_+", "_", cleaned)
    # Remove leading/trailing underscores
    cleaned = cleaned.strip("_")
    # Convert to lowercase
    cleaned = cleaned.lower()
    # Ensure filename isn't empty
    if not cleaned:
        cleaned = "untitled"
    return cleaned


def split_lyrics_file(input_file, output_folder):
    """Split lyrics file into individual song files"""

    # Create output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    try:
        with open(input_file, "r", encoding="utf-8") as file:
            content = file.read()
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found.")
        return
    except UnicodeDecodeError:
        # Try with different encoding if UTF-8 fails
        try:
            with open(input_file, "r", encoding="latin-1") as file:
                content = file.read()
        except Exception as e:
            print(f"Error reading file: {e}")
            return

    # Split content by multiple newlines (3 or more)
    songs = re.split(r"\n\s*\n\s*\n\s*\n+", content.strip())

    successful_saves = 0

    for i, song in enumerate(songs):
        song = song.strip()
        if not song:  # Skip empty songs
            continue

        # Split into lines and get the first line as song title
        lines = song.split("\n")
        if not lines:
            continue

        song_title = lines[0].strip()
        if not song_title:
            song_title = f"untitled_song_{i + 1}"

        # Clean the filename
        filename = clean_filename(song_title) + ".txt"
        filepath = os.path.join(output_folder, filename)

        # Handle duplicate filenames by adding a number
        counter = 1
        original_filepath = filepath
        while os.path.exists(filepath):
            name_without_ext = original_filepath[:-4]  # Remove .txt
            filepath = f"{name_without_ext}_{counter}.txt"
            counter += 1

        try:
            with open(filepath, "w", encoding="utf-8") as output_file:
                output_file.write(song)
            successful_saves += 1
            print(f"Saved: {song_title} -> {filename}")
        except Exception as e:
            print(f"Error saving {song_title}: {e}")

    print(
        f"Completed! Successfully saved {successful_saves} songs to '{output_folder}' folder."
    )


if __name__ == "__main__":
    # Configuration
    input_file = "all_lyrics.txt"
    output_folder = "songs/"

    print(f"Splitting lyrics from '{input_file}' into individual song files...")
    split_lyrics_file(input_file, output_folder)
