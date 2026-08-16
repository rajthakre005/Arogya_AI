"""
===========================================
 AROGYA AI — Backend Package
===========================================
AI-Powered Healthcare Monitoring Assistant

Ensures project root is on sys.path for clean imports.
"""

import os
import sys

_BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_DIR = os.path.dirname(_BACKEND_DIR)

if _PROJECT_DIR not in sys.path:
    sys.path.insert(0, _PROJECT_DIR)
