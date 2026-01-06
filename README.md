# Heartbeat-Evoked Potential (HEP) EEG Pipeline

This repository contains a Python/MNE pipeline for preprocessing EEG data and
computing heartbeat-evoked potentials (HEPs).

to use, create a folder called: bdf_files, and upload EEG data.

## Pipeline steps
- Early preprocessing (filtering, referencing, channel setup)
- Automated bad-channel detection
- ICA-based artifact rejection
- ECG-locked epoching and HEP computation

## Requirements
- Python 3.10+
- mne
- numpy

## Usage
```bash
python hep_pipeline.py 028_baseline.bdf
