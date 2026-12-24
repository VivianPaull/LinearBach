from music21 import converter, note, chord, stream
import math

# Function to convert Cartesian (x, y) to Polar (r, theta)
def cartesian_to_polar(x, y):
    r = math.sqrt(x**2 + y**2)
    theta = math.atan2(y, x)
    return r, math.degrees(theta)  # theta is converted to degrees for easier interpretation

# Function to convert Polar (r, theta) to Cartesian (x, y)
def polar_to_cartesian(r, theta):
    theta_radians = math.radians(theta)
    x = r * math.cos(theta_radians)
    y = r * math.sin(theta_radians)
    return x, y

def midi_to_hz(midi_value):
    hz = 440 * (2**((midi_value-69)/12))
    return hz

def write_voice_info_to_file(part, voice_label, file):
    file.write(f"{voice_label}:\n")
    for element in part.recurse():
        if isinstance(element, note.Note):
            file.write(f"  Note: {element.nameWithOctave}\n")
            file.write(f"    Pitch: {element.pitch.midi}\n")
            file.write(f"    Frequency: {midi_to_hz(element.pitch.midi)} Hz\n")
            file.write(f"    Duration: {element.duration.quarterLength} quarter lengths\n")
            file.write(f"    Offset: {element.offset}\n")
            if element.tie:
                file.write(f"    Tie: {element.tie.type}\n")
            if element.articulations:
                file.write(f"    Articulations: {', '.join([str(art) for art in element.articulations])}\n")
            if element.expressions:
                file.write(f"    Expressions: {', '.join([str(expr) for expr in element.expressions])}\n")
            if element.volume:
                file.write(f"    Volume: {element.volume.velocity}\n")
            file.write("\n")
        elif isinstance(element, chord.Chord):
            highest_note = max(element.pitches, key=lambda p: p.midi)
            file.write(f"  Chord: {' '.join(n.nameWithOctave for n in element.notes)}\n")
            file.write(f"    Highest Pitch: {highest_note.midi}\n")
            file.write(f"    Frequency: {midi_to_hz(highest_note.midi)} Hz\n")
            file.write(f"    Duration: {element.duration.quarterLength} quarter lengths\n")
            file.write(f"    Offset: {element.offset}\n")
            if element.tie:
                file.write(f"    Tie: {element.tie.type}\n")
            if element.articulations:
                file.write(f"    Articulations: {', '.join([str(art) for art in element.articulations])}\n")
            if element.expressions:
                file.write(f"    Expressions: {', '.join([str(expr) for expr in element.expressions])}\n")
            if element.volume:
                file.write(f"    Volume: {element.volume.velocity}\n")
            file.write("\n")

def detect_trills(part, voice_label, file):
    file.write(f"{voice_label}:\n")
    notes = []
    for element in part.recurse():
        if isinstance(element, note.Note):
            notes.append(element)
        elif isinstance(element, chord.Chord):
            highest_note = max(element.pitches, key=lambda p: p.midi)
            notes.append(note.Note(highest_note))  # Append the highest note as a Note object

    i = 0
    while i < len(notes):
        if i + 1 < len(notes):
            current_pitch = notes[i].pitch
            next_pitch = notes[i + 1].pitch
            
            if current_pitch != next_pitch:
                duration = notes[i].duration.quarterLength
                next_duration = notes[i + 1].duration.quarterLength

                # Simple heuristic: if the durations are short and the pitches alternate, it's likely a trill
                if duration < 0.25 and next_duration < 0.25:
                    file.write(f"  Trill Detected: {notes[i].nameWithOctave} to {notes[i + 1].nameWithOctave}\n")
                    file.write(f"    Duration: {duration + next_duration} quarter lengths\n")
                    file.write(f"    Offset: {notes[i].offset}\n")
                    i += 2
                    continue

        # If it's not part of a trill, just print it normally
        file.write(f"  Note: {notes[i].nameWithOctave}\n")
        file.write(f"    Pitch: {notes[i].pitch.midi}\n")
        file.write(f"    Frequency: {midi_to_hz(notes[i].pitch.midi)} Hz\n")
        file.write(f"    Duration: {notes[i].duration.quarterLength} quarter lengths\n")
        file.write(f"    Offset: {notes[i].offset}\n")
        if notes[i].tie:
            file.write(f"    Tie: {notes[i].tie.type}\n")
        if notes[i].articulations:
            file.write(f"    Articulations: {', '.join([str(art) for art in notes[i].articulations])}\n")
        if notes[i].expressions:
            file.write(f"    Expressions: {', '.join([str(expr) for expr in notes[i].expressions])}\n")
        if notes[i].volume:
            file.write(f"    Volume: {notes[i].volume.velocity}\n")
        file.write("\n")
        i += 1

# Function to calculate frequency ratio between the next note and the current note
def frequency_ratio(current_hz, next_hz):
    return next_hz / current_hz if current_hz != 0 else 1

# Read in a Bach 2-part invention MIDI file
bach_midi = converter.parse('invent1.mid')

# Get tempo information
for element in bach_midi.recurse().getElementsByClass('MetronomeMark'):
    print(f"Tempo: {element.number} BPM")

# Get key signature
key = bach_midi.analyze('key')
print(f"Key Signature: {key.tonic.name} {key.mode}")

# Get time signature (if available)
for ts in bach_midi.recurse().getElementsByClass('TimeSignature'):
    print(f"Time Signature: {ts.ratioString}")

# Get number of voices (inferred from parts/tracks)
parts = bach_midi.getElementsByClass('Part')
print(f"Number of Voices: {len(parts)}")

# Optional: Print part names if available
for i, part in enumerate(parts):
    if part.partName:
        print(f"Voice {i+1}: {part.partName}")
    else:
        print(f"Voice {i+1}: Untitled")

# Initialize lists to hold note attributes in both domains
cartesian_coordinates = []
polar_coordinates = []

# Process each note in the MIDI file
for part in bach_midi.parts:
    notes = part.flat.notes
    for i in range(len(notes) - 1):  # Ensure there's a next note to compare to
        if isinstance(notes[i], note.Note):
            # Duration as x (in quarter lengths)
            x = notes[i].quarterLength
            # Frequency of the current note
            current_hz = midi_to_hz(notes[i].pitch.midi)
            # Frequency of the next note
            if isinstance(notes[i + 1], note.Note):
                next_hz = midi_to_hz(notes[i + 1].pitch.midi)
            elif isinstance(notes[i + 1], chord.Chord):
                highest_note_next = max(notes[i + 1].pitches, key=lambda p: p.midi)
                next_hz = midi_to_hz(highest_note_next.midi)
            # Calculate the frequency ratio between the next note and the current note
            y = frequency_ratio(current_hz, next_hz)
            
            # Convert to polar coordinates
            r, theta = cartesian_to_polar(x, y)
            
            # Store the Cartesian and Polar representations
            cartesian_coordinates.append((x, y))
            polar_coordinates.append((r, theta))

# Example transformation and conversion
for i in range(len(cartesian_coordinates)):
    print(f"Note {i+1}:")
    print(f"  Cartesian (x, y): {cartesian_coordinates[i]}")
    print(f"  Polar (r, theta): {polar_coordinates[i]}")

    # Convert back to Cartesian from Polar to verify correctness
    r, theta = polar_coordinates[i]
    x, y = polar_to_cartesian(r, theta)
    print(f"  Converted back to Cartesian: (x, y) = ({x}, {y})\n")

with open('midi_analysis_output.txt', 'w') as file:
    # Get all the parts (voices)
    parts = bach_midi.getElementsByClass('Part')

    # Write detailed information for each voice to the file
    for i, part in enumerate(parts):
        write_voice_info_to_file(part, f"Voice {i + 1}", file)

# Open a file to write the output
with open('midi_analysis_output_with_trills.txt', 'w') as file:
    # Get all the parts (voices)
    parts = bach_midi.getElementsByClass('Part')

    # Detect and write detailed information for each voice, including potential trills
    for i, part in enumerate(parts):
        detect_trills(part, f"Voice {i + 1}", file)
