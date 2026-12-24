# LinearBach

An experimental Python project exploring geometric representations of musical structure through MIDI analysis, frequency ratios, and polar coordinate transformations.

## Overview

LinearBach represents melodic and intervoice relationships as vectors derived from note durations and relative frequencies. The project explores how mathematical representations can reveal patterns in musical intervals and contrapuntal structure. The vision is to eventually use the representation of counterpoint through vectors to allow analysis and perhaps even composition via matrices and linear algebra.  All information should theoretically be encoded and accessible between phase angle and magnitude of the resultant vector as described in "Methodology". 

## Features

- MIDI parsing and musical metadata extraction
- MIDI pitch-to-frequency conversion
- Cartesian and polar representations of melodic transitions
- Musical interval classification
- Analysis of simultaneous and staggered intervoice relationships through vectors
- Interactive Plotly visualization with detailed note and interval information
- Demonstration of frequency-ratio invariance across octaves

## Technologies

- Python
- Music21 — musical data extraction and analysis
- Plotly — interactive visualization
- NumPy — numerical computing
- Matplotlib — mathematical visualizations

## Installation

Clone the repository and install the dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python main.py
```

This script uses a hardcoded path to a midi file for J.S. Bach's two-part invention 13 located in the "midi_files/" subdirectory. Any midi file can be used if downloaded into the "midi_files/" subdirectory and the path on line 225 changed accordingly. Currently the code is not yet built to handle ornamentation or more than 2 voices as described in current limitations.

## Methodology

Musical transitions are represented in a two-dimensional coordinate system using note duration and relative frequency displacement:

- **X:** Note duration in quarter-note units.
- **Y:** Frequency ratio relative to the current note, minus one.

These coordinates are transformed into polar representations, allowing melodic transitions to be characterized by vector magnitude and orientation independently of absolute pitch.

## Current Limitations

This project is an experimental research prototype primarily designed for two-part contrapuntal compositions, such as Bach's Two-Part Inventions. Complex polyphony and more advanced rhythmic structures are not yet fully supported.

## Future Development

- Statistical analysis of recurring geometric patterns
- Ornament and trill detection
- Ability to handle 3+ voices
- .txt file output containing vectors
- Better and customizable visual representation of contrapuntal behavior
- Imitative Counterpoint and Contropuntal Detection 
- Interactable Linear Algebra and Matrix sandboxing
- Explore composition through potentially newly discovered mathematical relationships and patterns
- Performance optimization
- Configurable MIDI file selection