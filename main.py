from music21 import converter, note, chord, stream
import math
import plotly.graph_objects as go

# Define the NoteObject class
class NoteObject:
    def __init__(self, duration, midi_pitch, frequency, r, theta, cumulative_time, interval, ratio_to_next):
        self.duration = duration
        self.midi_pitch = midi_pitch
        self.frequency = frequency
        self.r = r
        self.theta = theta
        self.cumulative_time = cumulative_time  # This will be used for proper placement on the x-axis
        self.interval_phase_angle = None  # Add this for interval phase angle
        self.interval = interval
        self.ratio_to_next = ratio_to_next

    def __repr__(self):
        return (f"NoteObject(duration={self.duration}, midi_pitch={self.midi_pitch}, "
                f"frequency={self.frequency:.2f} Hz, r={self.r:.2f}, theta={self.theta:.2f}°, "
                f"cumulative_time={self.cumulative_time}, interval_phase_angle={self.interval_phase_angle}°), interval={self.interval:}, ratio_to_next={self.ratio_to_next}")

# Function to calculate the number of half steps in a ratio
def ratio_to_half_steps(ratio):
    return round(12 * math.log2(ratio))

# Function to classify the interval based on half steps
def classify_interval(half_steps):
    intervals = {
        0: "P1", #Unison
        1: "m2",
        2: "M2",
        3: "m3",
        4: "M3",
        5: "P4",
        6: "TT",  # Tritone (augmented 4th/diminished 5th)
        7: "P5",
        8: "m6",
        9: "M6",
        10: "m7",
        11: "M7",
        12: "P8",  # Perfect Octave
    }

    half_steps = abs(half_steps)

    if (half_steps % 12 == 0) and (half_steps >= 12):
        return "P8"
    else:
        return intervals[half_steps % 12]

# Function to convert Cartesian (x, y) to Polar (r, theta)
def cartesian_to_polar(x, y):
    r = math.sqrt(x**2 + y**2)
    theta = math.atan2(y, x)
    return r, math.degrees(theta)  # theta is converted to degrees for easier interpretation

def cartesian_to_polar_adjusted(x, y):
    r = math.sqrt(x**2 + y**2)
    theta = math.atan2(y, x)  # This gives us the angle in radians
    theta_degrees = math.degrees(theta)  # Convert to degrees

    # Adjust the angle as requested
    if theta_degrees < 0:
        theta_degrees = 180 + theta_degrees  # Convert to the desired angle

    return r, theta_degrees

def polar_to_cartesian(r, theta):
    theta_radians = math.radians(theta)
    x = r * math.cos(theta_radians)
    y = r * math.sin(theta_radians)
    return x, y

def midi_to_hz(midi_value):
    hz = 440 * (2**((midi_value-69)/12))
    return hz

def process_part_to_note_objects(part):
    notes_list = []
    cumulative_time = 0  # To keep track of the x position
    notes = part.flatten().notesAndRests
    for i in range(len(notes)):  # Iterate over notes and rests
        if isinstance(notes[i], note.Note):
            # Duration as x (in quarter lengths)
            x = notes[i].quarterLength
            # MIDI pitch
            midi_pitch = notes[i].pitch.midi
            # Frequency of the current note
            current_hz = midi_to_hz(midi_pitch)
            
            # If there's a next note, calculate the frequency ratio
            if i + 1 < len(notes) and isinstance(notes[i + 1], note.Note):
                next_hz = midi_to_hz(notes[i + 1].pitch.midi)
                ratio = next_hz / current_hz
                y = ratio - 1  # This is the key adjustment
            else:
                ratio = 1.0
                y = 0  # Default ratio if no next note, which means no pitch change

            # Convert to polar coordinates
            r, theta = cartesian_to_polar(x, y)

            half_steps = ratio_to_half_steps(ratio)
            interval = classify_interval(abs(half_steps))
            
            # Create a NoteObject
            note_obj = NoteObject(duration=x, midi_pitch=midi_pitch, frequency=current_hz, r=r, theta=theta, cumulative_time=cumulative_time, interval=interval, ratio_to_next = ratio)
            notes_list.append(note_obj)
            
            # Update the cumulative time for the next note
            cumulative_time += x
        
        elif isinstance(notes[i], note.Rest):
            # If it's a rest, just update the cumulative time
            cumulative_time += notes[i].quarterLength
    
    return notes_list

def draw_intervals_on_existing_figure(fig, voices_notes, resolution=0.25):
    # Track the last note played in each voice
    last_note_in_voice = [None] * len(voices_notes)
    
    # Get the minimum and maximum cumulative time
    min_time = min(note.cumulative_time for voice in voices_notes for note in voice)
    max_time = max(note.cumulative_time for voice in voices_notes for note in voice)
    
    # Iterate through time steps
    time = min_time
    while time <= max_time:
        # List to hold notes at the current time
        notes_at_current_time = []

        for voice_index, voice in enumerate(voices_notes):
            for note in voice:
                if note.cumulative_time == time:
                    notes_at_current_time.append((voice_index, note))
                    break  # Stop searching after finding the note at this time for this voice
        
        # Handle simultaneous notes
        if len(notes_at_current_time) > 1:
            for i in range(len(notes_at_current_time) - 1):
                for j in range(i + 1, len(notes_at_current_time)):
                    voice_index1, note1 = notes_at_current_time[i]
                    voice_index2, note2 = notes_at_current_time[j]

                    ratio = note1.frequency / note2.frequency
                    half_steps = ratio_to_half_steps(ratio)
                    interval = classify_interval(half_steps)
                    interval_dx = 0
                    interval_dy = ratio - 1
                    interval_r, interval_theta = cartesian_to_polar(interval_dx, interval_dy)
                    
                    hover_text = f"Interval Ratio: {ratio:.2f}\n" \
                                 f"Interval Phase Angle: {interval_theta:.2f}°" \
                                 f"Interval: {interval}"
                    
                    # Draw a green interval for simultaneous notes
                    fig.add_annotation(
                        x=note2.cumulative_time,
                        y=note2.midi_pitch,
                        ax=note1.cumulative_time,
                        ay=note1.midi_pitch,
                        xref="x",
                        yref="y",
                        axref="x",
                        ayref="y",
                        showarrow=True,
                        arrowcolor="green",  # Color for simultaneous notes
                        arrowwidth=1,
                        arrowsize=0.5,
                        hovertext=hover_text,
                    )
                    last_note_in_voice[voice_index1] = note1
                    last_note_in_voice[voice_index2] = note2

        else:           
            for voice_index, note in notes_at_current_time:
                other_voice_index = 1 - voice_index  # Get the other voice index
                previous_note = last_note_in_voice[other_voice_index]
                
                if previous_note:
                    # Calculate the interval vector's phase angle
                    ratio = note.frequency / previous_note.frequency
                    half_steps = ratio_to_half_steps(ratio)
                    interval = classify_interval(half_steps)
                    interval_dx = note.cumulative_time - previous_note.cumulative_time
                    interval_dy = ratio - 1
                    
                    interval_r, interval_theta = cartesian_to_polar_adjusted(interval_dx, interval_dy)

                    hover_text = f"Interval Ratio: {note.frequency / note.frequency:.2f}\n" \
                                 f"Interval Phase Angle: {interval_theta:.2f}°" \
                                 f"Interval: {interval}"
                    
                    # Only draw the interval if the previous note's phase angle is not 90 degrees
                    if previous_note.theta != 0:
                        fig.add_annotation(
                            x=previous_note.cumulative_time,
                            y=previous_note.midi_pitch,
                            ax=note.cumulative_time,
                            ay=note.midi_pitch,
                            xref="x",
                            yref="y",
                            axref="x",
                            ayref="y",
                            showarrow=True,
                            arrowhead=1,
                            arrowsize=1,
                            arrowwidth=1,
                            arrowcolor="orange",  # Color for interval vectors
                            hovertext=hover_text,
                        )
                
                # Update the last note in the current voice
                last_note_in_voice[voice_index] = note

        # Increment the time
        time += resolution

    return fig

def main():
    # Read in a Bach 2-part invention MIDI file
    bach_midi = converter.parse('midi_files/invent13.mid')

    first_part = bach_midi.parts[0] #Prevent duplicate output

    # Get tempo information
    for element in first_part.recurse().getElementsByClass('MetronomeMark'):
        print(f"Tempo: {element.number} BPM")

    # Get key signature
    key = bach_midi.analyze('key')
    print(f"Key Signature: {key.tonic.name} {key.mode}")

    # Get time signature (if available)
    for ts in first_part.recurse().getElementsByClass('TimeSignature'):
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

    # Process each voice and store the notes in separate lists
    voices_notes = []
    for part in parts:
        notes_list = process_part_to_note_objects(part)
        voices_notes.append(notes_list)

    # Visualization using Plotly
    fig = go.Figure()

    # Assign distinct colors to each voice for clarity
    colors = ['red', 'blue', 'green', 'purple', 'orange']

    # Find the minimum and maximum MIDI pitch in the entire piece
    min_midi_pitch = min([note.midi_pitch for voice_notes in voices_notes for note in voice_notes])
    max_midi_pitch = max([note.midi_pitch for voice_notes in voices_notes for note in voice_notes])

    # Set y-axis range to include only relevant MIDI pitches, with a buffer of +1 on either end
    y_range = [min_midi_pitch - 1, max_midi_pitch + 1]

    # Extract data for visualization
    for voice_index, voice_notes in enumerate(voices_notes):
        for note_index, note_obj in enumerate(voice_notes):
            x = note_obj.cumulative_time
            y = note_obj.midi_pitch  # Use MIDI pitch directly for the y-axis
            
            hover_text = f"Pitch: {note_obj.midi_pitch}\n" \
                 f"Frequency: {note_obj.frequency:.2f} Hz\n" \
                 f"Duration: {note_obj.duration} beats\n" \
                 f"Phase Angle: {note_obj.theta:.2f}°\n" \
                 f"r: {note_obj.r:.2f}\n" \
                 f"Ratio to Next: {note_obj.ratio_to_next}\n" \
                 f"Cumulative Time: {note_obj.cumulative_time:.2f} beats\n" \
                 f"Interval: {note_obj.interval}" \

            fig.add_trace(go.Scatter(
                x=[x],
                y=[y],
                mode='markers',
                marker=dict(size=4, color=colors[voice_index % len(colors)]),
                name=f'Voice {voice_index + 1}',
                hovertext=hover_text,
                hoverinfo="text",
                hoverlabel=dict(
                    font_size=8,  # Adjust the font size
                    font_family="Arial"
                ),
            ))

            if note_index + 1 < len(voice_notes):
                # Calculate the unit vector for the arrow direction
                unit_dx = math.cos(math.radians(note_obj.theta))
                unit_dy = math.sin(math.radians(note_obj.theta))
                
                # Scale the unit vector by r to get the final arrow length
                dx = note_obj.r * unit_dx
                dy = note_obj.r * unit_dy
                
                # Adjust dy to MIDI pitch scale if necessary
                dy_normalized = 12 * math.log2(1 + dy) # Convert dy to MIDI units approximation
                
                fig.add_annotation(
                    ax=x,
                    ay=y,
                    axref="x",
                    ayref="y",
                    x=x + dx,  # Move horizontally based on the scaled x component
                    y=y + dy_normalized,  # Move vertically based on the adjusted y component
                    xref="x",
                    yref="y",
                    showarrow=True,
                    arrowhead=1,
                    arrowsize=1,
                    arrowwidth=1,
                    #standoff=5  # Optional: slight gap between the note and arrow
                )


    fig = draw_intervals_on_existing_figure(fig, voices_notes)


    # Set up the layout for scrolling and correct aspect ratio
    fig.update_layout(
        title='Notes with Vectors Based on Polar Coordinates (MIDI Pitch on Y-Axis)',
        xaxis=dict(
            title='Time (Beats)',
            rangemode='tozero',
            autorange=False,  # Disable automatic scaling
            range=[0, max([note.cumulative_time for voice_notes in voices_notes for note in voice_notes]) + 1],  # Extend the x-axis
            fixedrange=False,  # Allow scrolling
        ),
        yaxis=dict(
            title='MIDI Pitch',
            range=y_range,
            # Remove scaleanchor and scaleratio to allow independent x and y scaling
            autorange=False
        ),
        height=400,  # Increase height if needed
        width=2000,  # Set a larger width to stretch the plot
        showlegend=False,
        margin=dict(l=40, r=40, t=40, b=40),
        plot_bgcolor="rgba(240, 240, 240, 0.95)",  # Light background color for better contrast
    )

    # Show the plot
    fig.show()

if __name__ == "__main__":
    main()