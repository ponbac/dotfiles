-- SUPER+F was Quattro's full screen; preserve the pre-Quattro full-width behavior.
hl.unbind("SUPER + F")
o.bind("SUPER + F", "Full width", hl.dsp.window.fullscreen({ mode = "maximized" }))

-- SUPER+ALT+F was Quattro's full width; preserve forced full screen here.
hl.unbind("SUPER + ALT + F")
o.bind("SUPER + ALT + F", "Force full screen", hl.dsp.window.fullscreen({ mode = "fullscreen" }))

o.bind("SUPER + SHIFT + T", "Activity", { tui = "btop" })

-- Omarchy 4.6 swapped Nautilus for Folio; keep Nautilus as the file manager.
hl.unbind("SUPER + SHIFT + F")
hl.unbind("SUPER + ALT + SHIFT + F")
o.bind("SUPER + SHIFT + F", "File manager", "uwsm-app -- nautilus --new-window")
o.bind("SUPER + ALT + SHIFT + F", "File manager (cwd)", "uwsm-app -- nautilus --new-window \"$(omarchy-cmd-terminal-cwd)\"")

-- Move Omarchy's launcher from SUPER+SPACE, replacing the apps-only menu.
hl.unbind("SUPER + SPACE")
hl.unbind("SUPER + ALT + SPACE")
o.bind("SUPER + ALT + SPACE", "Omarchy menu", "omarchy-menu toggle")
o.bind("SUPER + SPACE", "Vicinae", "vicinae toggle")

-- PRINT was Quattro's grim/slurp/Tensaku screenshot pipeline.
hl.unbind("PRINT")
o.bind("PRINT", "Screenshot", "omasnap")

-- Tmux, YouTube, and ChatGPT remain provided by Quattro's defaults.


-- Hex (anomaly.hex): F10 hold to dictate, F8 Annotate (tap to record, hold to draw).
if o.cmd_present("hex") then
  o.bind_hold("F10", "Hex dictation (push-to-talk)", "hex dictation start", "Hex dictation stop", "hex dictation stop")
  o.bind("F8", "Hex Annotate", hl.dsp.global("anomaly.hex:capture"))
end
