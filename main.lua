-- Better Transformers development mod.
-- Capacity changes are intentionally not applied until the transformer's real
-- power-capacity property is confirmed from a ModKit/UE4SS runtime dump.

local ok, recorder = pcall(require, "recorder")
if ok and type(recorder) == "table" and type(recorder.start) == "function" then
  local started, err = pcall(recorder.start)
  if not started then DCT.warn("diagnostic recorder did not start: %s", tostring(err)) end
else
  DCT.warn("diagnostic recorder could not be loaded: %s", tostring(recorder))
end

DCT.on("mods_loaded", function()
  DCT.log("loaded; Shift+J starts/stops the diagnostic recorder. It never sells items by itself.")
end)
