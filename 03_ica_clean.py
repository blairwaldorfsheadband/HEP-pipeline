import sys
from pathlib import Path
import mne
from mne.preprocessing import ICA

mne.viz.set_browser_backend("qt")

def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python 02_ica_clean.py <bdf_filename>")
        sys.exit(1)

    bdf_filename = sys.argv[1]
    stem = Path(bdf_filename).stem

    in_path = Path("derivatives") / f"{stem}_02_autobads_raw.fif"
    #in_path = Path("derivatives") / f"{stem}_preproc_raw.fif"
    if not in_path.exists():
        print(f" Missing: {in_path}")
        sys.exit(2)

    print(f"Loading: {in_path}")
    rawBDF = mne.io.read_raw_fif(in_path, preload=True)

    # Fit ICA to current filtered raw
    picks_eeg = mne.pick_types(rawBDF.info, eeg=True, eog=False, ecg=False, exclude="bads")
    picks_eeg = mne.pick_types(rawBDF.info, eeg=True, exclude=["EXG5", "EXG6"])

    ica = ICA( # extended infomax algorithm
        n_components=30,
        method="infomax",
        fit_params=dict(extended=True),
        random_state=97,
        max_iter="auto",
    )

    ica.fit(rawBDF, picks=picks_eeg)

    # Find EOG components (remove eye blinks)
    eog_inds, eog_scores = ica.find_bads_eog(rawBDF)
    ica.exclude = eog_inds

    raw_clean = ica.apply(rawBDF.copy())
    #raw_clean.plot(n_channels=32, scalings="auto", block=True)

    out_path = Path("derivatives") / f"{stem}_ica_raw.fif"
    raw_clean.save(out_path, overwrite=True)
    print(f"Saved ICA-cleaned Raw to: {out_path}")

if __name__ == "__main__":
    main()
