# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Simon Gerlach
"""PlatformIO target `pio run -t settings`: runs apply_settings.py with the Python of PlatformIO."""

Import("env")  # noqa: F821  (provided by PlatformIO)

# upload_port of platformio.ini or --upload-port. A pattern with * is left to the search of the script.
port = env.get("UPLOAD_PORT", "")  # noqa: F821
env.AddCustomTarget(  # noqa: F821
    name="settings",
    dependencies=None,
    actions=['"$PYTHONEXE" "$PROJECT_DIR/apply_settings.py"' + (f' --port "{port}"' if port and "*" not in port else "")],
    title="GRBL settings",
    description="Write grbl_settings.txt to the board",
)
