"""
Tests for dataset split integrity.
Verifies parent-grouped splits have no data leakage.
"""
import pytest
import os
import re
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

SPLITS_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "splits")


def extract_parent(entry):
    cls, fname = entry.split("/", 1)
    if cls == "silage":
        m = re.match(r"^([0-9a-fA-F-]+)_crop", fname)
        return m.group(1) if m else fname
    else:
        m = re.match(r"^([a-z_]+)_\d+", fname)
        return f"ns_{m.group(1)}" if m else fname


def load_split(name):
    path = os.path.join(SPLITS_DIR, f"{name}.txt")
    if not os.path.exists(path):
        pytest.skip(f"Split file {path} not found. Run scripts/prepare_dataset.py first.")
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


class TestDatasetSplitIntegrity:
    def test_splits_exist(self):
        for name in ["train", "val", "test"]:
            path = os.path.join(SPLITS_DIR, f"{name}.txt")
            assert os.path.exists(path), f"Missing split file: {path}"

    def test_no_leakage_train_val(self):
        train = load_split("train")
        val = load_split("val")
        train_parents = {extract_parent(e) for e in train}
        val_parents = {extract_parent(e) for e in val}
        overlap = train_parents & val_parents
        assert len(overlap) == 0, f"Train-val leakage: {overlap}"

    def test_no_leakage_train_test(self):
        train = load_split("train")
        test = load_split("test")
        train_parents = {extract_parent(e) for e in train}
        test_parents = {extract_parent(e) for e in test}
        overlap = train_parents & test_parents
        assert len(overlap) == 0, f"Train-test leakage: {overlap}"

    def test_no_leakage_val_test(self):
        val = load_split("val")
        test = load_split("test")
        val_parents = {extract_parent(e) for e in val}
        test_parents = {extract_parent(e) for e in test}
        overlap = val_parents & test_parents
        assert len(overlap) == 0, f"Val-test leakage: {overlap}"

    def test_total_images_is_800(self):
        train = load_split("train")
        val = load_split("val")
        test = load_split("test")
        total = len(train) + len(val) + len(test)
        assert total == 800, f"Expected 800 total images, got {total}"

    def test_no_duplicate_images(self):
        train = load_split("train")
        val = load_split("val")
        test = load_split("test")
        all_entries = train + val + test
        assert len(all_entries) == len(set(all_entries)), "Duplicate images found across splits"

    def test_both_classes_in_each_split(self):
        for name in ["train", "val", "test"]:
            entries = load_split(name)
            classes = {e.split("/")[0] for e in entries}
            assert "silage" in classes, f"No silage images in {name} split"
            assert "not_silage" in classes, f"No not_silage images in {name} split"
