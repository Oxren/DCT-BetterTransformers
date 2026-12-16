-- Better Transformers: apply the higher capacity only to our custom buildable.
-- The vanilla TransformerLarge actor and buildable are never changed.

local BUILDABLE_ID = "NOX400_AlignmentTest"
local TARGET_CAPACITY_KW = 400
local reported = setmetatable({}, { __mode = "k" })
local screen_position_done = setmetatable({}, { __mode = "k" })
local screen_rotation_done = setmetatable({}, { __mode = "k" })

-- The NOX OBJ is rotated 90 degrees around its up axis relative to the vanilla
-- TransformerLarge. Rotate the retained WidgetComponent by the same amount so
-- the live monitor lands on the model's front display panel instead of behind it.
local function align_custom_screen(actor)
  if not screen_position_done[actor] then
    local ok, loc = pcall(DCT.get, actor, "Screen.RelativeLocation")
    if ok and loc and tonumber(loc.X) and tonumber(loc.Y) and tonumber(loc.Z) then
      local set_ok = pcall(DCT.set, actor, "Screen.RelativeLocation", {
        X = tonumber(loc.Y), Y = -tonumber(loc.X), Z = tonumber(loc.Z),
      })
      if set_ok then screen_position_done[actor] = true end
    end
  end
  if not screen_rotation_done[actor] then
    local ok, rot = pcall(DCT.get, actor, "Screen.RelativeRotation")
    if ok and rot and tonumber(rot.Pitch) and tonumber(rot.Yaw) and tonumber(rot.Roll) then
      local set_ok = pcall(DCT.set, actor, "Screen.RelativeRotation", {
        Pitch = tonumber(rot.Pitch), Yaw = tonumber(rot.Yaw) - 90, Roll = tonumber(rot.Roll),
      })
      if set_ok then screen_rotation_done[actor] = true end
    end
  end
end

local function valid(obj)
  if obj == nil then return false end
  local ok, result = pcall(DCT.valid, obj)
  return ok and result == true
end

local function apply_custom_capacity()
  local authority_ok, authority = pcall(DCT.has_authority)
  if not authority_ok or not authority then return end

  local ok, actors = pcall(DCT.placed, BUILDABLE_ID)
  if not ok or type(actors) ~= "table" then return end

  for _, actor in ipairs(actors) do
    if valid(actor) then
      align_custom_screen(actor)
      local read_ok, current = pcall(DCT.get, actor, "CapacityKW")
      if not read_ok or tonumber(current) ~= TARGET_CAPACITY_KW then
        local set_ok, result = pcall(DCT.set, actor, "CapacityKW", TARGET_CAPACITY_KW)
        if set_ok and result ~= false then
          if not reported[actor] then
            reported[actor] = true
            DCT.log("set %s CapacityKW to %d", BUILDABLE_ID, TARGET_CAPACITY_KW)
          end
        elseif not reported[actor] then
          reported[actor] = true
          DCT.warn("could not set %s CapacityKW: %s", BUILDABLE_ID, tostring(result))
        end
      end
    end
  end
end

DCT.on("game_ready", apply_custom_capacity)
DCT.on("map_loaded", apply_custom_capacity)
DCT.every(500, function()
  apply_custom_capacity()
end)

local ok, recorder = pcall(require, "recorder")
if ok and type(recorder) == "table" and type(recorder.start) == "function" then
  local started, err = pcall(recorder.start)
  if not started then DCT.warn("diagnostic recorder did not start: %s", tostring(err)) end
else
  DCT.warn("diagnostic recorder could not be loaded: %s", tostring(recorder))
end

DCT.on("mods_loaded", function()
  DCT.log("loaded; custom %s transformers target %d kW; Shift+J runs the diagnostic recorder", BUILDABLE_ID, TARGET_CAPACITY_KW)
end)
