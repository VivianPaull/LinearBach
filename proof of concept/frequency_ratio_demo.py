import numpy as np
import matplotlib.pyplot as plt

# Frequencies for C and D in different octaves
frequencies_C = np.array([32.703, 65.406, 130.813, 261.626, 523.251, 1046.502])
frequencies_D = np.array([36.708, 73.416, 146.832, 293.665, 587.33, 1174.66])

# Beats positions for C and D (now each beat is 1 second since BPM = 60)
beats_C = np.arange(0, 6)  # C notes on beats 0, 1, 2, 3, 4, 5
beats_D = np.arange(1, 7)  # D notes on beats 1, 2, 3, 4, 5, 6

# Calculate frequency ratios
frequency_ratios = frequencies_D / frequencies_C

# Calculate the phase angles in degrees and radians using frequency ratios
theta_degrees = np.degrees(np.arctan2(frequency_ratios - 1, beats_D - beats_C))
theta_radians = np.arctan2(frequency_ratios - 1, beats_D - beats_C)

# Plotting
plt.figure(figsize=(8, 8))  # Square figure for equal scaling
for j in range(len(frequencies_C)):
    plt.quiver(beats_C[j], 1, beats_D[j] - beats_C[j], frequency_ratios[j] - 1, angles='xy', scale_units='xy', scale=1, color='b')
    plt.text(beats_C[j] + (beats_D[j] - beats_C[j])/2, 1 + (frequency_ratios[j] - 1)/2, 
             f'r = {frequency_ratios[j]:.4f}\nθ = {theta_degrees[j]:.2f}°\nθ = {theta_radians[j]:.2f} rad', ha='center', va='center')

plt.xlabel('Time (Beats)')
plt.ylabel('Frequency Ratio')
plt.title('Phase Angles Using Frequency Ratios with BPM = 60')
plt.xticks(np.arange(0, 7, 1))  # Set x-axis ticks at intervals of 1
plt.xlim(-0.5, 6.5)  # x-axis to cover 0 to 6 beats
plt.ylim(0.95, 1.15)  # Range to show slight variations in frequency ratios
plt.gca().set_aspect('equal', adjustable='box')  # Ensure equal aspect ratio for x and y axes
plt.grid(True)

plt.tight_layout()
plt.show()
