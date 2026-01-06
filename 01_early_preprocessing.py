import mne 
import numpy as np
mne.viz.set_browser_backend("qt") # for mac os gui
import sys
from pathlib import Path

def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python 01_early_preprocessing.py <bdf_filename>")
        print("Example: python 01_early_preprocessing.py 000_baseline.bdf")
        sys.exit(1)

    bdf_filename = sys.argv[1]

    # Build a path like: bdf_files/028_baseline.bdf
    bdf_path = Path("bdf_files") / bdf_filename

    if not bdf_path.exists():
        print(f" File not found: {bdf_path}")
        sys.exit(2)

    print(f"Loading BDF from: {bdf_path}")


    rawBDF = mne.io.read_raw_bdf(bdf_path, preload=True) # if eeg file is humongous consider that its preloading onto ram

    # setting external eeg electrode channel types
    rawBDF = mne.set_bipolar_reference( # creating ecg channel
        rawBDF,
        anode="EXG7",     # positive (right collarbone)
        cathode="EXG8",   # negative (left rib)
        ch_name="ECG",
        drop_refs=False   # keep EXG7/EXG8
    )

    rawBDF.set_channel_types({ 
        "EXG1": "eog",  # eye horizontal
        "EXG2": "eog",  # eye horizontal
        "EXG3": "eog",  # eye vertical
        "EXG4": "eog",  # eye vertical
        "EXG5": "eeg",  # mastoid - 
        "EXG6": "eeg",  # mastoid - 
        "ECG": "ecg",   # conjoined ecg channell
        "EXG7": "misc", 
        "EXG8": "misc",
        "Temp": "misc",  # temperature/aux channel, not EEG
    })

     # normalize common BioSemi-style capitalization so montage matching works (our eeg naming is off for some reason)
    rename_map = {
        "Af7": "AF7",
        "Af3": "AF3",
        "Ft7": "FT7",
        "Fc5": "FC5",
        "Fc3": "FC3",
        "Fc1": "FC1",
    }
    rawBDF.rename_channels({k: v for k, v in rename_map.items() if k in rawBDF.ch_names})


    # EEG filters
    print("Adding EEG bandpass filter (low:0.3 Hz high:40.0 Hz)")
    rawBDF.filter(l_freq=0.3, h_freq=40.0, picks="eeg")
    print("Adding EEG notch filter (50 hz)")
    rawBDF.notch_filter(freqs=50, picks="eeg")
    
    # EEG and ECG print channel info
    print("sampling rate:", rawBDF.info["sfreq"])
    print("channels:", rawBDF.ch_names)


    # quick save of processed stuff
    out_dir = Path("derivatives")
    out_dir.mkdir(exist_ok=True)

    out_path = out_dir / (Path(bdf_filename).stem + "_preproc_raw.fif")
    rawBDF.save(out_path, overwrite=True)

    print(f" Saved preprocessed raw to: {out_path}")

if __name__ == "__main__":
    main()