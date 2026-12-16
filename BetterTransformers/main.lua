-- The NOX 400 kW buildable and its model are declared in buildables/transformers.json.

local BUILDABLE_ID = "NOX400_Transformer"

DCT.on("mods_loaded", function()
  DCT.log("loaded custom buildable %s (400 kW)", BUILDABLE_ID)
end)
