"""mfscreen — pipeline perangkat skrining mental fatigue multimodal (PPG, GSR, suhu kulit).

Modul:
    logparse       : membaca log serial ESP32 menjadi tabel per sensor
    signal_proc    : filter, deteksi denyut, HRV, fitur GSR & suhu
    features       : ekstraksi fitur per window
    normalization  : normalisasi terhadap baseline personal
    models         : Random Forest, pembanding fuzzy, validasi LOSO
    calibration    : MAE/MAPE, Bland–Altman, linearitas GSR, CV repeatability
"""

__version__ = "0.0.1"
