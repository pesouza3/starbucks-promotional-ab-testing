#!/usr/bin/env python3
"""
Populate the Starbucks project notebooks.

Run this script from the project root:
    python populate_notebooks.py

It keeps the business-understanding narrative in notebook 01 and moves the
data-loading, quality, EDA, and balance-analysis code into notebook 02.
The script uses only Python's standard library.
"""

import json
from pathlib import Path
from copy import deepcopy

PROJECT_ROOT = Path(__file__).resolve().parent
NOTEBOOK_DIR = PROJECT_ROOT / "notebooks"
NOTEBOOK_01 = NOTEBOOK_DIR / "01_business_understanding.ipynb"
NOTEBOOK_02 = NOTEBOOK_DIR / "02_data_quality_and_eda.ipynb"


def read_notebook(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_notebook(path, notebook):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(notebook, f, ensure_ascii=False, indent=2)
        f.write("\n")


def markdown_cell(text):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.splitlines(keepends=True),
    }


def new_code_cell(source):
    # Clear old execution results so the notebook can be run cleanly.
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.splitlines(keepends=True),
    }


def main():
    if not NOTEBOOK_01.exists():
        raise FileNotFoundError(
            f"Could not find {NOTEBOOK_01}. Run this script from the project folder."
        )

    original_01 = read_notebook(NOTEBOOK_01)
    original_cells = original_01.get("cells", [])

    # Preserve the business-understanding content from the first Markdown cell.
    business_markdown = next(
        (
            deepcopy(cell)
            for cell in original_cells
            if cell.get("cell_type") == "markdown"
            and "Business Understanding" in "".join(cell.get("source", []))
        ),
        None,
    )
    if business_markdown is None:
        raise ValueError(
            "Could not find the Business Understanding Markdown cell in notebook 01."
        )

    # Notebook 01 should contain the business framing, not the EDA code.
    clean_01 = deepcopy(original_01)
    clean_01["cells"] = [business_markdown]
    clean_01["metadata"] = clean_01.get("metadata", {})
    write_notebook(NOTEBOOK_01, clean_01)

    # Reuse the code already developed in notebook 01.
    code_cells = [
        deepcopy(cell)
        for cell in original_cells
        if cell.get("cell_type") == "code"
        and "".join(cell.get("source", [])).strip()
    ]

    # Clear execution outputs and counts.
    for cell in code_cells:
        cell["execution_count"] = None
        cell["outputs"] = []
        cell["metadata"] = {}

    # Reuse the preliminary findings narrative, if present.
    findings_cell = next(
        (
            deepcopy(cell)
            for cell in original_cells
            if cell.get("cell_type") == "markdown"
            and "Data Quality and Experimental Balance" in "".join(cell.get("source", []))
        ),
        None,
    )

    eda_intro = markdown_cell(
        """# Starbucks Promotional Campaign — Data Quality and Exploratory Data Analysis

## 1. Objective

This notebook examines the structure, quality, and observed characteristics of the
Starbucks promotional campaign dataset. It keeps the original Training and Test
files separate while their intended roles are assessed.

## 2. Load the Data

The CSV files are expected in `data/raw/`, relative to the project root.
"""
    )

    # Ensure imports and file loading are the first executable cell.
    # The original first code cell already contains this logic.
    notebook_02_cells = [eda_intro] + code_cells
    if findings_cell is not None:
        notebook_02_cells.append(findings_cell)

    notebook_02 = {
        "cells": notebook_02_cells,
        "metadata": deepcopy(original_01.get("metadata", {})),
        "nbformat": 4,
        "nbformat_minor": 5,
    }

    write_notebook(NOTEBOOK_02, notebook_02)

    print("Notebooks populated successfully:")
    print(f" - {NOTEBOOK_01}")
    print(f" - {NOTEBOOK_02}")
    print(f"Notebook 01: {len(clean_01['cells'])} cell(s)")
    print(f"Notebook 02: {len(notebook_02['cells'])} cell(s)")
    print()
    print("Next: open notebook 02 and run its cells from top to bottom.")


if __name__ == "__main__":
    main()
