import mne
from mne.preprocessing import create_ecg_epochs
import sys
from pathlib import Path

mne.viz.set_browser_backend("qt")  # for macOS GUI

def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python 03_create_hep_epochs.py <bdf_filename>")
        print("Example: python 03_create_hep_epochs.py 028_baseline.bdf")
        sys.exit(1)

    bdf_filename = sys.argv[1]
    stem = Path(bdf_filename).stem

    ica_path = Path("derivatives") / f"{stem}_ica_raw.fif"

    if not ica_path.exists():
        print(" ICA-cleaned Raw not found. Run 03_ica_clean.py first.")
        sys.exit(2)

    print(f"Loading ICA-cleaned Raw: {ica_path}")
    raw = mne.io.read_raw_fif(ica_path, preload=True)

    #re-montage (for colors on hep plot)
    raw.set_montage("biosemi64", on_missing="ignore")
    raw.set_channel_types({"EXG5": "misc", "EXG6": "misc"}) # exclude mastoids from hep plot

    # Create heartbeat-locked epochs
    #   HEP friendly defaults: (according to literature)
    #       tmin/tmax: include pre-R baseline + post-R window
    #       baseline: typical (-0.2, -0.05) avoids immediate QRS artifact near 0
    #   Adjust later once you see your HEP
    print("Creating heartbeat-locked epochs (HEP epochs)...")
    epochs = create_ecg_epochs(
        raw,
        ch_name="ECG",
        event_id=999,
        tmin=-0.2,
        tmax=0.6,
        baseline=(-0.2, -0.05),
        picks="eeg",          # epoch EEG only
        preload=True,
        reject_by_annotation=True,
        verbose=True,
        l_freq=5, # to match before filter
        h_freq=35,
    )

    print(f" Created {len(epochs)} ECG-locked epochs")
    print("Epoch time window:", epochs.tmin, "to", epochs.tmax)

    # reject large-amplitude EEG epochs (simple ERP-style QC)
    reject_criteria = dict(eeg=200e-6)  # 200 µV (seemed a starting point)
    epochs_clean = epochs.copy().drop_bad(reject=reject_criteria)

    print(f"Epochs before rejection: {len(epochs)}")
    print(f"Epochs after rejection:  {len(epochs_clean)}")

    # check for which channels are causing a lot of rejections (in case some where missed in the evaluation earlier)
    from collections import Counter
    counts = Counter()
    for reasons in epochs_clean.drop_log:
        for r in reasons:
            if r not in ("IGNORED",):
                    counts[r] += 1
    print("Top drop reasons:", counts.most_common(10))

    # Evoked epoch plot
    print("[plot]: plotting average (Evoked) across epochs (close window to continue).")
    evoked = epochs_clean.average()
    evoked.plot(spatial_colors=True)

    # Fronto-parietal ROI HEP (midline) — averaged waveform

    fp_roi = ["FCz", "Cz", "CPz", "Pz"]
    fp_roi = [ch for ch in fp_roi if ch in evoked.ch_names]

    if len(fp_roi) < 2:
        print("[plot]: Not enough fronto-parietal channels for ROI average.")
    else:
        # Pick frontoparietal channels
        evoked_fp = evoked.copy().pick(fp_roi)

        # Average across channels (shape: 1 x n_times)
        roi_data = evoked_fp.data.mean(axis=0, keepdims=True)

        # Create a new EvokedArray for frontalparietal
        roi_info = mne.create_info(
            ch_names=["Fronto-parietal ROI"],
            sfreq=evoked.info["sfreq"],
            ch_types="eeg"
        )

        evoked_fp_roi = mne.EvokedArray(
            roi_data,
            roi_info,
            tmin=evoked.tmin
        )
        
        evoked_fp_roi.plot(
                spatial_colors=True,
                titles="HEP: Fronto-parietal ROI average"
        )
    
    # Save epochs
    out_path = Path("derivatives") / f"{stem}_hep-epo.fif"
    epochs.save(out_path, overwrite=True)
    print(f" Saved HEP epochs to: {out_path}")

if __name__ == "__main__":
    main()
