-- The NOX 400 kW buildable and its model are declared in buildables/transformers.json.

local BUILDABLE_ID = "NOX400_Transformer"

-- `outside: true` lifts the game's build-zone boundary. Keep the transformer in the yard,
-- rather than allowing placement anywhere in the world. The coordinates are deliberately
-- configured in config.json because the yard bounds depend on the game map/location.
local cfg = DCT.config({ yard = { x1 = 0, y1 = 0, x2 = 0, y2 = 0 } })

local function yard_bounds()
  local yard = cfg.yard or {}
  local x1, y1 = tonumber(yard.x1), tonumber(yard.y1)
  local x2, y2 = tonumber(yard.x2), tonumber(yard.y2)
  if not x1 or not y1 or not x2 or not y2 or x1 >= x2 or y1 >= y2 then
    return nil
  end
  return x1, y1, x2, y2
end

DCT.on_can_place(function(request)
  if not DCT.valid(request.Definition) then return end
  if DCT.value(request.Definition.DisplayName) ~= "NOX Transformer 400 kW" then return end

  local x1, y1, x2, y2 = yard_bounds()
  if not x1 then return "Set valid yard bounds in BetterTransformers/config.json" end

  local transform = request.Transform
  local location = transform and transform.Translation
  if not location then return "Cannot determine placement location" end
  local x, y = tonumber(location.X), tonumber(location.Y)
  if not x or not y then return "Cannot determine placement location" end
  if x < x1 or x > x2 or y < y1 or y > y2 then
    return "The NOX transformer can only be built in the configured yard area"
  end
end)

DCT.on("mods_loaded", function()
  DCT.log("loaded custom buildable %s (400 kW)", BUILDABLE_ID)
end)
