-- Better Transformers: custom values and moved native monitor are declared in
-- buildables/transformers.json using ModKit 0.8.1's `set` and `model.move`.

local BUILDABLE_ID = "NOX400_AlignmentTest"

local ok, recorder = pcall(require, "recorder")
if ok and type(recorder) == "table" and type(recorder.start) == "function" then
  local started, err = pcall(recorder.start)
  if not started then DCT.warn("diagnostic recorder did not start: %s", tostring(err)) end
else
  DCT.warn("diagnostic recorder could not be loaded: %s", tostring(recorder))
end

DCT.on("mods_loaded", function()
  DCT.log("loaded; %s uses ModKit buildable values and native monitor positioning; Shift+J runs the diagnostic recorder", BUILDABLE_ID)
end)
