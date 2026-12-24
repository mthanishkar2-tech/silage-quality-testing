"""
Security & Defensive Engineering Unit Tests.
"""

import pytest
import os
import numpy as np
from PIL import Image
from modules.image_validator import check_image_usability
from modules.binary_detector import SilageBinaryDetector
from modules.history_manager import get_scan_by_id, delete_scan_record

def test_oversized_image_handling():
    # Large dimensions test
    large_img = Image.new("RGB", (4000, 4000), color=(100, 120, 50))
    usable, issue, metrics = check_image_usability(large_img)
    # Must process cleanly without crashing or OOM
    assert isinstance(usable, bool)

def test_invalid_type_rejection_binary_detector():
    detector = SilageBinaryDetector(model_dir="models")
    with pytest.raises(ValueError):
        detector.predict("invalid_string_input")

def test_path_traversal_prevention_history():
    # Attempt directory traversal keys
    bad_id = "../../etc/passwd"
    rec = get_scan_by_id(bad_id, storage_dir="storage")
    assert rec is None

    bad_id_win = "..\\..\\windows\\system32\\config"
    rec_win = get_scan_by_id(bad_id_win, storage_dir="storage")
    assert rec_win is None

def test_delete_scan_path_traversal_defense():
    bad_id = "../../../secret_file"
    # Should safely return True without raising exception or deleting outside files
    assert delete_scan_record(bad_id, storage_dir="storage") is True
