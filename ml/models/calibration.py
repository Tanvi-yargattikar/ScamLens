"""Calibration helpers isolated from the classifier training partition."""

from sklearn.calibration import CalibratedClassifierCV


def fit_platt_calibrator(fitted_model, calibration_texts, calibration_labels):
    """Fit sigmoid scaling on calibration rows without refitting the base model."""
    try:
        from sklearn.frozen import FrozenEstimator
    except ImportError:  # scikit-learn < 1.6 compatibility
        calibrated = CalibratedClassifierCV(fitted_model, method="sigmoid", cv="prefit")
    else:
        calibrated = CalibratedClassifierCV(FrozenEstimator(fitted_model), method="sigmoid", cv=2)
    return calibrated.fit(calibration_texts, calibration_labels)
