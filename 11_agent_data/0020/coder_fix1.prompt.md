The build (Bazel, `//:openroad`, `-Wall -Wextra`, C++20, clang) failed with the diagnostics below. Fix them in the
editable files only, keep the algorithmic intent of HYPOTHESIS.md, and end again with the JSON block
{"files_changed": [...], "summary": "...", "new_flags": [], "determinism_notes": "..."}.

Compiler errors:
src/rsz/src/policy/SetupLegacyPolicy.cc:705:40: error: member access into incomplete type 'PortDirection'
    705 |           || !network_->direction(load)->isInput() || path_pins.contains(load)) {
      |                                        ^
src/sta/include/sta/NetworkClass.hh:44:7: note: forward declaration of 'sta::PortDirection'
src/rsz/src/policy/SetupLegacyPolicy.cc:736:34: error: member access into incomplete type 'PortDirection'
    736 |       if (!network_->direction(p)->isAnyOutput() || network_->net(p) == nullptr) {
      |                                  ^
src/sta/include/sta/NetworkClass.hh:44:7: note: forward declaration of 'sta::PortDirection'
src/rsz/src/policy/SetupLegacyPolicy.cc:764:45: error: member access into incomplete type 'PortDirection'
    764 |         if (lp != nullptr && lp->direction()->isInput()) {
      |                                             ^
src/sta/include/sta/NetworkClass.hh:44:7: note: forward declaration of 'sta::PortDirection'
