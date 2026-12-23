# shellcheck shell=bash
# Run once from the "system shell" while curating the checkpoint:  bash /rw/museum-prune.sh
# Removes the built-in launchers and presets that need hardware or packages this
# station does not have, and the ones the deploy file already runs as plain components.
cd /config/launcher || exit 1
rm acpi_support audio black_hole download_debug_info mixer recall_fs shared_fs system_clock touchpad trace_logger vm_fs
cd ../presets || exit 1
rm falkon_web_browser goa_testbed window_manager
